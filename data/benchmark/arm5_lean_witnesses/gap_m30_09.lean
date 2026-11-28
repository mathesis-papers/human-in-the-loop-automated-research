-- All vectors represent diagonal matrices. Input numerators have
-- denominator 4; channel coefficients have denominator 4;
-- output numerators consequently have denominator 16.
-- A nonnegative column-stochastic matrix K/4 gives a CPTP map
-- with Kraus operators sqrt(K i j / 4) |i><j|.

def sum4 (v : Fin 4 → Nat) : Nat :=
  v 0 + v 1 + v 2 + v 3

def applyChannel (k : Fin 4 → Fin 4 → Nat)
    (v : Fin 4 → Nat) : Fin 4 → Nat :=
  fun i => sum4 (fun j => k i j * v j)

-- This is exactly the squared difference of two natural numbers.
def sqDifference (a b : Nat) : Nat :=
  (a - b) * (a - b) + (b - a) * (b - a)

def hsNumerator (p q : Fin 4 → Nat) : Nat :=
  sum4 (fun i => sqDifference (p i) (q i))

def exampleChannel (i j : Fin 4) : Nat :=
  if i.val / 2 = j.val / 2 then
    if i.val % 2 = 0 then 3 else 1
  else 0

def exampleP (i : Fin 4) : Nat :=
  if i.val < 2 then 2 else 0

def exampleQ (i : Fin 4) : Nat :=
  if i.val < 2 then 0 else 2

def exampleR (_ : Fin 4) : Nat := 1

-- The hypotheses express a classical CPTP channel, three normalized
-- diagonal density matrices, positive definite R, and positive
-- definite channel(R). The final inequality is precisely expansion
-- of squared Hilbert-Schmidt distance: the output denominator is
-- 16^2, whereas the input denominator is 4^2.
theorem step_gap_refuted :
    ∃ (k : Fin 4 → Fin 4 → Nat)
      (p q r : Fin 4 → Nat),
      (∀ j, sum4 (fun i => k i j) = 4) ∧
      sum4 p = 4 ∧
      sum4 q = 4 ∧
      sum4 r = 4 ∧
      (∀ i, 0 < r i) ∧
      (∀ i, 0 < applyChannel k r i) ∧
      sum4 (applyChannel k p) = 16 ∧
      sum4 (applyChannel k q) = 16 ∧
      sum4 (applyChannel k r) = 16 ∧
      hsNumerator p q = 16 ∧
      hsNumerator (applyChannel k p) (applyChannel k q) = 320 ∧
      16 * hsNumerator p q <
        hsNumerator (applyChannel k p) (applyChannel k q) := by
  refine ⟨exampleChannel, exampleP, exampleQ, exampleR, ?_⟩
  decide

#print axioms step_gap_refuted
