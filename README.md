<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/banners/banner-doc-compression-skill-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/banners/banner-doc-compression-skill-light.png" />
    <img alt="doc-compression-skill · 航道 Tao.S" src="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/banners/banner-doc-compression-skill-light.png" width="100%" />
  </picture>
</p>

# doc-compression-skill

**Compress long technical reports, proposals, and research drafts without losing semantic bounds, empirical evidence, or reading rhythm.**

A multi-agent **Agent Skill** paired with a zero-dependency **Python 3 CLI telemetry validator** (`scripts/compare_compression.py`) for `.md`, `.txt`, and `.docx` files. Enforces Plan-Before-Cut `S/A/B/C` section budgets, surgical block pruning with verbatim core retention, Tier-1 vs. Tier-2 qualifier separation, objective telemetry checks, and a context-isolated reverse-diff audit.

[![航道 Tao.S](https://img.shields.io/badge/%E8%88%AA%E9%81%93-Tao.S-C88A3B?style=flat-square&labelColor=1D2F38)](https://github.com/Tao-of-Sailing)
[![License: MIT](https://img.shields.io/badge/License-MIT-586B72?style=flat-square&labelColor=1D2F38)](LICENSE)
[![Agent Skills Spec](https://img.shields.io/badge/Agent_Skills-SKILL.md-5C95A8?style=flat-square&labelColor=1D2F38)](https://agentskills.io/)
[![Version](https://img.shields.io/badge/version-0.2.0-586B72?style=flat-square&labelColor=1D2F38)](https://github.com/Tao-of-Sailing/doc-compression-skill/releases/tag/v0.2.0)
[![Python Stdlib](https://img.shields.io/badge/CLI-Python_3.8+_stdlib-5C95A8?style=flat-square&labelColor=1D2F38)](#quickstart-install-cli-telemetry--first-run)

**English** | [简体中文](README.zh-CN.md)

---

![Side-by-side comparison showing single-pass AI compression failures caught by compare_compression.py versus clean surgical pruning with doc-compression-skill](docs/assets/hero-doc-compression.png)

*100% synthetic control illustration using actual `scripts/compare_compression.py` measurements from the bundled positive and negative controls (`T2a` and `T3–T7` inside [scripts/verify.py](scripts/verify.py)). Reproduce locally with `python3 scripts/verify.py`.*

---

## Why Single-Pass LLM Compression Breaks Long Technical Docs

Asking an LLM to *"shorten this 30-page report to 40%"* in one pass commonly fails along five measurable axes:

1. **Priority inversion**: core technical chapters get crushed into thin bullets while peripheral live-demo runbooks or appendices stay nearly intact.
2. **Global abstractive rewriting**: clear original reasoning gets paraphrased from memory, erasing author cadence, empirical texture, and nuanced causality.
3. **Overgeneralization vs. defensive concentration**: naive cuts either strip claim-defining operating limits (Tier 1) or halve substantive prose while keeping 100% of self-protective disclaimer boxes (Tier 2), turning a tight briefing into a wall of caveats.
4. **Telegraphic overload & evidence loss**: multi-paragraph explanations collapse into semicolon-stuffed jargon chains while primary figures and specification tables vanish.
5. **Post-pruning structural breakage**: figure and table numbering drifts out of sequence, Markdown image URLs get accidentally edited during renumbering, and pruned paragraphs leave orphaned bibliography entries behind.

---

## How It Works

```mermaid
flowchart TD
    A["Receive long draft (.md / .txt / .docx)"] --> B["Step 0: Intake Gate (Hard Stop)"]
    B -->|"Missing reader, target, or mode"| B1["Pause: ask missing items in one numbered list"]
    B1 --> B
    B -->|"Confirmed"| C["Step 1: Run compare_compression.py --profile & draft S/A/B/C Blueprint (Hard Stop)"]
    C -->|"Awaiting sign-off"| C1["User reviews section budgets, cross-modal dedup & semantic anchors"]
    C1 --> D["Step 2: Surgical Pruning (load anti-distortion-and-style.md)"]
    D --> D1["Cut whole low-value blocks -> keep core prose verbatim -> keep Tier-1 bounds, prune Tier-2 disclaimers"]
    D1 --> E["Step 3: Quantitative Telemetry Gate (compare_compression.py)"]
    E -->|"Exit 1 (red flags)"| D
    E -->|"Exit 0 (clean)"| F{"Audit Tier?"}
    F -->|"Standard / Deep"| G["Step 4: Fresh context-isolated adversarial reverse-diff audit"]
    F -->|"Fast"| H["Self-audit checklist (Self-Audited, Pending Independent Diff Audit)"]
    G -->|"Blocking defect (max 2 rounds)"| D
    G -->|"0 blocking defects"| I["Step 5: Deliver <name>.compressed.<ext> + dashboard + recoverable cut ledger"]
    H --> I
```

### Three Compression Modes

| Mode | Primary Consumer | Core Mechanism | Best Use Cases |
| :--- | :--- | :--- | :--- |
| **`1) Surgical Pruning`** *(Default)* | Human domain readers (engineers, researchers, reviewers, peers) | Cut whole low-value sections, redundant blocks, and duplicate prose/table carriers; keep surviving core paragraphs verbatim or lightly trimmed | Trimming a 40-page proposal to 15 pages or shortening a report by 30%–65% while keeping voice and evidence intact |
| **`2) Structured Schema Brief`** | Executives scanning decisions, or downstream agents needing compact state | Distill into fixed slots (`Core Thesis`, `Validity Bounds`, `Primary Evidence`, `Limitations/Risks`, `Open Questions`) without generalizing beyond the source | One-page decision briefs, meeting prep sheets, structured handoff records |
| **`3) Reversible Layered Index`** | Readers or agents navigating huge dossiers who must recover exact details | Build a compact hierarchical map with verbatim anchor quotes and exact source section/file/table pointers | Multi-document archives, large spec corpora, long reference manuals |

### Division of Labor with Sister Skill [`standalone-doc-skill`](https://github.com/Tao-of-Sailing/standalone-doc-skill)

| Focus Area | Generic *"Shorten This"* Prompt | [`standalone-doc-skill`](https://github.com/Tao-of-Sailing/standalone-doc-skill) | `doc-compression-skill` |
| :--- | :--- | :--- | :--- |
| Primary objective | Ad-hoc length reduction | Remove multi-turn chat pollution so readers with zero chat history can act on the draft | Reduce length and reallocate section weight without semantic drift or evidence loss |
| Section budget & cross-modal dedup | Uniform paraphrasing | Preserves full document length and scope | Enforces `S/A/B/C` priority tiers and prose/table/figure deduplication before editing |
| Qualifier & defensive-prose control | Often strips real bounds or pads caveats | Optional expression polish + genre-aware boundary guard | Separates **Tier-1 claim-defining bounds** (keep inline once) from **Tier-2 defensive meta-disclaimers** (prune) |
| Objective quantitative checks | Subjective eyeball review | Optional `.docx` OOXML layout audit (`Q5 = 2`) | Pure-stdlib `compare_compression.py` checks 8 structural, verbatim, defensive, and link/ref guards |
| Independent verification | Same-session self-check | Fresh zero-history blind reader for standalone comprehension | Fresh context-isolated adversarial reverse-diff auditor comparing `[source, compressed]` |

**When a draft needs both length reduction and chat decontamination:** run **`doc-compression-skill` first** to lock section budgets and cut redundant blocks, then pass the compressed draft to [`standalone-doc-skill`](https://github.com/Tao-of-Sailing/standalone-doc-skill) for chat-residue cleanup or optional formatted `.docx` export.

---

## What It Is & What You Provide

`doc-compression-skill` combines a modular Agent Skill ([SKILL.md](SKILL.md) + three on-demand guides under [references/](references/compression-modes-and-budgets.md)) with a pure-stdlib Python 3 CLI profiler and validator ([scripts/compare_compression.py](scripts/compare_compression.py)) plus a standalone verification suite ([scripts/verify.py](scripts/verify.py)).

| You Provide | What `doc-compression-skill` Produces |
| :--- | :--- |
| An existing long draft (`.md`, `.txt`, or `.docx`) | A non-destructive compressed file (`<name>.compressed.<ext>`, or `<name>.compressed.md` when no editable source exists for rendered files) |
| Intake choices (target reader & stance, length/ratio or briefing time, mode, keeps/cuts, audit tier) | A Step 1 **Compression Blueprint** for sign-off before any prose edit begins |
| Approval of the `S/A/B/C` blueprint | Verified `compare_compression.py` telemetry output, an isolated reverse-diff audit verdict, a before/after quantitative dashboard, and a recoverable cut ledger outside the body |

**Honest Scope & Scientific Boundaries:**
- **Zero external PyPI dependencies & fully offline:** both Python scripts run on the Python 3.8+ standard library (`zipfile` + `xml.etree.ElementTree` for `.docx`) with zero network calls. Standard AI client/LLM usage still applies when running the Agent Skill.
- **Structural telemetry is an objective signal, never semantic proof:** shingle overlap, buzzword density, and prose defensive-hedge density detect recurring structural failure shapes automatically; **Step 4's context-isolated reverse-diff audit remains mandatory** for nuanced factual verification.
- **No raster image OCR:** `.docx` parsing inspects `word/document.xml` paragraphs, tables, and `w:drawing`/`w:pict` counts; it does not OCR legacy captions baked inside PNG/JPEG images (when figures are removed, the script and Step 4 prompt remind you to inspect surviving graphics).
- **Author-year bilingual citations:** numeric `[1]`/`[2]` reference lists are hard-checked for orphan closure, whereas bilingual transliterated author-year entries emit advisory notes to avoid false positives.
- **Not a from-scratch drafter:** operates strictly on existing drafts and preserves source files intact unless explicitly asked to overwrite.

---

## Quickstart (Install, CLI Telemetry & First Run)

All peer coding agents (**Antigravity**, **Codex**, **Claude Code**, **Cursor**, **Gemini CLI**, **OpenCode**) share the same `SKILL.md` protocol and natural-language entry; discovery path and isolated subagent support depend on the host.

### 1. Install as an Agent Skill

#### Option A — Skills CLI (`npx skills`, Project-Level)
Requires Node.js for the `skills` CLI tool:

```bash
# Install into the current project (.agents/skills/doc-compression-skill/)
npx skills add Tao-of-Sailing/doc-compression-skill --skill doc-compression-skill

# Update / remove
npx skills update doc-compression-skill -p
npx skills remove doc-compression-skill
```

#### Option B — Git Clone (Zero Node.js Needed)

**macOS / Linux (Bash / Zsh):**
```bash
# Project-level install (Antigravity / Codex / OpenCode / Agent Skills spec)
mkdir -p .agents/skills
git clone https://github.com/Tao-of-Sailing/doc-compression-skill.git .agents/skills/doc-compression-skill

# Or Claude Code user-level install
mkdir -p ~/.claude/skills
git clone https://github.com/Tao-of-Sailing/doc-compression-skill.git ~/.claude/skills/doc-compression-skill
```

**Windows (PowerShell):**
```powershell
# Project-level install
New-Item -ItemType Directory -Force -Path ".agents\skills" | Out-Null
git clone https://github.com/Tao-of-Sailing/doc-compression-skill.git ".agents\skills\doc-compression-skill"

# Or Claude Code user-level install
New-Item -ItemType Directory -Force -Path "$HOME\.claude\skills" | Out-Null
git clone https://github.com/Tao-of-Sailing/doc-compression-skill.git "$HOME\.claude\skills\doc-compression-skill"
```

#### Option C — GitHub Release Offline Packages
Download from [Release `v0.2.0`](https://github.com/Tao-of-Sailing/doc-compression-skill/releases/tag/v0.2.0):
- `doc-compression-skill-v0.2.0.skill` — compact runtime skill bundle (`SKILL.md`, `references/`, `scripts/compare_compression.py`, `LICENSE`, `THIRD_PARTY_NOTICES.md`) for direct host import or unzipping into `.agents/skills/` / `~/.claude/skills/`.
- `doc-compression-skill-v0.2.0.zip` — complete portable repository archive including `scripts/verify.py` and full documentation.
- Verify integrity with the matching `.sha256` manifest (`shasum -a 256 -c ...` on macOS/Linux or `Get-FileHash` on PowerShell).

#### Option D — Web Chat UIs (ChatGPT / Claude Web)
- `SKILL.md` is **`13,064` characters**, which exceeds OpenAI's **8,000-character** instructions cap for ChatGPT Projects and Custom GPTs. Upload [SKILL.md](SKILL.md) and the three files under `references/` as **Knowledge / Project files** instead of pasting the full text into Instructions, and add one short directive: *"Follow the attached `SKILL.md`, starting with Step 0."*
- When the web environment cannot execute local Python scripts or spawn isolated subagents, run `scripts/compare_compression.py` locally and paste the Step 4 adversarial prompt from [references/audit-and-integrity-check.md](references/audit-and-integrity-check.md) into a fresh blank chat.

### 2. Run Local Self-Verification & CLI Telemetry

**macOS / Linux (Bash / Zsh):**
```bash
# 1. Run portable self-verification suite (17 file/hygiene checks + 7 synthetic controls)
python3 scripts/verify.py

# 2. Profile a source document before drafting a Step 1 Compression Blueprint
python3 scripts/compare_compression.py --profile path/to/report.md

# 3. Validate a compressed deliverable against its source (exit 0 = PASS, 1 = FAIL)
python3 scripts/compare_compression.py path/to/report.md path/to/report.compressed.md \
  --mode surgical --tiers S,S,B,A,C --target-range 0.35-0.45
```

**Windows (PowerShell):**
```powershell
# 1. Run portable self-verification suite
py -3 scripts\verify.py

# 2. Profile a source document
py -3 scripts\compare_compression.py --profile path\to\report.docx

# 3. Validate a compressed deliverable against its source
py -3 scripts\compare_compression.py path\to\report.docx path\to\report.compressed.docx `
  --mode surgical --tiers S,S,B,A,C --target-range 0.35-0.45
```

### 3. Natural-Language Entry (Inside Any Compatible Coding Agent)

```text
Use doc-compression-skill on path/to/report.md.
Target reader & stance: Senior systems engineers; collaborative peer technical review.
Compression target: ~40% of pure body length (~12,000 words).
Mode: 1) Surgical Pruning.
Keep: Section 1–2 empirical plots and fault-injection tables. Cut: Section 5 live-demo click script.
Audit tier: Standard.
```

Omit any of the intake parameters and **Step 0's Hard-Stop Gate** pauses automatically to ask all missing items in one numbered list before touching your draft.

---

## Telemetry Guardrails Reference (`scripts/compare_compression.py`)

| Guard Code | Trigger Condition | What It Catches |
| :--- | :--- | :--- |
| `PRIORITY_INVERSION` | A lower-tier section (`B`/`C`) retains markedly more prose than a higher-tier (`S`/`A`) section, or a `C`-tier section exceeds its retention cap | Crushing core technical chapters while leaving demos or appendices bloated |
| `TARGET_RANGE_MISS` | Overall pure-body retention falls outside `--target-range` (e.g., `0.35-0.45`) | Silent under-cutting or over-cutting relative to user length target |
| `REWRITE_DRIFT` | In `surgical` mode, 4-shingle overlap `< 65%` or high-overlap sentence ratio `< 70%` | Unintended global abstractive paraphrasing instead of surgical block pruning |
| `BUZZWORD_INFLATION` | Abstract framing buzzword density rises sharply above source baseline (EN + ZH) | Inflated executive clichés replacing concrete mechanisms |
| `TELEGRAPHIC_OVERLOAD` | Numeric/unit density and semicolon/slash cramming surge simultaneously | Unreadable "compressed-biscuit" sentence stuffing |
| `DEFENSIVE_CONCENTRATION` | Explicit disclaimer blocks, defensive parentheticals, or prose defensive hedges concentrate above source levels | Halving technical prose while retaining 100% of self-protective caveats |
| `EVIDENCE_ASSET_LOSS` | `S`-tier sections drop figures or tables without `--allow-asset-drop` | Silent erasure of primary empirical tables or experimental plots |
| `REF_INTEGRITY_ISSUES` | Gaps in figure/table numbering, dangling cross-refs, orphaned numeric bibliography `[N]`, or Markdown image URLs altered from source | Structural breakage and accidental PNG filename edits during renumbering |

*Also built in:* positional unnumbered front-matter skipping in `--profile` (so renamed opening summaries never shift `[tier #1..#N]` alignment).

---

## Verification & Compatibility Summary

Full environment breakdown, historical methodology A/B notes, and unverified boundaries live in [docs/VALIDATION.md](docs/VALIDATION.md):

- **Locally verified (`2026-12-25`, macOS arm64 / Python 3.13.17):** `python3 scripts/verify.py` passes all file/link/frontmatter/zero-path hygiene checks and `7/7` synthetic positive and negative controls (`.md` + stdlib `.docx`); `audit_repo.py` (`0` warnings, `0` errors) and `validate-skill-bundle.py` (`core 226/226`) pass; clean-room execution verified from an isolated temporary directory.
- **Cross-platform CI (`.github/workflows/verify.yml`):** Automated matrix running `scripts/verify.py` across `ubuntu-latest` and `windows-latest` on Python `3.11`, `3.12`, and `3.13`, plus `macos-latest` on Python `3.13` (recorded in [docs/VALIDATION.md](docs/VALIDATION.md)).
- **Not yet verified on real target hardware/hosts:** Windows interactive PowerShell CJK `.docx` console paths outside CI, Python `3.8` / `3.10` runner matrices (Python `3.9` passed on macOS and Windows in Run `#51773355875`; Ubuntu 26.04 runners no longer ship Python 3.9), `.docx` files with complex Word track-changes or embedded OLE/EMF objects, and live multi-skill side-by-side routing across third-party host profiles (Claude Code, Cursor, Gemini CLI, OpenCode).

---

## Repository Structure

```text
doc-compression-skill/
├── SKILL.md                                  # Core 5-step Agent Skill protocol (v0.2.0, 226 lines)
├── references/
│   ├── compression-modes-and-budgets.md      # Step 1: modes, S/A/B/C tiers & cross-modal dedup
│   ├── anti-distortion-and-style.md          # Step 2: surgical pruning & Tier-1/Tier-2 qualifier split
│   └── audit-and-integrity-check.md          # Step 4: isolated reverse-diff auditor & integrity checklist
├── scripts/
│   ├── compare_compression.py                # Zero-dependency profiler & telemetry gate (.md/.txt/.docx)
│   └── verify.py                             # Standalone portable verification suite (T1–T7 synthetic controls)
├── docs/
│   ├── VALIDATION.md                         # Verified baseline, CI records & unverified scope
│   └── assets/
│       ├── hero-doc-compression.png          # Original English synthetic control comparison visual
│       ├── hero-doc-compression.zh-CN.png    # Original Chinese synthetic control comparison visual
│       └── social-preview-doc-compression-skill.png
├── .github/workflows/verify.yml              # Cross-platform CI matrix (Linux / macOS / Windows)
├── README.md                                 # English README (default)
├── README.zh-CN.md                           # Simplified Chinese README (full parity)
├── CONTRIBUTING.md                           # Contribution checks, branding boundary & credits
├── THIRD_PARTY_NOTICES.md                    # Stdlib notice & SIL OFL 1.1 font attributions
├── ASSET_PROVENANCE.md                       # Asset & fixture provenance ledger
└── LICENSE                                   # MIT License
```

---

## How This Skill Improves

`doc-compression-skill` evolves from concrete, reproducible failure cases:

1. **Report recurring gaps:** Open an [Issue](https://github.com/Tao-of-Sailing/doc-compression-skill/issues) with a minimal **synthetic** before/after excerpt demonstrating the failure shape (never upload confidential or private documents).
2. **Add a synthetic regression control:** Every new guard added to `scripts/compare_compression.py` pairs with a deterministic positive/negative test case in `scripts/verify.py` so regressions stay caught offline.
3. **Keep core instructions lean:** `SKILL.md` enforces `metadata.core_max_lines` and single-layer progressive disclosure into `references/*.md` so routine turns stay concise.

---

## License, Brand Assets & Acknowledgments

- **Code & Documentation License:** Licensed under the [MIT License](LICENSE) (`Copyright (c) 2026 Tao-of-Sailing (航道 Tao.S)`). The repository `LICENSE` applies solely to original files in this repository.
- **Brand Marks & Fonts:** Cross-referenced **航道 Tao.S** visual marks (`L1`, `Tao.S + Z1` seal signature, and project banners hosted in [`Tao-of-Sailing/Tao-of-Sailing`](https://github.com/Tao-of-Sailing/Tao-of-Sailing)) remain All Rights Reserved. Open-source typefaces rendered in static banners and illustrations are credited under **SIL OFL 1.1** in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- **Collaborators:**
  - **Maintainer:** [Tao-of-Sailing](https://github.com/Tao-of-Sailing) (航道 Tao.S)
  - **Engineering, packaging & verification collaboration:** OpenAI Codex ([`@codex`](https://github.com/codex))
  - **Open-source craft, bilingual documentation, visual system & release collaboration:** Google Antigravity / Gemini (credited in GitHub's Contributors list via [`@gemini-code-assist`](https://github.com/gemini-code-assist))
- **Community:** Bug reports and cross-host verification reports belong in [Issues](https://github.com/Tao-of-Sailing/doc-compression-skill/issues); broader workflow discussions live in [Tao-of-Sailing Discussions](https://github.com/Tao-of-Sailing/Tao-of-Sailing/discussions).

---

<table width="100%">
  <tr>
    <td align="left" valign="middle">
      <a href="https://github.com/Tao-of-Sailing">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/logo/logo-icon-inverse.svg" />
          <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/logo/logo-icon.svg" />
          <img alt="航道 Tao.S" src="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/logo/logo-icon.svg" width="26" align="absmiddle" />
        </picture>
      </a>
      &nbsp;<strong>航道 Tao.S</strong> · 顺风轻舵，自然而为。 · <em>Light on the helm, moving with the wind.</em>
    </td>
    <td align="right" valign="middle" width="210">
      <a href="https://github.com/Tao-of-Sailing">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/signature/signature-inverse.svg" />
          <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/signature/signature-primary.svg" />
          <img alt="Tao.S 航道签名" src="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/signature/signature-primary.svg" width="184" />
        </picture>
      </a>
    </td>
  </tr>
</table>
