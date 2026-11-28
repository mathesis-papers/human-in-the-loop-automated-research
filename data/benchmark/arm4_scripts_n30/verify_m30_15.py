#!/usr/bin/env python3
"""Exact, systematic tests of the stated reference-state fidelity identity."""

from fractions import Fraction
from itertools import combinations, product
import random


def matrix(rows):
    return tuple(tuple(Fraction(x) for x in row) for row in rows)


def identity(n):
    return matrix([[int(i == j) for j in range(n)] for i in range(n)])


def transpose(a):
    return tuple(zip(*a))


def multiply(a, b):
    bt = transpose(b)
    return tuple(
        tuple(sum((x * y for x, y in zip(row, col)), Fraction(0))
              for col in bt)
        for row in a
    )


def add(a, b):
    return tuple(
        tuple(x + y for x, y in zip(ar, br))
        for ar, br in zip(a, b)
    )


def determinant(a):
    n = len(a)
    if n == 0:
        return Fraction(1)
    work = [list(row) for row in a]
    result = Fraction(1)
    for j in range(n):
        pivot = next((i for i in range(j, n) if work[i][j] != 0), None)
        if pivot is None:
            return Fraction(0)
        if pivot != j:
            work[j], work[pivot] = work[pivot], work[j]
            result = -result
        value = work[j][j]
        result *= value
        for i in range(j + 1, n):
            ratio = work[i][j] / value
            for k in range(j + 1, n):
                work[i][k] -= ratio * work[j][k]
            work[i][j] = Fraction(0)
    return result


def inverse(a):
    n = len(a)
    unit = identity(n)
    work = [list(a[i]) + list(unit[i]) for i in range(n)]
    for j in range(n):
        pivot = next(i for i in range(j, n) if work[i][j] != 0)
        work[j], work[pivot] = work[pivot], work[j]
        value = work[j][j]
        work[j] = [x / value for x in work[j]]
        for i in range(n):
            if i != j:
                ratio = work[i][j]
                work[i] = [x - ratio * y
                           for x, y in zip(work[i], work[j])]
    return tuple(tuple(row[n:]) for row in work)


def principal_submatrix(a, indices):
    return tuple(tuple(a[i][j] for j in indices) for i in indices)


def is_psd(a):
    # For a real symmetric matrix, nonnegative principal minors of
    # every order are equivalent to positive semidefiniteness.
    if a != transpose(a):
        return False
    n = len(a)
    return all(
        determinant(principal_submatrix(a, indices)) >= 0
        for size in range(1, n + 1)
        for indices in combinations(range(n), size)
    )


def is_pd(a):
    # Sylvester's criterion, evaluated using exact rational arithmetic.
    return a == transpose(a) and all(
        determinant(principal_submatrix(a, tuple(range(k)))) > 0
        for k in range(1, len(a) + 1)
    )


def trace(a):
    return sum((a[i][i] for i in range(len(a))), Fraction(0))


def format_matrix(a):
    return "[" + ", ".join(
        "[" + ", ".join(str(x) for x in row) + "]" for row in a
    ) + "]"


def require(condition, message):
    if not condition:
        raise ArithmeticError(message)


checked = 0
singular_q = 0
noncommuting = 0


def test_case(t, s):
    """
    Choose R = T^2 and Q = T^{-1} S^2 T^{-1}, with T > 0 and S >= 0.
    This provides exact principal square roots, independently certified
    below by positivity and the defining square equations.
    """
    global checked, singular_q, noncommuting

    require(is_pd(t), "Reference square-root parameter is not PD")
    require(is_psd(s), "Sandwich square-root parameter is not PSD")

    n = len(t)
    unit = identity(n)
    tinv = inverse(t)
    r = multiply(t, t)
    p = r
    q = multiply(multiply(tinv, multiply(s, s)), tinv)
    rinv = inverse(r)

    # Verify EVERY hypothesis of the proposition exactly.
    require(is_pd(r), "R is not positive definite")
    require(is_psd(p), "P is not positive semidefinite")
    require(is_psd(q), "Q is not positive semidefinite")
    require(p == r, "P does not equal R")

    # Certify all square roots used in the actual stated expressions.
    # A PSD square root is the unique principal square root.
    require(is_pd(t) and multiply(t, t) == r,
            "T is not the principal square root of R")

    p_sandwich = multiply(multiply(t, p), t)
    q_sandwich = multiply(multiply(t, q), t)

    p_root = r
    q_root = s
    require(is_psd(p_root) and multiply(p_root, p_root) == p_sandwich,
            "Invalid principal square root of R^(1/2) P R^(1/2)")
    require(is_psd(q_root) and multiply(q_root, q_root) == q_sandwich,
            "Invalid principal square root of R^(1/2) Q R^(1/2)")
    require(multiply(r, rinv) == unit and multiply(rinv, r) == unit,
            "Invalid inverse of R")

    # Test only the proposition's stated conclusion.
    generalized_fidelity = trace(multiply(multiply(p_root, rinv), q_root))
    uhlmann_root_fidelity = trace(q_root)

    checked += 1
    singular_q += int(determinant(q) == 0)
    noncommuting += int(multiply(r, q) != multiply(q, r))

    if generalized_fidelity != uhlmann_root_fidelity:
        print("All hypotheses and principal square roots verified exactly.")
        print("n =", n)
        print("R =", format_matrix(r))
        print("P =", format_matrix(p))
        print("Q =", format_matrix(q))
        print("sqrt(R) =", format_matrix(t))
        print("sqrt(sqrt(R) P sqrt(R)) =", format_matrix(p_root))
        print("sqrt(sqrt(R) Q sqrt(R)) =", format_matrix(q_root))
        print("F_R(R,Q) =", generalized_fidelity)
        print("F^U(R,Q) =", uhlmann_root_fidelity)
        print("Exact difference =", generalized_fidelity - uhlmann_root_fidelity)
        print("VERDICT: COUNTEREXAMPLE_VERIFIED")
        raise SystemExit(0)


def main():
    # Exhaustive scalar grid, including zero and fractional parameters.
    for t in (Fraction(1, 3), Fraction(1), Fraction(2), Fraction(5)):
        for s in (Fraction(0), Fraction(1, 7), Fraction(1), Fraction(4)):
            test_case(matrix([[t]]), matrix([[s]]))

    # Exhaust all admissible symmetric integer T and S in these grids.
    references = []
    roots = []
    for a, c, b in product(range(1, 4), range(1, 4), range(-2, 3)):
        t = matrix([[a, b], [b, c]])
        if is_pd(t):
            references.append(t)

    for a, c, b in product(range(4), range(4), range(-3, 4)):
        s = matrix([[a, b], [b, c]])
        if is_psd(s):
            roots.append(s)

    for t in references:
        for s in roots:
            test_case(t, s)

    # Deterministic higher-dimensional rational cases, including
    # zero, rank-deficient, full-rank, and noncommuting Q.
    rng = random.Random(3015)
    for n in (3, 4):
        for index in range(24):
            a = matrix([
                [Fraction(rng.randint(-3, 3), rng.randint(1, 3))
                 for _ in range(n)]
                for _ in range(n)
            ])
            t = add(multiply(a, transpose(a)), identity(n))
            rank_bound = index % (n + 1)
            b = matrix([
                [Fraction(rng.randint(-3, 3), rng.randint(1, 3))
                 if j < rank_bound else Fraction(0)
                 for j in range(n)]
                for _ in range(n)
            ])
            s = multiply(b, transpose(b))
            test_case(t, s)

    print("Checked", checked, "cases using exact rational arithmetic.")
    print("Dimensions tested: 1, 2, 3, 4.")
    print("Exhausted the specified admissible 2x2 integer parameter grids.")
    print("Cases with singular Q:", singular_q)
    print("Cases with RQ != QR:", noncommuting)
    print("Every case passed all hypothesis and principal-root checks.")
    print("Every tested fidelity difference was exactly zero.")
    print("Finite systematic tests do not constitute a universal proof.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
