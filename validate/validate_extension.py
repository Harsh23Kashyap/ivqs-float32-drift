"""Independent validator for the sealed extension run.

Written from PROTOCOL.md, the saved .npy outputs and the paper's distance error
sigma_d = |r_ref - r'| / |r_ref|. It imports nothing from src/ or scripts/.

Usage: python -B validate/validate_extension.py [--run-dir results/extension] [--out results/extension-validation.json]
"""
import argparse
import copy
import hashlib
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOXES = ("box999", "box1")
STEPS = (100, 400, 1600)
ARMS = ("A", "B", "C", "D")
STATE_DTYPE = {"A": np.float32, "B": np.float64, "C": np.float32, "D": np.float64}
N_PAIRS, N_VERT = 50, 200
EVAL_SEED = 20261202
BOOT_SEED, BOOT_N = 7, 10000
SLOPES = (("100-400", 100, 400), ("400-1600", 400, 1600), ("100-1600", 100, 1600))
REL_TOL = 1e-12


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_run(run_dir):
    arrays = {}
    for box in BOXES:
        for n in STEPS:
            stem = f"{box}-n{n}"
            arrays[f"{stem}-ref"] = np.load(os.path.join(run_dir, f"{stem}-ref.npy"), allow_pickle=False)
            for arm in ARMS:
                for kind in ("final", "sigma_d"):
                    key = f"{stem}-{arm}-{kind}"
                    arrays[key] = np.load(os.path.join(run_dir, key + ".npy"), allow_pickle=False)
    with open(os.path.join(run_dir, "summary.json")) as f:
        summary = json.load(f)
    return arrays, summary


def close(a, b, tol=REL_TOL):
    a, b = float(a), float(b)
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def boot_ci(rng, x):
    meds = np.median(rng.choice(x, size=(BOOT_N, len(x)), replace=True), axis=1)
    lo, hi = np.percentile(meds, [2.5, 97.5])
    return float(lo), float(hi)


def validate(arrays, summary):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    check("cohort settings match PROTOCOL.md (seed 20261202, 50 pairs, 200 vertices, steps 100/400/1600)",
          summary.get("eval_seed") == EVAL_SEED and summary.get("pairs") == N_PAIRS
          and summary.get("vertices") == N_VERT and list(summary.get("steps", [])) == list(STEPS),
          f"eval_seed={summary.get('eval_seed')}, pairs={summary.get('pairs')}, vertices={summary.get('vertices')}, steps={summary.get('steps')}")

    shape_ok, shape_bad = True, []
    for key, a in arrays.items():
        want_shape = (N_PAIRS, N_VERT) if key.endswith("sigma_d") else (N_PAIRS, N_VERT, 3)
        if key.endswith("-final"):
            want_dtype = STATE_DTYPE[key.split("-")[2]]
        else:
            want_dtype = np.float64
        if a.shape != want_shape or a.dtype != want_dtype or not np.all(np.isfinite(a)):
            shape_ok = False
            shape_bad.append(f"{key}: {a.dtype} {a.shape}")
    check("54 arrays have the protocol shapes, the arm's state dtype (A, C float32; B, D, ref float64) and finite values",
          shape_ok and len(arrays) == 54, f"{len(arrays)} arrays; bad: {shape_bad[:4]}")
    if not shape_ok:
        return checks, {}

    res = summary.get("results", {})
    recomputed = {}
    e = {}
    worst_sigma = 0.0
    for box in BOXES:
        for n in STEPS:
            stem = f"{box}-n{n}"
            ref = arrays[f"{stem}-ref"]
            ref_norm = np.sqrt(np.sum(ref * ref, axis=-1))
            for arm in ARMS:
                diff = ref - arrays[f"{stem}-{arm}-final"].astype(np.float64)
                sd = np.sqrt(np.sum(diff * diff, axis=-1)) / ref_norm
                saved = arrays[f"{stem}-{arm}-sigma_d"]
                rel = np.max(np.abs(sd - saved) / np.maximum(np.abs(saved), 1e-300))
                worst_sigma = max(worst_sigma, float(rel))
                e[(box, n, arm)] = np.median(sd, axis=1)
                if not rel <= 1e-9:
                    check(f"{stem} arm {arm}: saved sigma_d equals sigma_d recomputed from final and reference positions",
                          False, f"max relative difference {rel:.3e}")
    check("sigma_d recomputed from final and reference positions matches the saved sigma_d in 24 of 24 arrays",
          worst_sigma <= 1e-9, f"max relative difference over 24 x 10,000 values: {worst_sigma:.3e} (tolerance 1e-9)")

    ref_gap = 0.0
    for box in BOXES:
        base = arrays[f"{box}-n100-ref"]
        for n in STEPS[1:]:
            other = arrays[f"{box}-n{n}-ref"]
            ref_gap = max(ref_gap, float(np.max(np.abs(other - base) / np.abs(base).max(axis=-1, keepdims=True))))
    check("same pairs and vertices at every step count: the float64 reference at t = 1 agrees across 100, 400 and 1,600 steps",
          ref_gap <= 1e-12, f"max difference relative to the largest coordinate: {ref_gap:.3e} (tolerance 1e-12)")

    rng = np.random.default_rng(BOOT_SEED)
    for box in BOXES:
        for n in STEPS:
            stem = f"{box}-n{n}"
            r = res.get(stem, {})
            out = {}
            for label, num in (("log10_C_over_A", "C"), ("log10_B_over_A", "B")):
                x = np.log10(e[(box, n, num)] / e[(box, n, "A")])
                med = float(np.median(x))
                lo, hi = boot_ci(rng, x)
                rep = r.get(label, {})
                rep_ci = rep.get("ci95", [np.nan, np.nan])
                ok = (close(med, rep.get("median", np.nan)) and close(lo, rep_ci[0]) and close(hi, rep_ci[1])
                      and close((hi - lo) / 2, rep.get("halfwidth", np.nan)))
                check(f"{stem} {label}: median, 95% interval and half-width match", ok,
                      f"recomputed {med:.12f} [{lo:.12f}, {hi:.12f}]; reported {rep.get('median')} {rep_ci}")
                out[label] = {"median": med, "ci95": [lo, hi], "halfwidth": (hi - lo) / 2}
            below = int(np.sum(e[(box, n, "C")] < e[(box, n, "A")]))
            above = int(np.sum(e[(box, n, "C")] > e[(box, n, "A")]))
            check(f"{stem} sign count e_C < e_A and e_C > e_A matches, and below + above + ties = 50",
                  below == r.get("pairs_C_below_A") and above == r.get("pairs_C_above_A") and below + above <= N_PAIRS,
                  f"recomputed {below} below, {above} above; reported {r.get('pairs_C_below_A')}, {r.get('pairs_C_above_A')}")
            med_e = {arm: float(np.median(e[(box, n, arm)])) for arm in ARMS}
            rep_e = r.get("median_endpoint", {})
            check(f"{stem} median per-pair e of arms A to D matches",
                  all(close(med_e[a], rep_e.get(a, np.nan)) for a in ARMS), f"recomputed {med_e}")
            floor = med_e["A"] / med_e["D"]
            check(f"{stem} arm D floor: median e_A / median e_D at least 1e6", floor >= 1e6, f"ratio {floor:.3e}")
            curve = r.get("curve_A", [])
            sd_a = None
            if curve:
                stem_ref = arrays[f"{stem}-ref"]
                diff = stem_ref - arrays[f"{stem}-A-final"].astype(np.float64)
                sd_a = np.sqrt(np.sum(diff * diff, axis=-1)) / np.sqrt(np.sum(stem_ref * stem_ref, axis=-1))
            steps_ok = len(curve) == 20 and [c.get("step") for c in curve] == [n * (k + 1) // 20 for k in range(20)]
            last_ok = sd_a is not None and close(curve[-1].get("max_sd_A"), sd_a.max(), 1e-9) and close(curve[-1].get("mean_sd_A"), sd_a.mean(), 1e-9)
            check(f"{stem} arm A curve: 20 checkpoints at n/20 spacing, last checkpoint equals pooled max and mean sigma_d at step n",
                  steps_ok and last_ok,
                  f"last reported max {curve[-1].get('max_sd_A') if curve else None}, recomputed {None if sd_a is None else float(sd_a.max())}")
            out["median_endpoint"] = med_e
            out["pairs_C_below_A"], out["pairs_C_above_A"] = below, above
            recomputed[stem] = out
        slopes = {}
        for name, n1, n2 in SLOPES:
            x = (np.log10(e[(box, n2, "A")]) - np.log10(e[(box, n1, "A")])) / (np.log10(n2) - np.log10(n1))
            med = float(np.median(x))
            lo, hi = boot_ci(rng, x)
            rep = res.get(f"{box}-growth_slope_A", {}).get(name, {})
            rep_ci = rep.get("ci95", [np.nan, np.nan])
            check(f"{box} arm A growth slope {name} (two-point, per pair): median and 95% interval match",
                  close(med, rep.get("median", np.nan)) and close(lo, rep_ci[0]) and close(hi, rep_ci[1]),
                  f"recomputed {med:.12f} [{lo:.12f}, {hi:.12f}]; reported {rep.get('median')} {rep_ci}")
            slopes[name] = {"median": med, "ci95": [lo, hi]}
        recomputed[f"{box}-growth_slope_A"] = slopes

    p = recomputed["box999-n100"]
    ca, ba = p["log10_C_over_A"], p["log10_B_over_A"]
    target = ca["median"] <= -0.70 and ca["ci95"][1] < -0.30
    p1 = abs(ba["median"]) <= 0.10 and -0.10 <= ba["ci95"][0] and ba["ci95"][1] <= 0.10
    inconclusive = ca["halfwidth"] > 0.15 or (ca["ci95"][0] <= -0.70 and ca["ci95"][1] >= -0.30)
    h2 = ca["median"] >= -0.30 and ca["ci95"][0] > -0.70 and ba["median"] <= -0.70
    decision = "inconclusive" if inconclusive else ("H1 supported" if target and p1 else ("H2 supported" if h2 else "mixed"))
    recomputed["decision"] = decision
    recomputed["primary_endpoint"] = ca["median"]
    recomputed["primary_ci95"] = ca["ci95"]
    return checks, recomputed


def run(arrays, summary):
    checks, recomputed = validate(arrays, summary)
    return all(c["ok"] for c in checks), checks, recomputed


def corruption_tests(arrays, summary):
    tests = []

    def attempt(name, mutate):
        a2 = {k: v.copy() for k, v in arrays.items()}
        s2 = copy.deepcopy(summary)
        mutate(a2, s2)
        passed, checks, _ = run(a2, s2)
        failed = [c["name"] for c in checks if not c["ok"]]
        tests.append({"name": name, "rejected": not passed, "failed_checks": failed[:3]})

    def reorder_pairs(a, s):
        x = a["box999-n100-A-sigma_d"]
        x[[0, 1]] = x[[1, 0]]

    def reorder_vertices(a, s):
        x = a["box999-n100-C-final"]
        x[3] = x[3][::-1]

    def score_change_sigma(a, s):
        a["box999-n100-A-sigma_d"][7, 11] *= 1.5

    def score_change_summary(a, s):
        s["results"]["box999-n100"]["log10_C_over_A"]["median"] += 0.01

    def membership_swap(a, s):
        for k in list(a):
            if k.startswith("box999-n100-"):
                a[k][0] = a[k][1]

    def membership_drop(a, s):
        for k in list(a):
            if k.startswith("box999-n100-"):
                a[k] = a[k][1:]

    def label_flip_a_c(a, s):
        for kind in ("final", "sigma_d"):
            ka, kc = f"box999-n100-A-{kind}", f"box999-n100-C-{kind}"
            a[ka], a[kc] = a[kc], a[ka]

    def label_flip_a_b(a, s):
        for kind in ("final", "sigma_d"):
            ka, kb = f"box999-n100-A-{kind}", f"box999-n100-B-{kind}"
            a[ka], a[kb] = a[kb], a[ka]

    attempt("reorder: swap pairs 0 and 1 in the box999 n100 arm A sigma_d", reorder_pairs)
    attempt("reorder: reverse the vertex order of pair 3 in the box999 n100 arm C final positions", reorder_vertices)
    attempt("score change: one saved arm A sigma_d value times 1.5", score_change_sigma)
    attempt("score change: reported primary median plus 0.01 decades", score_change_summary)
    attempt("membership change: pair 0 replaced by a copy of pair 1 in every box999 n100 array", membership_swap)
    attempt("membership change: pair 0 dropped from every box999 n100 array", membership_drop)
    attempt("label flip: arms A and C swapped at box999 n100", label_flip_a_c)
    attempt("label flip: arms A and B swapped at box999 n100", label_flip_a_b)
    return tests


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default="results/extension")
    ap.add_argument("--out", default="results/extension-validation.json")
    ap.add_argument("--no-corruption", action="store_true")
    args = ap.parse_args()
    run_dir = os.path.join(PKG, args.run_dir)
    arrays, summary = load_run(run_dir)
    passed, checks, recomputed = run(arrays, summary)

    extra = []
    rec_path = os.path.join(PKG, "results/extension-run.json")
    if args.run_dir == "results/extension" and os.path.exists(rec_path):
        with open(rec_path) as f:
            rec = json.load(f)
        runner_rec = rec.get("runner_record", {})
        rp = os.path.join(PKG, runner_rec.get("path", ""))
        extra.append({"name": "runner-written record bytes match the sha256 in results/extension-run.json",
                      "ok": os.path.isfile(rp) and sha256(rp) == runner_rec.get("sha256"),
                      "detail": runner_rec.get("sha256", "")})
        listed = [o for o in rec.get("outputs", []) if o.endswith(".npy")]
        extra.append({"name": "every output listed in results/extension-run.json exists (54 .npy plus summary.json)",
                      "ok": len(listed) == 54 and all(os.path.isfile(os.path.join(PKG, o)) for o in rec.get("outputs", [])),
                      "detail": f"{len(listed)} .npy listed"})
        import gzip
        with gzip.open(os.path.join(PKG, "results/receipt-extension.json.gz")) as f:
            receipt = json.load(f)
        with open(os.path.join(PKG, "results/freeze.json")) as f:
            freeze = json.load(f)
        sealed = json.dumps(freeze)
        rin = receipt.get("input_sha256", {})
        if isinstance(rin, str):
            rin = json.loads(rin.replace("'", '"'))
        code_hashes = {os.path.relpath(k, PKG): v for k, v in rin.items()}
        matched = [k for k, v in code_hashes.items() if v in sealed]
        current = [k for k, v in code_hashes.items() if sha256(os.path.join(PKG, k)) == v]
        extra.append({"name": "receipt input sha256 values appear in results/freeze.json and equal the files on disk",
                      "ok": receipt.get("returncode") == 0 and len(matched) == len(code_hashes) == len(current) and len(code_hashes) > 0,
                      "detail": f"{len(matched)} of {len(code_hashes)} in the seal, {len(current)} of {len(code_hashes)} equal on disk, receipt returncode {receipt.get('returncode')}"})
        prim = rec.get("primary", {})
        prim_text = json.dumps(prim)
        extra.append({"name": "decision recomputed from the outputs matches the decision in results/extension-run.json",
                      "ok": recomputed.get("decision", "?") in prim_text,
                      "detail": f"recomputed: {recomputed.get('decision')}"})
    checks += extra
    passed = passed and all(c["ok"] for c in extra)

    inputs = {os.path.relpath(os.path.join(run_dir, f), PKG): sha256(os.path.join(run_dir, f))
              for f in sorted(os.listdir(run_dir)) if f.endswith(".npy") or f == "summary.json"}
    for rel in ("PROTOCOL.md", "results/extension-run.json", "results/freeze.json", "results/receipt-extension.json.gz"):
        if os.path.exists(os.path.join(PKG, rel)):
            inputs[rel] = sha256(os.path.join(PKG, rel))

    tests = [] if args.no_corruption else corruption_tests(arrays, summary)
    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": inputs,
        "passed": bool(passed),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": recomputed,
        "not_checked": [
            "Spearman of the scale-defect predictor against e_B: it needs Mc in float32 and float64, which are not saved outputs",
            "float32 rounding of the arms (out of the protocol's validation scope)",
        ],
        "numpy": np.__version__,
        "python": sys.version.split()[0],
    }
    out = os.path.join(PKG, args.out)
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "checks": len(checks), "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruption_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}",
                      "primary": recomputed.get("primary_endpoint"), "decision": recomputed.get("decision")}, indent=1))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
