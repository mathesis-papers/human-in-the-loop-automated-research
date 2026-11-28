def runCount : List Bool → Nat
  | [] => 0
  | [_] => 1
  | a :: b :: rest => (if a = b then 0 else 1) + runCount (b :: rest)

-- A length-one binary subsequence is determined by its sole symbol.
-- Thus its distinct count is the number of binary symbols occurring in w.
def countLengthOneSubsequences (w : List Bool) : Nat :=
  (if false ∈ w then 1 else 0) +
  (if true ∈ w then 1 else 0)

theorem step_gap_refuted :
    ∃ (y z : List Bool) (d : Nat),
      y.length = 3 ∧
      z.length = 3 ∧
      1 ≤ d ∧
      d ≤ 3 - 1 ∧
      y.length - d = 1 ∧
      z.length - d = 1 ∧
      runCount y > runCount z ∧
      countLengthOneSubsequences y = 2 ∧
      countLengthOneSubsequences z = 2 ∧
      ¬ (countLengthOneSubsequences y > countLengthOneSubsequences z) := by
  refine ⟨[false, true, false], [false, false, true], 2, ?_⟩
  decide

#print axioms step_gap_refuted
