import json, subprocess, sys, unittest
from pathlib import Path
from hndl_clock.model import Asset, assess, interpolate_cdf
from hndl_clock.io import load_assets, parse_curve

EX = Path(__file__).resolve().parents[1] / "examples" / "inventory.csv"


class T(unittest.TestCase):
    def test_mosca_exposed(self):
        r = assess(Asset("a", 10, 5, "rsa"), scenarios=[12])
        self.assertTrue(r.scenarios[0][1]); self.assertEqual(r.start_by, -3); self.assertEqual(r.status, "CRITICAL")

    def test_mosca_safe(self):
        r = assess(Asset("a", 1, 2, "ecdh"), scenarios=[12])
        self.assertFalse(r.scenarios[0][1]); self.assertEqual(r.status, "LOW")

    def test_symmetric_not_exposed(self):
        self.assertEqual(assess(Asset("b", 50, 5, "aes-256"), [5]).status, "SAFE-ALGO")

    def test_curve(self):
        c = parse_curve("5:0.1,15:0.5")
        self.assertAlmostEqual(interpolate_cdf(c, 10), 0.3)
        self.assertAlmostEqual(interpolate_cdf(c, 30), 0.5)
        self.assertAlmostEqual(interpolate_cdf(c, 2.5), 0.05)
        with self.assertRaises(ValueError): interpolate_cdf([(5, 0.5), (10, 0.2)], 7)

    def test_load_and_cli(self):
        self.assertEqual(len(load_assets(str(EX))), 4)
        p = subprocess.run([sys.executable, "-m", "hndl_clock.cli", str(EX), "--crqc-years", "10,20", "--format", "json", "--fail-on", "critical"], capture_output=True, text=True)
        data = json.loads(p.stdout); self.assertEqual(data[0]["name"], "patient-records-archive"); self.assertEqual(p.returncode, 1)

    def test_negative_rejected(self):
        with self.assertRaises(ValueError): assess(Asset("x", -1, 1), [5])


if __name__ == "__main__":
    unittest.main()
