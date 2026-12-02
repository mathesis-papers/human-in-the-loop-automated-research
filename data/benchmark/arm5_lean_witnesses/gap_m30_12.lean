def starAdj (a b : Fin 4) : Prop :=
  (a = 0 ∧ b ≠ 0) ∨ (b = 0 ∧ a ≠ 0)

instance (a b : Fin 4) : Decidable (starAdj a b) :=
  inferInstanceAs (Decidable ((a = 0 ∧ b ≠ 0) ∨ (b = 0 ∧ a ≠ 0)))

theorem step_gap_refuted :
    ∃ E : Fin 4 → Fin 4 → Prop,
      (∀ a b, E a b → E b a) ∧
      (∀ a, ¬ E a a) ∧
      (∀ a b c,
        a ≠ b → b ≠ c → c ≠ a →
        ¬ (E a b ∧ E b c ∧ E c a)) ∧
      (∀ a b c d,
        a ≠ b → a ≠ c → a ≠ d →
        b ≠ c → b ≠ d → c ≠ d →
        ¬ (E a b ∧ E b c ∧ E c d ∧ E d a)) ∧
      (∃ center a b c,
        center ≠ a ∧ center ≠ b ∧ center ≠ c ∧
        a ≠ b ∧ a ≠ c ∧ b ≠ c ∧
        E center a ∧ E center b ∧ E center c) := by
  refine ⟨starAdj, ?_, ?_, ?_, ?_, ?_⟩
  · decide
  · decide
  · decide
  · decide
  · exact ⟨0, 1, 2, 3, by decide⟩

#print axioms step_gap_refuted
