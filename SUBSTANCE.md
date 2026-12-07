# Substance

## What an expert learns
In our float32 reimplementation of the incremental VQS method, the drift comes from rounding the per-pair constants once, not from per-step rounding of the vertices: float64 constants cut the median drift by 1.05 decades (95% interval 0.90 to 1.17, 50 of 50 pairs lower), while a float64 vertex state ties the float32 baseline (-0.0009 decades, interval -0.0043 to 0.0043).

## Strongest objection
The finding depends on our setup, not the author's. There is no released code, the vertex distribution is our choice, and with vertices in [-1, 1] float64 constants cut the drift by only 0.48 to 0.55 decades, which misses the 0.70-decade target (3 of 3 step counts mixed). The mechanism check (Spearman 0.83 in the primary box) falls to -0.09 in that box and was not recomputed independently. So the claim that the constants carry the drift holds for large vertex coordinates on one CPU, and its size for vertices near the origin is unexplained.

## Auditor verdict
Accept. 16 of 16 claims trace to their evidence pointers and render verbatim on the site. The primary result and its control rest on a separately implemented validation (50 of 50 checks, 8 of 8 planted corruptions rejected) and a clean rerun (54 of 54 arrays byte for byte). The verdict covers vertices in [-999, 999] on one CPU with one numpy version: the [-1, 1] box is mixed at 3 of 3 step counts, 400 and 1,600 steps are inconclusive, and the Spearman mechanism check is actual local execution only, as the objection above says.
