import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from netconfig_audit.core import audit, load_devices, markdown


ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "inventory.json"


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.payload = json.loads(DEMO.read_text(encoding="utf-8"))

    def test_demo_summary(self):
        result = audit(load_devices(self.payload))
        self.assertEqual(result["summary"], {
            "devices": 3, "checks": 15, "passed": 10, "failed": 5,
            "devices_with_findings": 2,
        })

    def test_exact_failing_rules(self):
        result = audit(load_devices(self.payload))
        failed = {r["name"]: {x["id"] for x in r["checks"] if x["status"] == "FAIL"}
                  for r in result["devices"]}
        self.assertEqual(failed, {
            "core-sw-01": set(),
            "branch-fw-01": {"TIME-01", "LOG-01"},
            "access-sw-02": {"MGMT-01", "SNMP-01", "BACKUP-01"},
        })

    def test_duplicate_ntp_names_do_not_count_as_two(self):
        self.payload["devices"][0]["ntp_servers"] = ["NTP-A.example.", "ntp-a.example"]
        checks = audit(load_devices(self.payload))["devices"][0]["checks"]
        self.assertEqual({c["id"] for c in checks if c["status"] == "FAIL"}, {"TIME-01"})

    def test_schema_version_must_be_an_integer(self):
        self.payload["schema_version"] = True
        with self.assertRaisesRegex(ValueError, "schema_version"):
            load_devices(self.payload)

    def test_missing_and_invalid_fields(self):
        for key, value in (("config_backup_enabled", "true"), ("ntp_servers", "ntp.example"),
                           ("syslog_targets", ["..."]), ("snmp_version", "other")):
            with self.subTest(key=key):
                payload = copy.deepcopy(self.payload)
                payload["devices"][0][key] = value
                with self.assertRaisesRegex(ValueError, key):
                    load_devices(payload)
        del self.payload["devices"][0]["management_protocols"]
        with self.assertRaisesRegex(ValueError, "management_protocols"):
            load_devices(self.payload)

    def test_duplicate_device_names_are_rejected(self):
        self.payload["devices"][1]["name"] = "CORE-SW-01"
        with self.assertRaisesRegex(ValueError, "unique"):
            load_devices(self.payload)

    def test_markdown_escapes_device_text(self):
        self.payload["devices"][0]["name"] = "demo|<asset>"
        result = markdown(audit(load_devices(self.payload)))
        self.assertIn("demo&#124;&#60;asset&#62;", result)
        self.assertNotIn("<asset>", result)

    def run_cli(self, path, *args):
        return subprocess.run(
            [sys.executable, "-m", "netconfig_audit", str(path), *args],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=False,
        )

    def test_cli_returns_one_for_findings_and_writes_json(self):
        result = self.run_cli(DEMO, "--format", "json")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "")
        self.assertEqual(json.loads(result.stdout)["summary"]["failed"], 5)

    def test_cli_returns_zero_for_compliant_inventory(self):
        self.payload["devices"] = self.payload["devices"][:1]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "inventory.json"
            path.write_text(json.dumps(self.payload), encoding="utf-8")
            result = self.run_cli(path)
        self.assertEqual(result.returncode, 0)
        self.assertIn("**Failed:** 0", result.stdout)

    def test_cli_returns_two_for_invalid_input(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "inventory.json"
            path.write_text("{", encoding="utf-8")
            for candidate in (path, Path(directory) / "missing.json"):
                with self.subTest(candidate=candidate.name):
                    result = self.run_cli(candidate)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertIn("Invalid input:", result.stderr)


if __name__ == "__main__":
    unittest.main()
