import json
import unittest
from agy_evidence import parse


def fixture():
    return [
        {"event":"init","conversation_id":"private","init":{"model":"gemini-4-neon"}},
        {"event":"result","result":{"conversation_id":"private","status":"SUCCESS",
         "response":"42","duration_seconds":2.5,"num_turns":1,
         "usage":{"input_tokens":13629,"output_tokens":47,"thinking_tokens":44,
                  "cache_read_tokens":0,"total_tokens":13676}}}
    ]


def raw(events):
    return "\n".join(map(json.dumps, events)).encode()


class EvidenceTests(unittest.TestCase):
    def test_success(self):
        result = parse(raw(fixture()))
        self.assertTrue(result["tool_free_observed"])
        self.assertEqual(result["usage"]["total_tokens"], 13676)
        self.assertNotIn("private", json.dumps(result))
        self.assertEqual(result["live_gate"], "BLOCKED")

    def test_denial_counted_once(self):
        events = fixture()
        for state in ("ACTIVE", "ERROR"):
            events.insert(-1, {"event":"step_update","step_update":{
                "conversation_id":"private","step_type":"tool","step_index":2,"state":state}})
        result = parse(raw(events))
        self.assertEqual(result["observed_tool_steps"], 1)
        self.assertEqual(result["tool_error_steps"], 1)
        self.assertFalse(result["tool_free_observed"])

    def test_reject(self):
        for change in ("truncated", "model", "session", "usage"):
            events = fixture()
            if change == "truncated": events.pop()
            if change == "model": events[0]["init"]["model"] = "other"
            if change == "session": events[-1]["result"]["conversation_id"] = "other"
            if change == "usage": del events[-1]["result"]["usage"]["thinking_tokens"]
            with self.subTest(change=change), self.assertRaises(ValueError):
                parse(raw(events))

    def test_unknown_and_ambiguous_step_rejected(self):
        for kind in ("", "UNKNOWN_TOOL"):
            events = fixture()
            events.insert(-1, {"event": "step_update", "step_update": {
                "conversation_id": "private", "step_type": kind,
                "step_index": 2, "state": "ACTIVE"}})
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                parse(raw(events))
        events = fixture()
        events.insert(-1, {"event": "step_update", "step_update": {
            "conversation_id": "private", "step_type": "tool",
            "step_index": 2, "state": "ACTIVE"}})
        ambiguous = raw(events).replace(b'"step_type": "tool"',
                                        b'"step_type": "tool", "step_type": "text"')
        with self.assertRaises(ValueError):
            parse(ambiguous)
