# validate

Written separately from the producer code: nothing here imports src/ or scripts/.

- validate_extension.py: recomputes the sealed run's results from the saved .npy outputs, PROTOCOL.md and the paper's sigma_d, and plants 8 corruptions that it must reject. `environment/.venv/bin/python -B validate/validate_extension.py --out "$(mktemp -d)/validation.json"` prints `"decision": "H1 supported"` with an empty failed list. The saved record is results/extension-validation.json (50 of 50 checks).
- compare_rerun.py: compares a rerun folder with results/extension. `python3 -B validate/compare_rerun.py results/extension results/rerun-1 "$(mktemp -d)/rerun.json"` prints `"matched": true`. The saved record is results/rerun.json. It uses only the Python standard library.

Both refuse to overwrite an existing output file.
