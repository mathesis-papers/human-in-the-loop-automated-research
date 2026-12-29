# Human-in-the-Loop Automated Research: Verification-Centered Scientific Discovery

**Methodology manuscript** — open for community feedback, verification checks, and iterative revision.

- [Read the programme edition on Mathesis (v1.2)](https://mathesis-omega-research.apps.chrono-ai.fun/papers/human-in-the-loop-automated-research?version=2)
- **Zenodo Archive DOI (`v1.0`)**: [`10.5281/zenodo.24626946`](https://doi.org/10.5281/zenodo.24626946) (All-versions Concept DOI: [`10.5281/zenodo.24626945`](https://doi.org/10.5281/zenodo.24626945))
- **Latest PDF**: [`paper.pdf`](paper.pdf) (35 A4 pages, also mirrored at [`main.pdf`](main.pdf) and [`output/pdf/research-lifecycle.pdf`](output/pdf/research-lifecycle.pdf))
- **LaTeX Source**: [`paper/main.tex`](paper/main.tex) and [`paper/references.bib`](paper/references.bib) (83 external references)
- **License**: Creative Commons Attribution 4.0 International ([`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt))
- **Suggest a Revision or Check**: [Open a GitHub Issue](https://github.com/mathesis-papers/human-in-the-loop-automated-research/issues/new/choose)

## Research programme

We work with AI to solve open problems and share proofs that other researchers can check, challenge and build on.

The [programme cover](paper.pdf#page=1) and the [institution directory](paper.pdf#page=30) reflect our records through 29 December 2026. The directory groups 700 institutions by the strongest documented connection with individual researchers.

- 18 affiliations appear on joint preprints. The names link to the papers.
- At 330 further institutions, researchers exchanged ideas or correspondence with us.
- At another 352 institutions, we have a record of outgoing email only.

We used published affiliations, academic profiles and institutional email domains. We combined variants of the same name and omitted ambiguous matches. The directory records contact with people and does not imply endorsement by their institutions.

<details>
<summary>Authors and affiliations</summary>

Chloe Chew<sup>1</sup>, Abigail Deng<sup>1</sup>, Zongzhe Huang<sup>1</sup>, Louis Li<sup>1</sup>, Rona Liang<sup>1</sup>, Kai Huei Lim<sup>1</sup>, Kai Wei Lim<sup>1</sup>, Yitian Liu<sup>1</sup>, Haobo Ma<sup>1</sup>, Wen Niu<sup>1</sup>, Jianwei Su<sup>1</sup>, Calvin Tan<sup>1</sup>, Haylee Wang<sup>1</sup>, Jason Wang<sup>1</sup>, Shining Wang<sup>1</sup>, Wenlin Zhang<sup>1,2</sup>

<sup>1</sup>ChronoAI Pte Ltd, Singapore &nbsp;&nbsp; <sup>2</sup>National University of Singapore, Singapore  
*Authors are listed in alphabetical order by surname.*

</details>

## Overview

Scientific discovery rests on recognizing the boundaries of existing knowledge, deciding which questions matter, and establishing truths that a scholarly community can inspect and build upon. As foundation models and neural theorem provers shift theoretical research from proof scarcity toward automated abundance, full autonomy without human guidance or formal grounding meets a sharp failure mode: unguided agents generate locally plausible "scientific slop" whose global logic collapses, while unchecked provers emit opaque formal code that outpaces human comprehension. Here we introduce a verification-centered methodology for human-in-the-loop recursive self-improvement in scientific discovery. An open, model-agnostic harness keeps authoritative state outside any single model and automates derivation, counterexample search, cross-family adversarial critique with executable review targets, and four anti-inflation Lean 4 admission gates. Human researchers set the direction, redirect false premises and judge the readable proof. The loop extends to living domain scholars: each machine-checked result reaches them as a readable proof with linked Lean 4 sources, and their checks, counterexamples and questions return to the shared state. Every admitted result joins a frozen formal base that the next cycle builds on, so the research system improves recursively under human direction. As of 3 December 2026, we have been collaborating with 223 scholars in more than 35 countries, and this work has led to 20 arXiv preprints in mathematics, quantum information, mathematical physics and theoretical computer science, 19 of them coauthored with external scholars, including resolutions of open problems. Of 1,066 scholars we contacted, 509 replied and 380 returned positive assessments. A blinded benchmark, a matched-problem control and gate ablations support the design.

1. As of 3 December 2026, we have been collaborating in the **live programme** with 223 scholars at institutions in 38 countries and regions, and this work has led to 20 arXiv preprints. External scholars coauthored 19, and the team published one after external confirmation. Of 1,066 scholars contacted with readable proofs and linked Lean 4 sources, 509 replied (47.7%). In total, 380 scholars returned positive assessments of the work, 152 of them confirming in writing that the result sent to them is correct, and suggestions or research directions came from 136 scholars. In all, 223 scholars entered collaboration or research exchange across 230 threads, including 32 joint-paper collaborations. The programme honoured 70 opt-out requests (6.6%). The **33-hour instrumented trace** recorded 31 brief human messages guiding six kernel-verified Lean 4 units and 52 early refutations.

The benchmark, matched-problem control, ablations, and audit support the methodology.

2. **Three-Family External Blinded Benchmark ($N=30$, 90 evaluations) & Matched-Problem Control ($n=6$ domains, 18 manuscripts, 54 evaluations)**: Across 30 external manuscripts scored blindly by **OpenAI Codex (`gpt-6.1-sol`)**, **Anthropic Claude (`claude-opus-5-5`)**, and **Google Gemini** (Kendall $W = 0.828$), collaborative preprints have the highest mean score under every judge (260/300 cross-cohort wins over autonomous AI; $p \le 0.0149$). Two of ten human-only preprints score at most 4.4 under every judge. The collaborative minima are 7.3, 5.9, and 7.2 under Codex, Claude, and Gemini, respectively. The remaining human-only preprints have comparable means and sample SDs to the collaborative cohort. In a three-arm matched-problem control across all six specialist classes (`quant-ph`, `math.CO`, `math.NT`, `cs.IT`, `math.GR`, `cs.FL`; $W = 0.968$), adding isolated Python execution raises autonomous resolution of pre-specified checkpoints from 13/18 to 18/18 under Codex audit (`gpt-6.1-sol`, `high`). The checkpoints are the main results of the corresponding collaborative preprints (reference 18/18), fixed in the script before autonomous runs. The public design issue omits the checkpoint list. H+AI collaboration still wins 6/6 pairings over AI-only+execution under both cross-family referees even when excluding literature attribution (Claude $+0.72$, Gemini $+0.80$; paired $p = 0.03125$).
3. **Two-Tier Controlled Mechanistic Ablations ($N=20$ statement-level; $N=30$ three-stratum Lean 4 proof-step gate)**: On 20 novel research claims, the prose union yields **3/10** false positives and the executable gate **0/10** (one-sided 95% upper bound 25.9%, precision **100.0%**, F1 **94.7%**). On an expanded three-stratum proof-soundness benchmark ($N=30$: 10 false statements, 10 true theorems with fatal proof gaps, 10 audited sound proofs), Tier-1 Python statement-counterexample search scores **0/10** on buggy proofs of true theorems, whereas a Tier-2 standalone **Lean 4 kernel proof-step obligation gate** catches **20/20** defects with **0/10** false positives and backs all **20/20** rejections with kernel-checked witnesses, versus **0/20** for each prose arm. The Lean files contain zero `sorry`, zero `native_decide` and use only standard axioms.
4. **Stratified Public Admission-Gate & Declaration-Level Reuse Audit**: Across **25,375** completed pull requests (`the-omega-institute/trureturing`), 100% of all 2,024 closed-unmerged PRs are separated into 1,247 formal Lean PRs (61.6%; 90.2% substantive anti-inflation, Lean/CI failure, or refutation rejections; 50.1% red CI) versus 777 infrastructure/docs PRs (38.4%), alongside July–November tracking of closures, issue-link signals, escape-witness mentions and the share of merged formal PRs with more than one commit and a 20,674-module Lean tree audit showing **85.9%** (25,887/30,128) of internal import edges carry direct declaration-level references.

## Repository Layout

- `paper/` — Canonical LaTeX manuscript (`main.tex`, `references.bib`, generated tables and TikZ figures).
- `data/benchmark/` — Archived JSON records for all 90 external benchmark evaluations, the 18-manuscript matched-problem control (`matched6_control/`: 54 three-family blind evaluations + model-scored pre-specified checkpoint audits), longitudinal revisions (`benchmark_summary.json`), the exact arXiv antipode check (`external_flag_checks/`), both mechanistic ablations (`ablation_obligation_threshold.json`, `ablation30_two_tier_summary.json`, Python scripts in `arm4_scripts/` & `arm4_scripts_n30/`, 20 standalone kernel-verified Lean 4 witnesses in `arm5_lean_witnesses/`, and `v1_paraphrase_audit/`), and the stratified 25,375-PR & 20,674-module audit (`exp3_deep_audit.json`).
- `data/collaborative-arxiv.json` — Manifest of the 20 public arXiv preprints written under the workflow, with current public versions rechecked on 3 December 2026.
- `scripts/` — Deterministic manuscript build and audit pipeline (`build_paper.py`, `render_benchmark.py`, `render_corpus.py`) plus archived selection, blinding, Lean-verification, and scoring scripts (`scripts/benchmark/`).

## Reproducing the Manuscript and Checks

```bash
# Rebuild all tables, figures, and the audited 35-page PDF (requires XeLaTeX + BibTeX + Python 3)
TZ=UTC FORCE_SOURCE_DATE=1 python3 scripts/build_paper.py

# Re-run any individual executable counterexample witness from the statement ablation
python3 data/benchmark/arm4_scripts/verify_ab_01.py

# Replay any standalone Lean 4 kernel proof-step witness (requires standalone Lean 4, zero Mathlib)
lean data/benchmark/arm5_lean_witnesses/gap_m30_03.lean
```

## Community Revisions and Versioned Publishing

This repository is the living collaborative source for the manuscript. Readers, referees, and collaborators are warmly invited to [open an Issue](https://github.com/mathesis-papers/human-in-the-loop-automated-research/issues/new/choose) to report typos, check proofs or statistics, suggest missing references, or propose follow-up ablations. See [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`CHANGELOG.md`](CHANGELOG.md) for how accepted revisions are bundled into immutable tagged releases (`v1.0`, `v1.1`, ...) and published to Mathesis.

## Citation

Use the [citation metadata](CITATION.cff) or the following BibTeX entry for the programme edition.

```bibtex
@misc{chew2026hitl,
  title        = {Human-in-the-Loop Automated Research: Verification-Centered Scientific Discovery},
  author       = {Chew, Chloe and Deng, Abigail and Huang, Zongzhe and Li, Louis and Liang, Rona and Lim, Kai Huei and Lim, Kai Wei and Liu, Yitian and Ma, Haobo and Niu, Wen and Su, Jianwei and Tan, Calvin and Wang, Haylee and Wang, Jason and Wang, Shining and Zhang, Wenlin},
  year         = {2026},
  month        = dec,
  version      = {v1.2},
  publisher    = {Mathesis},
  url          = {https://mathesis-omega-research.apps.chrono-ai.fun/papers/human-in-the-loop-automated-research?version=2}
}
```

---

### 中文简介

[Mathesis 的 v1.2 研究计划版](https://mathesis-omega-research.apps.chrono-ai.fun/papers/human-in-the-loop-automated-research?version=2) 在封面列出 46 所机构。完整目录按共同署名、科研通信和单向联络分列 700 所机构，统计截至 2026 年 12 月 29 日。研究正文保留 12 月 3 日的数据。

本仓库为方法学论文《人在回路的自动化科研：以验证为中心的科学发现》的公开源码、实验数据与可复现脚本仓库。`v1.0` 正式版本现已发布于 [Mathesis](https://mathesis-omega-research.apps.chrono-ai.fun/papers/human-in-the-loop-automated-research?version=1) 并归档至 Zenodo（版本 DOI：[`10.5281/zenodo.24626946`](https://doi.org/10.5281/zenodo.24626946)，全版本 Concept DOI：[`10.5281/zenodo.24626945`](https://doi.org/10.5281/zenodo.24626945)）。欢迎各界学者和合作者直接通过 [GitHub Issues](https://github.com/mathesis-papers/human-in-the-loop-automated-research/issues) 提出修改意见、数学/统计复核意见或补充实验建议；每次阶段性修订将以不可变版本标签（`v1.0`、`v1.1` 等）冻结发布并同步展示至 Mathesis 平台。
