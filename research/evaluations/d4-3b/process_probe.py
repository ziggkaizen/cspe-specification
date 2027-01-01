"""Synthetic cancellation probe; never invokes AGY or generated code."""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def probe():
    if os.name != "nt":
        raise ValueError("native Windows required")
    with tempfile.TemporaryDirectory() as root:
        marker = Path(root) / "child.pid"
        child_code = "import time; time.sleep(120)"
        parent_code = (
            "import subprocess,sys,time,pathlib;"
            "p=subprocess.Popen([sys.executable,'-c',sys.argv[1]]);"
            "pathlib.Path(sys.argv[2]).write_text(str(p.pid));time.sleep(120)"
        )
        parent = subprocess.Popen([sys.executable, "-c", parent_code,
                                   child_code, str(marker)])
        child = None
        try:
            deadline = time.monotonic() + 10
            while not marker.exists() and time.monotonic() < deadline:
                time.sleep(0.05)
            child = int(marker.read_text())
            start = time.monotonic()
            kill = subprocess.run(["taskkill.exe", "/PID", str(parent.pid), "/T", "/F"],
                                  capture_output=True, timeout=10)
            parent.wait(timeout=10)
            # tasklist CSV returns a numeric PID in the second field.
            import csv
            listing = subprocess.run(["tasklist.exe", "/FO", "CSV", "/NH"],
                                     capture_output=True, text=True, timeout=10, check=True)
            remaining = {row[1] for row in csv.reader(listing.stdout.splitlines())
                         if len(row) > 1}
            gone = str(child) not in remaining and str(parent.pid) not in remaining
            return {"synthetic_tree_gone": gone, "kill_exit": kill.returncode,
                    "elapsed_seconds": time.monotonic()-start,
                    "agy_cancellation": "unverified", "live_gate": "BLOCKED"}
        finally:
            if parent.poll() is None:
                subprocess.run(["taskkill.exe", "/PID", str(parent.pid), "/T", "/F"],
                               capture_output=True, timeout=10)
                parent.wait(timeout=10)
            if child is not None:
                subprocess.run(["taskkill.exe", "/PID", str(child), "/F"],
                               capture_output=True, timeout=10)


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    print(json.dumps(probe(), indent=2))
