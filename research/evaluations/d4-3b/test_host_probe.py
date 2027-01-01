import json
from pathlib import Path
import subprocess
import tempfile
import unittest
import zipfile

import host_probe as p


class HostProbe(unittest.TestCase):
    def test_missing_is_unknown(self):
        def fail(*args, **kwargs):
            self.fail("unavailable CLI was invoked")
        report = p.inventory(lambda name: None, fail)
        self.assertEqual(report["live_gate"],"BLOCKED")
        self.assertEqual(report["agent_launches_attempted"],0)
        self.assertEqual(report["provider_usage_queries_attempted"],0)
        self.assertEqual(report["provider_calls"],"not_measured")
        self.assertEqual(report["model_access"],"not_tested")
        self.assertEqual(report["probes"][0]["status"],"not_found")

    def test_whitelist_and_no_model_prompt(self):
        seen=[]
        def run(args, **kwargs):
            seen.append(tuple(args))
            self.assertEqual(kwargs["timeout"],15)
            cmd=tuple(args[1:])
            output={
                ("--version",): b"v0.1.18\nuser@example.invalid",
                ("--help",): b"Commands: thread usage",
                ("thread","--help"): b"start send show",
                ("thread","start","--help"): b"--provider --model --json --local --wait --max-tokens-extra",
                ("thread","send","--help"): b"--fresh --wait",
                ("thread","show","--help"): b"--json",
                ("usage","--help"): b"limits tokens",
            }[cmd]
            return subprocess.CompletedProcess(args,0,output,b"PRIVATE_TOKEN=abcdef")
        report=p.inventory(lambda name:name,run)
        self.assertEqual(len(seen),9)
        self.assertTrue(all(a[1:] in {v[1] for v in p.PROBES.values()} for a in seen))
        start=next(v for v in report["probes"] if v["probe"]=="thread-start-help")
        self.assertIn("--provider",start["flags"])
        self.assertNotIn("--max-tokens",start["flags"])
        text=json.dumps(report)
        self.assertNotIn("user@example.invalid",text)
        self.assertNotIn("PRIVATE_TOKEN",text)
        self.assertNotIn("abcdef",text)
        self.assertEqual(report["live_gate"],"BLOCKED")

    def test_older_cli_never_invokes_unadvertised_branches(self):
        seen=[]
        def run(args, **kwargs):
            seen.append(tuple(args[1:]))
            return subprocess.CompletedProcess(args,0,b"old interface",b"")
        report=p.inventory(lambda name:name,run)
        self.assertEqual(set(seen),{("--help",),("--version",)})
        self.assertEqual(next(v for v in report["probes"] if v["probe"]=="thread-start-help")["status"],"not_advertised")

    def test_timeout_and_failed_help(self):
        def timeout(args,**kwargs):raise subprocess.TimeoutExpired(args,15)
        self.assertEqual(p.probe_one("t3-version","t3",timeout)["status"],"timeout")
        def failed(args,**kwargs):return subprocess.CompletedProcess(args,2,b"--provider",b"secret")
        response=p.probe_one("thread-start-help","t3",failed)
        self.assertEqual(response["status"],"nonzero")
        self.assertEqual(response["flags"],[])
        self.assertNotIn("secret",json.dumps(response))

    def test_direct_allowlist(self):
        seen = []
        def resolve(name):
            self.assertEqual(name, "agy")
            return name
        def run(args, **kwargs):
            seen.append(tuple(args[1:]))
            output = b"1.6.7" if args[1:] == ["--version"] else b"acp usage mcp models --print-timeout --sandbox-extra"
            return subprocess.CompletedProcess(args, 0, output, b"SECRET")
        report = p.inventory(resolve, run, direct=True)
        self.assertEqual(seen, [("--version",), ("--help",),
                                ("help","acp"), ("help","usage"), ("help","mcp"), ("help","models")])
        self.assertTrue(report["expected_version_match"])
        self.assertEqual(report["live_gate"], "BLOCKED")
        self.assertNotIn("SECRET", json.dumps(report))
        flags = report["probes"][1]["flags"]
        self.assertIn("--print-timeout", flags)
        self.assertNotIn("--print", flags)
        self.assertNotIn("--sandbox", flags)

    def test_direct_unadvertised(self):
        seen = []
        def run(args, **kwargs):
            seen.append(tuple(args[1:]))
            return subprocess.CompletedProcess(args, 0, b"old interface", b"")
        report = p.inventory(lambda _: "agy", run, direct=True)
        self.assertEqual(seen, [("--version",), ("--help",)])
        self.assertFalse(report["expected_version_match"])

    def test_one_zip_no_overwrite(self):
        report=p.inventory(lambda _:None, direct=True)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"probe.zip"
            p.write_report(report,path)
            with zipfile.ZipFile(path) as z:
                self.assertEqual(z.namelist(),["host-inventory.json"])
                self.assertEqual(json.loads(z.read("host-inventory.json")),report)
            with self.assertRaises(FileExistsError):p.write_report(report,path)
        with self.assertRaises(ValueError):p.write_report(report,p.ROOT/"probe.zip")


if __name__=="__main__":unittest.main()
