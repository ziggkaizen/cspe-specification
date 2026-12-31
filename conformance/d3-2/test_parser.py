"""Syntax-only regression tests, independently expected prior ASTs and focused cases."""
import hashlib
import json
import random
import re
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.reference_parser import CANDIDATE_BLOB, CANDIDATE_ID, parse_bytes, parse_file
from tools.reference_parser import parser

ROOT = Path(__file__).resolve().parents[2]
OLD = "6fd493f2f7e53cfaee747dc0f51265ba64075e53"
FIXTURE_BLOB = "d6173ff5f947ceadb300f2d460fed23cc926f900"
BASE = b"TYPE T ENTITY\nRULE R:\n  MUST 1 = 1\n"
PREFIX = b"TYPE T ENTITY\nRULE R:\n"


def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def parse(source):
    return parse_bytes(source, CANDIDATE_ID, CANDIDATE_BLOB)


def name(text, a, b):
    return dict(kind="name", span=[a, b], text=text)


def integer(value, a, b):
    return dict(kind="integer", span=[a, b], value=value)


def without_spans(value):
    if isinstance(value, dict):
        return {k: without_spans(v) for k, v in value.items() if k != "span"}
    if isinstance(value, list):
        return [without_spans(v) for v in value]
    return value


class Tests(unittest.TestCase):
    def parsed(self, source):
        result = parse(source)
        self.assertEqual(result["status"], "parsed", result)
        self.assertEqual(result["diagnostics"], [])
        self.assertIsNone(result["ast"])
        self.assertEqual(result["external_review"], "not_assessed")
        self.assertEqual(result["source_sha256"], hashlib.sha256(source).hexdigest())
        self.assertEqual(result["source_bytes"], len(source))
        self.assertEqual(result["tree"]["span"], [0, len(source)])
        return result["tree"]

    def rejected(self, source, phase, code, span=None):
        result = parse(source)
        expected_status = "operational_failure" if phase in {"INTERNAL", "IO"} else "invalid"
        self.assertEqual(result["status"], expected_status, result)
        self.assertIsNone(result["tree"])
        self.assertIsNone(result["ast"])
        self.assertEqual(result["source_sha256"], hashlib.sha256(source).hexdigest())
        self.assertEqual(len(result["diagnostics"]), 1)
        diag = result["diagnostics"][0]
        self.assertEqual((diag["phase"], diag["code"], diag["severity"]), (phase, code, "error"), result)
        self.assertTrue(diag["message"])
        if span is not None:
            self.assertEqual(diag["span"], span)
        if diag["span"] is not None:
            a, b = diag["span"]
            self.assertTrue(0 <= a <= b <= len(source), result)
        return diag

    def test_pins_and_prior_fixtures(self):
        self.assertEqual(git_blob((ROOT / "design/d2-candidate-c1.md").read_bytes()), CANDIDATE_BLOB)
        raw = (ROOT / "conformance/d3-1/fixtures.json").read_bytes()
        self.assertEqual(git_blob(raw), FIXTURE_BLOB)
        dataset = json.loads(raw)
        self.assertEqual(dataset["candidate_blob"], OLD)
        counts = dict(parsed=0, rejected=0, deferred=0)
        for case in dataset["cases"]:
            with self.subTest(case=case["id"]):
                source = case["source"].encode("utf-8")
                expected = case["expected"]
                phase = expected.get("diagnostic", {}).get("phase")
                if phase == "VERSION":
                    # Preserve deliberately unsupported selectors exactly.
                    result = parse_bytes(source, case["candidate_id"], case["candidate_blob"])
                    self.assertEqual(result["status"], "invalid")
                    self.assertEqual(result["diagnostics"][0]["code"], "UNSUPPORTED_CANDIDATE")
                    self.assertEqual(result["diagnostics"][0]["phase"], "VERSION")
                    self.assertIsNone(result["diagnostics"][0]["span"])
                    self.assertIsNone(result["tree"])
                    self.assertIsNone(result["ast"])
                    counts["rejected"] += 1
                else:
                    # Explicit D3.2 re-selection of unchanged source/expectations, never
                    # automatic migration in the parser or mutation of historical fixtures.
                    self.assertEqual(case["candidate_id"], CANDIDATE_ID)
                    self.assertEqual(case["candidate_blob"], OLD)
                    if expected["status"] == "valid":
                        self.assertEqual(self.parsed(source), expected["ast"]["tree"])
                        counts["parsed"] += 1
                    elif phase in {"LEX", "LAYOUT", "SYNTAX"}:
                        self.rejected(source, phase, expected["diagnostic"]["code"])
                        counts["rejected"] += 1
                    else:
                        self.assertIn(phase, {"NAME", "TYPE"})
                        self.parsed(source)  # Syntax success is NOT structural validity.
                        counts["deferred"] += 1
        self.assertEqual(counts, {"parsed": 3, "rejected": 14, "deferred": 11})

    def test_exact_small_ast(self):
        expected = dict(kind="fragment", span=[0, 35], declarations=[
            dict(kind="entity", span=[0, 13], name=name("T", 5, 6))
        ], rules=[
            dict(kind="rule", span=[14, 34], name=name("R", 19, 20), body=[
                dict(kind="must", span=[24, 34], formula=dict(
                    kind="comparison", span=[29, 34], operator="=",
                    left=integer("1", 29, 30), right=integer("1", 33, 34)))
            ])
        ])
        self.assertEqual(self.parsed(BASE), expected)

    def test_eof_and_blank_space(self):
        original = self.parsed(BASE)
        for source in [BASE.rstrip(b"\n"), BASE.rstrip(b"\n")+b"   ",
                       BASE.replace(b"\n", b"\r\n"),
                       b" \n" + BASE.replace(b"\n", b"  \n\n") + b"  ",
                       BASE.replace(b"\n", b"\r\n").rstrip(b"\r\n")]:
            with self.subTest(source=source):
                self.assertEqual(without_spans(self.parsed(source)), without_spans(original))
        no_lf = BASE.rstrip(b"\n")
        self.assertEqual(self.parsed(no_lf)["rules"][-1]["span"], [14, 34])
        incomplete = PREFIX + b"  MUST 1 =   "
        self.rejected(incomplete, "SYNTAX", "UNEXPECTED_EOF", [len(incomplete)]*2)
        incomplete = PREFIX + b"  MUST (1 = 1"
        self.rejected(incomplete, "LAYOUT", "UNBALANCED_PARENTHESES", [len(incomplete)]*2)
        incomplete = PREFIX.rstrip(b"\n")
        self.rejected(incomplete, "SYNTAX", "UNEXPECTED_EOF", [len(incomplete)]*2)

    def test_reserved_identifiers_all_positions(self):
        cases = [
            b"TYPE Integer ENTITY\nRULE R:\n  MUST 1 = 1\n",
            b"TYPE TYPE ENTITY\nRULE R:\n  MUST 1 = 1\n",
            b"TYPE E ENUM INITIAL\nRULE R:\n  MUST 1 = 1\n",
            b"TYPE E RECORD Text: Text\nRULE R:\n  MUST 1 = 1\n",
            b"TYPE E RECORD IF: Text\nRULE R:\n  MUST 1 = 1\n",
            b"TYPE E ENTITY\nPREDICATE before(E)\nRULE R:\n  MUST 1 = 1\n",
            b"TYPE E ENTITY\nVALUE advance(E): E\nRULE R:\n  MUST 1 = 1\n",
            b"TYPE E ENTITY\nACTION pre(E)\nRULE R:\n  MUST 1 = 1\n",
            b"TYPE T ENTITY\nRULE Snapshot:\n  MUST 1 = 1\n",
            b"TYPE T ENTITY\nRULE IF:\n  MUST 1 = 1\n",
            PREFIX + b"  FOR ALL Event IN T:\n    MUST 1 = 1\n",
            PREFIX + b"  MUST EXISTS FINAL IN T (1 = 1)\n",
            PREFIX + b"  MUST EXACTLY 1 Time IN T (1 = 1)\n",
        ]
        for source in cases:
            with self.subTest(source=source):
                self.rejected(source, "SYNTAX", "UNEXPECTED_TOKEN")
        # Case-sensitive, labels retain separate/local namespaces.
        self.parsed(b"TYPE T ENTITY\nTYPE E RECORD T: Text, integer: Integer\nRULE T:\n  MUST pre(x) = INITIAL\n")

    def test_continuation_quantifier_and_quantity(self):
        flat = PREFIX + b"  MUST (FOR ALL x IN T (f(x)) AND 0 bytes <= 999999999999999999999 bytes)\n"
        folded = PREFIX + b"  MUST (FOR\n    ALL x IN T (f(x)) AND 0\n    bytes <= 999999999999999999999 bytes\n    )\n"
        one, two = self.parsed(flat), self.parsed(folded)
        self.assertEqual(without_spans(one), without_spans(two))
        qty = two["rules"][0]["body"][0]["formula"]["formulas"][1]["left"]
        self.assertEqual(qty["value"], "0")
        self.assertEqual(folded[slice(*qty["span"])], b"0\n    bytes")
        flat = PREFIX + b"  owner(x) MUST NOT run()\n"
        folded = PREFIX + b"  owner(\n    x) MUST NOT run()\n"
        self.assertEqual(without_spans(self.parsed(flat)), without_spans(self.parsed(folded)))
        flat = PREFIX + b"  IF (p(x)):\n    MUST 1 = 1\n"
        folded = PREFIX + b"  IF (\n    p(x)):\n    MUST 1 = 1\n"
        self.assertEqual(without_spans(self.parsed(flat)), without_spans(self.parsed(folded)))

    def test_bad_continuations(self):
        cases = [
            (PREFIX+b"  MUST (\n    \n    1 = 1)\n", "LAYOUT", "INVALID_CONTINUATION"),
            (PREFIX+b"  MUST (\n      1 = 1)\n", "LAYOUT", "INVALID_CONTINUATION"),
            (PREFIX+b"  MUST (\n    (1 = 1) AND\n      (1 = 1))\n", "LAYOUT", "INVALID_CONTINUATION"),
            (PREFIX+b"  MUST (1 = 1\n  )\n", "LAYOUT", "INVALID_CONTINUATION"),
            (PREFIX+b"  MUST 1 = 1\n    MUST 2 = 2\n", "LAYOUT", "INVALID_INDENT"),
            (b"TYPE T RECORD f: X(\n  z)\nRULE R:\n  MUST 1 = 1\n", "LAYOUT", "INVALID_CONTINUATION"),
            (PREFIX+b"  FOR ALL x IN T (\n    1 = 1):\n    MUST 1 = 1\n", "LAYOUT", "INVALID_CONTINUATION"),
            (PREFIX+b"  MUST (1 = 1\n    MUST 2 = 2)\n", "SYNTAX", "UNEXPECTED_TOKEN"),
            (PREFIX+b"  MUST p(foo\n    bar)\n", "SYNTAX", "UNEXPECTED_TOKEN"),
            (PREFIX+b"  MUST 1 = 1)\n", "LAYOUT", "UNBALANCED_PARENTHESES"),
        ]
        for source, phase, code in cases:
            with self.subTest(source=source):
                self.rejected(source, phase, code)

    def test_physical_and_lexical_rejections(self):
        cases = [
            (b"\xff", "LEX", "INVALID_ENCODING", [0, 1]),
            (b"\xe2\x82", "LEX", "INVALID_ENCODING", [0, 2]),
            (b"\xef\xbb\xbf"+BASE, "LEX", "INVALID_CHARACTER", [0, 3]),
            (b"\t"+BASE, "LEX", "INVALID_CHARACTER", [0, 1]),
            (b"\r"+BASE, "LEX", "INVALID_CHARACTER", [0, 1]),
            (b"\x00"+BASE, "LEX", "INVALID_CHARACTER", [0, 1]),
            (b"\xc2\xa0"+BASE, "LEX", "INVALID_CHARACTER", [0, 2]),
        ]
        for source, phase, code, span in cases:
            with self.subTest(source=source):
                self.rejected(source, phase, code, span)
        for expr, code in [
            (b"01 = 1", "INVALID_LITERAL"), (b"-0 = 0", "INVALID_LITERAL"),
            (b"+1 = 1", "INVALID_LITERAL"), (b"1.0 = 1", "INVALID_LITERAL"),
            (b"1e3 = 1000", "INVALID_TOKEN_GAP"), (b"1_000 = 1000", "INVALID_CHARACTER"),
            (b"-1 bytes = 1 bytes", "INVALID_LITERAL"), (b"1bytes = 1 bytes", "INVALID_TOKEN_GAP"),
            (b"1  seconds = 1 seconds", "INVALID_TOKEN_GAP"), (b"EXACTLY -1 x IN T (1=1)", "INVALID_LITERAL"),
            (b"FOR  ALL x IN T (1=1)", "INVALID_TOKEN_GAP"), (b"1 ! 2", "INVALID_CHARACTER"),
            (b'"x" = "x"', "INVALID_CHARACTER"), (b"p(x) # comment", "INVALID_CHARACTER"),
        ]:
            with self.subTest(expr=expr):
                self.rejected(PREFIX+b"  MUST "+expr+b"\n", "LEX", code)
        self.rejected(PREFIX+b"  x MUST  NOT run()\n", "LEX", "INVALID_TOKEN_GAP")
        self.parsed(PREFIX+b"  MUST  NOT  1=2\n")  # static negation: no special multiword gap.
        self.parsed(PREFIX+b"  MUST -999999999999999999999999999999<=0\n")

    def test_invalid_syntax_and_full_consumption(self):
        cases = [
            b"", b"\n  \n", b"RULE R:\n  MUST 1=1\n", b"TYPE T ENTITY\n",
            PREFIX+b"  MUST p()\n", PREFIX+b"  MUST p(x,)\n",
            PREFIX+b"  MUST 1=2=3\n", PREFIX+b"  MUST (1=1 AND 2=2 OR 3=3)\n",
            PREFIX+b"  MUST 1=1 AND 2=2\n", PREFIX+b"  MUST (1=1 AND)\n",
            PREFIX+b"  MUST EXACTLY x IN T (1=1)\n",
            PREFIX+b"  MUST 1=1\nTYPE U ENTITY\n",
            PREFIX+b"  MUST 1=1 extra\n", PREFIX+b"  MUST 1=1\n  ELSE:\n    MUST 1=1\n",
            PREFIX+b"  IF 1=1:\n  MUST 2=2\n",
            b"TYPE T ENUM\nRULE R:\n  MUST 1=1\n",
            b"TYPE T RECORD x:\nRULE R:\n  MUST 1=1\n",
            b"TYPE T ENTITY\nPREDICATE p()\nRULE R:\n  MUST 1=1\n",
        ]
        for source in cases:
            with self.subTest(source=source):
                r = parse(source)
                self.assertEqual(r["status"], "invalid", r)
                self.assertEqual(r["diagnostics"][0]["phase"], "SYNTAX", r)
                self.assertIsNone(r["tree"])
        for source in [b" TYPE T ENTITY\n", PREFIX+b"    MUST 1=1\n",
                       PREFIX+b"  IF 1=1:\n    MUST 1=1\n   MUST 2=2\n"]:
            with self.subTest(source=source):
                self.rejected(source, "LAYOUT", "INVALID_INDENT")

    def test_nested_else_and_call_atom(self):
        s = PREFIX+b"  IF p(x):\n    IF p(y):\n      a MUST run()\n    ELSE:\n      a MAY run()\n  ELSE:\n    MUST p(x) = p(y)\n"
        body = self.parsed(s)["rules"][0]["body"][0]
        self.assertEqual(body["condition"]["kind"], "predicate_call")
        self.assertEqual(body["then_body"][0]["else_body"][0]["modality"], "MAY")
        self.assertEqual(body["else_body"][0]["formula"]["left"]["kind"], "value_call")
        self.assertEqual(body["else_body"][0]["formula"]["right"]["kind"], "value_call")
        self.assertEqual(body["span"][1], len(s)-1)

    def test_version_fail_closed_and_deterministic(self):
        for selected in [(CANDIDATE_ID, OLD), ("K1", CANDIDATE_BLOB), (CANDIDATE_ID, "0"*40)]:
            with self.subTest(selected=selected):
                r = parse_bytes(b"\xff", *selected)
                self.assertEqual(r["status"], "invalid")
                self.assertEqual(r["diagnostics"][0]["code"], "UNSUPPORTED_CANDIDATE")
                self.assertIsNone(r["diagnostics"][0]["span"])
                self.assertIsNone(r["tree"])
        for source in [BASE, b"\xff", PREFIX+b"  MUST 1 = 2 junk\n"]:
            self.assertEqual(parse(source), parse(source))
        r = parse(BASE)
        r["tree"]["rules"].clear()
        self.assertEqual(len(parse(BASE)["tree"]["rules"]), 1)

    def test_operational_failures_and_io(self):
        self.rejected(b" "* (parser.MAX_SOURCE_BYTES+1), "INTERNAL", "RESOURCE_LIMIT")
        deep = PREFIX+b"  MUST "+b"("*101+b"1=1"+b")"*101
        self.rejected(deep, "INTERNAL", "RESOURCE_LIMIT")
        deep = PREFIX+b"  MUST "+b"NOT "*101+b"1=1"
        self.rejected(deep, "INTERNAL", "RESOURCE_LIMIT")
        deep = PREFIX+b"".join(b"  "*i+b"FOR ALL a IN T:\n" for i in range(1,102))+b"  "*102+b"MUST 1=1\n"
        self.rejected(deep, "INTERNAL", "RESOURCE_LIMIT")
        with patch.object(parser, "_layout", side_effect=RuntimeError("synthetic")):
            self.rejected(BASE, "INTERNAL", "INTERNAL_FAILURE")
        with patch.object(parser, "_layout", side_effect=RecursionError):
            self.rejected(BASE, "INTERNAL", "RESOURCE_LIMIT")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"body.cspe"
            r = parse_file(path, CANDIDATE_ID, CANDIDATE_BLOB)
            self.assertEqual((r["status"], r["diagnostics"][0]["code"]), ("operational_failure", "IO_FAILURE"))
            self.assertIsNone(r["source_sha256"])
            self.assertIsNone(r["ast"])
            self.assertIsNone(r["tree"])
            r = parse_file(path, CANDIDATE_ID, OLD)
            self.assertEqual(r["diagnostics"][0]["code"], "UNSUPPORTED_CANDIDATE")
            path.write_bytes(BASE)
            self.assertEqual(parse_file(path, CANDIDATE_ID, CANDIDATE_BLOB), parse(BASE))
            self.assertEqual(path.read_bytes(), BASE)
            path.write_bytes(b" "*(parser.MAX_SOURCE_BYTES+1))
            r = parse_file(path, CANDIDATE_ID, CANDIDATE_BLOB)
            self.assertEqual(r["diagnostics"][0]["code"], "RESOURCE_LIMIT")
            self.assertIsNone(r["source_bytes"])
            self.assertIsNone(r["tree"])

    def test_historical_d2_4_corpus_discrepancy(self):
        # The historical evidence is not a second grammar authority. Pin and
        # preserve its source, then explicitly test both actual example bodies.
        raw = (ROOT / "research/evaluations/d2-4-consolidation.md").read_bytes()
        self.assertEqual(git_blob(raw), "7f616e8ad4ca55fbc26194418aca42e7e018b3d3")
        blocks = re.findall(rb"(?m)^```cspe-d2-c1\n(.*?)^```$", raw, re.S)
        self.assertEqual(len(blocks), 2)
        c12, c16 = blocks
        self.assertEqual(hashlib.sha256(c12).hexdigest(),
                         "a5cf078a26f9fff2548c7256b5edbaa3cdaedf3af55f669e6630860612ab997e")
        self.assertEqual(hashlib.sha256(c16).hexdigest(),
                         "6b6fd3210f43ab06f970eee84619146716e7254b5b53e04b5f40267ac18cd057")
        self.rejected(c12, "SYNTAX", "UNEXPECTED_TOKEN", [467, 470])
        self.assertEqual(c12[467:470], b"AND")
        self.parsed(c16)
        # Syntax candidate only: make the explicit homogeneous AND group
        # required by the EBNF. This is NOT a silent historical repair.
        opening = b"IF NOT EXISTS resource IN Resource ("
        closing = b"AND granted(attempt, resource, gate_at(attempt))):"
        self.assertEqual(c12.count(opening), 1)
        self.assertEqual(c12.count(closing), 1)
        proposed = c12.replace(opening, opening+b"(").replace(closing, closing[:-1]+b"):")
        tree = self.parsed(proposed)
        condition = tree["rules"][0]["body"][0]["body"][0]["condition"]
        self.assertEqual(condition["kind"], "not")
        self.assertEqual(condition["formula"]["kind"], "quantifier")
        self.assertEqual(condition["formula"]["formula"]["kind"], "and")
        self.assertEqual(len(condition["formula"]["formula"]["formulas"]), 3)

    def test_bounded_mutation_safety(self):
        rng = random.Random(13)
        for index in range(500):
            source = bytearray(BASE)
            for _ in range(rng.randint(1, 4)):
                pos = rng.randrange(len(source)+1)
                if pos < len(source) and rng.randrange(2):
                    del source[pos]
                else:
                    source[pos:pos] = bytes([rng.randrange(256)])
            source = bytes(source)
            result = parse(source)
            with self.subTest(index=index):
                self.assertIn(result["status"], {"parsed", "invalid"}, result)
                self.assertIsNone(result["ast"])
                if result["status"] == "parsed":
                    self.assertEqual(result["tree"]["span"], [0, len(source)])
                else:
                    self.assertIsNone(result["tree"])
                    span = result["diagnostics"][0]["span"]
                    self.assertIsNotNone(span)
                    self.assertTrue(0 <= span[0] <= span[1] <= len(source))

    def test_precise_diagnostic_spans(self):
        s = PREFIX+b"  MUST 01 = 1\n"
        a = s.index(b"01")
        self.rejected(s, "LEX", "INVALID_LITERAL", [a, a+2])
        s = PREFIX+b"   MUST 1=1\n"
        a = len(PREFIX)
        self.rejected(s, "LAYOUT", "INVALID_INDENT", [a, a+3])
        s = PREFIX+b"  MUST (1=1\r\n    AND 2=2 OR 3=3)\r\n"
        a = s.index(b"OR")
        self.rejected(s, "SYNTAX", "UNEXPECTED_TOKEN", [a, a+2])
        s = PREFIX+b"  MUST 1 =\r\n"
        a = s.index(b"\r\n")
        self.rejected(s, "SYNTAX", "UNEXPECTED_TOKEN", [a, a+2])


if __name__ == "__main__":
    unittest.main()
