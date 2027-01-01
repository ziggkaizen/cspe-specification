"""Audit private D4.3d receipts without revealing conversation identifiers."""
import argparse
import json
from pathlib import Path

from controller import SCHEMA, RUN_ID, validate_phase


def audit(paths):
    if not paths:
        raise ValueError("no receipts")
    fingerprints = set()
    allocations = set()
    roles = {}
    for path in paths:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if type(data) is not dict or data.get("schema") != SCHEMA:
            raise ValueError("wrong schema")
        if data.get("status") != "accepted_for_review" or data.get("live_gate") != "BLOCKED":
            raise ValueError("quarantined or incomplete receipt")
        fingerprint = data.get("session_sha256")
        if not isinstance(fingerprint, str) or len(fingerprint) != 64 or any(
                c not in "0123456789abcdef" for c in fingerprint):
            raise ValueError("missing session fingerprint")
        if fingerprint in fingerprints:
            raise ValueError("reused session fingerprint")
        fingerprints.add(fingerprint)
        role = data.get("role")
        if role not in ("participant", "workflow_review", "outcome_assessment"):
            raise ValueError("unknown role")
        run_id = data.get("run_id")
        validate_phase(data)
        phase = data["phase"]
        if not isinstance(run_id, str) or not RUN_ID.fullmatch(run_id):
            raise ValueError("missing run id")
        key = (run_id, role, phase, data["round"])
        if role != "outcome_assessment" and key in allocations:
            raise ValueError("duplicate participant or review phase")
        allocations.add(key)
        roles[role] = roles.get(role, 0) + 1
    return {"distinct_session_fingerprints": len(fingerprints),
            "role_counts": roles,
            "independence": "session_distinct_only_not_human_or_context_verified",
            "live_gate": "BLOCKED"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("receipts", type=Path, nargs="+")
    args = p.parse_args()
    try:
        print(json.dumps(audit(args.receipts), indent=2))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        p.exit(1, f"Audit rejected input: {exc}\n")


if __name__ == "__main__":
    main()
