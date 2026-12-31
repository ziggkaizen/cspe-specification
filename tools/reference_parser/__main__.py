"""Thin command-line adapter for the structural validator."""
import argparse
import json
import os
import sys

from .validator import validate_file


def main(argv=None):
    cli = argparse.ArgumentParser(description="Validate one CSPE D2-C1 body (structure only).")
    cli.add_argument("path", help="Path to the exact UTF-8 body, not Markdown.")
    cli.add_argument("--candidate-id", required=True)
    cli.add_argument("--candidate-blob", required=True)
    args = cli.parse_args(argv)
    result = validate_file(args.path, args.candidate_id, args.candidate_blob)
    try:
        print(json.dumps(result, ensure_ascii=True, sort_keys=True, separators=(",", ":")), flush=True)
    except (OSError, ValueError, MemoryError, RecursionError):
        # A failed buffered stdout flush can fail again at interpreter shutdown.
        # Redirect only the failed output descriptor, not the input or source.
        try:
            with open(os.devnull, "wb") as sink:
                os.dup2(sink.fileno(), sys.stdout.fileno())
        except (OSError, ValueError, AttributeError):
            pass
        try:
            print("Could not emit validation result.", file=sys.stderr, flush=True)
        except OSError:
            pass
        return 2
    return {"valid": 0, "invalid": 1, "operational_failure": 2}[result["status"]]


if __name__ == "__main__":
    sys.exit(main())
