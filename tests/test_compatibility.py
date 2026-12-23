import unittest
from unittest.mock import patch

from novaprint.compatibility import list_profiles, get_profile, supported_protocols
from novaprint.protocols import probe_network_printer


class CompatibilityTests(unittest.TestCase):
    def test_builtin_profiles_exist(self):
        profiles = list_profiles()
        self.assertGreaterEqual(len(profiles), 18)
        self.assertIsNotNone(get_profile("generic-marlin"))
        self.assertIsNotNone(get_profile("generic-klipper"))
        self.assertIsNotNone(get_profile("generic-octoprint"))

    def test_search_is_case_insensitive(self):
        self.assertTrue(list_profiles("CREALITY"))
        self.assertTrue(list_profiles("moonraker"))
        self.assertTrue(list_profiles("voron"))

    def test_protocols_include_read_only_hosts(self):
        protocols = supported_protocols()
        self.assertIn("marlin_serial", protocols)
        self.assertIn("moonraker_http", protocols)
        self.assertIn("octoprint_http", protocols)

    def test_probe_rejects_unreachable_endpoint_without_crashing(self):
        results = probe_network_printer("http://127.0.0.1:1", timeout=0.1)
        self.assertEqual(len(results), 3)
        self.assertTrue(all(not result.detected for result in results))

    @patch("novaprint.protocols._get_json")
    def test_probe_recognizes_all_three_read_only_apis(self, get_json):
        get_json.side_effect = [
            {"result": {"state": "ready"}},
            {"status": "I", "coords": {}, "temps": {}},
            {"server": "1.10.0", "api": "0.1"},
        ]
        results = probe_network_printer("http://printer.local")
        self.assertEqual([r.protocol for r in results],
                         ["moonraker", "reprapfirmware", "octoprint"])
        self.assertTrue(all(r.detected for r in results))

    @patch("novaprint.protocols._get_json")
    def test_octoprint_key_is_only_passed_to_request(self, get_json):
        get_json.side_effect = [
            OSError("offline"), OSError("offline"), {"server": "1.10.0"}
        ]
        probe_network_printer("http://printer.local", octoprint_api_key="temporary-key")
        self.assertEqual(get_json.call_args_list[-1].args[1], "/api/version")
        self.assertEqual(get_json.call_args_list[-1].args[3], {"X-Api-Key": "temporary-key"})


if __name__ == "__main__":
    unittest.main()
