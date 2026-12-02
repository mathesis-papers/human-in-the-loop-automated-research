#!/usr/bin/env python3
"""
Test the stated lower bound for the sub-quorum coloring rule.

A coloring is partial: color 0 means uncolored, and positive integers
represent colors. For each colored vertex v, validity requires

    2 * (colored vertices in N[v] having v's color)
        >= (all colored vertices in N[v]).

All checks below use exact integer arithmetic.

Two systematic tests are performed:
  1. Exhaustively enumerate every partial coloring, up to renaming colors,
     of Q_2 and Q_3, and compute their exact maximum numbers of colors.
  2. Explicitly construct and verify the claimed number of colors for
     every dimension from 2 through 12.

The parity construction also has a dimension-independent justification:
flipping one bit changes parity, so no two even-parity vertices are
adjacent. Coloring each even-parity vertex with its own distinct color
therefore gives exactly one colored vertex in each colored vertex's
closed neighborhood. Flipping the first bit bijects the even- and
odd-parity classes, so each class has exactly 2^(n-1) vertices.
"""

import time


def closed_neighborhoods(n):
    return [
        (v,) + tuple(v ^ (1 << bit) for bit in range(n))
        for v in range(1 << n)
    ]


def valid_coloring(colors, neighborhoods):
    """Verify every stated local coloring condition exactly."""
    for v, color in enumerate(colors):
        if color == 0:
            continue
        colored_count = 0
        same_count = 0
        for u in neighborhoods[v]:
            if colors[u] != 0:
                colored_count += 1
                if colors[u] == color:
                    same_count += 1
        if 2 * same_count < colored_count:
            return False
    return True


def exhaustive_maximum(n):
    """
    Enumerate all partial colorings modulo permutation of positive labels.

    At each vertex, choose 0, an existing color, or the next new color.
    Every partial coloring has exactly one such canonical representation.
    """
    neighborhoods = closed_neighborhoods(n)
    colors = [0] * (1 << n)
    tested = 0
    valid = 0
    maximum = 0

    def visit(position, used):
        nonlocal tested, valid, maximum
        if position == len(colors):
            tested += 1
            if valid_coloring(colors, neighborhoods):
                valid += 1
                maximum = max(maximum, used)
            return

        for color in range(used + 2):
            colors[position] = color
            visit(position + 1, max(used, color))
        colors[position] = 0

    visit(0, 0)
    return tested, valid, maximum


def verify_parity_construction(n):
    assert isinstance(n, int) and n >= 2
    vertex_count = 1 << n
    target = 1 << (n - 1)
    colors = [0] * vertex_count
    next_color = 0

    for v in range(vertex_count):
        if bin(v).count("1") % 2 == 0:
            next_color += 1
            colors[v] = next_color

    assert next_color == target
    assert len({c for c in colors if c != 0}) == target

    # Check the hypercube structure and every local condition directly.
    for v in range(vertex_count):
        neighbors = tuple(v ^ (1 << bit) for bit in range(n))
        assert len(set(neighbors)) == n
        assert all(0 <= u < vertex_count for u in neighbors)
        assert all(bin(v ^ u).count("1") == 1 for u in neighbors)

        if colors[v] != 0:
            closed = (v,) + neighbors
            colored_count = sum(colors[u] != 0 for u in closed)
            same_count = sum(colors[u] == colors[v] for u in closed)
            assert colored_count == 1
            assert same_count == 1
            assert 2 * same_count >= colored_count

    return target


def main():
    started = time.monotonic()

    for n in (2, 3):
        tested, valid, maximum = exhaustive_maximum(n)
        bound = 1 << (n - 1)

        # Exhaustive enumeration includes every permissible coloring.
        if maximum < bound:
            print("Counterexample graph: Q_{}".format(n))
            print("Vertices: integers 0 through {}".format((1 << n) - 1))
            print("Edges: pairs whose binary representations differ in one bit")
            print("Hypothesis n >= 2 verified exactly:", n >= 2)
            print("Canonical partial colorings exhaustively checked:", tested)
            print("Valid canonical partial colorings:", valid)
            print("Exact maximum number of colors:", maximum)
            print("Claimed lower bound:", bound)
            print("VERDICT: COUNTEREXAMPLE_VERIFIED")
            return

        print(
            "Q_{}: exhaustively checked {} canonical partial colorings; "
            "{} valid; exact maximum {} >= {}.".format(
                n, tested, valid, maximum, bound
            )
        )

    total_vertices = 0
    for n in range(2, 13):
        color_count = verify_parity_construction(n)
        total_vertices += 1 << n
        print(
            "Q_{}: verified an explicit valid partial coloring with {} colors."
            .format(n, color_count)
        )

    print("All hypothesis and neighborhood checks used exact integers.")
    print("Construction checks covered {} vertices.".format(total_vertices))
    print(
        "For arbitrary n >= 2, bit-flip parity and the first-bit bijection "
        "give the same valid construction with exactly 2^(n-1) colors."
    )
    print("Elapsed time: {:.3f} seconds.".format(time.monotonic() - started))
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
