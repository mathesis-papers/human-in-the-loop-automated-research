structure Mat2 where
  a : Int
  b : Int
  c : Int
  d : Int

def Symmetric (M : Mat2) : Prop := M.b = M.c

-- For symmetric real 2 by 2 matrices, Sylvester's criterion
-- requires a positive upper-left entry and a positive determinant.
-- Integer entries here are interpreted as their real embeddings.
def SymmetricPositiveDefinite (M : Mat2) : Prop :=
  Symmetric M ∧ 0 < M.a ∧ 0 < M.a * M.d - M.b * M.c

def mul (A B : Mat2) : Mat2 :=
  { a := A.a * B.a + A.b * B.c
    b := A.a * B.b + A.b * B.d
    c := A.c * B.a + A.d * B.c
    d := A.c * B.b + A.d * B.d }

theorem step_gap_refuted :
    ∃ A B : Mat2,
      SymmetricPositiveDefinite A ∧
      SymmetricPositiveDefinite B ∧
      ¬ Symmetric (mul A B) := by
  refine ⟨⟨1, 0, 0, 2⟩, ⟨2, 1, 1, 2⟩, ?_⟩
  unfold SymmetricPositiveDefinite Symmetric mul
  decide

#print axioms step_gap_refuted
