"""Safety checks for the quick-start launcher; no plotting dependencies required."""
import csv
import importlib.util
from pathlib import Path
import subprocess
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


if __name__ == '__main__':
    unittest.main()
