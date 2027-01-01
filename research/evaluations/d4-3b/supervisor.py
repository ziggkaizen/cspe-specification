"""Bounded subprocess supervisor. Does not authorize provider or generated-code execution."""
import hashlib
import os
from pathlib import Path
import signal
import subprocess
import time


def _terminate_tree(process):
    """Best-effort tree termination. Provider-side cancellation is not established."""
    if os.name == "nt":
        try:
            result = subprocess.run(
                ["taskkill.exe", "/PID", str(process.pid), "/T", "/F"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10,
                check=False)
            claimed = result.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            claimed = False
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
            claimed = True
        except ProcessLookupError:
            claimed = False
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)
        claimed = False
    return claimed


def run_bounded(argv, *, cwd, stdout_file, stderr_file, timeout_seconds, max_capture_bytes=2_000_000):
    """Run a trusted executable, never with shell=True; record no raw output in report.

    Caller owns custody of stdout_file and stderr_file. This is process supervision,
    NOT an agent containment boundary or a guarantee of remote cancellation.
    """
    if not isinstance(argv, (list, tuple)) or not argv or any(
            not isinstance(arg, str) or not arg for arg in argv):
        raise ValueError("invalid argv")
    if type(timeout_seconds) not in (int, float) or not 0 < timeout_seconds <= 300:
        raise ValueError("invalid timeout")
    if type(max_capture_bytes) is not int or not 0 < max_capture_bytes <= 10_000_000:
        raise ValueError("invalid capture limit")
    cwd = Path(cwd)
    if not cwd.is_dir():
        raise ValueError("missing working directory")
    out = Path(stdout_file)
    err = Path(stderr_file)
    if out.resolve() == err.resolve() or out.exists() or err.exists():
        raise ValueError("output paths must be distinct and new")
    if not out.parent.is_dir() or not err.parent.is_dir():
        raise ValueError("missing output directory")
    if out.is_symlink() or err.is_symlink():
        raise ValueError("redirected output")
    flags = subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
    started = time.monotonic()
    with out.open("xb") as stdout, err.open("xb") as stderr:
        process = subprocess.Popen(
            list(argv), cwd=str(cwd), stdin=subprocess.DEVNULL,
            stdout=stdout, stderr=stderr, shell=False,
            creationflags=flags, start_new_session=(os.name != "nt"))
        timed_out = False
        cancelled = False
        try:
            process.wait(timeout=timeout_seconds)
        except subprocess.TimeoutExpired:
            timed_out = True
            cancelled = _terminate_tree(process)
    sizes = (out.stat().st_size, err.stat().st_size)
    exceeded = any(size > max_capture_bytes for size in sizes)
    result = {
        "status": ("timeout" if timed_out else
                   "capture_limit_exceeded" if exceeded else
                   "completed" if process.returncode == 0 else "process_error"),
        "exit_code": process.returncode,
        "elapsed_seconds": time.monotonic() - started,
        "cancel_attempted": timed_out,
        "local_tree_termination_reported": cancelled if timed_out else None,
        "stdout_sha256": hashlib.sha256(out.read_bytes()).hexdigest() if not exceeded else None,
        "stderr_sha256": hashlib.sha256(err.read_bytes()).hexdigest() if not exceeded else None,
        "output_sizes": {"stdout": sizes[0], "stderr": sizes[1]},
        "agy_remote_cancellation": "unverified",
        "live_gate": "BLOCKED",
    }
    return result
