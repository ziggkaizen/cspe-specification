"""Structural validator checks, using pinned prior fixtures and discriminating source pairs."""
import hashlib
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools.reference_parser import (
    CANDIDATE_BLOB, CANDIDATE_ID, parse_bytes, validate_bytes, validate_file,
)
from tools.reference_parser import validator

ROOT = Path(__file__).resolve().parents[2]
OLD_BLOB = "6fd493f2f7e53cfaee747dc0f51265ba64075e53"
FIXTURE_BLOB = "d6173ff5f947ceadb300f2d460fed23cc926f900"
SELECT = (CANDIDATE_ID, CANDIDATE_BLOB)
BASE = b"TYPE E ENTITY\nRULE R:\n  MUST 1 = 1\n"


def contract(declarations, body):
    return (declarations + "\nRULE R:\n" + body + "\n").encode("ascii")


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


class Tests(unittest.TestCase):
    def valid(self, source):
        result = validate_bytes(source, *SELECT)
        self.assertEqual(result["status"], "valid", result)
        self.assertEqual(result["diagnostics"], [])
        self.assertEqual(result["external_review"], "not_assessed")
        self.assertEqual(result["source_sha256"], hashlib.sha256(source).hexdigest())
        self.assertEqual(result["source_bytes"], len(source))
        self.assertEqual(result["candidate_blob"], CANDIDATE_BLOB)
        self.assertEqual(result["tool_version"], "d3.3")
        self.assertNotIn("tree", result)
        ast = result["ast"]
        self.assertEqual(set(ast), {"tree", "references", "term_types"})
        self.assertEqual(ast["tree"], parse_bytes(source, *SELECT)["tree"])
        self.assertEqual(list(ast["references"]), sorted(ast["references"]))
        self.assertEqual(list(ast["term_types"]), sorted(ast["term_types"]))
        return ast

    def rejected(self, source, phase, code, span=None):
        result = validate_bytes(source, *SELECT)
        status = "operational_failure" if phase in {"IO", "INTERNAL"} else "invalid"
        self.assertEqual(result["status"], status, result)
        self.assertIsNone(result["ast"])
        self.assertNotIn("tree", result)
        self.assertEqual(result["external_review"], "not_assessed")
        self.assertEqual(result["source_sha256"], hashlib.sha256(source).hexdigest())
        self.assertEqual(len(result["diagnostics"]), 1)
        d = result["diagnostics"][0]
        self.assertEqual((d["phase"], d["code"], d["severity"]), (phase, code, "error"))
        if span is not None:
            self.assertEqual(d["span"], span)
        if d["span"] is not None:
            self.assertTrue(0 <= d["span"][0] <= d["span"][1] <= len(source), d)
        return d

    def test_all_prior_fixtures_exact(self):
        raw = (ROOT / "conformance/d3-1/fixtures.json").read_bytes()
        self.assertEqual(git_blob(raw), FIXTURE_BLOB)
        self.assertEqual(git_blob((ROOT / "design/d2-candidate-c1.md").read_bytes()), CANDIDATE_BLOB)
        dataset = json.loads(raw)
        self.assertEqual(dataset["candidate_blob"], OLD_BLOB)
        counts = {"valid": 0, "invalid": 0}
        for case in dataset["cases"]:
            with self.subTest(case=case["id"]):
                source = case["source"].encode("utf-8")
                expected = case["expected"]
                if expected["status"] == "valid":
                    self.assertEqual(case["candidate_blob"], OLD_BLOB)
                    self.assertEqual(self.valid(source), expected["ast"])
                    counts["valid"] += 1
                else:
                    diagnostic = expected["diagnostic"]
                    if diagnostic["phase"] == "VERSION":
                        result = validate_bytes(source, case["candidate_id"], case["candidate_blob"])
                        self.assertEqual(result["status"], "invalid")
                        self.assertIsNone(result["ast"])
                        self.assertEqual(result["diagnostics"][0]["phase"], diagnostic["phase"])
                        self.assertEqual(result["diagnostics"][0]["code"], diagnostic["code"])
                        self.assertIsNone(result["diagnostics"][0]["span"])
                    else:
                        self.assertEqual(case["candidate_blob"], OLD_BLOB)
                        self.rejected(source, diagnostic["phase"], diagnostic["code"])
                    counts["invalid"] += 1
        self.assertEqual(counts, {"valid": 3, "invalid": 25})

    def test_global_and_local_namespaces(self):
        bad = [
            "TYPE E ENTITY\nTYPE E ENTITY",
            "TYPE E ENUM A, A",
            "TYPE E ENUM E",
            "TYPE E ENUM A\nTYPE F ENUM A",
            "TYPE E ENTITY\nPREDICATE E(E)",
            "TYPE E ENUM A\nACTION A(Event)",
            "TYPE E ENTITY\nVALUE x(E): E\nPREDICATE x(E)",
            "TYPE E ENTITY\nTYPE F RECORD x: E, x: E",
        ]
        for d in bad:
            with self.subTest(declarations=d):
                self.rejected(contract(d, "  MUST 1=1"), "NAME", "DUPLICATE_NAME")
        self.rejected(BASE+b"RULE R:\n  MUST 1=1\n", "NAME", "DUPLICATE_NAME")
        # Field and rule labels are not global declarations.
        self.valid(b"TYPE E ENTITY\nTYPE F RECORD E: E, R: E\nTYPE G RECORD E: E\n"
                   b"RULE E:\n  FOR ALL R IN E:\n    MUST R=R\nRULE R:\n  MUST 1=1\n")

    def test_type_order_and_roles(self):
        cases = [
            ("TYPE E RECORD x: E", "NAME", "TYPE_BEFORE_USE"),
            ("TYPE E SEQUENCE E", "NAME", "TYPE_BEFORE_USE"),
            ("TYPE E RECORD x: F\nTYPE F ENTITY", "NAME", "TYPE_BEFORE_USE"),
            ("TYPE E SEQUENCE F\nTYPE F ENTITY", "NAME", "TYPE_BEFORE_USE"),
            ("TYPE E RECORD x: F\nTYPE F RECORD x: E", "NAME", "TYPE_BEFORE_USE"),
            ("TYPE E RECORD x: Missing", "NAME", "UNKNOWN_NAME"),
            ("PREDICATE p(E)\nTYPE E ENTITY", "NAME", "TYPE_BEFORE_USE"),
            ("TYPE E ENTITY\nVALUE f(E): F\nTYPE F ENTITY", "NAME", "TYPE_BEFORE_USE"),
            ("TYPE E ENTITY\nACTION a(F)\nTYPE F ENTITY", "NAME", "TYPE_BEFORE_USE"),
            ("TYPE E ENUM A\nTYPE F RECORD x: A", "TYPE", "WRONG_ROLE"),
            ("TYPE E ENTITY\nPREDICATE p(E)\nTYPE F SEQUENCE p", "TYPE", "WRONG_ROLE"),
        ]
        for d, phase, code in cases:
            with self.subTest(declarations=d):
                self.rejected(contract(d, "  MUST 1=1"), phase, code)
        self.valid(contract("TYPE E ENTITY\nTYPE F RECORD x: E\nTYPE G SEQUENCE F", "  MUST 1=1"))

    def test_scope_and_reference_identity(self):
        d = "TYPE E ENTITY\nPREDICATE p(E)"
        source = contract(d, "  FOR ALL x IN E:\n    MUST p(x)\n  FOR ALL x IN E:\n    MUST p(x)")
        refs = self.valid(source)["references"]
        for i in (0, 1):
            self.assertEqual(refs[f"/rules/0/body/{i}/body/0/formula/args/0"],
                             {"decl": f"/rules/0/body/{i}/binder"})
        # Then-local binding is not visible in else, later siblings or following rules.
        for body in [
            "  FOR ALL x IN E:\n    MUST p(x)\n  MUST p(x)",
            "  IF 1=1:\n    FOR ALL x IN E:\n      MUST p(x)\n  ELSE:\n    MUST p(x)",
            "  IF EXISTS x IN E (p(x)):\n    MUST p(x)",
            "  MUST (EXISTS x IN E (p(x)) AND p(x))",
            "  FOR ALL x IN E:\n    MUST p(x)\nRULE Other:\n  MUST p(x)",
        ]:
            with self.subTest(body=body):
                self.rejected(contract(d, body), "NAME", "UNKNOWN_NAME")
        self.valid(contract(d, "  IF 1=1:\n    FOR ALL x IN E:\n      MUST p(x)\n"
                               "  ELSE:\n    FOR ALL x IN E:\n      MUST p(x)"))
        self.valid(contract(d, "  MUST (EXISTS x IN E (p(x)) AND EXISTS x IN E (p(x)))"))

    def test_shadowing_and_entity_domains(self):
        d = "TYPE E ENTITY\nTYPE A ENUM B\nTYPE Rec RECORD x: E\nTYPE Seq SEQUENCE E\nPREDICATE p(E)"
        for body in [
            "  FOR ALL E IN E:\n    MUST 1=1",
            "  MUST EXISTS B IN E (1=1)",
            "  MUST EXISTS p IN E (1=1)",
            "  FOR ALL x IN E:\n    MUST EXISTS x IN E (1=1)",
            "  MUST EXISTS x IN E (FOR ALL x IN E (1=1))",
            "  FOR ALL x IN E:\n    FOR ALL x IN E:\n      MUST 1=1",
        ]:
            with self.subTest(body=body):
                self.rejected(contract(d, body), "NAME", "SHADOWED_NAME")
        for t in ("Integer", "Bytes", "Seconds", "Time", "Text", "A", "Rec", "Seq"):
            with self.subTest(domain=t):
                self.rejected(contract(d, f"  MUST EXISTS x IN {t} (1=1)"), "TYPE", "NONENTITY_BINDER")
        self.rejected(contract(d, "  MUST EXISTS x IN B (1=1)"), "TYPE", "WRONG_ROLE")
        self.rejected(contract(d, "  MUST EXISTS x IN Missing (1=1)"), "NAME", "UNKNOWN_NAME")
        self.valid(contract(d, "  MUST EXACTLY 0 e IN Event (e=e)\n  MUST FOR ALL s IN Snapshot (s=INITIAL)"))

    def test_roles_arity_and_nominal_argument_types(self):
        d = "TYPE E ENTITY\nTYPE F ENTITY\nTYPE Choice ENUM YES\nPREDICATE p(E)\nVALUE f(E): E\nACTION go(E, F)"
        prefix = "  FOR ALL e IN E:\n    FOR ALL other IN F:\n      "
        for expr, phase, code in [
            ("MUST f(e)", "TYPE", "WRONG_ROLE"), ("MUST go(e, other)", "TYPE", "WRONG_ROLE"),
            ("MUST p(e)=e", "TYPE", "WRONG_ROLE"), ("MUST go(e, other)=e", "TYPE", "WRONG_ROLE"),
            ("MUST E(e)", "TYPE", "WRONG_ROLE"), ("MUST e(e)", "TYPE", "WRONG_ROLE"),
            ("MUST YES(e)", "TYPE", "WRONG_ROLE"), ("MUST E=E", "TYPE", "WRONG_ROLE"),
            ("MUST p(e,e)", "TYPE", "WRONG_ARITY"), ("MUST f(e,e)=e", "TYPE", "WRONG_ARITY"),
            ("MUST p(other)", "TYPE", "WRONG_TYPE"), ("MUST f(other)=e", "TYPE", "WRONG_TYPE"),
            ("MUST missing(e)", "NAME", "UNKNOWN_NAME"),
            ("e MUST go()", "TYPE", "WRONG_ARITY"), ("e MUST go(other,other)", "TYPE", "WRONG_ARITY"),
            ("e MAY go(e)", "TYPE", "WRONG_TYPE"), ("other MUST go(other)", "TYPE", "WRONG_TYPE"),
            ("e MUST p(other)", "TYPE", "WRONG_ROLE"), ("e MUST missing()", "NAME", "UNKNOWN_NAME"),
            ("1 MUST go(other)", "TYPE", "NONENTITY_ACTOR"), ("YES MUST go(other)", "TYPE", "NONENTITY_ACTOR"),
        ]:
            with self.subTest(expr=expr):
                self.rejected(contract(d, prefix+expr), phase, code)
        self.valid(contract(d, prefix+"f(e) MUST go(other)\n      e MAY go(other)\n      e MUST NOT go(other)"))
        for t in ("Integer", "Text", "Bytes", "Time", "Seconds"):
            self.rejected(contract(f"ACTION a({t})", "  MUST 1=1"), "TYPE", "NONENTITY_ACTOR")
        self.valid(contract("ACTION a(Event)\nACTION b(Snapshot)", "  FOR ALL e IN Event:\n    e MUST a()\n  INITIAL MAY b()"))

    def test_nominal_equality_and_ordering(self):
        d = ("TYPE E ENTITY\nTYPE F ENTITY\nTYPE A ENUM X\nTYPE B ENUM Y\n"
             "TYPE R1 RECORD a: Integer\nTYPE R2 RECORD a: Integer\n"
             "TYPE S1 SEQUENCE R1\nTYPE S2 SEQUENCE R1\n"
             "VALUE r1(E): R1\nVALUE r2(E): R2\nVALUE s1(E): S1\nVALUE s2(E): S2\n"
             "VALUE txt(E): Text\nVALUE clock(E): Time\nVALUE delay(E): Seconds")
        p = "  FOR ALL e IN E:\n    FOR ALL f IN F:\n      MUST "
        for expr in ("e=f", "X=Y", "r1(e)=r2(e)", "s1(e)=s2(e)", "1=1 bytes",
                     "1 bytes=1 seconds", "clock(e)=delay(e)", "delay(e)=1", "INITIAL=e"):
            with self.subTest(expr=expr):
                self.rejected(contract(d, p+expr), "TYPE", "WRONG_TYPE")
        for expr in ("e<e", "X<X", "r1(e)<r1(e)", "s1(e)<s1(e)", "txt(e)<txt(e)", "INITIAL<FINAL"):
            with self.subTest(expr=expr):
                self.rejected(contract(d, p+expr), "TYPE", "INVALID_ORDER")
        for expr in ("e=e", "X!=X", "r1(e)=r1(e)", "s1(e)=s1(e)", "txt(e)!=txt(e)",
                     "1<=2", "1 bytes>=0 bytes", "delay(e)>0 seconds",
                     "clock(e)<advance(clock(e), 1 seconds)"):
            with self.subTest(expr=expr):
                self.valid(contract(d, p+expr))

    def test_builtin_signatures_and_count_not_term(self):
        d = "VALUE t(Event): Time"
        p = "  FOR ALL e IN Event:\n    MUST "
        for expr, code in [
            ("before(e, INITIAL)", "WRONG_TYPE"), ("before(e)", "WRONG_ARITY"),
            ("pre(INITIAL)=FINAL", "WRONG_TYPE"), ("post(e, e)=INITIAL", "WRONG_ARITY"),
            ("advance(t(e), 1)=t(e)", "WRONG_TYPE"), ("advance(1 seconds,t(e))=t(e)", "WRONG_TYPE"),
            ("advance(t(e),1 seconds,1 seconds)=t(e)", "WRONG_ARITY"),
            ("before(e,e)=INITIAL", "WRONG_ROLE"), ("pre(e)", "WRONG_ROLE"),
        ]:
            self.rejected(contract(d, p+expr), "TYPE", code)
        ast = self.valid(contract(d, "  MUST EXACTLY 99999999999999999999999 e IN Event "
                                     "(before(e,e))\n  MUST INITIAL=FINAL"))
        self.assertNotIn("/rules/0/body/0/formula/count", ast["term_types"])
        self.assertEqual(ast["references"]["/rules/0/body/0/formula/domain"], {"builtin": "Event"})
        self.assertEqual(ast["references"]["/rules/0/body/0/formula/formula/callee"], {"builtin": "before"})

    def test_deterministic_span_and_fail_closed(self):
        source = contract("TYPE E ENTITY\nPREDICATE p(E)", "  MUST p(missing)")
        pos = source.index(b"missing")
        self.rejected(source, "NAME", "UNKNOWN_NAME", [pos, pos+7])
        source = contract("TYPE E ENTITY\nPREDICATE p(E)", "  MUST p(1)")
        pos = source.index(b"1")
        self.rejected(source, "TYPE", "WRONG_TYPE", [pos, pos+1])
        source = contract("TYPE E ENTITY\nPREDICATE p(E)", "  MUST p(1)\n  MUST unknown(1)")
        first = validate_bytes(source, *SELECT)
        self.assertEqual(first, validate_bytes(source, *SELECT))
        self.assertEqual(first["diagnostics"][0]["code"], "WRONG_TYPE")
        result = validate_bytes(BASE, *SELECT)
        result["ast"]["references"]["bad"] = {}
        self.assertNotIn("bad", validate_bytes(BASE, *SELECT)["ast"]["references"])
        parsed = parse_bytes(BASE, *SELECT)
        self.assertEqual(parsed["status"], "parsed")
        self.assertIsNone(parsed["ast"])

    def test_historical_corpus_discrepancy(self):
        raw = (ROOT / "research/evaluations/d2-4-consolidation.md").read_bytes()
        self.assertEqual(git_blob(raw), "7f616e8ad4ca55fbc26194418aca42e7e018b3d3")
        c12, c16 = re.findall(rb"(?m)^```cspe-d2-c1\n(.*?)^```$", raw, re.S)
        self.rejected(c12, "SYNTAX", "UNEXPECTED_TOKEN", [467,470])
        self.valid(c16)
        opening = b"IF NOT EXISTS resource IN Resource ("
        closing = b"AND granted(attempt, resource, gate_at(attempt))):"
        self.assertEqual(c12.count(opening), 1)
        self.assertEqual(c12.count(closing), 1)
        # Separate proposal already checked in D3.2; no historical rewrite.
        self.valid(c12.replace(opening, opening+b"(").replace(closing, closing[:-1]+b"):"))

    def test_operational_and_cli(self):
        with patch.object(validator, "_Resolver", side_effect=RuntimeError("synthetic")):
            self.rejected(BASE, "INTERNAL", "INTERNAL_FAILURE")
        with patch.object(validator, "_Resolver", side_effect=RecursionError):
            self.rejected(BASE, "INTERNAL", "RESOURCE_LIMIT")
        self.rejected(b" "*(1_048_576+1), "INTERNAL", "RESOURCE_LIMIT")
        self.rejected(b"\xff", "LEX", "INVALID_ENCODING", [0,1])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"input.cspe"
            argv = [sys.executable, "-m", "tools.reference_parser", str(path),
                    "--candidate-id", CANDIDATE_ID, "--candidate-blob", CANDIDATE_BLOB]
            def run():
                p = subprocess.run(argv, cwd=ROOT, capture_output=True, check=False)
                return p.returncode, json.loads(p.stdout), p.stdout
            rc, result, _ = run()
            self.assertEqual((rc, result["status"], result["diagnostics"][0]["code"]),
                             (2, "operational_failure", "IO_FAILURE"))
            self.assertIsNone(result["source_sha256"])
            self.assertIsNone(result["ast"])
            path.write_bytes(BASE)
            rc, result, raw = run()
            self.assertEqual(rc, 0)
            self.assertEqual(result, validate_bytes(BASE, *SELECT))
            self.assertEqual(raw, run()[2])
            self.assertEqual(path.read_bytes(), BASE)
            self.assertEqual(validate_file(path, *SELECT), result)
            path.write_bytes(contract("TYPE E ENTITY", "  MUST missing(1)"))
            rc, result, _ = run()
            self.assertEqual((rc, result["status"], result["diagnostics"][0]["code"]),
                             (1, "invalid", "UNKNOWN_NAME"))
            argv[-1] = OLD_BLOB
            rc, result, _ = run()
            self.assertEqual((rc, result["diagnostics"][0]["code"]), (1, "UNSUPPORTED_CANDIDATE"))
            self.assertIsNone(result["ast"])
            argv[-1] = CANDIDATE_BLOB
            if os.path.exists("/dev/full"):
                with open("/dev/full", "wb") as sink:
                    p = subprocess.run(argv, cwd=ROOT, stdout=sink, stderr=subprocess.PIPE, check=False)
                self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()
