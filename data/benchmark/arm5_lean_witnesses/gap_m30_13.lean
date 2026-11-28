set_option maxRecDepth 100000

-- The vertex set is exactly {0,1,2,3,4,5}.
def vertices : List Nat := List.range 6

def subsets : List Nat → List (List Nat)
  | [] => [[]]
  | v :: vs =>
      let ss := subsets vs
      ss ++ ss.map (fun s => v :: s)

def allSubsets : List (List Nat) := subsets vertices

-- Undirected cycle adjacency.
def cycle (a b : Nat) : Bool :=
  ((a + 1) % 6 == b) || ((b + 1) % 6 == a)

def simpleUndirected (e : Nat → Nat → Bool) : Bool :=
  vertices.all (fun a =>
    !(e a a) && vertices.all (fun b => e a b == e b a))

-- A walk from a through the listed vertices, ending at b.
def walk (e : Nat → Nat → Bool) : Nat → List Nat → Nat → Bool
  | a, [], b => a == b
  | a, c :: cs, b => e a c && walk e c cs b

-- Explicit walks 0,1,...,v certify that every vertex reaches the root.
-- Together with symmetry, this certifies connectedness.
def rootConnected (e : Nat → Nat → Bool) : Bool :=
  vertices.all (fun v =>
    walk e 0 ((List.range (v + 1)).drop 1) v)

def square (e : Nat → Nat → Bool) (a b : Nat) : Bool :=
  !(a == b) &&
    (e a b || vertices.any (fun c => e a c && e c b))

def independent (e : Nat → Nat → Bool) (s : List Nat) : Bool :=
  s.all (fun a => s.all (fun b => (a == b) || !(e a b)))

-- An independent set is maximal exactly when every vertex outside it
-- has a neighbor in it. All sets checked below are subsets of vertices.
def maximalIndependent (e : Nat → Nat → Bool) (s : List Nat) : Bool :=
  independent e s &&
    vertices.all (fun v => s.contains v || s.any (fun u => e v u))

-- Exhaustively checks every subset of the six-vertex set.
def allMaximalHaveSize (e : Nat → Nat → Bool) (k : Nat) : Bool :=
  allSubsets.all (fun s =>
    !(maximalIndependent e s) || (s.length == k))

theorem step_gap_refuted :
    ∃ e : Nat → Nat → Bool,
      e = cycle ∧
      simpleUndirected e = true ∧
      rootConnected e = true ∧
      allMaximalHaveSize (square e) 2 = true ∧
      (0 : Nat) ≠ 3 ∧
      square e 0 3 = false ∧
      allSubsets.contains [0, 3] = true ∧
      allSubsets.contains [0, 2, 4] = true ∧
      maximalIndependent e [0, 3] = true ∧
      maximalIndependent e [0, 2, 4] = true ∧
      ([0, 3] : List Nat).length ≠ ([0, 2, 4] : List Nat).length := by
  refine ⟨cycle, rfl, ?_⟩
  decide

#print axioms step_gap_refuted
