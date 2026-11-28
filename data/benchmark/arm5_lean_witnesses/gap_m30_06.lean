-- Distribution values are expressed in units of one half.
-- On the constant test function t, Dirac evaluation is 2*t.
-- Fourier rescaling by 2 requires 2*F(t) = D(t).
-- The quoted identity would require F(t) = D(t).
theorem step_gap_refuted :
    ∃ D F : Int → Int,
      (∀ t, D t = 2 * t) ∧
      (∀ t, F t = t) ∧
      (∀ t, 2 * F t = D t) ∧
      D 1 = 2 ∧
      F 1 = 1 ∧
      F 1 ≠ D 1 := by
  refine ⟨(fun t => 2 * t), (fun t => t), ?_⟩
  refine ⟨(fun _ => rfl), (fun _ => rfl), (fun _ => rfl), ?_⟩
  exact ⟨by decide, by decide, by decide⟩
#print axioms step_gap_refuted
