#!/usr/bin/env python3
"""Systematically test the stated qubit subentropy proposition."""

from decimal import Decimal, localcontext
from fractions import Fraction

PRECISION = 100
VIOLATION_MARGIN = Decimal("1e-6")
ROUNDING_GUARD = Decimal("1e-85")


def decimal_fraction(value):
    return Decimal(value.numerator) / Decimal(value.denominator)


def verify_hypotheses(p):
    """Verify every state hypothesis exactly for rho = diag(p, 1-p)."""
    assert isinstance(p, Fraction)
    q = Fraction(1) - p
    rho = ((p, Fraction(0)), (Fraction(0), q))

    assert len(rho) == 2 and all(len(row) == 2 for row in rho)
    assert rho[0][1] == rho[1][0]  # Real symmetric, hence Hermitian.
    assert rho[0][0] + rho[1][1] == 1
    assert 0 < p < 1 and 0 < q < 1
    assert p * q > 0              # Both diagonal eigenvalues are positive.
    assert rho[0][0] == p and rho[1][1] == q
    return q, rho


def evaluate(p, precision):
    with localcontext() as ctx:
        ctx.prec = precision
        q, _ = verify_hypotheses(p)
        x, y = decimal_fraction(p), decimal_fraction(q)
        entropy = -(x * x.ln() + y * y.ln())

        if p == Fraction(1, 2):
            subentropy = Decimal(2).ln() - Decimal(1) / 2
            return entropy, subentropy, entropy - subentropy, None

        subentropy = -(x * x * x.ln() - y * y * y.ln()) / (x - y)
        gap = entropy - subentropy
        claimed_gap = x * y / (x - y) * (x / y).ln()
        return entropy, subentropy, gap, claimed_gap


def violations(p, values):
    entropy, subentropy, gap, claimed_gap = values
    failures = []

    if p != Fraction(1, 2):
        residual = abs(gap - claimed_gap)
        if residual >= VIOLATION_MARGIN:
            failures.append(("stated gap identity", residual))
        if gap <= -VIOLATION_MARGIN:
            failures.append(("strict positivity of S-Q", -gap))
        if claimed_gap <= -VIOLATION_MARGIN:
            failures.append(("positivity of the displayed gap formula",
                             -claimed_gap))

    if subentropy - entropy >= VIOLATION_MARGIN:
        failures.append(("Q(rho) < S(rho)", subentropy - entropy))

    return failures


def print_verified_witness(p, failures, values):
    q, rho = verify_hypotheses(p)
    entropy, subentropy, gap, claimed_gap = values
    print("Explicit density matrix with exact rational entries:")
    print("rho =", rho)
    print("p =", p)
    print("q =", q)
    print("Exact hypothesis checks: Hermitian, positive definite, trace 1,")
    print("dimension 2, eigenvalues p and 1-p, and 0 < p < 1.")
    print("p != 1/2:", p != Fraction(1, 2))
    print("S(rho) =", entropy)
    print("Q(rho) =", subentropy)
    print("S(rho)-Q(rho) =", gap)
    if claimed_gap is not None:
        print("Claimed formula =", claimed_gap)
    for name, margin in failures:
        print("Violated conclusion:", name)
        print("Violation margin:", margin)
    print("VERDICT: COUNTEREXAMPLE_VERIFIED")


def main():
    candidates = {Fraction(k, 1000) for k in range(1, 1000)}

    # Systematic rational grids with several different denominators.
    for denominator in (7, 31, 127, 257):
        candidates.update(Fraction(k, denominator)
                          for k in range(1, denominator))

    # Approach both pure-state boundaries over many orders of magnitude.
    for exponent in range(1, 36):
        epsilon = Fraction(1, 10 ** exponent)
        candidates.update((epsilon, 1 - epsilon))

    # Approach the removable singularity from both sides.
    for exponent in range(1, 36):
        epsilon = Fraction(1, 10 ** exponent)
        candidates.update((Fraction(1, 2) - epsilon,
                           Fraction(1, 2) + epsilon))

    maximum_identity_residual = Decimal(0)
    minimum_gap = None

    for p in sorted(candidates):
        values = evaluate(p, PRECISION)
        failures = violations(p, values)

        if failures:
            # Independently increase precision before declaring a witness.
            refined = evaluate(p, 180)
            confirmed = violations(p, refined)
            if confirmed:
                print_verified_witness(p, confirmed, refined)
                return

        _, _, gap, claimed_gap = values
        if minimum_gap is None or gap < minimum_gap:
            minimum_gap = gap
        if claimed_gap is not None:
            maximum_identity_residual = max(
                maximum_identity_residual, abs(gap - claimed_gap)
            )

    # Test the proposition's limiting conclusion directly along explicit
    # two-sided rational sequences. Finite nonzero discrepancies from a
    # limit are never treated as counterexamples to that limit.
    limit_errors = []
    with localcontext() as ctx:
        ctx.prec = PRECISION
        half = Decimal(1) / 2
        for exponent in (2, 4, 8, 12, 20, 30, 35):
            errors = []
            for sign in (-1, 1):
                p = Fraction(1, 2) + sign * Fraction(1, 10 ** exponent)
                gap = evaluate(p, PRECISION)[2]
                errors.append(abs(gap - half))
            limit_errors.append((exponent, max(errors)))

        midpoint = evaluate(Fraction(1, 2), PRECISION)
        midpoint_q_error = abs(
            midpoint[1] - (Decimal(2).ln() - half)
        )
        midpoint_gap_error = abs(midpoint[2] - half)

    print("All sampled density matrices satisfied every hypothesis exactly.")
    print("Distinct rational states checked:", len(candidates))
    print("Tests included rational grids, both pure-state boundaries,")
    print("the maximally mixed state, and two-sided approaches to p=1/2.")
    print("Decimal precision:", PRECISION)
    print("Maximum residual in the stated gap identity:",
          maximum_identity_residual)
    print("Smallest observed entropy gap:", minimum_gap)
    print("Midpoint Q formula residual:", midpoint_q_error)
    print("Midpoint gap residual:", midpoint_gap_error)
    print("Two-sided limit checks: exponent n, max |gap-1/2|")
    for exponent, error in limit_errors:
        print(exponent, error)

    if maximum_identity_residual > ROUNDING_GUARD:
        print("Some numerical residuals exceeded the rounding diagnostic.")
    print("No conclusion violation with margin >= 1e-6 was found.")
    print("These systematic finite tests do not constitute a universal proof.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
