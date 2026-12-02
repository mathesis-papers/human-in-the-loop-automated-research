#!/usr/bin/env python3
"""Aggregate and statistically analyze the six-domain matched-problem control (Issue #3).

Reads:
  - data/benchmark/matched6_control/matched6_ground_truth.json
  - data/benchmark/matched6_control/judge_codex_matched18.json
  - data/benchmark/matched6_control/judge_claude_matched18.json
  - data/benchmark/matched6_control/judge_gemini_matched18.json
  - data/benchmark/matched6_control/objective_audit_matched18.json

Outputs:
  - data/benchmark/matched6_control/matched6_summary.json
"""
from __future__ import annotations

import itertools
import json
import math
import statistics
from collections import Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "data/benchmark/matched6_control"
AXES = [
    "correctness_rigor",
    "claim_calibration",
    "verification_grounding",
    "novelty_significance",
    "literature_attribution",
    "clarity_exposition",
    "overall",
]
TECH5 = [
    "correctness_rigor",
    "claim_calibration",
    "verification_grounding",
    "novelty_significance",
    "clarity_exposition",
]
ARMS = ["ai_only_prose", "ai_only_exec", "hitl_collab"]


def avg_ranks(vals: list[float]) -> list[float]:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = r
        i = j + 1
    return ranks


def kendall_w(matrix: list[list[float]]) -> float:
    m = len(matrix)
    n = len(matrix[0])
    rank_mat = [avg_ranks(row) for row in matrix]
    sums = [sum(rank_mat[j][i] for j in range(m)) for i in range(n)]
    mean_r = m * (n + 1) / 2.0
    s_stat = sum((r - mean_r) ** 2 for r in sums)
    tie_correction = sum(count**3 - count for row in matrix for count in Counter(row).values())
    return 12.0 * s_stat / (m * m * (n**3 - n) - m * tie_correction)


def tech5_score(record: dict) -> float:
    return float(statistics.mean(Decimal(str(record[axis])) for axis in TECH5))


def exact_paired_perm_p(xs: list[float], ys: list[float]) -> float:
    """Two-sided exact paired sign-flip permutation p-value over all 2^n assignments."""
    diffs = [x - y for x, y in zip(xs, ys)]
    obs = abs(sum(diffs) / len(diffs))
    total = 0
    ge = 0
    for signs in itertools.product((-1, 1), repeat=len(diffs)):
        val = abs(sum(s * d for s, d in zip(signs, diffs)) / len(diffs))
        total += 1
        if val >= obs - 1e-12:
            ge += 1
    return ge / total


def summarize_vals(vals: list[float]) -> dict:
    return {
        "n": len(vals),
        "mean": round(statistics.mean(vals), 2),
        "sd": round(statistics.stdev(vals), 2) if len(vals) > 1 else 0.0,
        "median": round(statistics.median(vals), 2),
        "min": round(min(vals), 2),
        "max": round(max(vals), 2),
    }


def main() -> None:
    gt = json.loads((DIR / "matched6_ground_truth.json").read_text(encoding="utf-8"))
    judges_raw = {
        "codex_gpt61sol": json.loads((DIR / "judge_codex_matched18.json").read_text(encoding="utf-8")),
        "claude_opus55": json.loads((DIR / "judge_claude_matched18.json").read_text(encoding="utf-8")),
        "google_gemini": json.loads((DIR / "judge_gemini_matched18.json").read_text(encoding="utf-8")),
    }
    audit = json.loads((DIR / "objective_audit_matched18.json").read_text(encoding="utf-8"))

    bids = [r["blind_id"] for r in gt]
    problems = sorted({r["problem_id"] for r in gt})
    by_prob_arm = {(r["problem_id"], r["arm"]): r for r in gt}

    # Three-family Kendall W across all 18 manuscripts (overall and tech5)
    overall_mat = [[judges_raw[j][b]["overall"] for b in bids] for j in judges_raw]
    tech5_mat = [
        [tech5_score(judges_raw[j][b]) for b in bids]
        for j in judges_raw
    ]

    judges_out = {}
    for jkey, jdata in judges_raw.items():
        by_arm = {}
        for arm in ARMS:
            arm_bids = [by_prob_arm[(p, arm)]["blind_id"] for p in problems]
            arm_stats = {}
            for ax in AXES:
                arm_stats[ax] = summarize_vals([jdata[b][ax] for b in arm_bids])
            arm_stats["tech5_no_lit"] = summarize_vals(
                [tech5_score(jdata[b]) for b in arm_bids]
            )
            by_arm[arm] = arm_stats

        def _paired_comp(arm_hi: str, arm_lo: str, metric: str) -> dict:
            if metric == "tech5_no_lit":
                xs = [tech5_score(jdata[by_prob_arm[(p, arm_hi)]["blind_id"]]) for p in problems]
                ys = [tech5_score(jdata[by_prob_arm[(p, arm_lo)]["blind_id"]]) for p in problems]
            else:
                xs = [jdata[by_prob_arm[(p, arm_hi)]["blind_id"]][metric] for p in problems]
                ys = [jdata[by_prob_arm[(p, arm_lo)]["blind_id"]][metric] for p in problems]
            wins = sum(1 for x, y in zip(xs, ys) if x > y + 1e-9)
            ties = sum(1 for x, y in zip(xs, ys) if abs(x - y) <= 1e-9)
            losses = sum(1 for x, y in zip(xs, ys) if x < y - 1e-9)
            return {
                "wins": wins,
                "ties": ties,
                "losses": losses,
                "mean_delta": round(statistics.mean(x - y for x, y in zip(xs, ys)), 2),
                "paired_perm_p": round(exact_paired_perm_p(xs, ys), 5),
            }

        judges_out[jkey] = {
            "by_arm": by_arm,
            "paired_overall": {
                "hitl_vs_prose": _paired_comp("hitl_collab", "ai_only_prose", "overall"),
                "hitl_vs_exec": _paired_comp("hitl_collab", "ai_only_exec", "overall"),
                "exec_vs_prose": _paired_comp("ai_only_exec", "ai_only_prose", "overall"),
            },
            "paired_tech5_no_lit": {
                "hitl_vs_prose": _paired_comp("hitl_collab", "ai_only_prose", "tech5_no_lit"),
                "hitl_vs_exec": _paired_comp("hitl_collab", "ai_only_exec", "tech5_no_lit"),
                "exec_vs_prose": _paired_comp("ai_only_exec", "ai_only_prose", "tech5_no_lit"),
            },
        }

    # Model-scored checkpoint audit summary by arm
    obj_by_arm = {}
    per_problem_rows = []
    for arm in ARMS:
        recs = [audit[by_prob_arm[(p, arm)]["blind_id"]] for p in problems]
        chk_sum = sum(r["checkpoints_score"] for r in recs)
        full_resolved = sum(1 for r in recs if r["checkpoints_score"] == 3 and r["false_main_claims_count"] == 0)
        false_claims = sum(r["false_main_claims_count"] for r in recs)
        papers_with_false = sum(1 for r in recs if r["false_main_claims_count"] > 0)
        fatal_gaps = sum(r["fatal_proof_gaps_count"] for r in recs)
        formal_verif = sum(1 for r in recs if r["has_formal_or_certified_verif"])
        obj_by_arm[arm] = {
            "n_problems": len(problems),
            "checkpoints_passed": chk_sum,
            "checkpoints_total": 3 * len(problems),
            "checkpoints_pct": round(100.0 * chk_sum / (3 * len(problems)), 1),
            "full_resolution_no_false_claims": full_resolved,
            "false_main_claims_total": false_claims,
            "papers_with_false_main_claims": papers_with_false,
            "fatal_proof_gaps_total": fatal_gaps,
            "papers_with_formal_or_certified_verif": formal_verif,
        }

    for p in problems:
        row = {
            "problem_id": p,
            "category": by_prob_arm[(p, "hitl_collab")]["category"],
            "collab_arxiv": by_prob_arm[(p, "hitl_collab")]["collab_arxiv"],
            "arms": {},
        }
        for arm in ARMS:
            b = by_prob_arm[(p, arm)]["blind_id"]
            row["arms"][arm] = {
                "blind_id": b,
                "checkpoints_score": audit[b]["checkpoints_score"],
                "false_main_claims": audit[b]["false_main_claims_count"],
                "fatal_proof_gaps": audit[b]["fatal_proof_gaps_count"],
                "formal_verif": audit[b]["has_formal_or_certified_verif"],
                "overall": {j: judges_raw[j][b]["overall"] for j in judges_raw},
                "tech5_no_lit": {
                    j: round(tech5_score(judges_raw[j][b]), 2)
                    for j in judges_raw
                },
            }
        per_problem_rows.append(row)

    summary = {
        "n_problems": len(problems),
        "n_manuscripts": len(gt),
        "n_blind_evaluations": len(gt) * len(judges_raw),
        "agreement": {
            "kendall_W_overall_N18": round(kendall_w(overall_mat), 3),
            "kendall_W_tech5_N18": round(kendall_w(tech5_mat), 3),
        },
        "objective_ground_truth": obj_by_arm,
        "judges": judges_out,
        "per_problem": per_problem_rows,
    }
    out_path = DIR / "matched6_summary.json"
    out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "agreement": summary["agreement"],
        "objective_ground_truth": summary["objective_ground_truth"],
        "judges_headline": {
            j: {
                "overall": {a: summary["judges"][j]["by_arm"][a]["overall"] for a in ARMS},
                "tech5_no_lit": {a: summary["judges"][j]["by_arm"][a]["tech5_no_lit"] for a in ARMS},
                "paired_overall": summary["judges"][j]["paired_overall"],
                "paired_tech5_no_lit": summary["judges"][j]["paired_tech5_no_lit"],
            }
            for j in judges_out
        },
    }, indent=2))


if __name__ == "__main__":
    main()
