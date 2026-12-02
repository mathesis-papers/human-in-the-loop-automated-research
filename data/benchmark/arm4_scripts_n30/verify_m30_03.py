#!/usr/bin/env python3
"""Test only the stated proposition using exact matrix arithmetic."""

from itertools import product
from time import monotonic


def matmul(a, b, n, modulus=None):
    result = tuple(
        sum(a[i * n + k] * b[k * n + j] for k in range(n))
        for i in range(n)
        for j in range(n)
    )
    if modulus is not None:
        result = tuple(x % modulus for x in result)
    return result


def rows(a, n):
    return [list(a[i * n:(i + 1) * n]) for i in range(n)]


def main():
    start = monotonic()
    # Integer matrices are also matrices over Q, so they satisfy the
    # proposition's field setting. The modular cases use prime fields.
    cases = [
        ("Q, integer entries -3..3", 1, range(-3, 4), None),
        ("Q, integer entries -2..2", 2, range(-2, 3), None),
        ("Q, entries 0 or 1", 3, range(2), None),
        ("F_2", 2, range(2), 2),
        ("F_3", 2, range(3), 3),
        ("F_5", 2, range(5), 5),
    ]

    total_matrices = 0
    total_hypothesis_pairs = 0
    summaries = []

    for label, n, entries, modulus in cases:
        idempotents = []
        matrix_count = 0

        for a in product(entries, repeat=n * n):
            matrix_count += 1
            if matmul(a, a, n, modulus) == a:
                idempotents.append(a)

        checked_pairs = 0
        for p in idempotents:
            for q in idempotents:
                pq = matmul(p, q, n, modulus)
                qp = matmul(q, p, n, modulus)
                if pq != qp:
                    continue

                # Explicitly reverify EVERY hypothesis for each candidate.
                p_squared = matmul(p, p, n, modulus)
                q_squared = matmul(q, q, n, modulus)
                hypotheses_hold = (
                    len(p) == n * n
                    and len(q) == n * n
                    and p_squared == p
                    and q_squared == q
                    and pq == qp
                )
                if not hypotheses_hold:
                    raise RuntimeError("Candidate failed hypothesis verification")

                checked_pairs += 1
                pq_squared = matmul(pq, pq, n, modulus)

                # Test ONLY the conclusion of the stated proposition.
                if pq_squared != pq:
                    print("Exact counterexample to the stated proposition")
                    print("Domain:", label)
                    print("n =", n)
                    print("P =", rows(p, n))
                    print("Q =", rows(q, n))
                    print("P^2 =", rows(p_squared, n))
                    print("Q^2 =", rows(q_squared, n))
                    print("PQ =", rows(pq, n))
                    print("QP =", rows(qp, n))
                    print("(PQ)^2 =", rows(pq_squared, n))
                    print("All hypotheses verified exactly.")
                    print("The conclusion fails exactly.")
                    print("VERDICT: COUNTEREXAMPLE_VERIFIED")
                    return

        total_matrices += matrix_count
        total_hypothesis_pairs += checked_pairs
        summaries.append(
            f"{label}, n={n}: exhaustively enumerated {matrix_count} matrices; "
            f"found {len(idempotents)} idempotents; checked "
            f"{checked_pairs} ordered commuting idempotent pairs."
        )

    for summary in summaries:
        print(summary)
    print(
        f"Total: {total_matrices} matrices and "
        f"{total_hypothesis_pairs} pairs satisfying every hypothesis."
    )
    print("All computations used exact integer or prime-field arithmetic.")
    print("No counterexample found in these exhaustive finite searches.")
    print(f"Elapsed time: {monotonic() - start:.3f} seconds.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
