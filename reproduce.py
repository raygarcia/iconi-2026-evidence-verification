#!/usr/bin/env python3
"""Verify the release and export fresh plots and a summary without editing it."""
import argparse
import csv
import hashlib
import html
import importlib.metadata
import importlib.util
import json
import math
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
ARCHITECTURES = {
    'A': 'Conventional single pass',
    'B': 'Structured single pass',
    'C': 'Six fault specialists; all must pass',
    'D': 'Six general checks; all must pass',
}
CHECKS = [
    ('Snapshot integrity', ['verify_repository.py']),
    ('Benchmark construction', ['phase1/validate_benchmark.py']),
    ('Historical analyses', ['human_adjudication/analyze.py', '--check']),
    ('Post-review correction', ['human_adjudication/analyze_post_review_correction.py', '--check']),
    ('Scope construction', ['human_adjudication/assess_scope_construction.py']),
]


def read_csv(path):
    with path.open(newline='', encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def compare_primary(metrics):
    """Check the newly calculated primary metrics, including confidence limits."""
    archived = read_csv(ROOT / 'phase2/metrics/aggregate_metrics.csv')
    fresh = read_csv(metrics / 'aggregate_metrics.csv')
    if [r['architecture'] for r in fresh] != [r['architecture'] for r in archived]:
        raise ValueError('Recomputed primary architectures differ from the archive.')
    for old, new in zip(archived, fresh):
        if old.keys() != new.keys():
            raise ValueError('Recomputed primary metric columns differ from the archive.')
        for key in old.keys() - {'architecture'}:
            if not math.isclose(float(old[key]), float(new[key]), rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError(f"Recomputed primary metric differs: {old['architecture']} / {key}")


def render_inline(text):
    """Render only the inline constructs emitted by this report, escaping all text."""
    pattern = r'`([^`]+)`|\*\*([^*]+)\*\*|\[([^\]]+)\]\(([^)]+)\)'
    result, position = [], 0
    for match in re.finditer(pattern, text):
        result.append(html.escape(text[position:match.start()]))
        code, bold, label, url = match.groups()
        if code is not None:
            result.append('<code>' + html.escape(code) + '</code>')
        elif bold is not None:
            result.append('<strong>' + html.escape(bold) + '</strong>')
        else:
            result.append('<a href="' + html.escape(url, quote=True) + '">' + html.escape(label) + '</a>')
        position = match.end()
    result.append(html.escape(text[position:]))
    return ''.join(result)


def render_report(lines):
    """Render this report's headings, lists, tables, images and inline formatting."""
    body = []
    in_table = in_list = False
    for line in [*lines, '']:
        if in_table and not line.startswith('|'):
            body.append('</table></div>')
            in_table = False
        if in_list and not line.startswith('- '):
            body.append('</ul>')
            in_list = False
        if line.startswith('|'):
            cells = [c.strip() for c in line.strip('|').split('|')]
            if all(c and set(c) <= {'-', ':'} for c in cells):
                continue
            tag = 'td' if in_table else 'th scope="col"'
            if not in_table:
                body.append('<div class="table-scroll" tabindex="0" role="region" '
                            'aria-label="Results table; scroll horizontally on small screens"><table>')
                in_table = True
            closing = 'td' if tag == 'td' else 'th'
            body.append('<tr>' + ''.join(f'<{tag}>{render_inline(c)}</{closing}>' for c in cells) + '</tr>')
        elif line.startswith('- '):
            if not in_list:
                body.append('<ul>')
                in_list = True
            body.append('<li>' + render_inline(line[2:]) + '</li>')
        elif line.startswith('!['):
            label, path = line[2:].split('](', 1)
            body.append(f'<img src="{html.escape(path[:-1], quote=True)}" '
                        f'alt="{html.escape(label, quote=True)}" loading="lazy">')
        elif line.startswith('#'):
            level = len(line) - len(line.lstrip('#'))
            title = line[level:].strip()
            anchor = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
            body.append(f'<h{level} id="{anchor}">{render_inline(title)}</h{level}>')
        elif line:
            body.append('<p>' + render_inline(line) + '</p>')
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Reproduced ICONI 2026 results</title><style>'
            '*{box-sizing:border-box}body{max-width:1100px;margin:40px auto;padding:0 24px;'
            'font:17px/1.6 system-ui;color:#17394a;background:#fafcfd}'
            'h1,h2,h3{line-height:1.25;overflow-wrap:anywhere}h2{margin-top:2em}'
            '.table-scroll{max-width:100%;overflow-x:auto;margin:20px 0}'
            'table{border-collapse:collapse;min-width:720px;width:100%;font-variant-numeric:tabular-nums}'
            'td,th{padding:12px;text-align:right;border-bottom:1px solid #cbd9df}'
            'th{background:#eaf2f5}td:first-child,th:first-child{text-align:left;min-width:230px}'
            'li{margin:8px 0}code{font-size:.9em;background:#eaf2f5;padding:2px 4px;'
            'overflow-wrap:anywhere}img{display:block;width:100%;height:auto;background:white}'
            'a{color:#08718a;overflow-wrap:anywhere}a:focus-visible,.table-scroll:focus-visible'
            '{outline:3px solid #b56b0c;outline-offset:3px}'
            '@media(max-width:600px){body{margin:24px auto;padding:0 16px;font-size:16px}'
            'h1{font-size:1.8em}td,th{padding:9px}ul{padding-left:22px}}'
            '</style></head><body><main>' + '\n'.join(body) + '</main></body></html>')


def write_summary(destination):
    primary = read_csv(destination / 'metrics/aggregate_metrics.csv')
    sensitivity = json.loads((destination / 'post-review/performance.json').read_text())
    corrected = sensitivity['post_review_corrected_author_labels_n176']
    lines = [
        '# Reproduced ICONI 2026 results', '',
        'The release checks passed. Primary metrics were recalculated from the 2,800 saved '
        'model responses and matched the archived primary table (including confidence limits, '
        'within numerical tolerance). No new model inference or network calls were made.', '',
        '- [Primary results](#primary-experiment-200-claims)',
        '- [Post-review sensitivity](#separate-post-review-sensitivity-176-claims)',
        '- [Plots and downloads](#fresh-plots)', '',
        '## What was evaluated', '',
        'Four verification architectures using one model, **Qwen 3.5 27B Q4_K_M**, '
        'were evaluated on 200 claims derived from 50 fictional source passages. '
        'The source-study measurements are invented fixtures; the model responses '
        'and recorded GPU measurements are actual observations.', '',
        '## Primary experiment: 200 claims', '',
        'Original frozen labels: 50 supported and 150 unsupported claims from 50 synthetic sources. '
        'The plots use this primary analysis unless their captions state otherwise.', '',
        '| Architecture | Accuracy | Balanced accuracy | False acceptance rate | False rejection rate |',
        '| --- | ---: | ---: | ---: | ---: |',
    ]
    for row in primary:
        far = int(row['false_supported']) / int(row['unsupported_n'])
        frr = int(row['false_unsupported']) / int(row['supported_n'])
        lines.append(f"| {row['architecture']} — {ARCHITECTURES[row['architecture']]} | {float(row['accuracy']):.1%} | "
                     f"{float(row['balanced_accuracy']):.1%} | {far:.1%} | {frr:.1%} |")
    lines += ['', '- **Accuracy:** fraction of all claims classified correctly.',
              '- **Balanced accuracy:** average of supported acceptance and unsupported rejection.',
              '- **False acceptance rate (FAR):** unsupported claims accepted / all unsupported claims.',
              '- **False rejection rate (FRR):** supported claims rejected / all supported claims.']
    lines += ['', '### How to read these results', '',
              'C accepted none of the 150 unsupported claims, but rejected 20 of the 50 supported '
              'claims. Its 90% overall accuracy therefore comes with a 40% false rejection rate. '
              'An always-unsupported rule scores 75% accuracy on this class split; balanced '
              'accuracy for that rule is 50%. Zero observed false acceptances is not a guarantee '
              'of zero risk on other claims.', '',
              '## Separate post-review sensitivity: 176 claims', '',
              'This analysis uses 51 supported and 125 unsupported claims after the separately '
              'recorded author correction and exclusion of 24 ambiguous scope items. It does '
              'not replace the frozen primary experiment.', '',
              '| Architecture | Accuracy | Balanced accuracy | False acceptance rate | False rejection rate |',
              '| --- | ---: | ---: | ---: | ---: |']
    for row in corrected:
        lines.append(f"| {row['architecture']} — {ARCHITECTURES[row['architecture']]} | {row['accuracy']:.1%} | "
                     f"{row['balanced_accuracy']:.1%} | {row['FAR']:.1%} | {row['FRR']:.1%} |")
    lines += ['', 'Author-label sensitivity is not independently validated corrected ground truth. '
              'These checks establish file integrity and computational reproducibility, not '
              'independent semantic validation of every label. Results are conditional on this '
              'synthetic benchmark and one model; scope wording ambiguity and template limitations apply.', '',
              '## Fresh plots', '']
    captions = json.loads((destination / 'figures/captions.json').read_text())
    # Preserve the original captions on disk; clarify historical review terminology in the report.
    titles = {
        'fig1_overall_accuracy': 'Overall accuracy',
        'fig2_fault_specific_performance': 'Supported acceptance and fault rejection',
        'fig3_paired_comparisons': 'Paired architecture comparisons',
        'fig4_computational_expenditure': 'Computational expenditure',
        'figS1_specialist_rejections': 'Specialist rejection patterns',
    }
    for name, caption in captions.items():
        if name == 'fig2_fault_specific_performance':
            caption = ('Acceptance of 50 supported claims and rejection of 25 claims in each fault '
                       'class, using original frozen labels. All 25 scope examples were flagged '
                       'for wording ambiguity in the archived assistant-authored review; this '
                       'was not independent per-item semantic validation. Scope-exclusion '
                       'sensitivity is reported separately.')
        lines += [f'### {titles[name]}', '', f'![{titles[name]}](figures/{name}.png)', '', caption, '',
                  f'[Download PNG](figures/{name}.png) · [Download PDF](figures/{name}.pdf) · [Download SVG](figures/{name}.svg)', '']
    lines += ['## Output files', '',
              '- `metrics/`: freshly recomputed primary metrics, paired comparisons and resource accounting.',
              '- `figures/`: five figures, each in PNG, PDF and SVG, plus original captions and a figure manifest.',
              '- `historical/`: seven regenerated historical sensitivity files.',
              '- `post-review/`: four regenerated post-review sensitivity files.',
              '- `reproduction.log`: check and generation output.',
              '- `provenance.json`: input hashes, software versions and comparison tolerance.', '']
    markdown = '\n'.join(lines)
    (destination / 'SUMMARY.md').write_text(markdown, encoding='utf-8')
    (destination / 'SUMMARY.html').write_text(render_report(lines), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=ROOT.parent / 'iconi-reproduced-results',
                        help='New folder outside the repository (default: ../iconi-reproduced-results)')
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        parser.error('Python 3.10 or newer is required.')
    if sys.flags.optimize:
        parser.error('Run without -O; the archived checks require Python assertions.')
    destination = args.output_dir.expanduser().resolve()
    if destination == ROOT or ROOT in destination.parents:
        parser.error('Choose an output folder outside the repository to preserve the archive.')
    if destination.exists():
        parser.error('Output folder already exists; choose a new --output-dir. Nothing was overwritten.')
    missing = [name for name in ('numpy', 'scipy', 'matplotlib')
               if importlib.util.find_spec(name) is None]
    if missing:
        parser.error('Missing ' + ', '.join(missing) + '. Install with: '
                     f'{sys.executable} -m pip install -r requirements-reproduce.txt')
    manifest_bytes = (ROOT / 'MANIFEST.json').read_bytes()
    manifest = json.loads(manifest_bytes)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.iconi-reproduce-', dir=destination.parent) as temporary:
        staging = Path(temporary)
        workspace = staging / 'workspace'
        exported = staging / 'results'
        exported.mkdir()
        environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1',
                       'MPLCONFIGDIR': str(staging / 'matplotlib'), 'MPLBACKEND': 'Agg'}
        log = []

        def run(label, arguments, cwd=ROOT):
            print(label + '...', flush=True)
            result = subprocess.run([sys.executable, '-B', *map(str, arguments)], cwd=cwd,
                                    env=environment, text=True, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT)
            log.append(label + '\n' + result.stdout)
            if result.returncode:
                raise RuntimeError(label + ' failed:\n' + result.stdout +
                                   '\nUse a clean checkout for snapshot/input failures. For calculation or plotting '
                                   'errors, check the active environment and requirements-reproduce.txt. '
                                   'No completed output folder was published.')

        for label, arguments in CHECKS:
            run(label, arguments)
        run('Exporting historical sensitivity',
            ['human_adjudication/analyze.py', '--output-dir', exported / 'historical'])
        run('Exporting post-review sensitivity',
            ['human_adjudication/analyze_post_review_correction.py', '--output-dir', exported / 'post-review'])
        # Copy only manifest-listed files; never mutate frozen scripts or source data.
        for name in manifest['sha256']:
            target = workspace / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)
        shutil.rmtree(workspace / 'phase2/metrics', ignore_errors=True)
        run('Recalculating primary metrics', ['phase2/scripts/analyze_experiment.py', '--final'], workspace)
        compare_primary(workspace / 'phase2/metrics')
        # Remove archived figure copies so every exported figure must be generated anew.
        shutil.rmtree(workspace / 'phase2/figures', ignore_errors=True)
        run('Drawing five figures', ['phase2/scripts/make_figures.py'], workspace)
        shutil.copytree(workspace / 'phase2/metrics', exported / 'metrics')
        shutil.copytree(workspace / 'phase2/figures', exported / 'figures')
        write_summary(exported)
        run('Rechecking original snapshot', ['verify_repository.py'])
        if (ROOT / 'MANIFEST.json').read_bytes() != manifest_bytes:
            raise RuntimeError('Snapshot manifest changed during reproduction; rerun with stable inputs.')
        (exported / 'reproduction.log').write_text('\n'.join(log), encoding='utf-8')
        provenance = {
            'python': sys.version,
            'packages': {name: importlib.metadata.version(name) for name in ('numpy', 'scipy', 'matplotlib')},
            'snapshot_manifest_sha256': hashlib.sha256(manifest_bytes).hexdigest(),
            'input_sha256': manifest['sha256'],
            'new_inference_calls': 0, 'network_calls': 0,
            'primary_metrics_match_archive': True,
            'primary_metric_comparison_relative_and_absolute_tolerance': 1e-12,
            'original_snapshot_verified_before_and_after': True,
        }
        (exported / 'provenance.json').write_text(json.dumps(provenance, indent=2) + '\n', encoding='utf-8')
        if destination.exists():
            raise FileExistsError('Output folder appeared during the run; refusing to overwrite it.')
        exported.rename(destination)
    print(f'PASS: fresh plots and results written to {destination}\nOpen {destination / "SUMMARY.html"}')


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, ValueError, OSError) as error:
        sys.exit(str(error))
