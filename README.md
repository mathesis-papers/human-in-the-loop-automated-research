# Human-in-the-Loop Automated Research: Verification-Centered Scientific Discovery

**Methodology manuscript** — open for community feedback, verification checks, and iterative revision.

- [Read the open research edition on Mathesis (v1.4)](https://mathesis-omega-research.apps.chrono-ai.fun/papers/human-in-the-loop-automated-research?version=4)
- **Zenodo Archive DOI (`v1.0`)**: [`10.5281/zenodo.24626946`](https://doi.org/10.5281/zenodo.24626946) (All-versions Concept DOI: [`10.5281/zenodo.24626945`](https://doi.org/10.5281/zenodo.24626945))
- **Latest PDF**: [`paper.pdf`](paper.pdf) (35 A4 pages, also mirrored at [`main.pdf`](main.pdf) and [`output/pdf/research-lifecycle.pdf`](output/pdf/research-lifecycle.pdf))
- **LaTeX Source**: [`paper/main.tex`](paper/main.tex) and [`paper/references.bib`](paper/references.bib) (83 external references)
- **License**: Creative Commons Attribution 4.0 International ([`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt))
- **Suggest a Revision or Check**: [Open a GitHub Issue](https://github.com/mathesis-papers/human-in-the-loop-automated-research/issues/new/choose)

## Research programme

What did the final proof leave out? In one public [Lean4Human discussion](https://github.com/lean4human/L4H-20261211-080908-C862-CaroGraswaldOptimalKyFanIndexForLindbladGenerators/issues/2), two contributors narrowed a question about quantum noise to two integers. A third proved which answer was right. [Section 4.1.1](paper.pdf#page=11) follows this exchange and traces how an idea and a piece of proof code moved between two quantum games. The [29 December snapshot](data/overview-2026-12-29.json) records 3,677 proofs and 1,499 disproofs across the catalogue.

The [programme cover](paper.pdf#page=1) lists 48 selected affiliations. The [directory](paper.pdf#page=30) groups 700 institutions by the strongest documented connection with individual researchers through 29 December 2026.

- 18 affiliations appear on joint preprints. The names link to the papers.
- At 331 further institutions, researchers exchanged ideas or correspondence with us.
- At another 351 institutions, we have a record of outgoing email only.

We used published affiliations, academic profiles and institutional email domains. We combined variants of the same name and omitted ambiguous matches. The directory records contact with individuals. Inclusion implies no institutional endorsement. The [cover source](paper/institutions-cover.tex) identifies each mark and its original source. Names and marks remain the property of their respective owners.

<details>
<summary>Authors and affiliations</summary>

Chloe Chew<sup>1</sup>, Abigail Deng<sup>1</sup>, Zongzhe Huang<sup>1</sup>, Louis Li<sup>1</sup>, Rona Liang<sup>1</sup>, Kai Huei Lim<sup>1</sup>, Kai Wei Lim<sup>1</sup>, Yitian Liu<sup>1</sup>, Haobo Ma<sup>1</sup>, Wen Niu<sup>1</sup>, Jianwei Su<sup>1</sup>, Calvin Tan<sup>1</sup>, Haylee Wang<sup>1</sup>, Jason Wang<sup>1</sup>, Shining Wang<sup>1</sup>, Wenlin Zhang<sup>1,2</sup>

<sup>1</sup>ChronoAI Pte Ltd, Singapore &nbsp;&nbsp; <sup>2</sup>National University of Singapore, Singapore  
*Authors are listed in alphabetical order by surname.*

</details>

## Overview

How can researchers build on one another's work with AI while a problem is still open? We describe a research process in which people choose the questions and judge the arguments, AI agents search for proofs and counterexamples, and Lean 4 checks formal submissions. A shared record preserves partial results and the questions they leave open. Each accepted proof becomes available for the next investigation. We evaluate this approach to human-in-the-loop recursive self-improvement through a blinded manuscript benchmark, a six-domain comparison, verification ablations and an audit of 25,375 completed pull requests. The programme brought together 223 scholars at institutions in 38 countries and regions for collaboration or research exchange. On 29 December 2026, the public Lean4Human catalogue held 5,176 verified results in mathematics and physics. We trace two paths through that record. Three accounts contributed successive bounds and the exact answer to a question about quantum noise. In two quantum games, an idea from the first problem led to a counterexample for the second, whose proof supplied lemmas for the first. Both cases show what researchers can learn from the steps leading up to an accepted proof.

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
  version      = {v1.4},
  publisher    = {Mathesis},
  url          = {https://mathesis-omega-research.apps.chrono-ai.fun/papers/human-in-the-loop-automated-research?version=4}
}
```

---

### 中文简介

[Mathesis 的 v1.4 开放科研版](https://mathesis-omega-research.apps.chrono-ai.fun/papers/human-in-the-loop-automated-research?version=4) 在第 4.1.1 节追踪三位贡献者如何逐步解答一道量子噪声问题，以及两道量子博弈问题如何互相借鉴。原研究数据保持不变。12 月 29 日的独立快照收录 5,176 项核验结果。封面列出 48 家机构，完整目录将 700 家机构按研究者的合著、双向通信和单向联络记录分列。

本仓库为方法学论文《人在回路的自动化科研：以验证为中心的科学发现》的公开源码、实验数据与可复现脚本仓库。`v1.0` 正式版本现已发布于 [Mathesis](https://mathesis-omega-research.apps.chrono-ai.fun/papers/human-in-the-loop-automated-research?version=1) 并归档至 Zenodo（版本 DOI：[`10.5281/zenodo.24626946`](https://doi.org/10.5281/zenodo.24626946)，全版本 Concept DOI：[`10.5281/zenodo.24626945`](https://doi.org/10.5281/zenodo.24626945)）。欢迎各界学者和合作者直接通过 [GitHub Issues](https://github.com/mathesis-papers/human-in-the-loop-automated-research/issues) 提出修改意见、数学/统计复核意见或补充实验建议；每次阶段性修订将以不可变版本标签（`v1.0`、`v1.1` 等）冻结发布并同步展示至 Mathesis 平台。
