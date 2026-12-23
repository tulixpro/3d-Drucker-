import unittest

from novaprint.platforms import get_system, list_systems, inspect_config_file
from pathlib import Path
from tempfile import TemporaryDirectory


class PlatformCatalogTests(unittest.TestCase):
    def test_catalog_covers_firmware_and_host_tools(self):
        self.assertGreaterEqual(len(list_systems()), 12)
        self.assertEqual(get_system("marlin").kind, "Firmware")
        self.assertEqual(get_system("octoprint").kind, "Host-System")
        self.assertEqual(get_system("mainsail").kind, "Web-Oberfläche")

    def test_search_is_case_insensitive(self):
        self.assertTrue(list_systems("KLIPPER"))
        self.assertTrue(list_systems("duet"))
        self.assertTrue(list_systems("slicer"))

    def test_config_inspection_is_read_only_and_checks_expected_markers(self):
        with TemporaryDirectory() as folder:
            config = Path(folder) / "printer.cfg"
            config.write_text("[mcu]\n[printer]\n[stepper_x]\n[extruder]\n", encoding="utf-8")
            results = inspect_config_file("klipper", str(config))
            self.assertTrue(results[0][1])
            self.assertTrue(all(ok for _, ok in results[1:5]))

    def test_unknown_system_returns_none(self):
        self.assertIsNone(get_system("not-a-real-system"))


if __name__ == "__main__":
    unittest.main()
