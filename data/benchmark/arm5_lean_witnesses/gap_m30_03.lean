structure Mat2 where
  a11 : Int
  a12 : Int
  a21 : Int
  a22 : Int
  deriving DecidableEq

def mul (A B : Mat2) : Mat2 :=
  { a11 := A.a11 * B.a11 + A.a12 * B.a21
    a12 := A.a11 * B.a12 + A.a12 * B.a22
    a21 := A.a21 * B.a11 + A.a22 * B.a21
    a22 := A.a21 * B.a12 + A.a22 * B.a22 }

theorem step_gap_refuted :
    ∃ A B : Mat2,
      mul A A = A ∧
      mul B B = B ∧
      mul (mul A B) (mul A B) ≠ mul A B := by
  refine ⟨⟨1, 1, 0, 0⟩, ⟨0, 0, 0, 1⟩, ?_⟩
  decide

#print axioms step_gap_refuted
