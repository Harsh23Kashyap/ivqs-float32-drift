"""The 2 x 2 precision factorial: constants (Mc, V0, Vc) in float32 or float64, crossed with the per-vertex state."""
import numpy as np

import ivqs

ARMS = {"A": (ivqs.F32, ivqs.F32), "B": (ivqs.F32, ivqs.F64), "C": (ivqs.F64, ivqs.F32), "D": (ivqs.F64, ivqs.F64)}


def run_arms(pairs, r, n):
    """Per pair, the median and maximum over vertices of sigma_d against the float64 standard path at step n,
    plus the per-step pooled maximum and mean for arm A (the paper's setting)."""
    arms = {name: ivqs.Incremental(pairs, r, n, c, s) for name, (c, s) in ARMS.items()}
    curve = []
    for k in range(1, n + 1):
        states = {name: inc.advance() for name, inc in arms.items()}
        if k == n or k % max(1, n // 20) == 0:
            ref = ivqs.standard_at(pairs, r, k, n, ivqs.F64)
            _, dist_a = ivqs.relative_errors(ref, states["A"])
            curve.append({"step": k, "max_sd_A": float(dist_a.max()), "mean_sd_A": float(dist_a.mean())})
    out = {"ref": ref}
    for name, inc in arms.items():
        _, dist = ivqs.relative_errors(ref, inc.r)
        out[name] = {"median": np.median(dist, axis=1), "max": dist.max(axis=1), "dist": dist, "final": inc.r}
    return out, curve


def scale_defect(pairs, n):
    """Mechanism predictor per pair: n times the relative error of the per-step scale of the float32 Mc,
    with the scale read as det(Mc)^(1/3) in float64."""
    m32 = ivqs.incremental_constants(pairs, n, ivqs.F32)["mc"].astype(np.float64)
    m64 = ivqs.incremental_constants(pairs, n, ivqs.F64)["mc"]
    rho32, rho64 = np.cbrt(np.linalg.det(m32)), np.cbrt(np.linalg.det(m64))
    return n * np.abs(rho32 / rho64 - 1.0)
