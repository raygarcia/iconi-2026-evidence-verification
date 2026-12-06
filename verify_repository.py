"""Read-only snapshot verification; no model calls or network access."""
import hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parent
manifest=json.loads((root/'MANIFEST.json').read_text())
errors=[name for name,digest in manifest['sha256'].items() if not (root/name).is_file() or hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest]
if errors:raise SystemExit('Snapshot differs: '+', '.join(errors))
print(f"PASS: {len(manifest['sha256'])} snapshot files match; no inference or network access.")
