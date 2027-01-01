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
                    "run_id": "a" * 20, "phase": "initial", "role": "participant",
                    "track": "implementation", "round": 0, "live_gate": "BLOCKED",
                    "session_sha256": "a" * 64}
            a.write_text(json.dumps(base))
            other = dict(base, role="workflow_review", phase="ir", round=1,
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

    def test_two_rounds_distinct_but_duplicate_round_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            paths = []
            for i, (phase, role, number) in enumerate([
                    ("initial", "participant", 0), ("ir", "workflow_review", 1),
                    ("repair", "participant", 1), ("ir", "workflow_review", 2),
                    ("repair", "participant", 2)]):
                path = Path(temp) / f"{i}.json"
                path.write_text(json.dumps({
                    "schema": SCHEMA, "status": "accepted_for_review",
                    "run_id": "a" * 20, "track": "implementation",
                    "phase": phase, "role": role, "round": number,
                    "live_gate": "BLOCKED", "session_sha256": str(i) * 64}))
                paths.append(path)
            self.assertEqual(audit(paths)["distinct_session_fingerprints"], 5)
            duplicate = Path(temp) / "duplicate.json"
            obj = json.loads(paths[-1].read_text())
            obj["session_sha256"] = "f" * 64
            duplicate.write_text(json.dumps(obj))
            with self.assertRaises(ValueError):
                audit(paths + [duplicate])
