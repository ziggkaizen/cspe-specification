"""Prepare one independent workflow-review or blinded-assessment request offline.

Only existing D4.2 role packets are used. No agent or code is executed.
"""
import json
from pathlib import Path

from controller import (SCHEMA, RUN_ID, digest, json_data,
                        new_output, require, validate_kit)


ROLES = {"workflow_review": "reviewers", "outcome_assessment": "assessors"}


def prepare_role(draft, run_id, role, prior_receipt_dir, out):
    require(role in ROLES, "unsupported role")
    require(isinstance(run_id, str) and RUN_ID.fullmatch(run_id), "invalid run id")
    root, schedule, manifest = validate_kit(draft)
    matches = [row for row in schedule if row["run_id"] == run_id]
    require(len(matches) == 1, "unknown allocation")
    if role == "workflow_review":
        require(matches[0]["track"] == "implementation",
                "workflow review requires implementation")
    previous = Path(prior_receipt_dir).resolve()
    receipt_file = previous / "receipt.json"
    response_file = previous / "private-response.txt"
    require(previous.is_dir() and not previous.is_symlink() and
            receipt_file.is_file() and response_file.is_file() and
            not receipt_file.is_symlink() and not response_file.is_symlink(),
            "missing or redirected submission")
    require(receipt_file.stat().st_size <= 100_000 and
            response_file.stat().st_size <= 300_000, "submission too large")
    receipt = json.loads(receipt_file.read_text(encoding="utf-8"))
    submitted = response_file.read_bytes()
    require(receipt.get("schema") == SCHEMA and
            receipt.get("run_id") == run_id and
            receipt.get("status") == "accepted_for_review" and
            receipt.get("response_sha256") == digest(submitted),
            "submission receipt mismatch")
    packet_path = root / ROLES[role] / (run_id + ".json")
    require(not packet_path.is_symlink() and packet_path.is_file(),
            "role packet missing")
    packet_bytes = packet_path.read_bytes()
    packet = json.loads(packet_bytes)
    require(packet.get("run_id") == run_id, "role packet mismatch")
    role_instructions = {
        "workflow_review": (
            "Review only the submitted implementation and visible requirements. "
            "Return numbered actionable findings with evidence in JSON. Do not "
            "run code or use tools; do not use hidden tests or another arm."),
        "outcome_assessment": (
            "Independently assess the anonymous submission against this neutral "
            "case rubric. Return evidence and judgments in JSON. Do not use "
            "tools or infer the assigned arm; do not share findings with "
            "the participant."),
    }
    prompt = role_instructions[role] + "\n" + json.dumps({
        "role_packet": packet, "submitted_text": submitted.decode("utf-8")
    }, ensure_ascii=False, sort_keys=True)
    target = new_output(out, root, previous)
    payload = {
        "schema": SCHEMA,
        "run_id": run_id,
        "track": matches[0]["track"],
        "role": role,
        "phase": "ir" if role == "workflow_review" else "assessment",
        "prompt": prompt,
        "prompt_sha256": digest(prompt.encode("utf-8")),
        "source_submission_sha256": digest(submitted),
        "role_packet_sha256": digest(packet_bytes),
        "manifest_sha256": digest(json_data(manifest)),
        "operator_status": "not_dispatched",
        "live_gate": "BLOCKED",
    }
    (target / "private-request.json").write_bytes(json_data(payload))
    return {"request_sha256": digest(json_data(payload)),
            "prompt_sha256": payload["prompt_sha256"],
            "role": role, "live_gate": "BLOCKED"}
