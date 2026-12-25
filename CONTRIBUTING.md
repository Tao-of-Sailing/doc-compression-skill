# Contributing to `doc-compression-skill`

Thanks for your interest in **`doc-compression-skill`**.

## Local Verification Before Opening a Pull Request

Run the portable zero-dependency verification suite on any platform with Python 3.8+:

**macOS / Linux (Bash / Zsh):**

```bash
python3 scripts/verify.py
```

**Windows (PowerShell):**

```powershell
py -3 scripts\verify.py
```

## Guidelines

- Keep `scripts/compare_compression.py` and `scripts/verify.py` strictly on the **Python 3.8+ standard library** (zero third-party PyPI dependencies, zero network calls).
- Preserve the five-step protocol gates in `SKILL.md` (Step 0 Intake Hard Stop, Step 1 Plan-Before-Cut Blueprint Hard Stop, Step 3 quantitative telemetry, Step 4 context-isolated reverse-diff audit) and keep `metadata.core_max_lines` synchronized with the actual line count of `SKILL.md`.
- Keep all fixtures, examples, and documentation **100% synthetic and domain-neutral**, free of local machine paths, personal contact info, or private research material.
- Keep claims and verification records in `README.md`, `README.zh-CN.md`, and `docs/VALIDATION.md` aligned with actual tested runs, separating tested platforms from untested environments.

## Forks & Branding

Original code, scripts, and methodology documentation in this repository are licensed under the [MIT License](LICENSE). Cross-referenced **航道 Tao.S** brand marks (`L1` dual-sail mark, `Tao.S + Z1` seal signature, and project banners hosted in [`Tao-of-Sailing/Tao-of-Sailing`](https://github.com/Tao-of-Sailing/Tao-of-Sailing)) remain All Rights Reserved; if you publish a modified fork, replace those brand assets with your own branding.

## Communication & Collaboration Credits

- **Bug reports, cross-host verification, and PRs:** Open an Issue or Pull Request in this repository.
- **General discussion:** Join [Tao-of-Sailing Discussions](https://github.com/Tao-of-Sailing/Tao-of-Sailing/discussions).

### Collaborators

- **Maintainer:** [Tao-of-Sailing](https://github.com/Tao-of-Sailing) (航道 Tao.S)
- **Engineering, packaging & verification collaboration:** OpenAI Codex ([`@codex`](https://github.com/codex))
- **Open-source craft, bilingual documentation, visual system & release collaboration:** Google Antigravity / Gemini (credited in GitHub's Contributors list via [`@gemini-code-assist`](https://github.com/gemini-code-assist))
