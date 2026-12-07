# scripts

Runners, each started from the package root with the locked environment, for example `environment/.venv/bin/python -B scripts/run_extension.py`.

- run_baseline.py: the paper's Section 5 float32 drift test at its size (200 pairs, 200 vertices, 100 steps) on development seed 101. Writes results/baseline-dev/.
- power_check.py: checks on development seed 101 that the factorial can tell the mechanisms apart at a given cohort size. Writes results/power-check-dev.json.
- run_extension.py: the sealed runner for the evaluation cohort in PROTOCOL.md. It checks the seal first, writes results/extension/ (or the folder given with `--out`) and then results/extension-run.json.

Every runner refuses to overwrite an output that exists. A rerun into a new folder ends with FileExistsError on results/extension-run.json after all its outputs are written, by design.
