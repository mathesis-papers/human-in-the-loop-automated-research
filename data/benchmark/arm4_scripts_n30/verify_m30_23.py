#!/usr/bin/env python3
"""
Test only the stated single-deletion maximization proposition.

Every subsequence count is computed exactly by constructing the set of
strings obtained by deleting one position. No claims from the proof about
other deletion counts or run counts are assumed or tested.
"""

from itertools import product
import random


def single_deletion_subsequences(word):
    return {word[:i] + word[i + 1:] for i in range(len(word))}


def alternating_words(length):
    return (
        "".join(str(i % 2) for i in range(length)),
        "".join(str(1 - i % 2) for i in range(length)),
    )


def verify_hypotheses(word, length):
    # Exact checks of every stated hypothesis.
    return (
        type(length) is int
        and length >= 1
        and isinstance(word, str)
        and len(word) == length
        and all(bit in ("0", "1") for bit in word)
    )


def report_counterexample(word, alternating_word, length):
    """
    Independently verify a failure of the conclusion.

    Either a word beats a claimed alternating maximizer, or a
    nonalternating word ties one. A tie already contradicts the proposition:
    either that alternating word is maximal and uniqueness fails, or it is
    not maximal and the claimed maximization fails.
    """
    assert verify_hypotheses(word, length)
    assert verify_hypotheses(alternating_word, length)
    alternatives = alternating_words(length)
    assert alternating_word in alternatives

    word_subsequences = single_deletion_subsequences(word)
    alt_subsequences = single_deletion_subsequences(alternating_word)
    word_count = len(word_subsequences)
    alt_count = len(alt_subsequences)

    beats_alternating = word_count > alt_count
    nonalternating_tie = (
        word not in alternatives and word_count == alt_count
    )
    assert beats_alternating or nonalternating_tie

    print("Explicit counterexample verified using exact string/set arithmetic.")
    print("L =", length)
    print("y =", repr(word))
    print("N_1(y) =", word_count)
    print("Compared alternating word =", repr(alternating_word))
    print("Its N_1 =", alt_count)
    print("y is nonalternating =", word not in alternatives)
    print("Distinct single-deletion subsequences of y =",
          sorted(word_subsequences))
    print("Distinct single-deletion subsequences of alternating word =",
          sorted(alt_subsequences))
    print("Failure =", "strictly beats a claimed maximizer"
          if beats_alternating else "nonalternating tie")
    print("VERDICT: COUNTEREXAMPLE_VERIFIED")


def main():
    checked = 0

    # Exhaustively test all 8,190 binary words of lengths 1 through 12.
    # Compare the complete set of actual maximizers with the claimed set.
    for length in range(1, 13):
        alternatives = alternating_words(length)
        expected = set(alternatives)
        maximum = -1
        maximizers = set()

        for bits in product("01", repeat=length):
            word = "".join(bits)
            assert verify_hypotheses(word, length)
            count = len(single_deletion_subsequences(word))
            checked += 1

            if count > maximum:
                maximum = count
                maximizers = {word}
            elif count == maximum:
                maximizers.add(word)

        if maximizers != expected:
            # Extract a direct, independently checkable witness.
            for word in sorted(maximizers):
                for alt in alternatives:
                    count = len(single_deletion_subsequences(word))
                    alt_count = len(single_deletion_subsequences(alt))
                    if count > alt_count or (
                        word not in expected and count == alt_count
                    ):
                        report_counterexample(word, alt, length)
                        return
            raise AssertionError("Unexpected maximizer discrepancy")

    # Additional deterministic systematic tests at larger lengths:
    # constants, all words with at most one transition, periodic patterns
    # of periods up to four, and every single-bit change of either
    # alternating word. Include reproducible pseudorandom samples.
    rng = random.Random(3023)

    for length in (13, 16, 24, 32, 64, 128):
        alternatives = alternating_words(length)
        candidates = set(alternatives)

        for first in ("0", "1"):
            second = "1" if first == "0" else "0"
            for split in range(length + 1):
                candidates.add(first * split + second * (length - split))

        for period in range(1, 5):
            for bits in product("01", repeat=period):
                pattern = "".join(bits)
                candidates.add(
                    (pattern * ((length + period - 1) // period))[:length]
                )

        for alt in alternatives:
            for position in range(length):
                flipped = "1" if alt[position] == "0" else "0"
                candidates.add(
                    alt[:position] + flipped + alt[position + 1:]
                )

        for _ in range(100):
            candidates.add(
                "".join(str(rng.randrange(2)) for _ in range(length))
            )

        alt_counts = {
            alt: len(single_deletion_subsequences(alt))
            for alt in alternatives
        }

        for word in sorted(candidates):
            assert verify_hypotheses(word, length)
            count = len(single_deletion_subsequences(word))
            checked += 1

            for alt, alt_count in alt_counts.items():
                if count > alt_count or (
                    word not in alternatives and count == alt_count
                ):
                    report_counterexample(word, alt, length)
                    return

    print("All counts and hypothesis checks used exact arithmetic and sets.")
    print("Exhaustively checked every binary word for 1 <= L <= 12,")
    print("including the empty subsequence at L = 1.")
    print("Also checked structured and reproducible sampled words at")
    print("L = 13, 16, 24, 32, 64, 128.")
    print("Total word instances checked:", checked)
    print("No failure of the stated maximization/uniqueness conclusion found.")
    print("Finite testing does not establish the universal proposition.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
