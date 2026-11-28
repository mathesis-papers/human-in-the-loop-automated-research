#!/usr/bin/env python3
"""
Search for a counterexample to the stated proposition itself.

For every generated tree T:
  * Verify exactly that T is a finite, simple, connected tree.
  * Compute diss(T) by exhaustive enumeration of all vertex subsets.
  * Enumerate all partial colorings, up to permutation of color names,
    that use more than diss(T) colors.
  * Check the sub-quorum condition using exact integer arithmetic:
        2 * (same-colored vertices in N[v])
            >= (colored vertices in N[v]).

Unlabeled trees are generated exhaustively by adding a leaf and
deduplicating using an exact canonical tree encoding. Removing a leaf
from any nontrivial tree proves completeness of this generation method.

The search targets all tree isomorphism classes through 11 vertices.
An internal time budget allows a clean exit with an accurately reported
systematic-search summary if the machine is unusually slow.

A consistent verdict reports finite-search evidence, not a proof.
"""

import time


MAX_N = 11
TIME_BUDGET_SECONDS = 11.0
START = time.monotonic()
DEADLINE = START + TIME_BUDGET_SECONDS


class SearchTimeout(Exception):
    pass


def check_time():
    if time.monotonic() >= DEADLINE:
        raise SearchTimeout


def verify_tree(adj):
    """Check every graph/tree hypothesis using exact integer operations."""
    n = len(adj)
    if n == 0:
        return True

    for v, neighbors in enumerate(adj):
        if len(neighbors) != len(set(neighbors)):
            return False
        for w in neighbors:
            if not isinstance(w, int) or not (0 <= w < n):
                return False
            if w == v or v not in adj[w]:
                return False

    if sum(map(len, adj)) != 2 * (n - 1):
        return False

    seen = {0}
    stack = [0]
    while stack:
        v = stack.pop()
        for w in adj[v]:
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return len(seen) == n


def canonical_tree_code(adj):
    """Minimum rooted-parenthesis code: an exact unrooted invariant."""
    def rooted(v, parent):
        children = sorted(rooted(w, v) for w in adj[v] if w != parent)
        return "(" + "".join(children) + ")"

    return min(rooted(root, -1) for root in range(len(adj)))


def next_tree_level(previous):
    """Generate each isomorphism class at the next order exactly once."""
    unique = {}
    for adj in previous:
        check_time()
        n = len(adj)
        for attachment in range(n):
            grown = [list(neighbors) for neighbors in adj]
            grown.append([attachment])
            grown[attachment].append(n)
            grown = tuple(tuple(sorted(neighbors)) for neighbors in grown)
            code = canonical_tree_code(grown)
            if code not in unique:
                unique[code] = grown
    return list(unique.values())


def exact_dissociation_number(adj):
    """Exhaustively maximize subset size subject to induced degree <= 1."""
    n = len(adj)
    neighbor_masks = [
        sum(1 << w for w in neighbors) for neighbors in adj
    ]
    best = 0
    best_mask = 0
    for mask in range(1 << n):
        if (mask & 255) == 0:
            check_time()
        size = mask.bit_count()
        if size <= best:
            continue
        remaining = mask
        valid = True
        while remaining:
            bit = remaining & -remaining
            v = bit.bit_length() - 1
            if (neighbor_masks[v] & mask).bit_count() > 1:
                valid = False
                break
            remaining ^= bit
        if valid:
            best = size
            best_mask = mask
    return best, best_mask


def verify_sub_quorum(adj, coloring):
    """
    -1 means uncolored. Every condition is checked exactly.
    Return (valid, details), with details for all colored vertices.
    """
    if len(coloring) != len(adj):
        return False, []
    if any(not isinstance(c, int) or c < -1 for c in coloring):
        return False, []

    details = []
    for v, color in enumerate(coloring):
        if color == -1:
            continue
        colored_count = 1
        same_count = 1
        for w in adj[v]:
            if coloring[w] != -1:
                colored_count += 1
                if coloring[w] == color:
                    same_count += 1
        if 2 * same_count < colored_count:
            return False, []
        details.append((v, same_count, colored_count))
    return True, details


stats = {
    "trees_examined": 0,
    "candidate_colorings": 0,
    "valid_sub_quorum_candidates": 0,
}
completed_by_order = {0: 1}
witness = None


def search_colorings(adj, diss):
    """
    Restricted-growth enumeration of partial colorings.

    At each vertex choose uncolored, an existing color, or the next new
    color. This represents every partial coloring exactly once modulo
    permutation of color labels.

    Prune only when even assigning a distinct new color to every
    remaining vertex cannot exceed diss(T). Such a branch cannot
    contradict the stated conclusion.
    """
    n = len(adj)
    coloring = [-1] * n

    def visit(position, color_count):
        if color_count + (n - position) <= diss:
            return None

        if position == n:
            stats["candidate_colorings"] += 1
            if (stats["candidate_colorings"] & 255) == 0:
                check_time()

            valid, details = verify_sub_quorum(adj, coloring)
            if valid:
                stats["valid_sub_quorum_candidates"] += 1
                assert color_count > diss
                return tuple(coloring), details
            return None

        coloring[position] = -1
        result = visit(position + 1, color_count)
        if result is not None:
            return result

        for color in range(color_count):
            coloring[position] = color
            result = visit(position + 1, color_count)
            if result is not None:
                return result

        coloring[position] = color_count
        return visit(position + 1, color_count + 1)

    return visit(0, 0)


timed_out = False
try:
    # Under the convention allowing the empty tree, both parameters are 0.
    assert verify_tree(())
    empty_diss, _ = exact_dissociation_number(())
    assert empty_diss == 0

    level = [((),)]  # The single-vertex tree.
    for n in range(1, MAX_N + 1):
        if n > 1:
            level = next_tree_level(level)

        finished_this_order = 0
        for adj in level:
            check_time()
            assert len(adj) == n
            assert verify_tree(adj)

            diss, maximum_mask = exact_dissociation_number(adj)
            result = search_colorings(adj, diss)
            stats["trees_examined"] += 1
            finished_this_order += 1

            if result is not None:
                coloring, details = result

                # Independently recheck the complete witness before reporting.
                assert verify_tree(adj)
                rechecked_diss, rechecked_mask = exact_dissociation_number(adj)
                valid, rechecked_details = verify_sub_quorum(adj, coloring)
                used_colors = {c for c in coloring if c >= 0}
                assert valid
                assert rechecked_diss == diss
                assert len(used_colors) > rechecked_diss

                witness = (
                    adj, coloring, rechecked_diss,
                    rechecked_mask, rechecked_details
                )
                break

        if finished_this_order == len(level):
            completed_by_order[n] = finished_this_order
        if witness is not None:
            break

except SearchTimeout:
    timed_out = True


if witness is not None:
    adj, coloring, diss, maximum_mask, details = witness
    edges = [
        (v, w)
        for v, neighbors in enumerate(adj)
        for w in neighbors
        if v < w
    ]
    colors_used = len({c for c in coloring if c >= 0})

    print("Explicit counterexample to the stated proposition:")
    print("Vertices:", list(range(len(adj))))
    print("Edges:", edges)
    print("Coloring (-1 denotes uncolored):", list(coloring))
    print("Verified finite simple connected tree:", verify_tree(adj))
    print("Number of distinct colors:", colors_used)
    print("Exact dissociation number:", diss)
    print("Maximum dissociation subset:",
          [v for v in range(len(adj)) if maximum_mask & (1 << v)])
    print("Sub-quorum checks (vertex, same-color count, colored count):")
    for v, same_count, colored_count in details:
        print(" ", (v, same_count, colored_count),
              ": 2 *", same_count, ">=", colored_count)
    print("Thus psi_sq(T) >=", colors_used, ">", diss, "= diss(T).")
    print("VERDICT: COUNTEREXAMPLE_VERIFIED")
else:
    print("No counterexample to the stated proposition was found.")
    print("Exhaustively completed tree orders (order: isomorphism classes):",
          completed_by_order)
    print("Nonempty trees fully examined:", stats["trees_examined"])
    print("Potentially violating partial colorings checked exactly:",
          stats["candidate_colorings"])
    print("Such colorings satisfying every sub-quorum condition:",
          stats["valid_sub_quorum_candidates"])
    print("Dissociation numbers were computed by exhaustive subset search.")
    print("Only the proposition's hypotheses and conclusion were tested.")
    if timed_out:
        print("The time budget ended the systematic search; "
              "only the listed completed orders are claimed exhaustive.")
    else:
        print("All tree isomorphism classes through", MAX_N,
              "vertices were exhaustively tested.")
    print("Finite-search consistency does not establish the universal claim.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")
