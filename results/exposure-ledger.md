# Exposure ledger

Every look at generated data in this stage, before and after the seal. The evaluation seed (20261202) has not been drawn, run or inspected.

| When (2026-12-02) | Seed | Size | What was computed | Who looked |
|---|---|---|---|---|
| unit tests | 7 | 8 pairs x 16 vertices (2000 pairs for the short-arc test) | float64 equivalence, end keys, dtype and counting checks | test assertions only |
| baseline | 101 (development) | 200 pairs x 200 vertices x 100 steps, two vertex boxes | the paper's Section 5 errors, results/baseline-dev/ | this stage |
| baseline follow-up | 101 (development) | same as the baseline, step 100 only | transformed length and absolute error of the vertices with the five largest relative errors (quoted in BASELINE_FIDELITY.md) | this stage |
| discriminating-power check | 101 (development) | 200 pairs x 200 vertices at 100 and 400 steps, primary box | 2 x 2 factorial endpoints, bootstrap widths at 25, 50, 100 and 200 pairs, scale-defect Spearman, results/power-check-dev.json | this stage |
| runner smoke test, after the seal | 101 (development) | 5 pairs x 20 vertices at 100, 400 and 1,600 steps, both boxes | the sealed scripts/run_extension.py end to end with seed, cohort size and bootstrap count patched in memory, writing to a scratch folder under private/ that was deleted afterwards; it exited 0 and wrote 55 outputs; the printed growth slopes were 0.68, 1.13 and 1.02 on this miniature | this stage |
| extension run (Experimenter stage), 07:49:58 to 07:50:01 +0530 | 20261202 (evaluation) | 50 pairs x 200 vertices at 100, 400 and 1,600 steps, both boxes | the sealed scripts/run_extension.py, unchanged, run once; results/extension/ (54 .npy files, summary.json, progress.jsonl) with receipt results/receipt-extension.json.gz | the Experimenter stage read summary.json only |
| independent validation (Validator stage), 07:55 +0530 | 20261202 (evaluation) | the saved outputs of the sealed run, both boxes, all step counts | validate/validate_extension.py read the 54 .npy files and summary.json, recomputed sigma_d and every reported statistic except the scale-defect Spearman; results/extension-validation.json | validator only; no producer code imported |
| clean rerun (Rerunner stage), 07:56:21 to 07:56:25 +0530 | 20261202 (evaluation) | 50 pairs x 200 vertices at 100, 400 and 1,600 steps, both boxes | the sealed scripts/run_extension.py, unchanged, with --out results/rerun-1, bytecode and caches off; receipt results/receipt-rerun-1.json.gz; compared by validate/compare_rerun.py into results/rerun.json | the outputs were compared to the sealed run, not used to change anything |

Note: the hypothesis in PROTOCOL.md was written after the development-seed factorial, which already showed the predicted pattern (B/A about 1, C/A about 0.11). The evaluation seed is the confirmatory test.

Note: scripts/power_check.py was edited once after its run, only to drop a "ref" key that src/factorial.py started returning; the run's receipt holds the sha256 of both files as they were at run time, and results/power-check-dev.json was not rewritten.

Note (Experimenter stage): the sentence under the title was true at the seal. The evaluation seed was drawn once, by the sealed runner at 07:49:58 +0530, and no other code has read the evaluation outputs yet.
