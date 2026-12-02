def bracket2 (c : Fin 2 → Fin 2 → Fin 2 → Int)
    (u v : Fin 2 → Int) (k : Fin 2) : Int :=
  c 0 0 k * u 0 * v 0 + c 0 1 k * u 0 * v 1 +
  c 1 0 k * u 1 * v 0 + c 1 1 k * u 1 * v 1

-- These integer coefficients specify a real two-dimensional algebra.
-- Zero structure constants give the abelian Lie bracket, hence all Lie axioms.
-- For a symmetric real 2-by-2 Gram matrix, the two strict inequalities
-- below certify positive definiteness by the explicit Sylvester criterion.
-- The basis-triple equations certify ad-invariance by trilinearity.
-- The final nonzero determinant certifies independence over the reals.
theorem step_gap_refuted :
    ∃ (g : Fin 2 → Fin 2 → Int)
      (c : Fin 2 → Fin 2 → Fin 2 → Int)
      (u v : Fin 2 → Int),
      (∀ i j, g i j = g j i) ∧
      g 0 0 > 0 ∧
      g 0 0 * g 1 1 - g 0 1 * g 1 0 > 0 ∧
      (∀ i j k, c i j k = 0) ∧
      (∀ i j k,
        c i j 0 * g 0 k + c i j 1 * g 1 k +
        c i k 0 * g j 0 + c i k 1 * g j 1 = 0) ∧
      (∀ k, bracket2 c u v k = 0) ∧
      u 0 * v 1 - u 1 * v 0 ≠ 0 := by
  refine ⟨(fun i j => if i = j then 1 else 0),
    (fun _ _ _ => 0),
    (fun i => if i = 0 then 1 else 0),
    (fun i => if i = 1 then 1 else 0), ?_⟩
  decide

#print axioms step_gap_refuted
