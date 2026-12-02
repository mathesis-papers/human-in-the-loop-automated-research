#!/usr/bin/env python3
"""
Test only the stated proposition: the Wigner formula and its normalization.

The primary checks use exact symbolic arithmetic for arbitrary sigma > 0 and
real q, p. Independent high-precision quadrature checks a systematic grid of
exact rational parameters directly against the defining Wigner integral.
"""
from fractions import Fraction
import sympy as sp
import mpmath as mp


def main():
    sigma = sp.Symbol("sigma", positive=True)
    q, p, x, y = sp.symbols("q p x y", real=True)

    # Construct precisely the state and density kernel in the hypotheses.
    def psi(z):
        return (sp.pi * sigma**2) ** (-sp.Rational(1, 4)) * sp.exp(
            -z**2 / (2 * sigma**2)
        )

    rho = psi(q + y) * sp.conjugate(psi(q - y))

    # These exact checks also confirm normalization and centering of the
    # specified state. A normalized rank-one kernel describes a pure state.
    state_norm = sp.integrate(psi(x) * sp.conjugate(psi(x)), (x, -sp.oo, sp.oo))
    position_mean = sp.integrate(
        x * psi(x) * sp.conjugate(psi(x)), (x, -sp.oo, sp.oo)
    )
    momentum_mean = sp.integrate(
        sp.conjugate(psi(x)) * (-sp.I) * sp.diff(psi(x), x),
        (x, -sp.oo, sp.oo),
    )
    if not (
        sp.simplify(state_norm - 1) == 0
        and sp.simplify(position_mean) == 0
        and sp.simplify(momentum_mean) == 0
    ):
        raise RuntimeError("Unable to certify the specified state's hypotheses.")

    # Evaluate the defining integral itself. Its imaginary part vanishes
    # exactly because rho is real and even in y, while sin(2*p*y) is odd.
    if not (
        sp.simplify(sp.conjugate(rho) - rho) == 0
        and sp.simplify(rho.subs(y, -y) - rho) == 0
    ):
        raise RuntimeError("Unable to certify the integral's parity.")

    w_from_definition = sp.simplify(
        sp.integrate(rho * sp.cos(2 * p * y), (y, -sp.oo, sp.oo)) / sp.pi
    )
    w_claimed = sp.exp(-q**2 / sigma**2 - sigma**2 * p**2) / sp.pi
    formula_residual = sp.simplify(w_from_definition - w_claimed)

    # Integrate the Wigner function obtained from its definition.
    w_mass = sp.simplify(
        sp.integrate(
            sp.integrate(w_from_definition, (p, -sp.oo, sp.oo)),
            (q, -sp.oo, sp.oo),
        )
    )
    mass_residual = sp.simplify(w_mass - 1)

    # A failure to simplify is not, by itself, a counterexample.
    symbolic_formula_verified = formula_residual == 0
    symbolic_mass_verified = mass_residual == 0

    mp.mp.dps = 40

    def mp_fraction(value):
        return mp.mpf(value.numerator) / value.denominator

    widths = [
        Fraction(1, 10),
        Fraction(1, 2),
        Fraction(1),
        Fraction(2),
        Fraction(10),
    ]
    coordinates = [Fraction(-2), Fraction(0), Fraction(2)]
    count = 0
    max_error = mp.mpf("0")

    for s_exact in widths:
        # Exact positivity is the only free state-parameter hypothesis.
        assert s_exact > 0
        for a_exact in coordinates:
            for b_exact in coordinates:
                q_exact = s_exact * a_exact
                p_exact = b_exact / s_exact
                assert isinstance(q_exact, Fraction)
                assert isinstance(p_exact, Fraction)

                s = mp_fraction(s_exact)
                qv = mp_fraction(q_exact)
                pv = mp_fraction(p_exact)

                # Substitute y = sigma*t into the original definition.
                # The transformed density times dy is
                # exp(-(q/sigma)^2-t^2)/sqrt(pi) dt.
                # Integrating on t >= 0 uses the exact parity checked above.
                def defining_integral():
                    return (
                        2
                        * mp.exp(-(qv / s) ** 2)
                        / (mp.pi * mp.sqrt(mp.pi))
                        * mp.quad(
                            lambda t: mp.exp(-t * t)
                            * mp.cos(2 * pv * s * t),
                            [0, 1, 3, mp.inf],
                        )
                    )

                numerical_w = defining_integral()
                claimed_w = (
                    mp.exp(-(qv / s) ** 2 - (s * pv) ** 2) / mp.pi
                )
                error = abs(numerical_w - claimed_w)
                max_error = max(max_error, error)
                count += 1

                if error >= mp.mpf("1e-6"):
                    # Recompute at higher precision before considering a witness.
                    with mp.workdps(75):
                        numerical_w_high = defining_integral()
                        claimed_w_high = (
                            mp.exp(-(qv / s) ** 2 - (s * pv) ** 2) / mp.pi
                        )
                        high_error = abs(numerical_w_high - claimed_w_high)
                        stable = abs(numerical_w_high - numerical_w) < mp.mpf("1e-20")

                        if (
                            high_error >= mp.mpf("1e-6")
                            and stable
                            and not symbolic_formula_verified
                        ):
                            print("Explicit candidate satisfies sigma > 0 exactly.")
                            print("State: the normalized centered pure Gaussian stated.")
                            print(f"sigma = {s_exact}, q = {q_exact}, p = {p_exact}")
                            print("W from definition =", mp.nstr(numerical_w_high, 60))
                            print("Claimed W =", mp.nstr(claimed_w_high, 60))
                            print("Violation margin =", mp.nstr(high_error, 30))
                            print("VERDICT: COUNTEREXAMPLE_VERIFIED")
                            return

                    raise RuntimeError(
                        "Quadrature discrepancy could not be certified as a counterexample."
                    )

    print("Exact state checks: normalized, centered, and pure.")
    print(
        "Exact symbolic Wigner formula for all sigma > 0 and real q,p:",
        symbolic_formula_verified,
    )
    print("Exact total Wigner integral:", w_mass)
    print("Exact normalization conclusion verified:", symbolic_mass_verified)
    print(f"Independent 40-digit quadrature checks: {count} rational parameter triples.")
    print("Largest quadrature discrepancy:", mp.nstr(max_error, 8))
    print("No counterexample to either stated conclusion was found.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
