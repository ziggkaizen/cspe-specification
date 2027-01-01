"""Offline AGY stream evidence parser. Never dispatch or execute generated code."""
import argparse
import hashlib
import json
from pathlib import Path

FIELDS = ("input_tokens", "output_tokens", "thinking_tokens",
          "cache_read_tokens", "total_tokens")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def strict_json(raw):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            require(key not in obj, "duplicate JSON key")
            obj[key] = value
        return obj
    def invalid_constant(value):
        raise ValueError("non-JSON constant")
    try:
        return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid_constant)
    except RecursionError as exc:
        raise ValueError("JSON nesting too deep") from exc


def parse(raw):
    events = [strict_json(line) for line in raw.splitlines() if line.strip()]
    require(all(type(e) is dict for e in events), "invalid event object")
    require(events and events[0]["event"] == "init" and
            events[-1]["event"] == "result", "incomplete stream")
    require(sum(e["event"] == "init" for e in events) == 1 and
            sum(e["event"] == "result" for e in events) == 1, "multiple sessions")
    init = events[0]
    result = events[-1]["result"]
    require(type(init.get("init")) is dict and type(result) is dict, "invalid init or result")
    session = init["conversation_id"]
    require(isinstance(session, str) and session, "missing session")
    require(result["conversation_id"] == session, "session mismatch")
    require(init["init"]["model"] == "gemini-4-neon", "model mismatch")
    attempts = {}
    for e in events[1:-1]:
        require(e["event"] == "step_update", "unknown event")
        step = e["step_update"]
        require(type(step) is dict and type(step.get("step_type")) is str, "invalid step")
        require(step["conversation_id"] == session, "session mismatch")
        require(step["step_type"] == "tool", "unqualified step type")
        index = step["step_index"]
        require(type(index) is int and index >= 0, "invalid step index")
        require(type(step.get("state")) is str and step["state"], "invalid tool state")
        attempts.setdefault(index, set()).add(step["state"])
    usage = result["usage"]
    require(type(usage) is dict and type(result.get("status")) is str, "invalid result fields")
    for field in FIELDS:
        require(type(usage.get(field)) is int and usage[field] >= 0,
                "missing or invalid usage: " + field)
    duration = result["duration_seconds"]
    require(type(duration) in (int, float) and 0 <= duration < float("inf"),
            "invalid duration")
    require(result["num_turns"] == 1 and type(result["num_turns"]) is int,
            "unexpected turn count")
    require(isinstance(result["response"], str), "invalid response")
    return {
        "raw_sha256": hashlib.sha256(raw).hexdigest(),
        "session_sha256": hashlib.sha256(session.encode("utf-8")).hexdigest(),
        "response_sha256": hashlib.sha256(result["response"].encode()).hexdigest(),
        "model": init["init"]["model"],
        "status": result["status"],
        "duration_seconds": duration,
        "usage": {field: usage[field] for field in FIELDS},
        "observed_tool_steps": len(attempts),
        "tool_error_steps": sum("ERROR" in states for states in attempts.values()),
        "tool_free_observed": not attempts,
        "live_gate": "BLOCKED",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stream", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(parse(args.stream.read_bytes()), indent=2, allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, f"Evidence rejected: {exc}\n")


if __name__ == "__main__":
    main()
