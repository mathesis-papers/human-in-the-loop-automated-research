#!/usr/bin/env python3
"""Compare Schmitt's graph antipode with arXiv:2611.00145v1, Theorem 4."""

from collections import Counter
from functools import cache
from itertools import combinations, permutations, product


def subsets(items):
    for size in range(len(items) + 1):
        yield from combinations(items, size)


@cache
def antipode(vertices, edges):
    """Use the induced-subgraph coproduct, keeping vertex labels temporarily."""
    if not vertices:
        return Counter({(): 1})

    result = Counter({edges: -1})
    for left in subsets(vertices):
        if not left or left == vertices:
            continue
        right = set(vertices) - set(left)
        left_edges = tuple(e for e in edges if set(e) <= set(left))
        right_edges = tuple(e for e in edges if set(e) <= right)
        for forest, coefficient in antipode(left, left_edges).items():
            result[tuple(sorted(forest + right_edges))] -= coefficient
    return result


def theorems_rhs(vertices, edges):
    """Implement equation (21) with c_A deleting the edges in A in (10)."""
    return Counter({
        kept: (-1) ** (len(vertices) + len(kept))
        for kept in subsets(edges)
    })


@cache
def isomorphism_key(vertices, edges):
    """Choose the least edge list among all relabelings of the fixed vertices."""
    return min(
        tuple(sorted(tuple(sorted((p[u], p[v]))) for u, v in edges))
        for p in permutations(vertices)
    )


def by_isomorphism(vertices, terms):
    result = Counter()
    for edges, coefficient in terms.items():
        result[isomorphism_key(vertices, edges)] += coefficient
    return {edges: coefficient for edges, coefficient in sorted(result.items()) if coefficient}


def acyclic_orientations(vertices, edges):
    """Count edge orientations that admit a topological ordering."""
    count = 0
    for oriented in product(*((edge, edge[::-1]) for edge in edges)):
        remaining = set(vertices)
        while remaining:
            sources = remaining - {v for u, v in oriented if u in remaining}
            if not sources:
                break
            remaining -= sources
        count += not remaining
    return count


def main():
    examples = {
        "one vertex": (1, ()),
        "single edge": (2, ((0, 1),)),
        "three-vertex path": (3, ((0, 1), (1, 2))),
        "four-vertex path": (4, ((0, 1), (1, 2), (2, 3))),
        "four-vertex star": (4, ((0, 1), (0, 2), (0, 3))),
    }
    print("Basis keys give canonical edge lists; every term retains all n vertices.")
    for name, (n, edges) in examples.items():
        vertices = tuple(range(n))
        actual = by_isomorphism(vertices, antipode(vertices, edges))
        claimed = by_isomorphism(vertices, theorems_rhs(vertices, edges))
        orientations = acyclic_orientations(vertices, edges)
        print(f"{name} (n={n}): {orientations} acyclic orientations")
        print(f"  coproduct antipode  {actual}")
        print(f"  Theorem 4 RHS      {claimed}")
        print(f"  equal: {actual == claimed}")
        assert orientations == 2 ** len(edges)
        assert actual.get((), 0) == (-1) ** n * orientations
        assert (actual == claimed) == (n == 1)


if __name__ == "__main__":
    main()
