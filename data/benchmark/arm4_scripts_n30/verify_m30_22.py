#!/usr/bin/env python3
"""
Systematically test the stated proposition using exact integer arithmetic.

A candidate is tested against the conclusion only after verifying every
hypothesis: real square matrices of the same size, symmetry, strict positive
definiteness, and commutation. Positive definiteness is checked exactly by
Sylvester's criterion for symmetric matrices.
"""

from itertools import product
from random import Random


def transpose(a):
    return tuple(zip(*a))


def multiply(a, b):
    n = len(a)
    return tuple(
        tuple(sum(a[i][k] * b[k][j] for k in range(n)) for j in range(n))
        for i in range(n)
    )


def identity(n):
    return tuple(tuple(int(i == j) for j in range(n)) for i in range(n))


def add(a, b):
    return tuple(
        tuple(x + y for x, y in zip(row_a, row_b))
        for row_a, row_b in zip(a, b)
    )


def determinant(a):
    """Exact determinant by fraction-free Bareiss elimination."""
    n = len(a)
    if n == 0:
        return 1
    b = [list(row) for row in a]
    sign = 1
    previous_pivot = 1

    for k in range(n - 1):
        pivot_row = next((i for i in range(k, n) if b[i][k] != 0), None)
        if pivot_row is None:
            return 0
        if pivot_row != k:
            b[k], b[pivot_row] = b[pivot_row], b[k]
            sign = -sign

        pivot = b[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                numerator = pivot * b[i][j] - b[i][k] * b[k][j]
                quotient, remainder = divmod(numerator, previous_pivot)
                if remainder != 0:
                    raise ArithmeticError("Bareiss exact-division invariant failed")
                b[i][j] = quotient
            b[i][k] = 0
        previous_pivot = pivot

    return sign * b[-1][-1]


def leading_minors(a):
    return tuple(
        determinant(tuple(tuple(row[:k]) for row in a[:k]))
        for k in range(1, len(a) + 1)
    )


def is_real_square_integer_matrix(a, n):
    return (
        len(a) == n
        and all(len(row) == n for row in a)
        and all(isinstance(x, int) for row in a for x in row)
    )


counts = {"candidates": 0, "all_hypotheses_verified": 0}


def test_candidate(p, q):
    counts["candidates"] += 1
    n = len(p)

    # Integer entries establish that both matrices are real.
    if n < 1:
        return
    if not is_real_square_integer_matrix(p, n):
        return
    if not is_real_square_integer_matrix(q, n):
        return
    if p != transpose(p) or q != transpose(q):
        return

    p_minors = leading_minors(p)
    q_minors = leading_minors(q)
    if not all(d > 0 for d in p_minors):
        return
    if not all(d > 0 for d in q_minors):
        return

    pq = multiply(p, q)
    qp = multiply(q, p)
    if pq != qp:
        return

    counts["all_hypotheses_verified"] += 1

    symmetric_product = pq == transpose(pq)
    product_minors = leading_minors(pq) if symmetric_product else None
    conclusion_holds = (
        symmetric_product and all(d > 0 for d in product_minors)
    )

    if not conclusion_holds:
        print("Exact counterexample to the stated proposition:")
        print("n =", n)
        print("P =", p)
        print("Q =", q)
        print("Leading principal minors of P =", p_minors)
        print("Leading principal minors of Q =", q_minors)
        print("PQ =", pq)
        print("QP =", qp)
        print("PQ is symmetric:", symmetric_product)
        print("Leading principal minors of PQ =", product_minors)
        print("All stated hypotheses have been verified exactly.")
        print("VERDICT: COUNTEREXAMPLE_VERIFIED")
        raise SystemExit(0)


def main():
    # Exhaust all symmetric 2-by-2 integer matrices with entries in [-4, 4].
    # Pre-filtering to SPD matrices is itself exact.
    spd_2 = []
    for a, b, c in product(range(-4, 5), repeat=3):
        matrix = ((a, b), (b, c))
        if all(d > 0 for d in leading_minors(matrix)):
            spd_2.append(matrix)

    for p in spd_2:
        for q in spd_2:
            test_candidate(p, q)

    # Exhaust positive diagonal pairs with diagonal entries in {1, 2, 3},
    # in each dimension from 1 through 3.
    diagonal_pairs = 0
    for n in range(1, 4):
        diagonals = [
            tuple(
                tuple(values[i] if i == j else 0 for j in range(n))
                for i in range(n)
            )
            for values in product(range(1, 4), repeat=n)
        ]
        for p in diagonals:
            for q in diagonals:
                test_candidate(p, q)
                diagonal_pairs += 1

    # Deterministic structured tests in dimensions 2 through 6.
    # Both matrices are polynomials in the same symmetric integer matrix.
    # Every hypothesis is nevertheless checked independently above.
    rng = Random(3022)
    structured_pairs = 0
    for n in range(2, 7):
        unit = identity(n)
        for trial in range(40):
            r = [[0] * n for _ in range(n)]
            for i in range(n):
                for j in range(i, n):
                    r[i][j] = r[j][i] = rng.randint(-5, 5)
            r = tuple(tuple(row) for row in r)

            shift = (trial % 7) - 3
            shifted_r = tuple(
                tuple(r[i][j] + (shift if i == j else 0) for j in range(n))
                for i in range(n)
            )
            p = add(unit, multiply(r, r))
            q = add(unit, multiply(shifted_r, shifted_r))
            test_candidate(p, q)
            structured_pairs += 1

    print("All matrix operations and positivity checks used exact integers.")
    print(
        "Exhaustive 2-by-2 search: {} SPD matrices with entries in [-4, 4], "
        "{} ordered pairs.".format(len(spd_2), len(spd_2) ** 2)
    )
    print("Exhaustive positive diagonal pairs tested:", diagonal_pairs)
    print("Structured polynomial pairs tested:", structured_pairs)
    print("Total candidate pairs checked:", counts["candidates"])
    print(
        "Pairs satisfying every stated hypothesis:",
        counts["all_hypotheses_verified"],
    )
    print("Every qualifying product was symmetric and strictly positive definite.")
    print("The finite searches do not constitute a proof in all dimensions.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
