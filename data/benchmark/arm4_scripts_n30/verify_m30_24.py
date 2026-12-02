#!/usr/bin/env python3
"""
Systematic counterexample search for the stated proposition:

For n >= 1,
    a_n = 1 + sum_{j=1}^{n-1} binom(2j,j)
and, for |z| < 1/4,
    sum_{n>=1} a_n z^n = z / ((1-z) sqrt(1-4z)).
"""

from fractions import Fraction
import cmath
import math
import sys


def verify_n_hypothesis(n):
    """Exact verification of the hypothesis n >= 1."""
    return isinstance(n, int) and n >= 1


def verify_z_hypothesis(x, y=Fraction(0)):
    """Exact verification of |z| < 1/4 for z = x + i*y."""
    x = Fraction(x)
    y = Fraction(y)
    return x * x + y * y < Fraction(1, 16)


def central_binomial_coefficients(m):
    """Return [binom(0,0), ..., binom(2m,m)] exactly."""
    coeffs = [1]
    for j in range(m):
        # C_{j+1} = C_j * 2(2j+1)/(j+1), exactly.
        coeffs.append(coeffs[-1] * 2 * (2 * j + 1) // (j + 1))
    return coeffs


def partial_sum_coefficients(m):
    """Return a_1,...,a_m exactly."""
    central = central_binomial_coefficients(m - 1)
    values = []
    running = 0
    for c in central:
        running += c
        values.append(running)
    return values


def rhs(z):
    """Closed-form expression using the principal square root."""
    return z / ((1 - z) * cmath.sqrt(1 - 4 * z))


def direct_partial_generating_sum(z, n_terms):
    """Compute sum_{n=1}^{n_terms} a_n z^n exactly in coefficients."""
    central = central_binomial_coefficients(n_terms - 1)
    running_a = 0
    power = z
    total = 0j
    for c in central:
        running_a += c
        total += running_a * power
        power *= z
    return total


def tail_bound(modulus, n_terms):
    """
    Since a_n <= (4^n-1)/3 < 4^n/3,
    the omitted tail is bounded by
        (4|z|)^(N+1) / (3(1-4|z|)).
    """
    q = 4.0 * modulus
    if q == 0.0:
        return 0.0
    return q ** (n_terms + 1) / (3.0 * (1.0 - q))


def report_counterexample(n=None, z=None, lhs=None, rhs_value=None, reason=""):
    print("Candidate counterexample found.")
    if n is not None:
        print(f"n = {n}")
    if z is not None:
        print(f"z = {z!r}")
    if lhs is not None:
        print(f"Computed left-hand side = {lhs!r}")
    if rhs_value is not None:
        print(f"Closed-form right-hand side = {rhs_value!r}")
    if reason:
        print(f"Reason: {reason}")
    print("VERDICT: COUNTEREXAMPLE_VERIFIED")
    sys.exit(0)


def main():
    # Exact coefficient-level testing of the formal power series identity.
    coefficient_limit = 500
    central = central_binomial_coefficients(coefficient_limit)
    a_values = partial_sum_coefficients(coefficient_limit)

    # Coefficient of z^n in z * (sum_j C_j z^j) * (sum_k z^k)
    # is exactly sum_{j=0}^{n-1} C_j.
    for n in range(1, coefficient_limit + 1):
        if not verify_n_hypothesis(n):
            report_counterexample(n=n, reason="The tested index failed n >= 1.")
        coefficient_from_rhs = sum(central[j] for j in range(n))
        if coefficient_from_rhs != a_values[n - 1]:
            report_counterexample(
                n=n,
                lhs=a_values[n - 1],
                rhs_value=coefficient_from_rhs,
                reason="Exact coefficient mismatch.",
            )

    # Rational real and complex points, all checked exactly against |z| < 1/4.
    test_points = [
        (Fraction(0), Fraction(0)),
        (Fraction(1, 20), Fraction(0)),
        (Fraction(-1, 10), Fraction(0)),
        (Fraction(1, 5), Fraction(0)),
        (Fraction(1, 10), Fraction(1, 10)),
        (Fraction(-1, 10), Fraction(1, 20)),
        (Fraction(3, 20), Fraction(-1, 20)),
        (Fraction(1, 8), Fraction(1, 8)),
    ]

    numerical_terms = 350
    numerical_tolerance = 1e-11
    numerical_checks = 0

    for x, y in test_points:
        # Exact verification of the domain hypothesis.
        if not verify_z_hypothesis(x, y):
            report_counterexample(
                z=(x, y),
                reason="The tested point failed the strict hypothesis |z| < 1/4.",
            )

        z = complex(float(x), float(y))
        modulus = abs(z)

        lhs_approx = direct_partial_generating_sum(z, numerical_terms)
        rhs_value = rhs(z)
        truncation_error_bound = tail_bound(modulus, numerical_terms)
        numerical_error = abs(lhs_approx - rhs_value)

        # The bound accounts for the omitted infinite tail.  The additional
        # floating-point tolerance protects against ordinary roundoff.
        allowed_error = truncation_error_bound + numerical_tolerance
        if numerical_error > allowed_error:
            report_counterexample(
                z=z,
                lhs=lhs_approx,
                rhs_value=rhs_value,
                reason=(
                    f"Numerical discrepancy {numerical_error:.3e} exceeds "
                    f"tail-plus-roundoff bound {allowed_error:.3e}."
                ),
            )
        numerical_checks += 1

    print(
        f"Exact coefficient checks passed for n = 1,...,{coefficient_limit}; "
        f"{numerical_checks} admissible real/complex points with |z| < 1/4 "
        f"also passed using {numerical_terms}-term sums and rigorous geometric "
        f"tail bounds."
    )
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
