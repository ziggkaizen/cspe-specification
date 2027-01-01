"""Prepare separate workflow-review, outcome-assessment and repair packets offline.

Uses only existing D4.2 role/participant packets; does not execute agent code.
"""
import json
from pathlib import Path

from controller import (SCHEMA, RUN_ID, digest, json_data,
                        new_output, require, validate_kit)
from request import prepare_request

ROLES = {"workflow_review": "reviewers", "outcome_assessment": "assessors"}


def verified_submission(directory, run_id, role):
    require(not Path(directory).is_symlink(), "redirected submission folder")
    directory = Path(directory).resolve()
    receipt_file = directory / "receipt.json"
    response_file = directory / "private-response.txt"
    require(directory.is_dir() and
            all(p.is_file() and not p.is_symlink()
                for p in (receipt_file, response_file)), "missing submission")
    require(receipt_file.stat().st_size <= 100_000 and
            response_file.stat().st_size <= 300_000, "submission too large")
    receipt = json.loads(receipt_file.read_text(encoding="utf-8"))
    submitted = response_file.read_bytes()
    require(receipt.get("schema") == SCHEMA and
            receipt.get("run_id") == run_id and
            receipt.get("role") == role and
            receipt.get("status") == "accepted_for_review" and
            receipt.get("response_sha256") == digest(submitted),
            "submission receipt mismatch")
    return directory, receipt, submitted


def prepare_role(draft, run_id, role, prior_receipt_dir, out):
    require(role in ROLES, "unsupported role")
    require(isinstance(run_id, str) and RUN_ID.fullmatch(run_id),
            "invalid run id")
    root, schedule, manifest = validate_kit(draft)
    matches = [row for row in schedule if row["run_id"] == run_id]
    require(len(matches) == 1, "unknown allocation")
    if role == "workflow_review":
        require(matches[0]["track"] == "implementation",
                "workflow review requires implementation")
    previous, receipt, submitted = verified_submission(
        prior_receipt_dir, run_id, "participant")
    prior_round = receipt.get("round")
    require(type(prior_round) is int and 0 <= prior_round <= 2,
            "unrecognized submission round")
    round_number = prior_round + 1 if role == "workflow_review" else prior_round
    if role == "workflow_review":
        require(round_number <= 2 and
                receipt.get("phase") in ("initial", "repair"),
                "IR round unavailable")
    packet_path = root / ROLES[role] / (run_id + ".json")
    require(not packet_path.is_symlink() and packet_path.is_file(),
            "role packet missing")
    packet_bytes = packet_path.read_bytes()
    packet = json.loads(packet_bytes)
    require(packet.get("run_id") == run_id, "role packet mismatch")
    role_instructions = {
        "workflow_review": (
            "Review the submitted implementation and visible requirements. "
            "Return a JSON object with a findings array. Each finding must "
            "contain finding_id, evidence, severity and description. Return "
            "an empty array if no findings. Do not run code or use tools. "
            "Never use hidden tests or another arm."),
        "outcome_assessment": (
            "Independently assess the anonymous submission against the "
            "neutral case rubric. Return evidence and judgments in JSON. "
            "Do not use tools or infer the assigned arm; never share "
            "assessment feedback with the participant."),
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
        "round": round_number,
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
            "role": role, "round": round_number, "live_gate": "BLOCKED"}


def prepare_repair(draft, run_id, participant_receipt_dir, review_receipt_dir, out):
    require(isinstance(run_id, str) and RUN_ID.fullmatch(run_id), "invalid run id")
    root, schedule, manifest = validate_kit(draft)
    require(any(row["run_id"] == run_id and row["track"] == "implementation"
                for row in schedule), "repair requires implementation")
    participant_dir, participant, prior_code = verified_submission(
        participant_receipt_dir, run_id, "participant")
    reviewer_dir, review, feedback = verified_submission(
        review_receipt_dir, run_id, "workflow_review")
    round_number = review.get("round")
    require(type(round_number) is int and 1 <= round_number <= 2 and
            participant.get("round") == round_number - 1 and
            review.get("source_submission_sha256") == digest(prior_code) and
            review.get("phase") == "ir", "review is not linked to prior patch")
    feedback_json = json.loads(feedback.decode("utf-8"))
    require(type(feedback_json) is dict and
            set(feedback_json) == {"findings"} and
            type(feedback_json["findings"]) is list and
            1 <= len(feedback_json["findings"]) <= 50,
            "repair requires bounded actionable findings")
    ids = set()
    for finding in feedback_json["findings"]:
        require(type(finding) is dict and
                set(finding) == {"finding_id", "evidence", "severity", "description"} and
                finding["severity"] in ("critical", "material", "minor") and
                all(type(finding[k]) is str and
                    0 < len(finding[k]) <= 10_000
                    for k in ("finding_id", "evidence", "description")) and
                finding["finding_id"] not in ids,
                "invalid finding")
        ids.add(finding["finding_id"])
    assigned = prepare_request(root / "participants" / run_id,
                               "implementation")
    prompt = (
        "Repair only the submitted implementation using the assigned policy "
        "and these workflow-review findings. Return complete replacement "
        "starter.py as Python source. Do not run tools or infer hidden tests.\n"
        + json.dumps({
            "assigned_materials": assigned["prompt"],
            "previous_source": prior_code.decode("utf-8"),
            "review_findings": feedback_json["findings"],
        }, ensure_ascii=False, sort_keys=True))
    target = new_output(out, root, participant_dir, reviewer_dir)
    payload = {
        "schema": SCHEMA,
        "run_id": run_id,
        "track": "implementation",
        "role": "participant",
        "phase": "repair",
        "round": round_number,
        "prompt": prompt,
        "prompt_sha256": digest(prompt.encode("utf-8")),
        "source_submission_sha256": digest(prior_code),
        "review_source_sha256": digest(feedback),
        "manifest_sha256": digest(json_data(manifest)),
        "operator_status": "not_dispatched",
        "live_gate": "BLOCKED",
    }
    (target / "private-request.json").write_bytes(json_data(payload))
    return {"request_sha256": digest(json_data(payload)),
            "prompt_sha256": payload["prompt_sha256"],
            "role": "participant", "round": round_number, "live_gate": "BLOCKED"}
