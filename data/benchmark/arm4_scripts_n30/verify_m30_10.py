#!/usr/bin/env python3
"""Systematically test the stated proposition using exact integer arithmetic."""

from math import comb


def main():
    limit = 10000

    # At the start of iteration n:
    #   central = binomial(2(n-1), n-1)
    #   partial_sum = sum(binomial(2j, j) for j in range(1, n))
    central = 1
    partial_sum = 0
    checked = 0

    for n in range(1, limit + 1):
        # Verify every stated hypothesis exactly.
        assert isinstance(n, int) and n >= 1
        a_n = 1 + partial_sum
        assert isinstance(a_n, int)

        # Test ONLY the proposition's conclusion.
        if a_n % 2 == 0:
            # Independently reconstruct the defining sum before reporting.
            terms = [comb(2 * j, j) for j in range(1, n)]
            exact_a_n = 1 + sum(terms)
            assert n >= 1
            assert exact_a_n == a_n
            assert exact_a_n % 2 == 0

            print(f"Witness: n = {n}")
            # Hexadecimal avoids Python's decimal integer-string size limit.
            print(f"a_n (exact hexadecimal integer) = {hex(exact_a_n)}")
            print(f"a_n modulo 2 = {exact_a_n % 2}")
            print("The defining sum was independently verified with math.comb.")
            print("VERDICT: COUNTEREXAMPLE_VERIFIED")
            return

        checked += 1

        if n < limit:
            # Exact central-binomial recurrence:
            # C(2n,n) = C(2n-2,n-1) * 2(2n-1)/n.
            numerator = central * 2 * (2 * n - 1)
            central, remainder = divmod(numerator, n)
            assert remainder == 0

            # Independently check the recurrence at a systematic set of indices.
            if n <= 128 or n % 1000 == 0:
                assert central == comb(2 * n, n)

            partial_sum += central

    print(f"Checked every integer n from 1 through {checked}.")
    print("All defining sums were computed with exact integer arithmetic.")
    print("Every tested a_n was odd; no counterexample was found.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
