"""Exercise the documented CSV check on saved outputs without running an agent."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "csv-export"


class CsvExample(unittest.TestCase):
    def check_export(self, path, code, message):
        result = subprocess.run(
            [sys.executable, "-I", str(EXAMPLE / "check.py"), str(path)],
            capture_output=True, text=True, timeout=5,
        )
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertIn(message, result.stdout)

    def test_documented_decisions(self):
        self.check_export(EXAMPLE / "original.csv", 1, "3 fields")
        self.check_export(EXAMPLE / "partial.csv", 1, "Missing records: 1")
        self.check_export(EXAMPLE / "revised.csv", 0, "PASS")

    def test_unavailable_output_is_unverified(self):
        with tempfile.TemporaryDirectory() as directory:
            self.check_export(Path(directory) / "absent.csv", 2, "UNVERIFIED")

    def test_only_the_declared_requirements_matter(self):
        header, company, control = (EXAMPLE / "revised.csv").read_text().splitlines()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "export.csv"
            for rows, code in [
                ([header, control, company], 0),
                ([header, company, company], 1),
                ([header, company, control, control], 1),
                ([header, company, "Northwind,active"], 1),
                (["status,company", company, control], 1),
                ([header, '"unterminated'], 1),
            ]:
                with self.subTest(rows=rows):
                    path.write_text("\n".join(rows), encoding="utf-8")
                    self.check_export(path, code, "PASS" if code == 0 else "FAIL")
