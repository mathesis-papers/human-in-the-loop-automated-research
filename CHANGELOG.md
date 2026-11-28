# Changelog

All notable immutable versions of *Human-in-the-Loop Automated Research: Verification-Centered Scientific Discovery* are documented here.

## v1.1 (PR) — 2026-11-29

Strengthened causal controls, Lean 4 proof-step verification ablation, and stratified repository audit (`27` A4 pages, SHA-256 `6d750a7732fae6e26a97fa5e12b04539370ff965a59abdd7bad0c3d41fb94c62`; resolves Issues #1, #2, #3).

- **Same-problem, matched-domain three-arm causal control (#3)**: Added six flagship problems spanning all six specialist arXiv categories (`quant-ph`, `math.CO`, `math.NT`, `cs.IT`, `math.GR`, `cs.FL`; 18 anonymized manuscripts; 54 three-family blind evaluations; Kendall $W = 0.963$ overall, $W = 0.843$ excluding literature attribution). Holding the autonomous model fixed (`gpt-6.1-sol`, `high`), isolated Python execution raises objective pre-registered ground-truth checkpoints from 13/18 (4/6 problems) to 18/18 (6/6), while H+AI collaboration still wins 6/6 pairings over AI-only+execution under both cross-family referees (Claude $+0.72$, Gemini $+0.80$; paired $p = 0.03125$) even strictly excluding literature attribution, while empirically exposing self-family preference under Codex ($+0.18$).
- **Two-tier three-stratum mechanistic ablation with Lean 4 proof-step kernel gate (#1)**: Expanded blinded ablation to $N = 30$ (10 false statements, 10 true theorems with fatal proof gaps, 10 audited self-contained sound proofs). Tier-1 Python statement-counterexample search scores 9/10 on false statements yet 0/10 on true theorems with buggy proofs; Tier-2 standalone Lean 4 proof-step auditing achieves 10/10 false-statement recall, 10/10 buggy-proof recall, and 0/10 false positives ($p = 3.0 \times 10^{-8}$), archiving 20 standalone zero-`sorry`, zero-`native_decide`, standard-axiom `.lean` witnesses (`data/benchmark/arm5_lean_witnesses/`) plus the v1.0 compressed-paraphrase Lean 4 audit witness (`data/benchmark/v1_paraphrase_audit/gap_valid03_majorization.lean`).
- **Stratified all-time PR rejection taxonomy, longitudinal gate evolution, and declaration-level reuse audit (#2)**: Inspected 100% of all 2,024 closed-unmerged PRs (across 25,375 completed PRs in `the-omega-institute/trureturing`), separating 1,247 formal Lean PRs (61.6%) from 777 infra/docs PRs (38.4%); documented 90.2% substantive formal rejections (57.5% anti-inflation/duplicate/superseded, 21.2% Lean/CI failure, 11.6% math refutation/obstacle; 50.1% red CI), the September 2026 gate-rollout inflection (closed rate $5.2\% \to 12.1\%$, escape-witness rate $11.8\% \to 55.0\%$), and pinned-tree (`b4833c0`, 20,674 Lean modules, zero `sorry` in frozen layers) declaration-level reuse (25,887/30,128 = 85.9% of internal import edges carry direct declaration references; 851 core hubs reused by $\ge 5$ downstream modules).
- **Expository tightening**: Focused Future Outlook strictly on deductive sciences, formal philosophy, legal/normative logic, economic theory, and verified systems engineering.

## v1.0 — 2026-11-27

Initial public methodology release (`24` A4 pages, SHA-256 `e3c392b39a07ec9d60c55753d9ff5140bd24a830343c83e139c94fbb350c9794`).

- Expanded blinded external benchmark to $N = 30$ public manuscripts ($n = 10$ per cohort) across three named frontier model families (OpenAI Codex `gpt-6.1-sol`, Anthropic Claude `claude-opus-5-5`, and Google Gemini; 90 evaluations; Kendall $W = 0.828$; exact 184,756-split permutation tests).
- Added controlled 20-claim mechanistic ablation comparing single-family prose review, cross-family prose union/intersection, and an executable counterexample obligation gate (FPR $30\% \to 0\%$, precision $100\%$, F1 $94.7\%$), archiving all 20 executable Python verification scripts.
- Added large-scale public admission-gate audit of 24,925 completed Lean 4 contributions (and 1,000 recent consecutive PRs) in `the-omega-institute/trureturing`.
- Integrated 78 external references including 2026 scholarly discourse on scientific slop, proof indigestion, and peer-review obligation thresholds.
- Standardized author affiliations (`ChronoAI Pte Ltd, Singapore`; Wenlin Zhang additionally `National University of Singapore, Singapore`, alphabetical order by surname) and AI usage statement.
