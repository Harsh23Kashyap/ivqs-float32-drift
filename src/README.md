# src

Our numpy reimplementation of the paper's equations (no code was released).

- ivqs.py: the VQS transform (E.1-1), the standard path with Lerp, Slerp and exponential scale (E.2-1) and the incremental path (E.3-1 to E.3-5).
- factorial.py: the 2 x 2 precision factorial, with the constants Mc, V0 and Vc in float32 or float64 crossed with the per-vertex state in float32 or float64.
- guard.py: write-once outputs and the check of the protocol seal in results/freeze.json.

These files are sealed by sha256 in results/freeze.json; editing one breaks the seal and stops scripts/run_extension.py. The tests are in tests/.
