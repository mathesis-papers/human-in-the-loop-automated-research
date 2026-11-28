#!/usr/bin/env python3
"""
Directly test the stated sub-quorum coloring proposition.

A counterexample must consist of:
  * a finite simple undirected graph in which every vertex has degree 3;
  * a partial coloring satisfying the closed-neighborhood sub-quorum rule;
  * c distinct colors with 5*c > 3*n.

All hypothesis and conclusion checks use exact integer arithmetic.

The search exhausts all partial colorings, up to renaming colors, of every
labeled cubic graph on 4 and 6 vertices, and of several explicit 8-vertex
cubic graphs. It also systematically tests singleton-color subsets and
reproducible random partial colorings of larger explicit cubic graphs.
A negative search result is not claimed to prove the universal proposition.
"""

import itertools
import random


STATS = {
    "graphs_checked": 0,
    "partial_colorings_checked": 0,
    "valid_sub_quorum_colorings": 0,
}
BEST = None


def make_graph(n, edges):
    """Construct and exactly verify a simple undirected cubic graph."""
    assert isinstance(n, int) and n > 0
    adj = [set() for _ in range(n)]
    normalized_edges = set()

    for u, v in edges:
        assert isinstance(u, int) and isinstance(v, int)
        assert 0 <= u < n and 0 <= v < n
        assert u != v
        edge = (min(u, v), max(u, v))
        assert edge not in normalized_edges
        normalized_edges.add(edge)
        adj[u].add(v)
        adj[v].add(u)

    assert all(len(neighbors) == 3 for neighbors in adj)
    assert all(u in adj[v] for v in range(n) for u in adj[v])
    assert len(normalized_edges) * 2 == 3 * n

    closed_masks = []
    for v in range(n):
        mask = 1 << v
        for u in adj[v]:
            mask |= 1 << u
        closed_masks.append(mask)

    STATS["graphs_checked"] += 1
    return n, tuple(sorted(normalized_edges)), tuple(closed_masks)


def verify_witness_independently(graph, coloring):
    """Recheck every hypothesis and the claimed violation from scratch."""
    n, edges, _ = graph
    if len(coloring) != n:
        return False

    adj = [set() for _ in range(n)]
    seen_edges = set()
    for u, v in edges:
        if not (0 <= u < n and 0 <= v < n) or u == v:
            return False
        edge = (min(u, v), max(u, v))
        if edge in seen_edges:
            return False
        seen_edges.add(edge)
        adj[u].add(v)
        adj[v].add(u)

    if any(len(neighbors) != 3 for neighbors in adj):
        return False
    if any(v not in adj[u] for u in range(n) for v in adj[u]):
        return False
    if any(not isinstance(label, int) or label < -1 for label in coloring):
        return False

    for v, label in enumerate(coloring):
        if label == -1:
            continue
        closed = adj[v] | {v}
        colored_count = sum(coloring[u] != -1 for u in closed)
        same_count = sum(coloring[u] == label for u in closed)
        if 2 * same_count < colored_count:
            return False

    colors = {label for label in coloring if label != -1}
    return 5 * len(colors) > 3 * n


def test_coloring(graph, coloring):
    """Test only the proposition's actual coloring condition and bound."""
    global BEST

    n, edges, closed_masks = graph
    STATS["partial_colorings_checked"] += 1

    color_masks = {}
    colored_mask = 0
    for v, label in enumerate(coloring):
        assert isinstance(label, int) and label >= -1
        if label != -1:
            bit = 1 << v
            colored_mask |= bit
            color_masks[label] = color_masks.get(label, 0) | bit

    for v, label in enumerate(coloring):
        if label == -1:
            continue
        closed = closed_masks[v]
        colored_count = (closed & colored_mask).bit_count()
        same_count = (closed & color_masks[label]).bit_count()
        if 2 * same_count < colored_count:
            return

    STATS["valid_sub_quorum_colorings"] += 1
    c = len(color_masks)

    if BEST is None or c * BEST[0] > BEST[1] * n:
        BEST = (n, c)

    if 5 * c > 3 * n:
        assert verify_witness_independently(graph, coloring)
        print("Explicit counterexample, independently verified:")
        print("n =", n)
        print("edges =", list(edges))
        print("coloring (-1 means uncolored) =", list(coloring))
        print("number of distinct colors =", c)
        print("Exact violation: 5*c - 3*n =", 5 * c - 3 * n)

        for v, label in enumerate(coloring):
            if label != -1:
                closed = closed_masks[v]
                total = (closed & colored_mask).bit_count()
                same = (closed & color_masks[label]).bit_count()
                print(
                    "vertex", v,
                    ": same-color closed-neighborhood count =", same,
                    "; colored closed-neighborhood count =", total,
                    "; exact validity slack 2*same-total =", 2 * same - total,
                )

        print("VERDICT: COUNTEREXAMPLE_VERIFIED")
        raise SystemExit(0)


def labeled_cubic_graphs(n):
    """
    Exhaustively enumerate labeled simple cubic graphs.

    At each step, complete the smallest vertex with remaining degree.
    Each labeled graph has exactly one sequence of such choices.
    """
    adj = [set() for _ in range(n)]
    remaining = [3] * n

    def visit():
        v = next((i for i, degree in enumerate(remaining) if degree), None)
        if v is None:
            edges = [
                (u, w)
                for u in range(n)
                for w in adj[u]
                if u < w
            ]
            yield make_graph(n, edges)
            return

        needed = remaining[v]
        candidates = [
            w for w in range(v + 1, n)
            if remaining[w] > 0 and w not in adj[v]
        ]
        if len(candidates) < needed:
            return

        for chosen in itertools.combinations(candidates, needed):
            remaining[v] = 0
            for w in chosen:
                adj[v].add(w)
                adj[w].add(v)
                remaining[w] -= 1

            feasible = sum(remaining) % 2 == 0
            if feasible:
                for u in range(v + 1, n):
                    available = sum(
                        remaining[w] > 0 and w not in adj[u]
                        for w in range(v + 1, n)
                        if w != u
                    )
                    if remaining[u] > available:
                        feasible = False
                        break

            if feasible:
                yield from visit()

            for w in chosen:
                remaining[w] += 1
                adj[v].remove(w)
                adj[w].remove(v)
            remaining[v] = needed

    yield from visit()


def exhaustive_partial_colorings(graph):
    """
    Enumerate every partial coloring modulo color-name permutations.

    -1 denotes uncolored. New colors are introduced in increasing order
    of their first occurrence, so every possible color-class partition
    occurs exactly once.
    """
    n = graph[0]
    coloring = [-1] * n

    def visit(v, number_of_colors):
        if v == n:
            test_coloring(graph, coloring)
            return

        coloring[v] = -1
        visit(v + 1, number_of_colors)

        for label in range(number_of_colors):
            coloring[v] = label
            visit(v + 1, number_of_colors)

        coloring[v] = number_of_colors
        visit(v + 1, number_of_colors + 1)

    visit(0, 0)


def prism_graph(k):
    assert k >= 3
    edges = set()
    for layer in range(2):
        for i in range(k):
            u = layer * k + i
            v = layer * k + (i + 1) % k
            edges.add((min(u, v), max(u, v)))
    for i in range(k):
        edges.add((i, k + i))
    return make_graph(2 * k, sorted(edges))


def mobius_ladder(n):
    assert n >= 6 and n % 2 == 0
    edges = set()
    for i in range(n):
        j = (i + 1) % n
        edges.add((min(i, j), max(i, j)))
    for i in range(n // 2):
        edges.add((i, i + n // 2))
    return make_graph(n, sorted(edges))


def disjoint_k4s(number_of_components):
    edges = []
    for component in range(number_of_components):
        base = 4 * component
        edges.extend(itertools.combinations(range(base, base + 4), 2))
    return make_graph(4 * number_of_components, edges)


def petersen_graph():
    edges = set()
    for i in range(5):
        for u, v in (
            (i, (i + 1) % 5),
            (i, i + 5),
            (i + 5, ((i + 2) % 5) + 5),
        ):
            edges.add((min(u, v), max(u, v)))
    return make_graph(10, sorted(edges))


def test_singleton_subsets(graph):
    """Every colored vertex receives its own distinct color."""
    n = graph[0]
    for mask in range(1 << n):
        coloring = [v if mask & (1 << v) else -1 for v in range(n)]
        test_coloring(graph, coloring)


def test_reproducible_random_colorings(graph, rng, trials=1200):
    n = graph[0]
    for trial in range(trials):
        palette_size = 1 + trial % n
        uncolored_probability = (trial % 9) / 10.0
        coloring = [
            -1 if rng.random() < uncolored_probability
            else rng.randrange(palette_size)
            for _ in range(n)
        ]
        test_coloring(graph, coloring)


def main():
    exhaustive_graph_counts = {}
    for n in (4, 6):
        count = 0
        for graph in labeled_cubic_graphs(n):
            count += 1
            exhaustive_partial_colorings(graph)
        exhaustive_graph_counts[n] = count

    # Known labeled counts also check that graph enumeration is complete.
    assert exhaustive_graph_counts == {4: 1, 6: 70}

    eight_vertex_graphs = [
        prism_graph(4),
        mobius_ladder(8),
        disjoint_k4s(2),
    ]
    for graph in eight_vertex_graphs:
        exhaustive_partial_colorings(graph)

    larger_graphs = [
        petersen_graph(),
        prism_graph(5),
        prism_graph(6),
        prism_graph(7),
        mobius_ladder(10),
        mobius_ladder(12),
        mobius_ladder(14),
        disjoint_k4s(3),
    ]

    rng = random.Random(3029)
    for graph in larger_graphs:
        test_singleton_subsets(graph)
        test_reproducible_random_colorings(graph, rng)

    print(
        "Exhausted all partial colorings up to color renaming on all "
        "1 labeled cubic graph of order 4 and all 70 of order 6."
    )
    print(
        "Also exhausted all partial colorings on the 8-vertex prism, "
        "Mobius ladder, and disjoint union of two K4 graphs."
    )
    print(
        "Tested every singleton-color subset and 1200 reproducible random "
        "partial colorings on each of 8 larger explicit cubic graphs."
    )
    print("Graph instances checked:", STATS["graphs_checked"])
    print("Partial colorings checked:", STATS["partial_colorings_checked"])
    print(
        "Valid sub-quorum colorings checked:",
        STATS["valid_sub_quorum_colorings"],
    )
    if BEST is not None:
        print("Largest observed color/vertex ratio: %d/%d" % (BEST[1], BEST[0]))
    print("All graph, coloring, and bound checks used exact integers.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
