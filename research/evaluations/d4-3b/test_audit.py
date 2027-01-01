import json
import tempfile
import unittest
from pathlib import Path

from audit import audit
from controller import SCHEMA


class AuditTests(unittest.TestCase):
    def test_distinct_sessions(self):
        with tempfile.TemporaryDirectory() as temp:
            a = Path(temp) / "a.json"
            b = Path(temp) / "b.json"
            base = {"schema": SCHEMA, "status": "accepted_for_review",
                    "run_id": "case-1", "phase": "initial", "role": "participant",
                    "session_sha256": "a" * 64}
            a.write_text(json.dumps(base))
            other = dict(base, role="workflow_review", phase="ir",
                         session_sha256="b" * 64)
            b.write_text(json.dumps(other))
            summary = audit([a, b])
            self.assertEqual(summary["distinct_session_fingerprints"], 2)
            self.assertEqual(summary["live_gate"], "BLOCKED")
            other["session_sha256"] = base["session_sha256"]
            b.write_text(json.dumps(other))
            with self.assertRaises(ValueError):
                audit([a, b])

    def test_unknown_or_quarantined(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "receipt.json"
            p.write_text(json.dumps({"schema": SCHEMA, "status": "quarantined"}))
            with self.assertRaises(ValueError):
                audit([p])
            with self.assertRaises(ValueError):
                audit([])
