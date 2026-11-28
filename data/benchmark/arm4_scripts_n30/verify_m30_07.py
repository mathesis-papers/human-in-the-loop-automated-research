#!/usr/bin/env python3
"""
Test the stated uniqueness-of-maximizers proposition.

For each tested L, exhaustively enumerate every binary word of length L
and compute its distinct length-(L-2) subsequences by deleting every pair
of positions. All checks use exact integers, strings, and finite sets.

A nonalternating word attaining the global maximum disproves the stated
exclusivity, even if its count only ties that of an alternating word.
"""

from itertools import combinations, product


def subsequences_after_two_deletions(word):
    """Return exactly the distinct subsequences of length len(word)-2."""
    length = len(word)
    return {
        "".join(word[k] for k in range(length) if k != i and k != j)
        for i, j in combinations(range(length), 2)
    }


def is_subsequence(short_word, long_word):
    """Independent exact check of the subsequence relation."""
    next_index = 0
    for symbol in long_word:
        if next_index < len(short_word) and short_word[next_index] == symbol:
            next_index += 1
    return next_index == len(short_word)


def independently_count_subsequences(word):
    """Enumerate every possible target word and test subsequence membership."""
    return {
        "".join(symbols)
        for symbols in product("01", repeat=len(word) - 2)
        if is_subsequence("".join(symbols), word)
    }


def main():
    tested_words = 0

    # The first length already supplies a witness; the remaining bounds make
    # this a systematic search if no witness appears at the first length.
    for length in range(3, 11):
        words = [
            "".join(symbols)
            for symbols in product("01", repeat=length)
        ]
        subsequences = {
            word: subsequences_after_two_deletions(word)
            for word in words
        }
        counts = {word: len(subsequences[word]) for word in words}
        tested_words += len(words)

        alternating_words = {
            "".join(str((start + k) % 2) for k in range(length))
            for start in (0, 1)
        }
        maximum = max(counts.values())

        for witness in words:
            if witness in alternating_words or counts[witness] != maximum:
                continue

            # Verify every stated hypothesis exactly.
            hypotheses_verified = (
                isinstance(length, int)
                and length >= 3
                and len(witness) == length
                and all(symbol in ("0", "1") for symbol in witness)
            )

            # Independently verify N_2 for EVERY word of this length, so the
            # assertion that the witness is a global maximizer is exhaustive.
            independent_sets = {
                word: independently_count_subsequences(word)
                for word in words
            }
            counts_verified = all(
                subsequences[word] == independent_sets[word]
                for word in words
            )
            global_maximum_verified = all(
                len(independent_sets[word])
                <= len(independent_sets[witness])
                for word in words
            )
            exclusivity_violated = (
                witness not in alternating_words
                and global_maximum_verified
            )

            if (
                hypotheses_verified
                and counts_verified
                and exclusivity_violated
            ):
                print("Explicit counterexample to the stated proposition:")
                print(f"L = {length}")
                print(f"Nonalternating binary word y = {witness}")
                print(
                    "Distinct length-(L-2) subsequences = "
                    f"{sorted(independent_sets[witness])}"
                )
                print(f"N_2(y) = {len(independent_sets[witness])}")
                print(
                    f"Global maximum = {maximum}, verified exhaustively "
                    f"over all {len(words)} binary words of length {length}."
                )
                for alternating in sorted(alternating_words):
                    print(
                        f"Alternating word {alternating}: "
                        f"N_2 = {counts[alternating]}"
                    )
                print(
                    "The nonalternating witness attains the global maximum, "
                    "contradicting the claimed exclusivity."
                )
                print("VERDICT: COUNTEREXAMPLE_VERIFIED")
                return

    print(
        f"Exhaustively checked {tested_words} binary words for "
        "3 <= L <= 10 using exact distinct-subsequence counts; "
        "no nonalternating global maximizer was found."
    )
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
