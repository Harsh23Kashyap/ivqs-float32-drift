# Gap analysis: VQS Transformation with an Incremental Approach (Xin Li, GameOn-Asia 2007)

## Demonstrated
- Algebra: with a constant step between two VQS key frames, Lerp of the translation, Slerp of the rotation and exponential interpolation of the scale reduce to one constant 3x3 matrix Mc and an offset that grows by a constant Vc (E.3-1 to E.3-5). Each vertex then costs 9 multiplications and 9 additions per step, against 28 and 17 for the full transform E.1-1.
- Accuracy: one float32 test (Section 5) with 200 random key-frame pairs, 200 random vertices and 100 steps. The text reports an average relative distance error below 1.0E-05 and every maximum below 1.0E-04, and says the error grows with the step count. Figures 5-1 and 5-2 plot the per-step maxima.
- Assumptions stated by the paper: constant interval between key frames, key frames given in world coordinates (no hierarchy), and double storage for vertices. Not stated: seed, vertex distribution, how the rotation range maps to the two key frames, compiler and hardware.

## Reproducible here
- All of it, by reimplementation: no code was released, the test data are synthetic, and the full test takes about one second in numpy.
- The baseline on a development seed is within the tolerance set before the run (BASELINE_FIDELITY.md): average distance error 5.1E-06 at step 100, growth with step count (Spearman 0.81), and 18 against 44 operations by our count.
- One reported bound depends on a choice the paper leaves open: with vertices in [-999, 999] our pooled maximum distance error reaches 2.0E-04, twice the paper's 1.0E-04 bound; with vertices in [-1, 1] it stays at 6.5E-05.

## Weakness
- The error result is one run at one step count, with no seed and no double-precision comparison, although Section 5 says double precision "should" reduce the error.
- The paper measures total drift only. It does not say which float32 rounding causes it: the one-time rounding of Mc, V0 and Vc for each key-frame pair, or the rounding of every vertex at every step. A developer who wants less drift cannot tell from the paper which of the two to store in double precision.
- Section 5 calls the method "immune to numerical instability" while its own plots show error that grows with every step; how fast it grows over longer intervals (for example 1,600 steps) is not tested.
- The pooled maximum is dominated by the few vertices that land near the origin (BASELINE_FIDELITY.md), so it says little about typical drift.
- The operation count leaves out the one-time setup of Mc, V0 and Vc for each key-frame pair.

## Prior work
- The paper builds on Shoemake 1985 (Slerp), Eberly 2002 (quaternion algebra) and Robinett and Holloway 1994, and on the author's 2006 Game Developer article.
- The author's "iSlerp: An Incremental Approach to Slerp" (Journal of Graphics Tools 12(3), 2007) applies the incremental idea to Slerp. Its full text is closed access and was not read, so we do not know whether it separates round-off sources.
- Later work on the drift of incremental VQS or incremental Slerp: not searched (quick depth).

## Outcomes
- Useful: the precision factorial assigns the drift mainly to the constants or mainly to the per-step state, with a confidence interval clear of both decision thresholds, and the growth slope over 100 to 1,600 steps is measured.
- Tie (mixed): both sources carry comparable shares (C/A between 0.2 and 0.5), so both would need double precision.
- Failure: the confidence interval is wider than the precision floor, or the all-float64 arm is not at least a million times below the float32 arm, which would point to an implementation error.
