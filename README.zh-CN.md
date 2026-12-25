<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/banners/banner-doc-compression-skill-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/banners/banner-doc-compression-skill-light.png" />
    <img alt="doc-compression-skill · 航道 Tao.S" src="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/banners/banner-doc-compression-skill-light.png" width="100%" />
  </picture>
</p>

# doc-compression-skill

**把长篇技术报告、方案与研究草稿压短，同时保住核心论证、适用边界、实证图表与自然阅读节奏。**

一款多智能体通用的 **Agent Skill**，配套零外部依赖的 **Python 3 CLI 量化遥测工具**（`scripts/compare_compression.py`，原生支持 `.md`、`.txt` 与 `.docx`）。通过「先定蓝图再动刀」`S/A/B/C` 分章篇幅预算、外科手术式整块剪枝与核心原文逐字保留、Tier-1 适用条件与 Tier-2 防御套话切分、客观量化门禁以及独立上下文逆向 Diff 审计，从机制上拦截语义漂移与重心倒挂。

[![航道 Tao.S](https://img.shields.io/badge/%E8%88%AA%E9%81%93-Tao.S-C88A3B?style=flat-square&labelColor=1D2F38)](https://github.com/Tao-of-Sailing)
[![License: MIT](https://img.shields.io/badge/License-MIT-586B72?style=flat-square&labelColor=1D2F38)](LICENSE)
[![Agent Skills Spec](https://img.shields.io/badge/Agent_Skills-SKILL.md-5C95A8?style=flat-square&labelColor=1D2F38)](https://agentskills.io/)
[![Version](https://img.shields.io/badge/version-0.2.0-586B72?style=flat-square&labelColor=1D2F38)](https://github.com/Tao-of-Sailing/doc-compression-skill/releases/tag/v0.2.0)
[![Python Stdlib](https://img.shields.io/badge/CLI-Python_3.8+_stdlib-5C95A8?style=flat-square&labelColor=1D2F38)](#快速上手安装cli-遥测与首次试跑)

[English](README.md) | **简体中文**

---

![对比示意图：展示单轮 AI 压缩常见失效模式与 doc-compression-skill 外科式剪枝在 compare_compression.py 下的实测对照](docs/assets/hero-doc-compression.zh-CN.png)

*上图数据全部来自 100% 合成对照样本（直接对应 [scripts/verify.py](scripts/verify.py) 中 `T2a` 正例与 `T3–T7` 反例的真实测量输出）。本地运行 `python3 scripts/verify.py` 即可逐项复现。*

---

## 为什么单轮让 AI 压长文容易翻车

直接把三四十页的方案或报告丢给大模型说“帮我压缩到 40%”，往往会在五个维度上同时出问题：

1. **重心倒挂**：核心技术章被压成几行干瘪要点，无关紧要的现场演示点击脚本或附录反而留了一整节。
2. **全局抽象重写**：模型凭印象把整段原文重新复述一遍，原稿的推演脉络、精准措辞与作者语感随之消失。
3. **过度泛化与防御浓缩两个极端**：要么顺手删掉决定论断真伪的适用工况和样本范围（Tier 1）；要么把技术正文砍半、却把免责提示框和防挑刺括号 100% 留下来（Tier 2），越压越像一堵官腔免责墙。
4. **电报体疲劳与实证流失**：多段分析被揉成塞满顿号、分号、斜杠的“压缩饼干”，关键实验曲线和核心参数表在改写中被悄悄丢弃。
5. **删减后的结构断链**：删掉前图后图号断层、顺延改图号时误改了 Markdown 的 PNG 文件名，或正文删掉引用后章末参考文献里留下一串孤立条目。

---

## 工作原理

```mermaid
flowchart TD
    A["接收长文草稿（.md / .txt / .docx）"] --> B["第 0 步：前置参数门禁（硬停止）"]
    B -->|"缺少读者、篇幅或模式"| B1["暂停：一次性用编号列表问齐缺失项"]
    B1 --> B
    B -->|"参数确认"| C["第 1 步：运行 --profile 画像并提交 S/A/B/C 压缩蓝图（硬停止）"]
    C -->|"等待人工拍板"| C1["确认分章篇幅预算、文/表/图去重方案与核心语义锚点"]
    C1 --> D["第 2 步：外科手术式剪枝（按需读 anti-distortion-and-style.md）"]
    D --> D1["先整块删低价值块 -> 核心段逐字保留 -> 留 Tier-1 边界、清 Tier-2 免责套话"]
    D1 --> E["第 3 步：客观量化遥测门禁（compare_compression.py）"]
    E -->|"Exit 1（触发红旗）"| D
    E -->|"Exit 0（全项通过）"| F{"所选审计档位？"}
    F -->|"Standard / Deep"| G["第 4 步：全新无历史上下文对抗式逆向 Diff 审计"]
    F -->|"Fast"| H["结构化自审清单（标为已自审，待独立逆向 Diff）"]
    G -->|"发现阻断缺陷（最多 2 轮）"| D
    G -->|"0 阻断缺陷"| I["第 5 步：无损交付 <原名>.compressed.<ext> + 量化仪表盘 + 可还原删减账本"]
    H --> I
```

### 三种压缩模式

| 模式 | 适用读者 | 核心机制 | 典型场景 |
| :--- | :--- | :--- | :--- |
| **`1) 外科手术式剪枝（Surgical Pruning）`** *（默认）* | 人类专业读者（工程师、科研同行、评审专家） | 先整块删除低价值章节与重复载体（如与表格重复的正文），存活的高价值核心段逐字或轻修保留 | 40 页方案压到 15 页汇报稿、论文或报告减重 30%–65% 同时保住语感与证据 |
| **`2) 结构化摘要表（Structured Schema Brief）`** | 快速做决策的管理者，或需要紧凑状态的下游 Agent | 按固定槽位提炼（核心主张 / 适用边界 / 关键证据 / 局限风险 / 待决问题），严禁超出原文外推 | 一页纸决策备忘、会前速览、多轮会话状态交接 |
| **`3) 可逆分层索引（Reversible Layered Index）`** | 面对超长卷宗、需要按需无损回查细节的读者或 Agent | 保留紧凑层级地图 + 高风险约束的逐字原句 + 原文章节/文件/表号精确坐标 | 多文档归档、大型规范库、超长技术手册 |

### 与姊妹仓 [`standalone-doc-skill`](https://github.com/Tao-of-Sailing/standalone-doc-skill) 的职责分工

| 关注维度 | 普通提示词“帮我压短” | [`standalone-doc-skill`](https://github.com/Tao-of-Sailing/standalone-doc-skill) | `doc-compression-skill` |
| :--- | :--- | :--- | :--- |
| 核心目标 | 临时缩短字数 | 清除多轮 AI 对话上下文污染，让没看过聊天记录的人也能读懂执行 | 缩减篇幅并重构分章阅读权重，防止语义漂移与证据流失 |
| 分章预算与跨模态去重 | 均匀改写全文 | 保持原文篇幅与范围不变 | 动笔前先锁定 `S/A/B/C` 优先级与文/表/图单载体保留方案 |
| 边界限定与防御写作控制 | 容易删掉真条件或堆免责词 | 可选去 AI 味/去防御润色与体裁护栏 | 明确拆分 **Tier-1 决定真伪的适用限定**（原位保留）与 **Tier-2 防挑刺免责套话**（主动清理） |
| 客观量化检验 | 主观目测 | 可选 Word 排版 OOXML 审计（`Q5 = 2`） | 纯标准库 `compare_compression.py` 检出 8 类结构、逐字率、防御浓缩与断链指标 |
| 独立上下文复核 | 同会话自查 | 全新无历史盲审读者核查独立可读性 | 全新干净上下文对抗式逆向 Diff 审计员逐项比对 `[原稿, 压缩稿]` |

**如果一份长草稿同时存在“篇幅过长”和“聊天上下文污染”**：建议**先运行 `doc-compression-skill`** 锁定分章预算并完成外科剪枝，再把压缩稿交给 [`standalone-doc-skill`](https://github.com/Tao-of-Sailing/standalone-doc-skill) 做去上下文污染或可选内置规范 Word 排版交付。

---

## 它是什么，以及你需要提供什么

`doc-compression-skill` 由核心技能规范（[SKILL.md](SKILL.md) + `references/` 下 3 份按需加载手册）、零外部依赖 Python 3 CLI 遥测脚本（[scripts/compare_compression.py](scripts/compare_compression.py)）与便携自检套件（[scripts/verify.py](scripts/verify.py)）组成。

| 你提供 | `doc-compression-skill` 交付 |
| :--- | :--- |
| 一份待压缩的既有长文草稿（`.md`、`.txt` 或 `.docx`） | 无损另存的压缩成品（`<原名>.compressed.<扩展名>`；无对应可编辑源文件时默认输出 `<原名>.compressed.md`） |
| 第 0 步需求参数（目标读者与姿态、目标篇幅/时长、压缩模式、必留/必删项、审计档位） | 动笔改字前的第 1 步 **压缩蓝图（Compression Blueprint）**，待你确认后再执行 |
| 对 `S/A/B/C` 蓝图的确认或调整 | `compare_compression.py` 实测量化输出、独立逆向 Diff 审计结论、正文外压缩前后对照仪表盘与可还原删减账本 |

**诚实边界与科学口径说明：**
- **零外部 PyPI 依赖、纯离线运行**：两份 Python 脚本仅依赖 Python 3.8+ 标准库（通过 `zipfile` + `xml.etree.ElementTree` 解析 `.docx`），不发起任何联网请求（运行 Agent Skill 时的模型调用额度仍取决于你使用的 AI 客户端）。
- **遥测指标是客观结构信号，不等于语义证明**：shingle 逐字重叠、热词密度与防御套话密度用于自动拦截典型结构退化；**第 4 步独立上下文逆向 Diff 审计不可替代**，负责把关细节因果与实体边界。
- **不对光栅图片做 OCR**：`.docx` 解析读取 `word/document.xml` 中的段落、表格与绘图节点计数，不识别嵌入 PNG/JPEG 图内像素文字（删减前图后，脚本与第 4 步提示会提醒人工核查存活图片内是否留有旧图号）。
- **双语著者-出版年文献提示**：数字编号文献（`[1]`、`[2]`）执行严格孤立引用拦截；对正文中文姓氏对应英文文献条目的双语著者-出版年引用输出温和提示，避免误报。
- **不负责从零起草**：仅处理已有文稿，且默认绝不覆盖原文件。

---

## 快速上手（安装、CLI 遥测与首次试跑）

所有主流编码 Agent（**Antigravity**、**Codex**、**Claude Code**、**Cursor**、**Gemini CLI**、**OpenCode**）共用同一份 `SKILL.md` 协议，以自然语言指令作为通用入口；具体发现路径与隔离审计能力取决于宿主。

### 1. 安装为 Agent Skill

#### 方式 A：Skills CLI（`npx skills`，项目级安装）
需要本机已安装 Node.js：

```bash
# 安装到当前项目（.agents/skills/doc-compression-skill/）
npx skills add Tao-of-Sailing/doc-compression-skill --skill doc-compression-skill

# 后续更新 / 卸载
npx skills update doc-compression-skill -p
npx skills remove doc-compression-skill
```

#### 方式 B：Git Clone（无需 Node.js）

**macOS / Linux（Bash / Zsh）：**
```bash
# 项目级安装（Antigravity / Codex / OpenCode / Agent Skills 规范）
mkdir -p .agents/skills
git clone https://github.com/Tao-of-Sailing/doc-compression-skill.git .agents/skills/doc-compression-skill

# 或 Claude Code 用户级安装
mkdir -p ~/.claude/skills
git clone https://github.com/Tao-of-Sailing/doc-compression-skill.git ~/.claude/skills/doc-compression-skill
```

**Windows（PowerShell）：**
```powershell
# 项目级安装
New-Item -ItemType Directory -Force -Path ".agents\skills" | Out-Null
git clone https://github.com/Tao-of-Sailing/doc-compression-skill.git ".agents\skills\doc-compression-skill"

# 或 Claude Code 用户级安装
New-Item -ItemType Directory -Force -Path "$HOME\.claude\skills" | Out-Null
git clone https://github.com/Tao-of-Sailing/doc-compression-skill.git "$HOME\.claude\skills\doc-compression-skill"
```

#### 方式 C：GitHub Release 离线包
可在 [Release `v0.2.0`](https://github.com/Tao-of-Sailing/doc-compression-skill/releases/tag/v0.2.0) 获取：
- `doc-compression-skill-v0.2.0.skill` — 精简技能运行包（含 `SKILL.md`、`references/`、`scripts/compare_compression.py`、`LICENSE`、`THIRD_PARTY_NOTICES.md`），支持宿主导入或直接解压至 `.agents/skills/`、`~/.claude/skills/`。
- `doc-compression-skill-v0.2.0.zip` — 完整便携仓库归档（含 `scripts/verify.py` 与全部文档）。
- 附带同名 `.sha256` 校验清单（macOS/Linux 用 `shasum -a 256 -c`，PowerShell 用 `Get-FileHash` 校验）。

#### 方式 D：网页版对话（ChatGPT / Claude 网页端）
- `SKILL.md` 实测 **`13,064` 字符**，超出 ChatGPT Projects 与 Custom GPTs 指令框的 **8,000 字符上限**，请勿整篇粘贴进指令框。将 [SKILL.md](SKILL.md) 与 `references/` 下 3 份手册作为 **Knowledge / Project 文件上传**，指令框仅写一句：*“请严格按附件 `SKILL.md` 的五步协议执行，先从第 0 步开始。”*
- 网页端若无本地 Python 或隔离副会话能力，可在本地命令行跑 `scripts/compare_compression.py`，并将 [references/audit-and-integrity-check.md](references/audit-and-integrity-check.md) 中的对抗审计提示词贴入全新空白对话手动复核。

### 2. 本地便携自检与 CLI 遥测命令

**macOS / Linux（Bash / Zsh）：**
```bash
# 1. 运行便携自检套件（17 项文件与卫生检查 + 7 组合成正反控制用例）
python3 scripts/verify.py

# 2. 第 1 步画压缩蓝图前，先生成原文精确分章画像
python3 scripts/compare_compression.py --profile path/to/report.md

# 3. 第 3 步对压缩稿跑客观量化门禁（退出码 0 = 通过，1 = 触发红旗）
python3 scripts/compare_compression.py path/to/report.md path/to/report.compressed.md \
  --mode surgical --tiers S,S,B,A,C --target-range 0.35-0.45
```

**Windows（PowerShell）：**
```powershell
# 1. 运行便携自检套件
py -3 scripts\verify.py

# 2. 生成原文精确分章画像
py -3 scripts\compare_compression.py --profile path\to\report.docx

# 3. 对压缩稿跑客观量化门禁
py -3 scripts\compare_compression.py path\to\report.docx path\to\report.compressed.docx `
  --mode surgical --tiers S,S,B,A,C --target-range 0.35-0.45
```

### 3. 在编码 Agent 中自然语言触发

```text
使用 doc-compression-skill 压缩 path/to/report.md。
目标读者与姿态：资深系统工程师，平等同行技术评审语气。
压缩目标：纯正文压至约 40%（约 12,000 字）。
压缩模式：1) 外科手术式剪枝。
必留：第 1–2 章实证图与故障注入表；必删：第 5 章现场点击演示脚本。
审计档位：Standard。
```

平时不必一次写全参数——只要漏掉读者、篇幅或模式中的任意一项，**第 0 步硬停止门禁**都会自动停下来一次问齐，绝不替你瞎猜。

---

## 量化遥测门禁一览（`scripts/compare_compression.py`）

| 红旗代号 | 触发条件 | 拦截的典型问题 |
| :--- | :--- | :--- |
| `PRIORITY_INVERSION` | 低优先级章（`B`/`C`）留存率明显高于高优先级章（`S`/`A`），或 `C` 级章超出上限 | 核心技术章被压瘪、演示脚本或附录反超正文 |
| `TARGET_RANGE_MISS` | 正文总留存率落出 `--target-range` 指定区间（如 `0.35-0.45`） | 压得过狠或几乎没压下来 |
| `REWRITE_DRIFT` | `surgical` 模式下 4-shingle 重叠 `< 65%` 或高重叠句占比 `< 70%` | 模型偷懒全局重述而非外科手术式整块剪枝 |
| `BUZZWORD_INFLATION` | 中英文空泛热词密度相对原文明显抬升 | 用宏大套话替代原文具体机制 |
| `TELEGRAPHIC_OVERLOAD` | 数字单位密度与分号/斜杠堆叠同步飙升 | 把自然段揉成喘不过气的“压缩饼干”电报体 |
| `DEFENSIVE_CONCENTRATION` | 显式免责框、防挑刺括号或正文防御性套话密度高于原稿 | 正文砍半却全量保留免责声明导致的防御浓缩 |
| `EVIDENCE_ASSET_LOSS` | `S` 级实证章节在未传 `--allow-asset-drop` 时丢失过多图/表 | 悄悄删掉关键实验曲线或参数表 |
| `REF_INTEGRITY_ISSUES` | 图表编号断层、悬空交叉引用、孤立数字参考文献 `[N]` 或 Markdown 图片路径被改写 | 删块或顺延改图号引发的结构断链与误改 PNG 文件名 |

*另已内置：* `--profile` 按位置自动跳过无编号前置摘要，即使标题改写也不再错位 `[tier #1..#N]` 槽位。

---

## 验证基线与未测边界摘要

完整环境记录、打包前私有语料方法论 A/B 摘要与待测边界见 [docs/VALIDATION.md](docs/VALIDATION.md)：

- **本机已实测（`2026-12-25`，macOS arm64 / Python 3.13.17）**：`python3 scripts/verify.py` 全部文件/链接/frontmatter/零路径隐私检查与 `7/7` 合成正反控制用例（含 `.md` 与纯标准库 `.docx`）通过；`audit_repo.py`（`0` 警告、`0` 错误）与 `validate-skill-bundle.py`（`core 226/226`）通过；干净临时目录脱离复制试跑通过。
- **跨平台 CI（`.github/workflows/verify.yml`）**：在 `ubuntu-latest`、`windows-latest`（Python `3.11` / `3.12` / `3.13`）及 `macos-latest`（Python `3.13`）矩阵自动执行 `scripts/verify.py`（实测结果同步记录于 [docs/VALIDATION.md](docs/VALIDATION.md)）。
- **尚未在真实目标环境全面实测**：CI 之外的实体 Windows PowerShell 中文路径 `.docx` 控制台编码、Python `3.8` / `3.10` 独立矩阵（Python `3.9` 已在 Run `#51773355875` 的 macOS 与 Windows 上通过，Ubuntu 26.04 运行器不再内置 Python 3.9）、含复杂修订痕迹或嵌入式 OLE/EMF 对象的 `.docx` 边界，以及 Claude Code / Cursor / Gemini CLI / OpenCode 中与其他技能并排的实机路由压测。

---

## 仓库结构

```text
doc-compression-skill/
├── SKILL.md                                  # 核心五步 Agent Skill 协议（v0.2.0，226 行）
├── references/
│   ├── compression-modes-and-budgets.md      # 第 1 步：三种模式、S/A/B/C 预算与跨模态去重
│   ├── anti-distortion-and-style.md          # 第 2 步：外科剪枝、反电报体与 Tier-1/Tier-2 切分
│   └── audit-and-integrity-check.md          # 第 4 步：独立上下文逆向 Diff 审计与结构核查清单
├── scripts/
│   ├── compare_compression.py                # 零外部依赖画像与遥测门禁脚本（.md/.txt/.docx）
│   └── verify.py                             # 独立便携自检套件（T1–T7 合成正反控制用例）
├── docs/
│   ├── VALIDATION.md                         # 验证基线、CI 实测记录与未测边界
│   └── assets/
│       ├── hero-doc-compression.png          # 原创英文合成对照主图
│       ├── hero-doc-compression.zh-CN.png    # 原创中文合成对照主图
│       └── social-preview-doc-compression-skill.png
├── .github/workflows/verify.yml              # 跨平台 CI 矩阵（Linux / macOS / Windows）
├── README.md                                 # 英文主文档（默认）
├── README.zh-CN.md                           # 简体中文完整同步文档
├── CONTRIBUTING.md                           # 贡献自检、品牌边界与协作者致谢
├── THIRD_PARTY_NOTICES.md                    # 零运行依赖说明与 SIL OFL 1.1 字体致谢
├── ASSET_PROVENANCE.md                       # 资产与合成夹具来源台账
└── LICENSE                                   # MIT 开源协议
```

---

<a id="how-this-skill-improves"></a>
## 本技能如何持续改进

`doc-compression-skill` 按真实可复现的失效样本小步演进，避免靠拍脑袋堆砌规则：

1. **反馈复现样本**：在 [Issues](https://github.com/Tao-of-Sailing/doc-compression-skill/issues) 中附一段最小**合成**前后对照片段说明失效形态（请勿上传涉密或私有原稿）。
2. **配对合成回归单测**：向 `scripts/compare_compression.py` 新增任意遥测护栏时，同步在 `scripts/verify.py` 增加正反合成用例，确保可纯离线复现。
3. **守住核心轻量上限**：`SKILL.md` 通过 `metadata.core_max_lines` 与单层按需披露机制保持篇幅克制，不把长篇细则塞满首轮上下文。

---

## 许可协议、品牌边界与致谢

- **代码与文档许可**：本仓库原创代码、脚本与方法论文档采用 [MIT License](LICENSE) 开源（`Copyright (c) 2026 Tao-of-Sailing (航道 Tao.S)`）；该许可仅覆盖本仓库原创文件。
- **品牌标识与字体**：跨仓引用的 **航道 Tao.S** 视觉标识（`L1` 双帆标志、`Tao.S + Z1` 篆印签名及托管于 [`Tao-of-Sailing/Tao-of-Sailing`](https://github.com/Tao-of-Sailing/Tao-of-Sailing) 的项目横幅）保留全部版权；静态横幅与示意图中使用的 5 套开源字体已在 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 按 **SIL OFL 1.1** 完整致谢。
- **协作者致谢**：
  - **维护者**：[Tao-of-Sailing](https://github.com/Tao-of-Sailing)（航道 Tao.S）
  - **工程整理、脱敏打包与验证协作**：OpenAI Codex（[`@codex`](https://github.com/codex)）
  - **开源打磨、中英双语文档、视觉家族与发布协作**：Google Antigravity / Gemini（在 GitHub Contributors 列表中经由 [`@gemini-code-assist`](https://github.com/gemini-code-assist) 署名）
- **交流与反馈**：问题报告与跨宿主实测欢迎提至 [Issues](https://github.com/Tao-of-Sailing/doc-compression-skill/issues)；更广泛的方法与实践探讨欢迎加入 [Tao-of-Sailing Discussions](https://github.com/Tao-of-Sailing/Tao-of-Sailing/discussions)。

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
