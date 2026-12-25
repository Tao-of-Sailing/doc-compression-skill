#!/usr/bin/env python3
"""
verify.py — Standalone zero-dependency verification suite for `doc-compression-skill`.

Runs completely offline outside any originating workspace to verify:
  1. Required package files and relative links inside SKILL.md / README.md
  2. SKILL.md YAML frontmatter fields & core_max_lines consistency
  3. Zero local absolute paths, privacy strings, .DS_Store, or __pycache__ junk
  4. End-to-end positive and negative synthetic controls for compare_compression.py:
     - T1: --profile positional front-matter skip (renamed unnumbered summary)
     - T2: Positive control PASS on clean surgical pruning (.md and stdlib .docx)
     - T3: Negative control FAIL on PRIORITY_INVERSION + TARGET_RANGE_MISS
     - T4: Negative control FAIL on REWRITE_DRIFT + BUZZWORD_INFLATION + TELEGRAPHIC_OVERLOAD
     - T5: Negative control FAIL on DEFENSIVE_CONCENTRATION
     - T6: Negative control FAIL on orphaned numeric bibliography [2] (ignoring math [10, 390] um)
     - T7: Negative control FAIL on mutated Markdown image URL during renumbering

Usage:
  python3 scripts/verify.py
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parent.parent
COMPARE = ROOT / "scripts" / "compare_compression.py"

REQUIRED_FILES = [
    "LICENSE",
    "SKILL.md",
    "README.md",
    "README.zh-CN.md",
    "CONTRIBUTING.md",
    "THIRD_PARTY_NOTICES.md",
    "ASSET_PROVENANCE.md",
    "docs/VALIDATION.md",
    "docs/assets/hero-doc-compression.png",
    "docs/assets/hero-doc-compression.zh-CN.png",
    "docs/assets/social-preview-doc-compression-skill.png",
    ".gitignore",
    "references/compression-modes-and-budgets.md",
    "references/anti-distortion-and-style.md",
    "references/audit-and-integrity-check.md",
    "scripts/compare_compression.py",
    "scripts/verify.py",
]

FORBIDDEN_PAT = re.compile(
    "(?:"
    + "|".join(
        [
            "/" + "Users/",
            "/" + "home/",
            "C:" + r"\\\\",
            "@" + "gmail" + r"\.com",
            "@" + "qq" + r"\.com",
            "@" + "163" + r"\.com",
            "we" + "chat",
            "\u5fae\u4fe1\u53f7",
        ]
    )
    + ")",
    re.I,
)
FORBIDDEN_SKILL_DIR_PAT = re.compile(r"\." + "agents/" + "skills", re.I)


def run_compare(args: List[str]) -> Tuple[int, str, str]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONUTF8"] = "1"
    proc = subprocess.run(
        [sys.executable, str(COMPARE), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )
    return proc.returncode, proc.stdout, proc.stderr


def build_minimal_docx(path: Path, paragraphs: List[Tuple[str, str]]) -> None:
    """Synthesize a valid minimal .docx archive using stdlib zipfile only.

    paragraphs: list of (style, text) where style is 'Heading1' or ''
    """
    body_xml = []
    for style, text in paragraphs:
        esc = (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
        ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
        body_xml.append(f"<w:p>{ppr}<w:r><w:t>{esc}</w:t></w:r></w:p>")
    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{''.join(body_xml)}</w:body></w:document>"
    )
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("word/document.xml", doc_xml.encode("utf-8"))


def check_structure_and_hygiene() -> List[str]:
    failures: List[str] = []

    for rel in REQUIRED_FILES:
        if not (ROOT / rel).is_file():
            failures.append(f"Missing required file: {rel}")

    # Junk & leaked local skill-folder scan
    if (ROOT / ".agents" / "skills").exists():
        failures.append("Leaked local directory found in package: .agents/skills")
    for p in ROOT.rglob("*"):
        if ".git" in p.parts:
            continue
        if p.name == ".DS_Store" or p.name == "__pycache__" or p.suffix == ".pyc":
            failures.append(f"Junk artifact found in package: {p.relative_to(ROOT)}")

    # Forbidden local path / privacy scan (skip self-regex definition in verify.py)
    for p in ROOT.rglob("*"):
        if not p.is_file() or ".git" in p.parts or p == Path(__file__).resolve():
            continue
        if p.suffix.lower() not in (".md", ".py", ".txt", ".json", ".yml", ".yaml", ""):
            continue
        try:
            txt = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rel_str = p.relative_to(ROOT).as_posix()
        for lineno, line in enumerate(txt.splitlines(), 1):
            m = FORBIDDEN_PAT.search(line)
            if m:
                failures.append(
                    f"Forbidden path/privacy pattern '{m.group(0)}' in {rel_str}:{lineno}"
                )
            if rel_str not in ("README.md", "README.zh-CN.md") and FORBIDDEN_SKILL_DIR_PAT.search(line):
                failures.append(
                    f"Forbidden local skill-dir pattern '.agents/skills' in {rel_str}:{lineno}"
                )

    # Relative Markdown links inside SKILL.md, bilingual READMEs, and CONTRIBUTING.md
    for md_rel in ("SKILL.md", "README.md", "README.zh-CN.md", "CONTRIBUTING.md"):
        md_path = ROOT / md_rel
        if not md_path.is_file():
            continue
        txt = md_path.read_text(encoding="utf-8")
        for m in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", txt):
            target = m.group(1).strip().split("#")[0]
            if not target or re.match(r"^(?:https?://|mailto:)", target, re.I):
                continue
            resolved = (md_path.parent / target).resolve()
            if not resolved.exists():
                failures.append(f"Broken relative link '{target}' in {md_rel}")

    # SKILL.md frontmatter and core_max_lines check
    skill_path = ROOT / "SKILL.md"
    if skill_path.is_file():
        lines = skill_path.read_text(encoding="utf-8").splitlines()
        if not lines or lines[0].strip() != "---":
            failures.append("SKILL.md missing opening YAML frontmatter delimiter '---'")
        else:
            fm_end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
            if fm_end is None:
                failures.append("SKILL.md missing closing YAML frontmatter delimiter '---'")
            else:
                fm_text = "\n".join(lines[1:fm_end])
                if not re.search(r'^name:\s*"?doc-compression-skill"?\s*$', fm_text, re.M):
                    failures.append("SKILL.md frontmatter missing expected name: doc-compression-skill")
                if not re.search(r"^description:\s*", fm_text, re.M):
                    failures.append("SKILL.md frontmatter missing description field")
                cm = re.search(r'^\s+core_max_lines:\s*"?(\d+)"?\s*$', fm_text, re.M)
                if cm:
                    ceiling = int(cm.group(1))
                    actual = len(lines)
                    if actual > ceiling:
                        failures.append(f"SKILL.md line count {actual} exceeds core_max_lines {ceiling}")
                    elif ceiling - actual > 3:
                        failures.append(f"SKILL.md core_max_lines {ceiling} has slack > 3 above actual {actual}")

    return failures


def run_functional_tests() -> List[str]:
    failures: List[str] = []

    # T0: CLI --help must render cleanly without argparse format errors
    rc, out, err = run_compare(["--help"])
    if rc != 0 or "--profile" not in out:
        failures.append(f"T0 --help failed (rc={rc}): {err}")

    with tempfile.TemporaryDirectory(prefix="doc_compression_verify_") as td:
        tmp = Path(td)

        # Synthetic source report (English multi-chapter technical report)
        src_md = tmp / "report.md"
        src_md.write_text(
            """# Distributed Storage Failover Architecture

## Briefing Overview and Reading Map

This brief summarizes replication bottlenecks and an initial failover design.

## 1. Replication Bottlenecks

Write-ahead log replication across three availability zones experienced tail latency spikes during burst checkpoints because synchronous fsync barriers serialize disk commits across every shard. Under steady LAN workloads with round-trip time below 8 ms, median commit latency remained 4.2 ms and throughput reached 18,400 ops/s across 12 storage nodes. When batch compaction overlapped peak ingress, p99 latency climbed to 64 ms and follower replay lagged by 1.8 s.

Background textbook context explains that magnetic spinning disks rotate beneath read-write heads and incur seek penalties whenever random blocks scatter across cylinders. Historical archival notes from legacy tape systems describe offline batch verification windows that are unrelated to current NVMe clusters.

![Cluster replication timeline](assets/fig1-4-timeline.png)

Figure 1.1 Replication latency profile across steady and burst workloads

## 2. Proposed Failover Protocol

To prevent split-brain writes while keeping failover under 250 ms, the proposed coordinator separates lease renewal from state transfer. Each primary holds a monotonic epoch token validated by a majority quorum before acknowledging client commits, and standby replicas pre-warm hot index pages continuously. In controlled three-zone fault injection, automatic promotion completed in 180 ms with zero acknowledged write loss, though WAN links exceeding 40 ms RTT remain untested.

Optional cost estimates for hypothetical rack procurement and speculative staffing schedules are omitted from early technical reviews.

## 3. Live Console Walkthrough

Open the local browser dashboard, click the top-right gear icon, toggle dark mode, press Cmd+R to reset playback state, adjust the zoom slider from 10% to 90%, and inspect every button tooltip before presenting to stakeholders. Also note that cross-browser projector contrast checks and secondary mobile viewport tests have not been executed yet.
""",
            encoding="utf-8",
        )

        # T1: --profile must skip unnumbered front-matter even when renamed away from "Executive Summary"
        rc, out, err = run_compare(["--profile", str(src_md), "--json"])
        if rc != 0:
            failures.append(f"T1 --profile failed (rc={rc}): {err}")
        else:
            prof = json.loads(out)
            if prof.get("expected_tiers_count") != 3:
                failures.append(
                    f"T1 expected 3 tier slots (skipping renamed unnumbered front matter), got {prof.get('expected_tiers_count')}"
                )
            mapped_titles = [s["title"] for s in prof["sections"] if s.get("tier_slot") is not None]
            if len(mapped_titles) != 3 or not mapped_titles[0].startswith("1."):
                failures.append(f"T1 unexpected mapped tier sections: {mapped_titles}")

        # T2a: Positive control (clean surgical pruning in .md, S,S,C)
        good_md = tmp / "report.good.md"
        good_md.write_text(
            """# Distributed Storage Failover Architecture

## Reading Context

This brief summarizes replication bottlenecks and an initial failover design.

## 1. Replication Bottlenecks

Write-ahead log replication across three availability zones experienced tail latency spikes during burst checkpoints because synchronous fsync barriers serialize disk commits across every shard. Under steady LAN workloads with round-trip time below 8 ms, median commit latency remained 4.2 ms and throughput reached 18,400 ops/s across 12 storage nodes. When batch compaction overlapped peak ingress, p99 latency climbed to 64 ms and follower replay lagged by 1.8 s.

![Cluster replication timeline](assets/fig1-4-timeline.png)

Figure 1.1 Replication latency profile across steady and burst workloads

## 2. Proposed Failover Protocol

To prevent split-brain writes while keeping failover under 250 ms, the proposed coordinator separates lease renewal from state transfer. Each primary holds a monotonic epoch token validated by a majority quorum before acknowledging client commits, and standby replicas pre-warm hot index pages continuously. In controlled three-zone fault injection, automatic promotion completed in 180 ms with zero acknowledged write loss, though WAN links exceeding 40 ms RTT remain untested.

## 3. Live Console Walkthrough

The local monitoring console will be demonstrated live during the session.
""",
            encoding="utf-8",
        )
        rc, out, err = run_compare(
            [str(src_md), str(good_md), "--mode", "surgical", "--tiers", "S,S,C", "--target-range", "0.55-0.90", "--json"]
        )
        if rc != 0:
            failures.append(f"T2a positive control (.md) failed unexpectedly (rc={rc}): {out}\n{err}")

        # T2b: Positive control on stdlib-synthesized .docx
        src_docx = tmp / "sample.docx"
        good_docx = tmp / "sample.good.docx"
        build_minimal_docx(
            src_docx,
            [
                ("Heading1", "1. Core Mechanism"),
                ("", "Synchronous replication preserves commit durability across three storage zones under steady LAN links below 8 ms RTT. Burst compaction raises tail latency to 64 ms when checkpoints contend with write ingress."),
                ("", "Secondary archival notes describe legacy magnetic tape layouts unrelated to modern solid-state drives."),
                ("Heading1", "2. Live Demo Script"),
                ("", "Click the top-left menu, press F5 to refresh, drag the slider across five presets, and inspect every status badge color before starting the live screen walkthrough."),
            ],
        )
        build_minimal_docx(
            good_docx,
            [
                ("Heading1", "1. Core Mechanism"),
                ("", "Synchronous replication preserves commit durability across three storage zones under steady LAN links below 8 ms RTT. Burst compaction raises tail latency to 64 ms when checkpoints contend with write ingress."),
                ("Heading1", "2. Live Demo Script"),
                ("", "The console will be shown live."),
            ],
        )
        rc, out, err = run_compare(
            [str(src_docx), str(good_docx), "--mode", "surgical", "--tiers", "S,C", "--json"]
        )
        if rc != 0:
            failures.append(f"T2b positive control (.docx) failed unexpectedly (rc={rc}): {out}\n{err}")

        # T3: Negative control — PRIORITY_INVERSION + TARGET_RANGE_MISS
        inv_md = tmp / "report.inverted.md"
        inv_md.write_text(
            """# Distributed Storage Failover Architecture

## 1. Replication Bottlenecks

Tail latency spikes occur during burst checkpoints.

## 2. Proposed Failover Protocol

Lease renewal is separated from state transfer.

## 3. Live Console Walkthrough

Open the local browser dashboard, click the top-right gear icon, toggle dark mode, press Cmd+R to reset playback state, adjust the zoom slider from 10% to 90%, and inspect every button tooltip before presenting to stakeholders. Also note that cross-browser projector contrast checks and secondary mobile viewport tests have not been executed yet.
""",
            encoding="utf-8",
        )
        rc, out, _ = run_compare(
            [str(src_md), str(inv_md), "--mode", "surgical", "--tiers", "S,S,C", "--target-range", "0.50-0.70", "--json"]
        )
        codes = {f["code"] for f in json.loads(out)["flags"]} if out.strip() else set()
        if rc != 1 or "PRIORITY_INVERSION" not in codes or "TARGET_RANGE_MISS" not in codes:
            failures.append(f"T3 failed to catch PRIORITY_INVERSION + TARGET_RANGE_MISS (rc={rc}, codes={codes})")

        # T4: Negative control — REWRITE_DRIFT + BUZZWORD_INFLATION
        rewritten_md = tmp / "report.rewritten.md"
        rewritten_md.write_text(
            """# Distributed Storage Failover Architecture

## 1. Replication Bottlenecks

Overall, this holistic paradigm leverages seamless ecosystem synergy to robustly streamline cutting-edge transformative storage workflows across actionable multi-zone landscapes while notably empowering comprehensive resilient commitment pipelines.

## 2. Proposed Failover Protocol

Importantly, a comprehensive transformative coordination paradigm seamlessly leverages robust actionable failover synergy across cutting-edge cluster ecosystems.

## 3. Live Console Walkthrough

Live demo only.
""",
            encoding="utf-8",
        )
        rc, out, _ = run_compare([str(src_md), str(rewritten_md), "--mode", "surgical", "--tiers", "S,S,C", "--json"])
        codes = {f["code"] for f in json.loads(out)["flags"]} if out.strip() else set()
        if rc != 1 or "REWRITE_DRIFT" not in codes or "BUZZWORD_INFLATION" not in codes:
            failures.append(f"T4 failed to catch REWRITE_DRIFT + BUZZWORD_INFLATION (rc={rc}, codes={codes})")

        # T5: Negative control — DEFENSIVE_CONCENTRATION
        def_md = tmp / "report.defensive.md"
        def_md.write_text(
            """# Distributed Storage Failover Architecture

## 1. Replication Bottlenecks

Scope Disclaimer: these metrics must not be conflated with production guarantees and cannot be directly extrapolated. Boundary Notice: latency results are not mutually exclusive (Note: distinct researchers collected trace sets; does not constitute WAN proof).

Write-ahead log replication across three availability zones experienced tail latency spikes during burst checkpoints.

## 2. Proposed Failover Protocol

Honest Boundary: strictly prohibited from extrapolating beyond LAN testbeds (Caveat: uncalibrated demonstration, not yet validated under WAN jitter). Important Caveat: failover timing does not constitute a service SLA.

## 3. Live Console Walkthrough

Live demo only.
""",
            encoding="utf-8",
        )
        rc, out, _ = run_compare([str(src_md), str(def_md), "--mode", "surgical", "--tiers", "S,S,C", "--json"])
        codes = {f["code"] for f in json.loads(out)["flags"]} if out.strip() else set()
        if rc != 1 or "DEFENSIVE_CONCENTRATION" not in codes:
            failures.append(f"T5 failed to catch DEFENSIVE_CONCENTRATION (rc={rc}, codes={codes})")

        # T6: Negative control — orphaned numeric ref [2] while ignoring [1] and math interval [10, 390] um
        bib_src = tmp / "bib_src.md"
        bib_cmp = tmp / "bib_cmp.md"
        bib_src.write_text(
            "# Sample\n\n## 1. Results\n"
            "Prior study [1] bounded gap ranges within [10, 390] um, while [2] measured archive storage.\n\n"
            "### References\n[1] Smith J. Gap Bounds. 2024.\n[2] Doe A. Archive Storage. 2023.\n",
            encoding="utf-8",
        )
        bib_cmp.write_text(
            "# Sample\n\n## 1. Results\n"
            "Prior study [1] bounded gap ranges within [10, 390] um.\n\n"
            "### References\n[1] Smith J. Gap Bounds. 2024.\n[2] Doe A. Archive Storage. 2023.\n",
            encoding="utf-8",
        )
        rc, out, _ = run_compare([str(bib_src), str(bib_cmp), "--mode", "surgical", "--json"])
        data = json.loads(out) if out.strip() else {}
        ref_flags = [f["detail"] for f in data.get("flags", []) if f["code"] == "REF_INTEGRITY_ISSUES"]
        if rc != 1 or len(ref_flags) != 1 or "[2]" not in ref_flags[0]:
            failures.append(f"T6 expected exactly 1 orphan ref [2] flag, got rc={rc}, flags={ref_flags}")

        # T7: Negative control — mutated Markdown image URL during renumbering
        bad_img_md = tmp / "report.badimg.md"
        bad_img_md.write_text(
            good_md.read_text(encoding="utf-8").replace("assets/fig1-4-timeline.png", "assets/fig1-1-timeline.png"),
            encoding="utf-8",
        )
        rc, out, _ = run_compare([str(src_md), str(bad_img_md), "--mode", "surgical", "--tiers", "S,S,C", "--json"])
        data = json.loads(out) if out.strip() else {}
        img_flags = [f["detail"] for f in data.get("flags", []) if f["code"] == "REF_INTEGRITY_ISSUES"]
        if rc != 1 or not any("fig1-1-timeline.png" in d for d in img_flags):
            failures.append(f"T7 failed to catch mutated Markdown image URL (rc={rc}, flags={img_flags})")

    return failures


def main() -> int:
    struct_failures = check_structure_and_hygiene()
    func_failures = run_functional_tests()
    all_failures = struct_failures + func_failures

    if all_failures:
        print(f"VERIFY FAILED ({len(all_failures)} issue(s)):")
        for idx, item in enumerate(all_failures, 1):
            print(f"  {idx}. {item}")
        return 1

    print("VERIFY PASSED:")
    print(f"  - Structure, links, frontmatter, and zero-path/privacy hygiene: PASS ({len(REQUIRED_FILES)} files)")
    print("  - Synthetic functional controls (T1 profile, T2a/T2b .md/.docx PASS, T3-T7 red-flag guards): PASS (7/7)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
