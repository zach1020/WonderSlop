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
  | .give a r it => s!"{aName a} hands {iName it} over to {aName r}"
  | .steal a v it => s!"{aName a} covertly steals {iName it} from {aName v}"
  | .hideItem a it loc => s!"{aName a} conceals {iName it} in {lName loc}"
  | .summon a g => s!"{aName a} pulls {aName g} into the room"
  | .sabotage a it fid => s!"{aName a} destroys {iName it}, erasing proof of: {fName fid}"
  | .catalyst _a loc fid lbl => s!"CATALYST ({lName loc}) — {lbl} [{fName fid}]"
  | .eavesdrop a t fid => s!"{aName a} eavesdrops on {aName t} from next door: {fName fid}"
  | .misread a subj fid val =>
      let polarity := if val then "true" else "false"
      s!"MISREAD — {aName a} mistakenly concludes from {aName subj} ({polarity}): {fName fid}"
  | .forgive a o => s!"{aName a} forgives {aName o}, breaking the hostility"
  | .blackmail a v fid => s!"{aName a} leverages a secret against {aName v}: {fName fid}"
  | .exposePublicly a fid => s!"PUBLIC EXPOSURE — {aName a} reveals to everyone present: {fName fid}"
  | .tempt a t fid => s!"{aName a} tempts {aName t} over: {fName fid}"
  | .shareMeal a p => s!"QUIET BREATH — {aName a} and {aName p} share a quiet meal / drink together"
  | .linger a loc => s!"NEGATIVE SPACE — {aName a} lingers in {lName loc}, taking in the stillness"
  | .confideTrivial a l => s!"WARMTH — {aName a} confides an ordinary vulnerability to {aName l}"
  | .supplement a lid label _ => s!"DERRIDEAN SUPPLEMENT — {aName a} reframes [{lawName lid}] via «{label}»"
  | .transmuteVow a _ _ newLbl => s!"VOW METAMORPHOSIS — {aName a} outgrows an old oath under pressure: «{newLbl}»"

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

  -- 7. Expanded Environment, Epistemic, Social & Catalyst Actions
  let gives : List Action :=
    agentIds.flatMap (fun a =>
      let heldByA := s.env.items.filter (fun it => it.holder == .heldBy a)
      agentIds.flatMap (fun r =>
        if a == r || !colocated s.env a r then []
        else heldByA.map (fun it => .give a r it.id)))

  let steals : List Action :=
    agentIds.flatMap (fun a =>
      agentIds.flatMap (fun v =>
        if a == v || !colocated s.env a v then []
        else
          let heldByV := s.env.items.filter (fun it => it.holder == .heldBy v)
          heldByV.map (fun it => .steal a v it.id)))

  let hides : List Action :=
    agentIds.flatMap (fun a =>
      match getAgentLoc s.env a with
      | none => []
      | some cur =>
          let heldByA := s.env.items.filter (fun it => it.holder == .heldBy a)
          heldByA.map (fun it => .hideItem a it.id cur))

  let summons : List Action :=
    agentIds.flatMap (fun a =>
      match getAgentLoc s.env a with
      | none => []
      | some la =>
          agentIds.filterMap (fun g =>
            if a == g then none
            else
              match getAgentLoc s.env g with
              | some lg => if la != lg && connected s.env la lg then some (.summon a g) else none
              | none => none))

  let sabotages : List Action :=
    agentIds.flatMap (fun a =>
      let heldByA := s.env.items.filter (fun it => it.holder == .heldBy a)
      let trueFacts := (s.env.facts.filterMap (fun p => if p.2 then some p.1 else none)).take 2
      heldByA.flatMap (fun it => trueFacts.map (fun fid => .sabotage a it.id fid)))

  let catalysts : List Action :=
    let locLabel (id : String) : String :=
      match s.env.locations.find? (fun l => l.id == id) with
      | some l => l.name
      | none => id
    let falseFacts := (s.env.facts.filterMap (fun p => if !p.2 then some p.1 else none)).take 2
    (agentIds.take 3).flatMap (fun a =>
      match getAgentLoc s.env a with
      | none => []
      | some cur =>
          falseFacts.map (fun fid => .catalyst a cur fid s!"Sudden turn in {locLabel cur}"))

  let eavesdrops : List Action :=
    agentIds.flatMap (fun a =>
      match getAgentLoc s.env a with
      | none => []
      | some la =>
          agentIds.flatMap (fun t =>
            if a == t then []
            else
              match getAgentLoc s.env t with
              | some lt =>
                  if la == lt || !connected s.env la lt then []
                  else
                    factIds.filterMap (fun fid =>
                      match getBelief s.inner t fid with
                      | some tv =>
                          if getBelief s.inner a fid != some tv then some (.eavesdrop a t fid) else none
                      | none => none)
              | none => []))

  let misreads : List Action :=
    agentIds.flatMap (fun a =>
      agentIds.flatMap (fun subj =>
        if a == subj || !colocated s.env a subj then []
        else
          (factIds.take 3).filterMap (fun fid =>
            match getFact s.env fid with
            | some rv =>
                let wrong := !rv
                if getBelief s.inner a fid != some wrong then some (.misread a subj fid wrong) else none
            | none => none)))

  let forgives : List Action :=
    agentIds.flatMap (fun a =>
      agentIds.filterMap (fun o =>
        if a != o && colocated s.env a o then
          let r := getRelation s.extra a o
          if r.trust < 2 || r.suspicion >= 2 then some (.forgive a o) else none
        else none))

  let blackmails : List Action :=
    agentIds.flatMap (fun a =>
      agentIds.flatMap (fun v =>
        if a == v || !colocated s.env a v then []
        else
          factIds.filterMap (fun fid =>
            match getFact s.env fid, getBelief s.inner a fid with
            | some true, some true => some (.blackmail a v fid)
            | _, _ => none)))

  let exposes : List Action :=
    agentIds.flatMap (fun a =>
      match getAgentLoc s.env a with
      | none => []
      | some cur =>
          factIds.filterMap (fun fid =>
            match getBelief s.inner a fid with
            | some av =>
                let hasAudience := s.agents.any (fun ag =>
                  ag.id != a && getAgentLoc s.env ag.id == some cur && getBelief s.inner ag.id fid != some av)
                if hasAudience then some (.exposePublicly a fid) else none
            | none => none))

  let tempts : List Action :=
    agentIds.flatMap (fun a =>
      agentIds.flatMap (fun t =>
        if a == t || !colocated s.env a t then []
        else
          (factIds.take 2).map (fun fid => .tempt a t fid)))

  -- 7b. Negative-Space / Human-Scale Breathing Beats
  let meals : List Action :=
    agentIds.flatMap (fun a =>
      agentIds.filterMap (fun p =>
        if a < p && colocated s.env a p then some (.shareMeal a p) else none))

  let lingers : List Action :=
    (agentIds.take 2).filterMap (fun a =>
      (getAgentLoc s.env a).map (fun loc => .linger a loc))

  let confides : List Action :=
    agentIds.flatMap (fun a =>
      agentIds.filterMap (fun l =>
        if a != l && colocated s.env a l then some (.confideTrivial a l) else none))

  -- 8. Derridean Supplement & Proof-Gated Vow Metamorphosis under Aporia / High Tension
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

  let vowTransmutes : List Action :=
    if !s.allowSupplements then []
    else
      let agentLabel (id : String) : String :=
        match s.agents.find? (fun a => a.id == id) with
        | some a => a.name
        | none => id
      s.inner.vows.filterMap (fun v =>
        if !v.active then none
        else if !(agentInAporia s v.agent || structuralTension s >= 12) then none
        else
          match agentIds.find? (fun x => x != v.agent) with
          | some ally =>
              some (.transmuteVow v.agent v.id (.neverBetray ally) s!"Swear a new loyalty to {agentLabel ally}")
          | none => none)

  swaps ++ chekhovs ++ exposes ++ steals ++ blackmails ++ defies ++ enforces ++ realizes ++ betrays ++
  gives ++ summons ++ eavesdrops ++ misreads ++ forgives ++ tempts ++ hides ++ sabotages ++ catalysts ++
  confesses ++ deceives ++ observes ++ deduces ++ takes ++ pacts ++
  meals ++ confides ++ lingers ++ vowTransmutes ++ supplements ++ moves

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
    | .give .. => ["GENEROUS HANDOFF"]
    | .steal .. => ["COVERT THEFT"]
    | .hideItem .. => ["HIDDEN CACHE"]
    | .summon .. => ["SCENE COLLISION"]
    | .sabotage .. => ["SABOTAGE"]
    | .catalyst .. => ["WORLD CATALYST"]
    | .eavesdrop .. => ["EAVESDROP"]
    | .misread .. => ["COMIC MISREAD"]
    | .forgive .. => ["RECONCILIATION"]
    | .blackmail .. => ["BLACKMAIL"]
    | .exposePublicly .. => ["PUBLIC EXPOSURE"]
    | .tempt .. => ["TEMPTATION"]
    | .shareMeal .. => ["NEGATIVE SPACE", "WARMTH"]
    | .linger .. => ["NEGATIVE SPACE"]
    | .confideTrivial .. => ["NEGATIVE SPACE", "HUMAN CONNECTION"]
    | .transmuteVow .. => ["VOW METAMORPHOSIS"]
    | _ => []
  let t2 := if !inAporia s && inAporia s' then ["APORIA TRIGGERED"] else []
  let t3 := if dramaticIrony s' > dramaticIrony s + 1 then ["IRONY RISING"]
            else if dramaticIrony s' + 2 <= dramaticIrony s then ["VEIL LIFTED"]
            else []
  t1 ++ t2 ++ t3

/-- Deterministic pure hash for seeded stochastic search (`chaos = 0` returns `0`). -/
def actionNoise (seed step : Nat) (tag : String) (chaos : Nat) : Int :=
  if chaos == 0 then 0
  else
    let h0 : Nat := (seed * 2654435761 + step * 40503 + 17) % 2147483647
    let h := tag.toList.foldl (fun acc c => (acc * 131 + c.toNat + 7) % 2147483647) h0
    let span := (chaos * 2) / 5 + 1  -- up to ±20..40 pts at high chaos
    let modVal := h % (span * 2 + 1)
    (modVal : Int) - (span : Int)

/-- Lens-specific bonus weights so each Dramatic Lens explores genuinely different plot shapes! -/
def lensBonus (lens : String) (act : Action) : Int :=
  match lens with
  | "farce" =>
      match act with
      | .misread .. => 14
      | .eavesdrop .. => 13
      | .summon .. => 12
      | .swap .. => 11
      | .hideItem .. => 10
      | .exposePublicly .. => 12
      | .steal .. => 9
      | .deceive .. => 8
      | .defyLaw .. | .enforceLaw .. => -6
      | _ => 0
  | "ensemble" =>
      match act with
      | .summon .. => 14
      | .exposePublicly .. => 14
      | .forgive .. => 11
      | .forgePact .. => 10
      | .tempt .. => 10
      | .blackmail .. => 9
      | .give .. => 9
      | .confess .. => 8
      | .move .. => 6
      | _ => 0
  | "heist" =>
      match act with
      | .steal .. => 14
      | .swap .. => 13
      | .hideItem .. => 12
      | .eavesdrop .. => 11
      | .sabotage .. => 11
      | .deceive .. => 9
      | .useChekhov .. => 10
      | .move .. => 6
      | .forgive .. => -5
      | _ => 0
  | "paranoia" =>
      match act with
      | .eavesdrop .. => 14
      | .deduce .. => 12
      | .misread .. => 11
      | .blackmail .. => 11
      | .deceive .. => 10
      | .observe .. => 9
      | .hideItem .. => 8
      | .forgive .. => -8
      | _ => 0
  | "tragedy" =>
      match act with
      | .defyLaw .. => 12
      | .enforceLaw .. => 12
      | .betray .. => 11
      | .realize .. => 10
      | .sabotage .. => 8
      | .exposePublicly .. => 9
      | .forgive .. => -6
      | _ => 0
  | "redemption" =>
      match act with
      | .forgive .. => 16
      | .confess .. => 13
      | .give .. => 13
      | .forgePact .. => 12
      | .tempt .. => 8
      | .summon .. => 9
      | .supplement .. => 8
      | .betray .. | .blackmail .. | .steal .. => -7
      | _ => 0
  | "absurdist" =>
      match act with
      | .catalyst .. => 16
      | .misread .. => 13
      | .supplement .. => 12
      | .hideItem .. => 11
      | .sabotage .. => 11
      | .summon .. => 10
      | .tempt .. => 9
      | _ => 0
  | _ => 0

/-- Counts how many agents currently share a room with `actor`. -/
def roomOccupancy (s : WorldState) (actor : String) : Nat :=
  match getAgentLoc s.env actor with
  | none => 0
  | some loc => (s.agents.filter (fun ag => getAgentLoc s.env ag.id == some loc)).length

/-- Scores the dramatic novelty / surprise / structural weight of a single beat under a lens. -/
def beatEnergy (s s' : WorldState) (act : Action) (lens : String := "balanced") : Int :=
  let base : Int :=
    match act with
    | .swap .. => 15
    | .useChekhov .. => 15
    | .defyLaw .. => 14
    | .enforceLaw .. => 14
    | .realize .. => 14
    | .betray .. => 14
    | .supplement .. => 15
    | .exposePublicly .. => 16
    | .steal .. => 14
    | .blackmail .. => 14
    | .sabotage .. => 14
    | .catalyst .. => 13
    | .eavesdrop .. => 13
    | .summon .. => 12
    | .give .. => 12
    | .forgive .. => 13
    | .tempt .. => 11
    | .shareMeal .. => 7
    | .linger .. => 5
    | .confideTrivial .. => 7
    | .transmuteVow .. => 18
    | .misread .. => 11
    | .hideItem .. => 10
    | .confess .. => 11
    | .deceive .. => 11
    | .observe .. => 9
    | .deduce .. => 8
    | .take .. => 8
    | .forgePact .. => 10
    | .move .. => 6
  let ironyDelta : Int := (dramaticIrony s' : Int) - (dramaticIrony s : Int)
  let ironyImpact : Int :=
    if ironyDelta > 0 then ironyDelta * 2
    else if ironyDelta < 0 then (-ironyDelta) * 2
    else 0
  let aporiaSwing : Int := if !inAporia s && inAporia s' then 10 else 0
  let goalDelta : Int := ((satisfiedGoalsCount s' : Int) - (satisfiedGoalsCount s : Int)) * 8
  -- Reward spatial convergence (walking into or summoning someone into a populated room!)
  let collisionBonus : Int :=
    match act with
    | .move a _ => if roomOccupancy s' a >= 2 then 6 else 0
    | .summon a _ => if roomOccupancy s' a >= 3 then 7 else 4
    | _ => 0
  base + lensBonus lens act + ironyImpact + aporiaSwing + goalDelta + collisionBonus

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
  let hasExpose := beats.any (fun b => match b.action with | .exposePublicly .. => true | _ => false)
  let hasMisread := beats.any (fun b => match b.action with | .misread .. => true | _ => false)
  let hasForgive := beats.any (fun b => match b.action with | .forgive .. => true | _ => false)
  let hasSteal := beats.any (fun b => match b.action with | .steal .. => true | _ => false)
  let hasCatalyst := beats.any (fun b => match b.action with | .catalyst .. => true | _ => false)

  let badges :=
    ["LEAN VERIFIED"] ++
    (if hasInversion then ["LÉVI-STRAUSS INVERSION"] else []) ++
    (if hasAporia then ["TRAGIC APORIA"] else []) ++
    (if hasSupplement then ["DERRIDEAN SUPPLEMENT"] else []) ++
    (if hasAnagnorisis then ["ANAGNORISIS"] else []) ++
    (if hasBetrayal then ["PERIPETEIA"] else []) ++
    (if hasChekhov then ["CHEKHOV PAYOFF"] else []) ++
    (if hasSwap then ["FLOATING SIGNIFIER"] else []) ++
    (if hasExpose then ["PUBLIC EXPOSURE"] else []) ++
    (if hasMisread then ["COMIC MISREAD"] else []) ++
    (if hasForgive then ["RECONCILIATION"] else []) ++
    (if hasSteal then ["COVERT THEFT"] else []) ++
    (if hasCatalyst then ["WORLD CATALYST"] else [])

  if hasMisread && hasExpose then
    ("The Escalating Misunderstanding", "Comedy of Errors", badges)
  else if hasForgive && !hasBetrayal then
    ("The Unlikely Truce", "Redemption & Reconciliation", badges)
  else if hasSteal && hasInversion then
    ("The Clean Lift", "Heist & Caper", badges)
  else if hasCatalyst && hasExpose then
    ("The Room Breaks Open", "Ensemble Collision", badges)
  else if hasSupplement then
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
    ("Emergent Proof Trace", "Formal Narrative", badges)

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

/-- Target Tension Waveform shaping: rewards quiet negative-space valleys so climaxes land 10× harder! -/
def waveformBonus (waveform : String) (stepIdx totalDepth : Nat) (act : Action) : Int :=
  let isQuiet := match act with
    | .shareMeal .. | .linger .. | .confideTrivial .. | .forgePact .. | .give .. => true
    | _ => false
  let isPeak := match act with
    | .exposePublicly .. | .betray .. | .realize .. | .useChekhov .. | .transmuteVow .. | .supplement .. | .defyLaw .. => true
    | _ => false
  match waveform with
  | "breather" =>
      -- Valley at step 2 and penultimate-2, crescendo on final steps
      if stepIdx == 2 || (totalDepth >= 6 && stepIdx == totalDepth - 2) then
        if isQuiet then 15 else -4
      else if stepIdx >= totalDepth - 1 then
        if isPeak then 10 else 0
      else 0
  | "tragic_arc" =>
      -- Warmth early (steps 1-2), shattering peak at the end
      if stepIdx <= 2 then
        if isQuiet then 14 else 0
      else if stepIdx >= totalDepth - 1 then
        if isPeak then 12 else -3
      else 0
  | "comedy_wave" =>
      -- Rapid oscillation: quiet setup -> escalating misread/exposure
      if stepIdx % 2 == 1 then
        if isQuiet then 8 else 0
      else
        match act with
        | .misread .. | .eavesdrop .. | .exposePublicly .. | .summon .. => 10
        | _ => 0
  | "crescendo" =>
      if stepIdx == 1 && isQuiet then 10
      else if stepIdx == totalDepth && isPeak then 14
      else 0
  | _ => 0

/-- Runs bounded stochastic/lens/waveform-guided beam search over strictly Lean-legal `Step` transitions from `s0`,
    returning up to `topK` diverse, machine-verified `PlotCandidate`s. -/
def searchPlots
    (s0 : WorldState)
    (depth : Nat := 5)
    (beamWidth : Nat := 18)
    (topK : Nat := 5)
    (seed : Nat := 0)
    (chaos : Nat := 0)
    (lens : String := "balanced")
    (requireKinds : List String := [])
    (waveform : String := "flat") : List PlotCandidate :=
  let clampedDepth := if depth == 0 then 1 else if depth > 10 then 10 else depth
  let clampedBeam := if beamWidth < 4 then 4 else if beamWidth > 40 then 40 else beamWidth
  let clampedChaos := if chaos > 100 then 100 else chaos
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
              let e := beatEnergy node.state s' act lens
              let wf := waveformBonus waveform s'.step clampedDepth act
              -- Encourage multi-character interplay & diverse action types
              let varietyBonus : Int :=
                (if act.actor != node.lastActor then 4 else 0) +
                (if !node.usedKinds.contains act.kindName then 6 else -3)
              -- Optional user-blurb structural nudge (e.g. --require forgePact)
              let reqBonus : Int :=
                if requireKinds.contains act.kindName && !node.usedKinds.contains act.kindName then 16 else 0
              -- Seeded controlled novelty / chaos jitter
              let jitter : Int :=
                actionNoise seed s'.step (s!"{node.lastActor}:{act.actor}:{act.kindName}:{describeAction node.state act}") clampedChaos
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
                score := node.score + e + wf + varietyBonus + reqBonus + jitter
                lastActor := act.actor
                usedKinds := act.kindName :: node.usedKinds
              })
            (sortNodesDesc scoredChildren).take 7)
        if expanded.isEmpty then frontier
        else
          let nextFrontier := (dedupFrontier (sortNodesDesc expanded)).take clampedBeam
          loop d' nextFrontier

  let finalNodes := loop clampedDepth [initNode]
  -- Add terminal structural bonuses (weighted by lens!)
  let rescored := finalNodes.map (fun n =>
    let reqSatisfied : Int :=
      (requireKinds.filter (fun rk => n.usedKinds.contains rk)).length * 14
    let lensTerminal : Int :=
      match lens with
      | "farce" =>
          (if n.usedKinds.contains "misread" then 14 else 0) +
          (if n.usedKinds.contains "exposePublicly" then 12 else 0)
      | "redemption" =>
          (if n.usedKinds.contains "forgive" then 16 else 0) +
          (if n.usedKinds.contains "give" then 10 else 0)
      | "ensemble" =>
          (if n.usedKinds.contains "summon" || n.usedKinds.contains "exposePublicly" then 14 else 0)
      | "heist" =>
          (if n.usedKinds.contains "steal" || n.usedKinds.contains "swap" then 14 else 0)
      | _ => 0
    let bonus : Int :=
      (if leviStraussInversion s0 n.state then 12 else 0) +
      (if inAporia n.state && lens != "redemption" && lens != "farce" then 10 else 0) +
      (if !n.state.extra.supplements.isEmpty then 10 else 0) +
      (consumedChekhovPayoff n.state : Int) +
      ((satisfiedGoalsCount n.state : Int) * 6) +
      reqSatisfied + lensTerminal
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

/-- Silent Offscreen World Simulator: runs `ticks` strictly Lean-legal transitions executed ONLY by
    non-excluded (offstage) agents so the world stays alive while the protagonist is elsewhere! -/
def runOffscreenTicks
    (s0 : WorldState)
    (ticks : Nat := 2)
    (excludeAgents : List String := [])
    (seed : Nat := 17)
    (chaos : Nat := 55) : (WorldState × List BeatRecord) :=
  let rec go (remaining : Nat) (cur : WorldState) (acc : List BeatRecord) : (WorldState × List BeatRecord) :=
    match remaining with
    | 0 => (cur, acc.reverse)
    | r + 1 =>
        let legals := (legalActions cur).filter (fun act => !(excludeAgents.contains act.actor))
        if legals.isEmpty then (cur, acc.reverse)
        else
          let scored := legals.map (fun act =>
            let s' := applyAction cur act
            let e := beatEnergy cur s' act "balanced"
            let j := actionNoise seed (s'.step + r * 31) (describeAction cur act) chaos
            (e + j, act, s'))
          let sorted := scored.mergeSort (fun a b => a.1 >= b.1)
          match sorted.head? with
          | none => (cur, acc.reverse)
          | some (e, bestAct, s') =>
              let recBeat : BeatRecord := {
                stepIndex := s'.step
                action := bestAct
                description := describeAction cur bestAct
                plane := bestAct.plane
                energy := e
                tags := "OFFSCREEN TICK" :: beatTags cur s' bestAct
                stateAfter := s'
              }
              go r s' (recBeat :: acc)
  go (if ticks > 6 then 6 else ticks) s0 []

end Wonder.Engine
