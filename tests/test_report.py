import tempfile
import unittest
from pathlib import Path

from diskrep.report import collect_report, directory_usage


class DirectoryUsageTest(unittest.TestCase):
    def test_counts_regular_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'a').mkdir()
            (root / 'a' / 'one.txt').write_bytes(b'x' * 10)
            (root / 'a' / 'nested').mkdir()
            (root / 'a' / 'nested' / 'two.txt').write_bytes(b'y' * 5)
            usage = directory_usage(root / 'a')
            self.assertEqual(usage.bytes, 15)
            self.assertEqual(usage.files, 2)


class CollectReportTest(unittest.TestCase):
    def test_filters_and_sorts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, size in [('small', 5), ('big', 20), ('mid', 10)]:
                (root / name).mkdir()
                (root / name / 'data.bin').write_bytes(b'x' * size)
            report = collect_report(root, top=2, min_bytes=8)
            paths = [entry['path'] for entry in report['entries']]
            self.assertEqual(paths, [str(root / 'big'), str(root / 'mid')])

    def test_skips_symlinked_child(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            real = root / 'real'
            real.mkdir()
            (real / 'data.bin').write_bytes(b'z' * 8)
            (root / 'link').symlink_to(real, target_is_directory=True)
            report = collect_report(root)
            paths = [entry['path'] for entry in report['entries']]
            self.assertEqual(paths, [str(real)])

    def test_empty_root_returns_no_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = collect_report(Path(tmp))
            self.assertEqual(report['entries'], [])
