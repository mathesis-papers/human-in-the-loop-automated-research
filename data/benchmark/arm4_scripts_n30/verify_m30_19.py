#!/usr/bin/env python3
"""
Test the stated proposition using the abelian Cayley graph
Cay(Z/4Z, {1, 3}) = C4.

All checks use exact integer arithmetic. Exhaustively enumerate every subset
of the base graph and its Cartesian square to determine their maximal
independent sets.
"""

from collections import deque


def cayley_adjacency(n, connection_set):
    """Adjacency bitmasks for Cay(Z/nZ, connection_set)."""
    adjacency = [0] * n
    for vertex in range(n):
        for step in connection_set:
            adjacency[vertex] |= 1 << ((vertex + step) % n)
    return adjacency


def verify_simple_undirected(adjacency):
    n = len(adjacency)
    for u in range(n):
        assert not (adjacency[u] & (1 << u)), "Loop detected"
        assert adjacency[u] >> n == 0, "Invalid vertex"
        for v in range(n):
            assert bool(adjacency[u] & (1 << v)) == bool(
                adjacency[v] & (1 << u)
            ), "Asymmetric adjacency"


def is_connected(adjacency):
    seen = {0}
    queue = deque([0])
    while queue:
        u = queue.popleft()
        neighbors = adjacency[u]
        while neighbors:
            bit = neighbors & -neighbors
            neighbors ^= bit
            v = bit.bit_length() - 1
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return len(seen) == len(adjacency)


def is_maximal_independent(mask, adjacency):
    """
    An independent set is maximal iff it dominates every vertex.
    Both conditions are checked exactly.
    """
    full_mask = (1 << len(adjacency)) - 1
    if mask < 0 or mask & ~full_mask:
        return False

    dominated = mask
    remaining = mask
    while remaining:
        bit = remaining & -remaining
        remaining ^= bit
        vertex = bit.bit_length() - 1
        if adjacency[vertex] & mask:
            return False
        dominated |= adjacency[vertex]
    return dominated == full_mask


def enumerate_maximal_independent_sets(adjacency):
    """Return counts and one representative for each maximal-set size."""
    counts = {}
    representatives = {}
    for mask in range(1 << len(adjacency)):
        if is_maximal_independent(mask, adjacency):
            size = bin(mask).count("1")
            counts[size] = counts.get(size, 0) + 1
            representatives.setdefault(size, mask)
    return counts, representatives


def cartesian_square(adjacency):
    """Vertex (u, v) has integer index n*u + v."""
    n = len(adjacency)
    square = [0] * (n * n)
    for u in range(n):
        for v in range(n):
            index = n * u + v
            for w in range(n):
                if adjacency[u] & (1 << w):
                    square[index] |= 1 << (n * w + v)
                if adjacency[v] & (1 << w):
                    square[index] |= 1 << (n * u + w)
    return square


def coordinates(mask, n):
    return [
        divmod(index, n)
        for index in range(n * n)
        if mask & (1 << index)
    ]


def main():
    n = 4
    group = tuple(range(n))
    connection_set = {1, 3}

    # Verify every group axiom and commutativity by exhaustive exact checks.
    add = lambda a, b: (a + b) % n
    assert len(set(group)) == n
    for a in group:
        assert add(a, 0) == a == add(0, a)
        assert any(add(a, b) == 0 == add(b, a) for b in group)
        for b in group:
            assert add(a, b) in group
            assert add(a, b) == add(b, a)
            for c in group:
                assert add(add(a, b), c) == add(a, add(b, c))

    assert connection_set <= set(group)
    assert 0 not in connection_set
    assert {(-s) % n for s in connection_set} == connection_set

    base = cayley_adjacency(n, connection_set)
    verify_simple_undirected(base)
    assert is_connected(base)

    base_counts, _ = enumerate_maximal_independent_sets(base)
    assert base_counts, "A finite graph must have a maximal independent set"
    base_is_well_covered = len(base_counts) == 1

    square = cartesian_square(base)
    verify_simple_undirected(square)
    square_counts, square_representatives = (
        enumerate_maximal_independent_sets(square)
    )

    print("Exact exhaustive test: Gamma = Z/4Z, S = {1, 3}.")
    print("Verified: finite abelian group; 0 not in S; S = -S.")
    print("Verified: the Cayley graph is simple, undirected, and connected.")
    print("Base subsets checked:", 1 << n)
    print("Base maximal independent set counts by size:", base_counts)
    print("Cartesian-square subsets checked:", 1 << (n * n))
    print("Square maximal independent set counts by size:", square_counts)

    if base_is_well_covered and len(square_counts) > 1:
        smaller_size = min(square_counts)
        larger_size = max(square_counts)
        smaller = square_representatives[smaller_size]
        larger = square_representatives[larger_size]

        # Independently recheck the actual witnesses before reporting.
        assert is_maximal_independent(smaller, square)
        assert is_maximal_independent(larger, square)
        assert bin(smaller).count("1") == smaller_size
        assert bin(larger).count("1") == larger_size
        assert smaller_size < larger_size
        assert len(base_counts) == 1

        print("All stated hypotheses are satisfied exactly.")
        print("G is well-covered with maximal independent set size:",
              next(iter(base_counts)))
        print("Smaller maximal independent set in G box G:",
              coordinates(smaller, n))
        print("Its cardinality:", smaller_size)
        print("Larger maximal independent set in G box G:",
              coordinates(larger, n))
        print("Its cardinality:", larger_size)
        print("Both square sets are independent and dominate every vertex,")
        print("so both are maximal. Their unequal sizes refute the conclusion.")
        print("VERDICT: COUNTEREXAMPLE_VERIFIED")
    else:
        print("No counterexample found in this exhaustive finite test.")
        print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
