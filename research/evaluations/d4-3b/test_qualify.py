import json
import subprocess
import unittest
from unittest.mock import Mock

import qualify


class QualificationTests(unittest.TestCase):
    def test_exact_allowlist_and_redaction(self):
        run = Mock(side_effect=[
            subprocess.CompletedProcess([], 0, "1.6.7", ""),
            subprocess.CompletedProcess([], 0, "--print --sandbox", "SECRET_PATH"),
            subprocess.CompletedProcess([], 0, "--process-per-session", ""),
            subprocess.CompletedProcess([], 0, "--json", ""),
            subprocess.CompletedProcess([], 0, "SECRET_CONFIG", ""),
            subprocess.CompletedProcess([], 0, "SECRET_ACCOUNT", ""),
        ])
        report = qualify.collect(run)
        self.assertEqual([c.args[0] for c in run.call_args_list], [
            ["agy", "--version"], ["agy", "--help"], ["agy", "help", "acp"],
            ["agy", "help", "usage"], ["agy", "help", "mcp"],
            ["agy", "help", "models"],
        ])
        self.assertTrue(report["expected_version_match"])
        self.assertTrue(report["checks"]["main"]["flags"]["--print"])
        self.assertFalse(report["checks"]["main"]["flags"]["--print-timeout"])
        self.assertNotIn("SECRET", json.dumps(report))
        self.assertEqual(report["live_gate"], "BLOCKED")

    def test_failure_and_timeout(self):
        run = Mock(side_effect=[
            OSError("SECRET"), subprocess.TimeoutExpired("agy", 15),
            *[subprocess.CompletedProcess([], 1, "--json", "SECRET")] * 4,
        ])
        report = qualify.collect(run)
        self.assertFalse(report["expected_version_match"])
        self.assertTrue(all(not c["ok"] for c in report["checks"].values()))
        self.assertFalse(report["checks"]["usage"]["flags"]["--json"])
        self.assertNotIn("SECRET", json.dumps(report))

    def test_version_and_flag_boundaries(self):
        run = Mock(side_effect=[
            subprocess.CompletedProcess([], 0, "1.6.8", ""),
            subprocess.CompletedProcess([], 0, "--print-timeout --sandbox-extra", ""),
            *[subprocess.CompletedProcess([], 0, "", "")] * 4,
        ])
        report = qualify.collect(run)
        self.assertFalse(report["expected_version_match"])
        flags = report["checks"]["main"]["flags"]
        self.assertFalse(flags["--print"])
        self.assertFalse(flags["--sandbox"])
        self.assertTrue(flags["--print-timeout"])


if __name__ == "__main__":
    unittest.main()
