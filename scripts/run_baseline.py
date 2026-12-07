"""Development-slice baseline: the Section 5 float32 drift test at the paper's size, on the development seed."""
import argparse
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import ivqs  # noqa: E402
from guard import PACKAGE, open_new  # noqa: E402


def drift_curves(seed, n_pairs, n_vertices, n_steps, half_range):
    pairs = ivqs.random_pairs(np.random.default_rng([seed, 0]), n_pairs)
    r = ivqs.random_vertices(np.random.default_rng([seed, 1]), n_vertices, half_range)
    inc = ivqs.Incremental(pairs, r, n_steps, ivqs.F32, ivqs.F32)
    rows, test = [], inc.r
    for k in range(n_steps + 1):
        if k > 0:
            test = inc.advance()
        std32 = ivqs.standard_at(pairs, r, k, n_steps, ivqs.F32)
        std64 = ivqs.standard_at(pairs, r, k, n_steps, ivqs.F64)
        comp, dist = ivqs.relative_errors(std32, test)
        _, dist64 = ivqs.relative_errors(std64, test)
        _, dist_std = ivqs.relative_errors(std64, std32)
        rows.append({"step": k, "max_sx": float(comp[..., 0].max()), "max_sy": float(comp[..., 1].max()),
                     "max_sz": float(comp[..., 2].max()), "max_sd": float(dist.max()), "mean_sd": float(dist.mean()),
                     "max_sd_vs_f64": float(dist64.max()), "mean_sd_vs_f64": float(dist64.mean()),
                     "max_sd_std32_vs_f64": float(dist_std.max()), "mean_sd_std32_vs_f64": float(dist_std.mean())})
    return rows


def spearman(a, b):
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


def tolerance(rows):
    last, tenth = rows[-1], rows[10]
    steps = [row["step"] for row in rows[1:]]
    rho = spearman(np.array(steps), np.array([row["max_sd"] for row in rows[1:]]))
    std_ops, inc_ops = ivqs.op_counts()
    band = (1.0e-05, 1.0e-03)
    return {
        "T1_mean_sd_step100_le_1e-4": last["mean_sd"] <= 1.0e-04,
        "T2_max_sd_and_components_in_band": all(band[0] <= last[key] <= band[1]
                                                for key in ("max_sd", "max_sx", "max_sy", "max_sz")),
        "T3_spearman_step_vs_max_sd": rho,
        "T3_holds": rho >= 0.8 and last["max_sd"] > tenth["max_sd"],
        "T4_ops": {"standard": std_ops, "incremental": inc_ops},
        "T4_holds": sum(inc_ops.values()) < 0.5 * sum(std_ops.values()),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=101)
    ap.add_argument("--pairs", type=int, default=200)
    ap.add_argument("--vertices", type=int, default=200)
    ap.add_argument("--steps", type=int, default=100)
    ap.add_argument("--out", default="results/baseline-dev")
    a = ap.parse_args()
    out_dir = os.path.join(PACKAGE, a.out)
    for name, half_range in (("box999", 999.0), ("box1", 1.0)):
        started = time.time()
        rows = drift_curves(a.seed, a.pairs, a.vertices, a.steps, half_range)
        record = {"seed": a.seed, "pairs": a.pairs, "vertices": a.vertices, "steps": a.steps,
                  "vertex_half_range": half_range, "numpy": np.__version__, "seconds": round(time.time() - started, 2),
                  "tolerance": tolerance(rows), "curves": rows}
        with open_new(os.path.join(out_dir, f"{name}.json")) as f:
            json.dump(record, f, indent=1)
        last = rows[-1]
        print(name, json.dumps({k: last[k] for k in ("max_sx", "max_sy", "max_sz", "max_sd", "mean_sd",
                                                     "max_sd_vs_f64", "mean_sd_vs_f64")}),
              json.dumps(record["tolerance"]), flush=True)


if __name__ == "__main__":
    main()
