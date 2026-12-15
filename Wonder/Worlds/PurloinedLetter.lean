import Wonder.Core.Theorems

namespace Wonder.Worlds

/-- World 1: Edgar Allan Poe's *The Purloined Letter* (Lacan vs. Derrida benchmark).
    A closed chamber drama driven by 3D epistemic sightlines (who sees whom seeing what),
    linear conservation of a floating signifier (`royal_letter`), and Lévi-Straussian role inversion. -/
def purloinedLetterInit : WorldState := {
  step := 0
  allowSupplements := true
  agents := [
    { id := "queen", name := "The Queen", archetype := "Exposed Sovereign" },
    { id := "king", name := "The King", archetype := "Blind Gaze" },
    { id := "minister", name := "Minister D—", archetype := "Subtle Thief" },
    { id := "dupin", name := "Auguste Dupin", archetype := "Structural Analyst" }
  ]
  factDefs := [
    { id := "letter_compromises_queen", label := "The letter compromises the Queen", locHint := "boudoir" },
    { id := "letter_in_plain_sight", label := "The stolen letter hangs in plain sight", locHint := "study" },
    { id := "minister_replaced_letter", label := "The Minister holds only a decoy", locHint := "study" }
  ]
  env := {
    locations := [
      { id := "boudoir", name := "Royal Boudoir" },
      { id := "study", name := "Minister's Study" },
      { id := "salon", name := "Dupin's Salon" }
    ]
    edges := [
      ("boudoir", "study"),
      ("study", "salon"),
      ("boudoir", "salon")
    ]
    agentLocs := [
      ("queen", "boudoir"),
      ("king", "boudoir"),
      ("minister", "boudoir"),
      ("dupin", "salon")
    ]
    items := [
      { id := "royal_letter", name := "The Purloined Letter", holder := .heldBy "queen", chekhovWeight := 10, hidden := false },
      { id := "minister_decoy", name := "Minister's Decoy", holder := .heldBy "minister", chekhovWeight := 4, hidden := true },
      { id := "dupin_facsimile", name := "Dupin's Creusa Facsimile", holder := .heldBy "dupin", chekhovWeight := 7, hidden := true }
    ]
    facts := [
      ("letter_compromises_queen", true),
      ("letter_in_plain_sight", true),
      ("minister_replaced_letter", false)
    ]
  }
  inner := {
    beliefs := [
      { agent := "queen", factId := "letter_compromises_queen", value := true },
      { agent := "king", factId := "letter_compromises_queen", value := false },
      { agent := "minister", factId := "letter_compromises_queen", value := true },
      { agent := "minister", factId := "letter_in_plain_sight", value := true },
      { agent := "dupin", factId := "letter_compromises_queen", value := true },
      { agent := "dupin", factId := "letter_in_plain_sight", value := false },
      { agent := "minister", factId := "minister_replaced_letter", value := false }
    ]
    metaBeliefs := [
      -- The King is blind; the Queen knows the King is blind; Minister thinks Dupin doesn't know where it is.
      { holder := "queen", subject := "king", factId := "letter_compromises_queen", value := false },
      { holder := "minister", subject := "king", factId := "letter_compromises_queen", value := false },
      { holder := "minister", subject := "dupin", factId := "letter_in_plain_sight", value := false },
      { holder := "king", subject := "queen", factId := "letter_compromises_queen", value := false }
    ]
    vows := [
      { id := "v_queen_silence", agent := "queen", kind := .keepSecret "letter_compromises_queen",
        label := "Queen cannot expose the letter before the King" },
      { id := "v_queen_letter", agent := "queen", kind := .protectItem "royal_letter",
        label := "Queen will never willingly surrender or trade away the Royal Letter" },
      { id := "v_king_decorum", agent := "king", kind := .obeyLaw "court_decorum",
        label := "King remains bound by Royal Decorum" },
      { id := "v_dupin_commission", agent := "dupin", kind := .neverBetray "queen",
        label := "Dupin will never betray the Queen's commission" }
    ]
    goals := [
      { agent := "minister", kind := .holdItem "royal_letter", label := "Minister seizes the floating signifier" },
      { agent := "dupin", kind := .holdItem "royal_letter", label := "Dupin recovers the Letter and inverts the gaze" },
      { agent := "queen", kind := .agentKnows "king" "letter_compromises_queen" false, label := "Keep the King blind to the compromise" }
    ]
  }
  extra := {
    relations := [
      { src := "queen", dst := "minister", trust := -2, desire := 0, suspicion := 4, debt := 0 },
      { src := "minister", dst := "queen", trust := -1, desire := 3, suspicion := 2, debt := 0 },
      { src := "queen", dst := "dupin", trust := 3, desire := 0, suspicion := 0, debt := 2 },
      { src := "dupin", dst := "minister", trust := -2, desire := 0, suspicion := 5, debt := 1 },
      { src := "minister", dst := "dupin", trust := 1, desire := 0, suspicion := 1, debt := 0 },
      { src := "king", dst := "queen", trust := 4, desire := 2, suspicion := 0, debt := 0 }
    ]
    laws := [
      { id := "court_decorum", name := "Law of Royal Decorum", enforcer := "king",
        forbiddenFact := "letter_compromises_queen", active := true }
    ]
    oppositions := [
      { id := "gaze_blindness", poleA := "All-Seeing Gaze", poleB := "Structural Blindness", tension := 5 },
      { id := "hidden_plain", poleA := "Hidden Secret", poleB := "Plain Sight", tension := 4 }
    ]
    supplements := []
  }
}

/-- The canonical 5-beat proof trace of *The Purloined Letter*:
    1. Minister swaps the Royal Letter for his decoy right under the King's blind gaze.
    2. Minister retreats to his Study with the stolen signifier.
    3. Dupin enters the Study.
    4. Dupin observes the Letter hanging in plain sight (collapsing his false belief).
    5. Dupin swaps the Royal Letter for his Creusa facsimile — inverting the Minister's gaze into blindness! -/
def purloinedCanonicalActions : List Action := [
  .swap "minister" "queen" "royal_letter" "minister_decoy",
  .move "minister" "study",
  .move "dupin" "study",
  .observe "dupin" "letter_in_plain_sight",
  .swap "dupin" "minister" "royal_letter" "dupin_facsimile"
]

def purloinedCanonicalEnd : WorldState :=
  match execActions purloinedLetterInit purloinedCanonicalActions with
  | some s => s
  | none => purloinedLetterInit

/-- **Machine-Checked World Theorem:**
    The canonical Purloined Letter plot is a valid Lean `PlotProof` term. -/
theorem purloined_letter_canonical_plot :
    PlotProof purloinedLetterInit purloinedCanonicalActions purloinedCanonicalEnd := by
  apply plotProof_by_decide
  decide

/-- **Machine-Checked Structural Theorem:**
    At the end of the canonical trace, Dupin holds the conserved linear `royal_letter`
    AND a Lévi-Strauss structural inversion has occurred. -/
theorem purloined_letter_inversion_verified :
    getItem purloinedCanonicalEnd.env "royal_letter" =
      some { id := "royal_letter", name := "The Purloined Letter", holder := .heldBy "dupin", chekhovWeight := 10, hidden := false }
    ∧ leviStraussInversion purloinedLetterInit purloinedCanonicalEnd = true := by
  decide

end Wonder.Worlds
