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

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "d4-2"))
import pilot
from agy_evidence import parse as parse_agy
from request import prepare_request, TRACKS

SCHEMA = "cspe-d43d-offline-1"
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


def checked_root(path):
    path = Path(path).resolve()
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


def validate_kit(root):
    root = checked_root(root)
    for path in root.rglob("*"):
        require(not path.is_symlink(), "symlink inside draft pilot")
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
    return root, schedule, manifest


def prepare(root, run_id, out):
    require(isinstance(run_id, str) and RUN_ID.fullmatch(run_id),
            "invalid run id")
    root, schedule, manifest = validate_kit(root)
    rows = [row for row in schedule if row["run_id"] == run_id]
    require(len(rows) == 1 and rows[0]["track"] in TRACKS and
            rows[0]["status"] == "not_started", "unsupported or active allocation")
    bundle = root / "participants" / run_id
    request = prepare_request(bundle, rows[0]["track"])
    target = new_output(out, root)
    payload = {
        "schema": SCHEMA,
        "run_id": run_id,
        "track": rows[0]["track"],
        "role": "participant",
        "phase": "initial" if rows[0]["track"] == "implementation" else "interpretation",
        "round": 0,
        "manifest_sha256": digest(json_data(manifest)),
        "prompt": request["prompt"],
        "prompt_sha256": request["prompt_sha256"],
        "file_sha256": request["file_sha256"],
        "operator_status": "not_dispatched",
        "live_gate": "BLOCKED",
    }
    (target / "private-request.json").write_bytes(json_data(payload))
    return {"request_sha256": digest(json_data(payload)),
            "prompt_sha256": payload["prompt_sha256"],
            "track": payload["track"], "live_gate": "BLOCKED"}


def ingest(private_request, stream, out):
    request_path = Path(private_request).resolve()
    stream_path = Path(stream).resolve()
    require(request_path.is_file() and stream_path.is_file() and
            not Path(private_request).is_symlink() and
            not Path(stream).is_symlink(), "missing or redirected input")
    require(request_path.stat().st_size <= 2_000_000 and
            stream_path.stat().st_size <= MAX_STREAM, "input too large")
    request_bytes = request_path.read_bytes()
    request = json.loads(request_bytes)
    require(request.get("schema") == SCHEMA and
            request.get("live_gate") == "BLOCKED" and
            request.get("operator_status") == "not_dispatched" and
            request.get("track") in TRACKS and
            isinstance(request.get("run_id"), str) and
            RUN_ID.fullmatch(request["run_id"]) and
            request.get("role", "participant") in ("participant", "workflow_review", "outcome_assessment"), "unexpected request")
    require(isinstance(request.get("prompt"), str), "invalid prompt")
    require(digest(request["prompt"].encode("utf-8")) ==
            request["prompt_sha256"], "request prompt modified")
    raw = stream_path.read_bytes()
    error = None
    parsed = None
    response = None
    try:
        parsed = parse_agy(raw)
        result = json.loads(raw.splitlines()[-1])["result"]
        response = result["response"]
        require(digest(response.encode("utf-8")) ==
                parsed["response_sha256"], "response hash mismatch")
    except (ValueError, KeyError, TypeError, UnicodeError) as exc:
        error = type(exc).__name__
    accepted = (parsed is not None and parsed["status"] == "SUCCESS" and
                parsed["tool_free_observed"] and not error)
    target = new_output(out, request_path, stream_path)
    (target / "private-stream.jsonl").write_bytes(raw)
    if response is not None:
        (target / "private-response.txt").write_bytes(response.encode("utf-8"))
    receipt = {
        "schema": SCHEMA,
        "run_id": request["run_id"],
        "role": request.get("role", "participant"),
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
