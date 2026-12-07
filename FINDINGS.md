# Findings

Paper: "VQS Transformation with an Incremental Approach" (Xin Li, GameOn-Asia 2007), the float32 drift test of Section 5. Question: does the drift of the incremental path come from rounding the per-pair constants Mc, V0 and Vc once, or from rounding each vertex at every step? Code: our numpy reimplementation of E.1-1 and E.3-1 to E.3-5 (no code was released). Protocol sealed before the run (PROTOCOL.md, results/freeze.json).

## Primary result
Evaluation cohort: 50 key-frame pairs, 200 vertices per pair, 100 steps, vertices uniform in [-999, 999], seed 20261202. Error per pair: the median over 200 vertices of the paper's relative distance error sigma_d, against a float64 standard path (Lerp, Slerp, exponential scale).

- Arm C (constants in float64, vertex state in float32) against arm A (both in float32, the paper's setting): the median over 50 pairs of log10(e_C / e_A) is -1.05 decades, 95% bootstrap interval -1.17 to -0.90 (half-width 0.14; precision floor 0.15). The target was at most -0.70 with the upper bound below -0.30, and it is met. e_C is below e_A in 50 of 50 pairs.
- Control, arm B (constants in float32, state in float64) against arm A: the median log10(e_B / e_A) is -0.0009 decades, 95% interval -0.0043 to 0.0043, inside the tie margin of plus or minus 0.10.
- Decision by the sealed rule: H1 is supported. Rounding the constants once in float32 carries the drift; rounding the state at every step adds almost none of it.
- Median per-pair error at 100 steps: 5.1E-06 for arm A, 5.0E-06 for arm B, 4.0E-07 for arm C and 7.2E-15 for arm D (both in float64).
- Arm D floor: median e_A over median e_D is 7.2E+08 here and 3.8E+08 to 7.2E+08 across 6 of 6 conditions, above the 1E+06 floor that guards against a wrong reimplementation.
- Evidence: actual local execution (one sealed run, 3.25 s, exit 0, results/extension-run.json); separately implemented local validation (50 of 50 checks pass and 8 of 8 planted corruptions are rejected, results/extension-validation.json); clean rerun (54 of 54 .npy files byte-identical and 481 of 481 summary fields equal, results/rerun.json).

## Secondary results (no decision weight)
- Primary box, 400 and 1,600 steps: C/A medians -1.04 and -1.03 decades, but the half-widths are 0.156 and 0.179, over the 0.15 floor, so both are inconclusive under the protocol's rule. B/A medians -0.0008 and -0.0011 (inside plus or minus 0.10). e_C is below e_A in 50 of 50 pairs at both.
- Sensitivity box (vertices uniform in [-1, 1]): C/A medians -0.48, -0.48 and -0.55 decades at 100, 400 and 1,600 steps. The -0.70 target is missed at all 3 while the B/A tie holds at all 3, so all 3 are mixed. e_C is below e_A in 47, 46 and 47 of 50 pairs. As ratios, 10 to these medians is 0.33, 0.33 and 0.28, against 0.089 in the primary box at 100 steps, so float64 constants remove less of the drift when the vertices sit near the origin. We did not test why.
- Growth of arm A's error (P3, two-point slope of log10 e against log10 n, median over 50 pairs), primary box: 0.82 (95% interval 0.68 to 1.01) for 100 to 400 steps, 0.99 (0.71 to 1.11) for 400 to 1,600 and 0.95 (0.85 to 1.01) for 100 to 1,600. All 3 medians lie in the predicted 0.8 to 1.2; the first two intervals reach below 0.8. The 100 to 1,600 interval excludes 0.5, the slope expected if per-step rounding dominated. Sensitivity box: 1.04, 1.02 and 1.06.
- Mechanism check (actual local execution only; not recomputed by the validator because Mc in float32 and float64 is not a saved output): Spearman correlation across 50 pairs between the scale-defect predictor and e_B at 100 steps is 0.83 in the primary box (prediction at least 0.5) and -0.09 in the sensitivity box.
- Arm A pooled maximum sigma_d at step 100, primary box: 8.8E-05 over 50 x 200 vertices.

## Baseline against the paper
Development seed 101 at the paper's size (200 pairs, 200 vertices, 100 steps), float32 incremental against float32 standard, pooled over 40,000 vertex pairs. Label: actual local execution, development seed only (BASELINE_FIDELITY.md).
- Average distance error at step 100: 5.1E-06, below the paper's text bound of 1.0E-05.
- Maximum distance error at step 100: 2.0E-04 with vertices in [-999, 999], twice the paper's text bound of 1.0E-04; 6.5E-05 with vertices in [-1, 1], where the bound holds at all 101 steps. The paper does not state its vertex distribution. The largest relative errors come from a few vertices whose transformed position lies near the origin (|r| from 68 to 198, against a median |r| of 4,430 over 40,000), so this maximum depends on that setup choice. The extension's per-pair median is not moved by these few vertices.
- Operation count: 9 multiplications and 9 additions per incremental step, against 27 and 17 for E.1-1 as we wrote it (18 of 44 operations, 0.41). The paper counts 28 multiplications for E.1-1; we did not find the extra one.

## What failed
- The paper's maximum-error bound of 1.0E-04 did not hold at step 100 under our [-999, 999] vertex box (2.0E-04); see the baseline section for the setup difference.
- The sensitivity box missed the -0.70 target at 3 of 3 step counts.
- The primary-box intervals at 400 and 1,600 steps are wider than the precision floor, so those two conditions give no conclusion.
- The growth-slope intervals for 100 to 400 and 400 to 1,600 steps reach below the predicted 0.8.
- Nothing failed in the checks of the run itself: the arm D floor held in 6 of 6 conditions, the validator passed 50 of 50 checks and the rerun matched.

## Limits
- One laptop (Apple silicon CPU, CPython 3.13.14, numpy 2.5.5). GPU float32, fused multiply-add and other hardware were not tested; float32 results there may differ in the last bit.
- Synthetic key frames and vertices in the paper's ranges. Three choices the paper leaves open are ours: the vertex distribution, a random angle in [1, 89] degrees for each key frame, and pooling over pairs. The result holds for our reimplementation, not for the author's code, which was not released.
- The hypothesis was written after a development-seed run (median B/A 0.99, C/A 0.11, slope 0.95), before the evaluation seed was drawn.
- The reference is our float64 standard path. On the development seed, the float32 standard path's own error at step 100 is 8.4E-08 on average, so this choice moves little.
- The 50-pair cohort was sized for the primary endpoint. It is too small for the 0.15-decade floor at 400 and 1,600 steps in the primary box.
- The Spearman mechanism check rests on one run and was not recomputed independently.
- No wall-clock timing; the operation count is a count, not a speed measurement.
- Novelty of the question was not searched (quick depth).

## Unrun
- A rerun on another machine (label fresh reproduced): `cd <toolkit> && python3 -m prt heavy -- <package>/environment/.venv/bin/python <package>/scripts/run_extension.py --out results/rerun-2` on a second machine with the same lockfile. Tolerance from PROTOCOL.md: medians within 0.02 decades and interval bounds within 0.05.
- The other mapping of the rotation range (the angle between q0 and qn in [1, 89] degrees). No runner exists; it needs AMENDMENT-1.md and a new run directory.
- Fixes suggested by the result: periodic re-anchoring and split float32 constants (IDEAS.md candidates 2 and 3). Not written.
- An independent recomputation of the Spearman check. It needs a runner change that saves Mc in float32 and float64, under an amendment.
- A wall-clock timing study of 9 + 9 against 27 + 17 operations. No script exists.
