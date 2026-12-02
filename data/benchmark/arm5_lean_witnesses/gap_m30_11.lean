def adjacent (u v : Fin 4) : Prop :=
  u ≠ v ∧ (u = 0 ∨ v = 0)

-- This explicit star condition specifies a tree on these four vertices.
def IsStarTree (adj : Fin 4 → Fin 4 → Prop) : Prop :=
  ∃ center : Fin 4, ∀ u v, adj u v ↔
    u ≠ v ∧ (u = center ∨ v = center)

def closed (v : Fin 4) : List (Fin 4) :=
  if v = 0 then [0, 1, 2, 3] else [v, 0]

def coloredCount (c : Fin 4 → Option Nat) (vs : List (Fin 4)) : Nat :=
  vs.foldr (fun v n => (if c v = none then 0 else 1) + n) 0

def ownCount (c : Fin 4 → Option Nat) (v : Fin 4)
    (vs : List (Fin 4)) : Nat :=
  vs.foldr (fun w n => (if c w = c v then 1 else 0) + n) 0

def SubQuorum (c : Fin 4 → Option Nat) : Prop :=
  ∀ v, c v ≠ none →
    coloredCount c (closed v) ≤ 2 * ownCount c v (closed v)

-- Four distinct colors on four vertices would require all vertices
-- to be colored, with the following six inequalities.
def UsesFourColors (c : Fin 4 → Option Nat) : Prop :=
  ∃ a b d e : Nat,
    c 0 = some a ∧ c 1 = some b ∧
    c 2 = some d ∧ c 3 = some e ∧
    a ≠ b ∧ a ≠ d ∧ a ≠ e ∧
    b ≠ d ∧ b ≠ e ∧ d ≠ e

-- Since there are only four vertices, excluding four distinct colors
-- certifies optimality of a coloring that exhibits three colors.
def OptimalThree (c : Fin 4 → Option Nat) : Prop :=
  SubQuorum c ∧ ¬ ∃ other : Fin 4 → Option Nat,
    SubQuorum other ∧ UsesFourColors other

def exampleColor (v : Fin 4) : Option Nat :=
  if v = 1 then some 1 else if v = 2 then some 2 else some 0

def representative (i : Fin 3) : Fin 4 := ⟨i.val, by omega⟩

theorem no_four_colors :
    ¬ ∃ c : Fin 4 → Option Nat, SubQuorum c ∧ UsesFourColors c := by
  intro h
  obtain ⟨c, hq, a, b, d, e, h0, h1, h2, h3,
    hab, had, hae, hbd, hbe, hde⟩ := h
  have hn : c 0 ≠ none := by simp [h0]
  have hc := hq 0 hn
  have hba : b ≠ a := Ne.symm hab
  have hda : d ≠ a := Ne.symm had
  have hea : e ≠ a := Ne.symm hae
  simp [closed, coloredCount, ownCount, h0, h1, h2, h3,
    hba, hda, hea] at hc

theorem step_gap_refuted :
    ∃ c : Fin 4 → Option Nat, ∃ r : Fin 3 → Fin 4,
      IsStarTree adjacent ∧
      OptimalThree c ∧
      (∀ i : Fin 3, c (r i) = some i.val) ∧
      (∀ i j : Fin 3, r i = r j → i = j) ∧
      adjacent (r 0) (r 1) ∧
      adjacent (r 0) (r 2) ∧
      ¬ adjacent (r 1) (r 2) := by
  refine ⟨exampleColor, representative, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · exact ⟨0, fun _ _ => Iff.rfl⟩
  · constructor
    · intro v hv
      have cases : v = 0 ∨ v = 1 ∨ v = 2 ∨ v = 3 := by omega
      rcases cases with h | h | h | h <;>
        subst v <;> decide
    · exact no_four_colors
  · intro i
    have cases : i = 0 ∨ i = 1 ∨ i = 2 := by omega
    rcases cases with h | h | h <;> subst i <;> decide
  · intro i j hij
    have hv := congrArg Fin.val hij
    apply Fin.ext
    exact hv
  · unfold adjacent
    decide
  · unfold adjacent
    decide
  · unfold adjacent
    decide
#print axioms step_gap_refuted
