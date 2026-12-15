import Wonder.Core.Theorems

namespace Wonder.Worlds

/-- World 2: *Antigone's Aporia* (Sophocles / Hegel / Derrida).
    Two irreconcilable Symbolic Laws (Unwritten Divine Kinship vs. Polis State Edict)
    collide across inviolable vows, formally deriving Aporia — and showing how a
    Derridean Supplement opens an alternate non-tragic branch. -/
def antigoneInit : WorldState := {
  step := 0
  allowSupplements := true
  agents := [
    { id := "antigone", name := "Antigone", archetype := "Oikos Rebel" },
    { id := "creon", name := "Creon", archetype := "Polis Sovereign" },
    { id := "ismene", name := "Ismene", archetype := "Obedient Sister" },
    { id := "haemon", name := "Haemon", archetype := "Torn Mediator" }
  ]
  factDefs := [
    { id := "polynices_buried", label := "Polynices has received burial rites", locHint := "plain" },
    { id := "edict_unjust", label := "The State Edict violates unwritten divine law", locHint := "palace" },
    { id := "city_mourns_antigone", label := "The citizens secretly side with Antigone", locHint := "palace" },
    { id := "civic_mourning_rite", label := "A shared Civic Mourning Rite dissolves the binary", locHint := "palace" }
  ]
  env := {
    locations := [
      { id := "palace", name := "Theban Palace" },
      { id := "plain", name := "Battlefield Plain" },
      { id := "tomb", name := "Stone Vault" }
    ]
    edges := [
      ("palace", "plain"),
      ("palace", "tomb"),
      ("plain", "tomb")
    ]
    agentLocs := [
      ("antigone", "plain"),
      ("creon", "palace"),
      ("ismene", "palace"),
      ("haemon", "palace")
    ]
    items := [
      { id := "funeral_dust", name := "Sacred Burial Dust", holder := .heldBy "antigone", chekhovWeight := 9, hidden := false },
      { id := "royal_edict", name := "Creon's Brass Edict", holder := .heldBy "creon", chekhovWeight := 8, hidden := false },
      { id := "tomb_seal", name := "Iron Vault Seal", holder := .atLoc "tomb", chekhovWeight := 7, hidden := false }
    ]
    facts := [
      ("polynices_buried", false),
      ("edict_unjust", true),
      ("city_mourns_antigone", true),
      ("civic_mourning_rite", false)
    ]
  }
  inner := {
    beliefs := [
      { agent := "antigone", factId := "polynices_buried", value := false },
      { agent := "antigone", factId := "edict_unjust", value := true },
      { agent := "creon", factId := "polynices_buried", value := false },
      { agent := "creon", factId := "edict_unjust", value := false },
      { agent := "creon", factId := "city_mourns_antigone", value := false },
      { agent := "ismene", factId := "edict_unjust", value := true },
      { agent := "haemon", factId := "edict_unjust", value := true },
      { agent := "haemon", factId := "city_mourns_antigone", value := true }
    ]
    metaBeliefs := [
      { holder := "creon", subject := "haemon", factId := "edict_unjust", value := false },
      { holder := "creon", subject := "ismene", factId := "edict_unjust", value := false },
      { holder := "antigone", subject := "creon", factId := "edict_unjust", value := false }
    ]
    vows := [
      { id := "v_antigone_divine", agent := "antigone", kind := .obeyLaw "divine_kinship",
        label := "Antigone must uphold the Unwritten Divine Law of Kinship" },
      { id := "v_creon_state", agent := "creon", kind := .obeyLaw "state_edict",
        label := "Creon must uphold the Edict of the Polis" },
      { id := "v_ismene_state", agent := "ismene", kind := .obeyLaw "state_edict",
        label := "Ismene will not defy the State Edict" },
      { id := "v_haemon_love", agent := "haemon", kind := .neverBetray "antigone",
        label := "Haemon will never betray Antigone" },
      { id := "v_creon_kin", agent := "creon", kind := .neverBetray "haemon",
        label := "Creon's kinship oath to his son Haemon" }
    ]
    goals := [
      { agent := "antigone", kind := .lawDefied "state_edict", label := "Antigone defies Creon's Edict to bury Polynices" },
      { agent := "creon", kind := .lawEnforced "state_edict", label := "Creon enforces the Sovereign Edict" },
      { agent := "haemon", kind := .agentKnows "creon" "city_mourns_antigone" true, label := "Make Creon see the city's mourning" }
    ]
  }
  extra := {
    relations := [
      { src := "antigone", dst := "creon", trust := -3, desire := 0, suspicion := 4, debt := 0 },
      { src := "creon", dst := "antigone", trust := -2, desire := 0, suspicion := 3, debt := 0 },
      { src := "haemon", dst := "antigone", trust := 5, desire := 5, suspicion := 0, debt := 1 },
      { src := "haemon", dst := "creon", trust := 3, desire := 0, suspicion := 1, debt := 3 },
      { src := "creon", dst := "haemon", trust := 4, desire := 0, suspicion := 0, debt := 1 },
      { src := "antigone", dst := "ismene", trust := 2, desire := 0, suspicion := 1, debt := 2 }
    ]
    laws := [
      { id := "state_edict", name := "State Edict: No Burial for Polynices", enforcer := "creon",
        forbiddenFact := "polynices_buried", active := true },
      { id := "divine_kinship", name := "Divine Law of Kinship Burial", enforcer := "antigone",
        forbiddenFact := "edict_unjust", active := true }
    ]
    oppositions := [
      { id := "polis_oikos", poleA := "Law of the Polis (State)", poleB := "Law of the Oikos (Kinship)", tension := 6 },
      { id := "living_dead", poleA := "Order of the Living", poleB := "Obligation to the Dead", tension := 5 }
    ]
    supplements := []
  }
}

/-- Tragic proof trace: Antigone defies the Edict with sacred dust, confronts Creon at the Palace,
    Haemon confesses the city's secret mourning, and Creon enforces the Edict — locking the system in Aporia. -/
def antigoneTragicActions : List Action := [
  .useChekhov "antigone" "funeral_dust" "antigone" "polynices_buried",
  .defyLaw "antigone" "state_edict",
  .move "antigone" "palace",
  .confess "haemon" "creon" "city_mourns_antigone",
  .enforceLaw "creon" "state_edict" "antigone"
]

def antigoneTragicEnd : WorldState :=
  match execActions antigoneInit antigoneTragicActions with
  | some s => s
  | none => antigoneInit

/-- **Machine-Checked Tragedy Theorem:**
    Antigone's tragic collision is a valid `PlotProof` AND formally enters `inAporia = true`. -/
theorem antigone_tragic_aporia_reachable :
    PlotProof antigoneInit antigoneTragicActions antigoneTragicEnd
    ∧ inAporia antigoneTragicEnd = true := by
  refine ⟨?_, ?_⟩
  · apply plotProof_by_decide
    decide
  · decide

/-- Alternate Derridean branch: at the peak of Aporia, Haemon introduces a *Supplement*
    ("Rite of Civic Mourning") that deconstructs the Polis/Oikos binary and suspends the deadlocked Edict! -/
def antigoneSupplementActions : List Action :=
  antigoneTragicActions ++ [
    .supplement "haemon" "state_edict" "Rite of Civic Mourning" "civic_mourning_rite"
  ]

def antigoneSupplementEnd : WorldState :=
  match execActions antigoneInit antigoneSupplementActions with
  | some s => s
  | none => antigoneInit

/-- **Machine-Checked Derridean Supplement Theorem:**
    From the deadlocked tragic Aporia, a Derridean Supplement is legally derivable,
    deactivates the deadlocked edict, and inverts the Polis/Oikos opposition. -/
theorem antigone_supplement_escape :
    PlotProof antigoneInit antigoneSupplementActions antigoneSupplementEnd
    ∧ (getLaw antigoneSupplementEnd.extra "state_edict").map (·.active) = some false
    ∧ leviStraussInversion antigoneInit antigoneSupplementEnd = true := by
  refine ⟨?_, ?_, ?_⟩
  · apply plotProof_by_decide
    decide
  · decide
  · decide

end Wonder.Worlds
