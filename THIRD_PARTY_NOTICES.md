# Third-party notices

## Unslop (design review checklist)
- Source: unslop by Damir Sokolovsky (@heydamir), https://heydamir.design/unslop, commit 620163e.
- License: Creative Commons Attribution 4.0 International (CC BY 4.0).
- Used for: the visual direction method and the slop-sign audit behind website/UI-SPEC.md and website/UNSLOP_REVIEW.md. No Unslop text, code or images are copied into the site; the review applies its checklist to our own screenshots.

## Vite (site build tool)
- Source: https://vitejs.dev, npm package vite 7.3.8 (devDependency, pinned in website/package-lock.json).
- License: MIT.
- Used for: building website/dist. The built JavaScript includes Vite's small module-preload helper, which carries the same MIT license.

## TypeScript (type checker)
- Source: https://www.typescriptlang.org, npm package typescript (devDependency, pinned in website/package-lock.json).
- License: Apache License 2.0.
- Used for: type-checking website/src. No TypeScript code ships in the site.

## The paper
- "VQS Transformation with an Incremental Approach", Xin Li, GameOn-Asia 2007 proceedings (EUROSIS). No license is stated; the PDF is not redistributed in this package. The reimplementation in src/ is our own code written from the paper's equations.

## numpy and pytest (Python environment)
- Source: https://numpy.org and https://pytest.org, pinned in environment/uv.lock as numpy 2.5.5 and pytest 9.2.0.
- Licenses, from their package metadata: numpy BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0; pytest MIT.
- Used for: the reimplementation, the runners, the validator and the tests. Installed by uv; no code from either is copied here.

## QA tools (not shipped)
- playwright 1.65.1 (Apache-2.0), @axe-core/playwright 4.14.1 (MPL-2.0) and lighthouse 13.6.0 (Apache-2.0), from npm.
- Used for: the screenshots, accessibility reports and lab performance reports in qa/. None of their code is in the site or in this repository.
