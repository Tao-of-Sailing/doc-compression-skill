# Validation Baseline

> Validation record for the standalone public handoff package of
> `doc-compression` (v0.2.0 + positional front-matter skip & image-URL source
> validation).

## 1. Locally Verified Items

- **Date**: 2026-12-25
- **Environment**: macOS (Darwin arm64), Python 3.13.17 (standard library only,
  `PYTHONDONTWRITEBYTECODE=1`)

| Check | Exact Command | Result | Scope Covered |
| :--- | :--- | :---: | :--- |
| Portable self-verification suite | `python3 scripts/verify.py` | **PASS** (`exit 0`, 11 required files + 7/7 synthetic functional controls) | Required files, relative links, `SKILL.md` YAML frontmatter & `core_max_lines` (`225/225`), zero local absolute paths / privacy strings / junk files, and 7 synthetic positive & negative controls across `.md` and stdlib `.docx` (`--profile` positional skip, surgical `PASS`, `PRIORITY_INVERSION`, `TARGET_RANGE_MISS`, `REWRITE_DRIFT`, `BUZZWORD_INFLATION`, `DEFENSIVE_CONCENTRATION`, orphaned numeric bibliography `[2]`, and mutated Markdown image URL). |
| Local-path & privacy grep audit | Hand-off hygiene regex scan over package root (OS home prefixes, local skill-folder prefixes, personal email/chat markers) | **PASS** (`0` hits) | Confirms zero personal paths, emails, handles, or private workspace strings inside the package. |
| System junk audit | `find . -name ".DS_Store"` and `__pycache__` scan | **PASS** (`0` hits) | Confirms zero OS metadata or Python bytecode residues. |

## 2. Historical Methodology Verification (External Private Corpus — Not Bundled)

Prior to public packaging, the v0.2.0 methodology and telemetry guards were
stress-tested end-to-end across blind subagent A/B evaluations on a long Chinese
engineering technical proposal (~90k chars) with human-edited gold and naive-AI
baseline controls (original private files excluded from this package):

- Naive global abstractive compression was deterministically rejected (`exit 1`)
  for priority inversion, rewrite drift, buzzword inflation, telegraphic
  overload, and empirical evidence loss.
- Blind v0.1.0 execution exposed defensive-writing concentration (prose
  defensive hedges rose +111%); adding the Tier-1 vs. Tier-2 qualifier split and
  `DEFENSIVE_CONCENTRATION` guard in v0.2.0 reduced explicit disclaimer blocks
  from 5 to 0 and prose defensive hedge density by 62% under identical blind
  inputs while improving alignment with human-edited selections.

## 3. Not Yet Verified on Real Target Environments

- **Windows PowerShell execution** (`py -3 scripts\verify.py` and UTF-8 console
  encoding with CJK `.docx` filenames on Windows 10/11).
- **Linux CI runner execution** (GitHub Actions Ubuntu runner matrix across
  Python 3.8–3.13).
- **Non-English/English mixed `.docx` files with complex Word track-changes or
  embedded OLE/EMF objects** (current stdlib parser inspects `word/document.xml`
  paragraphs, tables, and `w:drawing`/`w:pict` counts).
- **Cross-agent live routing evaluation** alongside arbitrary third-party
  installed skills in Claude Code / Codex / Cursor / Antigravity fresh profiles.
