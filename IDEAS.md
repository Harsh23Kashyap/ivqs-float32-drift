# Extension ideas

## Candidates
1. Precision factorial (chosen). Cross the precision of the per-pair constants (Mc, V0, Vc) with the precision of the per-vertex state (float32 or float64 each) and measure drift against a float64 standard path. This tells which of the two the paper's drift comes from. Cost: seconds of CPU.
2. Periodic re-anchoring. Recompute the vertex with the full transform E.1-1 every K steps and measure drift against cost per step. The result is close to certain in advance (error bounded by the K-step drift), so it informs less than candidate 1.
3. Split constants. Store Mc as a float32 high part plus a float32 residual, which doubles the per-step multiplications (18 instead of 9), and test whether it removes the constant share of the drift. Worth running only if candidate 1 assigns the drift to the constants.
4. Growth law. Run the paper's test at 100, 400 and 1,600 steps and fit the slope of log error against log step count: near 1 for a coherent error, near 0.5 for a random walk. Folded into candidate 1 as a secondary measure.

## Novelty check
Not searched (quick depth). The closest paper met in the reading is the author's own "iSlerp: An Incremental Approach to Slerp" (Journal of Graphics Tools 12(3):1 to 6, 2007, https://doi.org/10.1080/2151237x.2007.10129245), known here only from its bibliographic record because the full text is closed. The read paper's Section 5 measures total drift in float32 only and does not separate its sources.

## Chosen hypothesis
H1: in the paper's float32 setting, the drift comes mainly from rounding the per-pair constants Mc, V0 and Vc to float32 once, which the recurrence then compounds, and not from rounding each vertex at each step. Mechanism: a float32 Mc is a slightly wrong map applied k times. Its scale error d compounds as (1 + d)^k, about 1 + kd, so drift grows linearly in k, while independent per-step rounding grows about as the square root of k.

Outcomes that can be told apart (arms: A float32 constants and state, as in the paper; B float32 constants, float64 state; C float64 constants, float32 state):
- H1: B ties A (within a factor of 1.26), C keeps at most a fifth of A's drift, and the growth slope lies between 0.8 and 1.2.
- H2 (state rounding dominates): C ties A, B keeps at most a fifth of A's drift, and the slope lies near 0.5.
- Mixed: anything else, reported as such.

This hypothesis was written after the factorial ran on the development seed (exposure ledger in results/); the evaluation seed is the test.
