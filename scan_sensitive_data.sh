#!/usr/bin/env bash
# Offline review aid. Prints categories and locations, never matching values.
set -euo pipefail
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
exec python3 - "$SCRIPT_DIR" "$@" <<'PY'
import argparse, ipaddress, json, os, re, shutil, subprocess, sys, zipfile
from pathlib import Path

parser = argparse.ArgumentParser(description='Scan working files and local Git history for possible secrets, PII and machine identifiers. No uploads or network calls. Matches are never printed. Exit: 0 clean, 1 findings, 2 incomplete/error.')
parser.add_argument('--repo', type=Path, default=Path(sys.argv[1]), help='Repository directory (default: beside this script)')
parser.add_argument('--include-ignored', action='store_true', help='Also scan ignored working files, including local configuration; cache directories remain excluded')
parser.add_argument('--no-history', action='store_true', help='Scan working files only (history is included by default)')
parser.add_argument('--json', type=Path, metavar='REPORT', help='Write a report containing locations/categories only; no matching values')
args = parser.parse_args(sys.argv[2:])
root = args.repo.expanduser().resolve()
findings, exceptions = [], []
counts = {'working_files': 0, 'historical_blobs': 0, 'archive_members': 0}

def git(*cmd):
    return subprocess.check_output(['git', '-C', str(root), *cmd], stderr=subprocess.PIPE)

try:
    git('rev-parse', '--show-toplevel')
except (subprocess.CalledProcessError, OSError):
    parser.error('--repo must identify a local Git repository with Git installed')

# Patterns intentionally favor reviewable findings over claiming proof of safety.
RULES = [
 ('HIGH', 'private-key', r'-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----'),
 ('HIGH', 'github-token', r'\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{30,})\b'),
 ('HIGH', 'aws-access-key-id', r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b'),
 ('HIGH', 'provider-token', r'\b(?:sk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,}|AIza[A-Za-z0-9_-]{30,}|xox[baprs]-[A-Za-z0-9-]{15,}|hf_[A-Za-z0-9]{25,}|npm_[A-Za-z0-9]{25,})\b'),
 ('HIGH', 'credential-in-url', r'\b[a-z][a-z0-9+.-]*://[^\s/@:]+:[^\s/@]+@'),
 ('HIGH', 'jwt', r'\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b'),
 ('HIGH', 'credential-assignment', r'''(?i)\b(?:password|passwd|api[_-]?key|api[_-]?token|access[_-]?token|client[_-]?secret|aws[_-]?secret[_-]?access[_-]?key|secret[_-]?key|private[_-]?key)\b["']?\s*[:=]\s*["']([^"'\r\n]{8,})["']'''),
 ('HIGH', 'authorization-header', r'(?i)\b(?:Authorization|Proxy-Authorization)["\s:]+(?:Bearer|Basic)\s+[A-Za-z0-9+/_.=-]{12,}'),
 ('REVIEW', 'email-address', r'\b[A-Za-z0-9.!#$%&*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+\b'),
 ('REVIEW', 'personal-home-path', r'/(?:Users|home)/[A-Za-z0-9_.-]+'),
 ('REVIEW', 'gpu-uuid', r'\bGPU-[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}\b'),
 ('REVIEW', 'ssh-public-key', r'\b(?:ssh-rsa|ssh-ed25519|ecdsa-sha2-nistp\d+)\s+[A-Za-z0-9+/]{30,}={0,3}'),
 ('REVIEW', 'mac-address', r'(?<![0-9A-Fa-f:])(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}(?![0-9A-Fa-f:])'),
 ('REVIEW', 'us-ssn-shaped', r'(?<!\d)(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}(?!\d)'),
 ('REVIEW', 'phone-context', r'(?i)\b(?:phone|mobile|telephone|tel)\s*["\s:=]+\+?\d[\d ()+.-]{7,}\d'),
 ('REVIEW', 'process-id', r'(?i)["\']?(?:pid|process_id)["\']?\s*[:=]\s*\d+'),
 ('REVIEW', 'run-temporary-path', r'/(?:private/)?tmp/(?:iconi-[A-Za-z0-9_-]*-[A-Za-z0-9_]{6,})/[^\s"\']*'),
 ('REVIEW', 'sensitive-field', r'''(?i)\b(?:date_of_birth|birth_date|social_security|passport_number|credit_card|home_address)\b["']?\s*[:=]\s*["'][^"'\r\n]+["']'''),
]
compiled = [(s, c, re.compile(p)) for s, c, p in RULES]
ipv4 = re.compile(r'(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])')
ipv6 = re.compile(r'(?<![\w:])(?:[0-9a-fA-F]{0,4}:){2,}[0-9a-fA-F:.]{0,39}(?:%[A-Za-z0-9_.-]+)?(?![\w:])')
placeholder = re.compile(r'(?i)^(?:REPLACE[_ -]|YOUR[_ -]|EXAMPLE|PLACEHOLDER|DUMMY|<|\$\{|os\.environ|process\.env)')

def add(severity, category, location, line=None):
    row = {'severity': severity, 'category': category, 'location': location}
    if line is not None: row['line'] = line
    findings.append(row)

def scan_text(text, location):
    for number, line in enumerate(text.splitlines(), 1):
        for severity, category, regex in compiled:
            for match in regex.finditer(line):
                if category == 'credential-assignment' and placeholder.match(match.group(1)): continue
                add(severity, category, location, number)
                break
        for regex, category in [(ipv4, 'ipv4-address'), (ipv6, 'ipv6-address')]:
            for match in regex.finditer(line):
                try: address = ipaddress.ip_address(match.group())
                except ValueError: continue
                if address.is_loopback or address.is_unspecified: continue
                add('REVIEW', category, location, number)
                break

def scan_bytes(data, location, suffix=''):
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        # PNG pixels are compressed binary, not text. Inspect textual metadata only.
        import struct, zlib
        offset=8
        try:
            while offset+12 <= len(data):
                size=struct.unpack('>I',data[offset:offset+4])[0]
                kind=data[offset+4:offset+8]; chunk=data[offset+8:offset+8+size]
                if len(chunk)!=size: raise ValueError('truncated PNG')
                if kind==b'tEXt': scan_text(chunk.decode('latin1'),location+'::PNG-text')
                elif kind in (b'zTXt',b'iTXt'):
                    if kind==b'zTXt':
                        key,rest=chunk.split(b'\0',1); compressed=True; value=rest[1:]
                    else:
                        key,rest=chunk.split(b'\0',1); compressed=bool(rest[0]); rest=rest[2:]
                        language,translated,value=rest.split(b'\0',2)
                    if compressed:
                        decoder=zlib.decompressobj(); value=decoder.decompress(value,5_000_001)
                        if len(value)>5_000_000: raise ValueError('PNG metadata too large')
                    scan_text((key+b' '+value).decode('utf8',errors='replace'),location+'::PNG-text')
                offset+=size+12
        except (ValueError,IndexError,zlib.error,struct.error):
            exceptions.append({'location': location, 'reason': 'PNG metadata inspection failed'})
        return
    scan_text(data.decode('utf-8', errors='replace'), location)
    if data.startswith(b'PK\x03\x04'):
        try:
            import io
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for info in z.infolist():
                    if info.is_dir(): continue
                    if info.file_size > 50_000_000:
                        exceptions.append({'location': location, 'reason': 'archive member too large to inspect'}); continue
                    counts['archive_members'] += 1
                    scan_text(z.read(info).decode('utf-8', errors='replace'), location+'::'+info.filename)
        except (zipfile.BadZipFile, RuntimeError, OSError):
            exceptions.append({'location': location, 'reason': 'archive could not be inspected'})
    if data.startswith(b'%PDF'):
        if not shutil.which('pdftotext'):
            exceptions.append({'location': location, 'reason': 'PDF compressed text not inspected: install pdftotext (Poppler)'}); return
        result = subprocess.run(['pdftotext', '-', '-'], input=data, capture_output=True)
        if result.returncode:
            exceptions.append({'location': location, 'reason': 'PDF text extraction failed'})
        else: scan_text(result.stdout.decode('utf-8', errors='replace'), location+'::extracted-text')

skip_dirs = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', '.mypy_cache', '.pytest_cache'}
try:
    if args.include_ignored:
        paths=[]
        for base, dirs, names in os.walk(root, followlinks=False):
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            paths.extend(Path(base)/n for n in names)
    else:
        paths=[root/os.fsdecode(p) for p in set(git('ls-files', '-z', '--cached', '--others', '--exclude-standard').split(b'\0')) if p]
    for path in sorted(paths):
        if args.json and path.resolve() == args.json.expanduser().resolve(): continue
        if path.is_symlink():
            scan_text(os.readlink(path), 'working:'+str(path.relative_to(root))); continue
        if not path.exists(): continue
        location='working:'+str(path.relative_to(root))
        try:
            if path.stat().st_size > 100_000_000:
                exceptions.append({'location': location, 'reason': 'file exceeds 100 MB inspection limit'}); continue
            scan_bytes(path.read_bytes(), location, path.suffix)
            counts['working_files'] += 1
        except OSError: exceptions.append({'location': location, 'reason': 'file could not be read'})
    if not args.no_history:
        # Include all branch/tag/remote refs AND local reflogs, not only main.
        objects=git('rev-list', '--objects', '--all', '--reflog').splitlines()
        for row in objects:
            sha, _, name = row.partition(b' ')
            kind=git('cat-file', '-t', sha.decode()).strip()
            location='git:'+sha.decode()[:12]+(':'+os.fsdecode(name) if name else '')
            if kind == b'blob':
                size=int(git('cat-file','-s',sha.decode()))
                if size > 100_000_000:
                    exceptions.append({'location': location, 'reason': 'historical blob exceeds 100 MB inspection limit'}); continue
                scan_bytes(git('cat-file','blob',sha.decode()),location)
                counts['historical_blobs'] += 1
            elif kind in (b'commit', b'tag'):
                scan_text(git('cat-file','-p',sha.decode()).decode('utf8',errors='replace'),location+'::metadata')
except (subprocess.CalledProcessError, OSError):
    exceptions.append({'location': 'scanner', 'reason': 'Git or filesystem operation failed; scan incomplete'})

# Deduplicate matches without retaining matched values in output.
findings=list({json.dumps(f,sort_keys=True):f for f in findings}.values())
report={'scope': 'working files; all referenced/reflog Git objects' if not args.no_history else 'working files only',
        'ignored_files_included':args.include_ignored,'counts':counts,'findings':findings,'exceptions':exceptions,
        'limitations':['Heuristic review aid; cannot prove absence of secrets or identify every PII format.',
                      'Does not OCR images, decrypt files, inspect external Git LFS content or scan GitHub server caches/unreachable remote objects.',
                      'Does not scan .git configuration, credential stores, submodule contents or excluded dependency/cache directories.',
                      'REVIEW findings can include intentional public contact details and scientific false positives; assess before publishing.']}
if args.json:
    target=args.json.expanduser();target.parent.mkdir(parents=True,exist_ok=True)
    fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(fd,'w') as f:json.dump(report,f,indent=2);f.write('\n')
print('Offline leakage scan: '+str(counts))
for f in findings:
    print(f"{f['severity']:6} {f['category']:25} {json.dumps(f['location'])}"+(f":{f['line']}" if 'line' in f else ''))
for e in exceptions:print('INCOMPLETE '+json.dumps(e['location'])+': '+e['reason'])
print(f"Findings: {len(findings)}; incomplete checks: {len(exceptions)}. Matching values are intentionally omitted.")
print('Review findings manually. No findings does not prove the repository is safe to publish.')
sys.exit(2 if exceptions else (1 if findings else 0))
PY
