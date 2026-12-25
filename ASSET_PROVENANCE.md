# Asset Provenance

This repository bundles **no third-party stock images, external media clips, proprietary research corpora, or binary dependencies**.

| Asset / Path | Included in Repo | Provenance & Rights Status |
| :--- | :---: | :--- |
| Core Skill spec & docs (`SKILL.md`, `references/*.md`, `README.md`, `README.zh-CN.md`, `CONTRIBUTING.md`, `docs/VALIDATION.md`) | Yes | 100% original text authored for `doc-compression-skill`. All illustrative examples use synthetic multi-domain scenarios (clinical cohort study and distributed storage failover). Licensed under [MIT](LICENSE). |
| Python CLI & verification scripts (`scripts/compare_compression.py`, `scripts/verify.py`) | Yes | 100% original Python 3 standard-library code; zero external PyPI packages. Licensed under [MIT](LICENSE). |
| Functional self-test fixtures inside `scripts/verify.py` | Yes (generated in temp dirs at runtime) | 100% synthetic Markdown and programmatic minimal `.docx` archives built in memory for reproducible T1–T7 positive and negative controls. |
| Bilingual hero comparison visuals (`docs/assets/hero-doc-compression.png`, `docs/assets/hero-doc-compression.zh-CN.png`, `2880×1760`) | Yes | 100% original HTML/CSS editorial renders generated from actual `scripts/compare_compression.py` synthetic control outputs (`T2a` and `T3–T7`), paired with **航道 Tao.S** `B1` watercolor mist backdrop (`All Rights Reserved`). Rendered open-source fonts attributed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) (SIL OFL 1.1). |
| Social preview graphic (`docs/assets/social-preview-doc-compression-skill.png`, `1280×640`) | Yes | 100% original HTML/CSS render showcasing verified `T2a` telemetry output and **航道 Tao.S** brand styling (`All Rights Reserved`). Rendered fonts attributed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). |
| Project banners (`banner-doc-compression-skill-{light,dark}.png`, `2560×720`) & footer marks (`L1`, `Tao.S + Z1`) | Hosted in `Tao-of-Sailing/Tao-of-Sailing` | Original **航道 Tao.S** brand assets (`All Rights Reserved`), referenced across sibling repos via raw GitHub URLs. Rendered fonts attributed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). |
| Proprietary documents, private research data, or real user drafts | No | Deliberately excluded prior to public packaging. |
