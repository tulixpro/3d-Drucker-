import tempfile
import unittest
from pathlib import Path
from novaprint.core import validate_profile, save_profile, sha256_file

GOOD = {
    "name": "PLA Standard", "layer_height_mm": 0.2, "nozzle_temp_c": 0,
    "bed_temp_c": 0, "print_speed_mm_s": 40, "infill_percent": 20,
    "fan_percent": 100, "hotend_fan_percent": 100,
    "electronics_fan_percent": 50, "filament_diameter_mm": 1.75
}

class CoreTests(unittest.TestCase):
    def test_valid_profile(self):
        self.assertEqual(validate_profile(GOOD), [])

    def test_rejects_bad_fan_range(self):
        bad = dict(GOOD, fan_percent=140)
        self.assertTrue(validate_profile(bad))

    def test_rejects_missing_name(self):
        bad = dict(GOOD, name="")
        self.assertTrue(validate_profile(bad))

    def test_save_and_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "profile.json"
            save_profile(p, GOOD)
            self.assertTrue(p.exists())
            self.assertEqual(len(sha256_file(p)), 64)

if __name__ == "__main__":
    unittest.main()
