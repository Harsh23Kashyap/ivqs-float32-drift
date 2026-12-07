"""Incremental VQS interpolation (Li, GameOn-Asia 2007, E.3-1 to E.3-5) next to the standard Lerp, Slerp and
exponential path (E.1-1, E.2-1). Reimplemented from the paper's equations; no code was released.

Shapes: P key-frame pairs, N vertices. Translations (P, 3), quaternions (P, 4) as [w, x, y, z], scales (P,),
vertices (N, 3), transformed vertices (P, N, 3).
"""
import numpy as np

F32, F64 = np.float32, np.float64
TRANSLATION_RANGE = 999.0
ANGLE_RANGE_DEG = (1.0, 89.0)
SCALE_RANGE = (0.1, 10.0)


def random_pairs(rng, n_pairs):
    """Paper ranges. Each key frame gets its own random unit axis and an angle uniform in [1, 89] degrees."""
    def one_key():
        v = rng.uniform(-TRANSLATION_RANGE, TRANSLATION_RANGE, size=(n_pairs, 3))
        axis = rng.normal(size=(n_pairs, 3))
        axis /= np.linalg.norm(axis, axis=1, keepdims=True)
        theta = np.radians(rng.uniform(*ANGLE_RANGE_DEG, size=n_pairs))
        q = np.concatenate([np.cos(theta / 2)[:, None], np.sin(theta / 2)[:, None] * axis], axis=1)
        s = rng.uniform(*SCALE_RANGE, size=n_pairs)
        return v, q, s

    v0, q0, s0 = one_key()
    vn, qn, sn = one_key()
    # The test runs in float32, so the key frames are float32 values; float64 arms see the same values.
    return {k: a.astype(F32) for k, a in dict(v0=v0, q0=q0, s0=s0, vn=vn, qn=qn, sn=sn).items()}


def random_vertices(rng, n_vertices, half_range):
    return rng.uniform(-half_range, half_range, size=(n_vertices, 3)).astype(F32)


def _cross(a, b):
    return np.stack([a[..., 1] * b[..., 2] - a[..., 2] * b[..., 1],
                     a[..., 2] * b[..., 0] - a[..., 0] * b[..., 2],
                     a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]], axis=-1)


def _dot(a, b):
    return a[..., 0] * b[..., 0] + a[..., 1] * b[..., 1] + a[..., 2] * b[..., 2]


def relative_rotation(q0, qn):
    """cos(alpha), sin(alpha) and the axis u of qn q0^-1 (E.3-2)."""
    w0, u0, wn, un = q0[:, 0], q0[:, 1:], qn[:, 0], qn[:, 1:]
    cos_a = w0 * wn + _dot(u0, un)
    vec = w0[:, None] * un - wn[:, None] * u0 + _cross(u0, un)
    sin_a = np.sqrt(_dot(vec, vec))
    return cos_a, sin_a, vec / sin_a[:, None]


def vqs_transform(v, q, s, r):
    """E.1-1 as written: r' = s((w^2 - u.u) r + 2(u.r)u + 2w(u x r)) + v, in the dtype of the inputs."""
    w, u = q[:, None, 0:1], q[:, None, 1:]
    rr = r[None, :, :]
    two = r.dtype.type(2)
    out = (w * w - _dot(u, u)[..., None]) * rr + two * _dot(u, rr)[..., None] * u + two * w * _cross(u, rr)
    return s[:, None, None] * out + v[:, None, :]


def _cast(pairs, dtype):
    """Key frames in dtype, with q0 and qn renormalised in dtype (float32 storage leaves |q| off 1 by about 1e-7)."""
    p = {key: a.astype(dtype) for key, a in pairs.items()}
    for key in ("q0", "qn"):
        p[key] = p[key] / np.sqrt(np.sum(p[key] * p[key], axis=1, keepdims=True))
    return p


def standard_at(pairs, r, k, n, dtype):
    """Standard interpolation at step k of n (Lerp, Slerp, exponential scale), then E.1-1, all in dtype."""
    p = _cast(pairs, dtype)
    t = dtype(k) / dtype(n)
    one = dtype(1)
    v = p["v0"] + t * (p["vn"] - p["v0"])
    cos_a, sin_a, _ = relative_rotation(p["q0"], p["qn"])
    alpha = np.arctan2(sin_a, cos_a)
    q = (np.sin((one - t) * alpha)[:, None] * p["q0"] + np.sin(t * alpha)[:, None] * p["qn"]) / np.sin(alpha)[:, None]
    s = p["s0"] * np.power(p["sn"] / p["s0"], t)
    return vqs_transform(v, q, s, r.astype(dtype))


def incremental_constants(pairs, n, dtype):
    """Mc, V0 and Vc of E.3-3 to E.3-5, computed in dtype."""
    p = _cast(pairs, dtype)
    nd = dtype(n)
    vc = (p["vn"] - p["v0"]) / nd
    cos_a, sin_a, u = relative_rotation(p["q0"], p["qn"])
    beta = np.arctan2(sin_a, cos_a) / nd
    wc, uc = np.cos(beta), np.sin(beta)[:, None] * u
    sc = np.power(p["sn"] / p["s0"], dtype(1) / nd)
    two = dtype(2)
    eye = np.eye(3, dtype=dtype)[None]
    outer = uc[:, :, None] * uc[:, None, :]
    skew = np.zeros((len(wc), 3, 3), dtype=dtype)
    skew[:, 0, 1], skew[:, 0, 2], skew[:, 1, 2] = -uc[:, 2], uc[:, 1], -uc[:, 0]
    skew[:, 1, 0], skew[:, 2, 0], skew[:, 2, 1] = uc[:, 2], -uc[:, 1], uc[:, 0]
    mc = sc[:, None, None] * ((wc * wc - _dot(uc, uc))[:, None, None] * eye + two * outer + two * wc[:, None, None] * skew)
    v0 = p["v0"]
    mv0 = np.einsum("pij,pj->pi", mc, v0)
    mvc = np.einsum("pij,pj->pi", mc, vc)
    return {"mc": mc, "V0": vc + v0 - mv0, "Vc": vc - mvc, "sc": sc, "qc": np.concatenate([wc[:, None], uc], axis=1)}


def step(mc, r, big_v):
    """r_{k+1} = Mc r_k + V_k: 9 multiplications and 9 additions per vertex, in the operands' dtype."""
    return (mc[:, None, :, 0] * r[..., 0:1] + mc[:, None, :, 1] * r[..., 1:2]
            + mc[:, None, :, 2] * r[..., 2:3] + big_v[:, None, :])


class Incremental:
    """One arm of the precision factorial: constants computed in const_dtype, state kept in state_dtype."""

    def __init__(self, pairs, r, n, const_dtype, state_dtype):
        c = incremental_constants(pairs, n, const_dtype)
        self.state_dtype = state_dtype
        self.mc = c["mc"]
        self.vc = c["Vc"]
        self.big_v = c["V0"].astype(state_dtype)
        self.r = standard_at(pairs, r, 0, n, state_dtype)

    def advance(self):
        self.r = step(self.mc, self.r, self.big_v).astype(self.state_dtype)
        self.big_v = (self.big_v + self.vc).astype(self.state_dtype)
        return self.r


def relative_errors(ref, test):
    """sigma_x, sigma_y, sigma_z and sigma_d of Section 5, normalised by |ref|, computed in float64."""
    ref, test = ref.astype(F64), test.astype(F64)
    norm = np.sqrt(_dot(ref, ref))
    diff = np.abs(ref - test)
    return diff / norm[..., None], np.sqrt(_dot(ref - test, ref - test)) / norm


def op_counts():
    """Multiplications and additions per vertex, counted from the expressions in vqs_transform and step."""
    standard = {"mul": 1 + 3 + 3 + 3 + 1 + 3 + 1 + 6 + 3 + 3, "add": 2 + 1 + 2 + 3 + 6 + 3}
    incremental = {"mul": 9, "add": 6 + 3}
    return standard, incremental
