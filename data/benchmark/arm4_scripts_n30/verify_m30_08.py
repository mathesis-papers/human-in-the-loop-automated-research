#!/usr/bin/env python3
"""
Test the stated inequality psi_sq(G) >= diss(G) directly.

All graph, dissociation, and coloring checks use exact integer arithmetic.
For each tested graph, psi_sq(G) is computed by exhaustive enumeration of
partial colorings, up to permutation of color names. No proof sentences
are used as substitutes for checking the proposition.

Coverage:
  * Every labeled simple graph on 0 through 5 vertices.
  * A deterministic systematic family of graphs on 6 vertices.

The finite search cannot establish the universal proposition.
"""

from itertools import combinations
from time import monotonic


def partial_colorings_by_color_count(n):
    """Enumerate every partial coloring up to renaming colors.

    A coloring is represented by a tuple of nonempty, disjoint bit masks,
    one mask per color class. Vertices absent from their union are uncolored.
    New colors are introduced in order of their first vertex, which removes
    only redundant permutations of color names.
    """
    buckets = [[] for _ in range(n + 1)]
    classes = []

    def visit(v):
        if v == n:
            buckets[len(classes)].append(tuple(classes))
            return

        bit = 1 << v

        # Leave vertex v uncolored.
        visit(v + 1)

        # Assign an existing color.
        for j in range(len(classes)):
            classes[j] |= bit
            visit(v + 1)
            classes[j] ^= bit

        # Introduce the next color.
        classes.append(bit)
        visit(v + 1)
        classes.pop()

    visit(0)
    return buckets


def make_graph(n, edge_mask):
    edges = tuple(combinations(range(n), 2))
    adjacency = [0] * n
    for j, (u, v) in enumerate(edges):
        if edge_mask & (1 << j):
            adjacency[u] |= 1 << v
            adjacency[v] |= 1 << u

    # Explicitly verify that the candidate is a finite simple undirected graph.
    assert 0 <= edge_mask < (1 << len(edges))
    full = (1 << n) - 1
    for v in range(n):
        assert adjacency[v] & ~full == 0
        assert adjacency[v] & (1 << v) == 0
        for u in range(n):
            assert bool(adjacency[v] & (1 << u)) == bool(
                adjacency[u] & (1 << v)
            )
    return adjacency, edges


def exact_dissociation_number(adjacency):
    """Check all vertex subsets; return the maximum and an attaining subset."""
    n = len(adjacency)
    best_size = 0
    best_set = 0
    for subset in range(1 << n):
        size = subset.bit_count()
        if size <= best_size:
            continue
        remaining = subset
        valid = True
        while remaining:
            bit = remaining & -remaining
            v = bit.bit_length() - 1
            if (adjacency[v] & subset).bit_count() > 1:
                valid = False
                break
            remaining ^= bit
        if valid:
            best_size, best_set = size, subset
    return best_size, best_set


def is_sub_quorum_coloring(adjacency, classes):
    """Check the stated definition exactly, including closed neighborhoods."""
    colored = 0
    for color_class in classes:
        assert color_class != 0
        assert colored & color_class == 0
        colored |= color_class

    for color_class in classes:
        remaining = color_class
        while remaining:
            bit = remaining & -remaining
            v = bit.bit_length() - 1
            closed_neighborhood = adjacency[v] | bit
            total = (closed_neighborhood & colored).bit_count()
            same = (closed_neighborhood & color_class).bit_count()
            if 2 * same < total:
                return False
            remaining ^= bit
    return True


def exact_sub_quorum_number(adjacency, buckets):
    """Exhaustively exclude all larger color counts before returning a maximum."""
    checked = 0
    for k in range(len(adjacency), -1, -1):
        for classes in buckets[k]:
            checked += 1
            if is_sub_quorum_coloring(adjacency, classes):
                return k, classes, checked
    raise AssertionError("The empty partial coloring must be valid.")


def six_vertex_graph_masks():
    """Deterministic coverage of sparse, dense, and mixed edge patterns."""
    edge_count = 15
    full = (1 << edge_count) - 1
    masks = {0, full}

    # All graphs with at most two edges, and all their complements.
    for k in (1, 2):
        for positions in combinations(range(edge_count), k):
            mask = sum(1 << j for j in positions)
            masks.add(mask)
            masks.add(full ^ mask)

    # Evenly spaced masks and alternating patterns at several scales.
    for j in range(129):
        masks.add((j * full) // 128)
    for width in range(1, edge_count + 1):
        mask = sum(
            1 << j for j in range(edge_count) if (j // width) % 2 == 0
        )
        masks.add(mask)
        masks.add(full ^ mask)

    return sorted(masks)


def main():
    started = monotonic()
    tested_graphs = 0
    tested_colorings = 0
    coverage = []

    for n in range(7):
        buckets = partial_colorings_by_color_count(n)
        edge_count = n * (n - 1) // 2
        masks = range(1 << edge_count) if n <= 5 else six_vertex_graph_masks()
        graph_count = 0

        for edge_mask in masks:
            adjacency, edges = make_graph(n, edge_mask)
            diss, diss_set = exact_dissociation_number(adjacency)
            psi, coloring, checked = exact_sub_quorum_number(adjacency, buckets)
            tested_graphs += 1
            graph_count += 1
            tested_colorings += checked

            if psi < diss:
                # Independently recheck the witness subset and the full
                # exclusion of every coloring that could meet the bound.
                vertices = [v for v in range(n) if diss_set & (1 << v)]
                assert len(vertices) == diss
                assert all(
                    (adjacency[v] & diss_set).bit_count() <= 1
                    for v in vertices
                )
                assert is_sub_quorum_coloring(adjacency, coloring)
                assert len(coloring) == psi
                for k in range(diss, n + 1):
                    assert all(
                        not is_sub_quorum_coloring(adjacency, candidate)
                        for candidate in buckets[k]
                    )

                print("Explicit counterexample: finite simple undirected graph")
                print("Vertices:", list(range(n)))
                print("Edges:", [
                    edge for j, edge in enumerate(edges)
                    if edge_mask & (1 << j)
                ])
                print("Maximum dissociation subset:", vertices)
                print("Exact diss(G):", diss)
                print("Exact psi_sq(G):", psi)
                print(
                    "Every partial coloring with at least diss(G) colors "
                    "was exhaustively checked and rejected."
                )
                print("VERDICT: COUNTEREXAMPLE_VERIFIED")
                return

        coverage.append((n, graph_count))

    print("All tested graphs satisfy psi_sq(G) >= diss(G).")
    print("Every labeled simple graph on 0 through 5 vertices was tested.")
    print("Additional systematic 6-vertex graphs were tested.")
    print("Graph counts by vertex count:", coverage)
    print("Total graphs:", tested_graphs)
    print("Partial colorings checked:", tested_colorings)
    print("Both graph invariants were computed exactly by finite enumeration.")
    print("Elapsed seconds: {:.3f}".format(monotonic() - started))
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
