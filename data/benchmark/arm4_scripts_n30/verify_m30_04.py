#!/usr/bin/env python3
"""Systematically test every assertion of the stated proposition exactly."""

from fractions import Fraction


def cyclic_weight(r):
    return r / (1 + r + r * r)


def test_candidate(r):
    # The proposition's only hypothesis is that r is real and strictly positive.
    # Fractions are exact real numbers; check positivity before any evaluation.
    if not isinstance(r, Fraction):
        raise TypeError("Candidates must be exact rational numbers.")
    if r <= 0:
        raise ValueError("Candidate does not satisfy the hypothesis r > 0.")

    u = cyclic_weight(r)
    reciprocal_r = 1 / r

    # Explicitly verify positivity before evaluating at the reciprocal.
    if reciprocal_r <= 0:
        raise ArithmeticError("A positive rational had a nonpositive reciprocal.")
    reciprocal_u = cyclic_weight(reciprocal_r)

    checks = {
        "strict positivity: U_r > 0": u > 0,
        "upper bound: U_r <= 1/3": u <= Fraction(1, 3),
        "equality characterization: (U_r = 1/3) iff (r = 1)":
            (u == Fraction(1, 3)) == (r == 1),
        "reciprocal symmetry: U_r = U_(1/r)": u == reciprocal_u,
    }

    failed = [name for name, passed in checks.items() if not passed]
    if failed:
        print("Exact counterexample to the stated proposition:")
        print("r =", r)
        print("Hypothesis verified exactly: r is rational, hence real, and r > 0.")
        print("U_r =", u)
        print("1/r =", reciprocal_r)
        print("U_(1/r) =", reciprocal_u)
        print("Failed conclusions:")
        for name in failed:
            print("  " + name)
        print("VERDICT: COUNTEREXAMPLE_VERIFIED")
        return False

    return True


def candidates():
    # Exhaust every positive p/q with 1 <= p,q <= 180.
    # Repetitions are harmless and keep this enumeration simple and bounded.
    for p in range(1, 181):
        for q in range(1, 181):
            yield Fraction(p, q)

    # Probe both sides of the equality case with progressively smaller gaps.
    for base in (2, 3, 10):
        for exponent in range(1, 81):
            scale = base ** exponent
            for r in (
                Fraction(scale - 1, scale),
                Fraction(scale + 1, scale),
            ):
                yield r
                yield 1 / r

    # Probe very small and very large positive parameters without floating-point
    # underflow, overflow, or rounding.
    for base in (2, 3, 10):
        for exponent in range(1, 101):
            scale = base ** exponent
            yield Fraction(1, scale)
            yield Fraction(scale, 1)

    yield Fraction(1, 1)


def main():
    tested = 0
    for r in candidates():
        if not test_candidate(r):
            return
        tested += 1

    print("Checked", tested, "positive rational candidates using exact arithmetic.")
    print("Exhausted all p/q with 1 <= p,q <= 180.")
    print("Also checked reciprocal pairs, values approaching r = 1 from both")
    print("sides, and extreme positive scales through 10^100 and 10^-100.")
    print("Every candidate satisfied all four stated conclusions.")
    print("This bounded search does not by itself prove the universal statement.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
