#!/usr/bin/env python3
"""Search paths for a counterexample and verify every hypothesis exactly."""

from collections import deque


def path_graph(n):
    """Return adjacency bitmasks for the simple undirected path on n vertices."""
    adjacency = [0] * n
    for v in range(n - 1):
        adjacency[v] |= 1 << (v + 1)
        adjacency[v + 1] |= 1 << v
    return adjacency


def verify_simple_undirected(adjacency):
    n = len(adjacency)
    full = (1 << n) - 1
    for v, neighbors in enumerate(adjacency):
        if neighbors < 0 or neighbors & ~full:
            return False
        if neighbors & (1 << v):
            return False
        for w in range(n):
            if bool(neighbors & (1 << w)) != bool(adjacency[w] & (1 << v)):
                return False
    return True


def all_distances(adjacency):
    """Compute exact integer distances; None denotes an unreachable vertex."""
    n = len(adjacency)
    distances = []
    for source in range(n):
        row = [None] * n
        row[source] = 0
        queue = deque([source])
        while queue:
            v = queue.popleft()
            for w in range(n):
                if adjacency[v] & (1 << w) and row[w] is None:
                    row[w] = row[v] + 1
                    queue.append(w)
        distances.append(row)
    return distances


def distance_two_power(distances):
    n = len(distances)
    return [
        sum(
            1 << w
            for w in range(n)
            if v != w and distances[v][w] is not None
            and distances[v][w] <= 2
        )
        for v in range(n)
    ]


def maximal_independent_sets(adjacency):
    """Exhaustively test every subset for independence and maximality."""
    n = len(adjacency)
    full = (1 << n) - 1
    result = []
    for subset in range(1 << n):
        independent = True
        dominated = subset
        for v in range(n):
            if subset & (1 << v):
                if adjacency[v] & subset:
                    independent = False
                    break
                dominated |= adjacency[v]
        # An independent set is maximal exactly when it dominates every vertex.
        if independent and dominated == full:
            result.append(subset)
    return result


def cardinality(subset):
    return bin(subset).count("1")


def vertices(subset, n):
    return tuple(v + 1 for v in range(n) if subset & (1 << v))


def edges(adjacency):
    return [
        (v + 1, w + 1)
        for v in range(len(adjacency))
        for w in range(v + 1, len(adjacency))
        if adjacency[v] & (1 << w)
    ]


def main():
    graphs_checked = 0
    subsets_checked = 0

    # This systematic family contains a six-vertex counterexample.
    for n in range(2, 11):
        graph = path_graph(n)
        if not verify_simple_undirected(graph):
            raise RuntimeError("Invalid graph construction")

        distances = all_distances(graph)
        connected = all(d is not None for row in distances for d in row)
        square = distance_two_power(distances)
        if not verify_simple_undirected(square):
            raise RuntimeError("Invalid square construction")

        full = (1 << n) - 1
        square_not_complete = any(
            square[v] != (full ^ (1 << v)) for v in range(n)
        )

        graph_mis = maximal_independent_sets(graph)
        square_mis = maximal_independent_sets(square)
        graph_sizes = {cardinality(s) for s in graph_mis}
        square_sizes = {cardinality(s) for s in square_mis}

        graphs_checked += 1
        subsets_checked += 2 * (1 << n)

        hypotheses_hold = (
            connected
            and square_not_complete
            and bool(square_mis)
            and len(square_sizes) == 1
        )
        conclusion_fails = len(graph_sizes) > 1

        if hypotheses_hold and conclusion_fails:
            smaller = min(graph_mis, key=cardinality)
            larger = max(graph_mis, key=cardinality)

            print("Explicit counterexample: the path P_%d." % n)
            print("Vertex set:", tuple(range(1, n + 1)))
            print("Edges of G:", edges(graph))
            print("Edges of G^2:", edges(square))
            print("All computations use exact integer arithmetic.")
            print("Verified: G is finite, simple, undirected, and connected.")
            print("Exact distance matrix:")
            for row in distances:
                print(" ", row)

            missing_edge = next(
                (v + 1, w + 1)
                for v in range(n)
                for w in range(v + 1, n)
                if not square[v] & (1 << w)
            )
            print("Verified: G^2 is not complete; missing edge:", missing_edge)
            print("All maximal independent sets of G^2:")
            for subset in square_mis:
                print(" ", vertices(subset, n), "size", cardinality(subset))
            print("Verified: G^2 is well-covered, with sizes:", sorted(square_sizes))
            print("All maximal independent sets of G:")
            for subset in graph_mis:
                print(" ", vertices(subset, n), "size", cardinality(subset))
            print("Conclusion fails: G has maximal independent sets")
            print(" ", vertices(smaller, n), "of size", cardinality(smaller))
            print(" ", vertices(larger, n), "of size", cardinality(larger))
            print("Exhaustively checked every subset in both graphs.")
            print("VERDICT: COUNTEREXAMPLE_VERIFIED")
            return

    print(
        "Checked %d path graphs and %d subsets across the graphs and their "
        "squares using exact arithmetic; no counterexample found."
        % (graphs_checked, subsets_checked)
    )
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
