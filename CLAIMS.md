# Claims

Every sentence and number meant for the site or the email, with its evidence label and pointers. Numbers in [] are display values.

## C1
With the per-pair constants computed in float64 and the vertex state kept in float32, the median of log10(e_C / e_A) over 50 key-frame pairs at 100 steps was -1.05 decades (95% interval -1.17 to -0.90).
- Label: separately implemented local validation
- Evidence: results/extension/summary.json#/results/box999-n100/log10_C_over_A/median; results/extension/summary.json#/results/box999-n100/log10_C_over_A/ci95; results/extension-validation.json#/checks/4; results/rerun.json#/primary_within_tolerance
- Display values: 50, 100, -1.05, -1.17, -0.90

## C2
The float64 constants gave lower drift in 50 of 50 pairs.
- Label: separately implemented local validation
- Evidence: results/extension/summary.json#/results/box999-n100/pairs_C_below_A; results/extension-validation.json#/checks/6
- Display values: 64, 50, 50

## C3
The control kept the constants in float32 and moved only the vertex state to float64: the median of log10(e_B / e_A) was -0.0009 decades (95% interval -0.0043 to 0.0043), a tie within the margin of plus or minus 0.10.
- Label: separately implemented local validation
- Evidence: results/extension/summary.json#/results/box999-n100/log10_B_over_A/median; results/extension/summary.json#/results/box999-n100/log10_B_over_A/ci95; results/extension-validation.json#/checks/5
- Display values: 32, 64, -0.0009, -0.0043, 0.0043, 0.10

## C4
By the decision rule sealed before the run, the result supports H1: rounding the constants Mc, V0 and Vc once per pair in float32 carries the drift, and rounding the vertices at every step adds almost none of it.
- Label: separately implemented local validation
- Evidence: results/extension-run.json#/primary/decision_by_protocol_rule; results/extension-validation.json#/checks/49; results/freeze.json
- Display values: 1, 32

## C5
Median per-pair error at 100 steps was 5.1E-06 in the paper's float32 setting, 5.0E-06 with a float64 vertex state, 4.0E-07 with float64 constants and 7.2E-15 with everything in float64.
- Label: separately implemented local validation
- Evidence: results/extension/summary.json#/results/box999-n100/median_endpoint; results/extension-validation.json#/checks/7
- Display values: 100, 5.1E-06, 5.0E-06, 4.0E-07, 7.2E-15, 32, 64

## C6
With everything in float64, the median error sat 3.8E+08 to 7.2E+08 times below the float32 setting in 6 of 6 conditions, above the 1E+06 floor that guards against a wrong reimplementation.
- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks/8; results/extension-validation.json#/checks/14; results/extension-validation.json#/checks/20; results/extension-validation.json#/checks/29; results/extension-validation.json#/checks/35; results/extension-validation.json#/checks/41
- Display values: 64, 3.8E+08, 7.2E+08, 32, 6, 6, 1E+06

## C7
A separately written validator recomputed the results from the saved outputs: 50 of 50 checks passed and 8 of 8 planted corruptions were rejected.
- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed; results/extension-validation.json#/checks; results/extension-validation.json#/corruption_tests
- Display values: 50, 50, 8, 8

## C8
A clean rerun reproduced 54 of 54 output arrays byte for byte and 481 of 481 summary fields exactly.
- Label: clean rerun
- Evidence: results/rerun.json#/npy_identical; results/rerun.json#/summary_fields_equal; results/rerun.json#/matched
- Display values: 54, 54, 481, 481

## C9
At 400 and 1,600 steps the medians were -1.04 and -1.03 decades, but the intervals were wider than the 0.15-decade precision floor, so both results are inconclusive.
- Label: separately implemented local validation
- Evidence: results/extension/summary.json#/results/box999-n400/log10_C_over_A; results/extension/summary.json#/results/box999-n1600/log10_C_over_A; results/extension-validation.json#/checks/10; results/extension-validation.json#/checks/16
- Display values: 400, 1,600, -1.04, -1.03, 0.15

## C10
With vertices in [-1, 1] instead of [-999, 999], float64 constants lowered the median drift by only 0.48 to 0.55 decades, short of the 0.70 target, so these 3 secondary results are mixed.
- Label: separately implemented local validation
- Evidence: results/extension/summary.json#/results/box1-n100/log10_C_over_A; results/extension/summary.json#/results/box1-n400/log10_C_over_A; results/extension/summary.json#/results/box1-n1600/log10_C_over_A; results/extension-validation.json#/checks/25; results/extension-validation.json#/checks/31; results/extension-validation.json#/checks/37
- Display values: -1, 1, -999, 999, 64, 0.48, 0.55, 0.70, 3

## C11
The float32 error grew with a median log-log slope of 0.95 (95% interval 0.85 to 1.01) from 100 to 1,600 steps, close to linear growth in the step count and away from the 0.5 expected if per-step rounding dominated.
- Label: separately implemented local validation
- Evidence: results/extension/summary.json#/results/box999-growth_slope_A/100-1600; results/extension-validation.json#/checks/24
- Display values: 32, 0.95, 0.85, 1.01, 100, 1,600, 0.5

## C12
Across the 50 pairs, the scale-defect predictor correlated with the float64-state arm's error at Spearman 0.83 with vertices in [-999, 999] and -0.09 with vertices in [-1, 1].
- Label: actual local execution
- Evidence: results/extension/summary.json#/results/box999-n100/spearman_scale_defect_vs_B; results/extension/summary.json#/results/box1-n100/spearman_scale_defect_vs_B; results/extension-validation.json#/not_checked
- Display values: 50, 64, 0.83, -999, 999, -0.09, -1, 1

## C13
On a development seed at the paper's size (200 pairs, 200 vertices, 100 steps), the average distance error at step 100 was 5.1E-06, below the 1.0E-05 bound the paper reports.
- Label: actual local execution
- Evidence: results/baseline-dev/box999.json#/curves/100/mean_sd; BASELINE_FIDELITY.md
- Display values: 200, 200, 100, 100, 5.1E-06, 1.0E-05

## C14
The maximum distance error at step 100 was 2.0E-04 with vertices in [-999, 999], above the paper's 1.0E-04 bound, and 6.5E-05 with vertices in [-1, 1]; the paper does not state its vertex distribution, and the largest errors come from a few vertices that land near the origin.
- Label: actual local execution
- Evidence: results/baseline-dev/box999.json#/curves/100/max_sd; results/baseline-dev/box1.json#/curves/100/max_sd; BASELINE_FIDELITY.md
- Display values: 100, 2.0E-04, -999, 999, 1.0E-04, 6.5E-05, -1, 1

## C15
One incremental step costs 9 multiplications and 9 additions per vertex, against 27 and 17 for the direct transform as we wrote it; the paper counts 28 multiplications.
- Label: actual local execution
- Evidence: results/baseline-dev/box999.json#/tolerance/T4_ops; BASELINE_FIDELITY.md
- Display values: 9, 9, 27, 17, 28

## C16
The sealed run took 3.25 s on one laptop CPU.
- Label: actual local execution
- Evidence: results/extension-run.json#/seconds; results/receipt-extension.json.gz
- Display values: 3.25
