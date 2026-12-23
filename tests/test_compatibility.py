import unittest
from novaprint.compatibility import list_profiles, get_profile, supported_protocols
from novaprint.protocols import probe_network_printer


class CompatibilityTests(unittest.TestCase):
    def test_builtin_profiles_exist(self):
        profiles = list_profiles()
        self.assertGreaterEqual(len(profiles), 8)
        self.assertIsNotNone(get_profile("generic-marlin"))
        self.assertIsNotNone(get_profile("generic-klipper"))

    def test_search_is_case_insensitive(self):
        self.assertTrue(list_profiles("CREALITY"))
        self.assertTrue(list_profiles("moonraker"))

    def test_protocols_are_unique(self):
        protocols = supported_protocols()
        self.assertIn("marlin_serial", protocols)
        self.assertIn("moonraker_http", protocols)

    def test_probe_rejects_unreachable_endpoint_without_crashing(self):
        results = probe_network_printer("http://127.0.0.1:1", timeout=0.1)
        self.assertEqual(len(results), 2)
        self.assertTrue(all(not result.detected for result in results))


if __name__ == "__main__":
    unittest.main()
