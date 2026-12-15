import Wonder.Core.Theorems

namespace Wonder.Worlds

/-- World 3: *The Glass Alibi* — Original Neo-Noir / Sci-Fi Chamber Drama designed for live
    counterfactual play in the Wonder Engine Lab. Packed with asymmetric 2nd-order beliefs,
    three linear Chekhov resources, an archive silence law, and multiple emergent endings. -/
def noirChamberInit : WorldState := {
  step := 0
  allowSupplements := true
  agents := [
    { id := "detective", name := "Inspector Vance", archetype := "Truth Seeker" },
    { id := "archivist", name := "Dr. Mora", archetype := "Keeper of Secrets" },
    { id := "heir", name := "Julian Thorne", archetype := "Usurper Heir" },
    { id := "oracle", name := "The Mirror", archetype := "Silent Witness" }
  ]
  factDefs := [
    { id := "founder_murdered", label := "The Founder was poisoned, not felled by illness", locHint := "vault" },
    { id := "will_is_forged", label := "The Testament in the vault is a forgery", locHint := "archive" },
    { id := "heir_framed_archivist", label := "Julian planted evidence to frame Dr. Mora", locHint := "conservatory" },
    { id := "open_ledger", label := "The Glass Ledger publishes every shadow debt", locHint := "archive" }
  ]
  env := {
    locations := [
      { id := "archive", name := "Glass Archive" },
      { id := "conservatory", name := "Rain Conservatory" },
      { id := "vault", name := "Sub-Level Vault" }
    ]
    edges := [
      ("archive", "conservatory"),
      ("archive", "vault"),
      ("conservatory", "vault")
    ]
    agentLocs := [
      ("detective", "conservatory"),
      ("archivist", "archive"),
      ("heir", "conservatory"),
      ("oracle", "archive")
    ]
    items := [
      { id := "cipher_key", name := "Obsidian Cipher Key", holder := .heldBy "archivist", chekhovWeight := 8, hidden := false },
      { id := "forged_will", name := "Counterfeit Testament", holder := .heldBy "heir", chekhovWeight := 9, hidden := true },
      { id := "poison_vial", name := "Unlabeled Ampoule", holder := .atLoc "conservatory", chekhovWeight := 10, hidden := false }
    ]
    facts := [
      ("founder_murdered", true),
      ("will_is_forged", true),
      ("heir_framed_archivist", true),
      ("open_ledger", false)
    ]
  }
  inner := {
    beliefs := [
      { agent := "detective", factId := "founder_murdered", value := false },
      { agent := "detective", factId := "will_is_forged", value := false },
      { agent := "detective", factId := "heir_framed_archivist", value := false },
      { agent := "archivist", factId := "will_is_forged", value := true },
      { agent := "archivist", factId := "founder_murdered", value := true },
      { agent := "heir", factId := "will_is_forged", value := true },
      { agent := "heir", factId := "founder_murdered", value := true },
      { agent := "heir", factId := "heir_framed_archivist", value := true },
      { agent := "oracle", factId := "heir_framed_archivist", value := true },
      { agent := "oracle", factId := "will_is_forged", value := true }
    ]
    metaBeliefs := [
      { holder := "heir", subject := "detective", factId := "founder_murdered", value := false },
      { holder := "heir", subject := "oracle", factId := "heir_framed_archivist", value := false },
      { holder := "archivist", subject := "heir", factId := "will_is_forged", value := false },
      { holder := "detective", subject := "archivist", factId := "will_is_forged", value := false }
    ]
    vows := [
      { id := "v_det_honest", agent := "detective", kind := .neverDeceive "oracle",
        label := "Vance will never deceive The Mirror" },
      { id := "v_det_avenge", agent := "detective", kind := .mustAvenge "founder_murdered",
        label := "Once Vance knows the Founder was murdered, justice becomes inviolable" },
      { id := "v_det_loyal", agent := "detective", kind := .neverBetray "archivist",
        label := "Vance swore an old debt never to betray Dr. Mora" },
      { id := "v_arch_secret", agent := "archivist", kind := .keepSecret "will_is_forged",
        label := "Dr. Mora is sworn not to confess the forged testament" },
      { id := "v_heir_protect", agent := "heir", kind := .protectItem "forged_will",
        label := "Julian will never surrender or destroy the Counterfeit Testament" }
    ]
    goals := [
      { agent := "detective", kind := .agentKnows "detective" "founder_murdered" true, label := "Uncover the Founder's murder" },
      { agent := "detective", kind := .agentKnows "detective" "will_is_forged" true, label := "Expose the forged testament" },
      { agent := "heir", kind := .betrayalOf "archivist", label := "Shatter trust in Dr. Mora" },
      { agent := "oracle", kind := .lawDefied "archive_silence", label := "Break the Oath of the Sealed Archive" }
    ]
  }
  extra := {
    relations := [
      { src := "detective", dst := "archivist", trust := 3, desire := 0, suspicion := 1, debt := 2 },
      { src := "archivist", dst := "detective", trust := 2, desire := 0, suspicion := 2, debt := 1 },
      { src := "detective", dst := "heir", trust := 1, desire := 0, suspicion := 2, debt := 0 },
      { src := "heir", dst := "archivist", trust := -2, desire := 0, suspicion := 4, debt := 3 },
      { src := "archivist", dst := "heir", trust := 1, desire := 0, suspicion := 1, debt := 0 },
      { src := "oracle", dst := "detective", trust := 3, desire := 0, suspicion := 0, debt := 0 }
    ]
    laws := [
      { id := "archive_silence", name := "Oath of the Sealed Archive", enforcer := "archivist",
        forbiddenFact := "will_is_forged", active := true }
    ]
    oppositions := [
      { id := "truth_archive", poleA := "Transparent Memory", poleB := "Sealed Archive", tension := 5 },
      { id := "debt_inheritance", poleA := "Legitimate Inheritance", poleB := "Stolen Bloodline", tension := 4 }
    ]
    supplements := []
  }
}

/-- Canonical twist trace in *The Glass Alibi*:
    Vance takes the poison vial, observes the frame-up, moves to the Archive,
    The Mirror breaks the Archive Silence and confesses the forgery, Vance realizes the murder (Anagnorisis!),
    and Julian betrays Dr. Mora (Peripeteia!). -/
def noirCanonicalActions : List Action := [
  .take "detective" "poison_vial",
  .observe "detective" "heir_framed_archivist",
  .move "detective" "archive",
  .defyLaw "oracle" "archive_silence",
  .confess "oracle" "detective" "will_is_forged",
  .realize "detective" "founder_murdered",
  .betray "heir" "archivist"
]

def noirCanonicalEnd : WorldState :=
  match execActions noirChamberInit noirCanonicalActions with
  | some s => s
  | none => noirChamberInit

/-- **Machine-Checked Noir Twist Theorem:**
    The 7-beat Glass Alibi plot is a valid Lean `PlotProof`, achieves Lévi-Strauss inversion,
    AND triggers Vance's tragic aporia (avenging murder vs. oath to Dr. Mora). -/
theorem noir_chamber_twist_proof :
    PlotProof noirChamberInit noirCanonicalActions noirCanonicalEnd
    ∧ leviStraussInversion noirChamberInit noirCanonicalEnd = true
    ∧ inAporia noirCanonicalEnd = true := by
  refine ⟨?_, ?_, ?_⟩
  · apply plotProof_by_decide
    decide
  · decide
  · decide

end Wonder.Worlds
