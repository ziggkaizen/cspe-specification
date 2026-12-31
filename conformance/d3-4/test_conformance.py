"""D3.4 corpus audit and independent structural discriminators."""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import re
import unittest

from jsonschema import Draft202012Validator

from tools.reference_parser import CANDIDATE_ID, CANDIDATE_BLOB, parse_bytes, validate_bytes
from tools.reference_parser import parser

ROOT = Path(__file__).resolve().parents[2]
SELECT = (CANDIDATE_ID, CANDIDATE_BLOB)
CORPUS = Path(__file__).with_name("corpus.json")
BASE = b"TYPE E ENTITY\nRULE R:\n"
FENCES = re.compile(rb"(?m)^```(cspe-[^\r\n]+)\n(.*?)^```$", re.S)


def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def source_hash(data):
    return hashlib.sha256(data).hexdigest()


def inspect_fixture():
    # Reuse the previous independent representation checker, not parser internals.
    spec = importlib.util.spec_from_file_location("d31_check_seeds", ROOT/"conformance/d3-1/check_seeds.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.inspect, module.strip_spans


INSPECT, STRIP_SPANS = inspect_fixture()
SCHEMA = Draft202012Validator(json.loads((ROOT/"conformance/d3-1/ast.schema.json").read_bytes()))


class Audit(unittest.TestCase):
    def checked(self, source, expected, selector=SELECT, diagnostic=None):
        result = validate_bytes(source, *selector)
        self.assertEqual(result["status"], expected, result)
        self.assertEqual(result["candidate_id"], selector[0])
        self.assertEqual(result["candidate_blob"], selector[1])
        self.assertEqual(result["source_sha256"], source_hash(source))
        self.assertEqual(result["source_bytes"], len(source))
        self.assertEqual(result["external_review"], "not_assessed")
        self.assertNotIn("tree", result)
        if expected == "valid":
            self.assertEqual(result["diagnostics"], [])
            self.assertEqual(result["ast"]["tree"], parse_bytes(source, *SELECT)["tree"])
        else:
            self.assertIsNone(result["ast"])
            self.assertEqual(len(result["diagnostics"]), 1)
            d = result["diagnostics"][0]
            self.assertEqual(d["severity"], "error")
            if diagnostic:
                for k,v in diagnostic.items():
                    self.assertEqual(d[k], v, (k, d))
            if d["span"] is not None:
                self.assertTrue(0 <= d["span"][0] <= d["span"][1] <= len(source))
        return result

    def inspect_ast(self, result, source):
        SCHEMA.validate(result["ast"])
        INSPECT(result["ast"], source)

    def test_every_historical_fenced_body(self):
        manifest = json.loads(CORPUS.read_bytes())
        self.assertEqual((manifest["candidate_id"], manifest["candidate_blob"]), SELECT)
        self.assertEqual(git_blob((ROOT/"design/d2-candidate-c1.md").read_bytes()), SELECT[1])
        paths = set()
        counts = dict(original=0, selected_valid=0, selected_invalid=0, proposals=0)
        ids = set()
        for doc in manifest["documents"]:
            path = ROOT/doc["path"]
            self.assertNotIn(doc["path"], paths)
            paths.add(doc["path"])
            raw = path.read_bytes()
            self.assertEqual(git_blob(raw), doc["blob"])
            blocks = FENCES.findall(raw)
            self.assertEqual(len(blocks), len(doc["cases"]))
            for (fence,body), case in zip(blocks, doc["cases"]):
                with self.subTest(case=case["id"]):
                    self.assertNotIn(case["id"], ids)
                    ids.add(case["id"])
                    self.assertEqual(fence.decode(), case["fence"])
                    self.assertEqual(source_hash(body), case["body_sha256"])
                    self.checked(body, "invalid", tuple(case["original_selector"]),
                                 {"phase":"VERSION","code":"UNSUPPORTED_CANDIDATE","span":None})
                    counts["original"] += 1
                    result = self.checked(body, case["expected_status"], diagnostic=case.get("diagnostic"))
                    counts["selected_"+case["expected_status"]] += 1
                    if case["expected_status"] == "valid":
                        self.inspect_ast(result, body)
                    else:
                        # Explicit, counted, reviewed text replacements; no repair by validator.
                        proposal = body
                        for edit in case["grouping_proposal"]["edits"]:
                            old,new = edit["old"].encode(), edit["new"].encode()
                            self.assertEqual(proposal.count(old), edit["count"])
                            # Exactly one added opening and closing per replacement.
                            self.assertEqual(new.count(b"("), old.count(b"(")+1)
                            self.assertEqual(new.count(b")"), old.count(b")")+1)
                            self.assertEqual(new.replace(b"(",b"").replace(b")",b""),
                                             old.replace(b"(",b"").replace(b")",b""))
                            proposal = proposal.replace(old,new)
                        self.assertEqual(source_hash(proposal), case["grouping_proposal"]["body_sha256"])
                        result = self.checked(proposal, "valid")
                        self.inspect_ast(result, proposal)
                        counts["proposals"] += 1
        expected = {str(p.relative_to(ROOT)).replace("\\","/") for p in
                    [*ROOT.glob("design/kernel-*.md"), *ROOT.glob("research/evaluations/d2-*-*.md")]}
        self.assertEqual(paths, expected)
        self.assertEqual(counts, dict(original=16, selected_valid=10, selected_invalid=6, proposals=6))

    def test_nominal_comparison_matrix(self):
        # Independent oracle: D2-C1 equality is same nominal type, ordering only
        # for same Integer/Bytes/Seconds/Time. Distinct nominal entities included.
        prefix = (b"TYPE E ENTITY\nTYPE F ENTITY\nTYPE Flag ENUM ON\n"
                  b"TYPE Row RECORD count: Integer\nTYPE Rows SEQUENCE Row\n"
                  b"VALUE tm(Event): Time\nVALUE txt(Event): Text\n"
                  b"VALUE row(Event): Row\nVALUE rows(Event): Rows\n"
                  b"RULE R:\n  FOR ALL e IN Event:\n    FOR ALL u IN E:\n"
                  b"      FOR ALL v IN F:\n        MUST ")
        terms = {
            "Integer":b"-2", "Bytes":b"2 bytes", "Seconds":b"2 seconds", "Time":b"tm(e)",
            "Text":b"txt(e)", "E":b"u", "F":b"v", "Flag":b"ON", "Row":b"row(e)",
            "Rows":b"rows(e)", "Snapshot":b"INITIAL", "Event":b"e",
        }
        ordered = {"Integer","Bytes","Seconds","Time"}
        operators = ("=","!=","<","<=",">",">=")
        counts = {"valid":0,"WRONG_TYPE":0,"INVALID_ORDER":0}
        path = "/rules/0/body/0/body/0/body/0/body/0/formula"
        for left,right,op in itertools.product(terms,terms,operators):
            with self.subTest(left=left,right=right,op=op):
                l,r = terms[left],terms[right]
                formula = l+b" "+op.encode()+b" "+r
                source = prefix+formula+b"\n"
                start,end = len(prefix),len(prefix)+len(formula)
                if left != right:
                    code, span = "WRONG_TYPE",[end-len(r),end]
                elif op not in {"=","!="} and left not in ordered:
                    code, span = "INVALID_ORDER",[start,end]
                else:
                    code = None
                if code:
                    self.checked(source,"invalid",diagnostic={"phase":"TYPE","code":code,"span":span})
                    counts[code] += 1
                else:
                    result = self.checked(source,"valid")
                    ast = result["ast"]
                    f = ast["tree"]["rules"][0]["body"][0]["body"][0]["body"][0]["body"][0]["formula"]
                    self.assertEqual(f["operator"],op)
                    self.assertEqual(f["span"],[start,end])
                    self.assertEqual(ast["term_types"][path+"/left"],left)
                    self.assertEqual(ast["term_types"][path+"/right"],right)
                    counts["valid"] += 1
        self.assertEqual(counts,{"valid":40,"WRONG_TYPE":792,"INVALID_ORDER":32})

    def test_reserved_names_in_all_identifier_roles(self):
        # Independent list from D2-C1 sections 2 and 6.
        reserved = ("TYPE ENTITY ENUM RECORD SEQUENCE PREDICATE VALUE ACTION RULE "
                    "FOR ALL IN IF ELSE MUST NOT MAY AND OR EXISTS EXACTLY bytes seconds "
                    "Integer Bytes Text Event Snapshot INITIAL FINAL pre post before Time Seconds advance").split()
        self.assertEqual(len(set(reserved)),36)
        patterns = (
            b"TYPE @ ENTITY\nRULE R:\n  MUST 1=1",
            b"TYPE E ENUM @\nRULE R:\n  MUST 1=1",
            b"TYPE E RECORD @: Integer\nRULE R:\n  MUST 1=1",
            b"TYPE E ENTITY\nRULE @:\n  MUST 1=1",
            b"TYPE E ENTITY\nRULE R:\n  FOR ALL @ IN E:\n    MUST 1=1",
            b"TYPE E ENTITY\nRULE R:\n  MUST EXISTS @ IN E (1=1)",
            b"PREDICATE @(Event)\nRULE R:\n  MUST 1=1",
            b"VALUE @(Event): Integer\nRULE R:\n  MUST 1=1",
            b"ACTION @(Event)\nRULE R:\n  MUST 1=1",
        )
        for word,pattern in itertools.product(reserved,patterns):
            token=word.encode()
            start=pattern.index(b"@")
            with self.subTest(word=word,pattern=pattern):
                self.checked(pattern.replace(b"@",token),"invalid",
                             diagnostic={"phase":"SYNTAX","code":"UNEXPECTED_TOKEN",
                                         "span":[start,start+len(token)]})
        # Case and punctuation are significant; separate namespaces are not collisions.
        source = (b"TYPE event ENTITY\nTYPE Row RECORD event: event\n"
                  b"RULE event:\n  FOR ALL x IN event:\n    MUST x=x\n")
        self.inspect_ast(self.checked(source,"valid"),source)

    def test_exact_cross_line_tree_and_maps(self):
        source = (b"TYPE E ENTITY\r\nPREDICATE p(E)\r\nRULE R:\r\n"
                  b"  FOR ALL x IN E:\r\n    MUST (p(x)\r\n      AND x = x)  ")
        # Explicit source coordinates calculated from literals, independent of parser.
        def sp(text,start=0):
            a=source.index(text,start)
            return [a,a+len(text)]
        def n(text,start=0):
            return dict(kind="name",span=sp(text,start),text=text.decode())
        pred=source.index(b"PREDICATE")
        rule=source.index(b"RULE")
        body=source.index(b"FOR ALL")
        must=source.index(b"MUST")
        call=source.index(b"p(x)")
        compare=source.index(b"x = x")
        end=source.index(b")  ",compare)+1
        tree=dict(kind="fragment",span=[0,len(source)],declarations=[
            dict(kind="entity",span=sp(b"TYPE E ENTITY"),name=n(b"E",5)),
            dict(kind="predicate",span=sp(b"PREDICATE p(E)"),name=n(b"p",pred),
                 parameters=[n(b"E",source.index(b"p(E)"))]),
        ],rules=[dict(kind="rule",span=[rule,end],name=n(b"R",rule+5),body=[
            dict(kind="for_all_clause",span=[body,end],binder=n(b"x",body),domain=n(b"E",body),
                 body=[dict(kind="must",span=[must,end],formula=dict(kind="and",span=[must+5,end],formulas=[
                     dict(kind="predicate_call",span=sp(b"p(x)",call),callee=n(b"p",call),args=[n(b"x",call)]),
                     dict(kind="comparison",span=sp(b"x = x",compare),operator="=",left=n(b"x",compare),
                          right=n(b"x",compare+1)),
                 ]))])
        ])])
        p="/rules/0/body/0"
        a=p+"/body/0/formula/formulas"
        refs={"/declarations/1/parameters/0":{"decl":"/declarations/0/name"},
              p+"/domain":{"decl":"/declarations/0/name"},
              a+"/0/callee":{"decl":"/declarations/1/name"},
              a+"/0/args/0":{"decl":p+"/binder"},
              a+"/1/left":{"decl":p+"/binder"},a+"/1/right":{"decl":p+"/binder"}}
        types={a+"/0/args/0":"E",a+"/1/left":"E",a+"/1/right":"E"}
        result=self.checked(source,"valid")
        self.assertEqual(result["ast"],dict(tree=tree,references=refs,term_types=types))
        self.inspect_ast(result,source)

    def test_metamorphic_layout_and_quantifier_delimiters(self):
        flat = BASE+b"  MUST (EXISTS x IN E ((x=x AND x=x)) OR EXACTLY 0 y IN E (y=y))\n"
        expected = STRIP_SPANS(self.checked(flat,"valid")["ast"])
        for newline,trail,terminal in itertools.product((b"\n",b"\r\n"),(b"",b"   "),(True,False)):
            lines = [b"TYPE E ENTITY",b"",b"RULE R:",b"  MUST (EXISTS x IN E ((",
                     b"    x=x AND x=x)) OR EXACTLY 0 y IN E (y=y)",b"    )"]
            source = newline.join(line+trail for line in lines)+(newline if terminal else b"")
            result = self.checked(source,"valid")
            self.assertEqual(STRIP_SPANS(result["ast"]),expected)
            self.inspect_ast(result,source)
        for bad,phase,code,span in (
            (BASE+b"  MUST EXISTS x IN E (x=x AND x=x)\n","SYNTAX","UNEXPECTED_TOKEN",[48,51]),
            (BASE+b"  MUST (1=1 AND 2=2 OR 3=3)\n","SYNTAX","UNEXPECTED_TOKEN",[42,44]),
            (BASE+b"  MUST (1=1 AND\n    MUST 2=2)\n","SYNTAX","UNEXPECTED_TOKEN",[42,46]),
            (BASE+b"  MUST (1=1\n      AND 2=2)\n","LAYOUT","INVALID_CONTINUATION",[34,40]),
            (BASE+b"  MUST (1=1\n\n    AND 2=2)\n","LAYOUT","INVALID_CONTINUATION",[34,34]),
        ):
            result = self.checked(bad,"invalid",diagnostic={"phase":phase,"code":code,"span":span})
            self.assertEqual(result,validate_bytes(bad,*SELECT))

    def test_large_literals_and_bounded_failure(self):
        digits=b"9"*5001
        source=BASE+b"  MUST "+digits+b" bytes = "+digits+b" bytes\n"
        result=self.checked(source,"valid")
        f=result["ast"]["tree"]["rules"][0]["body"][0]["formula"]
        self.assertEqual(f["left"]["value"],digits.decode())
        self.assertEqual(f["right"]["value"],digits.decode())
        self.inspect_ast(result,source)
        source=BASE+b"  MUST EXACTLY "+digits+b" x IN E (x=x)\n"
        result=self.checked(source,"valid")
        self.assertEqual(result["ast"]["tree"]["rules"][0]["body"][0]["formula"]["count"]["value"],digits.decode())
        self.checked(BASE+b"  MUST "+b"NOT "*80+b"1=1","valid")
        for source in [BASE+b"  MUST "+b"NOT "*101+b"1=1",
                       BASE+b"  MUST "+b"("*101+b"1=1"+b")"*101,
                       b" "*(parser.MAX_SOURCE_BYTES+1)]:
            self.checked(source,"operational_failure",diagnostic={"phase":"INTERNAL","code":"RESOURCE_LIMIT"})
        for source in [b"\xff",BASE+b"  MUST 1 = 1\r",BASE+b"  MUST 1=1\x00",
                       BASE+b"  MUST 1=1\t",BASE+b"  MUST 1=1\xc2\xa0"]:
            self.checked(source,"invalid",diagnostic={"phase":"LEX"})
        self.checked(b"\xff","invalid",("D2-C1","0"*40),{"phase":"VERSION","code":"UNSUPPORTED_CANDIDATE","span":None})


if __name__ == "__main__":
    unittest.main()
