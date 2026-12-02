def isSubseq : List Bool → List Bool → Bool
  | [], _ => true
  | _ :: _, [] => false
  | a :: xs, b :: ys =>
      ((a == b) && isSubseq xs ys) || isSubseq (a :: xs) ys

def binaryWords : Nat → List (List Bool)
  | 0 => [[]]
  | n + 1 =>
      (binaryWords n).map (fun w => false :: w) ++
      (binaryWords n).map (fun w => true :: w)

-- Each binary word of the required length is enumerated exactly once.
def N2 (y : List Bool) : Nat :=
  ((binaryWords (y.length - 2)).filter (fun x => isSubseq x y)).length

def runs : List Bool → Nat
  | [] => 0
  | [_] => 1
  | a :: b :: xs => (if a == b then 0 else 1) + runs (b :: xs)

theorem step_gap_refuted :
    ∃ y z : List Bool,
      y.length = 3 ∧ z.length = 3 ∧
      runs y < runs z ∧
      N2 y = 2 ∧ N2 z = 2 ∧
      ¬ (N2 y < N2 z) := by
  refine ⟨[false, false, true], [false, true, false], ?_⟩
  decide

#print axioms step_gap_refuted
