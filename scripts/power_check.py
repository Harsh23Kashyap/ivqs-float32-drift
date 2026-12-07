"""Discriminating-power check on the development seed: can the factorial tell the mechanisms apart at a cohort size."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import factorial  # noqa: E402
import ivqs  # noqa: E402
from guard import PACKAGE, open_new  # noqa: E402

SEED, PAIRS, VERTICES = 101, 200, 200


def boot_halfwidth(x, m, rng, reps=2000):
    meds = np.median(rng.choice(x, size=(reps, m), replace=True), axis=1)
    lo, hi = np.percentile(meds, [2.5, 97.5])
    return float((hi - lo) / 2)


def main():
    pairs = ivqs.random_pairs(np.random.default_rng([SEED, 0]), PAIRS)
    r = ivqs.random_vertices(np.random.default_rng([SEED, 1]), VERTICES, 999.0)
    rng = np.random.default_rng([SEED, 9])
    record = {"seed": SEED, "pairs": PAIRS, "vertices": VERTICES, "by_steps": {}}
    for n in (100, 400):
        res, _ = factorial.run_arms(pairs, r, n)
        res.pop("ref")
        a = res["A"]["median"]
        lb, lc = np.log10(res["B"]["median"] / a), np.log10(res["C"]["median"] / a)
        defect = factorial.scale_defect(pairs, n)
        rank = lambda x: np.argsort(np.argsort(x))
        rho = float(np.corrcoef(rank(defect), rank(res["B"]["median"]))[0, 1])
        record["by_steps"][n] = {
            "median_endpoint": {k: float(np.median(v["median"])) for k, v in res.items()},
            "median_log10_B_over_A": float(np.median(lb)), "sd_log10_B_over_A": float(np.std(lb, ddof=1)),
            "median_log10_C_over_A": float(np.median(lc)), "sd_log10_C_over_A": float(np.std(lc, ddof=1)),
            "ci_halfwidth_log10_C_over_A": {m: boot_halfwidth(lc, m, rng) for m in (25, 50, 100, 200)},
            "ci_halfwidth_log10_B_over_A": {m: boot_halfwidth(lb, m, rng) for m in (25, 50, 100, 200)},
            "spearman_scale_defect_vs_B": rho,
        }
        record["by_steps"][n]["_A_raw"] = a.tolist()
    a100, a400 = np.array(record["by_steps"][100].pop("_A_raw")), np.array(record["by_steps"][400].pop("_A_raw"))
    slopes = np.log10(a400 / a100) / np.log10(4.0)
    record["growth_slope_A_median"] = float(np.median(slopes))
    record["growth_slope_A_sd"] = float(np.std(slopes, ddof=1))
    record["share_pairs_A400_gt_A100"] = float(np.mean(a400 > a100))
    with open_new(os.path.join(PACKAGE, "results", "power-check-dev.json")) as f:
        json.dump(record, f, indent=1)
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main()
