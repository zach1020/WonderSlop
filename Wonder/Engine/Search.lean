import Wonder.Core.Theorems
import Wonder.Worlds.PurloinedLetter
import Wonder.Worlds.Antigone
import Wonder.Worlds.NoirChamber

namespace Wonder.Engine

/-! ## Candidate Action Generation & Dramatic Energy Functional -/

/-- Human-readable summary of a single inference rule action. -/
def describeAction (s : WorldState) (act : Action) : String :=
  let aName (id : String) : String :=
    match s.agents.find? (fun a => a.id == id) with
    | some a => a.name
    | none => id
  let lName (id : String) : String :=
    match s.env.locations.find? (fun l => l.id == id) with
    | some l => l.name
    | none => id
  let iName (id : String) : String :=
    match s.env.items.find? (fun i => i.id == id) with
    | some i => i.name
    | none => id
  let fName (id : String) : String :=
    match s.factDefs.find? (fun f => f.id == id) with
    | some f => f.label
    | none => id
  let lawName (id : String) : String :=
    match s.extra.laws.find? (fun l => l.id == id) with
    | some l => l.name
    | none => id
  match act with
  | .move a loc => s!"{aName a} moves to {lName loc}"
  | .take a it => s!"{aName a} claims {iName it}"
  | .swap a v t p => s!"{aName a} covertly swaps {aName v}'s {iName t} for {iName p}"
  | .useChekhov a it tgt fid =>
      if a == tgt then s!"{aName a} deploys {iName it} ({fName fid})"
      else s!"{aName a} deploys {iName it} on {aName tgt} ({fName fid})"
  | .observe a fid => s!"{aName a} observes: {fName fid}"
  | .deduce a subj fid => s!"{aName a} models {aName subj}'s mind on: {fName fid}"
  | .confess a l fid => s!"{aName a} confesses to {aName l}: {fName fid}"
  | .deceive a v fid val =>
      let polarity := if val then "true" else "false"
      s!"{aName a} deceives {aName v} into believing ({polarity}): {fName fid}"
  | .realize a fid => s!"ANAGNORISIS — {aName a} shatters false belief: {fName fid}"
  | .defyLaw a lid => s!"{aName a} openly defies [{lawName lid}]"
  | .enforceLaw a lid tgt => s!"{aName a} enforces [{lawName lid}] against {aName tgt}"
  | .forgePact a p => s!"{aName a} and {aName p} forge a binding pact"
  | .betray a v => s!"PERIPETEIA — {aName a} betrays {aName v}"
  | .supplement a lid label _ => s!"DERRIDEAN SUPPLEMENT — {aName a} reframes [{lawName lid}] via «{label}»"

/-- Generates all structurally meaningful candidate actions in state `s`
    (both legal and interestingly blocked ones, so we can report why plot holes were stopped). -/
def candidateActions (s : WorldState) : List Action :=
  let agentIds := s.agents.map (·.id)
  let locIds := s.env.locations.map (·.id)
  let factIds := s.factDefs.map (·.id)
  let lawIds := s.extra.laws.map (·.id)

  -- 1. Environment: moves (only to adjacent different locations)
  let moves : List Action :=
    agentIds.flatMap (fun a =>
      match getAgentLoc s.env a with
      | none => []
      | some cur =>
          locIds.filterMap (fun l =>
            if l != cur && connected s.env cur l then some (.move a l) else none))

  -- 2. Environment: take items at same location
  let takes : List Action :=
    agentIds.flatMap (fun a =>
      match getAgentLoc s.env a with
      | none => []
      | some cur =>
          s.env.items.filterMap (fun it =>
            if it.holder == .atLoc cur then some (.take a it.id) else none))

  -- 3. Environment: linear swap between co-located holders
  let swaps : List Action :=
    agentIds.flatMap (fun a =>
      let heldByA := s.env.items.filter (fun it => it.holder == .heldBy a)
      agentIds.flatMap (fun v =>
        if a == v || !colocated s.env a v then []
        else
          let heldByV := s.env.items.filter (fun it => it.holder == .heldBy v)
          heldByV.flatMap (fun itV =>
            heldByA.map (fun itA => .swap a v itV.id itA.id))))

  -- 4. Environment: Chekhov item deployments against false facts
  let chekhovs : List Action :=
    agentIds.flatMap (fun a =>
      let heldByA := s.env.items.filter (fun it => it.holder == .heldBy a && it.chekhovWeight >= 7)
      let falseFacts := s.env.facts.filterMap (fun p => if !p.2 then some p.1 else none)
      heldByA.flatMap (fun it =>
        falseFacts.map (fun fid => .useChekhov a it.id a fid)))

  -- 5. Inner-Thought: observe, deduce, confess, deceive, realize
  let observes : List Action :=
    agentIds.flatMap (fun a =>
      factIds.filterMap (fun fid =>
        match getFact s.env fid with
        | some realVal =>
            if getBelief s.inner a fid != some realVal then some (.observe a fid) else none
        | none => none))

  let deduces : List Action :=
    agentIds.flatMap (fun a =>
      agentIds.flatMap (fun subj =>
        if a == subj then []
        else
          factIds.filterMap (fun fid =>
            match getBelief s.inner subj fid with
            | some sv =>
                if getMetaBelief s.inner a subj fid != some sv then some (.deduce a subj fid) else none
            | none => none)))

  let confesses : List Action :=
    agentIds.flatMap (fun a =>
      agentIds.flatMap (fun l =>
        if a == l || !colocated s.env a l then []
        else
          factIds.filterMap (fun fid =>
            match getBelief s.inner a fid with
            | some av =>
                if getBelief s.inner l fid != some av then some (.confess a l fid) else none
            | none => none)))

  let deceives : List Action :=
    agentIds.flatMap (fun a =>
      agentIds.flatMap (fun v =>
        if a == v || !colocated s.env a v then []
        else
          factIds.filterMap (fun fid =>
            match getFact s.env fid with
            | some realVal =>
                let falseVal := !realVal
                if getBelief s.inner v fid != some falseVal then some (.deceive a v fid falseVal) else none
            | none => none)))

  let realizes : List Action :=
    agentIds.flatMap (fun a =>
      factIds.filterMap (fun fid =>
        match getFact s.env fid, getBelief s.inner a fid with
        | some rv, some bv => if rv != bv then some (.realize a fid) else none
        | _, _ => none))

  -- 6. Extra-Thought: defyLaw, enforceLaw, forgePact, betray
  let defies : List Action :=
    agentIds.flatMap (fun a =>
      lawIds.map (fun lid => .defyLaw a lid))

  let enforces : List Action :=
    agentIds.flatMap (fun a =>
      lawIds.flatMap (fun lid =>
        agentIds.filterMap (fun tgt =>
          if a != tgt && colocated s.env a tgt then some (.enforceLaw a lid tgt) else none)))

  let pacts : List Action :=
    agentIds.flatMap (fun a =>
      agentIds.filterMap (fun p =>
        if a < p && colocated s.env a p then some (.forgePact a p) else none))

  let betrays : List Action :=
    agentIds.flatMap (fun a =>
      agentIds.filterMap (fun v =>
        if a != v then some (.betray a v) else none))

  -- 7. Derridean Supplement: reframe an active law under Aporia / high tension
  let supplements : List Action :=
    if !s.allowSupplements then []
    else
      let activeLaws := s.extra.laws.filter (·.active)
      let mediators := s.agents.filter (fun ag =>
        activeLaws.all (fun l => l.enforcer != ag.id))
      let actors := if mediators.isEmpty then s.agents else mediators
      actors.flatMap (fun ag =>
        activeLaws.map (fun l =>
          .supplement ag.id l.id s!"Deconstruct {l.name}" s!"reframed_{l.id}"))

  swaps ++ chekhovs ++ defies ++ enforces ++ realizes ++ betrays ++
  confesses ++ deceives ++ observes ++ deduces ++ takes ++ pacts ++ supplements ++ moves

/-- Legal next actions from state `s`. -/
def legalActions (s : WorldState) : List Action :=
  (candidateActions s).filter (legalAction s)

/-- Interesting blocked actions (specifically blocked by an inviolable vow or symbolic constraint,
    filtered to keep the UI inspector crisp and illuminating). -/
structure BlockedMove where
  action : Action
  description : String
  reason : String
  vowBlocked : Bool
  deriving Repr

def blockedMoves (s : WorldState) : List BlockedMove :=
  let raw := (candidateActions s).filterMap (fun act =>
    match checkActionBlocked s act with
    | none => none
    | some reason =>
        let isVow := violatesActiveVow s act
        -- Keep all vow-blocked moves + interesting symbolic/supplement blocks (skip mundane "already at loc")
        if isVow || act.plane == .extra || act.plane == .supplement then
          some {
            action := act
            description := describeAction s act
            reason := reason
            vowBlocked := isVow
          }
        else none)
  -- Prioritize vow-blocked moves first and cap at 14 for clean UI display
  let vowFirst := raw.filter (·.vowBlocked) ++ raw.filter (fun b => !b.vowBlocked)
  vowFirst.take 14

/-! ## Dramatic Energy Functional & Proof-Tree Beam Search -/

/-- Structural badges detected on a beat transition `s → s'`. -/
def beatTags (s s' : WorldState) (act : Action) : List String :=
  let t1 := match act with
    | .realize .. => ["ANAGNORISIS"]
    | .betray .. => ["PERIPETEIA"]
    | .swap .. => ["SIGNIFIER SWAP"]
    | .useChekhov .. => ["CHEKHOV PAYOFF"]
    | .defyLaw .. => ["SYMBOLIC RUPTURE"]
    | .enforceLaw .. => ["SOVEREIGN FORCE"]
    | .supplement .. => ["DERRIDEAN SUPPLEMENT"]
    | .deceive .. => ["IRONY SPIKE"]
    | .deduce .. => ["THEORY OF MIND"]
    | _ => []
  let t2 := if !inAporia s && inAporia s' then ["APORIA TRIGGERED"] else []
  let t3 := if dramaticIrony s' > dramaticIrony s + 1 then ["IRONY RISING"]
            else if dramaticIrony s' + 2 <= dramaticIrony s then ["VEIL LIFTED"]
            else []
  t1 ++ t2 ++ t3

/-- Scores the dramatic novelty / surprise / structural weight of a single beat. -/
def beatEnergy (s s' : WorldState) (act : Action) : Int :=
  let base : Int :=
    match act with
    | .swap .. => 18
    | .useChekhov .. => 17
    | .defyLaw .. => 16
    | .enforceLaw .. => 15
    | .realize .. => 15
    | .betray .. => 15
    | .supplement .. => 19
    | .confess .. => 11
    | .deceive .. => 12
    | .observe .. => 9
    | .deduce .. => 8
    | .take .. => 7
    | .forgePact .. => 7
    | .move .. => 2
  let ironyDelta : Int := (dramaticIrony s' : Int) - (dramaticIrony s : Int)
  let ironyImpact : Int :=
    if ironyDelta > 0 then ironyDelta * 2
    else if ironyDelta < 0 then (-ironyDelta) * 2 -- unveiling irony (anagnorisis) is also thrilling!
    else 0
  let aporiaSwing : Int := if !inAporia s && inAporia s' then 12 else 0
  let goalDelta : Int := ((satisfiedGoalsCount s' : Int) - (satisfiedGoalsCount s : Int)) * 8
  base + ironyImpact + aporiaSwing + goalDelta

structure BeatRecord where
  stepIndex : Nat
  action : Action
  description : String
  plane : Plane
  energy : Int
  tags : List String
  stateAfter : WorldState
  deriving Repr

structure PlotCandidate where
  id : String
  title : String
  archetype : String
  totalScore : Int
  finalState : WorldState
  beats : List BeatRecord
  badges : List String
  verified : Bool
  deriving Repr

/-- Classifies the emergent genre / structural archetype of a completed plot proof. -/
def classifyPlot (s0 : WorldState) (beats : List BeatRecord) (sN : WorldState) : (String × String × List String) :=
  let hasSupplement := !sN.extra.supplements.isEmpty
  let hasAporia := inAporia sN || beats.any (fun b => inAporia b.stateAfter)
  let hasInversion := leviStraussInversion s0 sN
  let hasAnagnorisis := beats.any (fun b => match b.action with | .realize .. => true | _ => false)
  let hasBetrayal := beats.any (fun b => match b.action with | .betray .. => true | _ => false)
  let hasChekhov := consumedChekhovPayoff sN > 0
  let hasSwap := beats.any (fun b => match b.action with | .swap .. => true | _ => false)

  let badges :=
    ["LEAN VERIFIED"] ++
    (if hasInversion then ["LÉVI-STRAUSS INVERSION"] else []) ++
    (if hasAporia then ["TRAGIC APORIA"] else []) ++
    (if hasSupplement then ["DERRIDEAN SUPPLEMENT"] else []) ++
    (if hasAnagnorisis then ["ANAGNORISIS"] else []) ++
    (if hasBetrayal then ["PERIPETEIA"] else []) ++
    (if hasChekhov then ["CHEKHOV PAYOFF"] else []) ++
    (if hasSwap then ["FLOATING SIGNIFIER"] else [])

  if hasSupplement then
    ("The Supplement's Reframe", "Post-Structural Resolution", badges)
  else if hasAporia && hasBetrayal then
    ("The Fractured Oath", "High Tragedy", badges)
  else if hasAporia then
    ("Inevitable Aporia", "Structural Tragedy", badges)
  else if hasSwap && hasInversion then
    ("The Inverted Gaze", "Structuralist Caper", badges)
  else if hasAnagnorisis && hasBetrayal then
    ("The Shattered Alibi", "Noir Reversal", badges)
  else if hasInversion then
    ("Chiasmus in the Matrix", "Lévi-Strauss Inversion", badges)
  else
    ("Emergent Proof Trace", "Formal Chamber Drama", badges)

structure SearchNode where
  state : WorldState
  beats : List BeatRecord
  score : Int
  lastActor : String
  usedKinds : List String
  deriving Repr

def sortNodesDesc (nodes : List SearchNode) : List SearchNode :=
  nodes.mergeSort (fun a b => a.score >= b.score)

/-- Deduplicates search frontier by structural signature (locations + item holders + beliefs count + laws + supplements)
    so the beam explores genuinely diverse plots rather than trivial permutations! -/
def stateSignature (s : WorldState) : String :=
  let locs := String.intercalate "," (s.env.agentLocs.map (fun p => s!"{p.1}:{p.2}"))
  let items := String.intercalate "," (s.env.items.map (fun i =>
    match i.holder with
    | .atLoc l => s!"{i.id}@{l}"
    | .heldBy a => s!"{i.id}:{a}"
    | .consumed a => s!"{i.id}!{a}"))
  let laws := String.intercalate "," (s.extra.laws.map (fun l => s!"{l.id}:{l.active}:{l.defied}:{l.enforced}"))
  let sups := toString s.extra.supplements.length
  let iron := toString (dramaticIrony s)
  s!"{locs}|{items}|{laws}|{sups}|{iron}"

def dedupFrontier (nodes : List SearchNode) : List SearchNode :=
  let rec go (seen : List String) (acc : List SearchNode) : List SearchNode → List SearchNode
    | [] => acc.reverse
    | n :: rest =>
        let sig := stateSignature n.state
        if seen.contains sig then go seen acc rest
        else go (sig :: seen) (n :: acc) rest
  go [] [] nodes

/-- Runs bounded beam search over strictly Lean-legal `Step` transitions from `s0`,
    returning up to `topK` diverse, machine-verified `PlotCandidate`s. -/
def searchPlots (s0 : WorldState) (depth : Nat := 5) (beamWidth : Nat := 18) (topK : Nat := 5) : List PlotCandidate :=
  let clampedDepth := if depth == 0 then 1 else if depth > 8 then 8 else depth
  let clampedBeam := if beamWidth < 4 then 4 else if beamWidth > 40 then 40 else beamWidth
  let initNode : SearchNode := {
    state := s0
    beats := []
    score := 0
    lastActor := ""
    usedKinds := []
  }

  let rec loop (d : Nat) (frontier : List SearchNode) : List SearchNode :=
    match d with
    | 0 => frontier
    | d' + 1 =>
        let expanded : List SearchNode :=
          frontier.flatMap (fun node =>
            let legals := legalActions node.state
            -- Prune immediately redundant back-and-forth moves
            let filtered := legals.filter (fun act =>
              match act, node.beats.getLast? with
              | .move a _, some prev =>
                  match prev.action with
                  | .move pa _ => pa != a
                  | _ => true
              | _, _ => true)
            let scoredChildren := filtered.map (fun act =>
              let s' := applyAction node.state act
              let e := beatEnergy node.state s' act
              -- Encourage multi-character interplay & diverse action types
              let varietyBonus : Int :=
                (if act.actor != node.lastActor then 4 else 0) +
                (if !node.usedKinds.contains act.kindName then 5 else -2)
              let beat : BeatRecord := {
                stepIndex := s'.step
                action := act
                description := describeAction node.state act
                plane := act.plane
                energy := e
                tags := beatTags node.state s' act
                stateAfter := s'
              }
              {
                state := s'
                beats := node.beats ++ [beat]
                score := node.score + e + varietyBonus
                lastActor := act.actor
                usedKinds := act.kindName :: node.usedKinds
              })
            (sortNodesDesc scoredChildren).take 6)
        if expanded.isEmpty then frontier
        else
          let nextFrontier := (dedupFrontier (sortNodesDesc expanded)).take clampedBeam
          loop d' nextFrontier

  let finalNodes := loop clampedDepth [initNode]
  -- Add terminal structural bonuses (Lévi-Strauss inversion, Aporia, Chekhov payoff, goals)
  let rescored := finalNodes.map (fun n =>
    let bonus : Int :=
      (if leviStraussInversion s0 n.state then 16 else 0) +
      (if inAporia n.state then 12 else 0) +
      (if !n.state.extra.supplements.isEmpty then 14 else 0) +
      (consumedChekhovPayoff n.state : Int) +
      ((satisfiedGoalsCount n.state : Int) * 6)
    { n with score := n.score + bonus })
  -- Diversify topK so we don't return 4 near-identical variations of the exact same opening beat
  let sortedAll := dedupFrontier (sortNodesDesc rescored)
  let rec pickDiverse (seenFirst : List String) (acc : List SearchNode) (remaining : Nat) : List SearchNode → List SearchNode
    | [] => acc.reverse
    | n :: rest =>
        if remaining == 0 then acc.reverse
        else
          let firstKey :=
            match n.beats.head? with
            | some b => s!"{b.action.actor}:{b.action.kindName}:{b.stateAfter.extra.supplements.isEmpty}"
            | none => "empty"
          if seenFirst.contains firstKey then
            pickDiverse seenFirst acc remaining rest
          else
            pickDiverse (firstKey :: seenFirst) (n :: acc) (remaining - 1) rest
  let diverse := pickDiverse [] [] topK sortedAll
  let ranked :=
    if diverse.length >= topK then diverse
    else (diverse ++ sortedAll.filter (fun n => !(diverse.any (fun d => stateSignature d.state == stateSignature n.state)))).take topK

  -- Pick diverse topK candidates and double-check each trace via `execActions` (guaranteed by `plotProof_of_exec`!)
  let indexed := ranked.zipIdx
  indexed.map (fun (n, idx) =>
    let acts := n.beats.map (·.action)
    let isVerified := (execActions s0 acts) == some n.state
    let (title, archetype, badges) := classifyPlot s0 n.beats n.state
    {
      id := s!"plot_{idx + 1}"
      title := title
      archetype := archetype
      totalScore := n.score
      finalState := n.state
      beats := n.beats
      badges := badges
      verified := isVerified
    })

/-! ## World Registry & Canonical Plot Builder -/

structure WorldEntry where
  id : String
  name : String
  subtitle : String
  philosophicalFrame : String
  initialState : WorldState
  canonicalActions : List Action
  canonicalTitle : String

def allWorlds : List WorldEntry := [
  {
    id := "purloined-letter"
    name := "The Purloined Letter"
    subtitle := "Poe / Lacan / Derrida — Floating Signifier & 3D Epistemic Gaze"
    philosophicalFrame := "Closed chamber drama driven by who sees whom seeing what, linear conservation of the Letter, and Lévi-Straussian role inversion."
    initialState := Wonder.Worlds.purloinedLetterInit
    canonicalActions := Wonder.Worlds.purloinedCanonicalActions
    canonicalTitle := "Canonical Proof: The Inverted Gaze (Poe / Lacan)"
  },
  {
    id := "antigone"
    name := "Antigone's Aporia"
    subtitle := "Sophocles / Hegel / Derrida — Clash of Inviolable Laws"
    philosophicalFrame := "Irreconcilable Symbolic Laws (Polis Edict vs. Divine Kinship) collide into formal Aporia—unless a Derridean Supplement reframes the binary."
    initialState := Wonder.Worlds.antigoneInit
    canonicalActions := Wonder.Worlds.antigoneTragicActions
    canonicalTitle := "Canonical Proof: Tragic Aporia (Sophocles)"
  },
  {
    id := "glass-alibi"
    name := "The Glass Alibi"
    subtitle := "Original Neo-Noir Sandbox — Counterfactual Axiom Lab"
    philosophicalFrame := "Asymmetric 2nd-order Theory of Mind, three linear Chekhov resources, an Archive Silence law, and branching betrayal/revelation proofs."
    initialState := Wonder.Worlds.noirChamberInit
    canonicalActions := Wonder.Worlds.noirCanonicalActions
    canonicalTitle := "Canonical Proof: The Shattered Alibi"
  }
]

def findWorld (worldId : String) : Option WorldEntry :=
  allWorlds.find? (fun w => w.id == worldId)

/-- Replays a list of actions into a `PlotCandidate` (verifying every step with `execActions`). -/
def buildPlotFromActions (s0 : WorldState) (id title : String) (acts : List Action) : Option PlotCandidate :=
  let rec replay (cur : WorldState) (acc : List BeatRecord) (score : Int) : List Action → Option (WorldState × List BeatRecord × Int)
    | [] => some (cur, acc.reverse, score)
    | act :: rest =>
        if legalAction cur act then
          let s' := applyAction cur act
          let e := beatEnergy cur s' act
          let beat : BeatRecord := {
            stepIndex := s'.step
            action := act
            description := describeAction cur act
            plane := act.plane
            energy := e
            tags := beatTags cur s' act
            stateAfter := s'
          }
          replay s' (beat :: acc) (score + e) rest
        else
          none
  match replay s0 [] 0 acts with
  | none => none
  | some (sN, beats, score) =>
      let (_, archetype, badges) := classifyPlot s0 beats sN
      let verified := execActions s0 acts == some sN
      some {
        id := id
        title := title
        archetype := archetype
        totalScore := score + (if leviStraussInversion s0 sN then 16 else 0) + (if inAporia sN then 12 else 0)
        finalState := sN
        beats := beats
        badges := badges
        verified := verified
      }

/-! ## Counterfactual Mutation Operators (Applied Before Search / Replay) -/

inductive Mutation where
  | toggleVow (vowId : String) (active : Bool)
  | setBelief (agent : String) (factId : String) (val : Bool)
  | setRelationTrust (src : String) (dst : String) (trust : Int)
  | setAllowSupplements (allow : Bool)
  | toggleLaw (lawId : String) (active : Bool)
  deriving Repr

def applyMutation (s : WorldState) (m : Mutation) : WorldState :=
  match m with
  | .toggleVow vid active =>
      { s with inner := { s.inner with vows := s.inner.vows.map (fun v => if v.id == vid then { v with active := active } else v) } }
  | .setBelief ag fid val =>
      { s with inner := setBelief s.inner ag fid val }
  | .setRelationTrust src dst tr =>
      { s with extra := updateRelation s.extra src dst (fun r => { r with trust := tr }) }
  | .setAllowSupplements allow =>
      { s with allowSupplements := allow }
  | .toggleLaw lid active =>
      { s with extra := updateLaw s.extra lid (fun l => { l with active := active }) }

def applyMutations (s : WorldState) (ms : List Mutation) : WorldState :=
  ms.foldl applyMutation s

end Wonder.Engine
