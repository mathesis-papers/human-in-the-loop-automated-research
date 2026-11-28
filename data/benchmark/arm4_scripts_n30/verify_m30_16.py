#!/usr/bin/env python3
"""
Test the stated proposition:
Every finite group satisfying x*x = e for every element is abelian.

All checks use exact integer arithmetic. Exhaustively enumerate labeled
multiplication tables of orders 1 through 5 with identity labeled 0 and
x*x = 0, pruning only by necessary Latin-square conditions. Also test
elementary abelian groups of orders 2^k for 0 <= k <= 6.

The search is bounded; the consistent verdict reports that no counterexample
was found in these systematic tests.
"""

from itertools import permutations


def verify_hypotheses(table):
    """Check every stated group hypothesis, without assuming commutativity."""
    n = len(table)

    # A finite group must have a nonempty, closed binary operation.
    if n == 0 or any(len(row) != n for row in table):
        return False
    if any(type(x) != int or not (0 <= x < n)
           for row in table for x in row):
        return False

    # The enumeration and constructions designate 0 as the identity.
    if any(table[0][a] != a or table[a][0] != a for a in range(n)):
        return False

    # Explicitly verify the exponent-two hypothesis for every element.
    if any(table[a][a] != 0 for a in range(n)):
        return False

    # Explicitly verify the existence of two-sided inverses.
    if any(not any(table[a][b] == 0 and table[b][a] == 0
                   for b in range(n))
           for a in range(n)):
        return False

    # Verify associativity for every ordered triple.
    for a in range(n):
        for b in range(n):
            ab = table[a][b]
            for c in range(n):
                if table[ab][c] != table[a][table[b][c]]:
                    return False
    return True


def find_noncommuting_pair(table):
    n = len(table)
    for a in range(n):
        for b in range(n):
            if table[a][b] != table[b][a]:
                return a, b
    return None


def report_if_counterexample(table, source):
    # No witness is accepted unless ALL hypotheses pass independently.
    if not verify_hypotheses(table):
        return False

    pair = find_noncommuting_pair(table)
    if pair is None:
        return False

    a, b = pair
    print("Explicit counterexample verified using exact integer arithmetic.")
    print("Source:", source)
    print("Elements:", list(range(len(table))))
    print("Identity: 0")
    print("Multiplication table (row element times column element):")
    for row in table:
        print(" ".join(map(str, row)))
    print("Closure, identity, inverses, associativity, and x*x = 0 "
          "were checked for every required element or tuple.")
    print("Noncommuting elements: a =", a, ", b =", b)
    print("a*b =", table[a][b], "; b*a =", table[b][a])
    print("VERDICT: COUNTEREXAMPLE_VERIFIED")
    return True


def exponent_two_latin_tables(n):
    """
    Exhaust all Latin tables with identity 0 and diagonal 0.

    Every group of order n satisfying the proposition's hypotheses appears
    after labeling its identity 0: each group row is a permutation, its first
    entry is its row label, and its diagonal entry is 0. No commutativity
    restriction is imposed.
    """
    table = [list(range(n))]
    used_in_column = [{j} for j in range(n)]

    def extend(a):
        if a == n:
            yield tuple(tuple(row) for row in table)
            return

        free_columns = [j for j in range(n) if j != 0 and j != a]
        free_values = [v for v in range(n) if v != 0 and v != a]

        for values in permutations(free_values):
            row = [0] * n
            row[0] = a
            row[a] = 0
            for j, value in zip(free_columns, values):
                row[j] = value

            if any(row[j] in used_in_column[j] for j in range(n)):
                continue

            table.append(row)
            for j in range(n):
                used_in_column[j].add(row[j])

            yield from extend(a + 1)

            for j in range(n):
                used_in_column[j].remove(row[j])
            table.pop()

    yield from extend(1)


def main():
    total_tables = 0
    total_groups = 0

    for n in range(1, 6):
        tables_at_order = 0
        groups_at_order = 0

        for table in exponent_two_latin_tables(n):
            tables_at_order += 1
            if verify_hypotheses(table):
                groups_at_order += 1
                if report_if_counterexample(
                    table, "exhaustive labeled-table search, order {}".format(n)
                ):
                    return

        total_tables += tables_at_order
        total_groups += groups_at_order
        print("Order {}: exhaustively checked {} eligible Latin tables; "
              "{} satisfied every group hypothesis.".format(
                  n, tables_at_order, groups_at_order))

    constructed_groups = 0
    for k in range(7):
        n = 1 << k
        table = tuple(tuple(a ^ b for b in range(n)) for a in range(n))

        # Verify the constructed operation rather than relying on its name.
        if not verify_hypotheses(table):
            raise RuntimeError("Constructed table failed hypothesis validation.")
        constructed_groups += 1

        if report_if_counterexample(
            table, "bitwise-XOR construction, order {}".format(n)
        ):
            return

    print("Exact exhaustive search covered all labeled group tables of orders "
          "1 through 5 satisfying x*x = e, with identity labeled 0.")
    print("Checked {} eligible tables and {} qualifying group tables.".format(
        total_tables, total_groups))
    print("Also verified all hypotheses and commutativity for {} XOR groups "
          "of orders 1, 2, 4, 8, 16, 32, and 64.".format(constructed_groups))
    print("No qualifying group in these bounded systematic tests violated "
          "the stated conclusion.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
