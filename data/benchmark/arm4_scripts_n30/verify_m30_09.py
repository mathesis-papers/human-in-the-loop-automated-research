#!/usr/bin/env python3
"""
Search for a counterexample to the stated data-processing inequality.

The channel is the qubit dephasing channel
    Phi(X) = K0 X K0^T + K1 X K1^T,
    K0 = diag(1, 0), K1 = diag(0, 1).

All input matrices have rational entries. Density-matrix conditions,
positive definiteness of R and Phi(R), and the Kraus completeness identity
are checked with exact Fraction arithmetic. Distances are evaluated from
the proposition's definition using 70- and 110-digit Decimal arithmetic.
A witness is accepted only if both evaluations give a violation exceeding
1e-6 and agree to within 1e-50.

Only the proposition's conclusion is tested.
"""

from fractions import Fraction as F
from decimal import Decimal, localcontext
from itertools import product
import random
import time


START = time.monotonic()
SEARCH_SECONDS = 10.0
MARGIN = Decimal("0.000001")

ZERO = F(0)
ONE = F(1)
I = ((ONE, ZERO), (ZERO, ONE))
K0 = ((ONE, ZERO), (ZERO, ZERO))
K1 = ((ZERO, ZERO), (ZERO, ONE))


def transpose(A):
    return tuple(tuple(A[j][i] for j in range(2)) for i in range(2))


def add(A, B):
    return tuple(tuple(A[i][j] + B[i][j] for j in range(2))
                 for i in range(2))


def mul(A, B):
    return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(2))
                       for j in range(2)) for i in range(2))


def scale(A, s):
    return tuple(tuple(s * x for x in row) for row in A)


def trace(A):
    return A[0][0] + A[1][1]


def determinant(A):
    return A[0][0] * A[1][1] - A[0][1] * A[1][0]


def symmetric(A):
    return A[0][1] == A[1][0]


def psd_exact(A):
    # Necessary and sufficient for a real symmetric 2 x 2 matrix.
    return (symmetric(A) and A[0][0] >= 0 and A[1][1] >= 0
            and determinant(A) >= 0)


def pd_exact(A):
    return symmetric(A) and A[0][0] > 0 and determinant(A) > 0


def phi(A):
    return add(mul(mul(K0, A), transpose(K0)),
               mul(mul(K1, A), transpose(K1)))


# An explicit Kraus representation establishes complete positivity.
# Its exact completeness identity establishes trace preservation.
KRAUS_SUM = add(mul(transpose(K0), K0), mul(transpose(K1), K1))
if KRAUS_SUM != I:
    raise RuntimeError("Kraus completeness check failed.")


def verify_hypotheses(P, Q, R):
    checks = {
        "P is positive semidefinite": psd_exact(P),
        "Q is positive semidefinite": psd_exact(Q),
        "Tr(P) = 1": trace(P) == ONE,
        "Tr(Q) = 1": trace(Q) == ONE,
        "R is positive definite": pd_exact(R),
        "K0^T K0 + K1^T K1 = I": KRAUS_SUM == I,
        "Phi(R) is positive definite": pd_exact(phi(R)),
        "Phi(P) is a density matrix":
            psd_exact(phi(P)) and trace(phi(P)) == ONE,
        "Phi(Q) is a density matrix":
            psd_exact(phi(Q)) and trace(phi(Q)) == ONE,
    }
    if not all(checks.values()):
        raise RuntimeError("Candidate failed exact hypothesis verification.")
    return checks


def decimal_matrix(A):
    return tuple(tuple(Decimal(x.numerator) / Decimal(x.denominator)
                       for x in row) for row in A)


def sqrt_psd_decimal(A):
    """
    Principal square root of a nonzero real symmetric PSD 2 x 2 matrix:
        sqrt(A) = (A + sqrt(det(A)) I)
                  / sqrt(Tr(A) + 2 sqrt(det(A))).

    Symmetrization removes only Decimal roundoff in congruence products.
    """
    off = (A[0][1] + A[1][0]) / Decimal(2)
    A = ((A[0][0], off), (off, A[1][1]))
    d = determinant(A)

    # Exact PSD was established before conversion. Congruences preserve PSD.
    # Permit only roundoff-sized negative determinants at working precision.
    size = max(Decimal(1), *(abs(x) for row in A for x in row))
    tolerance = Decimal(10) ** (-(local_precision() - 12)) * size * size
    if d < 0:
        if -d > tolerance:
            raise ArithmeticError("Unexpected negative determinant.")
        d = Decimal(0)

    s = d.sqrt()
    denominator = (trace(A) + Decimal(2) * s).sqrt()
    if denominator == 0:
        z = Decimal(0)
        return ((z, z), (z, z))
    return (
        ((A[0][0] + s) / denominator, off / denominator),
        (off / denominator, (A[1][1] + s) / denominator),
    )


def local_precision():
    from decimal import getcontext
    return getcontext().prec


def inverse_decimal(A):
    d = determinant(A)
    if d <= 0:
        raise ArithmeticError("Reference matrix is not positive definite.")
    return ((A[1][1] / d, -A[0][1] / d),
            (-A[1][0] / d, A[0][0] / d))


def distance_decimal(P, Q, R):
    P, Q, R = map(decimal_matrix, (P, Q, R))
    S = sqrt_psd_decimal(R)
    A = sqrt_psd_decimal(mul(mul(S, P), S))
    B = sqrt_psd_decimal(mul(mul(S, Q), S))
    fidelity = trace(mul(mul(A, inverse_decimal(R)), B))
    return trace(P) + trace(Q) - Decimal(2) * fidelity


def evaluate(P, Q, R, precision):
    with localcontext() as ctx:
        ctx.prec = precision
        before = distance_decimal(P, Q, R)
        after = distance_decimal(phi(P), phi(Q), phi(R))
        gap = after - before
        return before, after, gap


def format_matrix(A):
    return "[" + ", ".join(
        "[" + ", ".join(str(x) for x in row) + "]" for row in A
    ) + "]"


tested = 0


def test_candidate(P, Q, R):
    global tested
    checks = verify_hypotheses(P, Q, R)
    tested += 1

    low = evaluate(P, Q, R, 70)
    if low[2] <= MARGIN:
        return False

    high = evaluate(P, Q, R, 110)
    if high[2] <= MARGIN:
        return False
    with localcontext() as ctx:
        ctx.prec = 120
        agreement = max(abs(a - b) for a, b in zip(low, high))
    if agreement > Decimal("1e-50"):
        return False

    print("Explicit qubit counterexample to the stated proposition.")
    print("All displayed matrix entries are exact rational numbers.")
    print("P =", format_matrix(P))
    print("Q =", format_matrix(Q))
    print("R =", format_matrix(R))
    print("K0 =", format_matrix(K0))
    print("K1 =", format_matrix(K1))
    print("Phi(X) = K0 X K0^T + K1 X K1^T")
    print("Phi(P) =", format_matrix(phi(P)))
    print("Phi(Q) =", format_matrix(phi(Q)))
    print("Phi(R) =", format_matrix(phi(R)))
    print("Exact hypothesis checks:")
    for label, result in checks.items():
        print("  {}: {}".format(label, result))
    print("det(P) =", determinant(P))
    print("det(Q) =", determinant(Q))
    print("det(R) =", determinant(R))
    print("det(Phi(R)) =", determinant(phi(R)))
    print("B_R(P,Q) =", high[0])
    print("B_Phi(R)(Phi(P),Phi(Q)) =", high[1])
    print("Violation (output distance minus input distance) =", high[2])
    print("Maximum discrepancy between 70- and 110-digit checks =", agreement)
    print("Candidates checked =", tested)
    print("VERDICT: COUNTEREXAMPLE_VERIFIED")
    return True


def main():
    # A deterministic rational grid, including interior and boundary densities.
    densities = []
    for a, c in product(
        (F(0), F(1, 4), F(1, 2), F(3, 4), F(1)),
        (F(-1, 2), F(-1, 4), F(0), F(1, 4), F(1, 2)),
    ):
        P = ((a, c), (c, ONE - a))
        if psd_exact(P):
            densities.append(P)

    references = []
    for u, w, v in product(
        (F(1, 4), F(1), F(4)),
        (F(1, 4), F(1), F(4)),
        (F(-1), F(-1, 2), F(0), F(1, 2), F(1)),
    ):
        R = ((u, v), (v, w))
        if pd_exact(R):
            references.append(R)

    # Interleave the grid reproducibly to explore different references early.
    grid = list(product(densities, densities, references))
    rng = random.Random(30009)
    rng.shuffle(grid)
    completed_grid = True

    for P, Q, R in grid:
        if time.monotonic() - START > SEARCH_SECONDS:
            completed_grid = False
            break
        if test_candidate(P, Q, R):
            return

    # Additional deterministic seeded sampling of exact rational SPD matrices.
    random_tests = 0

    def random_spd():
        a, b, c, d = (rng.randint(-12, 12) for _ in range(4))
        return (
            (F(a * a + b * b + 1), F(a * c + b * d)),
            (F(a * c + b * d), F(c * c + d * d + 1)),
        )

    while (random_tests < 1500
           and time.monotonic() - START < SEARCH_SECONDS):
        P = random_spd()
        Q = random_spd()
        R = random_spd()
        P = scale(P, ONE / trace(P))
        Q = scale(Q, ONE / trace(Q))
        random_tests += 1
        if test_candidate(P, Q, R):
            return

    print("No counterexample found in {} exactly admissible candidates."
          .format(tested))
    print("Systematic rational grid: {} of {} candidates checked."
          .format("all" if completed_grid else "a time-limited subset",
                  len(grid)))
    print("Additional seeded rational samples checked:", random_tests)
    print("Channel: qubit dephasing with exactly verified Kraus completeness.")
    print("Distances evaluated at 70 decimal digits; any proposed violation")
    print("required an independent 110-digit check and a margin above 1e-6.")
    print("This finite search does not establish the universal proposition.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
