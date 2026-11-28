#!/usr/bin/env python3
"""
Test the stated proposition by constructing and exactly verifying a
zero-forcing set of size less than 8 in P(7,3).

A verified forcing set of size 7 proves Z(P(7,3)) <= 7, which contradicts
the claimed equality. Computing the exact minimum is unnecessary.
All verification uses integer arithmetic and finite sets.
"""

from itertools import combinations


def require(condition, message):
    if not condition:
        raise RuntimeError("Verification failed: " + message)


def label(vertex, n):
    return f"u_{vertex}" if vertex < n else f"v_{vertex - n}"


def construct_graph(n):
    """Vertices 0,...,n-1 are u_i; vertices n,...,2n-1 are v_i."""
    vertices = set(range(2 * n))
    edges = set()

    def add_edge(a, b):
        require(a != b, "unexpected loop")
        edges.add(tuple(sorted((a, b))))

    for i in range(n):
        add_edge(i, (i + 1) % n)
        add_edge(i, n + i)
        add_edge(n + i, n + (i + 3) % n)

    adjacency = {vertex: set() for vertex in vertices}
    for a, b in edges:
        adjacency[a].add(b)
        adjacency[b].add(a)

    return vertices, edges, adjacency


def verify_graph_definition(n, vertices, edges, adjacency):
    """Independently check every pair against the stated edge definition."""
    require(type(n) is int and n >= 7, "n must be an integer at least 7")
    require(vertices == set(range(2 * n)), "incorrect vertex set")
    require(set(adjacency) == vertices, "incorrect adjacency domain")

    expected_edges = set()
    for a, b in combinations(sorted(vertices), 2):
        if a < n and b < n:
            expected = ((b - a) % n in (1, n - 1))
        elif a < n <= b:
            expected = (a == b - n)
        else:
            expected = ((b - a) % n in (3, n - 3))

        if expected:
            expected_edges.add((a, b))

    require(edges == expected_edges, "edge set differs from P(n,3)")
    for vertex in vertices:
        expected_neighbors = {
            b if a == vertex else a
            for a, b in expected_edges
            if vertex in (a, b)
        }
        require(
            adjacency[vertex] == expected_neighbors,
            "adjacency differs from the verified edge set",
        )


def find_forcing_trace(vertices, adjacency, initial_blue):
    blue = set(initial_blue)
    trace = []

    while blue != vertices:
        for source in sorted(blue):
            white_neighbors = adjacency[source] - blue
            if len(white_neighbors) == 1:
                target = next(iter(white_neighbors))
                trace.append((source, target))
                blue.add(target)
                break
        else:
            return None

    return trace


def verify_forcing_trace(vertices, edges, initial_blue, trace):
    """Replay using the verified edges, independently of the search adjacency."""
    require(initial_blue <= vertices, "initial set contains an invalid vertex")
    require(len(initial_blue) < 8, "initial set does not contradict the claim")
    require(trace is not None, "no complete forcing trace was found")

    blue = set(initial_blue)
    for step, (source, target) in enumerate(trace, 1):
        require(source in blue, f"source is not blue at step {step}")
        require(target in vertices - blue, f"target is not white at step {step}")

        neighbors = {
            b if a == source else a
            for a, b in edges
            if source in (a, b)
        }
        require(
            neighbors - blue == {target},
            f"source does not have exactly one white neighbor at step {step}",
        )
        blue.add(target)

    require(blue == vertices, "trace does not turn every vertex blue")


def main():
    n = 7
    vertices, edges, adjacency = construct_graph(n)
    verify_graph_definition(n, vertices, edges, adjacency)

    # Explicit candidate: all seven outer-cycle vertices.
    initial_blue = set(range(n))
    trace = find_forcing_trace(vertices, adjacency, initial_blue)

    if trace is None:
        print("Checked the seven outer vertices of the exactly constructed P(7,3).")
        print("No counterexample was verified by this test.")
        print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")
        return

    verify_forcing_trace(vertices, edges, initial_blue, trace)

    print("Counterexample to the stated proposition:")
    print(f"n = {n}, an integer satisfying n >= 7.")
    print(f"Graph: P({n},3), with {len(vertices)} vertices and {len(edges)} edges.")
    print("Every vertex and edge was checked against the stated graph definition.")
    print("Initial blue set: {" +
          ", ".join(label(v, n) for v in sorted(initial_blue)) + "}")
    print(f"Initial blue set size: {len(initial_blue)} < 8.")
    print("Exactly verified forcing sequence:")
    for step, (source, target) in enumerate(trace, 1):
        print(f"  {step}. {label(source, n)} forces {label(target, n)}")
    print(f"All {len(vertices)} vertices become blue.")
    print(f"Therefore Z(P({n},3)) <= {len(initial_blue)} < 8.")
    print("VERDICT: COUNTEREXAMPLE_VERIFIED")


if __name__ == "__main__":
    main()
