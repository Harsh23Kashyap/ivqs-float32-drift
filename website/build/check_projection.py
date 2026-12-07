"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import math
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import ARMS, PKG, per_pair_error  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if len(data["claims"]) != len(claims):
        problems.append(f"{len(data['claims'])} claims projected, {len(claims)} in claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
            continue
        for key in ("text", "display_values", "label", "evidence"):
            if src[key] != c[key]:
                problems.append(f"claim {c['id']} {key} differs from claims.json")
    top = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))
    for key in ("pairs", "vertices", "eval_seed"):
        if data["cohort"][key] != top[key]:
            problems.append(f"cohort {key} differs from summary.json")
    for cond in data["conditions"]:
        s = top["results"][cond["id"]]
        for field, value in (("median_C_over_A", s["log10_C_over_A"]["median"]), ("ci95_C_over_A", s["log10_C_over_A"]["ci95"]),
                             ("median_B_over_A", s["log10_B_over_A"]["median"]), ("ci95_B_over_A", s["log10_B_over_A"]["ci95"]),
                             ("pairs_C_below_A", s["pairs_C_below_A"])):
            if cond[field] != value:
                problems.append(f"{cond['id']} {field} differs from summary.json")
        for arm in ARMS:
            fresh = per_pair_error(os.path.join(PKG, "results", "extension", f"{cond['id']}-{arm}-sigma_d.npy"))
            if cond["errors"][arm] != fresh:
                problems.append(f"{cond['id']} arm {arm} per-pair errors differ from the .npy outputs")
        # Ties the per-pair values to the validated summary: their median ratio and sign count must agree with it.
        e = cond["errors"]
        ratio = [math.log10(c / a) for a, c in zip(e["A"], e["C"])]
        if abs(statistics.median(ratio) - s["log10_C_over_A"]["median"]) > 1e-12:
            problems.append(f"{cond['id']} median of per-pair C/A does not match summary.json")
        if sum(r < 0 for r in ratio) != s["pairs_C_below_A"]:
            problems.append(f"{cond['id']} sign count does not match summary.json")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the file body")
    for rel, digest in data["inputs"].items():
        if hashlib.sha256(open(os.path.join(PKG, rel), "rb").read()).hexdigest() != digest:
            problems.append(f"{rel} changed since the projection")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['claims'])} claims, {len(data['conditions'])} conditions)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
