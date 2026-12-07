# tests

- test_ivqs.py (8 tests): the float64 incremental path matches the standard path, the step quaternion reaches the end key, the standard path reproduces both keys, the short arc is taken without a sign flip, the float32 arm stays in float32, the operation counts, write-once outputs and detection of a changed sealed file.
- test_runner.py (5 tests): the runner's preflight passes on an intact seal and refuses a changed protocol, a missing seal or existing results, and the cohort rule is fixed.

Run from the package root: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests`. Expected: 13 passed. Both files are sealed in results/freeze.json.
