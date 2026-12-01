import contextlib
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from vibronic_bench.cli import main, read_scan


class ReportTests(unittest.TestCase):
    def test_default_then_custom_replay(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with contextlib.redirect_stdout(io.StringIO()):
                main(["--out", str(root)])
                main(["--scan", str(root/"scan.csv"), "--system", "<sample>", "--method", "RHF/FCI",
                      "--out", str(root/"replay")])
            reference = json.loads((root/"report.json").read_text())
            replay = json.loads((root/"replay"/"report.json").read_text())
            self.assertEqual(replay["learning"], reference["learning"])
            self.assertEqual(replay["scan_sha256"], hashlib.sha256((root/"scan.csv").read_bytes()).hexdigest())
            html = (root/"replay"/"index.html").read_text()
            self.assertNotIn("__REPORT_JSON__", html)
            self.assertNotIn("<sample>", html)
            self.assertIn("application/json", html)

    def test_malformed_csv(self):
        for raw in ("a,b,c\n", "distance_angstrom,baseline_eh,reference_eh\n1,2,oops\n"):
            with self.assertRaises(ValueError):
                read_scan(raw)

    def test_custom_provenance_required(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            main(["--scan", "sample.csv"])

