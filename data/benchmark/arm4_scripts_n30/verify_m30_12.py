#!/usr/bin/env python3
"""Exhaustively test the stated zero-forcing bound, using exact integers only."""

from itertools import combinations


def main():
    # Vertex i is u_i; vertex 5+i is v_i.
    n = 10
    vertices = tuple(range(n))
    labels = tuple(f"u_{i}" for i in range(5)) + tuple(
        f"v_{i}" for i in range(5)
    )

    def edge(a, b):
        return (min(a, b), max(a, b))

    # Construct precisely the graph specified in the proposition.
    prescribed_edges = set()
    for i in range(5):
        prescribed_edges.add(edge(i, (i + 1) % 5))
        prescribed_edges.add(edge(i, 5 + i))
        prescribed_edges.add(edge(5 + i, 5 + (i + 2) % 5))

    adjacency = [set() for _ in vertices]
    for a, b in prescribed_edges:
        adjacency[a].add(b)
        adjacency[b].add(a)

    # Verify every stated graph hypothesis exactly.
    assert len(vertices) == 10
    assert len(set(labels)) == 10
    assert all(a != b for a, b in prescribed_edges)
    actual_edges = {
        edge(a, b) for a in vertices for b in adjacency[a]
    }
    assert actual_edges == prescribed_edges
    assert len(actual_edges) == 15
    assert all(len(adjacency[a]) == 3 for a in vertices)
    assert all(
        a in adjacency[b]
        for a in vertices
        for b in adjacency[a]
    )

    # No triangles.
    assert all(
        not (
            b in adjacency[a]
            and c in adjacency[b]
            and a in adjacency[c]
        )
        for a, b, c in combinations(vertices, 3)
    )

    # A simple graph has a 4-cycle iff two distinct vertices have
    # at least two distinct common neighbors.
    assert all(
        len(adjacency[a] & adjacency[b]) <= 1
        for a, b in combinations(vertices, 2)
    )

    # The outer vertices exhibit a cycle of length 5, so girth is exactly 5.
    outer_cycle = tuple(range(5))
    assert len(set(outer_cycle)) == 5
    assert all(
        outer_cycle[(i + 1) % 5] in adjacency[outer_cycle[i]]
        for i in range(5)
    )

    reached = {0}
    frontier = [0]
    while frontier:
        a = frontier.pop()
        for b in adjacency[a] - reached:
            reached.add(b)
            frontier.append(b)
    assert reached == set(vertices)

    neighbor_masks = tuple(
        sum(1 << b for b in adjacency[a]) for a in vertices
    )
    full_mask = (1 << n) - 1

    def closure(initial):
        """Apply legal forces until all vertices are blue or none is possible."""
        blue = initial
        sequence = []
        while blue != full_mask:
            for source in vertices:
                if not (blue & (1 << source)):
                    continue
                white_neighbors = neighbor_masks[source] & (full_mask ^ blue)
                if white_neighbors and not (
                    white_neighbors & (white_neighbors - 1)
                ):
                    target = white_neighbors.bit_length() - 1
                    sequence.append((source, target))
                    blue |= white_neighbors
                    break
            else:
                break
        return blue, sequence

    def verify_sequence(initial, sequence):
        """Independently replay and verify every force exactly."""
        blue = {a for a in vertices if initial & (1 << a)}
        for source, target in sequence:
            assert source in blue
            assert target not in blue
            assert adjacency[source] - blue == {target}
            blue.add(target)
        return blue

    tested_by_size = [0] * (n + 1)
    successful_by_size = [0] * (n + 1)
    minimum_size = n + 1
    minimum_example = None

    # Exhaust all 2^10 initial blue subsets, including EVERY set of size < 5.
    #
    # Greedy closure suffices: enlarging a blue set cannot invalidate a force
    # whose target remains white. Consequently, at a terminal greedy closure
    # C, any alternative forcing sequence starting inside C stays inside C.
    # Thus a proper terminal closure rules out every possible forcing order.
    for initial in range(1 << n):
        size = initial.bit_count()
        tested_by_size[size] += 1
        final, sequence = closure(initial)
        replayed = verify_sequence(initial, sequence)
        assert final == sum(1 << a for a in replayed)

        if final != full_mask:
            # Verify that this closure really is terminal.
            assert all(
                len(adjacency[a] - replayed) != 1
                for a in replayed
            )
            continue

        assert replayed == set(vertices)
        successful_by_size[size] += 1
        if size < minimum_size:
            minimum_size = size
            minimum_example = (initial, sequence)

        if size < 5:
            # An explicit legal forcing sequence from fewer than five
            # vertices directly contradicts the proposition's conclusion.
            print("Graph hypotheses verified exactly: prescribed Petersen")
            print("graph, 10 vertices, 3-regular, girth exactly 5.")
            print(
                "Edges:",
                [(labels[a], labels[b]) for a, b in sorted(actual_edges)],
            )
            print(
                "Initial blue set:",
                [labels[a] for a in vertices if initial & (1 << a)],
            )
            print("Initial blue set size:", size)
            print(
                "Verified forcing sequence:",
                [(labels[a], labels[b]) for a, b in sequence],
            )
            print("All 10 vertices become blue.")
            print("VERDICT: COUNTEREXAMPLE_VERIFIED")
            return

    assert sum(tested_by_size) == 1024
    assert sum(tested_by_size[:5]) == 386
    assert sum(successful_by_size[:5]) == 0
    assert minimum_example is not None

    print("All stated graph hypotheses verified with exact integer arithmetic.")
    print("Exhaustively tested all 1,024 initial blue subsets.")
    print("In particular, all 386 subsets of sizes 0 through 4 fail to force.")
    print("Every generated forcing step and terminal closure was checked.")
    print("Computed exact zero-forcing number:", minimum_size)
    initial, sequence = minimum_example
    print(
        "A minimum forcing set:",
        [labels[a] for a in vertices if initial & (1 << a)],
    )
    print(
        "Its verified forcing sequence:",
        [(labels[a], labels[b]) for a, b in sequence],
    )
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
