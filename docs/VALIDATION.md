# Validation Baseline & Release Verification

> Validation record for [`Tao-of-Sailing/doc-compression-skill`](https://github.com/Tao-of-Sailing/doc-compression-skill) (`v0.2.0`), strictly separating historical pre-release baselines, local public-release checks, automated cross-platform CI runs, and still-unverified boundaries.

---

## 1. Historical Handoff Baseline (Pre-Packaging Package `v0.2.0`)

- **Date**: 2026-12-25
- **Environment**: macOS (Darwin arm64), Python 3.13.17 (standard library only, `PYTHONDONTWRITEBYTECODE=1`)

| Check | Exact Command | Result | Scope Covered |
| :--- | :--- | :---: | :--- |
| Portable self-verification suite | `python3 scripts/verify.py` | **PASS** (`exit 0`, 11 required files + 7/7 synthetic functional controls) | Required files, relative links, `SKILL.md` YAML frontmatter & `core_max_lines` (`225/225`), zero local absolute paths / privacy strings / junk files, and 7 synthetic positive & negative controls across `.md` and stdlib `.docx` (`--profile` positional skip, surgical `PASS`, `PRIORITY_INVERSION`, `TARGET_RANGE_MISS`, `REWRITE_DRIFT`, `BUZZWORD_INFLATION`, `DEFENSIVE_CONCENTRATION`, orphaned numeric bibliography `[2]`, and mutated Markdown image URL). |
| Local-path & privacy grep audit | Regex hygiene scan over handoff root | **PASS** (`0` hits) | Confirmed zero personal paths, emails, handles, or private workspace strings inside the handoff package. |
| System junk audit | `find . -name ".DS_Store"` and `__pycache__` scan | **PASS** (`0` hits) | Confirmed zero OS metadata or Python bytecode residues. |

---

## 2. Historical Methodology Verification (External Private Corpus — Not Bundled)

Prior to public packaging, the `v0.2.0` methodology and telemetry guards were stress-tested end-to-end across blind subagent A/B evaluations on a long Chinese engineering technical proposal (~90k chars) with human-edited gold and naive-AI baseline controls (original private files excluded from this repository):

- Naive global abstractive compression was deterministically rejected (`exit 1`) for priority inversion, rewrite drift, buzzword inflation, telegraphic overload, and empirical evidence loss.
- Blind `v0.1.0` execution exposed defensive-writing concentration (prose defensive hedges rose +111%); adding the Tier-1 vs. Tier-2 qualifier split and `DEFENSIVE_CONCENTRATION` guard in `v0.2.0` reduced explicit disclaimer blocks from 5 to 0 and prose defensive hedge density by 62% under identical blind inputs while improving alignment with human-edited selections.

---

## 3. Public Release Packaging, Audits & Cross-Platform CI (`v0.2.0`)

- **Date**: 2026-12-25
- **Public Repository**: [`Tao-of-Sailing/doc-compression-skill`](https://github.com/Tao-of-Sailing/doc-compression-skill) (`MIT`)
- **Core Preservation Diff**: Confirmed via `diff -u` against the clean handoff package that `scripts/compare_compression.py` engine/guard logic, `scripts/verify.py` T1–T7 synthetic controls, and `references/*.md` core methodology stayed unchanged apart from naming (`doc-compression-skill`), MIT attribution header lines, escaping `35%%-45%%` in `compare_compression.py`'s `argparse` `--help` string (caught during `.skill` round-trip verification), expanded `REQUIRED_FILES` / bilingual README link / `--help` smoke checks in `verify.py`, and explicit `PYTHONUTF8=1` subprocess encoding for Windows compatibility.

### 3.1 Local Audits & Clean-Room Check (Apple Silicon macOS / Python 3.13.17)

| Check | Exact Command | Result | Notes |
| :--- | :--- | :---: | :--- |
| Portable verification suite | `PYTHONDONTWRITEBYTECODE=1 python3 scripts/verify.py` | **PASS** | `17` required files (including `LICENSE`, `README.zh-CN.md`, `CONTRIBUTING.md`, bilingual hero visuals, and social preview), relative links across 4 Markdown docs, `SKILL.md` `core_max_lines` (`226/226`, slack `0`), zero privacy/path leaks, and `7/7` synthetic functional controls (`T1`–`T7`). |
| Repo release auditor | `python3 audit_repo.py .` | **PASS** | `18` files scanned (`10` Markdown), `0` warnings, `0` errors (UTF-8 without BOM, valid relative links, zero leaked home paths). |
| Anti-AI-slop & privacy scan | Regex scan across `README.md`, `README.zh-CN.md`, `CONTRIBUTING.md`, `THIRD_PARTY_NOTICES.md`, `ASSET_PROVENANCE.md`, `docs/VALIDATION.md` | **PASS** (`0` hits) | Zero forbidden clichés, zero emoji headers, zero internal handoff filenames or personal paths. |
| Skill bundle validator | `python3 validate-skill-bundle.py <staged-runtime-skill-dir>` | **PASS** | Runtime `.skill` tree (`SKILL.md` + `references/` + `scripts/compare_compression.py` + `LICENSE` + `THIRD_PARTY_NOTICES.md`): `core 226 / ceiling 226 / slack 0`, `0` errors. |
| Clean-room execution | Copy repo without `.git` into `/tmp/...` and run `python3 scripts/verify.py` | **PASS** | Self-contained offline execution confirmed outside originating workspace. |

### 3.2 GitHub Actions Cross-Platform CI Results

| CI Run | Runner OS | Python Versions Passed | Result & Notes |
| :--- | :--- | :--- | :--- |
| [Run `#51773355875`](https://github.com/Tao-of-Sailing/doc-compression-skill/actions/runs/51773355875) (`d3a84f7`) | `windows-latest` | `3.9`, `3.11`, `3.13` | **PASS (3/3)** on GitHub Windows runners (`14s–57s`). |
| [Run `#51773355875`](https://github.com/Tao-of-Sailing/doc-compression-skill/actions/runs/51773355875) (`d3a84f7`) | `ubuntu-latest` (Ubuntu 26.04) | `3.11`, `3.13` | **PASS (2/2)** (`6s–8s`); `3.9` failed runner setup because Ubuntu 26.04 no longer distributes EOL Python `3.9`. |
| [Run `#51773355875`](https://github.com/Tao-of-Sailing/doc-compression-skill/actions/runs/51773355875) (`d3a84f7`) | `macos-latest` (arm64) | `3.9` | **PASS** (`24s`); remaining queued macOS jobs were cancelled to move directly to the updated Python `3.11–3.13` workflow. |
| [Run `#51773957694`](https://github.com/Tao-of-Sailing/doc-compression-skill/actions/runs/51773957694) (`aeca082`) | `ubuntu-latest` (Ubuntu 26.04) | `3.11`, `3.12`, `3.13` | **PASS (3/3)** running `python scripts/verify.py`. |
| [Run `#51773957694`](https://github.com/Tao-of-Sailing/doc-compression-skill/actions/runs/51773957694) (`aeca082`) | `windows-latest` | `3.11`, `3.12`, `3.13` | **PASS (3/3)** running `python scripts/verify.py`. |

### 3.3 Live Banner, Release & Web Checks

- Cross-repo `2560×720` light and dark banners hosted in `Tao-of-Sailing/Tao-of-Sailing/assets/banners/banner-doc-compression-skill-{light,dark}.png` verified returning **HTTP `200`**.
- Release `v0.2.0` ASCII-safe offline packages (`doc-compression-skill-v0.2.0.skill`, `doc-compression-skill-v0.2.0.zip`, and matching `.sha256` manifests) are built cleanly without `.git`, `.DS_Store`, or `__pycache__` and verified via round-trip `gh release download` + `shasum -a 256 -c` + clean-directory unpack & `python3 scripts/verify.py`.

---

## 4. Not Yet Verified on Real Target Environments

- **Interactive physical Windows 10/11 PowerShell sessions** with localized CJK `.docx` filenames and legacy non-UTF-8 console codepages outside GitHub Actions Windows runners.
- **Python `3.8` and `3.10` runner matrices** (syntax stays Python 3.8+ standard-library compatible; `3.9` passed on macOS and Windows CI, while `3.11`–`3.13` passed across Ubuntu and Windows CI).
- **Complex `.docx` edge cases** containing Word track-changes (`w:ins` / `w:del`), nested comments, or embedded OLE/EMF objects (current stdlib parser inspects `word/document.xml` paragraphs, tables, and `w:drawing`/`w:pict` counts and does not OCR text inside raster images).
- **Live cross-agent side-by-side routing stress tests** alongside arbitrary third-party installed skills in fresh Claude Code, Codex, Cursor, Gemini CLI, OpenCode, and ChatGPT Web profiles.
