import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import ivqs  # noqa: E402
from guard import check_seal, open_new  # noqa: E402


def _setup(n_pairs=8, n_vertices=16, seed=7):
    pairs = ivqs.random_pairs(np.random.default_rng([seed, 0]), n_pairs)
    r = ivqs.random_vertices(np.random.default_rng([seed, 1]), n_vertices, 999.0)
    return pairs, r


def test_float64_incremental_matches_standard_path():
    pairs, r = _setup()
    n = 50
    inc = ivqs.Incremental(pairs, r, n, ivqs.F64, ivqs.F64)
    for k in range(1, n + 1):
        test = inc.advance()
        _, dist = ivqs.relative_errors(ivqs.standard_at(pairs, r, k, n, ivqs.F64), test)
        assert dist.max() < 1e-11


def test_step_quaternion_power_reaches_end_key():
    pairs, _ = _setup()
    n = 25
    c = ivqs.incremental_constants(pairs, n, ivqs.F64)
    mc_n = np.stack([np.linalg.matrix_power(m, n) for m in c["mc"]])
    target_scale = pairs["sn"].astype(np.float64) / pairs["s0"].astype(np.float64)
    det_root = np.cbrt(np.linalg.det(mc_n))
    assert np.allclose(det_root, target_scale, rtol=1e-12)
    assert np.allclose(np.linalg.norm(c["qc"], axis=1), 1.0, atol=1e-15)


def test_end_keys_are_reproduced_by_standard_path():
    pairs, r = _setup()
    end = ivqs.standard_at(pairs, r, 10, 10, ivqs.F64)
    p = ivqs._cast(pairs, np.float64)
    direct = ivqs.vqs_transform(p["vn"], p["qn"], p["sn"], r.astype(np.float64))
    assert np.allclose(end, direct, rtol=1e-12, atol=1e-9)


def test_short_arc_without_sign_flip():
    pairs, _ = _setup(n_pairs=2000)
    cos_a, _, _ = ivqs.relative_rotation(pairs["q0"].astype(np.float64), pairs["qn"].astype(np.float64))
    assert cos_a.min() > 0


def test_float32_arm_runs_in_float32():
    pairs, r = _setup()
    inc = ivqs.Incremental(pairs, r, 10, ivqs.F32, ivqs.F32)
    assert inc.advance().dtype == np.float32 and inc.mc.dtype == np.float32


def test_op_counts_less_than_half():
    std, inc = ivqs.op_counts()
    assert inc == {"mul": 9, "add": 9}
    assert sum(inc.values()) < 0.5 * sum(std.values())


def test_open_new_refuses_overwrite(tmp_path):
    path = tmp_path / "out.json"
    with open_new(str(path)) as f:
        f.write("{}")
    with pytest.raises(FileExistsError):
        open_new(str(path))


def test_check_seal_detects_change(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "a.txt").write_text("one")
    from guard import sha256_file
    (tmp_path / "results" / "freeze.json").write_text(
        '{"files": {"a.txt": "%s"}}' % sha256_file(str(tmp_path / "a.txt")))
    assert check_seal(str(tmp_path)) == []
    (tmp_path / "a.txt").write_text("two")
    assert check_seal(str(tmp_path)) == ["changed: a.txt"]
    assert check_seal(str(tmp_path / "nowhere"))[0].startswith("no seal")
