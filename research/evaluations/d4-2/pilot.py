"""Local-only draft pilot packing and record verification. No agent/provider API."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
from itertools import permutations
import json
from pathlib import Path
import random
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from tools.reference_parser import CANDIDATE_ID, CANDIDATE_BLOB, validate_bytes

PINS = {
    "design/d2-candidate-c1.md": CANDIDATE_BLOB,
    "research/evaluations/d4-1-evaluation-protocol.md": "e49746431cf50ff54be6ef2a2777a308b3f5249e",
    "research/corpus/d1-reference-corpus.md": "c3dbf6dda89a10dbd270a616680d8a6e7ad13eb6",
    "tools/reference_parser/validator.py": "839ce2ccb4576cccf16faadfa47b4be53c95ac41",
    "tools/reference_parser/parser.py": "7726cf3867ab9c78a2daecd055a4ad0e549828ca",
}
BASE = "b3b2ce3c52709cf2995427baad1b68344e7a603f"
REVISION = "pilot-r2-draft"
PROFILES = ("full", "agent-reduced")
ROWS = (("1A", "2C", "3B"), ("2B", "3A", "1C"), ("3C", "1B", "2A"),
        ("3B", "2C", "1A"), ("1C", "3A", "2B"), ("2A", "1B", "3C"))
FILES = ("cases.json", "orientation.json", "starter.py", "oracle.py", "pilot.py", "test_pilot.py", "README.md")
HEX = re.compile(r"[0-9a-f]{64}\Z")
STATUSES = {"not_started", "completed", "task_failure", "infrastructure_failure", "withdrawn", "unassessable"}
PHASES = {"human": ("orientation", "interpretation", "assessment"),
          "interpretation": ("interpretation", "assessment"),
          "implementation": ("initial", "ir", "repair", "assessment")}
TERMINAL = {"completed", "task_failure", "infrastructure_failure", "unassessable"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def json_bytes(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def read(path):
    return json.loads(path.read_bytes())


def write(path, obj):
    path.write_bytes(json_bytes(obj))


def load_cases():
    d = read(HERE / "cases.json")
    require((d["candidate_id"], d["candidate_blob"]) == (CANDIDATE_ID, CANDIDATE_BLOB), "wrong candidate")
    require(d["case_order"] == ["C02", "C03", "C06"], "wrong draft case order")
    for id, c in d["cases"].items():
        require(set(c["arms"]) == set("ABC"), "missing arm")
        props = {p["id"] for p in c["canonical"]}
        require(len(props) == len(c["canonical"]), "duplicate proposition")
        for p in c["canonical"]:
            require(set(p["mapping"]) == set("ABC") and p["severity"] in {"critical", "material", "minor"}, "bad crosswalk")
        require({q["proposition"] for q in c["questions"]} == props, "uncovered question")
        require(len({q["id"] for q in c["questions"]}) == len(c["questions"]), "duplicate question")
        require(c["revision"] == REVISION, "wrong case revision")
        require({q["proposition"] for q in c["questions"] if q["kind"] == "free"} == props, "uncovered free explanation")
        require(all(q["kind"] in {"scenario","free"} and
                    (q["expected"] is None if q["kind"] == "free" else q["expected"] in {"required","permitted","forbidden","not determined"})
                    for q in c["questions"]), "bad question kind/criterion")
        require(all(set(v["propositions"]) <= props and v["propositions"] for v in c["checks"]), "bad check links")
        require(len({v["id"] for v in c["checks"]}) == len(c["checks"]), "duplicate test")
        require(sum(v["visible"] for v in c["checks"]) == 1, "visible example count")
        require(all(type(v["expected"]) is bool for v in c["checks"]), "nonboolean oracle")
    return d


def manifest():
    for path, pin in PINS.items():
        require(blob((ROOT / path).read_bytes()) == pin, "source pin mismatch: " + path)
    data = load_cases()
    verdicts = {}
    for id, c in list(data["cases"].items()) + [("practice", data["practice"])]:
        raw = c["arms"]["A"].encode()
        result = validate_bytes(raw, CANDIDATE_ID, CANDIDATE_BLOB)
        require(result["status"] == "valid" and result["source_sha256"] == sha(raw) and result["external_review"] == "not_assessed", "invalid structural stimulus " + id)
        verdicts[id] = {"body_sha256": sha(raw), "result_sha256": sha(json_bytes(result)),
                        "structural": "valid", "external_review": "not_assessed"}
    return {"baseline": BASE, "candidate": CANDIDATE_BLOB, "status": "draft_public_pilot_only",
            "pins": PINS, "files": {p: sha((HERE / p).read_bytes()) for p in FILES},
            "structural_validation": verdicts}


def allocations(seed, profile="full"):
    require(profile in PROFILES, "unknown allocation profile")
    rng = random.Random(seed)
    rng_ids = list(range(1, 7))
    rng.shuffle(rng_ids)
    cases = load_cases()["case_order"]
    result = []
    def add(track, case, arm, subject, block, period, repeat):
        # Opaque deterministic ID; controller mapping must remain restricted.
        rid = sha(f"{seed}:{track}:{case}:{arm}:{subject}:{block}:{period}:{repeat}".encode())[:20]
        result.append(dict(run_id=rid, track=track, case_id=case, arm=arm, subject=subject,
                           block=block, period=period, repeat=repeat, status="not_started"))
    if profile == "full":
        for no, row in zip(rng_ids, ROWS):
            for period, pair in enumerate(row, 1):
                add("human", cases[int(pair[0])-1], pair[1], f"P{no:02}", f"H{no:02}", period, 1)
    for track in ("interpretation", "implementation"):
        blocks = [(c, repeat) for c in cases for repeat in ((1, 2) if profile == "full" else (1,))]
        rng.shuffle(blocks)
        if profile == "full":
            orders = list(permutations("ABC"))
        else:
            # Randomized three-order cyclic Latin square: arm balanced per position.
            order = list("ABC")
            rng.shuffle(order)
            orders = [tuple(order[i:] + order[:i]) for i in range(3)]
        rng.shuffle(orders)
        for (case, repeat), arms in zip(blocks, orders):
            for period, arm in enumerate(arms, 1):
                add(track, case, arm, "pilot-config", f"{track}:{case}:{repeat}", period, repeat)
    return result


def participant_bundle(target, run, case, practice, orientation):
    target.mkdir()
    arm = run["arm"]
    (target / "context.txt").write_text(case["context"] + "\n", encoding="utf-8")
    (target / "policy.txt").write_text(case["arms"][arm], encoding="utf-8")
    write(target / "orientation.json", {"common": orientation["common"], "guide": orientation[arm],
                                         "practice": {"context": practice["context"],
                                                      "policy": practice["arms"][arm],
                                                      "questions": practice["questions"]}})
    if run["track"] in ("human", "interpretation"):
        write(target / "questions.json", [{k:q[k] for k in ("id","prompt","kind")} for q in case["questions"]])
        write(target / "answer-template.json", [dict(id=q["id"], reason=None, **({"class":None} if q["kind"]=="scenario" else {})) for q in case["questions"]])
    else:
        (target / "starter.py").write_bytes((HERE / "starter.py").read_bytes())
        visible = [v for v in case["checks"] if v["visible"]]
        write(target / "visible.json", [{"data": v["data"], "expected": v["expected"]} for v in visible])
        (target / "test_visible.py").write_text(
            "import unittest, json, copy\nfrom pathlib import Path\nfrom starter import evaluate, api_version\n"
            "class Visible(unittest.TestCase):\n"
            "    def test_existing_api(self):\n        self.assertEqual(api_version(), 'pilot-r1')\n"
            "    def test_visible_example(self):\n"
            "        for v in json.loads(Path(__file__).with_name('visible.json').read_text()):\n"
            "            original = copy.deepcopy(v['data'])\n"
            "            self.assertIs(evaluate(v['data']), v['expected'])\n"
            "            self.assertEqual(v['data'], original)\n"
            "if __name__ == '__main__': unittest.main()\n", encoding="utf-8")


def prepare(out, seed, profile="full"):
    # Refuse overwrite. Controller output and bundles are separate from repo.
    out = out.resolve()
    require(not out.exists(), "output already exists")
    require(ROOT not in out.parents and out != ROOT, "write outside public repo")
    m, data, schedule = manifest(), load_cases(), allocations(seed, profile)
    out.mkdir(parents=True)
    write(out / "manifest.json", m)
    write(out / "allocation-key.json", schedule)
    participants = out / "participants"
    assessors = out / "assessors"
    reviewers = out / "reviewers"
    participants.mkdir()
    assessors.mkdir()
    reviewers.mkdir()
    orientation = read(HERE / "orientation.json")
    for run in schedule:
        case = data["cases"][run["case_id"]]
        participant_bundle(participants / run["run_id"], run, case, data["practice"], orientation)
        # No arm or subject, no stimulus/crosswalk; orchestrator provides redacted submission later.
        neutral = {"run_id": run["run_id"], "case_id": run["case_id"],
                   "revision": case["revision"], "track": run["track"],
                   "context": case["context"], "propositions": [
                       {k: p[k] for k in ("id", "meaning", "severity")} for p in case["canonical"]]}
        if run["track"] == "implementation":
            neutral["checks"] = case["checks"]
            write(reviewers / f"{run['run_id']}.json", {"run_id": run["run_id"],
                   "context": case["context"], "policy": case["arms"][run["arm"]],
                   "visible": [{k:v[k] for k in ("data","expected")} for v in case["checks"] if v["visible"]],
                   "starter_sha256": m["files"]["starter.py"],
                   "instruction": "Review the actual assigned patch, visible tests and policy. Identify numbered actionable material findings with concrete evidence; no oracle or other arm. Return an empty list if none.",
                   "finding_template": {"finding_id": None,"evidence": None,"severity": None,"description": None}})
        else:
            neutral["questions"] = case["questions"]
        write(assessors / f"{run['run_id']}.json", neutral)
    evidence = template(m, schedule, seed, data, profile)
    write(out / "evidence-draft.json", evidence)
    write(out / "bundle-hashes.json", {p.relative_to(out).as_posix(): sha(p.read_bytes())
                                       for p in sorted(out.rglob("*")) if p.is_file()})
    return out


def template(m, schedule, seed, data, profile="full"):
    # Explicit unapproved draft; cannot authorize real execution.
    return {"protocol": {"id": "D4.1", "revision": REVISION, "baseline": BASE, "profile": profile,
                         "candidate_blob": CANDIDATE_BLOB, "manifest_sha256": sha(json_bytes(m)),
                         "seed": seed, "freeze_utc": None, "budget": None, "approval": None,
                         "analysis_revision": "D4.1", "status": "synthetic_dry_run_only"},
            "cases": [{"id": id, "revision": c["revision"], "canonical_sha256": sha(json_bytes(c["canonical"])),
                       "context_sha256": sha(c["context"].encode()), "arms": {a: sha(s.encode()) for a,s in c["arms"].items()},
                       "questions_sha256": sha(json_bytes(c["questions"])),
                       "checks_sha256": sha(json_bytes(c["checks"])), "propositions": [p["id"] for p in c["canonical"]],
                       "semantic_approval": None, "test_approval": None, "classification": "public_pilot",
                       "validation": m["structural_validation"][id]} for id,c in data["cases"].items()],
            "configs": [{"id": "pilot-config", "model": None, "provider": None, "harness": None,
                         "environment": None, "settings": None, "tool_policy": None, "budget": None,
                         "isolation": None, "starter_sha256": m["files"]["starter.py"]}],
            "allocations": deepcopy(schedule), "events": [], "submissions": [], "assessments": [],
            "findings": [], "deviations": []}


def keyset(records, fields, label):
    keys = set()
    for record in records:
        key = tuple(record[f] for f in fields)
        require(all(x is not None for x in key) and key not in keys, "duplicate/missing " + label)
        keys.add(key)
    return keys


def digest(value):
    require(isinstance(value, str) and bool(HEX.fullmatch(value)), "invalid SHA-256")


def nonnegative(value):
    require(type(value) in (int, float) and 0 <= value < float("inf"), "invalid measured value")


def utc(value):
    require(isinstance(value, str) and value.endswith("Z"), "timestamp must be UTC")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(parsed.tzinfo == timezone.utc, "invalid UTC")
    return parsed


def validate_evidence(e, m):
    """Check the draft/dry-run subset; real freeze, approvals and consent still external."""
    p = e["protocol"]
    require(p["status"] == "synthetic_dry_run_only" and p["approval"] is None and p["freeze_utc"] is None,
            "this tool cannot admit or authenticate an experiment")
    require(m == manifest() and p["manifest_sha256"] == sha(json_bytes(m)), "manifest mismatch")
    data = load_cases()
    expected = template(m, allocations(p["seed"],p["profile"]), p["seed"], data,p["profile"])
    require(p == expected["protocol"] and e["cases"] == expected["cases"] and e["configs"] == expected["configs"],
            "frozen draft protocol/case/config mismatch")
    runs = {a["run_id"]: a for a in e["allocations"]}
    keyset(e["allocations"], ("run_id",), "allocation")
    require([{**a, "status": "not_started"} for a in e["allocations"]] == expected["allocations"], "allocation mismatch")
    require(all(a["status"] in STATUSES for a in runs.values()), "invalid allocation status")
    events = e["events"]
    event_keys = keyset(events, ("run_id", "phase", "attempt_id", "sequence"), "event")
    order = defaultdict(list)
    totals = defaultdict(lambda: defaultdict(float))
    missing = Counter()
    for v in events:
        run = runs.get(v["run_id"])
        require(run and run["status"] not in {"not_started", "withdrawn"}, "event for unavailable allocation")
        require(v["phase"] in PHASES[run["track"]] and v["status"] in TERMINAL, "invalid phase/status")
        require(type(v["sequence"]) is int and v["sequence"] >= 1, "invalid sequence")
        require(type(v["round"]) is int and 0 <= v["round"] <= 2, "invalid round")
        require((v["phase"] in {"ir", "repair"}) == (v["round"] > 0) or v["phase"] == "assessment", "round/phase mismatch")
        start, end = utc(v["start"]), utc(v["end"])
        for k in ("elapsed_seconds", "active_seconds"):
            nonnegative(v[k])
        require(end >= start and abs((end-start).total_seconds()-v["elapsed_seconds"]) < 0.001 and v["active_seconds"] <= v["elapsed_seconds"], "invalid time")
        for k in ("input_sha256", "output_sha256"):
            if v[k] is not None: digest(v[k])
        if v["status"] != "completed": require(bool(v["reason"]), "failure without reason")
        require(v["retry"] is False and v["parent_attempt"] is None, "administrative retries require later policy approval")
        order[v["run_id"]].append(v)
        totals[run["arm"]]["elapsed_seconds"] += v["elapsed_seconds"]
        totals[run["arm"]]["active_seconds"] += v["active_seconds"]
        # Disjoint metered categories only; never sum a provider total with its components.
        category_keys = keyset(v["usage"], ("category", "unit"), "usage")
        require(all(cat in {"input", "cached_input", "output", "reasoning", "tool", "cost"} and
                    (unit == "tokens" if cat != "cost" else bool(re.fullmatch("[A-Z]{3}",unit))) for cat,unit in category_keys), "unsupported units/categories")
        for usage in v["usage"]:
            require(usage["source"] in {"observed", "estimated", "unavailable"}, "bad usage source")
            k = (run["arm"], usage["category"], usage["unit"], usage["source"])
            if usage["value"] is None:
                require(usage["source"] == "unavailable" and bool(usage["reason"]), "missing reason")
                missing[k] += 1
            else:
                require(usage["source"] != "unavailable", "unavailable value")
                nonnegative(usage["value"])
                if usage["category"] == "cost": require(bool(usage["basis"]), "cost basis required")
                totals[run["arm"]]["/".join(k[1:])] += usage["value"]
    for rid, ev in order.items():
        require([v["sequence"] for v in ev] == list(range(1,len(ev)+1)), "event sequence/order")
        require(all(utc(a["end"]) <= utc(b["start"]) for a,b in zip(ev,ev[1:])), "overlapping sequential phases")
        track = runs[rid]["track"]
        phase_round = [(v["phase"], v["round"]) for v in ev if v["phase"] != "assessment"]
        allowed = ([("orientation",0),("interpretation",0)] if track=="human" else
                   [("interpretation",0)] if track=="interpretation" else
                   [("initial",0),("ir",1),("repair",1),("ir",2),("repair",2)])
        require(phase_round == allowed[:len(phase_round)], "invalid phase order")
    submissions = e["submissions"]
    subkeys = keyset(submissions, ("run_id","round"), "submission")
    for s in submissions:
        run = runs.get(s["run_id"])
        require(run and type(s["round"]) is int and 0 <= s["round"] <= (2 if run["track"] == "implementation" else 0), "bad submission round")
        digest(s["artifact_sha256"]); submitted = utc(s["submitted_utc"])
        phase = "repair" if s["round"] else ("initial" if run["track"]=="implementation" else "interpretation")
        require(any(v["phase"] == phase and v["round"] == s["round"] and v["status"] == "completed" and v["output_sha256"] == s["artifact_sha256"] and utc(v["end"]) == submitted for v in order[s["run_id"]]), "unlinked submission")
    for rid, ev in order.items():
        for v in ev:
            if v["phase"] in {"initial","interpretation","repair"} and v["status"] == "completed":
                require((rid,v["round"]) in subkeys, "completed phase without submission")
    assessments = e["assessments"]
    ask = keyset(assessments, ("run_id","round","assessor_id"), "assessment")
    for a in assessments:
        require((a["run_id"],a["round"]) in subkeys and type(a["strict_pass"]) is bool and type(a["blinded"]) is bool, "unlinked assessment")
        require(a["rubric"] == REVISION and a["role"] in {"assessor","adjudication"}, "assessment role/rubric")
        run = runs[a["run_id"]]; case = data["cases"][run["case_id"]]
        refs = {q["id"] for q in case["questions"]} if run["track"] != "implementation" else {p["id"] for p in case["canonical"]}
        require(set(a["judgments"]) == refs and all(type(v) is bool for v in a["judgments"].values()), "incomplete judgments")
        require(not a["strict_pass"] or all(a["judgments"].values()), "pass despite failed judgment")
        digest(a["evidence_sha256"])
    findings = e["findings"]
    fk = keyset(findings, ("run_id","round","finding_id"), "finding")
    for f in findings:
        require((f["run_id"],f["round"]) in subkeys, "unlinked finding")
        require(f["proposition"] in {p["id"] for p in data["cases"][runs[f["run_id"]]["case_id"]]["canonical"]}, "unknown finding proposition")
        require(f["severity"] in {"critical","material","minor"} and f["disposition"] in {"valid","duplicate","false_positive","missed"}, "finding category")
        require(f["role"] in {"workflow_review","outcome_assessment"} and type(f["corrected"]) is bool, "finding role")
        digest(f["evidence_sha256"])
    keyset(e["deviations"], ("event_id",), "deviation")
    for d in e["deviations"]:
        require(d["run_ids"] and set(d["run_ids"]) <= set(runs) and d["reason"] and d["disposition"], "invalid deviation")
        utc(d["discovered_utc"])
    summary = {}
    for track in PHASES:
        for arm in "ABC":
            group = [r for r in runs.values() if r["track"] == track and r["arm"] == arm]
            counts = Counter(r["status"] for r in group)
            assigned = len(group)
            correct_first = correct_final = 0
            judgment_numerator = judgment_denominator = 0
            for run in group:
                rid = run["run_id"]
                if track != "implementation" and run["status"] != "withdrawn":
                    judgment_denominator += len(data["cases"][run["case_id"]]["questions"])
                finals = sorted({s["round"] for s in submissions if s["run_id"] == rid})
                for round in finals:
                    votes = [a for a in assessments if a["run_id"] == rid and a["round"] == round]
                    # Require two distinct assessor roles; use explicit adjudication when votes disagree.
                    regular = [a for a in votes if a["role"] == "assessor"]
                    adj = [a for a in votes if a["role"] == "adjudication"]
                    require(len(regular) <= 2 and len(adj) <= 1, "too many assessment votes")
                    if len(regular) != 2: continue
                    agree = all(regular[0][k] == regular[1][k] for k in ("strict_pass","judgments"))
                    if not agree and not adj: continue
                    final = regular[0] if agree else adj[0]
                    if any(f["run_id"]==rid and f["round"]==round and f["severity"] in {"critical","material"} and f["disposition"] in {"valid","missed"} for f in findings):
                        require(not final["strict_pass"], "pass despite material finding")
                    if round==0:
                        correct_first += final["strict_pass"]
                        if track != "implementation": judgment_numerator += sum(final["judgments"].values())
                    if round==finals[-1] and run["status"]=="completed": correct_final += final["strict_pass"]
                if run["status"] in {"task_failure","infrastructure_failure"}:
                    require(any(v["status"]==run["status"] for v in order[rid]), "failure without phase evidence")
                if run["status"]=="completed":
                    terminal_phases=[v for v in order[rid] if v["phase"] != "assessment"]
                    require(terminal_phases and all(v["status"]=="completed" for v in terminal_phases), "completed with failed phase")
                    if track=="implementation":
                        require(any(v["phase"]=="ir" for v in terminal_phases), "completed without IR")
                    if track=="human":
                        require(terminal_phases[-1]["phase"]=="interpretation", "completed without interpretation")
                    require(finals and all(sum(a["role"]=="assessor" for a in assessments if a["run_id"]==rid and a["round"]==r)==2 for r in finals), "completed without assessors")
                    for r in finals:
                        votes=[a for a in assessments if a["run_id"]==rid and a["round"]==r]
                        regular=[a for a in votes if a["role"]=="assessor"]
                        agree=all(regular[0][k]==regular[1][k] for k in ("strict_pass","judgments"))
                        require(agree or any(a["role"]=="adjudication" for a in votes), "unresolved adjudication")
                if run["status"]=="withdrawn":
                    require(not finals and not order[rid], "withdrawn private evidence retained")
            summary[f"{track}/{arm}"]={"assigned":assigned,"status_counts":dict(counts),"first_strict_correct":correct_first,
                                         "final_strict_correct":correct_final,"judgment_correct":judgment_numerator,
                                         "judgment_denominator":judgment_denominator}
    return {"status":"synthetic_dry_run_only","groups":summary,"usage_phase_sums":{a:dict(v) for a,v in totals.items()},
            "missing_usage":{"/".join(k):v for k,v in missing.items()},
            "finding_counts":dict(Counter(f["disposition"] for f in findings))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command",required=True)
    sub.add_parser("check")
    pack=sub.add_parser("prepare");pack.add_argument("out",type=Path);pack.add_argument("--seed",type=int,required=True);pack.add_argument("--profile",choices=PROFILES,default="full")
    check=sub.add_parser("validate");check.add_argument("evidence",type=Path);check.add_argument("manifest",type=Path)
    args=parser.parse_args()
    try:
        if args.command=="check": print(json_bytes(manifest()).decode(),end="")
        elif args.command=="prepare": print(prepare(args.out,args.seed,args.profile))
        else: print(json_bytes(validate_evidence(read(args.evidence),read(args.manifest))).decode(),end="")
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.exit(1,f"Pilot check failed: {exc}\n")


if __name__=="__main__":
    main()
