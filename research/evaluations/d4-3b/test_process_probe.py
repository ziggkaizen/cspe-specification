import os
import unittest
from process_probe import probe


@unittest.skipUnless(os.name == "nt", "native Windows only")
class ProcessTreeTests(unittest.TestCase):
    def test_synthetic_tree_termination(self):
        result = probe()
        self.assertTrue(result["synthetic_tree_gone"], result)
        self.assertEqual(result["kill_exit"], 0)
        self.assertEqual(result["agy_cancellation"], "unverified")
        self.assertEqual(result["live_gate"], "BLOCKED")
