# Changelog

All notable immutable versions of *Human-in-the-Loop Automated Research: Verification-Centered Scientific Discovery* are documented here.

## v1.4 · 2026-12-30

The [programme cover](https://mathesis-omega-research.apps.chrono-ai.fun/api/v1/collected-papers/human-in-the-loop-automated-research/files/pdf?version=4#page=1) now identifies the project as Lean4Human (The Omega Institute). The study, authors, affiliations and [directory of 700 institutions](https://mathesis-omega-research.apps.chrono-ai.fun/api/v1/collected-papers/human-in-the-loop-automated-research/files/pdf?version=4#page=30) are unchanged.

SHA-256 of the 35-page PDF is `acb9027dbc7b696e8407fe50b5a94c2cd2e082ddadfe89403d792b7e57be4ebf`.

## v1.3 · 2026-12-30

How does one researcher pick up where another left off? [Section 4.1.1](https://mathesis-omega-research.apps.chrono-ai.fun/api/v1/collected-papers/human-in-the-loop-automated-research/files/pdf?version=3#page=11) follows three contributors from a partial bound on quantum noise to an exact answer. It then traces a construction from one quantum game to a second and follows the proof code back to the first. The Lean4Human snapshot records 5,176 verified results on 29 December 2026. The [directory of 700 institutions](https://mathesis-omega-research.apps.chrono-ai.fun/api/v1/collected-papers/human-in-the-loop-automated-research/files/pdf?version=3#page=30) groups affiliations by coauthorship, two-way correspondence and outgoing contact.

The cover lists 48 selected affiliations. The directory records 18 coauthor affiliations, two-way correspondence at another 331 institutions, and outgoing contact at 351. The authors, original study cohorts, benchmark data, table and figure numbering remain unchanged. The source includes the [dated catalogue snapshot](data/overview-2026-12-29.json) and the sources for the cover artwork.

SHA-256 of the 35-page PDF is `cdf7f63e478bfcbe7bdc2beb9beb2668665348d765c43c9b3682b594085762b9`.

## v1.2 — 2026-12-29

This edition opens with the research programme and adds a [directory of 700 institutions](https://mathesis-omega-research.apps.chrono-ai.fun/api/v1/collected-papers/human-in-the-loop-automated-research/files/pdf?version=2#page=30). Coauthors listed 18 affiliations on joint preprints. We exchanged correspondence with researchers at 330 more institutions and wrote to researchers at another 352. The directory reflects contact through 29 December 2026. The 28-page study dated 3 December remains unchanged. It includes the 20-preprint inventory, the six-domain comparison, the Lean proof audit and the analysis of 25,375 pull requests.

The research paper occupies physical pages 2–29, with its original page numbers. The cover lists 46 institutions and links to the full directory on physical pages 30–35. Institution names in the first group link to the joint preprints on arXiv. Each institution appears once. The original study counts individual scholars. The original authors and their affiliations remain on the title page.

SHA-256 of the 35-page PDF is `442a2947b57863bfd0c1c3a4737583d34fcf2ee0ac450bb7e7d6f285a03d9d46`.

## v1.1 — 2026-12-03

Strengthened matched-problem controls, Lean 4 proof-step verification ablation, and stratified repository audit (`28` A4 pages, SHA-256 `837d5ad0f6d8f4101cc73b9330d155c890890f5538b384343742137e29c2c7a9`; resolves Issues #1, #2, #3).

- **Three-arm matched-problem control (#3)**: Added six flagship problems spanning all six specialist arXiv categories (`quant-ph`, `math.CO`, `math.NT`, `cs.IT`, `math.GR`, `cs.FL`; 18 anonymized manuscripts; 54 three-family blind evaluations; Kendall $W = 0.968$ overall, $W = 0.847$ excluding literature attribution). Holding the autonomous model fixed (`gpt-6.1-sol`, `high`), isolated Python execution raises autonomous resolution of pre-specified checkpoints from 13/18 (4/6 problems) to 18/18 (6/6) under Codex audit (`gpt-6.1-sol`, `high`), while H+AI collaboration still wins 6/6 pairings over AI-only+execution under both cross-family referees (Claude $+0.72$, Gemini $+0.80$; paired $p = 0.03125$) even strictly excluding literature attribution, with a smaller margin under Codex ($+0.18$).
- **Two-tier three-stratum mechanistic ablation with Lean 4 proof-step kernel gate (#1)**: Expanded blinded ablation to $N = 30$ (10 false statements, 10 true theorems with fatal proof gaps, 10 audited self-contained sound proofs). Tier-1 Python statement-counterexample search scores 9/10 on false statements yet 0/10 on true theorems with buggy proofs; Tier-2 standalone Lean 4 proof-step auditing achieves 10/10 false-statement recall, 10/10 buggy-proof recall, and 0/10 false positives, archiving 20 standalone zero-`sorry`, zero-`native_decide`, standard-axiom `.lean` witnesses (`data/benchmark/arm5_lean_witnesses/`) plus the v1.0 compressed-paraphrase Lean 4 audit witness (`data/benchmark/v1_paraphrase_audit/gap_valid03_majorization.lean`).
- **Stratified all-time PR rejection taxonomy, longitudinal gate evolution, and declaration-level reuse audit (#2)**: Inspected 100% of all 2,024 closed-unmerged PRs (across 25,375 completed PRs in `the-omega-institute/trureturing`), separating 1,247 formal Lean PRs (61.6%) from 777 infra/docs PRs (38.4%); documented 90.2% substantive formal rejections (57.5% anti-inflation/duplicate/superseded, 21.2% Lean/CI failure, 11.5% math refutation/obstacle; 50.1% red CI), the September 2026 gate-rollout inflection (closed rate $5.2\% \to 12.1\%$, escape-witness mention rate $11.8\% \to 55.0\%$), and pinned-tree (`b4833c0`, 20,674 Lean modules, zero `sorry` in frozen layers) declaration-level reuse (25,887/30,128 = 85.9% of internal import edges carry direct declaration references; 851 core hubs reused by $\ge 5$ downstream modules).
- **Expository tightening**: Focused Future Outlook strictly on deductive sciences, formal philosophy, legal/normative logic, economic theory, and verified systems engineering.

- **Ablation comparisons and witness counts**: Defined Fisher association tests by arm, added the unpaired Fisher and paired McNemar comparisons on valid theorems and the exact upper bound for 0/10 false positives, and reported kernel-checked witness coverage against the prose arms.
- **External benchmark and matched control checks**: Reported the two-preprint low-score tail and the remaining-cohort summaries, archived the exact arXiv antipode check in `data/benchmark/external_flag_checks/`, and corrected the rank, median reference count and tie-adjusted matched-control concordance.
- **Admission-gate audit definitions**: Documented the path and title rules for formal PRs, the keyword and CI rules for closed PRs, and the measures for issue-link signals, escape-witness mentions and merged PRs with more than one commit.
- **Public preprint inventory** now covers 20 arXiv preprints as of 2 December 2026, including three new November submissions and the current Gaussian approximation revision (`2610.05623v3`). External scholars coauthored 19, and the team published one after external confirmation.
- **Matched-problem checkpoint protocol**: Clarified that the checkpoints are the main results of the corresponding collaborative preprints (reference 18/18), fixed in the script before the autonomous runs and scored by a Codex model auditor. The checkpoint list was not publicly preregistered.
- **arXiv preparation**: Shortened the abstract to fit arXiv's limit, dated the title page 3 December 2026, and revised the AI-use statement to point to the archived scripts and data for reproduction.
- **External benchmark reporting**: Described the two low-scoring human-only preprints by field and topic in Section 4.3 and retained their identifiers in the appendix cohort list.
- **Scholar-engagement reporting** now distinguishes coauthorship from team publication after external confirmation and identifies `arXiv:2611.01064` in Appendix B and the generated inventory.
- **Methodology and evidence**: Revised the abstract, Introduction, and Conclusion to foreground the methodology, its public preprints, and external scholarly engagement, with the controlled studies and audit as supporting evidence.
- **Scholar-engagement snapshot (3 December 2026).** Of 1,066 scholars contacted, 509 replied (47.7%). In total, 380 scholars returned positive assessments and 152 of them confirmed in writing that the result sent to them is correct. Suggestions or research directions came from 136 scholars. In all, 223 scholars entered collaboration or research exchange across 230 threads, including 32 joint-paper collaborations. The programme honoured 70 opt-out requests (6.6%). The 3 December recheck confirmed that the 20-preprint inventory was unchanged.
- **Expository pass**: Stated programme outcomes and engagement results directly and removed redundant qualifiers in the outcomes, trace and benchmark subsections, the programme-scope table, Limitations and Conclusion; no number changes.
- **Final pre-submission pass.** Reordered Section 4 to lead with the public preprints and scholar engagement, followed by the instrumented trace and supporting analyses. Corrected the scope of three preprint summaries, refined benchmark wording and cross-references, and synchronized the abstract and v1.1 release metadata.
- **Human-in-the-loop recursive self-improvement.** Named the methodology's core mechanism in the abstract, Introduction, Section 3 and Conclusion: verified results, executable review targets and refined gates from one cycle become the base of the next under human direction, with declaration-level reuse (85.9% of internal import edges) as its measure. Stated the outcomes in the first person as collaboration with 223 scholars at institutions in 38 countries and regions that has led to 20 arXiv preprints, placed the methodology among recent recursive self-improvement work (Good 1966, Darwin Gödel Machine, AIDE², Dream-RSI and a 2026 survey), added five references (83 in total) and the keyword.

## v1.0 — 2026-11-27

Initial public methodology release (`24` A4 pages, SHA-256 `e3c392b39a07ec9d60c55753d9ff5140bd24a830343c83e139c94fbb350c9794`; [Mathesis `v1.0`](https://mathesis-omega-research.apps.chrono-ai.fun/papers/human-in-the-loop-automated-research?version=1); Zenodo DOI [`10.5281/zenodo.24626946`](https://doi.org/10.5281/zenodo.24626946), Concept DOI [`10.5281/zenodo.24626945`](https://doi.org/10.5281/zenodo.24626945)).

- Expanded blinded external benchmark to $N = 30$ public manuscripts ($n = 10$ per cohort) across three named frontier model families (OpenAI Codex `gpt-6.1-sol`, Anthropic Claude `claude-opus-5-5`, and Google Gemini; 90 evaluations; Kendall $W = 0.828$; exact 184,756-split permutation tests).
- Added controlled 20-claim mechanistic ablation comparing single-family prose review, cross-family prose union/intersection, and an executable counterexample obligation gate (FPR $30\% \to 0\%$, precision $100\%$, F1 $94.7\%$), archiving all 20 executable Python verification scripts.
- Added large-scale public admission-gate audit of 24,925 completed Lean 4 contributions (and 1,000 recent consecutive PRs) in `the-omega-institute/trureturing`.
- Integrated 78 external references including 2026 scholarly discourse on scientific slop, proof indigestion, and peer-review obligation thresholds.
- Standardized author affiliations (`ChronoAI Pte Ltd, Singapore`; Wenlin Zhang additionally `National University of Singapore, Singapore`, alphabetical order by surname) and AI usage statement.
