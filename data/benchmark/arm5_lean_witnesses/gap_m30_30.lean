-- All matrices below are unnormalized integer matrices.
-- The parameter is a = 3/5, and the state is M/29.
-- A weighted Gram decomposition with positive weights certifies PSD.
--
-- The trace-norm obstruction uses an exact orthogonal block reduction
-- of R R^T. There are five singular values equal to 3, one zero,
-- and three remaining singular values x,y,z >= 0. Their invariants are
-- x^2+y^2+z^2 = 112,
-- x^2*y^2+x^2*z^2+y^2*z^2 = 1323, and xyz = 18.
-- Thus s=x+y+z and p=xy+xz+yz satisfy
-- s^2=112+2p and p^2=1323+36s.
-- If s <= 13, then p <= 57/2, contradicting p^2 >= 1323.
-- Hence s > 13. If s <= 14, then p <= 42, whereas
-- p^2 > 1323+36*13 = 1791 > 42^2.
-- Consequently s > 14 and ||R||_1 = 15+s > 29.
-- The definition TraceNormBoundFails below records this sufficient
-- algebraic certificate, including the complete block decomposition.

abbrev Matrix9 := Nat → Nat → Int

def sum9 (f : Nat → Int) : Int :=
  ((List.range 9).map f).foldl (fun x y => x + y) 0

def mul (A B : Matrix9) : Matrix9 :=
  fun i j => sum9 (fun k => A i k * B k j)

def transpose (A : Matrix9) : Matrix9 := fun i j => A j i

def Equal9 (A B : Matrix9) : Prop :=
  ∀ i j : Fin 9, A i.val j.val = B i.val j.val

def weight (k : Nat) : Int := if k = 1 then 1 else 3

def weightedGram (F : Matrix9) : Matrix9 :=
  fun i j => sum9 (fun k => weight k * F k i * F k j)

def entry (i j : Nat) : Int := if i = j then 1 else 0

-- M = 5 M(3/5), with sqrt(1-a^2)/2 = 2/5.
def stateFactors : Matrix9 := fun k j =>
  match k with
  | 0 => entry j 0 + entry j 4 + entry j 8
  | 1 => entry j 8 + 2 * entry j 6
  | 2 => entry j 1
  | 3 => entry j 2
  | 4 => entry j 3
  | 5 => entry j 5
  | 6 => entry j 7
  | _ => 0

def M : Matrix9 := weightedGram stateFactors

def partialTranspose (A : Matrix9) : Matrix9 := fun i j =>
  A (3 * (i / 3) + j % 3) (3 * (j / 3) + i % 3)

def pptFactors : Matrix9 := fun k j =>
  match k with
  | 0 => entry j 0
  | 1 => entry j 6 + 2 * entry j 8
  | 2 => entry j 4
  | 3 => entry j 1 + entry j 3
  | 4 => entry j 5 + entry j 7
  | 5 => entry j 2 + entry j 6
  | _ => 0

def realignment (A : Matrix9) : Matrix9 := fun i j =>
  A (3 * (i / 3) + j / 3) (3 * (i % 3) + j % 3)

-- Columns of B form an orthogonal basis. The first three columns
-- span the nontrivial invariant block; the next five have eigenvalue 9;
-- the last column has eigenvalue 0.
def B : Matrix9 := fun i j =>
  match j with
  | 0 => entry i 0 + entry i 4
  | 1 => entry i 8
  | 2 => entry i 2 + entry i 6
  | 3 => entry i 2 - entry i 6
  | 4 => entry i 1
  | 5 => entry i 3
  | 6 => entry i 5
  | 7 => entry i 7
  | 8 => entry i 0 - entry i 4
  | _ => 0

def basisLengthSquared (i : Nat) : Int :=
  if i = 0 ∨ i = 2 ∨ i = 3 ∨ i = 8 then 2 else 1

def basisGram : Matrix9 := fun i j =>
  if i = j then basisLengthSquared i else 0

-- H is the coordinate matrix of R R^T in the orthogonal basis B.
-- Its first block is similar to a symmetric positive matrix.
def H : Matrix9 := fun i j =>
  match i, j with
  | 0, 0 => 54
  | 0, 1 => 33
  | 1, 0 => 66
  | 1, 1 => 49
  | 1, 2 => 12
  | 2, 1 => 6
  | 2, 2 => 9
  | _, _ => if i = j ∧ 3 ≤ i ∧ i < 8 then 9 else 0

def blockTrace (A : Matrix9) : Int :=
  A 0 0 + A 1 1 + A 2 2

def blockSecondInvariant (A : Matrix9) : Int :=
  (A 0 0 * A 1 1 - A 0 1 * A 1 0) +
  (A 0 0 * A 2 2 - A 0 2 * A 2 0) +
  (A 1 1 * A 2 2 - A 1 2 * A 2 1)

def blockDeterminant (A : Matrix9) : Int :=
  A 0 0 * (A 1 1 * A 2 2 - A 1 2 * A 2 1) -
  A 0 1 * (A 1 0 * A 2 2 - A 1 2 * A 2 0) +
  A 0 2 * (A 1 0 * A 2 1 - A 1 1 * A 2 0)

-- An exact sufficient certificate for failure of the normalized
-- realignment bound, using the invariant argument given above.
def TraceNormBoundFails (A : Matrix9) (normalization : Int) : Prop :=
  normalization = 29 ∧
  Equal9 (mul (transpose B) B) basisGram ∧
  Equal9
    (mul (mul (realignment A) (transpose (realignment A))) B)
    (mul B H) ∧
  blockTrace H = 112 ∧
  blockSecondInvariant H = 1323 ∧
  blockDeterminant H = 18 * 18 ∧
  (57 : Int) * 57 < 4 * 1323 ∧
  (42 : Int) * 42 < 1323 + 36 * 13 ∧
  (29 : Int) = 5 * 3 + 14

theorem step_gap_refuted :
    ∃ (aNumerator aDenominator : Nat)
      (A F P : Matrix9) (normalization : Int),
      aNumerator = 3 ∧ aDenominator = 5 ∧
      0 < aNumerator ∧ aNumerator < aDenominator ∧
      A = M ∧
      Equal9 A (weightedGram F) ∧
      Equal9 (partialTranspose A) (weightedGram P) ∧
      (∀ k : Fin 9, 0 < weight k.val) ∧
      sum9 (fun i => A i i) = normalization ∧
      TraceNormBoundFails A normalization := by
  refine ⟨3, 5, M, stateFactors, pptFactors, 29,
    rfl, rfl, by decide, by decide, rfl, ?_, ?_, ?_, ?_, ?_⟩
  · intro i j
    rfl
  · unfold Equal9
    decide
  · decide
  · decide
  · unfold TraceNormBoundFails Equal9
    decide

#print axioms step_gap_refuted
