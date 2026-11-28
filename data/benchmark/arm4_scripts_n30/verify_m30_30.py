#!/usr/bin/env python3
"""
Test the stated realignment bound itself.

All hypotheses and the final violation are certified with exact rational
arithmetic. NumPy's SVD is used only to propose a rational dual witness;
the validity of that witness is independently checked exactly.

For a real matrix R, nuclear/operator norm duality gives
    ||R||_1 >= <Q, R> / c
whenever ||Q||_op <= c.

We certify this condition using exact arithmetic:
    e = ||Q^T Q - I||_infinity,
    ||Q||_op <= sqrt(1 + e) <= 1 + e = c.
Thus <Q, R> > c proves that the stated conclusion fails, without
depending on numerical singular-value accuracy.
"""

from fractions import Fraction as F
from math import isqrt
import numpy as np


def transpose(A):
    return [list(row) for row in zip(*A)]


def exact_psd(A):
    """Exact PSD test by symmetric Schur complements, including zero pivots."""
    n = len(A)
    if any(len(row) != n for row in A):
        return False
    if any(A[i][j] != A[j][i] for i in range(n) for j in range(n)):
        return False

    B = [row[:] for row in A]
    while B:
        n = len(B)
        if any(B[i][i] < 0 for i in range(n)):
            return False

        pivot = next((i for i in range(n) if B[i][i] > 0), None)
        if pivot is None:
            # A PSD matrix with all diagonal entries zero must be zero.
            return all(x == 0 for row in B for x in row)

        order = [pivot] + [i for i in range(n) if i != pivot]
        B = [[B[i][j] for j in order] for i in order]
        d = B[0][0]
        B = [
            [B[i][j] - B[i][0] * B[0][j] / d
             for j in range(1, n)]
            for i in range(1, n)
        ]
    return True


def rational_sqrt(x):
    p = isqrt(x.numerator)
    q = isqrt(x.denominator)
    if p * p != x.numerator or q * q != x.denominator:
        raise ValueError("Candidate does not have a rational square root.")
    return F(p, q)


def construct_state(a):
    s = rational_sqrt(1 - a * a)
    M = [[F(0) for _ in range(9)] for _ in range(9)]
    diagonal = [a] * 6 + [(1 + a) / 2, a, (1 + a) / 2]
    for i, x in enumerate(diagonal):
        M[i][i] = x
    for i, j in [(0, 4), (0, 8), (4, 8)]:
        M[i][j] = M[j][i] = a
    M[6][8] = M[8][6] = s / 2
    rho = [[x / (8 * a + 1) for x in row] for row in M]
    return s, rho


def partial_transpose_B(rho):
    # (rho^{T_B})_(i,j),(k,l) = rho_(i,l),(k,j).
    return [
        [rho[3 * i + l][3 * k + j]
         for k in range(3) for l in range(3)]
        for i in range(3) for j in range(3)
    ]


def realignment(rho):
    # R_(i,k),(j,l) = rho_(i,j),(k,l).
    return [
        [rho[3 * i + j][3 * k + l]
         for j in range(3) for l in range(3)]
        for i in range(3) for k in range(3)
    ]


def certified_dual_bound(R):
    numeric_R = np.array([[float(x) for x in row] for row in R])
    U, singular_values, Vh = np.linalg.svd(numeric_R)
    proposed_Q = U @ Vh

    denominator = 10**12
    numerators = [
        [int(round(float(x) * denominator)) for x in row]
        for row in proposed_Q
    ]
    Q = [[F(x, denominator) for x in row] for row in numerators]

    # Exact infinity norm of the symmetric matrix Q^T Q - I.
    residual_bound = max(
        sum(
            abs(
                sum(Q[k][i] * Q[k][j] for k in range(9))
                - F(int(i == j))
            )
            for j in range(9)
        )
        for i in range(9)
    )
    operator_norm_bound = 1 + residual_bound
    pairing = sum(Q[i][j] * R[i][j]
                  for i in range(9) for j in range(9))
    lower_bound = pairing / operator_norm_bound

    return (
        lower_bound,
        residual_bound,
        pairing,
        denominator,
        numerators,
        float(singular_values.sum()),
    )


def main():
    # Pythagorean parameterization ensures sqrt(1-a^2) is rational.
    parameters = [F(1, 2), F(1, 3), F(2, 3), F(1, 4)]
    checked = 0
    required_margin = F(1, 10**6)

    for t in parameters:
        a = (1 - t * t) / (1 + t * t)
        s, rho = construct_state(a)

        # Verify every hypothesis for this candidate exactly.
        assert F(0) < a < F(1)
        assert s >= 0 and s * s == 1 - a * a
        assert rho == transpose(rho)
        assert sum(rho[i][i] for i in range(9)) == 1
        assert exact_psd(rho)
        rho_pt = partial_transpose_B(rho)
        assert exact_psd(rho_pt)
        checked += 1

        R = realignment(rho)
        lower, e, pairing, denominator, numerators, estimate = (
            certified_dual_bound(R)
        )

        if lower - 1 >= required_margin:
            # The following exact inequality is the violation certificate.
            assert pairing > 1 + e
            assert lower > 1
            print("Explicit counterexample to the stated Proposition:")
            print("a =", a)
            print("sqrt(1-a^2) =", s)
            print("rho_a (each entry is an exact rational number):")
            for row in rho:
                print("[" + ", ".join(map(str, row)) + "]")
            print("Exact hypothesis checks passed:")
            print("  0 < a < 1; prescribed matrix entries; symmetry;")
            print("  trace = 1; rho_a >= 0; rho_a^{T_B} >= 0.")
            print("Rational dual certificate Q = integer matrix /", denominator)
            for row in numerators:
                print(row)
            print("Exact e = ||Q^T Q - I||_infinity =", e)
            print("Certified ||Q||_op <= 1 + e.")
            print("Exact pairing <Q,R> =", pairing)
            print("Exact lower bound ||R||_1 >= <Q,R>/(1+e) =", lower)
            print("Certified excess over 1 =", lower - 1)
            print("Approximate certified lower bound =", format(float(lower), ".12f"))
            print("Numerical SVD sum (diagnostic only) =", format(estimate, ".12f"))
            print("VERDICT: COUNTEREXAMPLE_VERIFIED")
            return

    print("Systematically checked", checked, "rational Pythagorean candidates.")
    print("All candidate hypotheses were checked exactly, including positivity")
    print("of the state and its partial transpose. No exact dual certificate")
    print("with violation margin at least 1e-6 was found.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
