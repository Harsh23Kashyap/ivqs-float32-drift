# Feasibility

Checked 2026-12-02 on the laptop that will run the study (Apple silicon, macOS, CPU only).

## Tools
- Python: uv-managed CPython 3.13.14
- uv 0.11.31 (Homebrew)
- numpy 2.5.5 and pytest 9.2.0, pinned in environment/pyproject.toml and locked in environment/uv.lock (sha256 6d310d9475e7f165f5525c2a65fb924cf4209db3047b68aaa3bd7b673dd0e8f8)

## Install commands used
```
cd environment
uv lock --python 3.13
uv sync --python 3.13 --frozen
```
Both wheels came from the shared uv cache; the sync took under 1 s.

## Inputs
- Paper: GameOn-Asia 2007 PDF, sha256 44a6e560f1cb85055f148a167035742422385b11f70aaaba0f04c8551502b223 (kept in private/, not redistributed).
- Code: none released; src/ivqs.py is our reimplementation of E.1-1, E.2-1 and E.3-1 to E.3-5.
- Data: none downloaded. Key frames and vertices come from seeded numpy generators (development seed 101, evaluation seed 20261202).

## Preflight
- Tests: 13 of 13 pass (`environment/.venv/bin/python -m pytest -q tests`), including float64 incremental against float64 standard path below 1e-11 relative error over 50 steps, and the runner's refusal to start on a broken seal or existing results.
- Baseline: 0.94 s for 200 pairs x 200 vertices x 100 steps in two vertex boxes (receipt in results/baseline-dev/).
- Discriminating-power check: 1.58 s at 100 and 400 steps (receipt in results/).
- Extension estimate: under a minute of CPU, and 7.7 MB of .npy outputs computed from the array sizes (6 box and step-count combinations of 1.28 MB each). The extension has not run.
- Disk: environment/.venv takes 35 MB; manifests and archives leave it out.
