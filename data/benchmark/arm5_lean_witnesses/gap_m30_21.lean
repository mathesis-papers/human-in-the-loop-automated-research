set_option maxRecDepth 10000
set_option maxHeartbeats 0

-- Four qubits are ordered A,B,C,D. All amplitudes below are
-- integer numerators with common denominator 2.
-- Consequently every reduced density matrix has denominator 4.
def finiteSum (n : Nat) (f : Nat → Nat) : Nat :=
  (List.range n).foldr (fun i total => f i + total) 0

abbrev Matrix := Nat → Nat → Nat

-- The purification is Bell_AB tensor Bell_CD.
def bellPairs (abc d : Nat) : Nat :=
  if ((abc = 0 ∨ abc = 6) ∧ d = 0) ∨
     ((abc = 1 ∨ abc = 7) ∧ d = 1) then 1 else 0

-- Integer numerators of the reduced density matrices.
def reducedABC (psi : Matrix) : Matrix :=
  fun i j => finiteSum 2 (fun d => psi i d * psi j d)

def reducedAB (psi : Matrix) : Matrix :=
  fun i j => finiteSum 2 (fun c =>
    reducedABC psi (2 * i + c) (2 * j + c))

def reducedB (psi : Matrix) : Matrix :=
  fun i j => finiteSum 2 (fun a =>
    reducedAB psi (2 * a + i) (2 * a + j))

def reducedBC (psi : Matrix) : Matrix :=
  fun i j => finiteSum 2 (fun a =>
    reducedABC psi (4 * a + i) (4 * a + j))

-- If M is symmetric, M^2 = k M, and trace(M) = 4, then
-- rho = M/4 is a positive trace-one matrix. Its nonzero
-- eigenvalues are k/4, each with multiplicity 4/k.
-- Here k is respectively 2, 2, 4, 1, giving ranks 2,2,1,4.
def scaledProjection (n k : Nat) (m : Matrix) : Prop :=
  (∀ i j : Fin n, m i.val j.val = m j.val i.val) ∧
  (∀ i j : Fin n,
    finiteSum n (fun t => m i.val t * m t j.val) =
      k * m i.val j.val) ∧
  finiteSum n (fun i => m i i) = 4

-- Exact symbolic expressions a*ln(2)+b, with integer a,b.
abbrev LogExpression := Int × Int

def addExpression (x y : LogExpression) : LogExpression :=
  (x.1 + y.1, x.2 + y.2)

-- When logarithmic coefficients agree, comparison is exactly
-- comparison of the constant terms; no approximation is used.
def sameCoefficientLE (x y : LogExpression) : Prop :=
  x.1 = y.1 ∧ x.2 ≤ y.2

-- These are 12 times the subentropies of uniform spectra.
-- Q_1 = 0; Q_2 = ln(2)-1/2; Q_4 = 2*ln(2)-13/12.
def twelveQ1 : LogExpression := (0, 0)
def twelveQ2 : LogExpression := (12, -6)
def twelveQ4 : LogExpression := (24, -13)

-- A concrete normalized purification, all four partial-trace
-- spectral certificates, and the failure of the claimed SSA.
theorem step_gap_refuted :
    ∃ psi : Matrix,
      psi = bellPairs ∧
      finiteSum 8 (fun i => finiteSum 2 (fun d =>
        psi i d * psi i d)) = 4 ∧
      scaledProjection 8 2 (reducedABC psi) ∧
      scaledProjection 2 2 (reducedB psi) ∧
      scaledProjection 4 4 (reducedAB psi) ∧
      scaledProjection 4 1 (reducedBC psi) ∧
      (addExpression twelveQ2 twelveQ2).1 =
        (addExpression twelveQ1 twelveQ4).1 ∧
      (addExpression twelveQ2 twelveQ2).2 =
        (addExpression twelveQ1 twelveQ4).2 + 1 ∧
      ¬ sameCoefficientLE
        (addExpression twelveQ2 twelveQ2)
        (addExpression twelveQ1 twelveQ4) := by
  refine ⟨bellPairs, rfl, ?_⟩
  unfold scaledProjection sameCoefficientLE
  decide

#print axioms step_gap_refuted
