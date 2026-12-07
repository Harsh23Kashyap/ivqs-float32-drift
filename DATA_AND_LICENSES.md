# Data and licenses

## Data
- No dataset was downloaded. Every input comes from a seeded generator inside the scripts: key-frame pairs with translations in [-999, 999], rotations of 1 to 89 degrees and scales in [0.1, 10], the ranges of the paper's Section 5, and vertices uniform in [-999, 999] or in [-1, 1]. The vertex distribution and the mapping of the rotation range are our choices, because the paper gives neither.
- Seeds: 101 for development (results/baseline-dev/ and results/power-check-dev.json) and 20261202 for the sealed evaluation (results/extension/).
- Generated outputs in this repository: results/ (.npy arrays, JSON summaries, run and validation records), website/public/data.json (the projection of the validated results) and qa/ (QA reports, screenshots of the page and an exported pair report).

## The paper
- "VQS Transformation with an Incremental Approach", Xin Li, GameOn-Asia 2007 (EUROSIS), https://www.eurosis.org/cms/files/conf/gameon-asia/gameon-asia2007/R-SESSION/G1.pdf
- No license is stated. The PDF is not redistributed here. Our files cite it by equation and section number and report the numbers it states.

## Metadata
- OpenAlex work and institution records (CC0), used to find the paper and check its access status.

## Licenses
- Our code, documents and generated outputs: MIT (LICENSE).
- Python dependencies, pinned in environment/uv.lock: numpy 2.5.5 (BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0, as its package metadata states) and pytest 9.2.0 (MIT). Neither is copied into the repository.
- Site build tools and design credit: THIRD_PARTY_NOTICES.md.
