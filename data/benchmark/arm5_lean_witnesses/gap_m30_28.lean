def adj (u v : Fin 8) : Bool :=
  decide (u ≠ v ∧
    (((u.val < 4 ∧ v.val < 4) ∨ (4 ≤ u.val ∧ 4 ≤ v.val)) ∧
      ¬ ((u.val = 0 ∧ v.val = 1) ∨ (u.val = 1 ∧ v.val = 0) ∨
         (u.val = 4 ∧ v.val = 5) ∨ (u.val = 5 ∧ v.val = 4)) ∨
     (u.val = 0 ∧ v.val = 4) ∨ (u.val = 4 ∧ v.val = 0) ∨
     (u.val = 1 ∧ v.val = 5) ∨ (u.val = 5 ∧ v.val = 1)))

def vertices : List (Fin 8) := [0, 1, 2, 3, 4, 5, 6, 7]

inductive Walk (E : Fin 8 → Fin 8 → Bool) : Fin 8 → Fin 8 → Prop where
  | refl (v) : Walk E v v
  | edge {u v} : E u v = true → Walk E u v
  | trans {u v w} : Walk E u v → Walk E v w → Walk E u w

def parent (v : Fin 8) : Fin 8 :=
  if v.val = 0 then 0 else
  if v.val = 1 then 2 else
  if v.val = 2 then 0 else
  if v.val = 3 then 0 else
  if v.val = 4 then 0 else
  if v.val = 5 then 1 else 4

theorem adj_symmetric : ∀ u v, adj u v = true → adj v u = true := by
  decide

theorem walk_reverse {u v : Fin 8} (h : Walk adj u v) : Walk adj v u := by
  induction h with
  | refl v => exact Walk.refl v
  | edge h => exact Walk.edge (adj_symmetric _ _ h)
  | trans _ _ ih₁ ih₂ => exact Walk.trans ih₂ ih₁

theorem root_walk (v : Fin 8) : Walk adj 0 v := by
  have hp : ∀ x : Fin 8, parent (parent (parent x)) = 0 := by decide
  have he : ∀ x : Fin 8, parent x = x ∨ adj (parent x) x = true := by decide
  have jump : ∀ x : Fin 8, Walk adj (parent x) x := by
    intro x
    cases he x with
    | inl h => rw [h]; exact Walk.refl x
    | inr h => exact Walk.edge h
  have h : Walk adj (parent (parent (parent v))) v :=
    Walk.trans (jump (parent (parent v)))
      (Walk.trans (jump (parent v)) (jump v))
  rw [hp v] at h
  exact h

theorem graph_connected : ∀ u v : Fin 8, Walk adj u v := by
  intro u v
  exact Walk.trans (walk_reverse (root_walk u)) (root_walk v)

theorem graph_not_bipartite :
    ¬ ∃ color : Fin 8 → Bool,
      ∀ u v, adj u v = true → color u ≠ color v := by
  intro ⟨color, h⟩
  have h02 := h 0 2 (by decide)
  have h23 := h 2 3 (by decide)
  have h30 := h 3 0 (by decide)
  cases h0 : color 0 <;> cases h2 : color 2 <;> cases h3 : color 3 <;>
    simp_all

theorem step_gap_refuted :
    ∃ (n : Nat) (E : Fin 8 → Fin 8 → Bool),
      n ≥ 2 ∧ 2 ^ n = 8 ∧
      (∀ v : Fin 8, v ∈ vertices) ∧ vertices.length = 8 ∧
      (∀ u v, E u v = true → E v u = true) ∧
      (∀ v, E v v = false) ∧
      (∀ v, (vertices.filter (fun w => E v w)).length = n) ∧
      (∀ u v, Walk E u v) ∧
      ¬ (∃ color : Fin 8 → Bool,
          ∀ u v, E u v = true → color u ≠ color v) := by
  refine ⟨3, adj, by decide, by decide, by decide, by decide,
    adj_symmetric, by decide, by decide, graph_connected,
    graph_not_bipartite⟩

#print axioms step_gap_refuted
