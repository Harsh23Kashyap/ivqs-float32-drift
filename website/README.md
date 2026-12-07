# website

A static page built with Vite from the validated results only.

- build/project_data.py: writes public/data.json from the .npy outputs and summary records, after checking that the validation passed and that its input hashes still match. Standard library only.
- build/check_projection.py: compares every field of dist/data.json with claims.json and results/ (`npm run check`).
- tools/check_export.py: checks a pair report exported from the page against data.json and the .npy outputs: `python3 -B website/tools/check_export.py qa/exports/vqs-drift-pair-5-box999-n100.json`, run from the package root.
- src/: the page code (TypeScript). index.html and 404.html are the two pages.
- UI-SPEC.md and UNSLOP_REVIEW.md: the design notes and the design review.
- claims-allow.txt: structural numbers in the page text that are not results (2007 and 4.0).

Commands, from this folder: `npm ci`, then `npm run build` (writes dist/), `npm run check` (prints `projection check PASS`) and `npm run preview` (serves dist/ on 127.0.0.1). `SITE_BASE` sets the base path at build time; the default is `./`. The page keeps the reader's choices in local storage under the key `ivqs-drift-sheet`.
