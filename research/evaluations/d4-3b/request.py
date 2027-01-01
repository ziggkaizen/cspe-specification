"""Build offline requests from participant bundles only."""
import hashlib
import json
from pathlib import Path

COMMON = ("context.txt", "policy.txt", "orientation.json")
TRACKS = {
    "interpretation": COMMON + ("questions.json", "answer-template.json"),
    "implementation": COMMON + ("starter.py", "visible.json", "test_visible.py"),
}
INSTRUCTIONS = {
    "interpretation": "Return the completed answer template as JSON.",
    "implementation": "Return the complete replacement starter.py as plain Python source.",
}


def prepare_request(bundle, track):
    if track not in TRACKS:
        raise ValueError("unsupported track")
    bundle = Path(bundle)
    if bundle.is_symlink() or not bundle.is_dir():
        raise ValueError("invalid bundle")
    names = TRACKS[track]
    if {p.name for p in bundle.iterdir()} != set(names):
        raise ValueError("unexpected bundle contents")
    files = {}
    hashes = {}
    for name in names:
        path = bundle / name
        if path.is_symlink() or not path.is_file() or path.resolve().parent != bundle.resolve():
            raise ValueError("invalid participant file")
        data = path.read_bytes()
        files[name] = data.decode("utf-8")
        hashes[name] = hashlib.sha256(data).hexdigest()
    prompt = ("Use only the supplied materials. Do not use tools or request permissions. "
              + INSTRUCTIONS[track] + "\n"
              + json.dumps(files, ensure_ascii=False, sort_keys=True))
    return {"track": track, "prompt": prompt, "file_sha256": hashes,
            "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
            "live_gate": "BLOCKED"}
