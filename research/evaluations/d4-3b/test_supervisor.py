import sys
import tempfile
import unittest
from pathlib import Path
from supervisor import run_bounded


class SupervisorTests(unittest.TestCase):
    def call(self, root, code, timeout=3):
        return run_bounded(
            [sys.executable, "-c", code], cwd=root,
            stdout_file=Path(root) / "out.txt",
            stderr_file=Path(root) / "err.txt",
            timeout_seconds=timeout)

    def test_success_and_private_capture(self):
        with tempfile.TemporaryDirectory() as root:
            report = self.call(root, "print('SENSITIVE')")
            self.assertEqual(report["status"], "completed")
            self.assertNotIn("SENSITIVE", str(report))
            self.assertEqual(report["exit_code"], 0)
            self.assertEqual((Path(root) / "out.txt").read_text().strip(), "SENSITIVE")
            self.assertEqual(report["live_gate"], "BLOCKED")

    def test_nonzero_exit(self):
        with tempfile.TemporaryDirectory() as root:
            report = self.call(root, "raise SystemExit(7)")
            self.assertEqual(report["status"], "process_error")
            self.assertEqual(report["exit_code"], 7)

    def test_timeout_stops_local_process(self):
        with tempfile.TemporaryDirectory() as root:
            report = self.call(root, "import time;time.sleep(20)", timeout=0.2)
            self.assertEqual(report["status"], "timeout")
            self.assertTrue(report["cancel_attempted"])
            self.assertLess(report["elapsed_seconds"], 15)
            self.assertEqual(report["agy_remote_cancellation"], "unverified")

    def test_reject_overwrite_and_zero_timeout(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(ValueError):
                self.call(root, "print(1)", timeout=0)
            (Path(root) / "out.txt").write_text("existing")
            with self.assertRaises(ValueError):
                self.call(root, "print(1)")
