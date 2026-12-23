"""Safety checks for the quick-start launcher; no plotting dependencies required."""
import csv
from html.parser import HTMLParser
import importlib.util
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('reproduce', ROOT / 'reproduce.py')
reproduce = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reproduce)


class ReproductionSafetyTests(unittest.TestCase):
    def launch(self, path):
        return subprocess.run([sys.executable, '-B', str(ROOT / 'reproduce.py'),
                               '--output-dir', str(path)], capture_output=True, text=True)

    def test_existing_output_is_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            sentinel = Path(folder) / 'keep.txt'
            sentinel.write_text('existing results')
            result = self.launch(folder)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('already exists', result.stderr)
            self.assertEqual(sentinel.read_text(), 'existing results')
            self.assertEqual(list(Path(folder).iterdir()), [sentinel])

    def test_output_inside_archive_is_rejected(self):
        result = self.launch(ROOT / 'must-not-be-created')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('outside the repository', result.stderr)
        self.assertFalse((ROOT / 'must-not-be-created').exists())

    def test_symlink_into_archive_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            link = Path(folder) / 'archive'
            link.symlink_to(ROOT, target_is_directory=True)
            result = self.launch(link / 'must-not-be-created')
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('outside the repository', result.stderr)

    def test_changed_primary_metric_is_rejected(self):
        rows = reproduce.read_csv(ROOT / 'phase2/metrics/aggregate_metrics.csv')
        rows[0]['accuracy'] = '0.5'
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'aggregate_metrics.csv'
            with path.open('w', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            with self.assertRaisesRegex(ValueError, 'primary metric differs'):
                reproduce.compare_primary(Path(folder))

    def test_report_has_semantic_formatting_and_escaped_text(self):
        report = reproduce.render_report([
            '# Results', '', '- **Metric:** `x < y`', '',
            '| Method | Score |', '| --- | ---: |', '| A | 86% |', '',
            '[Download PDF](figures/example.pdf)',
        ])
        self.assertIn('<ul><li>', report.replace('\n', ''))
        self.assertIn('<strong>Metric:</strong>', report)
        self.assertIn('<code>x &lt; y</code>', report)
        self.assertIn('<th scope="col">Method</th>', report)
        self.assertIn('<a href="figures/example.pdf">Download PDF</a>', report)
        self.assertNotIn('**', report)

    def test_summary_contains_names_limits_and_all_downloads(self):
        class ReportParser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.links, self.images = [], []

            def handle_starttag(self, tag, attrs):
                attributes = dict(attrs)
                if tag == 'a':
                    self.links.append(attributes['href'])
                if tag == 'img':
                    self.images.append(attributes['src'])

        with tempfile.TemporaryDirectory() as folder:
            destination = Path(folder)
            for source, target in [
                ('phase2/metrics/aggregate_metrics.csv', 'metrics/aggregate_metrics.csv'),
                ('human_adjudication/post_review_results/performance.json', 'post-review/performance.json'),
                ('phase2/figures/captions.json', 'figures/captions.json'),
            ]:
                output = destination / target
                output.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / source, output)
            reproduce.write_summary(destination)
            report = (destination / 'SUMMARY.html').read_text()
            markdown = (destination / 'SUMMARY.md').read_text()
            parsed = ReportParser()
            parsed.feed(report)
            for name in reproduce.ARCHITECTURES.values():
                self.assertIn(name, report)
            self.assertIn('Qwen 3.5 27B', report)
            self.assertIn('not independently validated corrected ground truth', report)
            self.assertEqual(len(parsed.images), 5)
            for extension in ('.png', '.pdf', '.svg'):
                self.assertEqual(sum(link.endswith(extension) for link in parsed.links), 5)
            self.assertIn('\n\n- **Accuracy:**', markdown)
            self.assertIn('<strong>Accuracy:</strong>', report)


if __name__ == '__main__':
    unittest.main()
