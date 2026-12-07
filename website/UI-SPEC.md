# UI spec: float32 drift in incremental VQS interpolation

Written before the page code. The site starter supplies loading, Retry, storage-safe preferences, finite playback, exports with provenance, the projection check and the 404 page; everything below is this study's own design.

## Audience and job
- Readers: the paper's author, graphics and game-engine programmers, and admissions readers with a computer science background. Most arrive from a link, read the first screen and leave.
- Job of the page: say what the 2007 paper set out to do and what its float32 test showed, then say what our sealed extension found about where the drift comes from, with the denominator (50 key-frame pairs) and the control. The second job is the application: open one measured key-frame pair, read its four errors, compare it with the cohort and export a report that a bundled checker accepts.
- Sensitive finding: the baseline maximum error above the paper's bound is not on the first screen. It sits in the reproduction section under a heading that names the development seed and the vertex box, framed as a difference in setup.

## Direction (five lines)
- Product: a study page about where float32 drift comes from when key frames are interpolated with the paper's incremental VQS update, with a viewer for the 50 measured pairs.
- Character: exact, patient, draughtsman-like.
- World: an animator's exposure sheet on a light table. White sheet stock with pale printed rules, graphite lettering, one red key pencil.
- Moments: the decade strip (the one measured chart: 50 per-pair ratios on a log axis) and the timing chart of the selected pair.
- Signature: the timing chart. Key 0 and key 1 circled in red pencil at the two ends, in-between ticks spaced by the step count. It appears once, on the selected pair, and nowhere else.

## Type pairing
- Headings: Athelas (macOS system face), weight 400, fallback Iowan Old Style, Georgia, serif. Sizes from a 1.25 scale: 40, 32, 25, 20 px at 100% text.
- Text, labels and controls: Avenir (Book 400, Medium 500), fallback Avenir Next, Segoe UI, Helvetica Neue, sans-serif. Body 17 px, line height 1.6, measure capped at 68ch.
- Figures: Avenir with tabular numerals; scientific values set as 5.1E-06, matching claims.json.
- No weights above 500, no uppercase tracked labels, no italic emphasis.

## Palette and contrast
Computed with `python3 -m prt contrast website/palette.json` (WCAG 2 ratios; text needs 4.5, ui 3.0).

| Role | Light | Dark | Ratio light / dark |
|---|---|---|---|
| Sheet (page) | #f5f6f3 | #16191b | |
| Card | #ffffff | #1d2124 | |
| Text | #1f2326 | #e6e9e6 | 14.59 / 14.43 on sheet |
| Secondary text | #454c51 | #bcc3bf | 8.05 / 9.84 on sheet |
| Muted text | #5c6469 | #9ba39f | 5.56 / 6.84 on sheet |
| Key pencil (accent) | #cc1133 | #f2737f | 5.24 / 6.34 on sheet |
| Button text on accent | #ffffff | #16191b | 5.68 / 6.34 |
| Chart dots, axis, control borders | #6f777c | #8d9591 | 4.56 / 5.28 on card |
| Printed sheet rules (decorative) | #c3ccc6 | #3a4144 | not text, not a control |

The accent marks only the selected pair, the key-frame circles and the primary button. Registry accent claimed with `prt registry-claim` before building.

## Spacing
4 px grid: 4, 8, 12, 16, 24, 32, 48, 64. Card padding 24 (16 on phones), gap inside a group 8 to 12, between groups 32, between sections 48. Controls at least 44 px tall.

## Layout archetype
Exposure sheet split. Desktop: left column (5 of 12) holds the question, what the paper showed, what we found with its denominator and the control, and one text link to the method. Right column (7 of 12) is the sheet: condition picker, pair picker, the decade strip, the selected pair's timing chart and error ledger, and the export button. Below the split, disclosures in reading order: about the application, the paper and its method, what we reproduced, our extension by setting, checks on the run, methods and limits, evidence, sources and licenses. Tablet and phone stack the two columns in reading order.

## Signature visualisation
The research object is a key-frame pair interpolated in n incremental steps. The timing chart draws it as an animator would: a horizontal bar from key 0 to key 1 with one tick per in-between (thinned to every 4th at 400 steps and every 16th at 1,600, with the thinning stated), and the selected pair's measured drift for float32 and for float64 constants written at key 1. It is drawn from data, not decoration: the tick count is the run's step count.

The measured chart is the decade strip: for the chosen condition, one dot per pair at log10(e_C / e_A) on a decade axis, the control's log10(e_B / e_A) dots on a second row, a zero line, the sealed target line and the median with its interval. One accent: the selected pair.

## Control states
- Segmented radio groups (vertex box, step count): idle hairline, hover surface step, checked fill in graphite with white text, focus ring 3 px graphite (light) or off-white (dark), disabled not used.
- Pair select and previous/next buttons: same ring; previous is disabled on pair 1 and next on pair 50.
- Primary button (export): accent fill, white text; hover darkens one step; pressed scales to 0.98.
- Loading: status line with aria-busy. Error: plain sentence and a Retry button.

## Motion
One user-started playback: "Flip through the pairs" steps the selection through all 50 pairs once at 600 ms each, then stops. Pause and resume with the same button; it pauses when the tab is hidden. Under reduced motion the button is hidden and the pair list is the way through. Hover and press transitions on color and transform only, 120 ms ease-out. No entrance animation.

## Copy tone
Plain and specific, sentence case, no periods on labels or buttons, every number with its denominator or condition. Claim sentences are copied from claims.json by id at runtime; template text uses only numbers that appear in claims.json display values or website/claims-allow.txt. The application is labelled as a replay of saved outputs.

## References used
1. Unslop, Damir Sokolovsky, CC BY 4.0, commit 620163e (SKILL.md passes and the checklist): one bright element (the decade strip) with quiet chrome, one accent per chart, sentence case labels, weights 400 and 500 only.
2. Unslop references/signs.md: the audit list for the screenshot review in UNSLOP_REVIEW.md (no gradient, glow, pill counts, uppercase eyebrows or mini bars on stat lines).
3. The /ui skill's design-lead method and color rule: a world-derived token plan with one signature, critiqued against the defaults; this ruled out a cream page with a high-contrast serif and a terracotta accent, so the sheet is a cool off-white and the accent is a carmine key pencil.
4. The paper's own Section 5 setup (200 random pairs, 200 vectors, 100 steps, float32): the step count drives the timing chart ticks, and the paper's error bounds are quoted only where our reproduction is reported.
