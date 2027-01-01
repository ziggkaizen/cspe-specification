"""D4.3d offline pilot controller: participant, review, repair and receipt packets.

Does NOT dispatch a model, run generated code, score outcomes or admit a pilot.
Generated requests and raw streams are private controller artifacts.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "d4-2"))
import pilot
from agy_evidence import parse as parse_agy, strict_json
from request import prepare_request, TRACKS

SCHEMA = "cspe-d43d-offline-2"
RUN_ID = re.compile(r"[0-9a-f]{20}\Z")
MAX_STREAM = 10_000_000


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def json_data(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True,
                       indent=2, allow_nan=False) + "\n").encode("utf-8")


def redirected(path):
    return path.is_symlink() or getattr(path, "is_junction", lambda: False)()


def checked_root(path):
    path = Path(path)
    require(not redirected(path), "redirected source")
    path = path.resolve()
    require(path.is_dir() and path != pilot.ROOT and
            pilot.ROOT not in path.parents, "source must be outside repository")
    return path


def new_output(path, *sources):
    # Exclusive creation; no work inside repo, participant kit or source directory.
    path = Path(path).resolve()
    require(path != pilot.ROOT and pilot.ROOT not in path.parents,
            "output must be outside repository")
    for source in sources:
        source = Path(source).resolve()
        require(path != source and source not in path.parents and
                path not in source.parents, "output overlaps source")
    require(not path.exists() and path.parent.is_dir(),
            "new output folder and existing parent required")
    path.mkdir(mode=0o700)
    return path


def validate_phase(record):
    require(type(record) is dict, "invalid record")
    track, role, phase, number = (record.get(k) for k in
                                  ("track", "role", "phase", "round"))
    require(all(type(value) is str for value in (track, role, phase)) and
            track in TRACKS and type(number) is int, "invalid track, role, phase or round")
    allowed = {
        ("interpretation", "participant", "interpretation"): (0,),
        ("interpretation", "outcome_assessment", "assessment"): (0,),
        ("implementation", "participant", "initial"): (0,),
        ("implementation", "participant", "repair"): (1, 2),
        ("implementation", "workflow_review", "ir"): (1, 2),
        ("implementation", "outcome_assessment", "assessment"): (0, 1, 2),
    }
    require(number in allowed.get((track, role, phase), ()), "invalid role/phase/round")


def kit_digest(root):
    return digest(json_data(pilot.read(root / "bundle-hashes.json")))


def validate_kit(root):
    root = checked_root(root)
    for path in root.rglob("*"):
        require(not redirected(path), "redirected entry inside draft pilot")
    manifest = pilot.read(root / "manifest.json")
    expected = pilot.manifest()
    require(manifest == expected, "draft manifest or source pins changed")
    evidence = pilot.read(root / "evidence-draft.json")
    pilot.validate_evidence(evidence, manifest)
    schedule = pilot.read(root / "allocation-key.json")
    require(schedule == evidence["allocations"], "allocation key mismatch")
    saved = pilot.read(root / "bundle-hashes.json")
    require(type(saved) is dict, "missing bundle hashes")
    actual = {
        path.relative_to(root).as_posix(): digest(path.read_bytes())
        for path in root.rglob("*")
        if path.is_file() and path != root / "bundle-hashes.json"
    }
    require(saved == actual, "pilot kit custody/hash mismatch")
    require(evidence["protocol"]["profile"] == "agent-reduced" and
            len(schedule) == 18, "only 9+9 reduced dry-run profile is supported")
    # The local hash inventory is not an independent trust anchor.
    # Reproduce the pristine draft using the pinned source and recorded seed.
    with tempfile.TemporaryDirectory() as temp:
        reference = pilot.prepare(Path(temp) / "reference",
                                  evidence["protocol"]["seed"], "agent-reduced")
        require(saved == pilot.read(reference / "bundle-hashes.json"),
                "draft differs from source-derived pristine kit")
    return root, schedule, manifest


def prepare(root, run_id, out):
    require(isinstance(run_id, str) and RUN_ID.fullmatch(run_id),
            "invalid run id")
    root, schedule, manifest = validate_kit(root)
    rows = [row for row in schedule if row["run_id"] == run_id]
    require(len(rows) == 1 and rows[0]["track"] in TRACKS and
            rows[0]["status"] == "not_started", "unsupported or active allocation")
    payload = participant_payload(root, rows[0], manifest)
    target = new_output(out, root)
    (target / "private-request.json").write_bytes(json_data(payload))
    return {"request_sha256": digest(json_data(payload)),
            "prompt_sha256": payload["prompt_sha256"],
            "track": payload["track"], "live_gate": "BLOCKED"}



def participant_payload(root, row, manifest):
    request = prepare_request(root / "participants" / row["run_id"], row["track"])
    return {
        "schema": SCHEMA,
        "run_id": row["run_id"],
        "track": row["track"],
        "role": "participant",
        "phase": "initial" if row["track"] == "implementation" else "interpretation",
        "round": 0,
        "manifest_sha256": digest(json_data(manifest)),
        "kit_sha256": kit_digest(root),
        "prompt": request["prompt"],
        "prompt_sha256": request["prompt_sha256"],
        "file_sha256": request["file_sha256"],
        "operator_status": "not_dispatched",
        "live_gate": "BLOCKED",
    }

def read_private(path, maximum):
    path = Path(path)
    require(not redirected(path) and path.is_file(), "missing or redirected input")
    path = path.resolve()
    require(pilot.ROOT not in path.parents, "private input must be outside repository")
    require(path.stat().st_size <= maximum, "input too large")
    return path.read_bytes()


def receipt_for(request_bytes, raw):
    request = strict_json(request_bytes)
    require(type(request) is dict and request.get("schema") == SCHEMA and
            request.get("live_gate") == "BLOCKED" and
            request.get("operator_status") == "not_dispatched" and
            isinstance(request.get("run_id"), str) and
            RUN_ID.fullmatch(request["run_id"]), "unexpected request")
    validate_phase(request)
    role, phase = request["role"], request["phase"]
    parents = request.get("parent_receipts", {})
    expected_parents = ({"participant", "review"} if phase == "repair" else
                        {"participant"} if role != "participant" else set())
    require(type(parents) is dict and set(parents) == expected_parents,
            "missing or unexpected parent receipts")
    for parent in parents.values():
        require(type(parent) is dict and set(parent) == {"directory", "receipt_sha256"} and
                type(parent["directory"]) is str and Path(parent["directory"]).is_absolute() and
                type(parent["receipt_sha256"]) is str and
                re.fullmatch(r"[0-9a-f]{64}", parent["receipt_sha256"]),
                "invalid parent receipt reference")
    pins = ["manifest_sha256", "kit_sha256"]
    if parents:
        pins.append("source_submission_sha256")
    if phase == "repair":
        pins.append("review_source_sha256")
    if role != "participant":
        pins.append("role_packet_sha256")
    for name in pins:
        require(isinstance(request.get(name), str) and
                re.fullmatch(r"[0-9a-f]{64}", request[name]), "missing source pin")
    require(isinstance(request.get("prompt"), str) and
            digest(request["prompt"].encode("utf-8")) == request.get("prompt_sha256"),
            "request prompt modified")
    error = None
    parsed = None
    response = None
    try:
        parsed = parse_agy(raw)
        result = json.loads([line for line in raw.splitlines() if line.strip()][-1])["result"]
        response = result["response"]
        require(digest(response.encode("utf-8")) ==
                parsed["response_sha256"], "response hash mismatch")
    except (ValueError, KeyError, TypeError, UnicodeError) as exc:
        error = type(exc).__name__
    accepted = (parsed is not None and parsed["status"] == "SUCCESS" and
                parsed["tool_free_observed"] and not error)
    receipt = {
        "schema": SCHEMA,
        "run_id": request["run_id"],
        "track": request["track"],
        "role": request["role"],
        "manifest_sha256": request["manifest_sha256"],
        "kit_sha256": request["kit_sha256"],
        "phase": request.get("phase"),
        "round": request.get("round"),
        "request_sha256": digest(request_bytes),
        "source_submission_sha256": request.get("source_submission_sha256"),
        "review_source_sha256": request.get("review_source_sha256"),
        "stream_sha256": digest(raw),
        "response_sha256": digest(response.encode("utf-8")) if
            response is not None else None,
        "status": "accepted_for_review" if accepted else "quarantined",
        "reason": error if error else (
            "tool_attempt_or_non_success" if not accepted else None),
        "session_sha256": parsed["session_sha256"] if parsed else None,
        "usage": parsed["usage"] if parsed else None,
        "elapsed_seconds": parsed["duration_seconds"] if parsed else None,
        "observed_tool_steps": parsed["observed_tool_steps"] if parsed else None,
        "attribution": "operator_pairing_not_cryptographically_verified",
        "provider_and_remote_cancellation": "unverified",
        "assessment": "not_performed",
        "live_gate": "BLOCKED",
    }
    return receipt, response


def ingest(private_request, stream, out):
    request_bytes = read_private(private_request, 2_000_000)
    raw = read_private(stream, MAX_STREAM)
    receipt, response = receipt_for(request_bytes, raw)
    target = new_output(out, private_request, stream)
    (target / "private-request.json").write_bytes(request_bytes)
    (target / "private-stream.jsonl").write_bytes(raw)
    if response is not None:
        (target / "private-response.txt").write_bytes(response.encode("utf-8"))
    (target / "receipt.json").write_bytes(json_data(receipt))
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    prep = commands.add_parser("prepare")
    prep.add_argument("draft_kit", type=Path)
    prep.add_argument("run_id")
    prep.add_argument("new_private_output", type=Path)
    role = commands.add_parser("role")
    role.add_argument("draft_kit", type=Path)
    role.add_argument("run_id")
    role.add_argument("role", choices=("workflow_review", "outcome_assessment"))
    role.add_argument("private_receipt_folder", type=Path)
    role.add_argument("new_private_output", type=Path)
    repair = commands.add_parser("repair")
    repair.add_argument("draft_kit", type=Path)
    repair.add_argument("run_id")
    repair.add_argument("private_participant_receipt", type=Path)
    repair.add_argument("private_review_receipt", type=Path)
    repair.add_argument("new_private_output", type=Path)
    capture = commands.add_parser("ingest")
    capture.add_argument("private_request", type=Path)
    capture.add_argument("agy_stream", type=Path)
    capture.add_argument("new_private_output", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "prepare":
            summary = prepare(args.draft_kit, args.run_id, args.new_private_output)
        elif args.action == "role":
            from roles import prepare_role
            summary = prepare_role(args.draft_kit, args.run_id, args.role,
                                   args.private_receipt_folder,
                                   args.new_private_output)
        elif args.action == "repair":
            from roles import prepare_repair
            summary = prepare_repair(args.draft_kit, args.run_id,
                                     args.private_participant_receipt,
                                     args.private_review_receipt,
                                     args.new_private_output)
        else:
            summary = ingest(args.private_request, args.agy_stream,
                             args.new_private_output)
        print(json.dumps(summary, indent=2))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, f"Offline controller rejected input: {exc}\n")


if __name__ == "__main__":
    main()
