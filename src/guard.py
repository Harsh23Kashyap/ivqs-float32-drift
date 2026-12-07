"""Write-once outputs and the protocol seal check, with the same rules as the toolkit's integrity module."""
import hashlib
import json
import os

PACKAGE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def open_new(path, mode="x"):
    """Exclusive create: an existing result is never overwritten."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    return open(path, mode)


def check_seal(package_dir=PACKAGE, seal_path="results/freeze.json"):
    """Changed or missing sealed files; an empty list means the seal holds."""
    full = os.path.join(package_dir, seal_path)
    if not os.path.exists(full):
        return [f"no seal at {seal_path}"]
    with open(full) as f:
        record = json.load(f)
    problems = []
    for rel, digest in record["files"].items():
        path = os.path.join(package_dir, rel)
        if not os.path.exists(path):
            problems.append(f"missing: {rel}")
        elif sha256_file(path) != digest:
            problems.append(f"changed: {rel}")
    return problems
