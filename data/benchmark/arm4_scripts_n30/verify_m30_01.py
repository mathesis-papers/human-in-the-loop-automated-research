#!/usr/bin/env python3
"""
Search for a counterexample to the stated proposition using exact integers.

Exhaustively examine every vertex subset for 2 <= m <= 4, then
exhaustively generate every independent set for 5 <= m <= 7.
A counterexample must be an independent set that is maximal by inclusion
in the exact Cartesian square K_m box K_m and has cardinality different
from m.
"""

from itertools import combinations


def rook_graph(m):
    """Return exact adjacency bitmasks for K_m box K_m."""
    adjacency = []
    for i in range(m):
        for j in range(m):
            neighbors = 0
            for r in range(m):
                for c in range(m):
                    if (i, j) != (r, c) and (i == r or j == c):
                        neighbors |= 1 << (r * m + c)
            adjacency.append(neighbors)
    return adjacency


def inspect_set(mask, adjacency, full_mask):
    """Return (independent, maximal), checking the actual graph."""
    remaining = mask
    dominated = mask
    while remaining:
        bit = remaining & -remaining
        vertex = bit.bit_length() - 1
        if adjacency[vertex] & mask:
            return False, False
        dominated |= adjacency[vertex]
        remaining ^= bit
    # An independent set is maximal precisely when every outside vertex
    # has a neighbor in the set.
    return True, dominated == full_mask


def independently_verify_witness(m, mask):
    """Recheck all hypotheses and the failed conclusion directly."""
    if type(m) != int or m < 2:
        return None
    if type(mask) != int or mask < 0 or mask >= (1 << (m * m)):
        return None

    vertices = [(i, j) for i in range(m) for j in range(m)]
    chosen = [v for index, v in enumerate(vertices) if mask & (1 << index)]
    chosen_set = set(chosen)

    # Exact Cartesian-product adjacency: distinct vertices sharing a
    # row or column. Check independence without relying on bitmasks.
    for (i, j), (r, c) in combinations(chosen, 2):
        if i == r or j == c:
            return None

    # Verify maximality by checking every vertex outside the set.
    for i, j in vertices:
        if (i, j) not in chosen_set:
            if not any(i == r or j == c for r, c in chosen):
                return None

    if len(chosen) == m:
        return None

    return chosen


def all_independent_masks(m, row=0, used_columns=0, mask=0):
    """
    Enumerate every independent set exactly once.

    Each row contains either no selected vertex or exactly one selected
    vertex, and selected columns cannot repeat. These are precisely all
    independent sets of the rook graph.
    """
    if row == m:
        yield mask
        return

    yield from all_independent_masks(m, row + 1, used_columns, mask)

    available = ((1 << m) - 1) & ~used_columns
    while available:
        column_bit = available & -available
        column = column_bit.bit_length() - 1
        yield from all_independent_masks(
            m,
            row + 1,
            used_columns | column_bit,
            mask | (1 << (row * m + column)),
        )
        available ^= column_bit


def main():
    summaries = []

    for m in range(2, 8):
        adjacency = rook_graph(m)
        full_mask = (1 << (m * m)) - 1
        independent_count = 0
        maximal_count = 0
        maximal_sizes = set()

        if m <= 4:
            candidates = range(1 << (m * m))
            method = "every vertex subset"
        else:
            candidates = all_independent_masks(m)
            method = "every independent set"

        tested_count = 0
        for mask in candidates:
            tested_count += 1
            independent, maximal = inspect_set(mask, adjacency, full_mask)
            if not independent:
                continue

            independent_count += 1
            if maximal:
                maximal_count += 1
                size = mask.bit_count()
                maximal_sizes.add(size)

                if size != m:
                    witness = independently_verify_witness(m, mask)
                    if witness is not None:
                        print("Explicit counterexample to the stated proposition:")
                        print("m =", m)
                        print("Graph: K_m box K_m, with vertices (row, column).")
                        print("Coordinates are zero-based.")
                        print("Independent set =", witness)
                        print("Cardinality =", len(witness))
                        print("Claimed cardinality =", m)
                        print("Verified exactly: integer m >= 2; all vertices valid;")
                        print("no selected pair adjacent; every outside vertex")
                        print("adjacent to a selected vertex; cardinality differs from m.")
                        print("VERDICT: COUNTEREXAMPLE_VERIFIED")
                        return

        summaries.append(
            f"m={m}: examined {tested_count} candidates ({method}); "
            f"{independent_count} independent sets; "
            f"{maximal_count} maximal independent sets; "
            f"maximal cardinalities={sorted(maximal_sizes)}."
        )

    print("All adjacency, independence, and maximality checks used exact integers.")
    for summary in summaries:
        print(summary)
    print("No counterexample found in the exhaustive searches for 2 <= m <= 7.")
    print("The finite search alone does not establish the claim for every integer m.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
