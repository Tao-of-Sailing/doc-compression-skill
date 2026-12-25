# Anti-Distortion, Anti-Rewriting & Stance Calibration Guide

Load triggers: Step 2 of `doc-compression-skill`, immediately before deleting or
editing prose against an approved Compression Blueprint.
(High-Fidelity Surgical Document Compression: Tao-of-Sailing (航道 Tao.S) and contributors | MIT)

## 1. The Four-Pass Surgical Pruning Order (`Surgical Pruning` Mode)

Never read a 5,000-word chapter and "rewrite it shorter from memory." Execute
four strictly ordered passes from coarsest to finest:

1. **Pass 1 — Whole-Block Deletion**: remove every approved section, subsection,
   redundant table, and decorative figure from the Step 1 blueprint.
2. **Pass 2 — Cross-Modal Collapse**: where prose and a table carry identical
   information, delete the weaker carrier completely and retain a 1–2 sentence
   bridge pointing to the surviving carrier.
3. **Pass 3 — Intra-Paragraph Trim**: inside retained paragraphs, cut only true
   filler (empty meta-openers, repetitive parenthetical re-definitions already
   introduced earlier, minor secondary baseline enumerations). **Leave clear,
   load-bearing sentences verbatim.**
4. **Pass 4 — Minimal Seam Repair & Bibliography Closure**: add at most half a
   sentence where a deleted block created an abrupt transition, update adjacent
   section/count references, and remove uncited orphaned entries from
   chapter-end reference lists whose citing paragraphs were pruned.

**The Verbatim Core Invariant**: if a paragraph expresses a core mechanism,
experimental finding, or boundary condition clearly in the source, **keep its
original wording**. Rewriting already-good prose into new synonyms reduces
factual fidelity, strips author voice, and raises the risk of subtle drift while
saving almost no length. When telemetry shows 8-shingle overlap approaching the
65% floor, stop merging or paraphrasing across sentences—achieve the remaining
reduction by deleting whole secondary sentences while leaving surviving core
sentences word-for-word intact.

## 2. Anti-Telegraphic Rule (Preventing "Compressed-Biscuit Fatigue")

**Failure shape**: when forced to keep every parameter inside a short word
budget, models merge a 4-paragraph section into one breathless sentence chained
with semicolons, arrows (`→`), slashes (`/`), and stacked parentheticals.
Numeric density spikes, connective logic disappears, and human readers fatigue
within two paragraphs.

**Rule**: keep the micro-narrative cadence **`Problem/Motivation → Physical or
Logical Mechanism → Core Evidence/Result`** across short, readable paragraphs
(2–4 sentences each) or clean short lists. Achieve length savings by **dropping
secondary details**, NEVER by deleting verbs, connective reasoning, and
paragraph breaks.

### Synthetic Contrast — Vertical A (Clinical Cohort Study)

- **Bad (Global Telegraphic Rewrite — dense, fatiguing, strips motivation)**:
  > `(1) Setup: 420 T2DM outpatients (age 45–72, HbA1c 7.5–9.8%) split 1:1 CGM+coach vs SMBG×24 wk (dropout 6.2%/8.1%); (2) Results: ΔHbA1c -0.84% vs -0.31% (p<0.001, 95% CI -0.71 to -0.35; TIR +11.4% vs +2.8%; nocturnal hypo 1.2 vs 2.9 events/pt-yr; subgroup >65 yr attenuated -0.49%); outperforms prior Trials A (-0.52%), B (-0.44%), C (-0.39%).`
- **Good (Surgical Pruning — verbatim motivation, clear structure, secondary clutter removed)**:
  > Standard finger-stick monitoring misses post-prandial and nocturnal glucose
  > excursions, limiting timely titration in outpatient care. To test whether
  > continuous monitoring improves control under routine clinic workloads, the
  > trial randomized 420 adults with type 2 diabetes (baseline HbA1c 7.5%–9.8%)
  > to continuous monitoring with coaching or standard finger-stick care for
  > 24 weeks.
  >
  > At week 24, the intervention group achieved a larger HbA1c reduction
  > (−0.84% vs. −0.31%, p < 0.001) and fewer nocturnal hypoglycemia events (1.2
  > vs. 2.9 per patient-year). However, the benefit narrowed in patients aged
  > over 65 (−0.49%), and generalizability beyond structured outpatient coaching
  > remains untested.

Notice how the good version is nearly the same length yet preserves motivation,
human reading rhythm, primary result, and the exact age/setting validity bound
while simply dropping secondary trial comparisons and raw dropout decimals.

## 3. Anti-Overgeneralization vs. Anti-Defensive-Concentration

Empirical studies of technical summarization show two opposite failure modes
that sit on the same axis:

1. **Overgeneralization**: dropping conditions or sample bounds turns a careful
   bounded finding into a false universal claim.
2. **Defensive Concentration**: an undifferentiated *"never drop any boundary,
   caveat, or negation"* rule strips 50% of normal technical exposition while
   keeping 100% of self-protective disclaimers—doubling disclaimer density and
   turning a concise briefing into a bureaucratic wall of "honest boundary"
   callout boxes and parenthetical shields.

Prevent BOTH failures by separating **Tier 1 Substantive Claim-Scope
Qualifiers** from **Tier 2 Defensive Meta-Disclaimers & Audit Scars**:

| Category | Definition | Compression Action | Synthetic Examples (Multi-Vertical) |
| :--- | :--- | :--- | :--- |
| **Tier 1: Substantive Claim-Scope Qualifiers** | Operating ranges, cohort/sample bounds, causal limits, or factual negations whose omission makes a **surviving claim factually wrong** | **MUST KEEP inline beside the claim (once)** | *"HbA1c benefit narrowed in patients aged >65"*; *"Failover latency was measured under 3-region LAN RTT (<8 ms) and does not hold across WAN links"*; *"Low-pass cutoff assumes 1,500 rpm and clips harmonics at 6,000 rpm"* |
| **Tier 2: Defensive Meta-Disclaimers & Audit Scars** | Self-protective prose added to preempt nitpicking, cross-chapter boundary recaps, parenthetical meta-notes, or inventories of unrun trivia | **PRUNE aggressively (or collapse genuine maturity limits into 1 calm sentence once)** | *"Note: the three failure ratios reflect overlapping dimensions and are not mutually exclusive"*; *"Author A and Author B share a surname but are distinct researchers"*; *"In addition to the boundary rules already stated in Sections 1–2..."*; *"Cross-browser projector checks were not executed"* |

### Mechanical Invariants

1. **Attach Tier 1 bounds directly to their claim**: if you cannot afford the
   6 words stating the condition, delete the claim rather than stating it
   unconditionally.
2. **Protect factual negations, not self-protective disclaimers**: audit
   claim-level negations (*fails to, does not hold under X, cannot isolate Y*)
   so truth polarity never flips; do NOT treat bureaucratic prohibitions
   (*"strictly forbidden to conflate..."*, *"this report cites no unified
   industry standard..."*) as protected negations.
3. **Preserve epistemic tense**: do not turn cautious empirical past tense
   (*"reduced latency by 18% on the testbed"*) into universal present-tense
   dogma (*"reduces latency by 18%"*).
4. **One calm maturity sentence beats five disclaimer banners**: state genuine
   project-maturity limits (e.g., *"simulation only; field validation pending"*)
   plainly once where relevant—never echo cross-chapter disclaimer recaps,
   stacked `(Note: ...)` parentheticals, or repeated `Boundary Notice` boxes.

## 4. Stance, Register & Anti-Buzzword Calibration

**Failure shape**: during compression, RLHF alignment pulls prose toward
authoritative, inflated "executive-deck" phrasing—upgrading modest section
titles into grandiose slogans, inserting unrequested pedagogical callout boxes,
and turning exploratory proposals into pushy decision ultimatums.

### Synthetic Contrast — Vertical B (Distributed Systems Architecture Proposal)

- **Bad (Inflated Stance & Unrequested Additions)**:
  > Heading changed from `1. Preliminary Analysis of Replication Bottlenecks` →
  > `1. Strategic Landscape, Architectural Paradigm & Five-Dimensional Taxonomy`
  >
  > Inserted unrequested `[Concept Bridge]` box explaining what consensus logs
  > are to a team of database engineers; kept a pushy `6 Mandatory Sign-Off Items
  > for Today's Meeting` checklist from an internal draft.
- **Good (Calibrated Stance & Zero Unrequested Additions)**:
  > Heading stays grounded: `1. Preliminary Analysis of Replication Bottlenecks`
  >
  > Opening retains the author's collaborative tone (*"Below we summarize three
  > replication bottlenecks and outline an initial failover design for review"*);
  > drops textbook explanations of consensus logs and removes premature cost
  > quotes and forced sign-off checklists.

### Concrete Guardrails

- **No heading inflation**: shorten wordy headings to be *plainer and more
  direct*, never more grandiose. Avoid injecting buzzwords absent from the
  source (e.g., *paradigm, landscape, holistic synergy, closed-loop empowerment /
  态势、谱系、赋能、抓手、全景矩阵*).
- **No unrequested inserts**: never invent new callout boxes (`[Concept Bridge]`,
  `[Key Takeaway]`), new summary chapters, or newly aggregated appendices unless
  the Step 1 blueprint explicitly requested them.
- **Respect author emphasis**: if the source explicitly highlights, bolds, or
  underlines specific core thesis sentences, treat those sentences as protected
  anchors unless the user explicitly asks to remove them.

## 5. Structured Schema Brief & Reversible Layered Index Rules

When Step 0 selects Mode 2 or Mode 3 instead of `Surgical Pruning`:

- **Mode 2 (`Structured Schema Brief`)**:
  - Every section fills the exact same fixed slots (`Core Thesis`, `Conditions &
    Validity Bounds`, `Primary Evidence`, `Limitations / Risks`, `Open Questions`).
  - If the source provides no data for a slot, write `Not stated in source`—never
    fabricate or pad with general knowledge.
  - Keep numbers, units, and exact negations verbatim inside slots.
- **Mode 3 (`Reversible Layered Index`)**:
  - Maintain a 2–3 level hierarchical outline where every node carries: (a) a
    1–2 sentence neutral summary, (b) 1–2 verbatim anchor quotes for high-risk
    constraints/thresholds, and (c) exact source coordinates (`source file +
    section heading / line range / table ID`) so the reader or agent can jump
    back losslessly.
