#!/usr/bin/env python3
"""Deep stratified public audit of the-omega-institute/trureturing (Issue #2).

Separates formal Lean contributions from infrastructure/docs/tooling PRs, classifies
all closed-unmerged PRs into an auditable closure/rejection taxonomy, tracks monthly
gate evolution across July-November 2026, and optionally audits declaration-level vs.
module-level formal reuse directly against a pinned local checkout of trureturing.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "data/benchmark/exp3_deep_audit.json"

CLOSED_PR_QUERY = """
query($cursor: String, $batch: Int!) {
  repository(owner: "the-omega-institute", name: "trureturing") {
    pullRequests(first: $batch, after: $cursor, states: [CLOSED], orderBy: {field: CREATED_AT, direction: DESC}) {
      pageInfo { hasNextPage endCursor }
      totalCount
      nodes {
        number
        title
        createdAt
        closedAt
        additions
        changedFiles
        commits(last: 1) {
          totalCount
          nodes {
            commit {
              statusCheckRollup { state }
            }
          }
        }
        files(first: 10) {
          nodes { path }
        }
        comments(last: 2) { nodes { bodyText } }
        bodyText
      }
    }
    mergedTotal: pullRequests(states: MERGED) { totalCount }
    closedUnmergedTotal: pullRequests(states: CLOSED) { totalCount }
    openTotal: pullRequests(states: OPEN) { totalCount }
    issuesTotal: issues { totalCount }
    issuesClosed: issues(states: CLOSED) { totalCount }
  }
}
"""

CLOSED_PR_LITE_QUERY = """
query($cursor: String, $batch: Int!) {
  repository(owner: "the-omega-institute", name: "trureturing") {
    pullRequests(first: $batch, after: $cursor, states: [CLOSED], orderBy: {field: CREATED_AT, direction: DESC}) {
      pageInfo { hasNextPage endCursor }
      totalCount
      nodes {
        number
        title
        createdAt
        closedAt
        additions
        changedFiles
        commits { totalCount }
        comments(last: 2) { nodes { bodyText } }
        bodyText
      }
    }
    mergedTotal: pullRequests(states: MERGED) { totalCount }
    closedUnmergedTotal: pullRequests(states: CLOSED) { totalCount }
    openTotal: pullRequests(states: OPEN) { totalCount }
    issuesTotal: issues { totalCount }
    issuesClosed: issues(states: CLOSED) { totalCount }
  }
}
"""

MONTHLY_SEARCH_QUERY = """
query($q: String!, $cursor: String) {
  search(query: $q, type: ISSUE, first: 50, after: $cursor) {
    issueCount
    pageInfo { hasNextPage endCursor }
    nodes {
      ... on PullRequest {
        number
        state
        title
        createdAt
        mergedAt
        closedAt
        additions
        changedFiles
        commits { totalCount }
        files(first: 10) { nodes { path } }
        closingIssuesReferences(first: 3) { totalCount }
        bodyText
      }
    }
  }
}
"""

MONTHS = [
    ("2026-07", "2026-07-01..2026-07-31"),
    ("2026-08", "2026-08-01..2026-08-31"),
    ("2026-09", "2026-09-01..2026-09-30"),
    ("2026-10", "2026-10-01..2026-10-31"),
    ("2026-11", "2026-11-01..2026-11-30"),
]

ISSUE_REF_RE = re.compile(r"#\d+|issues/\d+|question_answered|preregist", re.I)
ESCAPE_RE = re.compile(r"escape|non-binding|witness", re.I)

FORMAL_PATH_RE = re.compile(r"(?:^|/)(?:D5|Library|Problems|src/OmegaMath)/|\.lean$", re.I)
INFRA_TITLE_RE = re.compile(
    r"^(?:ci|docs|chore|build|refactor|fix\(ci\)|fix\(tools\)|infra|workflow|lint|cache|skill|agent|harness)\b"
    r"|缓存|兼容清理|脚本|工作流|Actions|runner|devcontainer|Dockerfile|README|AGENTS\.md|SKILL\.md",
    re.I,
)

# Closure taxonomy patterns (evaluated in priority order on title + body + comments + reviews)
SUPERSEDED_DUP_RE = re.compile(
    r"supersed|replaced by|duplicate|already (?:merged|proved|verified|present|covered|exists|settled|resolved|frozen)"
    r"|bind-only|wrapper|trivial|inflation|non-escape|no escape|re-preregister|already in|合并入|已被.*替代|重复|试合并|同树|改由|由 #\d+ 接替",
    re.I,
)
MATH_REFUTE_OBSTACLE_RE = re.compile(
    r"counterexample|refut|false statement|disprov|false claim|obstacle|blocked|unprovable|wrong hypothesis|gap|cannot prove|反例|证伪|假命题|障碍|阻塞",
    re.I,
)
VERIFY_CI_FAIL_RE = re.compile(
    r"\bsorry\b|type mismatch|failed to synthesize|unknown identifier|lake build|lean.*fail|lint fail|strata|axiom|gate fail|check fail|compilation|build fail|验证失败|编译失败|门控",
    re.I,
)
CONFLICT_CLEANUP_RE = re.compile(
    r"conflict|stale|abandoned|clean|rebase|reset|draft|test pr|smoke|experiment|worktree|冲突|清理|测试|废弃|关闭重提|重开",
    re.I,
)


def run_gql(query: str, variables: dict[str, object], retries: int = 3) -> dict:
    cmd = ["gh", "api", "graphql", "-f", f"query={query}"]
    for k, v in variables.items():
        if v is None:
            continue
        if isinstance(v, int):
            cmd += ["-F", f"{k}={v}"]
        else:
            cmd += ["-f", f"{k}={v}"]
    last_err = ""
    for attempt in range(retries):
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
            if res.returncode == 0:
                payload = json.loads(res.stdout)
                if "errors" not in payload:
                    return payload
                last_err = str(payload["errors"])[:300]
            else:
                last_err = res.stderr[:300]
        except subprocess.TimeoutExpired:
            last_err = "TimeoutExpired (45s)"
        time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"GraphQL failed after {retries} retries: {last_err}")


def is_formal_pr(pr: dict) -> bool:
    files = [f["path"] for f in (pr.get("files") or {}).get("nodes") or [] if f and f.get("path")]
    if any(FORMAL_PATH_RE.search(p) for p in files):
        return True
    if files:
        return False
    # Fallback if files list was empty
    return not bool(INFRA_TITLE_RE.search(pr.get("title") or ""))


def classify_closed_pr(pr: dict) -> str:
    formal = is_formal_pr(pr)
    if not formal:
        return "infrastructure_docs_tooling"
    status = None
    commits = (pr.get("commits") or {}).get("nodes") or []
    if commits and commits[0] and commits[0].get("commit"):
        rollup = commits[0]["commit"].get("statusCheckRollup")
        if rollup:
            status = rollup.get("state")

    parts = [pr.get("title") or "", pr.get("bodyText") or ""]
    for c in (pr.get("comments") or {}).get("nodes") or []:
        if c and c.get("bodyText"):
            parts.append(c["bodyText"])
    for r in (pr.get("reviews") or {}).get("nodes") or []:
        if r and r.get("bodyText"):
            parts.append(r["bodyText"])
    blob = "\n".join(parts)

    if SUPERSEDED_DUP_RE.search(blob):
        return "formal_anti_inflation_duplicate_or_superseded"
    if MATH_REFUTE_OBSTACLE_RE.search(blob):
        return "formal_math_refutation_or_named_obstacle"
    if status in ("FAILURE", "ERROR") or VERIFY_CI_FAIL_RE.search(blob):
        return "formal_lean_or_ci_gate_failure"
    if CONFLICT_CLEANUP_RE.search(blob):
        return "formal_conflict_or_branch_cleanup"
    if status == "SUCCESS":
        return "formal_closed_after_green_checks_unexplained"
    return "formal_unclassified_or_abandoned"


def parse_ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def audit_all_closed() -> tuple[dict, list[dict]]:
    closed_prs: list[dict] = []
    totals: dict = {}
    cursor = None
    page = 0
    while True:
        page += 1
        data = None
        for q, batch in (
            (CLOSED_PR_QUERY, 50),
            (CLOSED_PR_QUERY, 20),
            (CLOSED_PR_LITE_QUERY, 20),
            (CLOSED_PR_LITE_QUERY, 5),
        ):
            try:
                data = run_gql(q, {"cursor": cursor, "batch": batch}, retries=2)["data"]["repository"]
                break
            except RuntimeError as exc:
                print(f"    [retry fallback batch={batch}] {exc}", flush=True)
        if data is None:
            raise RuntimeError(f"Failed all GraphQL fallbacks at page {page} cursor={cursor}")
        if page == 1:
            totals = {
                "merged_all_time": data["mergedTotal"]["totalCount"],
                "closed_unmerged_all_time": data["closedUnmergedTotal"]["totalCount"],
                "open_current": data["openTotal"]["totalCount"],
                "issues_all_time": data["issuesTotal"]["totalCount"],
                "issues_closed_all_time": data["issuesClosed"]["totalCount"],
            }
        conn = data["pullRequests"]
        nodes = [n for n in conn["nodes"] if n]
        closed_prs.extend(nodes)
        print(f"  [closed PRs] page {page}: +{len(nodes)} (total {len(closed_prs)}/{conn['totalCount']})", flush=True)
        if not conn["pageInfo"]["hasNextPage"]:
            break
        cursor = conn["pageInfo"]["endCursor"]
    return totals, closed_prs


def audit_monthly_evolution(sample_per_month: int = 200) -> list[dict]:
    rows = []
    for month, span in MONTHS:
        q_merged = f"repo:the-omega-institute/trureturing is:pr is:merged created:{span}"
        q_closed = f"repo:the-omega-institute/trureturing is:pr is:unmerged is:closed created:{span}"
        # Count closed unmerged via 1-page search (issueCount is exact!)
        closed_res = run_gql(MONTHLY_SEARCH_QUERY, {"q": q_closed, "cursor": None})["data"]["search"]
        closed_total = closed_res["issueCount"]

        merged_nodes = []
        cursor = None
        merged_total = 0
        pages = max(1, sample_per_month // 50)
        for _ in range(pages):
            res = run_gql(MONTHLY_SEARCH_QUERY, {"q": q_merged, "cursor": cursor})["data"]["search"]
            merged_total = res["issueCount"]
            merged_nodes.extend([n for n in res["nodes"] if n and n.get("number")])
            if not res["pageInfo"]["hasNextPage"] or len(merged_nodes) >= sample_per_month:
                break
            cursor = res["pageInfo"]["endCursor"]

        formal_merged = [p for p in merged_nodes if is_formal_pr(p)]
        multi_commit_all = sum(1 for p in merged_nodes if (p.get("commits") or {}).get("totalCount", 0) > 1)
        multi_commit_formal = sum(1 for p in formal_merged if (p.get("commits") or {}).get("totalCount", 0) > 1)
        prereg_formal = sum(
            1
            for p in formal_merged
            if ((p.get("closingIssuesReferences") or {}).get("totalCount", 0) > 0)
            or ISSUE_REF_RE.search(f"{p.get('title','')} {p.get('bodyText','')}")
        )
        escape_formal = sum(
            1
            for p in formal_merged
            if ESCAPE_RE.search(f"{p.get('title','')} {p.get('bodyText','')}")
        )
        merge_mins = []
        for p in formal_merged:
            if p.get("createdAt") and p.get("mergedAt"):
                dt = (parse_ts(p["mergedAt"]) - parse_ts(p["createdAt"])).total_seconds() / 60.0
                if dt >= 0:
                    merge_mins.append(dt)

        completed = merged_total + closed_total
        nf = len(formal_merged)
        nm = len(merged_nodes)
        rows.append({
            "month": month,
            "merged_total": merged_total,
            "closed_unmerged_total": closed_total,
            "completed_total": completed,
            "closed_unmerged_rate_pct": round(100.0 * closed_total / completed, 2) if completed else 0.0,
            "sampled_merged_n": nm,
            "sampled_formal_n": nf,
            "formal_share_pct": round(100.0 * nf / nm, 2) if nm else 0.0,
            "multi_commit_all_pct": round(100.0 * multi_commit_all / nm, 2) if nm else 0.0,
            "multi_commit_formal_pct": round(100.0 * multi_commit_formal / nf, 2) if nf else 0.0,
            "prereg_linked_formal_pct": round(100.0 * prereg_formal / nf, 2) if nf else 0.0,
            "escape_mentioned_formal_pct": round(100.0 * escape_formal / nf, 2) if nf else 0.0,
            "median_formal_merge_min": round(statistics.median(merge_mins), 1) if merge_mins else None,
        })
        print(
            f"  [month {month}] merged={merged_total} closed={closed_total} "
            f"formal_share={rows[-1]['formal_share_pct']}% multi_commit_formal={rows[-1]['multi_commit_formal_pct']}% "
            f"prereg={rows[-1]['prereg_linked_formal_pct']}% escape={rows[-1]['escape_mentioned_formal_pct']}%",
            flush=True,
        )
    return rows


def audit_local_lean_reuse(repo_dir: Path, rev: str | None = None) -> dict:
    """Distinguish module-level imports from declaration-level cross-module symbol references."""
    if rev:
        sha = subprocess.check_output(
            ["git", "-C", str(repo_dir), "rev-parse", rev], text=True
        ).strip()
    else:
        sha = subprocess.check_output(
            ["git", "-C", str(repo_dir), "rev-parse", "HEAD"], text=True
        ).strip()

    # Use working tree if rev matches HEAD, else read directly from git tree via ls-tree
    head_sha = subprocess.check_output(
        ["git", "-C", str(repo_dir), "rev-parse", "HEAD"], text=True
    ).strip()
    use_fs = sha == head_sha

    if use_fs:
        lean_files = sorted(
            p.relative_to(repo_dir).as_posix()
            for root_name in ("D5", "Library")
            if (repo_dir / root_name).exists()
            for p in (repo_dir / root_name).rglob("*.lean")
        )
    else:
        out = subprocess.check_output(
            ["git", "-C", str(repo_dir), "ls-tree", "-r", "--name-only", sha, "D5", "Library"],
            text=True,
        )
        lean_files = sorted(p for p in out.splitlines() if p.endswith(".lean"))

    import_re = re.compile(r"(?m)^import\s+((?:D5|Library)\.[A-Za-z0-9_.]+)")
    decl_re = re.compile(
        r"(?m)^(?:protected\s+|noncomputable\s+|private\s+)?(?:theorem|lemma|def|structure|class|inductive|abbrev)\s+([A-Za-z_][A-Za-z0-9_']*)"
    )
    sorry_re = re.compile(r"\bsorry\b")

    mod_to_path: dict[str, str] = {}
    mod_imports: dict[str, set[str]] = {}
    mod_decls: dict[str, set[str]] = {}
    mod_text: dict[str, str] = {}
    sorry_modules = 0

    for rel in lean_files:
        mod = rel[:-5].replace("/", ".")
        mod_to_path[mod] = rel
        if use_fs:
            txt = (repo_dir / rel).read_text(encoding="utf-8", errors="replace")
        else:
            txt = subprocess.check_output(
                ["git", "-C", str(repo_dir), "show", f"{sha}:{rel}"], text=True, errors="replace"
            )
        # Strip block/line comments roughly for cleaner symbol matching
        clean = re.sub(r"/-.*?-/", " ", txt, flags=re.S)
        clean = re.sub(r"--[^\n]*", " ", clean)
        mod_text[mod] = clean
        mod_imports[mod] = set(import_re.findall(clean))
        # Keep non-private declarations of length >= 6 to avoid generic 1-3 char collisions
        decls = {
            m.group(1)
            for m in decl_re.finditer(clean)
            if not m.group(0).startswith("private") and len(m.group(1)) >= 6
        }
        mod_decls[mod] = decls
        if sorry_re.search(clean):
            sorry_modules += 1

    # Filter imports to internal modules present in the tree
    all_mods = set(mod_to_path)
    in_import_count: Counter[str] = Counter()
    total_import_edges = 0
    total_live_symbol_edges = 0
    in_live_symbol_count: Counter[str] = Counter()
    mods_with_internal_import = 0
    mods_with_live_symbol_reuse = 0

    # Pre-tokenize identifiers per module for fast exact membership checks
    token_re = re.compile(r"\b[A-Za-z_][A-Za-z0-9_']{5,}\b")
    for mod, imps in mod_imports.items():
        internal_imps = [imp for imp in imps if imp in all_mods and imp != mod]
        if internal_imps:
            mods_with_internal_import += 1
        tokens = set(token_re.findall(mod_text[mod]))
        live_hit = False
        for imp in internal_imps:
            total_import_edges += 1
            in_import_count[imp] += 1
            # Does importing module reference at least one non-private declaration from `imp`?
            if mod_decls[imp] and (tokens & mod_decls[imp]):
                total_live_symbol_edges += 1
                in_live_symbol_count[imp] += 1
                live_hit = True
        if live_hit:
            mods_with_live_symbol_reuse += 1

    reused_by_import = sum(1 for m in all_mods if in_import_count[m] > 0)
    reused_by_symbol = sum(1 for m in all_mods if in_live_symbol_count[m] > 0)
    multi_reused_by_symbol = sum(1 for m in all_mods if in_live_symbol_count[m] >= 2)
    hub_reused_5plus = sum(1 for m in all_mods if in_live_symbol_count[m] >= 5)

    top_hubs = [
        {
            "module": mod,
            "import_dependents": in_import_count[mod],
            "declaration_referenced_dependents": in_live_symbol_count[mod],
        }
        for mod, _ in in_live_symbol_count.most_common(12)
    ]

    return {
        "pinned_commit": sha,
        "total_lean_modules_d5_library": len(all_mods),
        "modules_with_sorry_token": sorry_modules,
        "modules_importing_internal_module": mods_with_internal_import,
        "modules_with_direct_declaration_reference": mods_with_live_symbol_reuse,
        "internal_module_import_edges": total_import_edges,
        "declaration_referenced_import_edges": total_live_symbol_edges,
        "declaration_reference_edge_ratio_pct": round(
            100.0 * total_live_symbol_edges / total_import_edges, 2
        ) if total_import_edges else 0.0,
        "modules_imported_by_at_least_one_other": reused_by_import,
        "modules_declaration_referenced_by_at_least_one_other": reused_by_symbol,
        "modules_declaration_referenced_by_2plus": multi_reused_by_symbol,
        "modules_declaration_referenced_by_5plus_hubs": hub_reused_5plus,
        "top_declaration_reused_hubs": top_hubs,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--sample-per-month", type=int, default=200)
    parser.add_argument("--trureturing-dir", type=Path, default=None)
    parser.add_argument("--trureturing-rev", type=str, default=None)
    args = parser.parse_args()

    print("1/3 Auditing complete closed-unmerged PR population on the-omega-institute/trureturing...", flush=True)
    totals, closed_prs = audit_all_closed()

    by_category: Counter[str] = Counter()
    by_month_formal_closed: Counter[str] = Counter()
    by_month_infra_closed: Counter[str] = Counter()
    formal_closed_commits = []
    formal_closed_additions = []
    formal_closed_with_failing_ci = 0
    formal_closed_total = 0

    for pr in closed_prs:
        cat = classify_closed_pr(pr)
        by_category[cat] += 1
        m = (pr.get("createdAt") or "")[:7]
        if cat == "infrastructure_docs_tooling":
            by_month_infra_closed[m] += 1
        else:
            formal_closed_total += 1
            by_month_formal_closed[m] += 1
            formal_closed_commits.append((pr.get("commits") or {}).get("totalCount", 0))
            formal_closed_additions.append(pr.get("additions") or 0)
            commits = (pr.get("commits") or {}).get("nodes") or []
            if commits and commits[0] and commits[0].get("commit"):
                rollup = commits[0]["commit"].get("statusCheckRollup")
                if rollup and rollup.get("state") in ("FAILURE", "ERROR"):
                    formal_closed_with_failing_ci += 1

    print("2/3 Auditing monthly longitudinal gate evolution (Jul-Nov 2026)...", flush=True)
    monthly = audit_monthly_evolution(sample_per_month=args.sample_per_month)
    for row in monthly:
        m = row["month"]
        row["closed_formal_exact"] = by_month_formal_closed[m]
        row["closed_infra_exact"] = by_month_infra_closed[m]

    lean_reuse = None
    if args.trureturing_dir and args.trureturing_dir.exists():
        print(f"3/3 Auditing declaration-level vs module-level reuse in {args.trureturing_dir}...", flush=True)
        lean_reuse = audit_local_lean_reuse(args.trureturing_dir, args.trureturing_rev)
    else:
        print("3/3 Skipping local Lean tree reuse audit (pass --trureturing-dir to enable).", flush=True)

    completed = totals["merged_all_time"] + totals["closed_unmerged_all_time"]
    n_closed = len(closed_prs)
    infra_closed = by_category["infrastructure_docs_tooling"]

    summary = {
        "repository": "the-omega-institute/trureturing",
        "audited_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "all_time_totals": {
            **totals,
            "completed_all_time": completed,
            "all_time_merge_rate_pct": round(100.0 * totals["merged_all_time"] / completed, 2) if completed else 0.0,
            "all_time_closed_unmerged_rate_pct": round(100.0 * totals["closed_unmerged_all_time"] / completed, 2) if completed else 0.0,
        },
        "complete_closed_unmerged_audit": {
            "total_closed_prs_inspected": n_closed,
            "formal_lean_closed_count": formal_closed_total,
            "formal_lean_closed_pct": round(100.0 * formal_closed_total / n_closed, 2) if n_closed else 0.0,
            "infrastructure_docs_closed_count": infra_closed,
            "infrastructure_docs_closed_pct": round(100.0 * infra_closed / n_closed, 2) if n_closed else 0.0,
            "formal_closed_with_red_ci_count": formal_closed_with_failing_ci,
            "formal_closed_with_red_ci_pct": round(100.0 * formal_closed_with_failing_ci / formal_closed_total, 2) if formal_closed_total else 0.0,
            "formal_closed_median_commits": round(statistics.median(formal_closed_commits), 1) if formal_closed_commits else None,
            "formal_closed_median_additions": round(statistics.median(formal_closed_additions), 1) if formal_closed_additions else None,
            "taxonomy_counts": dict(by_category.most_common()),
            "taxonomy_pct_of_all_closed": {
                k: round(100.0 * v / n_closed, 2) for k, v in by_category.most_common()
            },
            "taxonomy_pct_of_formal_closed": {
                k: round(100.0 * v / formal_closed_total, 2)
                for k, v in by_category.most_common()
                if k != "infrastructure_docs_tooling"
            },
        },
        "monthly_longitudinal_evolution": monthly,
        "local_lean_reuse_audit": lean_reuse,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"\nSaved deep audit to {args.out}")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
