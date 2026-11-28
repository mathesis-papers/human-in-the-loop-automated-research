def binomial : Nat → Nat → Nat
  | _, 0 => 1
  | 0, _ + 1 => 0
  | n + 1, k + 1 => binomial n k + binomial n (k + 1)

theorem step_gap_refuted :
    ∃ j : Nat, j ≥ 1 ∧ binomial (2 * j) j = 2 ∧
      ¬ (4 ∣ binomial (2 * j) j) := by
  exact ⟨1, by decide, by decide, by decide⟩

#print axioms step_gap_refuted
