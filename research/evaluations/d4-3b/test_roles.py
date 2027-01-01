import json
from pathlib import Path
import tempfile
import unittest

from controller import ingest, pilot, prepare
from roles import prepare_role, prepare_repair


class RoleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.draft = pilot.prepare(self.root / "pilot", 4129, "agent-reduced")
        schedule = pilot.read(self.draft / "allocation-key.json")
        self.run_id = next(x["run_id"] for x in schedule
                           if x["track"] == "implementation")
        prepare(self.draft, self.run_id, self.root / "participant-request")
        stream_dir = self.root / "stream"
        stream_dir.mkdir()
        events = [
            {"event": "init", "conversation_id": "session-1",
             "init": {"model": "gemini-4-neon"}},
            {"event": "result", "result": {
                "conversation_id": "session-1", "status": "SUCCESS",
                "response": "def evaluate(data):\n    return True\n",
                "duration_seconds": 1.5, "num_turns": 1,
                "usage": {"input_tokens": 100, "output_tokens": 20,
                          "thinking_tokens": 5, "cache_read_tokens": 0,
                          "total_tokens": 120}}},
        ]
        (stream_dir / "raw.jsonl").write_text(
            "\n".join(json.dumps(e) for e in events) + "\n")
        ingest(self.root / "participant-request" / "private-request.json",
               stream_dir / "raw.jsonl", self.root / "receipt")

    def test_independent_packets_and_separate_hidden_checks(self):
        ir = prepare_role(self.draft, self.run_id, "workflow_review",
                          self.root / "receipt", self.root / "review")
        assessment = prepare_role(self.draft, self.run_id, "outcome_assessment",
                                  self.root / "receipt", self.root / "assess")
        self.assertEqual(ir["live_gate"], "BLOCKED")
        self.assertEqual(assessment["live_gate"], "BLOCKED")
        ir_text = pilot.read(self.root / "review" / "private-request.json")
        assessment_text = pilot.read(self.root / "assess" / "private-request.json")
        ir_material = json.loads(ir_text["prompt"].split("\n", 1)[1])["role_packet"]
        assessor_material = json.loads(assessment_text["prompt"].split("\n", 1)[1])["role_packet"]
        self.assertIn("visible", ir_material)
        visible_files = json.loads(ir_text["prompt"].split("\n", 1)[1])["visible_files"]
        self.assertEqual(set(visible_files), {"starter.py", "test_visible.py", "visible.json"})
        for name, content in visible_files.items():
            self.assertEqual(content, (self.draft / "participants" / self.run_id /
                                       name).read_bytes().decode("utf-8"))
        self.assertIn("api_version()", visible_files["test_visible.py"])
        self.assertIn("pilot-r1", visible_files["test_visible.py"])
        self.assertNotIn("visible_files", json.loads(assessment_text["prompt"].split("\n", 1)[1]))
        self.assertNotIn("checks", ir_material)
        self.assertIn("checks", assessor_material)
        self.assertNotIn("policy", assessor_material)
        self.assertNotIn("arm", assessor_material)

    def test_tampering_rejected(self):
        path = self.root / "receipt" / "private-response.txt"
        path.write_text("tampered")
        with self.assertRaises(ValueError):
            prepare_role(self.draft, self.run_id, "workflow_review",
                         self.root / "receipt", self.root / "review")

    def test_repair_linkage_and_review_feedback(self):
        prepare_role(self.draft, self.run_id, "workflow_review",
                     self.root / "receipt", self.root / "review-request")
        review_stream = self.root / "review-stream"
        review_stream.mkdir()
        finding = {"finding_id": "F01", "evidence": "visible example",
                   "severity": "material", "description": "Fix boundary"}
        events = [
            {"event": "init", "conversation_id": "review-session",
             "init": {"model": "gemini-4-neon"}},
            {"event": "result", "result": {
                "conversation_id": "review-session", "status": "SUCCESS",
                "response": json.dumps({"findings": [finding]}),
                "duration_seconds": 2, "num_turns": 1,
                "usage": {"input_tokens": 40, "output_tokens": 30,
                          "thinking_tokens": 5, "cache_read_tokens": 0,
                          "total_tokens": 70}}},
        ]
        (review_stream / "raw.jsonl").write_text(
            "\n".join(json.dumps(e) for e in events) + "\n")
        ingest(self.root / "review-request" / "private-request.json",
               review_stream / "raw.jsonl", self.root / "review-receipt")
        result = prepare_repair(
            self.draft, self.run_id, self.root / "receipt",
            self.root / "review-receipt", self.root / "repair-request")
        self.assertEqual(result["round"], 1)
        packet = pilot.read(self.root / "repair-request" / "private-request.json")
        self.assertEqual(packet["phase"], "repair")
        self.assertEqual(packet["round"], 1)
        self.assertIn("F01", packet["prompt"])
        self.assertNotIn("oracle.py", packet["prompt"])
        (self.root / "review-receipt" / "private-response.txt").write_text("tamper")
        with self.assertRaises(ValueError):
            prepare_repair(self.draft, self.run_id, self.root / "receipt",
                           self.root / "review-receipt", self.root / "bad-repair")

    def test_unknown_role_rejected(self):
        with self.assertRaises(ValueError):
            prepare_role(self.draft, self.run_id, "participant",
                         self.root / "receipt", self.root / "invalid")

    def test_changed_raw_stream_rejected(self):
        raw = self.root / "receipt" / "private-stream.jsonl"
        raw.write_bytes(raw.read_bytes() + b"\n")
        with self.assertRaises(ValueError):
            prepare_role(self.draft, self.run_id, "workflow_review",
                         self.root / "receipt", self.root / "bad")

    def test_inconsistent_phase_in_receipt_rejected(self):
        path = self.root / "receipt" / "receipt.json"
        receipt = pilot.read(path)
        receipt.update(phase="repair", round=0)
        pilot.write(path, receipt)
        with self.assertRaises(ValueError):
            prepare_role(self.draft, self.run_id, "workflow_review",
                         self.root / "receipt", self.root / "bad")

    def test_reused_review_session_rejected(self):
        prepare_role(self.draft, self.run_id, "workflow_review",
                     self.root / "receipt", self.root / "review-request")
        events = [json.loads(line) for line in
                  (self.root / "stream" / "raw.jsonl").read_bytes().splitlines()]
        events[-1]["result"]["response"] = json.dumps({"findings": [{
            "finding_id": "F01", "evidence": "visible", "severity": "material",
            "description": "Fix boundary"}]})
        raw = self.root / "review.jsonl"
        raw.write_bytes(("\n".join(map(json.dumps, events)) + "\n").encode())
        ingest(self.root / "review-request" / "private-request.json", raw,
               self.root / "review-receipt")
        with self.assertRaises(ValueError):
            prepare_repair(self.draft, self.run_id, self.root / "receipt",
                           self.root / "review-receipt", self.root / "bad")


    def test_second_round_and_third_review_rejection(self):
        prior = self.root / "receipt"
        for number in (1, 2):
            review_request = self.root / f"review-request-{number}"
            prepare_role(self.draft, self.run_id, "workflow_review", prior, review_request)
            events = [json.loads(line) for line in
                      (self.root / "stream" / "raw.jsonl").read_bytes().splitlines()]
            session = f"review-{number}"
            events[0]["conversation_id"] = session
            events[-1]["result"]["conversation_id"] = session
            events[-1]["result"]["response"] = json.dumps({"findings": [{
                "finding_id": "F01", "evidence": "visible", "severity": "material",
                "description": "Fix boundary"}]})
            raw = self.root / f"review-{number}.jsonl"
            raw.write_bytes(("\n".join(map(json.dumps, events)) + "\n").encode())
            review = self.root / f"review-{number}"
            ingest(review_request / "private-request.json", raw, review)
            repair_request = self.root / f"repair-request-{number}"
            result = prepare_repair(self.draft, self.run_id, prior, review, repair_request)
            self.assertEqual(result["round"], number)
            session = f"participant-{number}"
            events[0]["conversation_id"] = session
            events[-1]["result"]["conversation_id"] = session
            events[-1]["result"]["response"] = f"def evaluate(data):\n    return {number} == 2\n"
            raw = self.root / f"repair-{number}.jsonl"
            raw.write_bytes(("\n".join(map(json.dumps, events)) + "\n").encode())
            prior = self.root / f"repair-{number}"
            ingest(repair_request / "private-request.json", raw, prior)
        with self.assertRaises(ValueError):
            prepare_role(self.draft, self.run_id, "workflow_review", prior,
                         self.root / "forbidden-third")
        assessment = prepare_role(self.draft, self.run_id, "outcome_assessment",
                                  prior, self.root / "final-assessment")
        self.assertEqual(assessment["round"], 2)

    def test_unlinked_round_two_rejected(self):
        from controller import digest
        path = self.root / "participant-request" / "private-request.json"
        obj = pilot.read(path)
        obj.update(phase="repair", round=2, prompt="UNASSIGNED",
                   prompt_sha256=digest(b"UNASSIGNED"))
        pilot.write(path, obj)
        with self.assertRaises(ValueError):
            ingest(path, self.root / "stream" / "raw.jsonl", self.root / "bad")

    def test_forged_parent_reference_cannot_advance(self):
        from controller import digest
        path = self.root / "participant-request" / "private-request.json"
        obj = pilot.read(path)
        missing = {"directory": str(self.root / "missing"), "receipt_sha256": "a" * 64}
        obj.update(phase="repair", round=2, prompt="UNASSIGNED",
                   prompt_sha256=digest(b"UNASSIGNED"),
                   source_submission_sha256="b" * 64, review_source_sha256="c" * 64,
                   parent_receipts={"participant": missing, "review": missing})
        pilot.write(path, obj)
        result = ingest(path, self.root / "stream" / "raw.jsonl", self.root / "forged")
        self.assertEqual(result["status"], "accepted_for_review")  # stream only
        with self.assertRaises(ValueError):
            prepare_role(self.draft, self.run_id, "outcome_assessment",
                         self.root / "forged", self.root / "bad")
