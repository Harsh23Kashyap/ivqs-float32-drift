# Protocol: where the float32 drift of incremental VQS interpolation comes from

## Status at registration
UNRUN; locally frozen on 2026-12-02 with `python3 -m prt seal` (results/freeze.json). Evidence label of the extension at registration: proposed. The baseline (BASELINE_FIDELITY.md) and the discriminating-power check ran on the development seed only; every look at data is in results/exposure-ledger.md.

## Question
In the float32 test of "VQS Transformation with an Incremental Approach" (Xin Li, GameOn-Asia 2007, Section 5), does the drift of the incremental path come from rounding the per-pair constants Mc, V0 and Vc once, or from rounding each vertex at every step?

## Hypothesis
H1: the constants carry the drift. A float32 Mc is a slightly wrong map applied k times; its scale error d compounds as (1 + d)^k, about 1 + kd, so drift grows about linearly in k. Independent per-step rounding of the state would grow about as the square root of k.
- P1: arm B (float32 constants, float64 state) ties arm A (float32 constants and state, the paper's setting).
- P2: arm C (float64 constants, float32 state) keeps at most a fifth of arm A's drift.
- P3: the drift of arm A grows with a slope between 0.8 and 1.2 in log error against log step count.

H2, the alternative: the state carries the drift, so C ties A, B keeps at most a fifth of A's drift, and the slope lies near 0.5.

The hypothesis was written after the development-seed factorial, which gave median B/A 0.99, C/A 0.11 and slope 0.95 (results/power-check-dev.json). The evaluation seed has not been drawn.

## Data
Synthetic, from seeded numpy generators (`numpy.random.default_rng([seed, stream])`, PCG64), in the paper's ranges: translations uniform in [-999, 999], rotation angles uniform in [1, 89] degrees about a random unit axis for each key frame, scales uniform in [0.1, 10]. Key frames are stored as float32 values, and every arm reads the same values. Vertices: components uniform in [-999, 999] (primary box) or [-1, 1] (sensitivity box). Stream 0 draws the pairs and stream 1 the vertices. No downloads.

## Evaluation cohort
- Rule, fixed now: the 50 key-frame pairs drawn by `random_pairs(default_rng([20261202, 0]), 50)` and the 200 vertices drawn by `random_vertices(default_rng([20261202, 1]), 200, box)`, at 100, 400 and 1,600 steps, with the same pairs at every step count.
- Why 50 pairs: the precision floor is a 95% bootstrap half-width of at most 0.15 decades for the median of log10(e_C / e_A), so that one interval cannot reach both decision thresholds, which are 0.40 decades apart. On the development seed the half-widths were 0.18, 0.12, 0.09 and 0.06 decades for 25, 50, 100 and 200 pairs at 100 steps, and 0.21, 0.13, 0.11 and 0.08 at 400 steps. 50 is the smallest of these sizes that clears the floor at both step counts.
- Development slice: seed 101 (200 pairs, 200 vertices), used before the seal for the baseline and the discriminating-power check, and not part of the evaluation.

## Methods
- Arms: A = constants float32, state float32 (the paper); B = constants float32, state float64; C = constants float64, state float32; D = both float64.
- Constants (E.3-1 to E.3-5), computed in the arm's constant precision from the stored key frames, with q0 and qn renormalised in that precision: vc = (vn - v0)/n; alpha = atan2(|vec(qn q0^-1)|, q0.qn); qc = [cos(alpha/n), sin(alpha/n) u]; sc = (sn/s0)^(1/n); Mc = sc((wc^2 - uc.uc) I + 2 uc uc^T + 2 wc [uc]x); V0 = vc + v0 - Mc v0; Vc = vc - Mc vc.
- State: start from E.1-1 at key frame 0 in the state precision, then r(k+1) = Mc r(k) + V(k) and V(k+1) = V(k) + Vc. In the mixed arms the arithmetic runs in float64 and the state is rounded once per step.
- Reference: the standard path (Lerp, Slerp, exponential scale, then E.1-1) in float64 from the same stored key frames.
- Per vertex: sigma_d = |r_ref - r'| / |r_ref| at step n, the paper's distance error. Per pair: e = median of sigma_d over the 200 vertices.
- Code: src/ivqs.py, src/factorial.py and scripts/run_extension.py, with tests in tests/.

## Control
Arm A, the paper's own float32 setting, is the control for both comparisons; arms B and C each change one factor. All arms see the same key frames, vertices and step counts, and they are compared against the same float64 reference. Arm D is the floor: if its median e is not at least 1e6 times below arm A's, the reimplementation is wrong and the run stops (Failure handling).

## Primary endpoint
The median over the 50 evaluation pairs of log10(e_C / e_A) at 100 steps, primary vertex box. Numerical target under H1: at most -0.70 (C keeps at most a fifth of A's drift), with the upper bound of the 95% interval below -0.30.

## Analysis plan
- Independent unit: the key-frame pair. Vertices in a pair share the same constants, so they are clustered; they enter only through the per-pair median, and no test runs at the vertex level.
- Method: percentile bootstrap of the median over pairs, 10,000 resamples, generator seed 7.
- Minimum detectable effect: the development SD of per-pair log10(e_C / e_A) was 0.34 decades at 100 steps, so with 50 pairs the detectable shift at 5% two-sided and 80% power is about 2.8 x 1.25 x 0.34 / sqrt(50) = 0.17 decades, below the 0.40-decade gap between thresholds.
- Discordant-pair floor: the runner counts pairs with e_C < e_A and with e_C > e_A. The sign count is read only if at least 10 pairs are discordant.
- Equivalence margin for a tie (P1): |median log10(e_B / e_A)| at most 0.10 decades (a factor of 1.26), with the 95% interval inside plus or minus 0.10.
- Decision at 100 steps, primary box: H1 is supported if the primary target is met and P1 holds. H2 is supported if the median log10(e_C / e_A) is at least -0.30 with the interval's lower bound above -0.70, and the median log10(e_B / e_A) is at most -0.70. Anything else is mixed.
- Inconclusive: the primary interval is wider than 0.15 decades (half-width), or it contains both -0.70 and -0.30.
- The step counts 400 and 1,600 and the sensitivity box are secondary. They are reported with the same rules and no multiplicity correction, and they do not change the primary decision.

## Secondary measures
- P3, growth: median per-pair slope of log10 e_A against log10 n for 100 to 400, 400 to 1,600 and 100 to 1,600 steps, with bootstrap intervals. H1 predicts 0.8 to 1.2.
- Mechanism check: Spearman correlation across pairs between the scale-defect predictor n |det(Mc32)^(1/3) / det(Mc64)^(1/3) - 1| and e_B at 100 steps. H1 predicts at least 0.5 (development seed: 0.85).
- Arm A curves: pooled maximum and mean sigma_d at 20 checkpoints per step count.
- The arm D floor at each step count, and everything above for the sensitivity box.

## Costs
On the development seed the baseline took 0.94 s and the power check 1.58 s. The extension is estimated at under a minute of CPU and 7.7 MB of .npy outputs. No GPU, no network, no paid tools.

## Rerun tolerance
On this laptop with this lockfile, a clean rerun must give the same primary median and interval to 1e-12 decades (deterministic numpy, fixed bootstrap seed). On another machine, medians within 0.02 decades and interval bounds within 0.05 decades; float32 results on other hardware may differ in the last bit.

## Failure handling
The runner refuses to start if the seal is broken or results/extension already holds files. A failed or interrupted run keeps its directory and logs; the correction goes into AMENDMENT-1.md and a new run directory (results/extension-2). If arm D is not at least 1e6 below arm A, the run is stopped and treated as an implementation error. Seed, cohort, thresholds and endpoint do not change after evaluation results are seen.

## Validation scope
A different agent validates from the saved outputs (final vertex positions of each arm and of the float64 reference, and per-vertex sigma_d, as .npy files), this protocol and the paper's definition of sigma_d. It recomputes sigma_d, the per-pair medians and the primary endpoint without importing src/ or scripts/. It does not re-derive the float32 rounding of the arms. Out of scope: other hardware, GPU float32 with fused multiply-add, hierarchical key frames, and wall-clock timing.

## Unrun
- The extension: `cd <toolkit> && python3 -m prt heavy -- <package>/environment/.venv/bin/python <package>/scripts/run_extension.py`
- The other mapping of the rotation range (the angle between q0 and qn in [1, 89] degrees instead of each key frame's angle).
- Fixes suggested by the outcome: periodic re-anchoring and split float32 constants (IDEAS.md candidates 2 and 3).
- A wall-clock timing study of 9 + 9 against 28 + 17 operations.
- Independent validation and the clean rerun.
