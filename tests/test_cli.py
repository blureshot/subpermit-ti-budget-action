import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Tests(unittest.TestCase):
    def run_file(self, data, expected, ext="csv", options=()):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ("sample input." + ext)
            path.write_text(data, encoding="utf8")
            out = Path(tmp) / "outputs"
            result = subprocess.run(
                [sys.executable, str(ROOT / "check.py"), *options, str(path)],
                check=False,
                capture_output=True,
                text=True,
                env={**os.environ, "GITHUB_OUTPUT": str(out)},
            )
            self.assertEqual(
                result.returncode, int(bool(expected)), result.stdout + result.stderr
            )
            self.assertEqual(out.read_text().strip(), f"errors={expected}")

    def test_valid(self):
        self.run_file((ROOT / "tests/sample.csv").read_text(), 0)

    def test_empty(self):
        self.run_file("", 1)

    def test_missing(self):
        self.run_file("permit_id,address,valuation\nA,B,", 1, options=[])

    def test_columns(self):
        self.run_file("id,address,valuation\nA,B,1", 1, options=[])

    def test_cap(self):
        self.run_file("permit_id,address,valuation\nA,B,10000001", 1, options=[])

    def test_custom(self):
        self.run_file(
            "permit_id,address,valuation\nA,B,5", 1, options=["--max-valuation", "4"]
        )

    def test_negative(self):
        self.run_file("permit_id,address,valuation\nA,B,-2", 1, options=[])

    def test_zero(self):
        self.run_file("permit_id,address,valuation\nA,B,0", 1, options=[])
