def pEdge (n a b : Nat) : Prop :=
  a < 2 * n ∧ b < 2 * n ∧
  ((a < n ∧ b < n ∧
      ((a + 1) % n = b ∨ (b + 1) % n = a)) ∨
   (a < n ∧ b = n + a) ∨
   (b < n ∧ a = n + b) ∨
   (n ≤ a ∧ n ≤ b ∧
      (((a - n) + 3) % n = b - n ∨
       ((b - n) + 3) % n = a - n)))

instance (n a b : Nat) : Decidable (pEdge n a b) :=
  inferInstanceAs (Decidable (_ ∧ _ ∧ _))

theorem step_gap_refuted :
    ∃ n a b c : Nat,
      n = 9 ∧ n ≥ 7 ∧
      a < 2 * n ∧ b < 2 * n ∧ c < 2 * n ∧
      a ≠ b ∧ b ≠ c ∧ c ≠ a ∧
      pEdge n a b ∧ pEdge n b c ∧ pEdge n c a := by
  refine ⟨9, 9, 12, 15, ?_⟩
  decide

#print axioms step_gap_refuted
