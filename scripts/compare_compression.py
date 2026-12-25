#!/usr/bin/env python3
"""
compare_compression.py — Zero-dependency profiler & fidelity telemetry gate for
`doc-compression-skill` (supports .md, .txt, and .docx via Python stdlib only).

High-Fidelity Surgical Document Compression: Tao-of-Sailing (航道 Tao.S) and contributors | MIT

Usage:
  # Profile a single document before Step 1 blueprint drafting
  python3 compare_compression.py --profile <source_file> [--json]

  # Compare source vs. compressed candidate at Step 3 telemetry gate
  python3 compare_compression.py <source_file> <compressed_file> \
    [--mode surgical|schema|layered] \
    [--tiers S,S,B,A,C] \
    [--target-range 0.35-0.45] \
    [--allow-asset-drop] \
    [--json]

Exit codes:
  0 = All active guards passed (or --profile succeeded)
  1 = One or more red-flag guards triggered
  2 = CLI usage or unreadable-file error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
}

TIER_RANK = {"S": 4, "A": 3, "B": 2, "C": 1}

REF_HEADING_RE = re.compile(
    r"^(?:主要参考文献|参考文献|本章主要参考依据|参考依据|参考资料|References|Bibliography|Works Cited)\s*$",
    re.I,
)

CN_TOP_HEADING_RE = re.compile(
    r"^(?:第[一二三四五六七八九十百\d]+[章部分][\s：:、.]*|[一二三四五六七八九十]+、)"
)

FRONT_MATTER_HEADING_RE = re.compile(
    r"^(?:(?:执行摘要|摘要|内容摘要|前言|引言概述|目录)|(?:Executive\s+Summary|Abstract|Table\s+of\s+Contents|Contents)\b)",
    re.I,
)

CN_NUM_MAP = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}


def extract_chapter_number(title: str) -> Optional[int]:
    m = re.match(r"^第\s*(\d+)\s*[章部分]", title)
    if m:
        return int(m.group(1))
    m = re.match(r"^(?:第\s*)?([一二三四五六七八九十]+)(?:[章部分]|、)", title)
    if m:
        s = m.group(1)
        if s in CN_NUM_MAP:
            return CN_NUM_MAP[s]
        if s.startswith("十") and len(s) == 2 and s[1] in CN_NUM_MAP:
            return 10 + CN_NUM_MAP[s[1]]
    m = re.match(r"^(\d+)(?:\.(?!\d)|\s+)", title)
    if m:
        return int(m.group(1))
    m = re.match(r"^(?:Chapter|Part|Section)\s+(\d+)\b", title, re.I)
    if m:
        return int(m.group(1))
    return None


def is_prose_ref_sentence(txt: str) -> bool:
    """Return True if a line starting with 图/表/Figure/Table is body prose rather than a caption."""
    if txt.endswith(("。", "！", "？")):
        return True
    if re.match(
        r"^(?:图|表)\s*\d+\s*[-–.]\s*\d+\s*(?:直观|清晰|系统|分别|进一步|详细|汇总|展示|对比|给出|显示|列出|归纳|呈现|说明|表明|反映|描绘|刻画|所示|可见|中|为)",
        txt,
    ):
        return True
    if re.match(
        r"^(?:Figure|Fig\.?|Table)\s*\d+(?:[-.]\d+)?\s+(?:shows|illustrates|compares|summarizes|lists|presents|depicts|demonstrates|indicates|reports)\b",
        txt,
        re.I,
    ):
        return True
    return False

EN_TOP_HEADING_RE = re.compile(
    r"^(?:(?:Chapter|Part|Section)\s+\d+[\s:.-]+|\d+\.\s+[A-Z])"
)

# Domain-agnostic inflated framing / abstract buzzwords (Chinese + English)
CN_BUZZWORD_RE = re.compile(
    r"(?:显著|有效|系统性|全方位|深入|综上所述|总而言之|值得注意的是|需要指出的是|"
    r"赋能|闭环|抓手|痛点|矩阵|范式|态势|谱系|全景|顶层设计|生态|维度|链路)"
)
EN_BUZZWORD_RE = re.compile(
    r"\b(?:holistic|paradigm|synergy|synergistic|landscape|ecosystem|leverag(?:e|ing)|"
    r"streamlin(?:e|ing)|actionable|comprehensive|robust|seamless(?:ly)?|cutting-edge|"
    r"transformative|empower(?:ing)?|notably|importantly|in conclusion|overall)\b",
    re.I,
)

# Quantitative token density (numbers paired with units or percentages)
NUM_UNIT_RE = re.compile(
    r"\d+(?:\.\d+)?\s*(?:%|‰|MPa|kPa|Pa|GPa|kHz|MHz|Hz|r/min|rpm|μm|um|mm|cm|m|km|"
    r"℃|°C|K|L/min|mL/min|L/h|mL/r|cm3/rev|cm³/rev|kW|MW|W|ms|s|min|h|hr|hrs|yr|wk|"
    r"GB|MB|KB|TB|dB|g|kg|N·m|N|V|mV|A|mA|万元|元|USD|\$|篇|台|次|项|条|个|倍)"
)

# Caption & cross-reference patterns
CN_FIG_CAP_RE = re.compile(r"^(?:图)\s*(\d+)\s*[-–.]\s*(\d+)")
CN_TBL_CAP_RE = re.compile(r"^(?:表)\s*(\d+)\s*[-–.]\s*(\d+)")
EN_FIG_CAP_RE = re.compile(r"^(?:Figure|Fig\.?)\s*(\d+(?:[-.]\d+)?)", re.I)
EN_TBL_CAP_RE = re.compile(r"^(?:Table)\s*(\d+(?:[-.]\d+)?)", re.I)

CN_FIG_REF_RE = re.compile(r"(图\s*\d+\s*[-–.]\s*\d+)")
CN_TBL_REF_RE = re.compile(r"(表\s*\d+\s*[-–.]\s*\d+)")
EN_FIG_REF_RE = re.compile(r"\b((?:Figure|Fig\.?)\s*\d+(?:\.\d+)?)\b", re.I)
EN_TBL_REF_RE = re.compile(r"\b(Table\s*\d+(?:\.\d+)?)\b", re.I)

EXTERNAL_CITE_PREFIX_RE = re.compile(
    r"(?:引自|原文|文献|综述|见原|原书|参考|from\s+|in\s+Ref|et\s+al\.|等[（(]?\d{4}|20\d{2}\s*[年)）]?)\s*[^。；;\n]{0,24}$",
    re.I,
)

# Defensive meta-disclaimer & self-protective hedge patterns (prose-only)
DEFENSIVE_BLOCK_RE = re.compile(
    r"(?:工程边界提示|边界说明|核心科学边界|诚实边界声明|严守.{0,12}边界|"
    r"需严格区分以下|须严格区分以下|除第\s*\d+[–\-—]\d+\s*章已明确的边界|"
    r"Scope\s+Disclaimer|Boundary\s+Notice|Honest\s+Boundary|Important\s+Caveat)",
    re.I,
)
DEFENSIVE_PAREN_RE = re.compile(
    r"(?:[（(]\s*(?:注|核查注|注意|边界|并非|严禁|不代表|未标定|未验证)[^）)\n]{4,}[）)]|"
    r"\(\s*(?:Note|Caveat|Disclaimer|Boundary)\s*:[^)\n]{8,}\))",
    re.I,
)
CN_DEFENSIVE_HEDGE_RE = re.compile(
    r"(?:严禁|绝非|不可混同|互不混同|不可直接|不能直接|尚未直接构成|并非互斥|"
    r"两位不同|诚实边界|工程边界|未标定|未验证|未开展.{0,8}测试|核查注|不作为.{0,10}依据|"
    r"切忌|混为一谈|未引用统一|严禁外推|严禁拼接)"
)
EN_DEFENSIVE_HEDGE_RE = re.compile(
    r"\b(?:strictly\s+(?:prohibited|forbidden)|must\s+not\s+be\s+conflated|"
    r"does\s+not\s+constitute|not\s+mutually\s+exclusive|honest\s+boundar(?:y|ies)|"
    r"uncalibrated\s+demonstration|not\s+yet\s+(?:validated|tested)|distinct\s+researchers?|"
    r"cannot\s+be\s+directly\s+extrapolated|caveat\s*:|disclaimer\s*:)\b",
    re.I,
)
BIB_ENTRY_RE = re.compile(r"^\s*(?:\[(\d+)\]|(\d+)[.、)])\s+(.+)$")


@dataclass
class DocItem:
    kind: str  # 'p' | 'tbl'
    text: str
    level: Optional[int] = None
    style: str = ""
    images: int = 0
    rows: int = 0
    cols: int = 0


@dataclass
class SectionStats:
    title: str
    is_ref_section: bool = False
    total_chars: int = 0
    pure_body_chars: int = 0
    ref_chars: int = 0
    prose_chars: int = 0
    table_chars: int = 0
    paragraphs: int = 0
    tables: int = 0
    figures: int = 0
    items: List[DocItem] = field(default_factory=list, repr=False)


def clean_char_len(text: str) -> int:
    return len(re.sub(r"\s+", "", text))


def strip_md_syntax(text: str) -> str:
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[*_`~]+", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    return text.strip()


def parse_docx(path: Path) -> List[DocItem]:
    items: List[DocItem] = []
    with zipfile.ZipFile(path) as zf:
        xml_bytes = zf.read("word/document.xml")
    root = ET.fromstring(xml_bytes)
    body = root.find("w:body", NS)
    if body is None:
        return items

    def get_p_text(p_elem: ET.Element) -> str:
        parts: List[str] = []
        for elem in p_elem.iter():
            tag = elem.tag.split("}")[-1]
            if tag == "t" and elem.text:
                parts.append(elem.text)
            elif tag == "tab":
                parts.append("\t")
            elif tag == "br":
                parts.append("\n")
        return "".join(parts).strip()

    def get_p_style_level(p_elem: ET.Element) -> Tuple[str, Optional[int]]:
        ppr = p_elem.find("w:pPr", NS)
        if ppr is None:
            return "", None
        ps = ppr.find("w:pStyle", NS)
        style = ps.attrib.get(f"{{{NS['w']}}}val", "") if ps is not None else ""
        ol = ppr.find("w:outlineLvl", NS)
        lvl: Optional[int] = None
        if ol is not None:
            try:
                lvl = int(ol.attrib.get(f"{{{NS['w']}}}val", "")) + 1
            except ValueError:
                lvl = None
        if lvl is None:
            m = re.match(r"(?:Heading|标题)\s*(\d+)", style, re.I)
            if m:
                lvl = int(m.group(1))
        return style, lvl

    def count_images(elem: ET.Element) -> int:
        return len(elem.findall(".//w:drawing", NS)) + len(elem.findall(".//w:pict", NS))

    for child in body:
        tag = child.tag.split("}")[-1]
        if tag == "p":
            txt = get_p_text(child)
            style, lvl = get_p_style_level(child)
            imgs = count_images(child)
            if txt or imgs:
                items.append(DocItem(kind="p", text=txt, level=lvl, style=style, images=imgs))
        elif tag == "tbl":
            rows_data: List[List[str]] = []
            for tr in child.findall("w:tr", NS):
                row_cells: List[str] = []
                for tc in tr.findall("w:tc", NS):
                    c_texts = [get_p_text(p) for p in tc.findall(".//w:p", NS)]
                    row_cells.append(" / ".join(t for t in c_texts if t))
                rows_data.append(row_cells)
            tbl_txt = "\n".join(" | ".join(r) for r in rows_data)
            items.append(
                DocItem(
                    kind="tbl",
                    text=tbl_txt,
                    images=count_images(child),
                    rows=len(rows_data),
                    cols=max((len(r) for r in rows_data), default=0),
                )
            )
    return items


def parse_markdown(path: Path) -> List[DocItem]:
    raw = path.read_text(encoding="utf-8")
    lines = raw.splitlines()
    items: List[DocItem] = []

    # Determine whether H1 or H2 serves as top-level section heading
    h1_count = sum(1 for ln in lines if re.match(r"^#\s+\S", ln))
    h2_count = sum(1 for ln in lines if re.match(r"^##\s+\S", ln))
    top_md_level = 2 if (h1_count <= 1 and h2_count >= 2) else 1

    in_code = False
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.strip().startswith("```"):
            in_code = not in_code
            i += 1
            continue
        if in_code:
            i += 1
            continue

        # Detect Markdown table block
        if "|" in ln and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", lines[i + 1]):
            tbl_lines = [ln]
            i += 2  # skip separator
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                tbl_lines.append(lines[i])
                i += 1
            cleaned_rows = []
            max_cols = 0
            for tl in tbl_lines:
                cells = [strip_md_syntax(c.strip()) for c in tl.strip().strip("|").split("|")]
                max_cols = max(max_cols, len(cells))
                cleaned_rows.append(" | ".join(cells))
            items.append(
                DocItem(
                    kind="tbl",
                    text="\n".join(cleaned_rows),
                    rows=len(cleaned_rows),
                    cols=max_cols,
                )
            )
            continue

        stripped = ln.strip()
        if not stripped:
            i += 1
            continue

        hm = re.match(r"^(#{1,6})\s+(.+)$", stripped)
        if hm:
            raw_lvl = len(hm.group(1))
            # If H2 is the chapter level, H1 is the document title (front matter, level=0)
            norm_lvl = 0 if (top_md_level == 2 and raw_lvl == 1) else max(1, raw_lvl - top_md_level + 1)
            txt = strip_md_syntax(hm.group(2))
            items.append(DocItem(kind="p", text=txt, level=norm_lvl, style=f"H{raw_lvl}"))
            i += 1
            continue

        imgs = len(re.findall(r"!\[[^\]]*\]\([^)]+\)", stripped)) + len(re.findall(r"<img\b", stripped, re.I))
        txt = strip_md_syntax(stripped)
        if txt or imgs:
            items.append(DocItem(kind="p", text=txt, level=None, images=imgs))
        i += 1

    return items


def load_doc_items(path: Path) -> List[DocItem]:
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")
    suf = path.suffix.lower()
    if suf == ".docx":
        return parse_docx(path)
    return parse_markdown(path)


def is_top_level_heading(item: DocItem) -> bool:
    if item.kind != "p" or not item.text:
        return False
    if REF_HEADING_RE.match(item.text) and item.level == 1:
        return True
    if item.level == 1 and len(item.text) <= 90:
        return True
    if item.level is None and len(item.text) <= 65:
        if CN_TOP_HEADING_RE.match(item.text) and not re.search(r"[。！？；;]", item.text):
            return True
    return False


def segment_sections(items: List[DocItem]) -> List[SectionStats]:
    sections: List[SectionStats] = []
    current = SectionStats(title="(Front Matter / Opening)")
    in_local_ref_block = False

    for it in items:
        if is_top_level_heading(it):
            if current.items:
                sections.append(current)
            is_ref_sec = bool(REF_HEADING_RE.match(it.text))
            current = SectionStats(title=it.text, is_ref_section=is_ref_sec)
            in_local_ref_block = is_ref_sec
            current.items.append(it)
            c = clean_char_len(it.text)
            current.total_chars += c
            if is_ref_sec:
                current.ref_chars += c
            else:
                current.pure_body_chars += c
                current.prose_chars += c
                current.paragraphs += 1
            continue

        # Detect chapter-end reference sub-blocks (e.g. "本章主要参考依据")
        if it.kind == "p" and REF_HEADING_RE.match(it.text):
            in_local_ref_block = True
        elif it.kind == "p" and it.level in (1, 2) and not REF_HEADING_RE.match(it.text):
            in_local_ref_block = False

        current.items.append(it)
        c = clean_char_len(it.text)
        current.total_chars += c
        current.figures += it.images

        if in_local_ref_block or current.is_ref_section:
            current.ref_chars += c
        else:
            current.pure_body_chars += c
            if it.kind == "p":
                current.prose_chars += c
                if it.text:
                    current.paragraphs += 1
            else:
                current.table_chars += c
                current.tables += 1

    if current.items:
        sections.append(current)
    return sections


def get_pure_body_text(sections: List[SectionStats], include_tables: bool = True) -> str:
    chunks: List[str] = []
    for sec in sections:
        if sec.is_ref_section:
            continue
        in_ref = False
        for it in sec.items:
            if it.kind == "p" and REF_HEADING_RE.match(it.text):
                in_ref = True
                continue
            if it.kind == "p" and it.level in (1, 2) and not REF_HEADING_RE.match(it.text):
                in_ref = False
            if not in_ref and it.text:
                if include_tables or it.kind == "p":
                    chunks.append(it.text)
    return "\n".join(chunks)


def compute_defensive_metrics(sections: List[SectionStats]) -> Dict[str, float]:
    """Measure prose-only defensive disclaimers & hedges (excludes factual table cells)."""
    prose = get_pure_body_text(sections, include_tables=False)
    cjk = is_cjk_dominant(prose)
    unit_scale = 10000.0 if cjk else 1000.0
    denom = float(clean_char_len(prose)) if cjk else float(max(1, len(re.findall(r"\S+", prose))))
    denom = max(1.0, denom)

    blocks = len(DEFENSIVE_BLOCK_RE.findall(prose))
    parens = len(DEFENSIVE_PAREN_RE.findall(prose))
    hedges = (
        len(CN_DEFENSIVE_HEDGE_RE.findall(prose))
        if cjk
        else len(EN_DEFENSIVE_HEDGE_RE.findall(prose))
    )
    return {
        "disclaimer_blocks": blocks,
        "defensive_parentheticals": parens,
        "prose_defensive_hedges": hedges,
        "prose_defensive_density": round(hedges / denom * unit_scale, 2),
        "density_unit": "per_10k_chars" if cjk else "per_1k_words",
    }


def check_bibliography_closure(sections: List[SectionStats]) -> Dict[str, object]:
    """Detect uncited orphaned entries in chapter-end or document-end reference lists."""
    full_body = get_pure_body_text(sections, include_tables=True)
    numeric_orphans: List[str] = []
    author_year_orphans: List[str] = []

    def check_entries(scope_label: str, body_text: str, ref_lines: List[str]) -> None:
        parsed_entries = []
        for ln in ref_lines:
            m = BIB_ENTRY_RE.match(ln)
            if m:
                parsed_entries.append((bool(m.group(1)), m.group(1) or m.group(2), m.group(3).strip()))
        if not parsed_entries:
            return
        max_num = max(int(num) for _, num, _ in parsed_entries)
        entries_use_brackets = any(is_brk for is_brk, _, _ in parsed_entries)
        # Count valid bracketed citation numbers in body (ignore math intervals like [10, 390] μm)
        cited_nums: Set[int] = set()
        for bm in re.finditer(r"\[(\d+(?:\s*[-–,]\s*\d+)*)\](?!\s*(?:(?:μm|um|mm|cm|m|MPa|kPa|Hz|kHz|s|h|ms|L/min)\b|%|°C|℃))", body_text):
            for tok in re.findall(r"\d+", bm.group(1)):
                val = int(tok)
                if 1 <= val <= max_num:
                    cited_nums.add(val)
        uses_numeric = entries_use_brackets or (len(cited_nums) >= min(2, len(parsed_entries)))

        for _, num_str, entry_txt in parsed_entries:
            if uses_numeric and num_str:
                if int(num_str) in cited_nums:
                    continue
                numeric_orphans.append(f"Uncited numeric ref [{num_str}] in [{scope_label[:26]}]: {entry_txt[:45]}")
                continue

            # Otherwise check author surname + year presence in body_text
            years = re.findall(r"\b(?:19|20)\d{2}\b", entry_txt)
            cn_author = re.match(r"^([\u4e00-\u9fff]{2,4})", entry_txt)
            en_author = re.match(r"^([A-Z][a-zA-Z\-]{1,18})\b", entry_txt)
            cited = False
            if cn_author and cn_author.group(1) in body_text:
                cited = True
            elif en_author and re.search(rf"\b{re.escape(en_author.group(1))}\b", body_text):
                cited = True
            elif years and any(y in body_text for y in years) and not (cn_author or en_author):
                cited = True
            if not cited and not cn_author and not en_author:
                cited = True
            if not cited:
                author_year_orphans.append(
                    f"Potentially uncited ref #{num_str} in [{scope_label[:26]}]: {entry_txt[:48]}"
                )

    for sec in sections:
        if sec.is_ref_section:
            ref_lines = [it.text for it in sec.items if it.kind == "p" and it.text and not REF_HEADING_RE.match(it.text)]
            check_entries(sec.title, full_body, ref_lines)
            continue

        sec_body_parts: List[str] = []
        sec_ref_lines: List[str] = []
        in_ref = False
        for it in sec.items:
            if it.kind == "p" and REF_HEADING_RE.match(it.text):
                in_ref = True
                continue
            if it.kind == "p" and it.level in (1, 2) and not REF_HEADING_RE.match(it.text):
                in_ref = False
            if in_ref and it.kind == "p" and it.text:
                sec_ref_lines.append(it.text)
            elif not in_ref and it.text:
                sec_body_parts.append(it.text)
        if sec_ref_lines:
            # Skip blanket check if ref block explicitly states it serves as background reading / umbrella sources
            check_entries(sec.title, "\n".join(sec_body_parts), sec_ref_lines)

    return {
        "numeric_orphans": numeric_orphans,
        "author_year_orphan_candidates": author_year_orphans,
    }


def is_cjk_dominant(text: str) -> bool:
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    latin = len(re.findall(r"[A-Za-z]", text))
    return cjk >= latin * 0.4


def extract_shingles(text: str, cjk: bool, size: int) -> Set[str]:
    if cjk:
        compact = re.sub(r"\s+", "", text)
        return {compact[i : i + size] for i in range(max(0, len(compact) - size + 1))}
    words = re.findall(r"[A-Za-z0-9_]+", text.lower())
    return {" ".join(words[i : i + size]) for i in range(max(0, len(words) - size + 1))}


def compute_overlap_metrics(src_text: str, cmp_text: str) -> Dict[str, float]:
    cjk = is_cjk_dominant(src_text)
    s_short, s_long = (8, 15) if cjk else (4, 7)

    src_s = extract_shingles(src_text, cjk, s_short)
    cmp_s = extract_shingles(cmp_text, cjk, s_short)
    src_l = extract_shingles(src_text, cjk, s_long)
    cmp_l = extract_shingles(cmp_text, cjk, s_long)

    short_overlap = len(cmp_s & src_s) / max(1, len(cmp_s))
    long_overlap = len(cmp_l & src_l) / max(1, len(cmp_l))

    src_compact = re.sub(r"\s+", "", src_text).lower()
    min_sent_len = 18 if cjk else 40
    split_pat = r"[。！？\n]+" if cjk else r"(?<=[.!?])\s+|\n+"
    sents = [s.strip() for s in re.split(split_pat, cmp_text) if len(s.strip()) >= min_sent_len]

    exact_hits = 0
    high_hits = 0
    for s in sents:
        if re.sub(r"\s+", "", s).lower() in src_compact:
            exact_hits += 1
            high_hits += 1
            continue
        ss = extract_shingles(s, cjk, s_short)
        if ss and (len(ss & src_s) / len(ss)) >= 0.5:
            high_hits += 1

    return {
        "script_mode": "cjk" if cjk else "latin",
        "short_shingle_size": s_short,
        "long_shingle_size": s_long,
        "short_shingle_overlap": round(short_overlap, 4),
        "long_shingle_overlap": round(long_overlap, 4),
        "sentences_checked": len(sents),
        "exact_sentence_ratio": round(exact_hits / max(1, len(sents)), 4),
        "high_overlap_sentence_ratio": round(high_hits / max(1, len(sents)), 4),
    }


def compute_density_metrics(text: str) -> Dict[str, float]:
    cjk = is_cjk_dominant(text)
    unit_scale = 10000.0 if cjk else 1000.0
    denom = float(clean_char_len(text)) if cjk else float(max(1, len(re.findall(r"\S+", text))))
    denom = max(1.0, denom)

    buzz = len(CN_BUZZWORD_RE.findall(text)) if cjk else len(EN_BUZZWORD_RE.findall(text))
    nums = len(NUM_UNIT_RE.findall(text))
    semicolons = text.count("；") + text.count(";")
    slashes = len(re.findall(r"(?<!http:)(?<!https:)/", text))

    return {
        "buzzword_count": buzz,
        "buzzword_density": round(buzz / denom * unit_scale, 2),
        "numeric_unit_count": nums,
        "numeric_unit_density": round(nums / denom * unit_scale, 2),
        "packing_punct_density": round((semicolons + slashes) / denom * unit_scale, 2),
        "density_unit": "per_10k_chars" if cjk else "per_1k_words",
    }


def normalize_ref_label(raw: str) -> str:
    s = re.sub(r"\s+", "", raw)
    s = s.replace("–", "-").replace("—", "-")
    s = re.sub(r"^Fig\.?", "Figure", s, flags=re.I)
    return s


def extract_markdown_image_urls(path: Path) -> List[str]:
    """Extract Markdown and HTML image URLs outside fenced code blocks."""
    if path.suffix.lower() == ".docx":
        return []
    urls: List[str] = []
    in_code = False
    for ln in path.read_text(encoding="utf-8").splitlines():
        if ln.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        for m in re.finditer(r"!\[[^\]]*\]\(([^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\)", ln):
            urls.append(m.group(1).strip())
        for m in re.finditer(r"<img\b[^>]*\bsrc=[\"']([^\"']+)[\"']", ln, re.I):
            urls.append(m.group(1).strip())
    return urls


def check_image_url_integrity(src_path: Path, cmp_path: Path) -> List[str]:
    """Flag compressed Markdown image URLs that disappeared from source and do not exist on disk."""
    if src_path.suffix.lower() == ".docx" or cmp_path.suffix.lower() == ".docx":
        return []
    src_urls = set(extract_markdown_image_urls(src_path))
    cmp_urls = extract_markdown_image_urls(cmp_path)
    if not src_urls or not cmp_urls:
        return []
    issues: List[str] = []
    seen_bad: Set[str] = set()
    for url in cmp_urls:
        if url in src_urls or url in seen_bad:
            continue
        if re.match(r"^(?:https?://|data:)", url, re.I):
            continue
        resolved = (cmp_path.parent / url).resolve()
        if not resolved.is_file():
            seen_bad.add(url)
            issues.append(
                f"Image URL not present in source and missing on disk: '{url}' "
                f"(check for accidental filename rename during figure renumbering)"
            )
    return issues


def check_reference_integrity(sections: List[SectionStats]) -> Dict[str, object]:
    defined_figs: Dict[str, int] = {}
    defined_tbls: Dict[str, int] = {}
    issues: List[str] = []

    fig_seq: Dict[str, List[int]] = {}
    tbl_seq: Dict[str, List[int]] = {}

    first_numbered_idx = next(
        (idx for idx, s in enumerate(sections) if not s.is_ref_section and extract_chapter_number(s.title) is not None),
        None,
    )

    chapter_idx = 0
    for sec_idx, sec in enumerate(sections):
        if sec.is_ref_section:
            continue
        is_front = (
            sec.title.startswith("(Front Matter")
            or bool(FRONT_MATTER_HEADING_RE.match(sec.title))
            or (first_numbered_idx is not None and sec_idx < first_numbered_idx)
        )
        explicit_num = extract_chapter_number(sec.title)
        if not is_front:
            chapter_idx = explicit_num if explicit_num is not None else (chapter_idx + 1)

        for it in sec.items:
            if it.kind != "p" or not it.text:
                continue
            txt = it.text.strip()
            # Caption detection (short non-prose line starting with 图/表/Figure/Table)
            if len(txt) <= 130 and not is_prose_ref_sentence(txt):
                m_cf = CN_FIG_CAP_RE.match(txt)
                if m_cf:
                    chap_num, seq_num = m_cf.group(1), int(m_cf.group(2))
                    lbl = f"图{chap_num}-{seq_num}"
                    if lbl in defined_figs:
                        issues.append(f"Duplicate figure caption: {lbl}")
                    defined_figs[lbl] = chapter_idx
                    fig_seq.setdefault(chap_num, []).append(seq_num)
                    if not is_front and chapter_idx > 0 and int(chap_num) != chapter_idx:
                        issues.append(f"Figure prefix mismatch: {lbl} appears in chapter #{chapter_idx} ({sec.title[:24]})")
                m_ct = CN_TBL_CAP_RE.match(txt)
                if m_ct:
                    chap_num, seq_num = m_ct.group(1), int(m_ct.group(2))
                    lbl = f"表{chap_num}-{seq_num}"
                    if lbl in defined_tbls:
                        issues.append(f"Duplicate table caption: {lbl}")
                    defined_tbls[lbl] = chapter_idx
                    tbl_seq.setdefault(chap_num, []).append(seq_num)
                    if not is_front and chapter_idx > 0 and int(chap_num) != chapter_idx:
                        issues.append(f"Table prefix mismatch: {lbl} appears in chapter #{chapter_idx} ({sec.title[:24]})")
                m_ef = EN_FIG_CAP_RE.match(txt)
                if m_ef and not m_cf:
                    lbl = normalize_ref_label(f"Figure{m_ef.group(1)}")
                    defined_figs[lbl] = chapter_idx
                m_et = EN_TBL_CAP_RE.match(txt)
                if m_et and not m_ct:
                    lbl = normalize_ref_label(f"Table{m_et.group(1)}")
                    defined_tbls[lbl] = chapter_idx

    # Sequence gap checks
    for chap, nums in fig_seq.items():
        expected = list(range(1, len(nums) + 1))
        if nums != expected:
            issues.append(f"Non-sequential figure captions in ch.{chap}: found {nums}, expected {expected}")
    for chap, nums in tbl_seq.items():
        expected = list(range(1, len(nums) + 1))
        if nums != expected:
            issues.append(f"Non-sequential table captions in ch.{chap}: found {nums}, expected {expected}")

    # Dangling cross-reference checks in body prose
    dangling: Set[str] = set()
    for sec in sections:
        if sec.is_ref_section:
            continue
        in_ref = False
        for it in sec.items:
            if it.kind == "p" and REF_HEADING_RE.match(it.text):
                in_ref = True
                continue
            if in_ref or not it.text:
                continue
            txt = it.text
            # Skip caption line itself
            if it.kind == "p" and len(txt) <= 130 and not is_prose_ref_sentence(txt) and (
                CN_FIG_CAP_RE.match(txt) or CN_TBL_CAP_RE.match(txt) or EN_FIG_CAP_RE.match(txt) or EN_TBL_CAP_RE.match(txt)
            ):
                continue
            for pat, defined_map in [
                (CN_FIG_REF_RE, defined_figs),
                (CN_TBL_REF_RE, defined_tbls),
                (EN_FIG_REF_RE, defined_figs),
                (EN_TBL_REF_RE, defined_tbls),
            ]:
                if not defined_map:
                    continue
                for m in pat.finditer(txt):
                    prefix = txt[max(0, m.start() - 32) : m.start()]
                    if EXTERNAL_CITE_PREFIX_RE.search(prefix):
                        continue
                    lbl = normalize_ref_label(m.group(1))
                    if lbl not in defined_map:
                        dangling.add(f"Dangling reference '{m.group(1)}' in [{sec.title[:24]}]")

    issues.extend(sorted(dangling))
    return {
        "defined_figures": len(defined_figs),
        "defined_tables": len(defined_tbls),
        "issues": issues,
    }


def content_sections(sections: List[SectionStats]) -> List[SectionStats]:
    non_ref = [s for s in sections if not s.is_ref_section and not s.title.startswith("(Front Matter")]
    # When numbered chapters exist, skip ANY unnumbered front-matter section appearing before chapter 1
    first_num_pos = next((i for i, s in enumerate(non_ref) if extract_chapter_number(s.title) is not None), None)
    if first_num_pos is not None:
        trimmed = non_ref[first_num_pos:]
        filtered = [
            s
            for s in trimmed
            if not (extract_chapter_number(s.title) is None and FRONT_MATTER_HEADING_RE.match(s.title))
        ]
        if filtered:
            return filtered
    return non_ref


def print_profile(path: Path, sections: List[SectionStats], as_json: bool) -> int:
    total_chars = sum(s.total_chars for s in sections)
    pure_body = sum(s.pure_body_chars for s in sections)
    ref_chars = sum(s.ref_chars for s in sections)
    total_tbls = sum(s.tables for s in sections)
    total_figs = sum(s.figures for s in sections)
    mapped = content_sections(sections)
    tier_slot_by_id = {id(s): idx for idx, s in enumerate(mapped, 1)}

    payload = {
        "file": str(path),
        "total_chars": total_chars,
        "pure_body_chars": pure_body,
        "ref_chars": ref_chars,
        "tables": total_tbls,
        "figures": total_figs,
        "expected_tiers_count": len(mapped),
        "sections": [
            {
                "title": s.title,
                "tier_slot": tier_slot_by_id.get(id(s)),
                "is_ref_section": s.is_ref_section,
                "pure_body_chars": s.pure_body_chars,
                "ref_chars": s.ref_chars,
                "paragraphs": s.paragraphs,
                "tables": s.tables,
                "figures": s.figures,
            }
            for s in sections
        ],
    }
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"=== DOCUMENT PROFILE: {path.name} ===")
    print(
        f"Total chars: {total_chars:,} | Pure body: {pure_body:,} | References: {ref_chars:,} "
        f"| Tables: {total_tbls} | Figures: {total_figs}"
    )
    print("\nTop-level sections:")
    for idx, s in enumerate(sections, 1):
        slot = tier_slot_by_id.get(id(s))
        if slot is not None:
            tag = f"[tier #{slot}]"
        elif s.is_ref_section:
            tag = "[skip:ref]"
        else:
            tag = "[skip:front]"
        print(
            f"  {idx:2d}. {tag:<12} {s.title[:48]:<48} | body={s.pure_body_chars:6,d} | ref={s.ref_chars:5,d} "
            f"| paras={s.paragraphs:3d} | tbl={s.tables:2d} | fig={s.figures:2d}"
        )
    sample_tiers = ",".join(["S"] * min(2, len(mapped)) + ["A"] * max(0, len(mapped) - 2))
    print(f"\nExpected --tiers count: {len(mapped)} (maps to [tier #1]..[tier #{len(mapped)}], e.g. --tiers {sample_tiers})")
    return 0


def parse_target_range(raw: Optional[str]) -> Optional[Tuple[float, float]]:
    if not raw:
        return None
    m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*%?\s*[-–:,]\s*(\d+(?:\.\d+)?)\s*%?\s*$", raw)
    if not m:
        raise ValueError(f"invalid --target-range '{raw}'; expected e.g. 0.35-0.45 or 35%-45%")
    lo, hi = float(m.group(1)), float(m.group(2))
    if lo > 1.0 or hi > 1.0:
        lo, hi = lo / 100.0, hi / 100.0
    if not (0.0 < lo <= hi <= 1.0):
        raise ValueError(f"--target-range bounds out of (0, 1]: {lo}-{hi}")
    return lo, hi


def run_compare(
    src_path: Path,
    cmp_path: Path,
    mode: str,
    tiers_raw: Optional[str],
    target_range_raw: Optional[str],
    allow_asset_drop: bool,
    as_json: bool,
) -> int:
    src_secs = segment_sections(load_doc_items(src_path))
    cmp_secs = segment_sections(load_doc_items(cmp_path))

    src_content = content_sections(src_secs)
    cmp_content = content_sections(cmp_secs)

    tiers: List[str] = []
    if tiers_raw:
        tiers = [t.strip().upper() for t in tiers_raw.split(",") if t.strip()]
        invalid = [t for t in tiers if t not in TIER_RANK]
        if invalid:
            print(f"ERROR: invalid tier(s) {invalid}; expected S, A, B, or C", file=sys.stderr)
            return 2

    target_range = parse_target_range(target_range_raw)

    src_pure_total = sum(s.pure_body_chars for s in src_secs)
    cmp_pure_total = sum(s.pure_body_chars for s in cmp_secs)
    overall_retention = cmp_pure_total / max(1, src_pure_total)

    src_text = get_pure_body_text(src_secs)
    cmp_text = get_pure_body_text(cmp_secs)

    overlap = compute_overlap_metrics(src_text, cmp_text)
    src_density = compute_density_metrics(src_text)
    cmp_density = compute_density_metrics(cmp_text)
    src_defensive = compute_defensive_metrics(src_secs)
    cmp_defensive = compute_defensive_metrics(cmp_secs)
    ref_check = check_reference_integrity(cmp_secs)
    img_url_issues = check_image_url_integrity(src_path, cmp_path)
    if img_url_issues:
        ref_check["issues"].extend(img_url_issues)
    bib_check = check_bibliography_closure(cmp_secs)

    # Align content sections by ordinal
    section_rows = []
    max_n = max(len(src_content), len(cmp_content))
    for i in range(max_n):
        s_sec = src_content[i] if i < len(src_content) else None
        c_sec = cmp_content[i] if i < len(cmp_content) else None
        tier = tiers[i] if i < len(tiers) else "-"
        s_body = s_sec.pure_body_chars if s_sec else 0
        c_body = c_sec.pure_body_chars if c_sec else 0
        ret = (c_body / s_body) if s_body > 0 else 0.0
        section_rows.append(
            {
                "index": i + 1,
                "tier": tier,
                "source_title": s_sec.title if s_sec else "(missing)",
                "compressed_title": c_sec.title if c_sec else "(removed)",
                "source_body_chars": s_body,
                "compressed_body_chars": c_body,
                "retention": round(ret, 4),
                "source_tables": s_sec.tables if s_sec else 0,
                "compressed_tables": c_sec.tables if c_sec else 0,
                "source_figures": s_sec.figures if s_sec else 0,
                "compressed_figures": c_sec.figures if c_sec else 0,
            }
        )

    flags: List[Dict[str, str]] = []
    notes: List[str] = []

    # Guard 1: PRIORITY_INVERSION
    if tiers:
        for a in section_rows:
            if a["tier"] not in TIER_RANK or a["source_body_chars"] == 0:
                continue
            if a["tier"] == "C" and a["retention"] > 0.35:
                flags.append(
                    {
                        "code": "PRIORITY_INVERSION",
                        "detail": (
                            f"C-tier section #{a['index']} ({a['compressed_title'][:28]}) retained "
                            f"{a['retention']*100:.1f}% (> 35% cap)."
                        ),
                    }
                )
            for b in section_rows:
                if b["tier"] not in TIER_RANK or b["source_body_chars"] == 0:
                    continue
                if TIER_RANK[b["tier"]] < TIER_RANK[a["tier"]] and (b["retention"] - a["retention"]) > 0.10:
                    flags.append(
                        {
                            "code": "PRIORITY_INVERSION",
                            "detail": (
                                f"Lower-tier {b['tier']} section #{b['index']} ({b['retention']*100:.1f}%) "
                                f"exceeded higher-tier {a['tier']} section #{a['index']} ({a['retention']*100:.1f}%) "
                                f"by +{(b['retention']-a['retention'])*100:.1f} pp."
                            ),
                        }
                    )

    # Guard 1b: TARGET_RANGE_MISS (when --target-range is supplied)
    if target_range is not None:
        lo, hi = target_range
        if not (lo <= overall_retention <= hi):
            flags.append(
                {
                    "code": "TARGET_RANGE_MISS",
                    "detail": (
                        f"Overall pure-body retention {overall_retention*100:.1f}% fell outside "
                        f"requested target range {lo*100:.1f}%–{hi*100:.1f}%."
                    ),
                }
            )

    # Guard 2: REWRITE_DRIFT
    if mode == "surgical":
        if overlap["short_shingle_overlap"] < 0.65 or overlap["high_overlap_sentence_ratio"] < 0.70:
            flags.append(
                {
                    "code": "REWRITE_DRIFT",
                    "detail": (
                        f"Surgical mode expects >=65% shingle overlap and >=70% high-overlap sentences; "
                        f"got {overlap['short_shingle_overlap']*100:.1f}% / "
                        f"{overlap['high_overlap_sentence_ratio']*100:.1f}% (indicates global abstractive rewriting)."
                    ),
                }
            )
    elif mode == "layered":
        if overlap["short_shingle_overlap"] < 0.45:
            flags.append(
                {
                    "code": "REWRITE_DRIFT",
                    "detail": (
                        f"Layered index mode expects >=45% verbatim anchor/heading overlap; "
                        f"got {overlap['short_shingle_overlap']*100:.1f}%."
                    ),
                }
            )

    # Guard 3: BUZZWORD_INFLATION & TELEGRAPHIC_OVERLOAD
    if src_density["buzzword_density"] > 0:
        buzz_delta = (cmp_density["buzzword_density"] - src_density["buzzword_density"]) / src_density["buzzword_density"]
        if buzz_delta > 0.15:
            flags.append(
                {
                    "code": "BUZZWORD_INFLATION",
                    "detail": (
                        f"Abstract buzzword density rose +{buzz_delta*100:.1f}% "
                        f"({src_density['buzzword_density']} -> {cmp_density['buzzword_density']} "
                        f"{cmp_density['density_unit']})."
                    ),
                }
            )
    elif cmp_density["buzzword_count"] >= 4 and cmp_density["buzzword_density"] >= 15.0:
        flags.append(
            {
                "code": "BUZZWORD_INFLATION",
                "detail": (
                    f"Source had 0 abstract buzzwords but compressed text injected {cmp_density['buzzword_count']} "
                    f"({cmp_density['buzzword_density']} {cmp_density['density_unit']})."
                ),
            }
        )

    if src_density["numeric_unit_density"] > 0 and cmp_density["numeric_unit_count"] >= 15:
        num_delta = (
            cmp_density["numeric_unit_density"] - src_density["numeric_unit_density"]
        ) / src_density["numeric_unit_density"]
        punct_delta = (
            (cmp_density["packing_punct_density"] - src_density["packing_punct_density"])
            / max(1.0, src_density["packing_punct_density"])
        )
        # Pure verbatim pruning (exact_sentence_ratio >= 0.75) cannot create telegraphic rewriting
        if mode == "surgical" and overlap["exact_sentence_ratio"] < 0.75 and (num_delta > 0.18 or punct_delta > 0.40):
            flags.append(
                {
                    "code": "TELEGRAPHIC_OVERLOAD",
                    "detail": (
                        f"Parameter/punctuation cramming jumped sharply "
                        f"(numeric density {num_delta*100:+.1f}%, semicolon/slash density {punct_delta*100:+.1f}%)."
                    ),
                }
            )

    # Guard 3b: DEFENSIVE_CONCENTRATION (prose-only disclaimers & self-protective hedges)
    if cmp_defensive["disclaimer_blocks"] > src_defensive["disclaimer_blocks"]:
        flags.append(
            {
                "code": "DEFENSIVE_CONCENTRATION",
                "detail": (
                    f"Explicit disclaimer/boundary blocks increased during compression "
                    f"({src_defensive['disclaimer_blocks']} -> {cmp_defensive['disclaimer_blocks']})."
                ),
            }
        )
    elif overall_retention < 0.65 and cmp_defensive["disclaimer_blocks"] >= 4:
        flags.append(
            {
                "code": "DEFENSIVE_CONCENTRATION",
                "detail": (
                    f"{cmp_defensive['disclaimer_blocks']} explicit disclaimer blocks survived "
                    f"at {overall_retention*100:.1f}% retention (prune bureaucratic caveat boxes)."
                ),
            }
        )

    if src_defensive["prose_defensive_density"] > 0 and cmp_defensive["prose_defensive_hedges"] >= 10:
        def_delta = (
            cmp_defensive["prose_defensive_density"] - src_defensive["prose_defensive_density"]
        ) / src_defensive["prose_defensive_density"]
        if def_delta > 0.20:
            flags.append(
                {
                    "code": "DEFENSIVE_CONCENTRATION",
                    "detail": (
                        f"Prose defensive-hedge density rose +{def_delta*100:.1f}% "
                        f"({src_defensive['prose_defensive_density']} -> {cmp_defensive['prose_defensive_density']} "
                        f"{cmp_defensive['density_unit']}); separate claim-defining bounds from defensive disclaimers."
                    ),
                }
            )

    if (
        src_defensive["defensive_parentheticals"] > 0
        and cmp_defensive["defensive_parentheticals"] >= 5
        and (cmp_defensive["defensive_parentheticals"] / src_defensive["defensive_parentheticals"])
        > (overall_retention + 0.25)
    ):
        flags.append(
            {
                "code": "DEFENSIVE_CONCENTRATION",
                "detail": (
                    f"Defensive parenthetical notes concentrated ({cmp_defensive['defensive_parentheticals']}/"
                    f"{src_defensive['defensive_parentheticals']} kept at {overall_retention*100:.1f}% body retention)."
                ),
            }
        )

    # Guard 4: EVIDENCE_ASSET_LOSS
    if not allow_asset_drop and tiers:
        s_rows = [r for r in section_rows if r["tier"] == "S"]
        s_src_figs = sum(r["source_figures"] for r in s_rows)
        s_cmp_figs = sum(r["compressed_figures"] for r in s_rows)
        s_src_tbls = sum(r["source_tables"] for r in s_rows)
        s_cmp_tbls = sum(r["compressed_tables"] for r in s_rows)

        if s_src_figs >= 6 and (s_cmp_figs / s_src_figs) < 0.50:
            flags.append(
                {
                    "code": "EVIDENCE_ASSET_LOSS",
                    "detail": f"Combined S-tier figures dropped to {s_cmp_figs}/{s_src_figs} ({s_cmp_figs/s_src_figs*100:.1f}% < 50%).",
                }
            )
        if s_src_tbls >= 5 and (s_cmp_tbls / s_src_tbls) < 0.40:
            flags.append(
                {
                    "code": "EVIDENCE_ASSET_LOSS",
                    "detail": f"Combined S-tier tables dropped to {s_cmp_tbls}/{s_src_tbls} ({s_cmp_tbls/s_src_tbls*100:.1f}% < 40%).",
                }
            )
        for r in s_rows:
            if r["source_figures"] >= 6 and (r["compressed_figures"] / r["source_figures"]) < 0.50:
                flags.append(
                    {
                        "code": "EVIDENCE_ASSET_LOSS",
                        "detail": (
                            f"S-tier section #{r['index']} lost >50% of its figures "
                            f"({r['compressed_figures']}/{r['source_figures']})."
                        ),
                    }
                )
            if r["source_tables"] >= 5 and (r["compressed_tables"] / r["source_tables"]) < 0.30:
                flags.append(
                    {
                        "code": "EVIDENCE_ASSET_LOSS",
                        "detail": (
                            f"S-tier section #{r['index']} lost >70% of its tables "
                            f"({r['compressed_tables']}/{r['source_tables']})."
                        ),
                    }
                )

    # Guard 5: REF_INTEGRITY_ISSUES (figures, tables, and numeric bibliography closure)
    if ref_check["issues"]:
        for iss in ref_check["issues"]:
            flags.append({"code": "REF_INTEGRITY_ISSUES", "detail": str(iss)})
    for orph in bib_check["numeric_orphans"]:
        flags.append({"code": "REF_INTEGRITY_ISSUES", "detail": orph})
    if bib_check["author_year_orphan_candidates"]:
        sample = "; ".join(bib_check["author_year_orphan_candidates"][:3])
        extra = (
            f" (+{len(bib_check['author_year_orphan_candidates']) - 3} more)"
            if len(bib_check["author_year_orphan_candidates"]) > 3
            else ""
        )
        notes.append(
            f"Bibliography closure check found {len(bib_check['author_year_orphan_candidates'])} "
            f"author-year reference entry/entries not explicitly cited in section body (verify or prune): {sample}{extra}"
        )

    # Advisory note when figure count decreased (baked-in raster numbering check)
    src_total_figs = sum(s.figures for s in src_secs)
    cmp_total_figs = sum(s.figures for s in cmp_secs)
    if cmp_total_figs < src_total_figs and cmp_total_figs > 0:
        notes.append(
            f"Figure count decreased ({src_total_figs} -> {cmp_total_figs}): verify surviving raster images "
            f"do not carry baked-in legacy figure numbers that disagree with updated captions."
        )

    # Deduplicate identical flags
    seen_flags: Set[Tuple[str, str]] = set()
    unique_flags: List[Dict[str, str]] = []
    for f in flags:
        key = (f["code"], f["detail"])
        if key not in seen_flags:
            seen_flags.add(key)
            unique_flags.append(f)

    verdict = "PASS" if not unique_flags else "FAIL"
    report = {
        "verdict": verdict,
        "mode": mode,
        "source": str(src_path),
        "compressed": str(cmp_path),
        "overall": {
            "source_total_chars": sum(s.total_chars for s in src_secs),
            "compressed_total_chars": sum(s.total_chars for s in cmp_secs),
            "source_pure_body_chars": src_pure_total,
            "compressed_pure_body_chars": cmp_pure_total,
            "pure_body_retention": round(overall_retention, 4),
            "source_tables": sum(s.tables for s in src_secs),
            "compressed_tables": sum(s.tables for s in cmp_secs),
            "source_figures": src_total_figs,
            "compressed_figures": cmp_total_figs,
        },
        "overlap": overlap,
        "density": {"source": src_density, "compressed": cmp_density},
        "defensive": {"source": src_defensive, "compressed": cmp_defensive},
        "sections": section_rows,
        "reference_integrity": ref_check,
        "bibliography_closure": bib_check,
        "flags": unique_flags,
        "notes": notes,
    }

    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if verdict == "PASS" else 1

    print(f"=== COMPRESSION TELEMETRY REPORT [{verdict}] (mode={mode}) ===")
    print(f"Source:     {src_path.name}")
    print(f"Compressed: {cmp_path.name}")
    ov = report["overall"]
    print(
        f"Pure body:  {ov['source_pure_body_chars']:,} -> {ov['compressed_pure_body_chars']:,} "
        f"({ov['pure_body_retention']*100:.1f}% retained) | "
        f"Tables: {ov['source_tables']} -> {ov['compressed_tables']} | "
        f"Figures: {ov['source_figures']} -> {ov['compressed_figures']}"
    )
    print(
        f"Verbatim:   {overlap['short_shingle_size']}-shingle={overlap['short_shingle_overlap']*100:.1f}% | "
        f"{overlap['long_shingle_size']}-shingle={overlap['long_shingle_overlap']*100:.1f}% | "
        f"exact-sent={overlap['exact_sentence_ratio']*100:.1f}% | "
        f"high-overlap-sent={overlap['high_overlap_sentence_ratio']*100:.1f}% ({overlap['sentences_checked']} sents)"
    )
    print(
        f"Density ({cmp_density['density_unit']}): "
        f"buzzwords {src_density['buzzword_density']} -> {cmp_density['buzzword_density']} | "
        f"num+unit {src_density['numeric_unit_density']} -> {cmp_density['numeric_unit_density']} | "
        f"semicolon/slash {src_density['packing_punct_density']} -> {cmp_density['packing_punct_density']}"
    )
    print(
        f"Defensive (prose-only): "
        f"blocks {src_defensive['disclaimer_blocks']} -> {cmp_defensive['disclaimer_blocks']} | "
        f"parens {src_defensive['defensive_parentheticals']} -> {cmp_defensive['defensive_parentheticals']} | "
        f"hedges {src_defensive['prose_defensive_density']} -> {cmp_defensive['prose_defensive_density']} "
        f"({cmp_defensive['density_unit']})"
    )
    print("\nPer-section retention:")
    for r in section_rows:
        print(
            f"  #{r['index']} [{r['tier']}] {r['compressed_title'][:38]:<38} | "
            f"{r['source_body_chars']:6,d} -> {r['compressed_body_chars']:6,d} ({r['retention']*100:5.1f}%) | "
            f"tbl {r['compressed_tables']}/{r['source_tables']} | fig {r['compressed_figures']}/{r['source_figures']}"
        )

    if unique_flags:
        print(f"\nRED FLAGS ({len(unique_flags)}):")
        for f in unique_flags:
            print(f"  [FAIL] {f['code']}: {f['detail']}")
    else:
        print("\nRED FLAGS: none (all active guards passed)")

    if notes:
        print("\nADVISORY NOTES:")
        for n in notes:
            print(f"  [NOTE] {n}")

    return 0 if verdict == "PASS" else 1


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Zero-dependency profiler and fidelity telemetry gate for doc-compression-skill."
    )
    parser.add_argument("--profile", metavar="SOURCE", help="Profile a single document before drafting a blueprint.")
    parser.add_argument("files", nargs="*", help="<source_file> <compressed_file> when not using --profile.")
    parser.add_argument(
        "--mode",
        choices=("surgical", "schema", "layered"),
        default="surgical",
        help="Compression mode governing verbatim/telegraphic guard thresholds (default: surgical).",
    )
    parser.add_argument(
        "--tiers",
        help="Comma-separated S/A/B/C priority tiers for content sections (e.g. S,S,B,A,C).",
    )
    parser.add_argument(
        "--target-range",
        help="Optional overall pure-body retention bounds (e.g. 0.35-0.45 or 35%%-45%%).",
    )
    parser.add_argument(
        "--allow-asset-drop",
        action="store_true",
        help="Suppress EVIDENCE_ASSET_LOSS when cross-modal figure/table removal was explicitly approved in Step 1.",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON output.")

    args = parser.parse_args(argv)

    try:
        if args.profile:
            if args.files:
                parser.error("--profile does not accept positional file arguments.")
            src = Path(args.profile)
            return print_profile(src, segment_sections(load_doc_items(src)), args.json)

        if len(args.files) != 2:
            parser.error("Provide <source_file> <compressed_file>, or use --profile <source_file>.")

        return run_compare(
            Path(args.files[0]),
            Path(args.files[1]),
            args.mode,
            args.tiers,
            args.target_range,
            args.allow_asset_drop,
            args.json,
        )
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except zipfile.BadZipFile as exc:
        print(f"ERROR: invalid .docx archive: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
