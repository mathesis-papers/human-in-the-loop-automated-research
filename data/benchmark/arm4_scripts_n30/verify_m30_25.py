#!/usr/bin/env python3
"""
Test the stated entropy-maximization proposition itself.

For every 1 <= L <= 14, exhaustively enumerate every input x of length
L+1 and every deletion position, constructing the exact posterior for
every output y of length L.

If m_x is the deletion multiplicity and D = sum_x m_x, then
    H(X | Y=y) = log2(D) - log2(product_x m_x**m_x) / D.
All outputs at a fixed L have the same D, so entropy comparisons reduce
to exact integer comparisons, with no floating-point uncertainty.
"""

import math
from collections import Counter
from fractions import Fraction

MAX_L = 14


def bits(value, length):
    return format(value, "0{}b".format(length))


def alternating_value(length, first_bit):
    value = 0
    for position in range(length):
        value = (value << 1) | (first_bit ^ (position & 1))
    return value


def entropy_product(multiplicities):
    """Smaller product means larger entropy when normalizers are equal."""
    product = 1
    for multiplicity in multiplicities.values():
        product *= multiplicity ** multiplicity
    return product


def exact_posterior_from_strings(y):
    """
    Independently construct all possible parents and verify each parent's
    multiplicity by explicitly deleting every possible position.
    """
    parents = set()
    for position in range(len(y) + 1):
        for bit in "01":
            parents.add(y[:position] + bit + y[position:])

    multiplicities = {}
    for x in parents:
        count = sum(
            x[:position] + x[position + 1:] == y
            for position in range(len(x))
        )
        if count <= 0:
            raise AssertionError("A generated parent cannot produce y.")
        multiplicities[x] = count

    L = len(y)
    joint_atom = Fraction(1, (2 ** (L + 1)) * (L + 1))
    probability_y = sum(
        (count * joint_atom for count in multiplicities.values()),
        Fraction(0),
    )
    posterior = {
        x: count * joint_atom / probability_y
        for x, count in multiplicities.items()
    }

    assert probability_y == Fraction(1, 2 ** L)
    assert sum(posterior.values(), Fraction(0)) == 1
    assert all(
        posterior[x] == Fraction(count, 2 * (L + 1))
        for x, count in multiplicities.items()
    )
    return multiplicities, posterior


def display_entropy(multiplicities):
    total = sum(multiplicities.values())
    return math.log2(total) - sum(
        count * math.log2(count)
        for count in multiplicities.values()
    ) / total


def report_verified_counterexample(L, candidate, reference, reason):
    """
    Recheck the candidate using strings and exact probabilities before
    reporting a counterexample. Floating-point entropy is display only.
    """
    assert isinstance(L, int) and L >= 1
    y = bits(candidate, L)
    y_star = bits(reference, L)
    assert len(y) == L and set(y) <= {"0", "1"}
    assert len(y_star) == L and set(y_star) <= {"0", "1"}
    assert all(y_star[i] != y_star[i + 1] for i in range(L - 1))

    candidate_counts, posterior = exact_posterior_from_strings(y)
    reference_counts, _ = exact_posterior_from_strings(y_star)
    assert sum(candidate_counts.values()) == sum(reference_counts.values())

    candidate_product = entropy_product(candidate_counts)
    reference_product = entropy_product(reference_counts)
    candidate_is_alternating = all(
        y[i] != y[i + 1] for i in range(L - 1)
    )

    if candidate_is_alternating:
        # Two proposed maximizers with unequal entropies contradict the claim.
        assert candidate_product < reference_product
    else:
        # A non-alternating word tying or beating an alternating word
        # contradicts the claim that exactly the alternating words maximize.
        assert candidate_product <= reference_product

    print("Explicit counterexample to the stated proposition")
    print("L =", L)
    print("candidate y =", y)
    print("alternating comparison word =", y_star)
    print("Failure:", reason)
    print("X is uniform on all", 2 ** (L + 1), "binary inputs.")
    print("Each deletion position has exact probability", Fraction(1, L + 1))
    print("Exact candidate posterior:")
    for x in sorted(posterior):
        print("  x =", x, "multiplicity =", candidate_counts[x],
              "P(X=x | Y=y) =", posterior[x])
    print("Candidate entropy product =", candidate_product)
    print("Comparison entropy product =", reference_product)
    print("Candidate entropy (bits, display only) =",
          display_entropy(candidate_counts))
    print("Comparison entropy (bits, display only) =",
          display_entropy(reference_counts))
    print("All hypothesis and entropy-order checks used exact arithmetic.")
    print("VERDICT: COUNTEREXAMPLE_VERIFIED")


def main():
    outputs_checked = 0
    deletion_events_checked = 0

    for L in range(1, MAX_L + 1):
        # table[y][x] counts the deletion positions taking x to y.
        table = [{} for _ in range(1 << L)]

        # Position p counts from the least significant bit. Every position
        # is visited once, which implements uniform deletion exactly.
        for x in range(1 << (L + 1)):
            for p in range(L + 1):
                low_mask = (1 << p) - 1
                y = ((x >> (p + 1)) << p) | (x & low_mask)
                counts = table[y]
                counts[x] = counts.get(x, 0) + 1
                deletion_events_checked += 1

        expected_total = 2 * (L + 1)
        prior_atom = Fraction(1, (1 << (L + 1)) * (L + 1))

        a0 = alternating_value(L, 0)
        a1 = alternating_value(L, 1)
        alternating_words = {a0, a1}
        reference_product = entropy_product(table[a0])
        other_product = entropy_product(table[a1])

        if reference_product != other_product:
            better, worse = (
                (a0, a1) if reference_product < other_product else (a1, a0)
            )
            report_verified_counterexample(
                L, better, worse,
                "The two asserted alternating maximizers have unequal entropy."
            )
            return

        for y, counts in enumerate(table):
            # These checks verify the exact conditional distribution under
            # the stipulated uniform-input, uniform-deletion experiment.
            assert counts
            assert all(
                isinstance(m, int) and 1 <= m <= L + 1
                for m in counts.values()
            )
            total = sum(counts.values())
            assert total == expected_total
            assert total * prior_atom == Fraction(1, 1 << L)

            product = entropy_product(counts)
            outputs_checked += 1

            if y not in alternating_words and product <= reference_product:
                report_verified_counterexample(
                    L, y, a0,
                    "A non-alternating output has entropy at least as large "
                    "as an alternating output."
                )
                return

    print(
        "Exhaustively checked every binary output for every L from 1 through "
        "{} ({} outputs).".format(MAX_L, outputs_checked)
    )
    print(
        "Constructed exact posteriors from {} input/deletion-position events."
        .format(deletion_events_checked)
    )
    print(
        "At every tested length, the two alternating words have equal entropy, "
        "and every non-alternating word has strictly smaller entropy."
    )
    print(
        "All comparisons used exact integer entropy products; this finite "
        "search does not establish the proposition for untested lengths."
    )
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
