# Environment

Needs uv (0.11 or later) and nothing else; uv fetches CPython 3.13 if it is missing.

```
cd environment
uv sync --python 3.13 --frozen
.venv/bin/python -m pytest -q ../tests
```

The lockfile pins numpy 2.5.5 and pytest 9.2.0. No GPU, no network access during runs, no credentials.

Run order, from the package root:
1. `environment/.venv/bin/python scripts/run_baseline.py` (development seed; already run, refuses to overwrite)
2. `environment/.venv/bin/python scripts/power_check.py` (development seed; already run, refuses to overwrite)
3. `environment/.venv/bin/python scripts/run_extension.py` (evaluation seed; checks the seal in results/freeze.json first)

On this laptop, wrap each run in the toolkit's heavy-job lock: `cd <toolkit> && python3 -m prt heavy -- <package>/environment/.venv/bin/python <package>/scripts/<runner>.py`.
