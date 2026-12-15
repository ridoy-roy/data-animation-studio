import csv
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1] / "projects" / "logistics-operating-margins"

def load_module(name):
    spec = importlib.util.spec_from_file_location(name, PROJECT / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

class LogisticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.validator = load_module("validate")
        cls.renderers = [load_module("render_editorial"), load_module("render_reach")]

    def test_data_and_audit(self):
        self.assertEqual(self.validator.validate(), {"observations": 100, "audit_rows": 100})

    def test_corrupted_margin_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows = self.validator.load(PROJECT / "Logistics_Margin_Data.csv")
            rows[0]["margin_pct"] = "99.9"
            path = Path(tmp) / "bad.csv"
            with path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            with self.assertRaises(ValueError):
                self.validator.validate(path)

    def test_every_reported_year_and_render(self):
        for mod in self.renderers:
            for j, year in enumerate(mod.years):
                idx = next(n for n, st in enumerate(mod.states) if st[0] == j and st[2])
                self.assertEqual(mod.states[idx][3], mod.data[year])
                self.assertEqual(mod.frame(idx).size, (1080, 1350))
            self.assertEqual(len(mod.states), 1245)
            for st in mod.states:
                self.assertEqual(len(set(st[4])), 10)
                self.assertLessEqual(st[5], min(st[3].values()))
                self.assertGreaterEqual(st[6] + 1e-9, max(st[3].values()))

    def test_snapshot_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / "snapshot.png"
            subprocess.run([sys.executable, str(PROJECT / "render_editorial.py"), "--snapshot", "2025", "--output", str(image)], check=True, capture_output=True)
            self.assertGreater(image.stat().st_size, 1000)

if __name__ == "__main__":
    unittest.main()
