#!/usr/bin/env python3
"""Test the stated normalization proposition using the explicit witness sigma = 1."""

import sympy as sp


def main():
    q, p, x, xp, y = sp.symbols("q p x xp y", real=True)
    sigma = sp.Integer(1)
    hbar = sp.Integer(1)

    def require(condition, description):
        if not bool(condition):
            raise ArithmeticError("Exact verification failed: " + description)

    def psi(t):
        return (sp.pi * sigma**2) ** (-sp.Rational(1, 4)) * sp.exp(
            -t**2 / (2 * sigma**2)
        )

    def rho(a, b):
        return psi(a) * sp.conjugate(psi(b))

    # Verify every stated hypothesis exactly:
    # hbar = 1, sigma > 0, and the specified pure Gaussian wave function
    # and its rank-one density kernel.
    require(hbar == 1, "hbar = 1")
    require(sigma > 0, "sigma > 0")
    require(
        sp.simplify(
            psi(x) - sp.pi ** (-sp.Rational(1, 4)) * sp.exp(-x**2 / 2)
        ) == 0,
        "the wave function has precisely the prescribed form",
    )
    require(
        sp.simplify(rho(x, xp) - psi(x) * sp.conjugate(psi(xp))) == 0,
        "rho(x,x') = psi(x) conjugate(psi(x'))",
    )

    norm = sp.integrate(
        sp.simplify(sp.conjugate(psi(x)) * psi(x)),
        (x, -sp.oo, sp.oo),
    )
    require(sp.simplify(norm - 1) == 0, "the pure state is normalized")

    # Evaluate the defining integral directly, retaining its stated 1/(2*pi)
    # prefactor and exp(-2*i*p*y) Fourier phase.
    defining_integrand = sp.exp(-2 * sp.I * p * y) * rho(q + y, q - y)
    W = sp.simplify(
        sp.integrate(defining_integrand, (y, -sp.oo, sp.oo))
        / (2 * sp.pi)
    )
    expected_W = sp.exp(-q**2 - p**2) / (2 * sp.pi)
    require(
        sp.simplify(W - expected_W) == 0,
        "exact evaluation of the Wigner function as defined",
    )

    # The evaluated W is nonnegative and integrable, so this iterated
    # integral also equals the double integral in the proposition.
    require(
        bool(sp.ask(sp.Q.positive(expected_W))),
        "W is positive for all real q and p",
    )
    total = sp.simplify(
        sp.integrate(
            sp.integrate(W, (q, -sp.oo, sp.oo)),
            (p, -sp.oo, sp.oo),
        )
    )
    require(total == sp.Rational(1, 2), "the exact double integral is 1/2")
    require(total != 1, "the stated unit-normalization conclusion fails")

    print("Explicit witness: hbar = 1, sigma = 1.")
    print("psi(x) = pi^(-1/4) * exp(-x^2/2).")
    print("rho(x,x') = pi^(-1/2) * exp(-(x^2 + x'^2)/2).")
    print("All stated hypotheses verified exactly.")
    print("Integral |psi(x)|^2 dx =", norm)
    print("W(q,p) =", W)
    print("Exact integral of W over R^2 =", total)
    print("Exact discrepancy from the asserted value 1 =", sp.Abs(total - 1))
    print("VERDICT: COUNTEREXAMPLE_VERIFIED")


if __name__ == "__main__":
    main()
