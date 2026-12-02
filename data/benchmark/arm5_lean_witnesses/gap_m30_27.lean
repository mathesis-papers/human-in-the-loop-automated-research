def PrimeFinite (n : Nat) : Prop :=
  2 ≤ n ∧ ∀ d : Fin (n + 1),
    2 ≤ d.val → n % d.val = 0 → d.val = n

def UnitMod (m x : Nat) : Prop :=
  ∃ y : Fin m, (x * y.val) % m = 1

def orbitSum (m a c k : Nat) : Nat :=
  ((List.range k).map (fun i => (c * a ^ i) % m)).foldl
    (fun s x => s + x) 0

-- The powers indexed by Fin k enumerate H. The conditions below
-- verify units, distinctness, closure, and the exact order of a.
theorem step_gap_refuted :
    ∃ p q m a c k : Nat,
      PrimeFinite p ∧
      PrimeFinite q ∧
      p ≠ q ∧
      p % 2 = 1 ∧
      q % 2 = 1 ∧
      m = p * q ∧
      a < m ∧
      c < m ∧
      UnitMod m a ∧
      UnitMod m c ∧
      0 < k ∧
      k % 2 = 0 ∧
      a ^ k % m = 1 ∧
      (∀ i : Fin k, 0 < i.val → a ^ i.val % m ≠ 1) ∧
      (∀ i : Fin k, UnitMod m (a ^ i.val % m)) ∧
      (∀ i j : Fin k,
        a ^ i.val % m = a ^ j.val % m → i = j) ∧
      (∀ i j : Fin k, ∃ t : Fin k,
        ((a ^ i.val % m) * (a ^ j.val % m)) % m =
          a ^ t.val % m) ∧
      orbitSum m a 1 k = m * k / 2 ∧
      orbitSum m a c k = 35 ∧
      orbitSum m a c k ≠ m * k / 2 := by
  refine ⟨5, 7, 35, 13, 3, 4, ?_⟩
  unfold PrimeFinite UnitMod orbitSum
  decide

#print axioms step_gap_refuted
