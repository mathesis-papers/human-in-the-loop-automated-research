# Human-in-the-Loop Automated Research: Verification-Centered Scientific Discovery

**Working manuscript (Methodology)** — open for community feedback, verification checks, and iterative revision.

- **Latest PDF**: [`paper.pdf`](paper.pdf) (27 pages A4; also mirrored at [`main.pdf`](main.pdf) and [`output/pdf/research-lifecycle.pdf`](output/pdf/research-lifecycle.pdf))
- **LaTeX Source**: [`paper/main.tex`](paper/main.tex) and [`paper/references.bib`](paper/references.bib) (78 external references)
- **License**: Creative Commons Attribution 4.0 International ([`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt))
- **Suggest a Revision or Check**: [Open a GitHub Issue](https://github.com/mathesis-papers/human-in-the-loop-automated-research/issues/new/choose)

## Authors

Chloe Chew<sup>1</sup>, Abigail Deng<sup>1</sup>, Zongzhe Huang<sup>1</sup>, Louis Li<sup>1</sup>, Rona Liang<sup>1</sup>, Kai Huei Lim<sup>1</sup>, Kai Wei Lim<sup>1</sup>, Yitian Liu<sup>1</sup>, Haobo Ma<sup>1</sup>, Wen Niu<sup>1</sup>, Jianwei Su<sup>1</sup>, Calvin Tan<sup>1</sup>, Haylee Wang<sup>1</sup>, Jason Wang<sup>1</sup>, Shining Wang<sup>1</sup>, Wenlin Zhang<sup>1,2</sup>

<sup>1</sup>ChronoAI Pte Ltd, Singapore &nbsp;&nbsp; <sup>2</sup>National University of Singapore, Singapore  
*Authors are listed in alphabetical order by surname.*

## Overview

Scientific discovery is defined by the ability to recognize the boundaries of existing knowledge, decide which questions matter, and establish new truths that a scholarly community can inspect and build upon. As foundation models and neural theorem provers shift theoretical research from proof scarcity toward automated abundance, unguided autonomy breaks down from two opposite directions: locally plausible "scientific slop" on the informal side and opaque formal code ("proof indigestion") on the formal side.

This manuscript introduces a **verification-centered, human-in-the-loop methodology** for automated scientific discovery and evaluates it across mathematics, quantum information, mathematical physics, and theoretical computer science:

1. **Three-Family External Blinded Benchmark ($N=30$, 90 evaluations) & Same-Problem Matched-Domain Causal Control ($n=6$ domains, 18 manuscripts, 54 evaluations)**: Across 30 external manuscripts scored blindly by **OpenAI Codex (`gpt-6.1-sol`)**, **Anthropic Claude (`claude-opus-5-5`)**, and **Google Gemini** (Kendall $W = 0.828$), collaborative preprints rank highest under every judge (260/300 cross-cohort wins over autonomous AI; $p \le 0.0149$) and compress dispersion 2.3- to 4.2-fold against unverified human preprints. In a same-problem, matched-domain three-arm causal control across all six specialist classes (`quant-ph`, `math.CO`, `math.NT`, `cs.IT`, `math.GR`, `cs.FL`; $W = 0.963$), adding isolated Python execution lifts objective pre-registered ground-truth checkpoints from 13/18 to 18/18, yet H+AI collaboration still wins 6/6 pairings over AI-only+execution under both cross-family referees even when excluding literature attribution (Claude $+0.72$, Gemini $+0.80$; paired $p = 0.03125$).
2. **Two-Tier Controlled Mechanistic Ablations ($N=20$ statement-level; $N=30$ three-stratum Lean 4 proof-step gate)**: On 20 novel research claims, prose-only review produces 20%–30% false-positive "review slop", eliminated to **0.0%** by an executable counterexample gate (precision **100.0%**, F1 **94.7%**). On an expanded three-stratum proof-soundness benchmark ($N=30$: 10 false statements, 10 true theorems with fatal proof gaps, 10 audited sound proofs), Tier-1 Python statement-counterexample search scores **0/10** on buggy proofs of true theorems, whereas a Tier-2 standalone **Lean 4 kernel proof-step obligation gate** catches **20/20** defects with **0/10** false positives ($p = 3.0 \times 10^{-8}$), backed by 20 zero-`sorry`, zero-`native_decide`, standard-axiom `.lean` witnesses.
3. **Stratified Public Admission-Gate & Declaration-Level Reuse Audit**: Across **25,375** completed pull requests (`the-omega-institute/trureturing`), 100% of all 2,024 closed-unmerged PRs are separated into 1,247 formal Lean PRs (61.6%; 90.2% substantive anti-inflation, Lean/CI failure, or refutation rejections; 50.1% red CI) versus 777 infrastructure/docs PRs (38.4%), alongside July–November gate-rollout tracking and a 20,674-module Lean tree audit showing **85.9%** (25,887/30,128) of internal import edges carry direct declaration-level references.
4. **Live Programme & 33-Hour Instrumented Trace**: 17 collaborative arXiv preprints (16 with external academic coauthors), 177 proof-checking living scholars, and a 33-hour trace recording 31 brief human directives guiding six kernel-verified Lean 4 units and 52 early refutations.

## Repository Layout

- `paper/` — Canonical LaTeX manuscript (`main.tex`, `references.bib`, generated tables and TikZ figures).
- `data/benchmark/` — Archived JSON records for all 90 external benchmark evaluations, the 18-manuscript same-problem causal control (`matched6_control/`: 54 three-family blind evaluations + objective ground-truth audits), longitudinal revisions (`benchmark_summary.json`), both mechanistic ablations (`ablation_obligation_threshold.json`, `ablation30_two_tier_summary.json`, Python scripts in `arm4_scripts/` & `arm4_scripts_n30/`, 20 standalone kernel-verified Lean 4 witnesses in `arm5_lean_witnesses/`, and `v1_paraphrase_audit/`), and the stratified 25,375-PR & 20,674-module audit (`exp3_deep_audit.json`).
- `data/collaborative-arxiv.json` — Version-pinned manifest of all 17 collaborative arXiv preprints.
- `scripts/` — Deterministic manuscript build and audit pipeline (`build_paper.py`, `render_benchmark.py`, `render_corpus.py`) plus archived selection, blinding, Lean-verification, and scoring scripts (`scripts/benchmark/`).

## Reproducing the Manuscript and Checks

```bash
# Rebuild all tables, figures, and the audited 27-page PDF (requires XeLaTeX + BibTeX + Python 3)
TZ=UTC FORCE_SOURCE_DATE=1 python3 scripts/build_paper.py

# Re-run any individual executable counterexample witness from the statement ablation
python3 data/benchmark/arm4_scripts/verify_ab_01.py

# Replay any standalone Lean 4 kernel proof-step witness (requires standalone Lean 4, zero Mathlib)
lean data/benchmark/arm5_lean_witnesses/gap_m30_03.lean
```

## Community Revisions and Versioned Publishing

This repository is the living collaborative source for the manuscript. Readers, referees, and collaborators are warmly invited to [open an Issue](https://github.com/mathesis-papers/human-in-the-loop-automated-research/issues/new/choose) to report typos, check proofs or statistics, suggest missing references, or propose follow-up ablations. See [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`CHANGELOG.md`](CHANGELOG.md) for how accepted revisions are bundled into immutable tagged releases (`v1.0`, `v1.1`, ...) and published to Mathesis.

---

### 中文简介

本仓库为方法学工作稿《人在回路的自动化科研：以验证为中心的科学发现》的公开源码、实验数据与可复现脚本仓库。欢迎各界学者和合作者直接通过 [GitHub Issues](https://github.com/mathesis-papers/human-in-the-loop-automated-research/issues) 提出修改意见、数学/统计复核意见或补充实验建议；每次阶段性修订将以不可变版本标签（`v1.0`、`v1.1` 等）冻结发布并同步展示至 Mathesis 平台。
