# Unslop review

Method: the signs list and checklist of unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), applied to our own QA screenshots. Direction from UI-SPEC.md: an animator's exposure sheet on a light table, one carmine key pencil, the decade strip as the one bright element and the timing chart as the signature.

## Screenshots looked at (3 of the 3 allowed)
1. qa/screenshots/desktop-home.png from QA run 2 (that report is in qa/history/), 1,440 px wide.
2. qa/screenshots/tablet-text-200.png from QA run 3, viewed as qa/review/tablet-text-200-tiled.png (the capture is 768 by 9,795 px, cut into 5 columns).
3. qa/screenshots/phone-text-250.png from QA run 3, viewed as qa/review/phone-text-250-tiled.png (390 by 18,888 px, cut into 11 columns).

## Signs found and what changed
- Hyphenated body text on desktop ("ro-tation", "up-dates", "multiplica-tions"), from the starter's `hyphens: auto`. Hyphenation now applies only below 48rem, where enlarged text needs it.
- Crowded chart labels: the median and interval label sat 18 units above the control row's label. The control row, band, axis and tick labels moved down 12 units (viewBox 640 by 244).
- The masthead source line and the footer wrapped at the 68ch paragraph measure on a 1,440 px screen. Both now use the full width.
- The playback state read "not playing" in lower case next to sentence-case buttons. It now reads "Not playing", "Playing", "Paused" or "Done, all pairs shown".
- Phone at 250% text (QA runs 1 and 2): the page was 447 px wide against a 390 px viewport (a grid column sized to the chart in run 1, a long word in the 80 px h1 in run 2), and the h1 and the sheet's h2 were narrower than 4 times their font size, which QA flags as a squeezed column. On phones the headings now grow with text size up to a viewport-based cap (h1 `max(1.25rem, min(2rem, 10vw))`) and the side padding is 4vw.
- Phone at 250% text (QA run 3): the page was 18,888 px tall, so the full-page capture repeated the top of the page after 16,384 px. The figure caption, mode line, comparison and verdict lines, intro and paper paragraph were tightened, the export note moved into "About this application", and phone line height is 1.5. The page is now 15,895 px and the capture shows it once, top to bottom.
- The loaded status line stayed in the page as a 1 px visually hidden element with 20 characters, which QA flagged as a squeezed column. It now says "Loaded".
- Kept on purpose: at 200% and 250% text the decade strip, the timing chart and the error table scroll sideways inside named regions, because their text grows with the reader's text size.

## Checklist
- Direction written, and the strip, timing chart and sheet follow it: yes.
- Spacing on the 4 px scale (rem steps of 4, 8, 12, 16, 24, 32, 40, 48, 64 px at 100% text), equal things equal: yes.
- One tinted neutral ramp, three text roles, one accent at 5.24 to 1 or better: yes (palette.json, 24 of 24 pairs pass).
- No hue gradients, gradient text, glows, colored shadows or blobs: none found.
- No emoji; no icon set used (the disclosure marks are the text characters + and minus): yes.
- Type: Athelas and Avenir, weights 400 and 500, no uppercase tracked labels, no italic, no negative tracking: yes.
- No exclamation marks, no trailing periods on labels and buttons, no greeting, no unverified claims: yes; every claim sentence is copied from claims.json by id.
- Numbers in one format: errors as 5.1E-06, decades to 2 places (4 for the control), tabular figures: yes.
- Radii: controls 8 px, card 16 px (12 on phones): yes.
- Table rows: header, arm C row as a surface step, focus ring on every control: yes.
- First screen composed: question, what the paper showed, our finding with 50 of 50 and the control, and the sheet with one example pair and one primary action: yes.
- Motion: one user-started, finite playback that pauses on hidden tabs and is hidden under reduced motion; no looping or bouncy motion: yes.
- Template check: the nouns (key frames, VQS, timing chart, float64 constants) and the timing chart would not fit another study.

## Result
Final QA (run 6): 42 of 42 checks pass, including both enlarged-text checks, the export checker and Lighthouse localhost lab runs (performance 100, accessibility 100, CLS 0 for mobile and desktop). Earlier reports are in qa/history/. Not verified: a spoken screen-reader session and a usability study with people.
