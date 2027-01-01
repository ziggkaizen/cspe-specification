"""Passive host capability inventory; CLI help/version only, never launch a thread."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = "7c116257307a6d72b756da6a0817c552c65e034d"
PREFLIGHT_BLOB = "e1eb4b98d32403fd95a16c4a8fbe666ac7d33516"
# A fixed allowlist; no user-supplied commands, execution arguments, or account paths.
PROBES = {
    "t3-version": ("t3", ("--version",)),
    "t3-help": ("t3", ("--help",)),
    "thread-help": ("t3", ("thread", "--help")),
    "thread-start-help": ("t3", ("thread", "start", "--help")),
    "thread-send-help": ("t3", ("thread", "send", "--help")),
    "thread-show-help": ("t3", ("thread", "show", "--help")),
    "usage-help": ("t3", ("usage", "--help")),
    "agy-version": ("agy", ("--version",)),
    "agy-help": ("agy", ("--help",)),
    **{"agy-"+name+"-help": ("agy", ("help", name)) for name in ("acp","usage","mcp","models")},
}
WORDS = ("thread", "start", "send", "show", "stop", "cancel", "interrupt",
         "configure", "settle", "usage", "limits", "tokens", "cost",
         "provider", "model", "session", "sandbox", "permission",
         "budget", "network", "tool", "tools", "acp", "mcp", "models")
FLAGS = ("--provider", "--model", "--option", "--local", "--worktree", "--wait",
         "--json", "--title", "--fresh", "--timeout", "--max-tokens",
         "--max-output-tokens", "--max-input-tokens", "--max-tool-calls",
         "--budget", "--no-tools", "--sandbox", "--approval", "--network",
         "--base-dir", "--print", "--no-server", "--settings", "--disable-slash-commands",
         "--print-timeout", "--output-format", "--process-per-session", "--include-default-customizations")
VERSION = re.compile(r"(?<![\w.])v?(\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?)(?![\w.])")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def extract(text):
    """Never return arbitrary CLI output: only allowlisted terms and exact flags."""
    return {
        "words": [w for w in WORDS if re.search(r"(?<![\w-])" + re.escape(w) + r"(?![\w-])", text, re.I)],
        "flags": [f for f in FLAGS if re.search(r"(?<![\w-])" + re.escape(f) + r"(?![\w-])", text)],
    }


def probe_one(key, executable, runner=subprocess.run):
    program, args = PROBES[key]
    result = {"probe": key, "program": program, "arguments": list(args), "status": "not_tested",
              "return_code": None, "stdout_sha256": None, "stderr_sha256": None,
              "version": None, "words": [], "flags": []}
    if executable is None:
        result["status"] = "not_found"
        return result
    try:
        p = runner([executable, *args], capture_output=True, timeout=15, check=False)
    except subprocess.TimeoutExpired:
        result["status"] = "timeout"
        return result
    except OSError:
        result["status"] = "execution_error"
        return result
    result["return_code"] = p.returncode
    result["stdout_sha256"] = sha(p.stdout)
    result["stderr_sha256"] = sha(p.stderr)
    if p.returncode != 0:
        result["status"] = "nonzero"
        return result
    result["status"] = "observed"
    text = p.stdout.decode("utf-8", errors="replace") + "\n" + p.stderr.decode("utf-8", errors="replace")
    if key.endswith("-version"):
        # Report a version only when exactly one distinct version is found.
        versions = set(VERSION.findall(text))
        if len(versions) == 1:
            result["version"] = versions.pop()
    else:
        result.update(extract(text))
    return result


def skipped(key, reason):
    program, args = PROBES[key]
    return {"probe": key, "program": program, "arguments": list(args), "status": reason,
            "return_code": None, "stdout_sha256": None, "stderr_sha256": None,
            "version": None, "words": [], "flags": []}


def inventory(resolver=shutil.which, runner=subprocess.run, direct=False):
    if blob((ROOT / "research/evaluations/d4-3-admission-preflight.md").read_bytes()) != PREFLIGHT_BLOB:
        raise ValueError("D4.3a authority changed; review the probe before use.")
    commands = {name: resolver(name) for name in (("agy",) if direct else ("t3","agy"))}
    found = {}
    for name, path in commands.items():
        # Fingerprint the actual executable/launcher; omit path, username, hostname.
        digest = None
        if path:
            try:
                with open(path,"rb") as stream:
                    h = hashlib.sha256()
                    for chunk in iter(lambda: stream.read(65536), b""):
                        h.update(chunk)
                    digest = h.hexdigest()
            except OSError:
                pass
        found[name] = {"on_path": bool(path), "launcher_sha256": digest}
    results = {}
    def run(key):
        results[key] = probe_one(key, commands[PROBES[key][0]], runner)
    def available(key, word):
        return results[key]["status"] == "observed" and word in results[key]["words"]
    if not direct:
        run("t3-version")
        run("t3-help")
        # Older CLIs may not recognize subcommands. Never probe an unadvertised branch.
        if available("t3-help", "thread"):
            run("thread-help")
            for action in ("start","send","show"):
                key = "thread-"+action+"-help"
                if available("thread-help", action):
                    run(key)
                else:
                    results[key] = skipped(key, "not_advertised")
        else:
            for key in ("thread-help","thread-start-help","thread-send-help","thread-show-help"):
                results[key] = skipped(key,"not_advertised")
        if available("t3-help","usage"):
            run("usage-help")
        else:
            results["usage-help"] = skipped("usage-help","not_advertised")
    run("agy-version")
    run("agy-help")
    if direct:
        for name in ("acp","usage","mcp","models"):
            key = "agy-"+name+"-help"
            if available("agy-help", name):
                run(key)
            else:
                results[key] = skipped(key, "not_advertised")
    # A managed AGY not on PATH is unknown, not evidence AGY is absent.
    return {
        "schema": "cspe-d43b-host-inventory-1",
        "baseline": BASELINE,
        "mode": "direct" if direct else "historical",
        "expected_version_match": results["agy-version"]["version"] == "1.6.7",
        "preflight_blob": PREFLIGHT_BLOB,
        "collected_utc": datetime.now(timezone.utc).isoformat(),
        "host": {"os": platform.system(), "architecture": platform.machine(),
                 "python": platform.python_version()},
        "launchers": found,
        "probes": list(results.values()),
        "live_gate": "BLOCKED",
        "model_access": "not_tested",
        "agent_launches_attempted": 0,
        "provider_usage_queries_attempted": 0,
        "provider_calls": "not_measured",
        "meaning": "Passive help/version inventory only. Advertised switches are not enforcement evidence. Managed runtime can be absent from PATH. No scored material or account data collected."
    }


def write_report(report, path):
    path = Path(path).expanduser().resolve()
    if path.suffix.lower() != ".zip":
        raise ValueError("output must be a new .zip file")
    if path == ROOT or ROOT in path.parents:
        raise ValueError("write outside public repository")
    if path.exists():
        raise FileExistsError("output already exists")
    if not path.parent.is_dir():
        raise ValueError("output parent must already exist")
    raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    with zipfile.ZipFile(path, "x", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("host-inventory.json", raw)
    return path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True, type=Path, help="new ZIP outside the repo")
    p.add_argument("--direct", action="store_true", help="direct AGY inventory only")
    args = p.parse_args()
    try:
        path = write_report(inventory(direct=args.direct),args.out)
    except (OSError, ValueError) as exc:
        p.exit(1, f"Inventory failed: {exc}\n")
    print(f"Passive inventory created: {path}")
    print("Live gate: BLOCKED. No agent prompt, provider usage query, or scored run attempted.")


if __name__ == "__main__":
    main()
