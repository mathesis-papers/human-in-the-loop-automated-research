#!/usr/bin/env python3
"""Test only the two conclusions of the stated proposition, exactly."""

from fractions import Fraction
from itertools import product


def cross(u, v):
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def column_rank(u, v):
    """Compute the rank of the 3-by-2 column matrix by exact elimination."""
    matrix = [[Fraction(u[i]), Fraction(v[i])] for i in range(3)]
    rank = 0
    for col in range(2):
        pivot = next(
            (row for row in range(rank, 3) if matrix[row][col] != 0),
            None,
        )
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        pivot_value = matrix[rank][col]
        matrix[rank] = [entry / pivot_value for entry in matrix[rank]]
        for row in range(3):
            if row != rank:
                multiplier = matrix[row][col]
                matrix[row] = [
                    matrix[row][j] - multiplier * matrix[rank][j]
                    for j in range(2)
                ]
        rank += 1
    return rank


def verify_and_report_ad_witness(u, v, w):
    # Exact rational coordinates certify membership in R^3.
    assert all(len(vector) == 3 for vector in (u, v, w))
    assert all(
        isinstance(entry, (int, Fraction))
        for vector in (u, v, w)
        for entry in vector
    )
    residual = dot(cross(u, v), w) + dot(v, cross(u, w))
    assert residual != 0
    print("Ad-invariance counterexample, with exact rational coordinates:")
    print("u =", u)
    print("v =", v)
    print("w =", w)
    print("<u x v, w> + <v, u x w> =", residual)
    print("VERDICT: COUNTEREXAMPLE_VERIFIED")


def verify_and_report_commuting_witness(u, v):
    assert len(u) == len(v) == 3
    assert all(isinstance(entry, (int, Fraction)) for entry in u + v)
    bracket = cross(u, v)
    rank = column_rank(u, v)
    assert bracket == (0, 0, 0)  # The stated commuting hypothesis.
    assert rank == 2             # Exact violation of linear dependence.
    print("Commuting, linearly independent counterexample:")
    print("u =", u)
    print("v =", v)
    print("u x v =", bracket)
    print("Exact rank of the matrix with columns u and v =", rank)
    print("VERDICT: COUNTEREXAMPLE_VERIFIED")


def main():
    # The ad-invariance residual is trilinear. Checking every ordered
    # standard-basis triple also certifies this identity over all R^3.
    basis = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    basis_checks = 0
    for u, v, w in product(basis, repeat=3):
        basis_checks += 1
        if dot(cross(u, v), w) + dot(v, cross(u, w)) != 0:
            verify_and_report_ad_witness(u, v, w)
            return

    # Additional exhaustive exact tests, including zero vectors.
    integer_vectors = tuple(product((-1, 0, 1), repeat=3))
    triple_checks = 0
    for u, v, w in product(integer_vectors, repeat=3):
        triple_checks += 1
        if dot(cross(u, v), w) + dot(v, cross(u, w)) != 0:
            verify_and_report_ad_witness(u, v, w)
            return

    rational_values = tuple(Fraction(k, 2) for k in range(-2, 3))
    rational_vectors = tuple(product(rational_values, repeat=3))
    pair_checks = 0
    commuting_checks = 0
    for u, v in product(rational_vectors, repeat=2):
        pair_checks += 1
        if cross(u, v) == (0, 0, 0):
            commuting_checks += 1
            if column_rank(u, v) == 2:
                verify_and_report_commuting_witness(u, v)
                return

    print(
        "Exact ad-invariance checks:",
        basis_checks,
        "basis triples and",
        triple_checks,
        "integer-grid triples.",
    )
    print(
        "Exact commuting tests:",
        pair_checks,
        "rational-grid ordered pairs;",
        commuting_checks,
        "commuting pairs independently checked by exact matrix rank.",
    )
    print("Zero vectors and boundary cases are included.")
    print("Only the stated proposition's conclusions were tested.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
