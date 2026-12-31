"""D4.2 preparation and synthetic record regression tests."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

import oracle
import pilot


class Pilot(unittest.TestCase):
    def setUp(self):
        self.data = pilot.load_cases()
        self.manifest = pilot.manifest()
        self.schedule = pilot.allocations(4129)
        self.evidence = pilot.template(self.manifest, self.schedule, 4129, self.data)

    def test_structural_and_discriminators(self):
        self.assertEqual(set(self.manifest["structural_validation"]), {"C02","C03","C06","practice"})
        for case, c in self.data["cases"].items():
            for ref in oracle.REFERENCES[case]:
                self.assertTrue(all(p for _, p in oracle.check(ref,c["checks"])), (case,ref))
            hidden = [v for v in c["checks"] if not v["visible"]]
            for name, mutant in oracle.MUTANTS[case].items():
                self.assertTrue(any(not p for _,p in oracle.check(mutant,hidden)), (case,name))

    def test_schedule(self):
        self.assertEqual(self.schedule,pilot.allocations(4129))
        self.assertNotEqual(self.schedule,pilot.allocations(19))
        self.assertEqual(len(self.schedule),54)
        for track in pilot.PHASES:
            selected=[r for r in self.schedule if r["track"]==track]
            self.assertEqual(Counter((r["case_id"],r["arm"]) for r in selected),
                             {(c,a):2 for c in self.data["case_order"] for a in "ABC"})
            self.assertEqual(Counter((r["period"],r["arm"]) for r in selected),
                             {(p,a):2 for p in (1,2,3) for a in "ABC"})
        humans=[r for r in self.schedule if r["track"]=="human"]
        for person in {r["subject"] for r in humans}:
            self.assertEqual(len({r["case_id"] for r in humans if r["subject"]==person}),3)
            self.assertEqual(len({r["arm"] for r in humans if r["subject"]==person}),3)

    def test_reduced_agent_schedule(self):
        schedule=pilot.allocations(4129,"agent-reduced")
        self.assertEqual(len(schedule),18)
        self.assertEqual(schedule,pilot.allocations(4129,"agent-reduced"))
        for track in ("interpretation","implementation"):
            runs=[r for r in schedule if r["track"]==track]
            self.assertEqual(Counter((r["case_id"],r["arm"]) for r in runs),
                             {(c,a):1 for c in self.data["case_order"] for a in "ABC"})
            self.assertEqual(Counter((r["period"],r["arm"]) for r in runs),
                             {(p,a):1 for p in (1,2,3) for a in "ABC"})
        with tempfile.TemporaryDirectory() as tmp:
            path=pilot.prepare(Path(tmp)/"draft",4129,"agent-reduced")
            self.assertEqual(len(list((path/"participants").iterdir())),18)
            self.assertEqual(len(list((path/"reviewers").iterdir())),9)
            self.assertEqual(len(list((path/"assessors").iterdir())),18)
            summary=pilot.validate_evidence(pilot.read(path/"evidence-draft.json"),pilot.read(path/"manifest.json"))
            self.assertEqual(sum(g["assigned"] for g in summary["groups"].values()),18)
            self.assertEqual(sum(summary["groups"][f"human/{a}"]["assigned"] for a in "ABC"),0)

    def test_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=pilot.prepare(Path(tmp)/"draft",4129)
            self.assertEqual(len(list((out/"participants").iterdir())),54)
            self.assertEqual(len(list((out/"reviewers").iterdir())),18)
            for name, digest in pilot.read(out/"bundle-hashes.json").items():
                self.assertEqual(pilot.sha((out/name).read_bytes()),digest)
            for run in self.schedule:
                folder=out/"participants"/run["run_id"]
                names={p.name for p in folder.iterdir()}
                permitted={"context.txt","policy.txt","orientation.json"}
                self.assertNotIn("notation.md", names)
                if run["track"]=="implementation":
                    permitted |= {"starter.py","visible.json","test_visible.py"}
                    self.assertEqual(len(pilot.read(folder/"visible.json")),1)
                    review=pilot.read(out/"reviewers"/(run["run_id"]+".json"))
                    self.assertFalse({"checks","questions","canonical","propositions","arm","subject"} & set(review))
                    self.assertEqual(review["policy"],(folder/"policy.txt").read_text())
                else:
                    permitted |= {"questions.json","answer-template.json"}
                    self.assertTrue(all(set(q)=={"id","prompt","kind"} for q in pilot.read(folder/"questions.json")))
                self.assertEqual(names,permitted)
                assessment=pilot.read(out/"assessors"/(run["run_id"]+".json"))
                self.assertFalse({"arm","subject","arms","policy"} & set(assessment))
                self.assertTrue(all("mapping" not in p for p in assessment["propositions"]))
            with self.assertRaises(ValueError): pilot.prepare(out,4129)

    def completed(self):
        e=deepcopy(self.evidence)
        run=next(r for r in e["allocations"] if r["track"]=="implementation" and r["arm"]=="A")
        rid=run["run_id"];run["status"]="completed"
        h=pilot.sha(b"synthetic patch"); zero=pilot.sha(b"synthetic")
        e["events"].append(dict(run_id=rid,phase="initial",attempt_id="a1",sequence=1,round=0,
             start="2026-12-31T00:00:00Z",end="2026-12-31T00:00:10Z",
             elapsed_seconds=10,active_seconds=8,status="completed",reason=None,
             input_sha256=zero,output_sha256=h,retry=False,parent_attempt=None,
             usage=[dict(category="input",unit="tokens",source="observed",value=10,reason=None,basis=None),
                    dict(category="reasoning",unit="tokens",source="unavailable",value=None,reason="synthetic missing",basis=None)]))
        e["events"].append(dict(e["events"][0],phase="ir",attempt_id="r1",sequence=2,round=1,
             start="2026-12-31T00:00:10Z",end="2026-12-31T00:00:12Z",elapsed_seconds=2,active_seconds=2,
             input_sha256=h,output_sha256=zero,usage=[]))
        e["submissions"].append(dict(run_id=rid,round=0,artifact_sha256=h,submitted_utc="2026-12-31T00:00:10Z"))
        for n in (1,2):
            e["assessments"].append(dict(run_id=rid,round=0,assessor_id=f"synthetic-{n}",role="assessor",blinded=True,
                rubric=pilot.REVISION,judgments={p0["id"]:True for p0 in self.data["cases"][run["case_id"]]["canonical"]},
                strict_pass=True,evidence_sha256=zero))
        failed=next(r for r in e["allocations"] if r["track"]=="implementation" and r["arm"]=="B")
        failed["status"]="task_failure"
        e["events"].append(dict(e["events"][0],run_id=failed["run_id"],status="task_failure",reason="synthetic timeout",output_sha256=None))
        return e

    def test_dry_run_and_denominators(self):
        s=pilot.validate_evidence(self.evidence,self.manifest)
        self.assertEqual(sum(g["assigned"] for g in s["groups"].values()),54)
        self.assertEqual(sum(g["first_strict_correct"] for g in s["groups"].values()),0)
        e=self.completed()
        s=pilot.validate_evidence(e,self.manifest)
        self.assertEqual(s["groups"]["implementation/A"]["first_strict_correct"],1)
        self.assertEqual(s["groups"]["implementation/A"]["assigned"],6)
        self.assertEqual(s["groups"]["implementation/B"]["status_counts"]["task_failure"],1)
        self.assertEqual(s["usage_phase_sums"]["A"]["input/tokens/observed"],10)
        self.assertEqual(s["missing_usage"]["A/reasoning/tokens/unavailable"],1)

    def test_repair_and_adjudication(self):
        e=self.completed()
        original=e["submissions"][0]
        rid=original["run_id"]; h=pilot.sha(b"synthetic repair")
        old=e["assessments"][0]
        for a in e["assessments"]:
            a["strict_pass"]=False
            a["judgments"][next(iter(a["judgments"]))]=False
        e["events"].insert(2,dict(e["events"][1],phase="repair",attempt_id="fix",sequence=3,
             start="2026-12-31T00:00:12Z",end="2026-12-31T00:00:14Z",output_sha256=h))
        e["submissions"].append(dict(original,round=1,artifact_sha256=h,submitted_utc="2026-12-31T00:00:14Z"))
        for n in (1,2,3):
            e["assessments"].append(dict(old,round=1,assessor_id=f"synthetic-{n}",
                role="adjudication" if n==3 else "assessor",strict_pass=n!=2,
                judgments={k:True for k in old["judgments"]}))
        e["findings"].append(dict(run_id=rid,round=0,finding_id="F1",proposition=next(iter(old["judgments"])),
            severity="material",disposition="valid",role="workflow_review",corrected=True,evidence_sha256=h))
        s=pilot.validate_evidence(e,self.manifest)
        self.assertEqual(s["groups"]["implementation/A"]["first_strict_correct"],0)
        self.assertEqual(s["groups"]["implementation/A"]["final_strict_correct"],1)
        self.assertEqual(s["finding_counts"],{"valid":1})
        e["assessments"].pop()
        with self.assertRaises(ValueError): pilot.validate_evidence(e,self.manifest)

    def test_reject_corruption(self):
        def invalid(mut):
            e=self.completed();mut(e)
            with self.assertRaises((ValueError,KeyError,TypeError)): pilot.validate_evidence(e,self.manifest)
        invalid(lambda e:e["allocations"].pop())
        invalid(lambda e:e["events"].append(deepcopy(e["events"][0])))
        invalid(lambda e:e["events"][0].update(elapsed_seconds=-1))
        invalid(lambda e:e["events"][0]["usage"][0].update(value=-2))
        invalid(lambda e:e["events"][0]["usage"][0].update(unit="words"))
        invalid(lambda e:e["events"][0].update(phase="repair",round=1))
        invalid(lambda e:e["events"][0].update(output_sha256="0"*64))
        invalid(lambda e:e["assessments"].pop())
        invalid(lambda e:e["assessments"][1].update(strict_pass=False))
        invalid(lambda e:e["protocol"].update(approval="invented"))
        invalid(lambda e:e["cases"][0].update(context_sha256="0"*64))
        invalid(lambda e:e["allocations"][0].update(arm="D"))
        invalid(lambda e:e["events"][0].update(retry=True))
        def orphan_repair(e):
            e["events"].insert(2,dict(e["events"][1],phase="repair",attempt_id="fix",sequence=3,
                start="2026-12-31T00:00:12Z",end="2026-12-31T00:00:14Z",elapsed_seconds=2,
                active_seconds=2,output_sha256="f"*64))
        invalid(orphan_repair)
        e=self.completed();rid=e["submissions"][0]["run_id"]
        e["events"].insert(2,dict(e["events"][1],phase="repair",attempt_id="fix",sequence=3,
                start="2026-12-31T00:00:12Z",end="2026-12-31T00:00:14Z",elapsed_seconds=2,
                active_seconds=2,status="task_failure",reason="synthetic failure",output_sha256=None))
        next(r for r in e["allocations"] if r["run_id"]==rid)["status"]="task_failure"
        s=pilot.validate_evidence(e,self.manifest)
        self.assertEqual(s["groups"]["implementation/A"]["first_strict_correct"],1)
        self.assertEqual(s["groups"]["implementation/A"]["final_strict_correct"],0)


if __name__=="__main__":
    unittest.main()
