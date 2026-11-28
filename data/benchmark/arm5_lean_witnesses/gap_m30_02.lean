set_option maxRecDepth 100000
set_option maxHeartbeats 0

abbrev V := Fin 5
abbrev W := Fin 25

def cycle (u v : V) : Bool :=
  ((u.val + 1) % 5 == v.val) || ((v.val + 1) % 5 == u.val)

def rot (k u : V) : V :=
  ⟨(k.val + u.val) % 5, Nat.mod_lt _ (by decide)⟩

def follows (a : V → V → Bool) : V → List V → V → Bool
  | u, [], v => u == v
  | u, w :: ws, v => a u w && follows a w ws v

def Connected (a : V → V → Bool) : Prop :=
  ∀ u v, ∃ p : List V, follows a u p v = true

def route (u v : V) : List V :=
  (List.range ((v.val + 5 - u.val) % 5)).map
    (fun i => ⟨(u.val + i + 1) % 5, Nat.mod_lt _ (by decide)⟩)

def RotationTransitive (a : V → V → Bool) : Prop :=
  (∀ k u v, rot k u = rot k v → u = v) ∧
  (∀ k u v, a (rot k u) (rot k v) = a u v) ∧
  (∀ u v, ∃ k, rot k u = v)

-- The integers 0 through 31 encode exactly all subsets of five vertices.
def member (m : Fin 32) (v : V) : Bool :=
  m.val / (2 ^ v.val) % 2 == 1

def baseIndependent (m : Fin 32) : Prop :=
  ∀ u v : V, member m u = true → member m v = true → cycle u v = false

def baseDominating (m : Fin 32) : Prop :=
  ∀ v : V, member m v = true ∨
    ∃ u : V, member m u = true ∧ cycle u v = true

def baseSize (m : Fin 32) : Nat :=
  ([0, 1, 2, 3, 4] : List V).filter (member m) |>.length

def WellCoveredCycle : Prop :=
  ∀ m : Fin 32, baseIndependent m → baseDominating m → baseSize m = 2

-- Vertex 5r+c represents the ordered pair (r,c).
def row (v : W) : V :=
  ⟨v.val / 5, by omega⟩

def col (v : W) : V :=
  ⟨v.val % 5, Nat.mod_lt _ (by decide)⟩

def square (u v : W) : Bool :=
  ((row u == row v) && cycle (col u) (col v)) ||
  ((col u == col v) && cycle (row u) (row v))

def Independent (s : List W) : Prop :=
  ∀ u v : W, u ∈ s → v ∈ s → square u v = false

def Dominating (s : List W) : Prop :=
  ∀ v : W, v ∈ s ∨ ∃ u : W, u ∈ s ∧ square u v = true

-- For a simple undirected graph, independence plus domination is
-- equivalent to maximal independence.
def MaximalIndependent (s : List W) : Prop :=
  s.Nodup ∧ Independent s ∧ Dominating s

def small : List W := [0, 7, 14, 16, 23]
def large : List W := [0, 2, 6, 8, 12, 14, 15, 18, 21, 24]

theorem cycle_connected : Connected cycle := by
  have h : ∀ u v : V, follows cycle u (route u v) v = true := by decide
  intro u v
  exact ⟨route u v, h u v⟩

theorem cycle_transitive : RotationTransitive cycle := by
  constructor
  · decide
  constructor
  · decide
  · decide

theorem cycle_wellCovered : WellCoveredCycle := by
  unfold WellCoveredCycle baseIndependent baseDominating
  decide

theorem step_gap_refuted :
    (∀ u : V, cycle u u = false) ∧
    (∀ u v : V, cycle u v = cycle v u) ∧
    Connected cycle ∧
    RotationTransitive cycle ∧
    WellCoveredCycle ∧
    ∃ s t : List W,
      MaximalIndependent s ∧ MaximalIndependent t ∧
      s.length = 5 ∧ t.length = 10 ∧ s.length ≠ t.length := by
  refine ⟨?_, ?_, cycle_connected, cycle_transitive, cycle_wellCovered, ?_⟩
  · decide
  · decide
  · refine ⟨small, large, ?_, ?_, ?_, ?_, ?_⟩
    · unfold MaximalIndependent Independent Dominating
      decide
    · unfold MaximalIndependent Independent Dominating
      decide
    · decide
    · decide
    · decide

#print axioms step_gap_refuted
