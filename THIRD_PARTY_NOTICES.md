# Third-Party Notices & Font Attributions

The [MIT License](./LICENSE) in this repository applies solely to original code, scripts, and documentation authored in `doc-compression-skill`.

- **Zero bundled third-party code or runtime dependencies:** `scripts/compare_compression.py` and `scripts/verify.py` rely exclusively on the **Python 3 Standard Library** (`argparse`, `collections`, `dataclasses`, `json`, `os`, `pathlib`, `re`, `subprocess`, `sys`, `tempfile`, `typing`, `xml.etree.ElementTree`, `zipfile`). No third-party PyPI packages, JavaScript/CSS vendors, or font binaries are bundled in this repository.
- **Brand assets reserved:** Cross-referenced **航道 Tao.S** visual marks (`L1` dual-sail icon, `Tao.S + Z1` seal signature, and project banners hosted in [`Tao-of-Sailing/Tao-of-Sailing`](https://github.com/Tao-of-Sailing/Tao-of-Sailing)) remain All Rights Reserved.

---

## 1. Outlined Seal Glyphs (Cross-Referenced Signature & Banners)

### Kaiyuan Small Seal Font（开元小篆）
- **Upstream Repository:** [frankslin/kaiyuan-small-seal-font](https://github.com/frankslin/kaiyuan-small-seal-font)
- **License:** **SIL Open Font License 1.1 (OFL-1.1)**
- **Historical Public-Domain Source:** 清同治十二年陈昌治刻本《说文解字》 (*Shuowen Jiezi*, Chen Changzhi woodblock edition, 1873)
- **Glyphs Used:**
  - `U+3E897` — **𣃚**（《说文·方部》，「航」之本字）
  - `U+3D55D` — **道**（《说文·辵部》）
- **Where Used:** Outlined statically as vector paths inside the cross-referenced `signature-primary.svg` / `signature-inverse.svg` footer assets, the `2560×720` project banners, `docs/assets/hero-doc-compression*.png`, and `docs/assets/social-preview-doc-compression-skill.png`.

---

## 2. Open-Source Typefaces Used in Rendered Visual Assets

The static PNG banners hosted in `Tao-of-Sailing/Tao-of-Sailing/assets/banners/` and the editorial illustrations under `docs/assets/` render text using open-source typefaces licensed under **SIL Open Font License 1.1**:

| Typeface | Role | Upstream Source | License |
| --- | --- | --- | --- |
| **LXGW WenKai（霞鹜文楷）** | Chinese display subtitles & titles | [lxgw/LxgwWenKai](https://github.com/lxgw/LxgwWenKai) | SIL OFL 1.1 |
| **Source Sans 3** | Latin headings, body & italic subtitles | [adobe-fonts/source-sans](https://github.com/adobe-fonts/source-sans) | SIL OFL 1.1 |
| **Noto Sans SC** | Simplified Chinese UI & body copy | [notofonts/noto-cjk](https://github.com/notofonts/noto-cjk) | SIL OFL 1.1 |
| **Source Code Pro** | Monospace repo slug, commands & telemetry output | [adobe-fonts/source-code-pro](https://github.com/adobe-fonts/source-code-pro) | SIL OFL 1.1 |
