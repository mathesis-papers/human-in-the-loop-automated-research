def bitWord : Nat → Nat → List Bool
  | 0, _ => []
  | n + 1, v => (v % 2 == 1) :: bitWord n (v / 2)

-- Count embeddings of y as a subsequence of x. For lengths six and
-- eight, these are exactly the two-position deletion masks producing y.
def multiplicity : List Bool → List Bool → Nat
  | [], _ => 1
  | _ :: _, [] => 0
  | b :: bs, c :: cs =>
      multiplicity (b :: bs) cs +
        (if b == c then multiplicity bs cs else 0)

 def alternating : List Bool → Bool
  | [] => true
  | [_] => true
  | a :: b :: bs => (a != b) && alternating (b :: bs)

set_option maxRecDepth 4096
set_option maxHeartbeats 0

-- Fin 256 indexes every binary word of length eight through bitWord.
-- A coordinate equal to seven versus an upper bound of six on every
-- coordinate refutes the first partial-sum inequality of majorization.
theorem step_gap_refuted :
    ∃ a b : List Bool,
      a = [false, true, false, true, false, true] ∧
      b = [false, true, false, false, true, false] ∧
      a.length = 6 ∧ b.length = 6 ∧
      alternating a = true ∧ alternating b = false ∧
      ∃ x : Fin 256,
        (bitWord 8 x.val).length = 8 ∧
        multiplicity a (bitWord 8 x.val) = 7 ∧
        (∀ z : Fin 256, multiplicity b (bitWord 8 z.val) ≤ 6) := by
  refine ⟨[false, true, false, true, false, true],
    [false, true, false, false, true, false],
    rfl, rfl, rfl, rfl, ?_, ?_, ?_⟩
  · decide
  · decide
  · refine ⟨⟨170, by decide⟩, ?_, ?_, ?_⟩
    · decide
    · decide
    · decide

#print axioms step_gap_refuted
