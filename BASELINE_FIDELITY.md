# Baseline fidelity: the float32 drift test of Section 5

The Reported, Ours and Tolerance sections were written on 2026-12-02 before the baseline ran. The Verdict was added after the run.

## Reported
Source: Section 5 text and Figures 5-1 and 5-2 (page 4) of "VQS Transformation with an Incremental Approach" (Xin Li, GameOn-Asia 2007). Test: 200 random VQS key-frame pairs (translations in [-999, 999], rotations in [1, 89] degrees, scales in [0.1, 10]), 200 random vertices, 100 fixed steps, single-precision floats. The incremental result is compared with the standard result (Lerp, Slerp, exponential scale, then E.1-1), both in float32.
- R1, text: average relative distance error below 0.001 percent (1.0E-05) with 100 steps.
- R2, text: every maximum component error and maximum distance error below 0.01 percent (1.0E-04).
- R3, text: the maximum cumulative error increases with the number of steps.
- R4, Figure 5-1, read from the page image (approximate): maximum x error about 9.5E-05 at the last point (step 100); y and z about 7.5E-05.
- R5, Figure 5-2, read from the page image (approximate): maximum distance error about 1.0E-04 at step 100; average below about 1.0E-05.
- R6, Sections 1 and 3: 28 multiplications and 17 additions per vertex for E.1-1, against 9 and 9 per incremental step, so less than half.

## Ours
- Code: our numpy reimplementation of E.1-1, E.2-1 and E.3-1 to E.3-5 (src/ivqs.py). No code was released, so this checks our reimplementation against the paper's reported numbers, not a replay of released outputs.
- Data: a development seed (101) only. The evaluation seed of the extension is not drawn or used here.
- Size: the paper's own size, 200 pairs x 200 vertices x 100 steps. The maximum statistics depend on how many vertex pairs they range over, so a smaller slice would bias R2, R4 and R5 downward.
- Choices the paper leaves open (READ_COVERAGE.json open_questions), fixed here:
  - Vertices: components uniform in [-999, 999], the same box as the translations. Sensitivity row: components uniform in [-1, 1].
  - Rotations: each key frame gets its own random unit axis and an angle uniform in [1, 89] degrees. With both angles under 90 degrees, q0.qn is positive, so Slerp takes the short arc without a sign flip.
  - Scales and translations: uniform in their ranges. Key frames are stored as float32 values.
  - Aggregation: the per-step maximum and average are taken over all 200 x 200 vertex pairs, pooling the key-frame pairs.
  - Angle: alpha = atan2(sin alpha, cos alpha) with sin alpha taken as the norm of the vector part of qn q0^-1. The paper does not say how it computes alpha.
- Hardware and software: Apple silicon laptop, CPU only, numpy 2.5.5 on CPython 3.13.14 (environment/uv.lock). The paper names no compiler, hardware or seed.
- Also reported (no decision weight): the same errors measured against a float64 standard path, so the float32 standard path's own rounding can be seen apart from the drift.

## Tolerance
Stated before the run. The paper's numbers are bounds and plot readings, and three test choices are ours, so agreement is judged at order of magnitude:
- T1 (R1, R5): average distance error at step 100 at most 1.0E-04 (ten times the paper's bound).
- T2 (R2, R4, R5): maximum distance error at step 100 between 1.0E-05 and 1.0E-03 (a factor of ten either side of the 1.0E-04 reading), and each maximum component error at step 100 in the same band.
- T3 (R3): Spearman correlation between step index (1 to 100) and the per-step maximum distance error at least 0.8, and the step-100 maximum above the step-10 maximum.
- T4 (R6): our per-vertex incremental count (multiplications plus additions) below half of our count for E.1-1.
- Within tolerance means T1 to T4 all hold for the primary vertex box. Any miss gets a written discrepancy decision below before the protocol is sealed.

## Verdict
Within tolerance (T1 to T4 hold for the primary vertex box). Label: actual local execution, development seed 101 only. Run: scripts/run_baseline.py through prt heavy, 0.94 s, receipt results/baseline-dev/receipt-run_baseline.json.gz, outputs results/baseline-dev/box999.json and box1.json.

Primary box (vertices in [-999, 999]), incremental float32 against standard float32, pooled over 200 x 200 vertex pairs:
- T1: average distance error at step 100 is 5.1E-06. It also meets the paper's own bound (below 1.0E-05).
- T2: at step 100 the maximum distance error is 2.0E-04, and the maximum x, y and z errors are 1.0E-04, 8.0E-05 and 1.7E-04. All sit inside the 1.0E-05 to 1.0E-03 band.
- T3: Spearman correlation between step and maximum distance error 0.81 (100 steps); the step-100 maximum (2.0E-04) is 24 times the step-10 maximum (8.4E-06).
- T4: 9 multiplications and 9 additions per incremental step against 27 and 17 for E.1-1 as we wrote it (18 of 44 operations, 0.41). The paper counts 28 multiplications; we count 27 and did not find the extra one.

Discrepancy kept on record: the paper's text bound R2 (every maximum below 1.0E-04) does not hold in our run. The maximum distance error is above 1.0E-04 at 17 of 101 steps and reaches 2.0E-04 at step 100, and the z component reaches 1.9E-04. The pooled maximum is set by a few vertices whose transformed position lies close to the origin, where dividing by |r| inflates the relative error. Checked at step 100: the five largest relative errors belong to vertices with |r| between 68 and 198, against a median |r| of 4,430 over all 40,000, and their absolute errors (0.008 to 0.014) are below the median absolute error (0.016). The pooled maximum therefore depends on the vertex distribution, which the paper does not give. Decision: R2 is not a target of the extension. The extension's endpoint is a per-pair median, which these few vertices do not move.

Sensitivity box (vertices in [-1, 1]), no decision weight: average 6.7E-06 and maximum 6.5E-05 at step 100, maximum below 1.0E-04 at all 101 steps, Spearman 0.90. Under this choice R2 holds.

Against a float64 standard path, the float32 standard path's own error at step 100 is 8.4E-08 on average and 2.5E-06 at most (primary box), so almost all of the measured error is incremental drift.
