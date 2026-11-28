def cycleVertices : List (Fin 5) := [0, 1, 2, 3, 4]

def cycleEdge (x y : Fin 5) : Bool :=
  decide ((x.val + 1) % 5 = y.val ∨ (y.val + 1) % 5 = x.val)

-- Enumerate every subset of a finite vertex list, without repetitions.
def subsets {α : Type} : List α → List (List α)
  | [] => [[]]
  | x :: xs =>
      let rest := subsets xs
      rest ++ rest.map (fun ys => x :: ys)

-- Independence together with domination characterizes maximal independence.
-- The first two conditions require a genuine subset without duplicates.
def maximalIndependent {α : Type} [DecidableEq α]
    (vertices : List α) (edge : α → α → Bool) (s : List α) : Bool :=
  decide s.Nodup &&
  s.all (fun x => decide (x ∈ vertices)) &&
  s.all (fun x => s.all (fun y => decide (x = y) || !(edge x y))) &&
  vertices.all (fun v => s.any (fun u => decide (v = u) || edge v u))

-- This checks all 32 subsets of the five-cycle.
def cycleWellCovered : Prop :=
  (subsets cycleVertices).all (fun s =>
    !(maximalIndependent cycleVertices cycleEdge s) ||
      decide (s.length = 2)) = true

abbrev Vertex := Fin 5 × Fin 5

def squareVertices : List Vertex :=
  cycleVertices.flatMap (fun x => cycleVertices.map (fun y => (x, y)))

def squareEdge (u v : Vertex) : Bool :=
  (decide (u.1 = v.1) && cycleEdge u.2 v.2) ||
  (decide (u.2 = v.2) && cycleEdge u.1 v.1)

def smallSet : List Vertex :=
  [(0, 0), (1, 2), (2, 4), (3, 1), (4, 3)]

def largeSet : List Vertex :=
  [(0, 0), (0, 2),
   (1, 1), (1, 3),
   (2, 2), (2, 4),
   (3, 0), (3, 3),
   (4, 1), (4, 4)]

-- cycleEdge is the Cayley adjacency of Z/5Z with generators {1,-1}.
-- squareEdge is precisely its Cartesian-square adjacency.
theorem step_gap_refuted :
    ∃ s t : List Vertex,
      cycleWellCovered ∧
      maximalIndependent squareVertices squareEdge s = true ∧
      maximalIndependent squareVertices squareEdge t = true ∧
      s.length = 5 ∧ t.length = 10 ∧ s.length ≠ t.length := by
  refine ⟨smallSet, largeSet, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · unfold cycleWellCovered
    decide
  · decide
  · decide
  · rfl
  · rfl
  · decide

#print axioms step_gap_refuted
