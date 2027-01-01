import json
from pathlib import Path
import tempfile
import unittest

from controller import ingest, prepare, validate_kit, digest
from agy_evidence import FIELDS
from controller import pilot


def stream(tool=False, result=True):
    events = [{"event": "init", "conversation_id": "private-session",
               "init": {"model": "gemini-4-neon"}}]
    if tool:
        for state in ("ACTIVE", "ERROR"):
            events.append({"event": "step_update", "step_update": {
                "conversation_id": "private-session", "step_type": "tool",
                "step_index": 2, "state": state}})
    if result:
        events.append({"event": "result", "result": {
            "conversation_id": "private-session", "status": "SUCCESS",
            "response": "safe-result", "duration_seconds": 1.2,
            "num_turns": 1, "usage": dict(zip(FIELDS, (30, 4, 2, 0, 34)))}})
    return ("\n".join(json.dumps(x) for x in events) + "\n").encode()


class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.draft = pilot.prepare(self.root / "draft", 4129, "agent-reduced")
        self.schedule = pilot.read(self.draft / "allocation-key.json")
        self.run_id = self.schedule[0]["run_id"]

    def test_full_schedule_and_exact_private_bundle(self):
        root, schedule, manifest = validate_kit(self.draft)
        self.assertEqual(len(schedule), 18)
        self.assertEqual({x["track"] for x in schedule},
                         {"interpretation", "implementation"})
        output = self.root / "request"
        receipt = prepare(self.draft, self.run_id, output)
        self.assertEqual(receipt["live_gate"], "BLOCKED")
        private = pilot.read(output / "private-request.json")
        self.assertEqual(digest(private["prompt"].encode()), private["prompt_sha256"])
        self.assertNotIn("allocation-key.json", private["prompt"])
        self.assertNotIn("oracle.py", private["file_sha256"])
        self.assertEqual(private["operator_status"], "not_dispatched")
        with self.assertRaises(ValueError):
            prepare(self.draft, self.run_id, output)

    def test_implementation_bundle_and_corruption(self):
        implementation = next(x for x in self.schedule
                              if x["track"] == "implementation")
        prepare(self.draft, implementation["run_id"], self.root / "patch-request")
        payload = pilot.read(self.root / "patch-request" / "private-request.json")
        self.assertIn("starter.py", payload["file_sha256"])
        self.assertNotIn("oracle.py", payload["file_sha256"])
        policy = self.draft / "participants" / self.run_id / "policy.txt"
        policy.write_text("tampered", encoding="utf-8")
        with self.assertRaises(ValueError):
            validate_kit(self.draft)

    def test_ingest_tool_free_and_denied(self):
        prepare(self.draft, self.run_id, self.root / "request")
        for suffix, tool in (("good", False), ("denied", True)):
            with self.subTest(suffix=suffix):
                src = self.root / ("stream-" + suffix)
                src.mkdir()
                (src / "result.jsonl").write_bytes(stream(tool=tool))
                receipt = ingest(self.root / "request" / "private-request.json",
                                 src / "result.jsonl", self.root / ("receipt-" + suffix))
                self.assertEqual(receipt["status"],
                                 "quarantined" if tool else "accepted_for_review")
                self.assertEqual(receipt["observed_tool_steps"], int(tool))
                self.assertNotIn("private-session", str(receipt))
                self.assertEqual(receipt["live_gate"], "BLOCKED")
                self.assertEqual((self.root / ("receipt-" + suffix) /
                                  "private-response.txt").read_text(), "safe-result")

    def test_truncated_stream_quarantined(self):
        prepare(self.draft, self.run_id, self.root / "request")
        src = self.root / "raw"
        src.mkdir()
        (src / "result.jsonl").write_bytes(stream(result=False))
        receipt = ingest(self.root / "request" / "private-request.json",
                         src / "result.jsonl", self.root / "quarantine")
        self.assertEqual(receipt["status"], "quarantined")
        self.assertIsNone(receipt["usage"])
        self.assertTrue((self.root / "quarantine" / "private-stream.jsonl").is_file())

    def test_mutated_request_rejected(self):
        prepare(self.draft, self.run_id, self.root / "request")
        target = self.root / "request" / "private-request.json"
        obj = json.loads(target.read_text())
        obj["prompt"] += "tamper"
        target.write_text(json.dumps(obj))
        src = self.root / "raw"
        src.mkdir()
        (src / "result.jsonl").write_bytes(stream())
        with self.assertRaises(ValueError):
            ingest(target, src / "result.jsonl", self.root / "receipt")

    def test_rehashed_modified_bundle_rejected(self):
        policy = self.draft / "participants" / self.run_id / "policy.txt"
        policy.write_bytes(policy.read_bytes() + b"\nFOREIGN MATERIAL")
        hashes = pilot.read(self.draft / "bundle-hashes.json")
        hashes[policy.relative_to(self.draft).as_posix()] = digest(policy.read_bytes())
        pilot.write(self.draft / "bundle-hashes.json", hashes)
        with self.assertRaises(ValueError):
            validate_kit(self.draft)

    def test_wrong_phase_rejected(self):
        prepare(self.draft, self.run_id, self.root / "request")
        request = self.root / "request" / "private-request.json"
        payload = pilot.read(request)
        payload.update(phase="repair", round=True)
        pilot.write(request, payload)
        raw = self.root / "raw.jsonl"
        raw.write_bytes(stream())
        with self.assertRaises(ValueError):
            ingest(request, raw, self.root / "bad")

    def test_malformed_stream_quarantined_and_blank_suffix_accepted(self):
        prepare(self.draft, self.run_id, self.root / "request")
        request = self.root / "request" / "private-request.json"
        raw = self.root / "raw.jsonl"
        for i, malformed in enumerate((b'null\n', b'[]\n', b'{"event":"init","init":null}\n{"event":"result","result":null}\n', b"[" * 100000 + b"]" * 100000)):
            raw.write_bytes(malformed)
            receipt = ingest(request, raw, self.root / f"invalid-{i}")
            self.assertEqual(receipt["status"], "quarantined")
        raw.write_bytes(stream() + b"\n  \n")
        self.assertEqual(ingest(request, raw, self.root / "valid")["status"],
                         "accepted_for_review")

