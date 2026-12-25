# Compression Modes, S/A/B/C Budgets & Cross-Modal Deduplication

Load triggers: Step 1 of `doc-compression-skill`, before profiling a document into a
Plan-Before-Cut Compression Blueprint or choosing between compression modes.
(High-Fidelity Surgical Document Compression: Tao-of-Sailing (航道 Tao.S) and contributors | MIT)

## 1. Choosing the Right Compression Mode

Different consumers require different lossy-compression strategies. Pick the
mode that matches how the compressed artifact will actually be read:

| Mode | Primary Consumer | Core Mechanism | Expected Verbatim Overlap | Best Use Cases |
| :--- | :--- | :--- | :--- | :--- |
| **`1) Surgical Pruning`** *(Default)* | Human domain readers (experts, reviewers, clients, peers) | Cut whole low-value sections/blocks and duplicate carriers; keep high-value core paragraphs verbatim or lightly trimmed | High (`≥ 65%` shingle overlap; `≥ 70%` high-overlap sentences) | Shortening a 40-page proposal to a 15-page briefing, trimming a paper/report by 30%–65% without losing nuance or author voice |
| **`2) Structured Schema Brief`** | Executives scanning decisions, or downstream agents needing rolling state | Fill fixed mandatory slots (`Core Thesis`, `Validity Bounds`, `Key Evidence`, `Limitations/Risks`, `Open Decisions`) instead of free prose | Low–Moderate (slot-normalized; anchors remain exact) | One-page decision memos, meeting prep sheets, structured multi-turn session handoffs |
| **`3) Reversible Layered Index`** | Readers or agents working over huge dossiers who must recover exact details on demand | Keep a compact hierarchical map + verbatim anchor quotes + exact source section/file/table pointers; never destroy recoverable detail | Moderate–High (`≥ 45%` via headings and verbatim anchors) | Multi-document archives, code/spec corpora, long reference manuals |

**Failure shape when mode is wrong**: applying `Structured Schema Brief` or
free-form abstractive summarization to a technical exchange document destroys
reasoning cadence and visual evidence; applying `Surgical Pruning` to a 200-turn
agent log fails to shrink context enough.

## 2. S/A/B/C Tiered Section Budgeting (Preventing Priority Inversion)

Uniform compression ("trim every chapter by 60%") almost always produces a bad
document. Core technical sections become unreadable telegraphic soup while
low-value operational appendices survive bloated. Always classify every
top-level section into one of four priority tiers BEFORE editing:

| Tier | Role in the Target Reading Task | Typical Pure-Body Retention | Asset Policy (Figures & Tables) |
| :--- | :--- | :--- | :--- |
| **`S` — Core** | Primary technical substance, empirical evidence, or central proposal the reader came for | **50%–75%** | Preserve primary empirical figures and per-case specification tables; cut only genuinely redundant wrappers |
| **`A` — Important** | Supporting methodology, implementation plan, or comparative justification | **40%–60%** | Retain core architecture/comparison tables; drop secondary derivations experts already know |
| **`B` — Supporting** | Background framing, baseline landscape, or problem-motivation bridge | **20%–40%** | Prefer one dense comparison table OR tight bullets; never keep both prose and duplicate summary table |
| **`C` — Peripheral / Live-Demo** | Software click scripts, CLI startup commands, verbose operational appendices, or material demonstrated live | **0%–15%** | Replace long walk-throughs with 2–4 framing sentences plus 1–2 representative overview figures (if visual) |

**Priority-Inversion Rule**: a `C`-tier section must NEVER retain a higher
percentage of its source length than an `S`-tier section. When a peripheral
section is demonstrated live on screen (e.g., an interactive dashboard or demo
tool), compress its paper footprint aggressively—typically 85%–98%—and move
button-by-button runbooks out of the briefing document.

**Reference-List Accounting**: keep reference lists (`References` / `主要参考文献`
/ per-chapter reference blocks) separate from pure-body budgets. Never let a
huge appended bibliography silently consume 10%–15% of a briefing's page budget
while starving core chapters; either preserve compact per-chapter citations
aligned with the source layout or move exhaustive citations to a separate
reference sheet if the user agrees.

## 3. Cross-Modal Deduplication Rules (Prose vs. Tables vs. Figures)

Long drafts routinely repeat the exact same facts across three carriers:
narrative prose, summary tables, and embedded figures. High-craft compression
picks **one authoritative carrier per fact** rather than mutilating all three:

1. **Prose Wall Duplicating a Complete Overview Table → Delete Prose, Keep Table**
   - *Synthetic example*: Section 1 of a cloud reliability report contains 1,800
     words listing eight vendor architectures in numbered paragraphs, immediately
     followed by a 9-row table comparing the exact same eight vendors across
     five dimensions.
   - *Action*: cut the 1,800-word prose enumeration to a 3-sentence framing lead
     and keep the complete comparison table intact.
2. **Complete Per-Item Spec Tables + Redundant Master Recap Table → Keep Per-Item Evidence, Cut Master Recap (or Vice Versa by Tier)**
   - *Synthetic example*: A clinical benchmark review analyzes five trials, each
     with its own experimental setup table and outcome plot, followed by a
     1,500-word master recap repeating every number.
   - *Action*: when the reader needs concrete empirical evidence (`S`-tier),
     retain the per-trial setup tables and key plots verbatim, and delete the
     redundant recap prose/table (or if the reader only needs a 1-page `Schema
     Brief`, keep only the master recap table and drop per-trial text).
3. **Self-Drawn Conceptual Summaries vs. Primary Empirical Evidence**
   - When cutting figures to save pages, cut decorative or redundant overview
     diagrams FIRST; protect primary experimental plots, hardware/system layouts,
     and real measurement waveforms in `S`-tier sections.
4. **Live-Demonstrated Interactive Software**
   - Do not transcribe UI layouts, color hex codes, keyboard shortcuts, or
     startup shell commands into an executive/expert briefing when the software
     will be shown live. Keep a 2-sentence capability anchor plus 1–2 high-value
     screenshots.

## 4. Whole-Block Pruning Candidates (Check Before Trimming Sentences)

Before touching a single sentence inside a core paragraph, scan for whole blocks
that yield large, lossless readability gains when cut completely:

- **Textbook basics the target audience already masters** (e.g., deriving basic
  Nyquist sampling or standard statistical formulas for senior domain experts).
- **Premature or socially awkward sections** (e.g., rough budget quotes, rigid
  "items you must sign off on today" checklists in an exploratory first meeting).
- **Repeated section-end "implications / takeaways" boilerplate** that restates
  the same high-level thesis at the end of every subsection.
- **Secondary baseline score tables** listing 8–10 minor ablation variants when
  1–2 sentences naming the top baseline comparison convey the exact delta.
- **Defensive meta-disclaimers and process-audit scars** (cross-chapter
  boundary recaps, repeated "Honest Boundary / Engineering Caveat" callout
  boxes, parenthetical nitpick shields, and lists of untested environment
  trivia inherited from multi-turn drafting rubrics).
- **Editorial meta-framing** ("In this section we systematically review...",
  "As summarized above...").

## 5. Step 1 Compression Blueprint Template

Emit this exact blueprint structure at Step 1 and pause for user sign-off:

```markdown
### Compression Blueprint (Proposed — Awaiting Confirmation)

- **Mode**: `Surgical Pruning` | **Target**: ~XX,000 chars (~XX% of source pure body)
- **Reader & Stance**: [Target audience + calibrated collaborative/formal stance]

#### 1. Tiered Section Budget & Cross-Modal Plan
| Section | Tier | Source Pure Body | Target Budget | Retention | Tables / Figs Plan | Primary Compression Moves |
| :--- | :---: | ---: | ---: | :---: | :---: | :--- |
| Section 1 ... | S | 18,000 | ~10,000 | ~55% | Keep 4/5 tbl, 2/4 fig | Cut prose duplicating Table 1-3; keep core mechanism prose verbatim |
| Section 2 ... | S | 22,000 | ~11,000 | ~50% | Keep 5/6 tbl, 14/16 fig | Keep per-case setup tables & key plots; cut repetitive recap prose |
| Section 3 ... | B | 9,500 | ~3,000 | ~32% | Cut redundant overview tbl | Keep dataset facts + 4 core limitations verbatim; cut UI click script |
| Section 4 ... | A | 14,000 | ~7,500 | ~54% | Keep 3/5 tbl, 1/2 fig | Cut textbook derivation & premature budget/sign-off list; keep core roadmap |
| Section 5 ... | C | 6,500 | ~300 | ~5% | Keep 0/3 tbl, 2/4 fig | Replace live-demo click script with 2-sentence intro + 2 overview screenshots |

#### 2. Whole-Block Cut List (Recoverable)
1. [Section X.Y] — [Exact reason: e.g., duplicates Table X-Z / live-demo script / premature budget]
2. ...

#### 3. Non-Negotiable Semantic Anchors (Substantive Claims Only — No Defensive Boilerplate)
1. [Core technical claim + exact claim-defining validity condition]
2. [Critical causal chain or quantitative benchmark]
3. ...
```
