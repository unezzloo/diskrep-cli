import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from diskrep.cli import main


class CliTest(unittest.TestCase):
    def test_schema_flag_prints_schema(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = main(['--schema'])
        self.assertEqual(code, 0)
        data = json.loads(out.getvalue())
        self.assertEqual(data['title'], 'diskrep report')

    def test_missing_root_returns_two(self):
        err = io.StringIO()
        with redirect_stderr(err):
            code = main(['/definitely/not/a/real/diskrep/path'])
        self.assertEqual(code, 2)
        self.assertIn('does not exist', err.getvalue())

    def test_reports_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cache').mkdir()
            (root / 'cache' / 'blob.bin').write_bytes(b'x' * 12)
            out = io.StringIO()
            with redirect_stdout(out):
                code = main([str(root), '--top', '3', '--min-mb', '0'])
            self.assertEqual(code, 0)
            report = json.loads(out.getvalue())
            self.assertEqual(len(report['entries']), 1)
            self.assertEqual(report['entries'][0]['path'], str(root / 'cache'))

    def test_rejects_zero_top(self):
        err = io.StringIO()
        with redirect_stderr(err):
            with self.assertRaises(SystemExit):
                main(['.', '--top', '0'])
        self.assertIn('--top must be at least 1', err.getvalue())
