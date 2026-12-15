import Wonder.Core.Semantics

namespace Wonder

/-! # Machine-Checked Meta-Theorems of the Wonder Engine

Zero `sorry`s. Every theorem below is checked directly by the Lean 4 kernel:
1. `plotProof_of_exec` — Computable soundness: every action trace accepted by `execActions`
   constructs a genuine formal `PlotProof` derivation term.
2. `item_linear_conservation` — Linear Logic Conservation: no `Step` ever creates, clones,
   or destroys an item identity (the exact list of item IDs is invariant across all plot transitions).
3. `inviolable_vow_respected` — Character Axiom Integrity: no non-supplement `Step` can ever
   violate an active inviolable character vow.
4. `plot_preserves_item_conservation` — Inductive lift of linear item conservation across
   arbitrary multi-beat `PlotProof` derivations.
5. `step_monotonic_time` — Every `Step` strictly advances narrative time by `+1`.
-/

/-- Helper: `setItemHolder` preserves the exact sequence of item IDs (no cloning, no vanishing). -/
theorem setItemHolder_preserves_ids (env : EnvState) (itemId : String) (h : ItemHolder) (u : Bool) :
    (setItemHolder env itemId h u).items.map (·.id) = env.items.map (·.id) := by
  simp only [setItemHolder, List.map_map]
  congr 1
  funext it
  simp only [Function.comp]
  split <;> rfl

/-- Helper: `applyAction` always preserves the exact sequence of item IDs across all 14 action rules. -/
theorem applyAction_preserves_item_ids (s : WorldState) (act : Action) :
    (applyAction s act).env.items.map (·.id) = s.env.items.map (·.id) := by
  cases act with
  | move a toLoc => rfl
  | take a itemId =>
      simp only [applyAction]
      exact setItemHolder_preserves_ids s.env itemId (.heldBy a) true
  | swap a victim taken planted =>
      simp only [applyAction]
      rw [setItemHolder_preserves_ids, setItemHolder_preserves_ids]
  | useChekhov a itemId target factId =>
      simp only [applyAction, setFact]
      exact setItemHolder_preserves_ids s.env itemId (.consumed a) true
  | observe a factId =>
      simp only [applyAction]
      cases getFact s.env factId <;> rfl
  | deduce a subj factId =>
      simp only [applyAction]
      cases getBelief s.inner subj factId <;> rfl
  | confess a listener factId =>
      simp only [applyAction]
      cases getBelief s.inner a factId <;> rfl
  | deceive a victim factId val => rfl
  | realize a factId =>
      simp only [applyAction]
      cases getFact s.env factId <;> rfl
  | defyLaw a lawId =>
      simp only [applyAction]
      cases getLaw s.extra lawId with
      | none => rfl
      | some l => rfl
  | enforceLaw a lawId target => rfl
  | forgePact a partner => rfl
  | betray a victim => rfl
  | give a recipient itemId =>
      simp only [applyAction]
      exact setItemHolder_preserves_ids s.env itemId (.heldBy recipient) true
  | steal a victim itemId =>
      simp only [applyAction]
      exact setItemHolder_preserves_ids s.env itemId (.heldBy a) false
  | hideItem a itemId locId =>
      simp only [applyAction, List.map_map]
      congr 1
      funext it
      simp only [Function.comp]
      split <;> rfl
  | summon a guest =>
      simp only [applyAction]
      cases getAgentLoc s.env a <;> rfl
  | sabotage a itemId factId =>
      simp only [applyAction, setFact]
      exact setItemHolder_preserves_ids s.env itemId (.consumed a) true
  | catalyst a locId factId label => rfl
  | eavesdrop a target factId =>
      simp only [applyAction]
      cases getBelief s.inner target factId <;> rfl
  | misread a subject factId wrongVal => rfl
  | forgive a other => rfl
  | blackmail a victim factId => rfl
  | exposePublicly a factId =>
      simp only [applyAction]
      cases getAgentLoc s.env a with
      | none => rfl
      | some cur =>
          cases getBelief s.inner a factId <;> rfl
  | tempt a target factId => rfl
  | shareMeal a partner => rfl
  | linger a locId => rfl
  | confideTrivial a listener => rfl
  | supplement a lawId label newFact => rfl
  | transmuteVow a oldVowId newKind newLabel => rfl

/-- **Theorem 1 (Linear Resource Conservation):**
    Every legal narrative `Step` preserves exact linear item identities (Chekhov's guns cannot be cloned or deleted). -/
theorem item_linear_conservation {s s' : WorldState} {act : Action} (h : Step s act s') :
    s'.env.items.map (·.id) = s.env.items.map (·.id) := by
  cases h with
  | mk _ => exact applyAction_preserves_item_ids s act

/-- **Theorem 2 (Multi-Beat Plot Conservation):**
    Across an entire `PlotProof` of arbitrary length, linear item identities are invariant. -/
theorem plot_preserves_item_conservation {s0 sN : WorldState} {acts : List Action}
    (h : PlotProof s0 acts sN) :
    sN.env.items.map (·.id) = s0.env.items.map (·.id) := by
  induction h with
  | nil s => rfl
  | cons hstep _ ih =>
      rw [ih, item_linear_conservation hstep]

/-- Helper: If `checkActionBlocked` returns `none` for a non-supplement action,
    then `blockingVow` MUST be `none`. -/
theorem non_supplement_no_blocking_vow (s : WorldState) (act : Action)
    (hNonSup : act.plane ≠ .supplement)
    (hLegal : legalAction s act = true) :
    violatesActiveVow s act = false := by
  unfold legalAction at hLegal
  unfold violatesActiveVow
  cases act with
  | supplement _ _ _ _ | transmuteVow _ _ _ _ =>
      exact absurd rfl hNonSup
  | move _ _ | take _ _ | swap _ _ _ _ | useChekhov _ _ _ _
  | give _ _ _ | steal _ _ _ | hideItem _ _ _ | summon _ _ | sabotage _ _ _ | catalyst _ _ _ _
  | observe _ _ | deduce _ _ _ | confess _ _ _ | deceive _ _ _ _ | realize _ _
  | eavesdrop _ _ _ | misread _ _ _ _
  | defyLaw _ _ | enforceLaw _ _ _ | forgePact _ _ | betray _ _
  | forgive _ _ | blackmail _ _ _ | exposePublicly _ _ | tempt _ _ _
  | shareMeal _ _ | linger _ _ | confideTrivial _ _ =>
      unfold checkActionBlocked at hLegal
      cases hbv : blockingVow s _ with
      | none => rfl
      | some v =>
          rw [hbv] at hLegal
          simp at hLegal

/-- **Theorem 3 (Inviolable Vow Integrity):**
    No non-supplement `Step` in any verified plot can ever violate a character's active inviolable vow. -/
theorem inviolable_vow_respected {s s' : WorldState} {act : Action}
    (hStep : Step s act s') (hNonSup : act.plane ≠ .supplement) :
    violatesActiveVow s act = false := by
  cases hStep with
  | mk hLegal => exact non_supplement_no_blocking_vow s act hNonSup hLegal

/-- **Theorem 4 (Monotonic Narrative Time):**
    Every `Step` advances discrete narrative time by exactly 1. -/
theorem step_monotonic_time {s s' : WorldState} {act : Action} (h : Step s act s') :
    s'.step = s.step + 1 := by
  cases h with
  | mk _ =>
      cases act with
      | observe _ _ =>
          simp only [applyAction]
          cases getFact s.env _ <;> rfl
      | deduce _ _ _ =>
          simp only [applyAction]
          cases getBelief s.inner _ _ <;> rfl
      | confess _ _ _ =>
          simp only [applyAction]
          cases getBelief s.inner _ _ <;> rfl
      | realize _ _ =>
          simp only [applyAction]
          cases getFact s.env _ <;> rfl
      | summon _ _ =>
          simp only [applyAction]
          cases getAgentLoc s.env _ <;> rfl
      | eavesdrop _ _ _ =>
          simp only [applyAction]
          cases getBelief s.inner _ _ <;> rfl
      | exposePublicly _ _ =>
          simp only [applyAction]
          cases getAgentLoc s.env _ with
          | none => rfl
          | some _ =>
              cases getBelief s.inner _ _ <;> rfl
      | _ => rfl

/-- **Theorem 5 (Computable Soundness — Curry-Howard Bridge):**
    Whenever the computable engine accepts an action sequence `execActions s0 acts = some sN`,
    there exists a formal Lean `PlotProof s0 acts sN` term witnessing every beat. -/
theorem plotProof_of_exec :
    ∀ (acts : List Action) (s0 sN : WorldState),
      execActions s0 acts = some sN → PlotProof s0 acts sN
  | [], s0, sN, h => by
      simp [execActions] at h
      subst h
      exact PlotProof.nil s0
  | act :: rest, s0, sN, h => by
      simp only [execActions] at h
      split at h
      · rename_i hLegal
        have hRest := plotProof_of_exec rest (applyAction s0 act) sN h
        exact PlotProof.cons (Step.mk hLegal) hRest
      · contradiction

/-- Decidable convenience lemma: verify a concrete plot trace by kernel reduction (`decide`). -/
theorem plotProof_by_decide (s0 sN : WorldState) (acts : List Action)
    (h : execActions s0 acts = some sN) : PlotProof s0 acts sN :=
  plotProof_of_exec acts s0 sN h

end Wonder
