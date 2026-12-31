# Float32 drift in incremental VQS interpolation

[Open the interactive study](https://harsh23kashyap.github.io/ivqs-float32-drift/)

An independent study of "VQS Transformation with an Incremental Approach" (Xin Li, GameOn-Asia 2007); not affiliated with or endorsed by its authors.

## What this is
The paper writes a key-frame transform as a VQS (translation v, unit quaternion q, uniform scale s) and replaces the per-frame transform with an incremental update per vertex, r(k+1) = Mc r(k) + V(k), at 9 multiplications and 9 additions per step. It reports the float32 drift of that update over 100 steps. No code was released, so everything here is our own: a numpy reimplementation of E.1-1 and E.3-1 to E.3-5, a reproduction of the Section 5 drift test, one sealed extension experiment, a separately written validator, a clean rerun and a static web page that shows the measured pairs.

## Question
Does the drift of the incremental path come from rounding the per-pair constants Mc, V0 and Vc once, or from rounding each vertex at every step?

## Finding
Setting: 50 key-frame pairs, 200 vertices per pair, 100 steps, vertices uniform in [-999, 999], evaluation seed 20261202. The error of a pair is the median over its 200 vertices of the paper's relative distance error sigma_d, measured against a float64 standard path (Lerp, Slerp, exponential scale).

- Constants in float64 with the vertex state in float32 (arm C), against everything in float32 (arm A, the paper's setting): the median of log10(e_C / e_A) is -1.05 decades, 95% bootstrap interval -1.17 to -0.90. e_C is below e_A in 50 of 50 pairs.
- Control, constants in float32 with the vertex state in float64 (arm B): the median of log10(e_B / e_A) is -0.0009 decades, interval -0.0043 to 0.0043, a tie within the sealed margin of plus or minus 0.10.
- By the decision rule sealed before the run, H1 is supported: rounding the constants once in float32 carries the drift, and rounding the vertices at every step adds almost none of it.
- Main limit: with vertices in [-1, 1], float64 constants lowered the median drift by only 0.48 to 0.55 decades at 100, 400 and 1,600 steps, short of the 0.70 target, so those 3 secondary results are mixed. At 400 and 1,600 steps in the [-999, 999] box the intervals are wider than the 0.15-decade floor, so those 2 results are inconclusive.

## What was reproduced, extended and built
- Reproduced, on development seed 101 at the paper's size (200 pairs, 200 vertices, 100 steps): the average distance error at step 100 is 5.1E-06, below the paper's 1.0E-05. The maximum is 2.0E-04 with vertices in [-999, 999], above the paper's 1.0E-04, and 6.5E-05 with vertices in [-1, 1]. The paper does not state its vertex distribution, and the largest errors come from a few vertices that land near the origin. One incremental step costs 9 multiplications and 9 additions per vertex, against 27 and 17 for E.1-1 as we wrote it; the paper counts 28 multiplications.
- Extended and measured: a 2 x 2 precision factorial (constants in float32 or float64, crossed with the vertex state in float32 or float64) over 2 vertex boxes and 3 step counts (100, 400, 1,600), sealed in PROTOCOL.md before the run. With everything in float64 (arm D) the median error is 3.8E+08 to 7.2E+08 times below arm A in 6 of 6 conditions, a floor that would expose a wrong reimplementation. Details are in FINDINGS.md and CLAIMS.md.
- The application in website/: pick a vertex box, a step count and one of the 50 pairs. The page shows the 50 per-pair values of log10(e_C / e_A) with the control row, a timing chart of the selected pair from key frame 0 to key frame 1, the four arms' errors for that pair, and an export of the pair report. website/tools/check_export.py checks an exported report against the saved outputs.

## Run it
Needs uv 0.11 or later (it fetches CPython 3.13 if missing), Python 3 for the checks, and Node.js with npm for the site. No GPU, no network during runs and no credentials. Commands run from the repository root.

```
cd environment && uv sync --python 3.13 --frozen && cd ..
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
environment/.venv/bin/python -B validate/validate_extension.py --out "$(mktemp -d)/validation.json"
python3 -B validate/compare_rerun.py results/extension results/rerun-1 "$(mktemp -d)/rerun.json"
```

Expected: 13 tests pass; the validator prints `"decision": "H1 supported"` with no failed checks; the rerun comparison prints `"matched": true`.

Rerun the sealed experiment into a new folder:

```
environment/.venv/bin/python -B scripts/run_extension.py --out results/rerun-2
python3 -B validate/compare_rerun.py results/extension results/rerun-2 results/rerun-2.json
```

The runner writes every output to results/rerun-2 and then exits with status 1 and FileExistsError at its last step, because results/extension-run.json holds the first run's record and is never overwritten. On a different CPU the arrays may differ in the last float32 bit; PROTOCOL.md sets the tolerance for that case (medians within 0.02 decades, interval bounds within 0.05).

Build, check and preview the site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`npm run build` first writes public/data.json from the validated results, then builds dist/. `npm run check` compares every projected field with claims.json and results/ and prints `projection check PASS`. `npm run preview` serves dist/ on 127.0.0.1. Set `SITE_BASE` to the path a host serves the site under before building; the default is `./`. To check the saved export: `python3 -B website/tools/check_export.py qa/exports/vqs-drift-pair-5-box999-n100.json`.

## Evidence labels
- actual local execution: the baseline, the power check, the sealed run (3.25 s, exit 0) and the Spearman mechanism check.
- locally frozen: PROTOCOL.md, the runner, the code, the tests and the lockfiles, sealed by sha256 in results/freeze.json before the run.
- separately implemented local validation: validate/validate_extension.py, written without importing src/ or scripts/, passes 50 of 50 checks and rejects 8 of 8 planted corruptions.
- clean rerun: 54 of 54 .npy files byte-identical and 481 of 481 summary fields equal on the same laptop.
- locally QA checked: the site, at 3 viewports with text zoom, axe and Lighthouse lab runs (qa/).
- awaiting deployment: the hosted site. Not yet done: a fresh reproduced rerun on a second machine.

## Limits
- One laptop CPU (Apple silicon, CPython 3.13.14, numpy 2.5.5). GPU float32 and fused multiply-add were not tested.
- Synthetic key frames and vertices within the paper's ranges. The vertex distribution, the mapping of the 1 to 89 degree rotation range and the pooling over pairs are our choices, and the result holds for our reimplementation, not for the author's code.
- The hypothesis was written after a development-seed run and before the evaluation seed was drawn.
- The Spearman mechanism check (0.83 with vertices in [-999, 999], -0.09 in [-1, 1]) rests on one run and was not recomputed independently.
- No wall-clock timing: the operation count is a count, not a speed measurement.
- The novelty of the question was not searched.

## Licenses and credits
- Our code, documents and generated outputs: MIT (LICENSE).
- The paper is not redistributed; see SOURCES.md and DATA_AND_LICENSES.md. Dependencies and tools: THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.
