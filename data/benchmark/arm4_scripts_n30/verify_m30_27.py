#!/usr/bin/env python3
"""
Search for a counterexample to the stated proposition itself.

All mathematical checks use exact integer arithmetic. The search visits
products of distinct odd primes in increasing order, and enumerates cyclic
subgroups by their generators. It tests the actual sums of least positive
residues of H and its cosets.

The search has a conservative time budget and reports its actual coverage.
"""
import math
import time


TIME_BUDGET_SECONDS = 10.0
MAX_MODULUS = 20000


def primes_up_to(n):
    sieve = bytearray(b"\x01") * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for d in range(2, math.isqrt(n) + 1):
        if sieve[d]:
            start = d * d
            sieve[start:n + 1:d] = b"\x00" * (
                (n - start) // d + 1
            )
    return [d for d in range(3, n + 1, 2) if sieve[d]]


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    return all(n % d != 0 for d in range(3, math.isqrt(n) + 1, 2))


def independently_verify(p, q, a, c):
    """Reconstruct the witness and verify every hypothesis exactly."""
    assert is_prime(p) and is_prime(q)
    assert p != q and p % 2 == 1 and q % 2 == 1
    m = p * q
    assert math.gcd(a, m) == 1
    assert math.gcd(c, m) == 1

    # Independently reconstruct <a>, including an explicit cycle check.
    powers = []
    encountered = set()
    x = 1
    while x not in encountered:
        encountered.add(x)
        powers.append(x)
        x = (x * a) % m
    assert x == 1

    H = set(powers)
    k = len(H)
    assert k > 0 and k % 2 == 0
    assert len(powers) == k
    assert all(1 <= h < m and math.gcd(h, m) == 1 for h in H)
    assert pow(a, k, m) == 1

    # Establish that k is the exact order, without a floating-point test.
    assert all(pow(a, j, m) != 1 for j in range(1, k))
    assert 1 in H
    assert {(a * h) % m for h in H} == H

    target = m * k // 2
    assert 2 * target == m * k
    assert sum(H) == target

    coset = {(c * h) % m for h in H}
    assert len(coset) == k
    assert all(1 <= r < m and math.gcd(r, m) == 1 for r in coset)
    actual = sum(coset)
    assert actual != target

    # The nonzero integer discrepancy is at least 1, hence exceeds 1e-6.
    assert abs(actual - target) >= 1
    return m, k, sorted(H), sorted(coset), target, actual


def main():
    started = time.perf_counter()
    deadline = started + TIME_BUDGET_SECONDS

    primes = primes_up_to(MAX_MODULUS // 3)
    products = []
    for i, p in enumerate(primes):
        if p * p > MAX_MODULUS:
            break
        for q in primes[i + 1:]:
            m = p * q
            if m > MAX_MODULUS:
                break
            products.append((m, p, q))
    products.sort()

    completed_moduli = 0
    subgroups_examined = 0
    centered_subgroups = 0
    cosets_summed = 0
    last_completed_modulus = None
    current_modulus = None

    def expired():
        return time.perf_counter() >= deadline

    for m, p, q in products:
        if expired():
            break
        current_modulus = m
        phi = (p - 1) * (q - 1)
        units = [u for u in range(1, m) if math.gcd(u, m) == 1]

        # A unit is marked once its generated subgroup has been examined.
        # Mark precisely the generators a^j with gcd(j, |<a>|) = 1.
        generator_seen = bytearray(m)
        modulus_complete = True

        for a in units:
            if expired():
                modulus_complete = False
                break
            if generator_seen[a]:
                continue

            H = [1]
            x = a % m
            while x != 1:
                H.append(x)
                x = (x * a) % m

            k = len(H)
            for j, h in enumerate(H):
                if math.gcd(j, k) == 1:
                    generator_seen[h] = 1

            subgroups_examined += 1
            if k % 2:
                continue

            target = m * k // 2
            if sum(H) != target:
                continue
            centered_subgroups += 1

            # Exact mathematical reductions:
            # If -1 belongs to H, every coset pairs r with m-r.
            # If H has index at most 2, the total unit sum forces every
            # remaining coset to be centered once H is centered.
            if m - 1 in H or phi <= 2 * k:
                continue

            # Enumerate distinct cosets by marking all their elements.
            coset_seen = bytearray(m)
            for h in H:
                coset_seen[h] = 1

            for c in units:
                if expired():
                    modulus_complete = False
                    break
                if coset_seen[c]:
                    continue

                coset = [(c * h) % m for h in H]
                for r in coset:
                    coset_seen[r] = 1
                cosets_summed += 1

                if sum(coset) != target:
                    result = independently_verify(p, q, a, c)
                    vm, vk, vH, vcoset, expected, actual = result
                    print("Explicit counterexample to the stated proposition:")
                    print(f"p = {p}, q = {q}, m = p*q = {vm}")
                    print(f"a = {a}, gcd(a,m) = {math.gcd(a, vm)}")
                    print(f"H = <a> = {vH}")
                    print(f"k = |H| = {vk} (even)")
                    print(f"S_m(H) = {sum(vH)} = m*k/2 = {expected}")
                    print(f"c = {c}, gcd(c,m) = {math.gcd(c, vm)}")
                    print(f"cH = {vcoset}")
                    print(f"S_m(cH) = {actual}")
                    print(f"Exact discrepancy S_m(cH) - m*k/2 = {actual - expected}")
                    print("Every stated hypothesis was independently verified "
                          "using exact integer arithmetic.")
                    print("VERDICT: COUNTEREXAMPLE_VERIFIED")
                    return

            if not modulus_complete:
                break

        if not modulus_complete:
            break
        completed_moduli += 1
        last_completed_modulus = m
    else:
        current_modulus = None

    print("No counterexample found in the systematic search performed.")
    print(f"Search bound: pq <= {MAX_MODULUS}; "
          f"time budget: {TIME_BUDGET_SECONDS:g} seconds.")
    print(f"Fully examined prime-product moduli: {completed_moduli}")
    print(f"Largest fully examined modulus: {last_completed_modulus}")
    if current_modulus is not None and current_modulus != last_completed_modulus:
        print(f"Additional partially examined modulus: {current_modulus}")
    print(f"Distinct cyclic subgroups examined: {subgroups_examined}")
    print(f"Centered even-order subgroups found: {centered_subgroups}")
    print(f"Additional distinct cosets explicitly summed: {cosets_summed}")
    print("All residue sums and hypothesis checks used exact integers.")
    print("Cosets of subgroups containing -1, and centered subgroups of "
          "index at most 2, were covered by exact pairing/total-sum identities.")
    print("This finite search does not establish the proposition universally.")
    print("VERDICT: CONSISTENT_NO_COUNTEREXAMPLE")


if __name__ == "__main__":
    main()
