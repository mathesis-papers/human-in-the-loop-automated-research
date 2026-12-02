theorem step_gap_refuted :
    ∃ m a b : Nat,
      3 ≤ m ∧
      m % 2 = 1 ∧
      0 < a ∧
      a < m ∧
      b < m ∧
      (a * b) % m = 1 ∧
      (a * a) % m = 1 ∧
      a ≠ 1 ∧
      a ≠ m - 1 := by
  exact ⟨15, 4, 4, by decide⟩

#print axioms step_gap_refuted
