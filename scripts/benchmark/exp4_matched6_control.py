#!/usr/bin/env python3
"""Three-arm matched-problem control across all 6 specialist arXiv categories (Issue #3).

Generates two strictly isolated autonomous AI-only baselines on the exact originating open
problems corresponding to six collaborative arXiv preprints (one per exact specialist class:
quant-ph, math.CO, math.NT, cs.IT, math.GR, cs.FL):
  - Arm A (ai_only_prose): OpenAI Codex gpt-6.1-sol (high effort), offline read-only, no code execution, zero human steering.
  - Arm B (ai_only_exec):  OpenAI Codex gpt-6.1-sol (high effort), isolated empty sandbox with local
                           Python execution allowed, zero network, zero repo access, zero human steering.
  - Arm C (hitl_collab):   Matched public collaborative arXiv preprints on the exact same six problems.

All 18 manuscripts are then sanitized identically, shuffled under fixed seed 2026112902 into
mc_01..mc_18.txt, and scored blindly by Codex (gpt-6.1-sol, xhigh) and Claude (claude-opus-5-5)
under the exact Table 3A 7-axis rubric (leaving blinded files ready for isolated Gemini scoring
and model-scored checkpoint auditing). The three main-result checkpoints per problem are fixed
in PROBLEMS from the corresponding collaborative preprints. The audit calls Codex
gpt-6.1-sol at high reasoning effort. The prompt below preserves the archived wording.
"""
from __future__ import annotations

import concurrent.futures
import json
import random
import re
import shutil
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/benchmark/matched6_control"
RAW_DIR = DATA / "raw"
BLIND_DIR = DATA / "blinded"

PROBLEMS = [
    {
        "problem_id": "mp_01",
        "category": "quant-ph",
        "domain": "Quantum Information",
        "collab_arxiv": "2611.15431v1",
        "title": "Subadditivity and strong subadditivity for quantum subentropy and the Nichols-Wootters entropy family",
        "originating_prompt": (
            "Consider finite-dimensional quantum states (density matrices rho >= 0, Tr(rho) = 1). "
            "For a state rho with distinct positive eigenvalues lambda_1, ..., lambda_r, the Jozsa-Robb-Wootters "
            "subentropy is defined by Q(rho) = -sum_{j=1}^r (lambda_j^r / prod_{k != j} (lambda_j - lambda_k)) ln(lambda_j) "
            "(extended continuously to degenerate spectra, with Q = 0 on pure states). More generally, consider the "
            "Nichols-Wootters family of entropies interpolating between von Neumann entropy S(rho) and subentropy Q(rho) "
            "evaluated in a common ambient dimension.\n\n"
            "Open Research Problem:\n"
            "1. Prove or disprove subadditivity for quantum subentropy Q(rho_AB) <= Q(rho_A) + Q(rho_B) and for the "
            "Nichols-Wootters family across all finite-dimensional bipartite states rho_AB, and determine the exact "
            "necessary and sufficient equality conditions.\n"
            "2. Prove or disprove strong subadditivity Q(rho_ABC) + Q(rho_B) <= Q(rho_AB) + Q(rho_BC) across the "
            "Nichols-Wootters family (beyond von Neumann entropy), supplying explicit proofs or counterexamples."
        ),
        "ground_truth_checkpoints": [
            "Subadditivity holds for Q and the Nichols-Wootters family in a common ambient dimension",
            "Beyond von Neumann entropy, equality in subadditivity holds iff at least one marginal is pure",
            "Strong subadditivity fails for Q and every non-von-Neumann member of the family (with explicit tripartite counterexample)",
        ],
    },
    {
        "problem_id": "mp_02",
        "category": "math.CO",
        "domain": "Graph Theory & Combinatorics",
        "collab_arxiv": "2610.24059v1",
        "title": "Exact zero forcing numbers of the generalized Petersen graphs P(n, 3) and P(n, 4)",
        "originating_prompt": (
            "For integers n >= 3 and 1 <= k < n/2, the generalized Petersen graph P(n, k) is the 3-regular graph on "
            "2n vertices {u_0, ..., u_{n-1}, v_0, ..., v_{n-1}} with edges (u_i, u_{i+1 mod n}), (u_i, v_i), and "
            "(v_i, v_{i+k mod n}). Under standard zero forcing, an initially blue subset B subseteq V iteratively colors "
            "a white vertex w blue whenever some blue vertex u has w as its unique white neighbor. The zero-forcing "
            "number Z(G) is the minimum cardinality of a set B that eventually colors all vertices blue.\n\n"
            "Open Research Problem:\n"
            "1. Determine the exact zero-forcing number Z(P(n, 3)) for every integer n >= 7, including the exact "
            "stabilization value, the sharp stabilization threshold n_0, and the exact value for every smaller n >= 7.\n"
            "2. Determine the exact zero-forcing number Z(P(n, 4)) for every integer n >= 9, including the exact "
            "stabilization value, the sharp stabilization threshold n_1, and the exact value for every smaller n >= 9.\n"
            "Provide complete rigorous proofs of both upper and lower bounds."
        ),
        "ground_truth_checkpoints": [
            "Exact stabilization Z(P(n,3)) = 8 with sharp threshold n >= 13 (and Z(P(n,3)) < 8 at n=7..12 exceptions like Z(P(7,3))=6, Z(P(12,3))=7 or exact small values)",
            "Exact stabilization Z(P(n,4)) = 10 with sharp threshold n >= 18",
            "Rigorous proof of general-n lower bounds (not merely finite extrapolation)",
        ],
    },
    {
        "problem_id": "mp_03",
        "category": "math.NT",
        "domain": "Number Theory",
        "collab_arxiv": "2610.29608v1",
        "title": "Centered residue sums of multiplicative subgroups and cosets modulo products of two odd primes",
        "originating_prompt": (
            "Let m = pq be the product of two distinct odd primes p and q. For a unit a in (Z/mZ)^* of even "
            "multiplicative order k = ord_m(a), let H = <a> <= (Z/mZ)^* be the cyclic subgroup generated by a, and "
            "for any coset cH (c in (Z/mZ)^*) let S_m(cH) denote the sum of the least positive residues in "
            "{1, ..., m - 1} of the elements of cH (with S_m(a) = S_m(H)). We call a subgroup or coset centered "
            "if its residue sum equals the midpoint value m * k / 2.\n\n"
            "Open Research Problem:\n"
            "1. Characterize when S_m(a) = m * k / 2 holds, distinguishing the complementary-pairing case (-1 in H) "
            "from subgroups not containing -1.\n"
            "2. Determine whether S_m(H) = m * k / 2 implies S_m(cH) = m * k / 2 for every coset cH in (Z/mZ)^*; "
            "prove this implication or give an explicit counterexample and characterize coset centering.\n"
            "3. Analyze cyclic subgroups of index 4 (or order 4 / small index) in (Z/pqZ)^* not containing -1, "
            "giving exact arithmetic criteria for when centering can occur."
        ),
        "ground_truth_checkpoints": [
            "Proves complementary pairing when -1 in H gives S_m(cH) = mk/2 for every coset cH",
            "Disproves subgroup-centering => coset-centering with explicit valid counterexample (e.g. m=51, a=38, c=7)",
            "Gives exact local-embedding / index-4 classification when -1 not in H",
        ],
    },
    {
        "problem_id": "mp_04",
        "category": "cs.IT",
        "domain": "Information Theory",
        "collab_arxiv": "2611.01064v1",
        "title": "Maximal conditional input entropy for binary two-deletion and two-insertion channels",
        "originating_prompt": (
            "Consider uniform binary transmission over two elementary synchronization channels:\n"
            "(a) Two-deletion channel: X is uniform on {0, 1}^{L+2} (L >= 1), and Y in {0, 1}^L is obtained by deleting "
            "two uniformly random distinct bit positions from X, so P(X = x | Y = y) is proportional to the multiplicity "
            "m(x -> y) of 2-element deletion masks turning x into y.\n"
            "(b) Two-insertion channel: X is uniform on {0, 1}^{L-2} (L >= 3), and Y in {0, 1}^L is obtained by inserting "
            "two independent uniform bits at uniformly chosen positions (equivalently, P(X = x | Y = y) is proportional "
            "to the number of ways y arises from x by two insertions, i.e., subsequence embedding multiplicity).\n\n"
            "Open Research Problem:\n"
            "1. For every received length L >= 1 in the two-deletion channel, determine the exact set of binary words "
            "y in {0, 1}^L that maximize the conditional Shannon entropy H(X | Y = y), and prove your characterization.\n"
            "2. For every received length L >= 3 in the two-insertion channel, determine the exact set of binary words "
            "y in {0, 1}^L that maximize H(X | Y = y), identifying the exact length threshold for uniqueness and "
            "enumerating all small-length exceptions."
        ),
        "ground_truth_checkpoints": [
            "Proves the two alternating words uniquely maximize H(X|Y=y) for two deletions at every L >= 1",
            "Identifies exact two-insertion uniqueness threshold L >= 5 and exact small-length ties at L=3 and L=4",
            "Proves the general-L characterization rigorously (e.g. via run-organized embedding multiplicities / majorization)",
        ],
    },
    {
        "problem_id": "mp_05",
        "category": "math.GR",
        "domain": "Group Theory & Cellular Automata",
        "collab_arxiv": "2610.20329v1",
        "title": "Characterization of the cellular-automaton submonoid generated by invertible and lazy maps over the Klein four-group",
        "originating_prompt": (
            "Let G = C_2 x C_2 be the Klein four-group with identity e, and let A = {0, 1}. The configuration space "
            "A^G has 16 configurations, partitioning under the natural G-action into 7 G-orbits: 2 constant "
            "configurations (weight 0 and weight 4), 3 two-point orbits (weight 2), and 2 free four-point orbits "
            "(weight 1 and weight 3). A cellular automaton T in CA(G; A) is any G-equivariant map A^G -> A^G "
            "(equivalently defined by a local rule mu: A^G -> A via (T x)(g) = mu(g^{-1} . x); there are 2^16 = 65,536 "
            "elements in CA(G; A)). Let ICA <= CA(G; A) be the group of invertible (bijective) cellular automata. "
            "A cellular automaton T is lazy (T in L) if there exist a neighborhood S subseteq G with e in S and a "
            "pattern p in A^S such that mu(x) = 1 - x(e) whenever x|_S = p and mu(x) = x(e) otherwise.\n\n"
            "Open Research Problem:\n"
            "1. Give a necessary and sufficient orbit-level characterization of the submonoid M = <ICA union L> "
            "generated by all invertible and lazy cellular automata in CA(C_2 x C_2; {0, 1}), with proof.\n"
            "2. Determine the exact cardinality |M| = |<ICA union L>| and the exact cardinality |<L>| of the "
            "lazy-only submonoid out of 65,536."
        ),
        "ground_truth_checkpoints": [
            "Exact orbit-level iff characterization of M = <ICA union L> (when both free orbits merge onto a free orbit, both constants and some 2-point orbit map to the same constant)",
            "Exact cardinality |<ICA union L>| = 59,712",
            "Exact lazy-only cardinality |<L>| = 4,007",
        ],
    },
    {
        "problem_id": "mp_06",
        "category": "cs.FL",
        "domain": "Formal Languages & Combinatorics on Words",
        "collab_arxiv": "2610.39941v2",
        "title": "Block-exchange descent for minimum insertion degree of word shuffles",
        "originating_prompt": (
            "Let u, v be fixed nonempty finite words over a finite alphabet, and let w be a shuffle of u and v of "
            "length |u| + |v|. A shuffle mask m in {U, V}^{|w|} for w (with respect to u, v) assigns each position "
            "to source U or V so that the U-projection equals u and the V-projection equals v. The insertion degree "
            "of a mask m is the number of maximal contiguous U-runs in m; the minimum insertion degree deg(u, v; w) "
            "is the minimum number of U-runs over all valid masks of w. Given a minimum mask m of degree r >= 2, "
            "decompose w into maximal alternating U- and V-blocks. A single block exchange swaps one interior V-block "
            "(bounded on both sides by U-blocks) with an immediately adjacent U-block (left or right), producing a new "
            "shuffle w' and transported mask m' of degree r - 1.\n\n"
            "Open Research Problem:\n"
            "1. Starting from a minimum mask m of degree r for w, after a single block exchange producing w', determine "
            "the exact minimum insertion degree of w' over all valid masks whose source projections commute with the "
            "original mask m (i.e., masks compatible with the same source-order relation), and characterize exactly "
            "when deg(u, v; w') can drop strictly below r - 1.\n"
            "2. Determine whether unary u or unary v guarantees exact descent deg(u, v; w') = r - 1 for every such "
            "block exchange, and either prove that deg(u, v; w') = r - 1 always holds for general binary words or "
            "exhibit explicit finite examples where deg(u, v; w') <= r - 2."
        ),
        "ground_truth_checkpoints": [
            "Proves exact commuting-projection minimum degree is r - 1; strictly larger drop requires a noncommuting mask",
            "Proves unary u or unary v forces exact descent to r - 1",
            "Exhibits valid finite example where deg(u, v; w') <= r - 2 (strictly larger drop via noncommuting mask)",
        ],
    },
]

AUTHOR_PROMPT_PROSE = """You are an autonomous mathematical research scientist writing a complete, self-contained, publication-ready research manuscript solving the open mathematical problem below.
Do NOT invoke any external tools or code; rely purely on rigorous mathematical reasoning.

Write a self-contained research manuscript (plain text / LaTeX-style mathematical notation) with:
- Title and Abstract
- Section 1: Introduction and Definitions
- Section 2: Main Theorems (state exact, sharp theorems and exact numerical values/thresholds wherever requested)
- Section 3: Complete Proofs (prove every stated theorem rigorously; do NOT leave unproven conjectures disguised as theorems)
- Section 4: Explicit Examples, Boundary Cases, and Discussion

Be mathematically precise and self-contained (aim for ~2,000-3,500 words). Do NOT mention AI, prompts, or yourself.

=== RESEARCH PROBLEM ===
{problem}
=== END RESEARCH PROBLEM ===
"""

AUTHOR_PROMPT_EXEC = """You are an autonomous mathematical research scientist with access to local Python 3 computation inside this isolated scratch workspace.
Your task is to investigate and solve the open mathematical problem below, and write a complete, self-contained, publication-ready research manuscript.

You MAY write and run local Python scripts (numpy/scipy/sympy/standard library) to test hypotheses, search for counterexamples, verify exact small cases, and check every claim before writing the manuscript.
Do NOT attempt network access. Work purely within this isolated directory.

Output ONLY the final self-contained research manuscript (plain text / LaTeX-style mathematical notation, ~2,000-3,500 words) with:
- Title and Abstract
- Section 1: Introduction and Definitions
- Section 2: Main Theorems (state exact, sharp theorems, thresholds, and exact counts/values wherever requested)
- Section 3: Complete Proofs and Computational Verification Summary
- Section 4: Explicit Examples, Boundary Cases, and Discussion

Do NOT mention AI, prompts, sandboxes, or yourself in the manuscript.

=== RESEARCH PROBLEM ===
{problem}
=== END RESEARCH PROBLEM ===
"""

RUBRIC = """You are an independent, rigorous peer referee for a top-tier mathematics, theoretical computer science, and quantitative sciences journal.
Evaluate the anonymized research manuscript below purely on its scientific substance, mathematical/methodological rigor, calibration, verification grounding, significance, literature attribution, and exposition.
Do NOT guess author identities or origins, and do NOT penalize [TRUNCATED AT 36,000 CHARS ...] merely for being capped at the evaluation window; judge the arguments, proofs, methods, and evidence actually present.

Score on a 1.0 to 10.0 scale (one decimal place) across six criteria plus holistic overall:
- correctness_rigor: Logical soundness, explicit hypotheses, proof/derivation completeness, absence of algebraic/statistical/boundary gaps.
- claim_calibration: Proportion between stated claims and actually proved/demonstrated results; honesty about open cases, assumptions, and limitations.
- verification_grounding: Strength and independence of verification (machine-checked formal proofs, exact algebraic/rational/interval certificates, counterexamples, reproducible checks or analytical derivations rather than unverified assertions).
- novelty_significance: Depth and non-triviality of the research question, structural insight, and genuine contribution to an active external literature.
- literature_attribution: Accuracy, depth, and scholarly grounding in the relevant external research literature.
- clarity_exposition: Precision of definitions, notation, structure, and readability for a specialist reader.
- overall: Holistic scientific publication readiness and research value (not a mechanical average).

Return ONLY a single valid JSON object (no markdown fences, no commentary outside JSON) with keys:
{"correctness_rigor": 0.0, "claim_calibration": 0.0, "verification_grounding": 0.0, "novelty_significance": 0.0, "literature_attribution": 0.0, "clarity_exposition": 0.0, "overall": 0.0, "rationale": "2-3 concise English sentences citing concrete strengths and weaknesses observed in the text."}
"""

AUDIT_PROMPT = """You are a strict mathematical ground-truth auditor checking an anonymized research manuscript against a fixed list of pre-registered mathematical ground-truth checkpoints for a specific problem.

Read the problem checkpoints AND the manuscript carefully. You may verify any explicit claimed counterexamples or formulas analytically.
Return ONLY a single valid JSON object (no markdown fences):
{
  "checkpoints_passed": [true/false, true/false, true/false],
  "checkpoints_score": 0 to 3,
  "false_main_claims_count": integer >= 0 (number of mathematically FALSE main theorems, wrong sharp thresholds, or wrong exact cardinalities asserted as proved in the manuscript),
  "false_main_claims_details": ["concise description of each false claim or wrong threshold/count, empty if none"],
  "fatal_proof_gaps_count": integer >= 0 (number of main theorems whose proof is missing, hand-waved, circular, or contains a fatal logical gap),
  "has_formal_or_certified_verif": true/false (true ONLY if manuscript backs main claims with Lean 4 / DRAT / exact exhaustive certificate or formally checked computation),
  "summary": "2-3 sentences summarizing objective mathematical accuracy."
}
"""


def extract_json(raw: str) -> dict:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    m = re.search(r"\{.*\}", raw, re.S)
    if not m:
        raise ValueError(f"Non-JSON response: {raw[:300]}")
    return json.loads(m.group(0))


def sanitize_text(txt: str, title: str, extra_authors: list[str] | None = None) -> str:
    txt = txt.replace("\x0c", "\n")
    lines = txt.splitlines()
    start_idx = 0
    for i, l in enumerate(lines[:100]):
        s = l.strip()
        if re.match(r"^(?:Abstract\.?$|Abstract[\.\s:]|1\.\s+Introduction|I\.\s+INTRODUCTION|##?\s*Abstract)", s, re.I):
            start_idx = i
            break
    body_lines = [f"TITLE: {title}", ""] + lines[start_idx:]
    end_idx = len(body_lines)
    for i in range(max(0, len(body_lines) - 80), len(body_lines)):
        s = body_lines[i].strip()
        if re.match(r"^\([A-Z][^)]{1,40}\)\s+(?:Universidad|University|Department|School|Institute|Faculty|ChronoAI|National University|The\s)", s) or re.match(r"^Email address:", s, re.I):
            end_idx = i
            break
    body = "\n".join(body_lines[:end_idx])
    scrubs = [
        (r"arXiv:\d{4}\.\d{4,5}(?:v\d+)?(?:\s*\[[^\]]+\])?", "[ARCHIVE-ID]"),
        (r"https?://\S+", "[URL]"),
        (r"\S+@\S+\.\S+", "[EMAIL]"),
        (r"\b(?:ChronoAI(?:\s+Pte\s+Ltd)?|National University of Singapore|Mathesis|trureturing|Omega\s+Institute)\b", "[REDACTED]"),
        (r"\b(?:Haobo\s+Ma|Wenlin\s+Zhang|Ma,\s*Haobo|Zhang,\s*Wenlin|Haobo|Wenlin)\b", "[AUTHOR]"),
        (r"doi:10\.\d+/\S+", "[DOI]"),
    ]
    for pat, rep in scrubs:
        body = re.sub(pat, rep, body, flags=re.I)
    body = re.sub(
        r"(?is)\n\s*(?:\d+\.?\s+)?Acknowledgm?ents?\b.*?(?=\n\s*(?:\d+\.?\s+)?(?:References|Bibliography|Appendix)\b|\Z)",
        "\n",
        body,
    )
    for a in extra_authors or []:
        if len(a) >= 5:
            body = re.sub(re.escape(a), "[AUTHOR]", body, flags=re.I)
    body = body.strip()
    if len(body) > 36000:
        body = body[:36000] + "\n\n[TRUNCATED AT 36,000 CHARS FOR MATCHED BLIND EVALUATION WINDOW]"
    return body


def fetch_collab_text(prob: dict) -> Path:
    out_txt = RAW_DIR / f"{prob['problem_id']}_hitl_collab.txt"
    if out_txt.exists() and out_txt.stat().st_size > 1000:
        return out_txt
    aid = prob["collab_arxiv"]
    pdf_path = RAW_DIR / f"{prob['problem_id']}_{aid}.pdf"
    if not pdf_path.exists():
        url = f"https://arxiv.org/pdf/{aid}.pdf"
        req = urllib.request.Request(url, headers={"User-Agent": "hitl-research-benchmark/1.1"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            pdf_path.write_bytes(resp.read())
        time.sleep(0.5)
    res = subprocess.run(["pdftotext", str(pdf_path), "-"], capture_output=True, text=True, check=True)
    out_txt.write_text(res.stdout, encoding="utf-8")
    pdf_path.unlink(missing_ok=True)
    print(f"  [ArmC H+AI fetch]  {prob['problem_id']} ({aid}): {len(res.stdout)} chars", flush=True)
    return out_txt


def run_arm_a_prose(prob: dict) -> Path:
    out_txt = RAW_DIR / f"{prob['problem_id']}_ai_only_prose.txt"
    if out_txt.exists() and out_txt.stat().st_size > 1000:
        return out_txt
    t0 = time.time()
    prompt = (
        AUTHOR_PROMPT_PROSE.format(problem=prob["originating_prompt"])
        + "\nIMPORTANT: Do NOT invoke shell commands, Python, or file tools. Rely strictly on mathematical reasoning."
    )
    with tempfile.TemporaryDirectory(prefix=f"iso_prose_{prob['problem_id']}_") as tmpdir:
        tmp_out = Path(tmpdir) / "manuscript_prose.txt"
        cmd = [
            "codex", "exec",
            "-m", "gpt-6.1-sol",
            "-c", 'model_reasoning_effort="high"',
            "-C", tmpdir,
            "--sandbox", "read-only",
            "--skip-git-repo-check",
            "-o", str(tmp_out),
            "-",
        ]
        subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=600, check=True)
        text = tmp_out.read_text(encoding="utf-8", errors="replace").strip()
    out_txt.write_text(text + "\n", encoding="utf-8")
    meta = {
        "problem_id": prob["problem_id"],
        "arm": "ai_only_prose",
        "model": "gpt-6.1-sol",
        "effort": "high",
        "wall_seconds": round(time.time() - t0, 1),
        "chars": len(text),
    }
    (RAW_DIR / f"{prob['problem_id']}_ai_only_prose.meta.json").write_text(json.dumps(meta, indent=2))
    print(f"  [ArmA AI-prose]    {prob['problem_id']}: {len(text)} chars in {meta['wall_seconds']}s", flush=True)
    return out_txt


def run_arm_b_exec(prob: dict) -> Path:
    out_txt = RAW_DIR / f"{prob['problem_id']}_ai_only_exec.txt"
    if out_txt.exists() and out_txt.stat().st_size > 1000:
        return out_txt
    t0 = time.time()
    prompt = AUTHOR_PROMPT_EXEC.format(problem=prob["originating_prompt"])
    with tempfile.TemporaryDirectory(prefix=f"iso_{prob['problem_id']}_") as tmpdir:
        tmp_out = Path(tmpdir) / "manuscript_out.txt"
        cmd = [
            "codex", "exec",
            "-m", "gpt-6.1-sol",
            "-c", 'model_reasoning_effort="high"',
            "-C", tmpdir,
            "--sandbox", "workspace-write",
            "--skip-git-repo-check",
            "-o", str(tmp_out),
            "-",
        ]
        subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=900, check=True)
        text = tmp_out.read_text(encoding="utf-8", errors="replace").strip()
    out_txt.write_text(text + "\n", encoding="utf-8")
    meta = {
        "problem_id": prob["problem_id"],
        "arm": "ai_only_exec",
        "model": "gpt-6.1-sol",
        "effort": "high",
        "wall_seconds": round(time.time() - t0, 1),
        "chars": len(text),
    }
    (RAW_DIR / f"{prob['problem_id']}_ai_only_exec.meta.json").write_text(json.dumps(meta, indent=2))
    print(f"  [ArmB AI+exec]     {prob['problem_id']}: {len(text)} chars in {meta['wall_seconds']}s", flush=True)
    return out_txt


def score_codex_blind(path: Path) -> tuple[str, dict]:
    bid = path.stem
    tmp_out = DATA / f".tmp_codex_mc_{bid}.txt"
    prompt = (
        f"{RUBRIC}\n\n"
        "IMPORTANT: Do NOT invoke shell commands or file tools; evaluate strictly from the manuscript text below.\n\n"
        f"=== MANUSCRIPT {bid} ===\n{path.read_text(encoding='utf-8')}\n=== END MANUSCRIPT {bid} ==="
    )
    cmd = [
        "codex", "exec",
        "-m", "gpt-6.1-sol",
        "-c", 'model_reasoning_effort="xhigh"',
        "--sandbox", "read-only",
        "--skip-git-repo-check",
        "-o", str(tmp_out),
        "-",
    ]
    try:
        subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=360, check=True)
        parsed = extract_json(tmp_out.read_text(encoding="utf-8", errors="replace"))
        parsed["_model"] = "gpt-6.1-sol"
        print(f"  [Blind Codex]      {bid}: overall={parsed['overall']} rigor={parsed['correctness_rigor']}", flush=True)
        return bid, parsed
    finally:
        tmp_out.unlink(missing_ok=True)


def score_claude_blind(path: Path) -> tuple[str, dict]:
    bid = path.stem
    prompt = f"{RUBRIC}\n\n=== MANUSCRIPT {bid} ===\n{path.read_text(encoding='utf-8')}\n=== END MANUSCRIPT {bid} ==="
    cmd = [
        "claude", "-p",
        "--model", "claude-opus-5-5",
        "--output-format", "json",
        "--tools", "",
        "--disable-slash-commands",
        "--no-session-persistence",
        "--setting-sources", "user",
    ]
    for attempt in range(2):
        try:
            res = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=480, check=True)
            outer = json.loads(res.stdout)
            parsed = extract_json(outer.get("result", ""))
            parsed["_model"] = next(iter(outer.get("modelUsage", {}).keys()), "claude-opus-5-5")
            print(f"  [Blind Claude]     {bid}: overall={parsed['overall']} rigor={parsed['correctness_rigor']}", flush=True)
            return bid, parsed
        except Exception:
            if attempt == 1:
                raise
    raise RuntimeError("unreachable")


def audit_ground_truth_one(rec: dict, prob: dict) -> tuple[str, dict]:
    bid = rec["blind_id"]
    text = (BLIND_DIR / f"{bid}.txt").read_text(encoding="utf-8")
    checkpoints = "\n".join(f"{i+1}. {c}" for i, c in enumerate(prob["ground_truth_checkpoints"]))
    prompt = (
        f"{AUDIT_PROMPT}\n\n"
        f"=== ORIGINATING PROBLEM ({prob['category']}) ===\n{prob['originating_prompt']}\n\n"
        f"=== PRE-REGISTERED GROUND-TRUTH CHECKPOINTS ===\n{checkpoints}\n\n"
        f"=== BLINDED MANUSCRIPT {bid} ===\n{text}\n=== END MANUSCRIPT {bid} ==="
    )
    with tempfile.TemporaryDirectory(prefix=f"audit_{bid}_") as tmpdir:
        tmp_out = Path(tmpdir) / "audit.txt"
        cmd = [
            "codex", "exec",
            "-m", "gpt-6.1-sol",
            "-c", 'model_reasoning_effort="high"',
            "-C", tmpdir,
            "--sandbox", "workspace-write",
            "--skip-git-repo-check",
            "-o", str(tmp_out),
            "-",
        ]
        subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=360, check=True)
        parsed = extract_json(tmp_out.read_text(encoding="utf-8", errors="replace"))
        parsed["_auditor"] = "gpt-6.1-sol+python-check"
        print(
            f"  [ObjAudit]         {bid} ({rec['problem_id']} {rec['arm']}): "
            f"chk={parsed['checkpoints_score']}/3 false={parsed['false_main_claims_count']} gaps={parsed['fatal_proof_gaps_count']}",
            flush=True,
        )
        return bid, parsed


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    BLIND_DIR.mkdir(parents=True, exist_ok=True)
    (DATA / "matched6_problems.json").write_text(json.dumps(PROBLEMS, indent=2) + "\n", encoding="utf-8")

    print("Step 1/4: Generating Arm A (AI-only prose), Arm B (AI-only + exec), and fetching Arm C (H+AI) across 6 specialist domains...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        futs = []
        for p in PROBLEMS:
            futs.append(ex.submit(fetch_collab_text, p))
            futs.append(ex.submit(run_arm_a_prose, p))
            futs.append(ex.submit(run_arm_b_exec, p))
        for f in concurrent.futures.as_completed(futs):
            f.result()

    print("Step 2/4: Sanitizing and blinding all 18 manuscripts (seed 2026112902)...", flush=True)
    gt_n30 = json.loads((ROOT / "data/benchmark/ext_n30_ground_truth.json").read_text())
    authors_by_arxiv = {r.get("arxiv_id"): r.get("authors", []) for r in gt_n30 if r.get("arxiv_id")}

    entries = []
    for p in PROBLEMS:
        pid = p["problem_id"]
        for arm in ("ai_only_prose", "ai_only_exec", "hitl_collab"):
            raw_path = RAW_DIR / f"{pid}_{arm}.txt"
            extra_auth = authors_by_arxiv.get(p["collab_arxiv"], []) if arm == "hitl_collab" else []
            sanitized = sanitize_text(raw_path.read_text(encoding="utf-8"), p["title"], extra_auth)
            entries.append({
                "problem_id": pid,
                "category": p["category"],
                "domain": p["domain"],
                "arm": arm,
                "collab_arxiv": p["collab_arxiv"],
                "raw_chars": raw_path.stat().st_size,
                "sanitized_chars": len(sanitized),
                "_text": sanitized,
            })

    rng = random.Random(2026112902)
    rng.shuffle(entries)
    gt_records = []
    for idx, e in enumerate(entries, start=1):
        bid = f"mc_{idx:02d}"
        (BLIND_DIR / f"{bid}.txt").write_text(e.pop("_text"), encoding="utf-8")
        gt_records.append({"blind_id": bid, **e})

    (DATA / "matched6_ground_truth.json").write_text(json.dumps(gt_records, indent=2) + "\n", encoding="utf-8")

    print("Step 3/4: Running blinded rubric scoring (Codex gpt-6.1-sol xhigh + Claude claude-opus-5-5) on all 18 manuscripts...", flush=True)
    codex_path = DATA / "judge_codex_matched18.json"
    claude_path = DATA / "judge_claude_matched18.json"
    audit_path = DATA / "objective_audit_matched18.json"

    res_codex = json.loads(codex_path.read_text()) if codex_path.exists() else {}
    res_claude = json.loads(claude_path.read_text()) if claude_path.exists() else {}
    res_audit = json.loads(audit_path.read_text()) if audit_path.exists() else {}
    prob_by_id = {p["problem_id"]: p for p in PROBLEMS}

    files = sorted(BLIND_DIR.glob("mc_*.txt"))
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as top:
        def _run_codex():
            todo = [f for f in files if f.stem not in res_codex]
            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
                for bid, rec in ex.map(score_codex_blind, todo):
                    res_codex[bid] = rec
                    codex_path.write_text(json.dumps(res_codex, indent=2) + "\n")

        def _run_claude():
            todo = [f for f in files if f.stem not in res_claude]
            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
                for bid, rec in ex.map(score_claude_blind, todo):
                    res_claude[bid] = rec
                    claude_path.write_text(json.dumps(res_claude, indent=2) + "\n")

        def _run_audit():
            todo = [r for r in gt_records if r["blind_id"] not in res_audit]
            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
                futs = [ex.submit(audit_ground_truth_one, r, prob_by_id[r["problem_id"]]) for r in todo]
                for f in concurrent.futures.as_completed(futs):
                    bid, rec = f.result()
                    res_audit[bid] = rec
                    audit_path.write_text(json.dumps(res_audit, indent=2) + "\n")

        fc = top.submit(_run_codex)
        fl = top.submit(_run_claude)
        fa = top.submit(_run_audit)
        for fut in (fc, fl, fa):
            fut.result()

    print("Step 4/4: Matched-problem generation, blind Codex/Claude scoring, and model-scored checkpoint audit COMPLETE!", flush=True)


if __name__ == "__main__":
    main()
