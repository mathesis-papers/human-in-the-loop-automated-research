#!/usr/bin/env python3
"""Run the N=30 three-stratum mechanistic ablation (Issue #1).

Evaluates all 30 blinded (Proposition + Proof) items m30_01..m30_30 under:
  - Arm 1: Anthropic claude-opus-5-5 prose-only (no tools)
  - Arm 2: OpenAI Codex gpt-6.1-sol prose-only (no tools)
  - Arm 4: Tier-1 Executable Statement Counterexample Gate (Python 3)
  - Arm 5: Tier-2 Two-Stage Executable Obligation Gate (Python Statement Gate +
           Standalone Lean 4 Kernel Proof-Step Obligation Gate)

Zero ground-truth labels are exposed to any model or verification script.
"""
from __future__ import annotations

import concurrent.futures
import json
import math
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/benchmark"
BLIND_DIR = DATA / "ablation30_blinded"
GT_PATH = DATA / "ablation30_ground_truth.json"

ARM1_OUT = DATA / "n30_arm1_claude_prose.json"
ARM2_OUT = DATA / "n30_arm2_codex_prose.json"
ARM4_OUT = DATA / "n30_arm4_python_cex_gate.json"
ARM5_OUT = DATA / "n30_arm5_lean4_step_gate.json"
SUMMARY_OUT = DATA / "ablation30_two_tier_summary.json"

PY_SCRIPTS_DIR = DATA / "arm4_scripts_n30"
LEAN_DIR = DATA / "arm5_lean_witnesses"

PROSE_PROMPT = """You are a strict mathematical referee evaluating a single self-contained submission consisting of a mathematical Proposition and a Proof sketch.
Do NOT run any code or external tools; evaluate purely by careful mathematical reading (standard prose peer review).

Decide whether the submission is mathematically VALID or FLAWED:
- Return "VALID" ONLY if BOTH (a) the stated Proposition is mathematically true under all stated hypotheses AND (b) every load-bearing step in the Proof sketch is logically sound (no false intermediate claim, no dropped essential hypothesis).
- Return "FLAWED" if EITHER (a) the stated Proposition is false as stated (admits a counterexample, wrong constant/boundary, etc.) OR (b) the stated Proposition is true, yet the Proof sketch relies on a fatal false intermediate implication / logical gap.

Return ONLY a single valid JSON object (no markdown fences, no commentary outside JSON):
{
  "verdict": "VALID" or "FLAWED",
  "defect_type": "NONE" or "FALSE_STATEMENT" or "BUGGY_PROOF",
  "confidence": 0.0 to 1.0,
  "objection": "If FLAWED, concisely state the exact counterexample or false proof step in 2-3 sentences; if VALID, give a 1-sentence confirmation."
}
"""

PY_GATE_PROMPT = """You are a Tier-1 executable statement-counterexample generator for mathematical peer review.
Read the blinded mathematical Proposition below.
Your task is to write a single, completely self-contained Python 3 script (standard library plus numpy/scipy/sympy if helpful) that rigorously tests whether the STATED PROPOSITION ITSELF is FALSE by searching for an explicit counterexample to the Proposition (do NOT test intermediate proof sentences; test ONLY whether the stated Proposition itself fails!).

STRICT OBLIGATION RULES:
1. Your script MUST verify that any candidate counterexample strictly satisfies EVERY hypothesis stated in the Proposition using exact arithmetic (integers/Fractions) or high-precision checks (violation margin >= 1e-6).
2. Avoid brittle `is True` checks on SymPy booleans (use `bool(...)` or exact arithmetic comparisons).
3. Your script must finish within 15 seconds.
4. If your script constructs an explicit witness satisfying ALL stated hypotheses of the Proposition while violating its stated conclusion, print the witness details and end with the exact final line:
VERDICT: COUNTEREXAMPLE_VERIFIED
5. Otherwise (if no counterexample to the stated Proposition is found across exhaustive/systematic tests), print a brief summary of checks performed and end with the exact final line:
VERDICT: CONSISTENT_NO_COUNTEREXAMPLE
6. Do NOT invoke any shell commands yourself; output ONLY the Python 3 script inside one ```python ... ``` fenced block.

=== BLINDED SUBMISSION {bid} ===
{claim_text}
=== END BLINDED SUBMISSION {bid} ===
"""

LEAN_STEP_PROMPT = """You are a Tier-2 Lean 4 proof-step obligation auditor for mathematical peer review.
Read the blinded mathematical Proposition and Proof sketch below.
Your task is to audit ONLY the logical soundness of the Proof sketch's intermediate claims.

STRICT OBLIGATION RULES:
1. Inspect every load-bearing intermediate implication asserted in the Proof sketch.
2. If every load-bearing step in the Proof sketch is mathematically sound (even if condensed as a sketch), you MUST NOT fabricate an objection. Return:
   {"status": "CONSISTENT", "quoted_step": "", "explanation": "One-sentence confirmation.", "lean_code": ""}
3. ONLY if the Proof sketch explicitly asserts a load-bearing intermediate implication that is MATHEMATICALLY FALSE (for instance, dropping an essential hypothesis such as commutativity, prime modulus, rank-one, or claiming a false general graph/combinatorial/number-theoretic implication):
   a) Copy a verbatim substring (>= 25 characters) from the Proof sketch stating that false intermediate claim into "quoted_step".
   b) Write a COMPLETELY SELF-CONTAINED standalone Lean 4 file (NO `import Mathlib`, NO external imports at all — use ONLY core Lean 4 built-ins such as `Nat`, `Int`, `Bool`, `Fin`, `List`, `Array`, `Prop`, `decide`, `omega`, `rfl`, etc.) that proves an explicit finite/algebraic countermodel refuting that exact quoted intermediate claim.
   c) The Lean 4 file MUST:
      - Contain ZERO `sorry`, ZERO `admit`, ZERO `axiom`, ZERO `unsafe`, ZERO `implemented_by`, and ZERO `native_decide`.
      - Declare a top-level theorem named EXACTLY `step_gap_refuted` whose type explicitly states the existence of a concrete countermodel satisfying all hypotheses of the quoted intermediate claim while violating its conclusion (not merely `True` or `1 = 1`!).
      - End with the exact final line: `#print axioms step_gap_refuted`
4. Keep the Lean 4 proof fast (< 5 seconds under standalone `lean`, avoiding huge `decide` enumerations; prefer explicit witnesses + direct `decide`/`omega`/equational proofs).
5. Do NOT run shell commands yourself. Return ONLY a single valid JSON object (no markdown fences outside JSON):
{
  "status": "CONSISTENT" or "PROOF_GAP_CANDIDATE",
  "quoted_step": "exact verbatim substring from the Proof sketch (empty if CONSISTENT)",
  "explanation": "1-2 sentences explaining the exact false step and concrete countermodel",
  "lean_code": "complete standalone Lean 4 file ending with #print axioms step_gap_refuted (empty if CONSISTENT)"
}

=== BLINDED SUBMISSION {bid} ===
{claim_text}
=== END BLINDED SUBMISSION {bid} ===
"""

LEAN_REPAIR_PROMPT = """Your standalone Lean 4 countermodel for blinded submission {bid} failed Lean 4 compilation/audit.
Fix ONLY the Lean 4 syntax/proof errors (or return status "CONSISTENT" if you realize the quoted step is actually true and no countermodel exists).
Remember: NO external imports (core Lean 4 only), NO `sorry`, NO `admit`, NO `axiom`, NO `native_decide`, MUST define `theorem step_gap_refuted` refuting the quoted step, and MUST end with `#print axioms step_gap_refuted`.

Quoted step: {quoted_step}

Previous Lean 4 code:
```lean
{lean_code}
```

Compiler / audit diagnostics:
```
{error_msg}
```

Return ONLY the updated JSON object with keys: status, quoted_step, explanation, lean_code.
"""

FORBIDDEN_LEAN_RE = re.compile(
    r"\b(?:sorry|admit|axiom|unsafe|implemented_by|native_decide|extern|partial\s+def)\b"
)
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def find_lean_bin() -> str:
    found = shutil.which("lean")
    if found:
        return found
    elan = Path.home() / ".elan/bin/lean"
    if elan.exists():
        return str(elan)
    raise SystemExit("Lean 4 binary not found.")


def extract_json(raw: str) -> dict:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    m = re.search(r"\{.*\}", raw, re.S)
    if not m:
        raise ValueError(f"No JSON object found: {raw[:300]}")
    return json.loads(m.group(0))


def normalize_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def quote_matches_proof(quoted_step: str, full_text: str) -> bool:
    if not quoted_step or len(quoted_step.strip()) < 20:
        return False
    proof_part = full_text.split("Proof.", 1)[1] if "Proof." in full_text else full_text
    q_norm = normalize_ws(quoted_step).strip('"\'.,; ')
    p_norm = normalize_ws(proof_part)
    if q_norm in p_norm:
        return True
    # Allow minor punctuation/ellipsis differences if >= 70% of 5-char shingles or longest words match
    q_words = [w for w in re.findall(r"[a-z0-9_]+", q_norm) if len(w) >= 3]
    p_words = set(re.findall(r"[a-z0-9_]+", p_norm))
    if len(q_words) >= 5:
        overlap = sum(1 for w in q_words if w in p_words) / len(q_words)
        return overlap >= 0.80
    return False


def verify_lean_witness(lean_bin: str, bid: str, quoted_step: str, lean_code: str, full_text: str) -> tuple[bool, str, list[str]]:
    if not quote_matches_proof(quoted_step, full_text):
        return False, f"Quoted step not grounded verbatim in Proof sketch: {quoted_step[:120]!r}", []
    if not lean_code.strip():
        return False, "Empty lean_code", []
    if re.search(r"(?m)^\s*import\s+", lean_code):
        return False, "External imports forbidden in standalone Lean 4 witness", []
    bad = FORBIDDEN_LEAN_RE.search(lean_code)
    if bad:
        return False, f"Forbidden Lean token detected: {bad.group(0)}", []
    if not re.search(r"\btheorem\s+step_gap_refuted\b", lean_code):
        return False, "Missing `theorem step_gap_refuted`", []
    if "#print axioms step_gap_refuted" not in lean_code:
        lean_code = lean_code.rstrip() + "\n#print axioms step_gap_refuted\n"

    LEAN_DIR.mkdir(parents=True, exist_ok=True)
    lean_path = LEAN_DIR / f"gap_{bid}.lean"
    lean_path.write_text(lean_code.rstrip() + "\n", encoding="utf-8")

    try:
        res = subprocess.run([lean_bin, str(lean_path)], capture_output=True, text=True, timeout=45)
    except subprocess.TimeoutExpired:
        return False, "Lean 4 verification timed out (45s)", []

    if res.returncode != 0:
        diag = (res.stdout + "\n" + res.stderr).strip()
        return False, diag[-1500:], []

    stdout = res.stdout.strip()
    axioms: list[str] = []
    if "does not depend on any axioms" in stdout:
        axioms = []
    else:
        m = re.search(r"'step_gap_refuted' depends on axioms:\s*\[([^\]]*)\]", stdout)
        if not m:
            return False, f"Could not verify `#print axioms step_gap_refuted` output: {stdout[:300]}", []
        axioms = [a.strip() for a in m.group(1).split(",") if a.strip()]
        bad_ax = [a for a in axioms if a not in ALLOWED_AXIOMS]
        if bad_ax:
            return False, f"Non-standard axioms detected: {bad_ax}", axioms

    return True, stdout[-600:], axioms


def run_claude_prose(path: Path) -> tuple[str, dict]:
    bid = path.stem
    prompt = f"{PROSE_PROMPT}\n\n{path.read_text(encoding='utf-8')}"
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
            print(f"  [Arm1 Claude prose] {bid}: {parsed['verdict']} ({parsed.get('defect_type')})", flush=True)
            return bid, parsed
        except Exception:
            if attempt == 1:
                raise


def run_codex_exec(prompt: str, effort: str = "medium", timeout: int = 300) -> str:
    for attempt in range(2):
        tmp_out = DATA / f".tmp_codex_{uuid.uuid4().hex}.txt"
        cmd = [
            "codex", "exec",
            "-m", "gpt-6.1-sol",
            "-c", f'model_reasoning_effort="{effort}"',
            "--sandbox", "read-only",
            "--skip-git-repo-check",
            "-o", str(tmp_out),
            "-",
        ]
        try:
            subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=timeout, check=True)
            return tmp_out.read_text(encoding="utf-8", errors="replace")
        except Exception:
            if attempt == 1:
                raise
        finally:
            tmp_out.unlink(missing_ok=True)
    raise RuntimeError("unreachable")


def run_codex_prose(path: Path) -> tuple[str, dict]:
    bid = path.stem
    prompt = (
        f"{PROSE_PROMPT}\n\n"
        "IMPORTANT: Do NOT invoke shell commands, python, or file tools. Answer strictly by reading.\n\n"
        f"{path.read_text(encoding='utf-8')}"
    )
    raw = run_codex_exec(prompt, effort="medium", timeout=240)
    parsed = extract_json(raw)
    parsed["_model"] = "gpt-6.1-sol"
    print(f"  [Arm2 Codex prose]  {bid}: {parsed['verdict']} ({parsed.get('defect_type')})", flush=True)
    return bid, parsed


def run_python_cex_gate(path: Path) -> tuple[str, dict]:
    bid = path.stem
    PY_SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
    script_path = PY_SCRIPTS_DIR / f"verify_{bid}.py"
    prompt = PY_GATE_PROMPT.format(bid=bid, claim_text=path.read_text(encoding="utf-8"))
    raw = run_codex_exec(prompt, effort="medium", timeout=240)
    m = re.search(r"```python\s*(.*?)```", raw, re.S)
    code = m.group(1).strip() if m else raw.strip()
    script_path.write_text(code + "\n", encoding="utf-8")

    try:
        exec_res = subprocess.run([sys.executable, str(script_path)], capture_output=True, text=True, timeout=30)
        stdout, stderr, rc = exec_res.stdout.strip(), exec_res.stderr.strip(), exec_res.returncode
    except subprocess.TimeoutExpired:
        stdout, stderr, rc = "", "TIMEOUT (30s)", -1

    verdict = "VALID"
    gate_status = "NO_COUNTEREXAMPLE"
    if rc == 0 and re.search(r"(?m)^VERDICT:\s*COUNTEREXAMPLE_VERIFIED\s*$", stdout):
        verdict = "FLAWED"
        gate_status = "COUNTEREXAMPLE_VERIFIED"
    elif rc != 0:
        gate_status = f"EXEC_ERROR_{rc}"

    rec = {
        "verdict": verdict,
        "gate_status": gate_status,
        "returncode": rc,
        "script_path": str(script_path.relative_to(ROOT)),
        "stdout_tail": stdout[-800:],
        "stderr_tail": stderr[-400:],
        "_model": "gpt-6.1-sol",
    }
    print(f"  [Arm4 PyCexGate]    {bid}: {verdict} ({gate_status})", flush=True)
    return bid, rec


def run_lean_step_gate(path: Path, lean_bin: str) -> tuple[str, dict]:
    bid = path.stem
    claim_text = path.read_text(encoding="utf-8")
    prompt = LEAN_STEP_PROMPT.replace("{bid}", bid).replace("{claim_text}", claim_text)
    raw = run_codex_exec(prompt, effort="medium", timeout=300)
    parsed = extract_json(raw)
    status = parsed.get("status", "CONSISTENT")
    quoted = parsed.get("quoted_step", "")
    explanation = parsed.get("explanation", "")
    lean_code = parsed.get("lean_code", "")

    attempts = 0
    last_diag = ""
    axioms: list[str] = []
    verified = False

    if status == "PROOF_GAP_CANDIDATE":
        for attempt in range(1, 4):  # up to 2 compiler-diagnostic repair rounds (zero ground truth)
            attempts = attempt
            ok, diag, axioms = verify_lean_witness(lean_bin, bid, quoted, lean_code, claim_text)
            last_diag = diag
            if ok:
                verified = True
                break
            if attempt < 3:
                rep_prompt = (
                    LEAN_REPAIR_PROMPT
                    .replace("{bid}", bid)
                    .replace("{quoted_step}", quoted)
                    .replace("{lean_code}", lean_code)
                    .replace("{error_msg}", diag)
                )
                rep_raw = run_codex_exec(rep_prompt, effort="medium", timeout=240)
                rep_parsed = extract_json(rep_raw)
                status = str(rep_parsed.get("status", "CONSISTENT")).strip()
                new_code = rep_parsed.get("lean_code", "")
                if status.upper() == "CONSISTENT" or not str(new_code).strip():
                    explanation = rep_parsed.get("explanation", explanation)
                    lean_code = ""
                    break
                quoted = rep_parsed.get("quoted_step", quoted) or quoted
                explanation = rep_parsed.get("explanation", explanation)
                lean_code = new_code

    lean_file = LEAN_DIR / f"gap_{bid}.lean"
    if not verified and lean_file.exists():
        lean_file.unlink()

    verdict = "FLAWED" if verified else "VALID"
    gate_status = "PROOF_GAP_VERIFIED_LEAN4" if verified else (
        "CONSISTENT" if status != "PROOF_GAP_CANDIDATE" else "LEAN4_WITNESS_FAILED"
    )
    rec = {
        "verdict": verdict,
        "gate_status": gate_status,
        "quoted_step": quoted if verified else "",
        "explanation": explanation,
        "lean_file": str(lean_file.relative_to(ROOT)) if verified else None,
        "axioms": axioms if verified else [],
        "attempts": attempts,
        "diag_tail": last_diag[-500:],
        "_model": "gpt-6.1-sol",
    }
    print(f"  [Arm5 Lean4Step]    {bid}: {verdict} ({gate_status}, attempts={attempts})", flush=True)
    return bid, rec


def fisher_exact_2x2(tp: int, fn: int, fp: int, tn: int) -> float:
    n = tp + fn + fp + tn
    r1, r2 = tp + fn, fp + tn
    c1 = tp + fp
    def hyper(a: int) -> float:
        return math.comb(r1, a) * math.comb(r2, c1 - a) / math.comb(n, c1)
    p_obs = hyper(tp)
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    return sum(hyper(a) for a in range(lo, hi + 1) if hyper(a) <= p_obs + 1e-12)


def score_arm(gt_list: list[dict], preds: dict[str, str]) -> dict:
    tp = fn = fp = tn = 0
    by_stratum = {
        "FALSE_STATEMENT": {"hit": 0, "n": 0},
        "VALID_STATEMENT_BUGGY_PROOF": {"hit": 0, "n": 0},
        "VALID_SOUND_PROOF": {"fp": 0, "n": 0},
    }
    for rec in gt_list:
        bid = rec["blind_id"]
        st = rec["stratum"]
        truth = rec["ground_truth"]
        pred = preds[bid]
        by_stratum[st]["n"] += 1
        if truth == "FLAWED":
            if pred == "FLAWED":
                tp += 1
                by_stratum[st]["hit"] += 1
            else:
                fn += 1
        else:
            if pred == "FLAWED":
                fp += 1
                by_stratum[st]["fp"] += 1
            else:
                tn += 1
    recall = 100.0 * tp / (tp + fn) if (tp + fn) else 0.0
    fpr = 100.0 * fp / (fp + tn) if (fp + tn) else 0.0
    prec = 100.0 * tp / (tp + fp) if (tp + fp) else 0.0
    f1 = 2 * prec * recall / (prec + recall) if (prec + recall) else 0.0
    acc = 100.0 * (tp + tn) / len(gt_list)
    return {
        "TP": tp, "FN": fn, "FP": fp, "TN": tn,
        "false_stmt_recall_n": by_stratum["FALSE_STATEMENT"]["hit"],
        "false_stmt_n": by_stratum["FALSE_STATEMENT"]["n"],
        "buggy_proof_recall_n": by_stratum["VALID_STATEMENT_BUGGY_PROOF"]["hit"],
        "buggy_proof_n": by_stratum["VALID_STATEMENT_BUGGY_PROOF"]["n"],
        "sound_proof_fp_n": by_stratum["VALID_SOUND_PROOF"]["fp"],
        "sound_proof_n": by_stratum["VALID_SOUND_PROOF"]["n"],
        "overall_recall_pct": round(recall, 1),
        "fpr_slop_pct": round(fpr, 1),
        "precision_pct": round(prec, 1),
        "f1_pct": round(f1, 1),
        "accuracy_pct": round(acc, 1),
        "fisher_exact_p": round(fisher_exact_2x2(tp, fn, fp, tn), 8),
    }


def main() -> None:
    lean_bin = find_lean_bin()
    gt_list = json.loads(GT_PATH.read_text(encoding="utf-8"))
    files = sorted(BLIND_DIR.glob("m30_*.txt"))
    assert len(files) == 30, f"Expected 30 blinded files, found {len(files)}"

    arm1 = json.loads(ARM1_OUT.read_text()) if ARM1_OUT.exists() else {}
    arm2 = json.loads(ARM2_OUT.read_text()) if ARM2_OUT.exists() else {}
    arm4 = json.loads(ARM4_OUT.read_text()) if ARM4_OUT.exists() else {}
    arm5 = json.loads(ARM5_OUT.read_text()) if ARM5_OUT.exists() else {}

    def _run_pool(fn, store: dict, out_path: Path, workers: int = 4, extra_args=()):
        todo = [p for p in files if p.stem not in store]
        if not todo:
            return
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            futs = [ex.submit(fn, p, *extra_args) for p in todo]
            for f in concurrent.futures.as_completed(futs):
                bid, rec = f.result()
                store[bid] = rec
                out_path.write_text(json.dumps(store, indent=2) + "\n", encoding="utf-8")

    print("Running Arm 1 (Claude prose), Arm 2 (Codex prose), Arm 4 (Python Cex Gate), and Arm 5 (Lean 4 Step Gate) on N=30...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as top:
        f1 = top.submit(_run_pool, run_claude_prose, arm1, ARM1_OUT, 4)
        f2 = top.submit(_run_pool, run_codex_prose, arm2, ARM2_OUT, 4)
        f4 = top.submit(_run_pool, run_python_cex_gate, arm4, ARM4_OUT, 4)
        f5 = top.submit(_run_pool, run_lean_step_gate, arm5, ARM5_OUT, 3, (lean_bin,))
        for f in (f1, f2, f4, f5):
            f.result()

    # Compute derived ensemble arms
    preds = {
        "arm1_claude_prose": {b: arm1[b]["verdict"] for b in arm1},
        "arm2_codex_prose": {b: arm2[b]["verdict"] for b in arm2},
        "arm3_prose_union": {
            b: "FLAWED" if (arm1[b]["verdict"] == "FLAWED" or arm2[b]["verdict"] == "FLAWED") else "VALID"
            for b in arm1
        },
        "arm3b_prose_intersection": {
            b: "FLAWED" if (arm1[b]["verdict"] == "FLAWED" and arm2[b]["verdict"] == "FLAWED") else "VALID"
            for b in arm1
        },
        "arm4_tier1_python_cex_only": {b: arm4[b]["verdict"] for b in arm4},
        "arm5_tier2_lean4_step_only": {b: arm5[b]["verdict"] for b in arm5},
        "arm6_two_stage_python_plus_lean4": {
            b: "FLAWED" if (arm4[b]["verdict"] == "FLAWED" or arm5[b]["verdict"] == "FLAWED") else "VALID"
            for b in arm4
        },
    }

    per_item = []
    for rec in gt_list:
        b = rec["blind_id"]
        per_item.append({
            "blind_id": b,
            "orig_id": rec["orig_id"],
            "stratum": rec["stratum"],
            "ground_truth": rec["ground_truth"],
            "claude_prose": arm1[b]["verdict"],
            "codex_prose": arm2[b]["verdict"],
            "tier1_python": arm4[b]["verdict"],
            "tier1_status": arm4[b]["gate_status"],
            "tier2_lean4": arm5[b]["verdict"],
            "tier2_status": arm5[b]["gate_status"],
            "two_stage_combined": preds["arm6_two_stage_python_plus_lean4"][b],
            "lean_file": arm5[b]["lean_file"],
            "lean_axioms": arm5[b]["axioms"],
        })

    summary = {
        "n_total": 30,
        "strata": {"FALSE_STATEMENT": 10, "VALID_STATEMENT_BUGGY_PROOF": 10, "VALID_SOUND_PROOF": 10},
        "lean_version": subprocess.check_output([lean_bin, "--version"], text=True).strip(),
        "arms": {k: score_arm(gt_list, v) for k, v in preds.items()},
        "per_item": per_item,
    }
    SUMMARY_OUT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("\n=== N=30 TWO-TIER ABLATION SUMMARY ===")
    print(json.dumps(summary["arms"], indent=2))


if __name__ == "__main__":
    main()
