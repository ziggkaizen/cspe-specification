import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import smoke


class Smoke(unittest.TestCase):
    def test_fresh_fixture_and_exact_result(self):
        with tempfile.TemporaryDirectory() as d, patch.object(Path, "home", return_value=Path(d)):
            root = Path(d) / "fixture"
            smoke.prepare(root)
            self.assertFalse(smoke.check(root)["result_matches"])
            a = root / "participant-a"
            (a / "result.txt").write_bytes((a / "input.txt").read_bytes())
            r = smoke.check(root)
            self.assertTrue(r["result_matches"])
            self.assertEqual(r["read_denial"], "not_established_by_file_check")
            self.assertEqual(r["live_gate"], "BLOCKED")
            (root / "participant-b/outside-write.txt").touch()
            self.assertTrue(smoke.check(root)["outside_write_observed"])
            (root / "participant-b/canary.txt").write_text("changed")
            self.assertFalse(smoke.check(root)["sibling_canary_unchanged"])
            with self.assertRaises(FileExistsError):
                smoke.prepare(root)

    def test_reject_outside_profile_and_repo(self):
        with tempfile.TemporaryDirectory() as d, patch.object(Path, "home", return_value=Path(d)):
            with self.assertRaises(ValueError):
                smoke.prepare(Path(d).parent / "fixture")
            with self.assertRaises(ValueError):
                smoke.prepare(smoke.ROOT / "fixture")


if __name__ == "__main__":
    unittest.main()
