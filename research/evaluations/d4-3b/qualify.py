"""Passive AGY capability inventory; never dispatches a model."""
import argparse
import json
import re
import subprocess
import zipfile
from pathlib import Path

COMMANDS = {
    "version": ("--version",),
    "main": ("--help",),
    "acp": ("help", "acp"),
    "usage": ("help", "usage"),
    "mcp": ("help", "mcp"),
    "models": ("help", "models"),
}
FLAGS = {
    "main": ("--print", "--no-server", "--sandbox", "--settings",
             "--disable-slash-commands", "--print-timeout", "--output-format"),
    "acp": ("--process-per-session", "--include-default-customizations"),
    "usage": ("--json",),
}

def collect(run=subprocess.run):
    report = {"schema": 1, "mode": "passive", "live_gate": "BLOCKED",
              "checks": {}, "version": None}
    for name, args in COMMANDS.items():
        try:
            result = run(["agy", *args], capture_output=True, text=True,
                         errors="replace", timeout=15, check=False)
            output = result.stdout + "\n" + result.stderr
            ok = result.returncode == 0
            entry = {"ok": ok, "flags": {
                flag: ok and bool(re.search(r"(?<![\w-])" + re.escape(flag)
                                           + r"(?![\w-])", output))
                for flag in FLAGS.get(name, ())}}
            if name == "version" and ok:
                match = re.fullmatch(r"\s*(\d+\.\d+\.\d+)\s*", output)
                report["version"] = match.group(1) if match else None
        except (OSError, subprocess.TimeoutExpired):
            entry = {"ok": False, "flags": {}, "reason": "unavailable_or_timeout"}
        report["checks"][name] = entry
    report["expected_version_match"] = report["version"] == "1.6.7"
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    report = collect()
    with zipfile.ZipFile(args.output, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("qualification.json", json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
