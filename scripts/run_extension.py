"""Sealed runner for the precision factorial on the evaluation cohort (PROTOCOL.md). Refuses to start if the seal
is broken or if any output already exists."""
import argparse
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import factorial  # noqa: E402
import ivqs  # noqa: E402
from guard import PACKAGE, check_seal, open_new  # noqa: E402

EVAL_SEED = 20261202
PAIRS, VERTICES = 50, 200
STEPS = (100, 400, 1600)
BOXES = {"box999": 999.0, "box1": 1.0}
BOOT_REPS, BOOT_SEED = 10000, 7
OUT = "results/extension"


def preflight(package_dir=PACKAGE, out=OUT):
    problems = check_seal(package_dir)
    full = os.path.join(package_dir, out)
    if os.path.exists(full) and os.listdir(full):
        problems.append(f"{out} already holds results; corrections go to a new run directory with an AMENDMENT")
    return problems


def median_ci(x, rng):
    meds = np.median(rng.choice(x, size=(BOOT_REPS, len(x)), replace=True), axis=1)
    lo, hi = np.percentile(meds, [2.5, 97.5])
    return {"median": float(np.median(x)), "ci95": [float(lo), float(hi)], "halfwidth": float((hi - lo) / 2)}


def save_array(out_dir, name, arr):
    with open_new(os.path.join(out_dir, name), "xb") as f:
        np.save(f, arr, allow_pickle=False)
    return os.path.relpath(os.path.join(out_dir, name), PACKAGE)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    problems = preflight(out=a.out)
    if problems:
        print("refusing to run:", *problems, sep="\n  ")
        return 2
    out_dir = os.path.join(PACKAGE, a.out)
    progress = os.path.join(out_dir, "progress.jsonl")
    pairs = ivqs.random_pairs(np.random.default_rng([EVAL_SEED, 0]), PAIRS)
    rng = np.random.default_rng(BOOT_SEED)
    summary, outputs = {"eval_seed": EVAL_SEED, "pairs": PAIRS, "vertices": VERTICES, "steps": list(STEPS),
                        "numpy": np.__version__, "results": {}}, []
    for box, half_range in BOXES.items():
        r = ivqs.random_vertices(np.random.default_rng([EVAL_SEED, 1]), VERTICES, half_range)
        endpoint_a = {}
        for n in STEPS:
            started = time.time()
            res, curve = factorial.run_arms(pairs, r, n)
            outputs.append(save_array(out_dir, f"{box}-n{n}-ref.npy", res.pop("ref")))
            for arm, v in res.items():
                outputs.append(save_array(out_dir, f"{box}-n{n}-{arm}-final.npy", v["final"]))
                outputs.append(save_array(out_dir, f"{box}-n{n}-{arm}-sigma_d.npy", v["dist"]))
            e = {arm: v["median"] for arm, v in res.items()}
            endpoint_a[n] = e["A"]
            rank = lambda x: np.argsort(np.argsort(x))
            row = {
                "log10_C_over_A": median_ci(np.log10(e["C"] / e["A"]), rng),
                "log10_B_over_A": median_ci(np.log10(e["B"] / e["A"]), rng),
                "pairs_C_below_A": int(np.sum(e["C"] < e["A"])), "pairs_C_above_A": int(np.sum(e["C"] > e["A"])),
                "median_endpoint": {arm: float(np.median(x)) for arm, x in e.items()},
                "spearman_scale_defect_vs_B": float(np.corrcoef(rank(factorial.scale_defect(pairs, n)),
                                                                rank(e["B"]))[0, 1]),
                "curve_A": curve, "seconds": round(time.time() - started, 2),
            }
            summary["results"][f"{box}-n{n}"] = row
            with open(progress, "a") as f:
                f.write(json.dumps({"box": box, "steps": n, "seconds": row["seconds"], "at": time.time()}) + "\n")
        slopes = {f"{lo}-{hi}": median_ci(np.log10(endpoint_a[hi] / endpoint_a[lo]) / np.log10(hi / lo), rng)
                  for lo, hi in ((100, 400), (400, 1600), (100, 1600))}
        summary["results"][f"{box}-growth_slope_A"] = slopes
    with open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    outputs.append(os.path.join(a.out, "summary.json"))
    with open_new(os.path.join(PACKAGE, "results", "extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": 0, "outputs": outputs, "runner": "scripts/run_extension.py"}, f, indent=1)
    print(json.dumps({k: v for k, v in summary["results"].items() if "growth" in k or k.endswith("n100")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
