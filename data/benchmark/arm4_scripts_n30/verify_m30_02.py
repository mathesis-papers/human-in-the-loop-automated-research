#!/usr/bin/env python3
"""
Test only the stated proposition for K_m box K_m.

Vertices are pairs (row, column), with distinct vertices adjacent exactly
when they share a row or a column. All calculations use exact integers.

Exhaustively enumerate every independent set for 2 <= m <= 7, test
maximality against the full graph, and compare maximal-set sizes.
Then systematically test partial placements in larger graphs.

A counterexample is reported only after independently verifying two
maximal independent sets of different sizes in the same graph.
"""

from math import comb, factorial


def make_graph(m):
    assert isinstance(m, int) and m >= 2
    adjacency = []
    for r in range(m):
        for c in range(m):
            neighbors = 0
            for j in range(m):
                if j != c:
                    neighbors |= 1 << (r * m + j)
            for i in range(m):
                if i != r:
                    neighbors |= 1 << (i * m + c)
            adjacency.append(neighbors)
    return adjacency


def independently_verify_maximal(m, vertices):
    """Check independence and maximality directly from pair coordinates."""
    if not isinstance(m, int) or m < 2:
        return False
    if len(vertices) != len(set(vertices)):
        return False
    if any(
        not isinstance(r, int) or not isinstance(c, int)
        or not (0 <= r < m and 0 <= c < m)
        for r, c in vertices
    ):
        return False

    for i, (r, c) in enumerate(vertices):
        for s, d in vertices[i + 1:]:
            if r == s or c == d:
                return False

    chosen = set(vertices)
    for r in range(m):
        for c in range(m):
            if (r, c) not in chosen:
                if not any(r == s or c == d for s, d in vertices):
                    return False
    return True


def report_if_counterexample(m, vertices):
    diagonal = [(i, i) for i in range(m)]
    if (
        len(vertices) != len(diagonal)
        and independently_verify_maximal(m, vertices)
        and independently_verify_maximal(m, diagonal)
    ):
        print("Graph: Cartesian product K_m box K_m")
        print("m =", m)
        print("Vertices: all (r, c) with 0 <= r, c < m")
        print("Distinct vertices are adjacent iff they share a coordinate.")
        print("Maximal independent set A =", vertices)
        print("Maximal independent set B =", diagonal)
        print("|A| =", len(vertices), "; |B| =", len(diagonal))
        print("All hypotheses and both maximality claims checked exactly.")
        print("VERDICT: COUNTEREXAMPLE_VERIFIED")
        return True
    return False


def exhaustive_test(m):
    adjacency = make_graph(m)
    full_mask = (1 << (m * m)) - 1
    counts = {"independent": 0, "maximal": 0}
    placement = []
    found = False

    def visit(row, used_columns, dominated):
        nonlocal found
        if found:
            return
        if row == m:
            counts["independent"] += 1
            if dominated == full_mask:
                counts["maximal"] += 1
                if len(placement) != m:
                    found = report_if_counterexample(m, list(placement))
                    if not found:
                        raise AssertionError("Maximality checks disagree.")
            return

        # Every independent set has at most one vertex in each row.
        visit(row + 1, used_columns, dominated)
        for col in range(m):
            bit = 1 << col
            if not (used_columns & bit):
                vertex = row * m + col
                placement.append((row, col))
                visit(
                    row + 1,
                    used_columns | bit,
                    dominated | adjacency[vertex] | (1 << vertex),
                )
                placement.pop()

    visit(0, 0, 0)
    if found:
        return True, counts

    expected = sum(comb(m, k) ** 2 * factorial(k) for k in range(m + 1))
    assert counts["independent"] == expected
    assert counts["maximal"] == factorial(m)
    return False, counts


def systematic_larger_tests():
    """
    Use several exact row/column permutations at every size k.

    For each non-full partial placement, explicitly find an addable vertex;
    for each full placement, verify maximality directly.
    """
    checked = 0
    for m in (8, 9, 10, 12, 16, 24, 32):
        for shift in sorted({0, 1, m // 2, m - 1}):
            for reverse in (False, True):
                rows = list(range(m))
                columns = [(i + shift) % m for i in range(m)]
                if reverse:
                    columns.reverse()

                for k in range(m + 1):
                    vertices = list(zip(rows[:k], columns[:k]))
                    assert len(set(vertices)) == k
                    used_rows = {r for r, _ in vertices}
                    used_cols = {c for _, c in vertices}
                    assert len(used_rows) == len(used_cols) == k
                    assert all(0 <= r < m and 0 <= c < m
                               for r, c in vertices)

                    if k < m:
                        r = next(r for r in range(m) if r not in used_rows)
                        c = next(c for c in range(m) if c not in used_cols)
                        assert (r, c) not in vertices
                        assert all(r != s and c != d for s, d in vertices)
                    else:
                        assert independently_verify_maximal(m, vertices)
                    checked += 1
    return checked


def main():
    total_independent = 0
    total_maximal = 0
    for m in range(2, 8):
        found, counts = exhaustive_test(m)
        if found:
            return
        total_independent += counts["independent"]
        total_maximal += counts["maximal"]
        print(
            f"m={m}: exhaustively checked {counts['independent']} "
            f"independent sets; all {counts['maximal']} maximal sets "
            f"have cardinality {m}."
        )

    larger_count = systematic_larger_tests()
    print(
        f"Exact exhaustive totals: {total_independent} independent sets "
        f"and {total_maximal} maximal independent sets."
    )
    print(
        f"Additional systematic checks: {larger_count} partial placements "
        "in graphs with m up to 32."
    )
    print("No counterexample to the stated proposition was found.")
    print("Finite computational tests alone do not establish the universal claim.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
