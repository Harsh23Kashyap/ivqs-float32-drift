"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import ast
import hashlib
import json
import math
import os
import statistics
import struct
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
BOXES = {"box999": [-999, 999], "box1": [-1, 1]}
STEPS = [100, 400, 1600]
ARMS = ["A", "B", "C", "D"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def read_npy_f8(path):
    """Read a little-endian float64 C-order .npy without numpy, so the build needs only python3."""
    raw = open(path, "rb").read()
    assert raw[:6] == b"\x93NUMPY", f"{path} is not .npy"
    major = raw[6]
    if major == 1:
        hlen, start = struct.unpack("<H", raw[8:10])[0], 10
    else:
        hlen, start = struct.unpack("<I", raw[8:12])[0], 12
    header = ast.literal_eval(raw[start:start + hlen].decode("latin1"))
    assert header["descr"] == "<f8" and header["fortran_order"] is False, f"{path}: {header}"
    shape = header["shape"]
    count = math.prod(shape)
    body = raw[start + hlen:]
    assert len(body) == 8 * count, f"{path}: size mismatch"
    flat = struct.unpack(f"<{count}d", body)
    return shape, flat


def per_pair_error(path):
    """Per-pair error as in PROTOCOL.md: the median over the 200 vertices of sigma_d."""
    (pairs, verts), flat = read_npy_f8(path)
    return [statistics.median(flat[p * verts:(p + 1) * verts]) for p in range(pairs)]


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    top = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))
    summary = top["results"]
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    conditions = []
    for box, bounds in BOXES.items():
        for n in STEPS:
            cid = f"{box}-n{n}"
            s = summary[cid]
            errors = {arm: per_pair_error(os.path.join(PKG, "results", "extension", f"{cid}-{arm}-sigma_d.npy")) for arm in ARMS}
            conditions.append({
                "id": cid, "box": bounds, "steps": n, "primary": cid == "box999-n100",
                "median_C_over_A": s["log10_C_over_A"]["median"], "ci95_C_over_A": s["log10_C_over_A"]["ci95"],
                "median_B_over_A": s["log10_B_over_A"]["median"], "ci95_B_over_A": s["log10_B_over_A"]["ci95"],
                "pairs_C_below_A": s["pairs_C_below_A"], "errors": errors,
            })
    primary = next(c for c in conditions if c["primary"])
    ratios = [math.log10(c / a) for a, c in zip(primary["errors"]["A"], primary["errors"]["C"])]
    # The first-screen example is the pair whose ratio sits closest to the cohort median, so it is typical, not picked.
    example = min(range(len(ratios)), key=lambda i: abs(ratios[i] - primary["median_C_over_A"]))
    data = {
        "schema": 1, "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values", "label", "evidence")} for c in claims],
        "cohort": {"pairs": top["pairs"], "vertices": top["vertices"], "eval_seed": top["eval_seed"]},
        "conditions": conditions, "example_pair": example,
        "inputs": {rel: sha256(os.path.join(PKG, rel)) for rel in ("results/extension/summary.json", "results/extension-validation.json", "claims.json")},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), "sha256", data["data_sha256"][:12])


if __name__ == "__main__":
    sys.exit(main())
