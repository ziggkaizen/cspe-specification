"""Prepare separate workflow-review, outcome-assessment and repair packets offline.

Uses only existing D4.2 role/participant packets; does not execute agent code.
"""
import json
from pathlib import Path

from controller import (SCHEMA, RUN_ID, digest, json_data,
                        new_output, require, validate_kit, kit_digest,
                        read_private, receipt_for, MAX_STREAM, participant_payload, redirected)
from request import prepare_request
from agy_evidence import strict_json

ROLES = {"workflow_review": "reviewers", "outcome_assessment": "assessors"}


def parent_ref(directory, receipt):
    return {"directory": str(directory), "receipt_sha256": digest(json_data(receipt))}


def verified_submission(directory, run_id, role, root, manifest, row,
                        expected_round=None, depth=0):
    require(depth <= 4, "receipt chain too deep")
    require(not redirected(Path(directory)), "redirected submission folder")
    directory = Path(directory).resolve()
    receipt_bytes = read_private(directory / "receipt.json", 100_000)
    receipt = strict_json(receipt_bytes)
    submitted = read_private(directory / "private-response.txt", 300_000)
    request_bytes = read_private(directory / "private-request.json", 2_000_000)
    raw = read_private(directory / "private-stream.jsonl", MAX_STREAM)
    reconstructed, response = receipt_for(request_bytes, raw)
    require(receipt_bytes == json_data(reconstructed) and
            receipt["run_id"] == run_id and receipt["role"] == role and
            receipt["track"] == row["track"] and
            receipt["manifest_sha256"] == digest(json_data(manifest)) and
            receipt["kit_sha256"] == kit_digest(root) and
            receipt["status"] == "accepted_for_review" and
            response is not None and submitted == response.encode("utf-8"),
            "submission receipt or source mismatch")
    number = receipt["round"]
    require(expected_round is None or number == expected_round, "wrong parent round")
    request = strict_json(request_bytes)
    def parent(key, parent_role, parent_round):
        reference = request["parent_receipts"][key]
        result = verified_submission(reference["directory"], run_id, parent_role,
                                     root, manifest, row, parent_round, depth + 1)
        require(parent_ref(result[0], result[1]) == reference, "parent receipt mismatch")
        return result
    if role == "participant" and number == 0:
        expected = participant_payload(root, row, manifest)
    elif role == "participant":
        participant = parent("participant", "participant", number - 1)
        review = parent("review", "workflow_review", number)
        expected = repair_payload(root, row, manifest, participant, review)
    else:
        participant = parent("participant", "participant", number - 1)
        expected = role_payload(root, row, manifest, role, participant)
    require(request == expected, "request differs from reconstructed source/phase lineage")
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
    prior = verified_submission(prior_receipt_dir, run_id, "participant",
                                root, manifest, matches[0])
    payload = role_payload(root, matches[0], manifest, role, prior)
    target = new_output(out, root, prior[0])
    (target / "private-request.json").write_bytes(json_data(payload))
    return {"request_sha256": digest(json_data(payload)),
            "prompt_sha256": payload["prompt_sha256"],
            "role": role, "round": payload["round"], "live_gate": "BLOCKED"}


def role_payload(root, row, manifest, role, prior):
    previous, receipt, submitted = prior
    run_id = row["run_id"]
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
    material = {"role_packet": packet, "submitted_text": submitted.decode("utf-8")}
    if role == "workflow_review":
        assigned = root / "participants" / run_id
        material["visible_files"] = {
            name: (assigned / name).read_bytes().decode("utf-8")
            for name in ("starter.py", "test_visible.py", "visible.json")
        }
    prompt = role_instructions[role] + "\n" + json.dumps(
        material, ensure_ascii=False, sort_keys=True)
    payload = {
        "schema": SCHEMA,
        "run_id": run_id,
        "track": row["track"],
        "role": role,
        "phase": "ir" if role == "workflow_review" else "assessment",
        "round": round_number,
        "prompt": prompt,
        "prompt_sha256": digest(prompt.encode("utf-8")),
        "source_submission_sha256": digest(submitted),
        "role_packet_sha256": digest(packet_bytes),
        "parent_receipts": {"participant": parent_ref(previous, receipt)},
        "manifest_sha256": digest(json_data(manifest)),
        "kit_sha256": kit_digest(root),
        "operator_status": "not_dispatched",
        "live_gate": "BLOCKED",
    }
    return payload


def prepare_repair(draft, run_id, participant_receipt_dir, review_receipt_dir, out):
    require(isinstance(run_id, str) and RUN_ID.fullmatch(run_id), "invalid run id")
    root, schedule, manifest = validate_kit(draft)
    matches = [row for row in schedule if row["run_id"] == run_id and
               row["track"] == "implementation"]
    require(len(matches) == 1, "repair requires implementation")
    prior = verified_submission(participant_receipt_dir, run_id, "participant",
                                root, manifest, matches[0])
    reviewed = verified_submission(review_receipt_dir, run_id, "workflow_review",
                                   root, manifest, matches[0])
    payload = repair_payload(root, matches[0], manifest, prior, reviewed)
    target = new_output(out, root, prior[0], reviewed[0])
    (target / "private-request.json").write_bytes(json_data(payload))
    return {"request_sha256": digest(json_data(payload)),
            "prompt_sha256": payload["prompt_sha256"],
            "role": "participant", "round": payload["round"], "live_gate": "BLOCKED"}


def repair_payload(root, row, manifest, prior, reviewed):
    run_id = row["run_id"]
    participant_dir, participant, prior_code = prior
    reviewer_dir, review, feedback = reviewed
    round_number = review.get("round")
    require(type(round_number) is int and 1 <= round_number <= 2 and
            participant.get("round") == round_number - 1 and
            review.get("source_submission_sha256") == digest(prior_code) and
            review.get("phase") == "ir" and
            review["session_sha256"] != participant["session_sha256"] and
            strict_json((reviewer_dir / "private-request.json").read_bytes())["parent_receipts"]["participant"] ==
            parent_ref(participant_dir, participant),
            "review is not distinct and linked to prior patch")
    feedback_json = strict_json(feedback)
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
        "parent_receipts": {"participant": parent_ref(participant_dir, participant),
                            "review": parent_ref(reviewer_dir, review)},
        "manifest_sha256": digest(json_data(manifest)),
        "kit_sha256": kit_digest(root),
        "operator_status": "not_dispatched",
        "live_gate": "BLOCKED",
    }
    return payload
