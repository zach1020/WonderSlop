import Wonder.Core.Types

namespace Wonder

/-! ## Lookup & Update Helpers -/

def getAgentLoc (env : EnvState) (a : String) : Option String :=
  (env.agentLocs.find? (fun p => p.1 == a)).map Prod.snd

def setAgentLoc (env : EnvState) (a : String) (loc : String) : EnvState :=
  let existsKey := env.agentLocs.any (fun p => p.1 == a)
  let updated :=
    if existsKey then
      env.agentLocs.map (fun p => if p.1 == a then (a, loc) else p)
    else
      env.agentLocs ++ [(a, loc)]
  { env with agentLocs := updated }

def connected (env : EnvState) (l1 l2 : String) : Bool :=
  l1 == l2 || env.edges.any (fun e => (e.1 == l1 && e.2 == l2) || (e.1 == l2 && e.2 == l1))

def colocated (env : EnvState) (a b : String) : Bool :=
  match getAgentLoc env a, getAgentLoc env b with
  | some la, some lb => la == lb
  | _, _ => false

def getItem (env : EnvState) (itemId : String) : Option ItemState :=
  env.items.find? (fun it => it.id == itemId)

def setItemHolder (env : EnvState) (itemId : String) (h : ItemHolder) (unhide : Bool := false) : EnvState :=
  { env with
    items := env.items.map (fun it =>
      if it.id == itemId then
        { it with holder := h, hidden := if unhide then false else it.hidden }
      else it) }

def getFact (env : EnvState) (factId : String) : Option Bool :=
  (env.facts.find? (fun p => p.1 == factId)).map Prod.snd

def setFact (env : EnvState) (factId : String) (val : Bool) : EnvState :=
  let existsKey := env.facts.any (fun p => p.1 == factId)
  let updated :=
    if existsKey then
      env.facts.map (fun p => if p.1 == factId then (factId, val) else p)
    else
      env.facts ++ [(factId, val)]
  { env with facts := updated }

def getBelief (inner : InnerState) (a factId : String) : Option Bool :=
  (inner.beliefs.find? (fun b => b.agent == a && b.factId == factId)).map (·.value)

def setBelief (inner : InnerState) (a factId : String) (val : Bool) : InnerState :=
  let existsKey := inner.beliefs.any (fun b => b.agent == a && b.factId == factId)
  let updated :=
    if existsKey then
      inner.beliefs.map (fun b => if b.agent == a && b.factId == factId then { b with value := val } else b)
    else
      inner.beliefs ++ [{ agent := a, factId := factId, value := val }]
  { inner with beliefs := updated }

def getMetaBelief (inner : InnerState) (holder subject factId : String) : Option Bool :=
  (inner.metaBeliefs.find? (fun m =>
    m.holder == holder && m.subject == subject && m.factId == factId)).map (·.value)

def setMetaBelief (inner : InnerState) (holder subject factId : String) (val : Bool) : InnerState :=
  let existsKey := inner.metaBeliefs.any (fun m =>
    m.holder == holder && m.subject == subject && m.factId == factId)
  let updated :=
    if existsKey then
      inner.metaBeliefs.map (fun m =>
        if m.holder == holder && m.subject == subject && m.factId == factId then
          { m with value := val }
        else m)
    else
      inner.metaBeliefs ++ [{ holder := holder, subject := subject, factId := factId, value := val }]
  { inner with metaBeliefs := updated }

def getRelation (extra : ExtraState) (src dst : String) : Relation :=
  match extra.relations.find? (fun r => r.src == src && r.dst == dst) with
  | some r => r
  | none => { src := src, dst := dst, trust := 0, desire := 0, suspicion := 0, debt := 0 }

def updateRelation (extra : ExtraState) (src dst : String) (f : Relation → Relation) : ExtraState :=
  let existsKey := extra.relations.any (fun r => r.src == src && r.dst == dst)
  let updated :=
    if existsKey then
      extra.relations.map (fun r => if r.src == src && r.dst == dst then f r else r)
    else
      extra.relations ++ [f { src := src, dst := dst, trust := 0, desire := 0, suspicion := 0, debt := 0 }]
  { extra with relations := updated }

def getLaw (extra : ExtraState) (lawId : String) : Option SymbolicLaw :=
  extra.laws.find? (fun l => l.id == lawId)

def updateLaw (extra : ExtraState) (lawId : String) (f : SymbolicLaw → SymbolicLaw) : ExtraState :=
  { extra with laws := extra.laws.map (fun l => if l.id == lawId then f l else l) }

def bumpOppositions (extra : ExtraState) (delta : Int) (invertFlag : Bool := false) : ExtraState :=
  { extra with
    oppositions := extra.oppositions.map (fun op =>
      { op with
        tension := op.tension + delta
        inverted := if invertFlag then !op.inverted else op.inverted }) }

/-! ## Inviolable Vows & Aporia Detection -/

/-- Checks whether a single active Vow forbids a given Action. -/
def vowForbidsAction (v : Vow) (act : Action) : Bool :=
  if !v.active then false
  else
    match v.kind, act with
    | .neverBetray target, .betray actor victim =>
        v.agent == actor && target == victim
    | .neverBetray target, .steal actor victim _ =>
        v.agent == actor && target == victim
    | .neverBetray target, .blackmail actor victim _ =>
        v.agent == actor && target == victim
    | .neverDeceive target, .deceive actor victim _ _ =>
        v.agent == actor && target == victim
    | .keepSecret fId, .confess actor _ f =>
        v.agent == actor && fId == f
    | .keepSecret fId, .exposePublicly actor f =>
        v.agent == actor && fId == f
    | .obeyLaw lId, .defyLaw actor l =>
        v.agent == actor && lId == l
    | .protectItem itId, .swap actor _ taken planted =>
        v.agent == actor && (itId == taken || itId == planted)
    | .protectItem itId, .useChekhov actor it _ _ =>
        v.agent == actor && itId == it
    | .protectItem itId, .give actor _ it =>
        v.agent == actor && itId == it
    | .protectItem itId, .hideItem actor it _ =>
        v.agent == actor && itId == it
    | .protectItem itId, .sabotage actor it _ =>
        v.agent == actor && itId == it
    | _, _ => false

/-- Returns the first active inviolable vow that blocks `act`, if any. -/
def blockingVow (s : WorldState) (act : Action) : Option Vow :=
  s.inner.vows.find? (fun v => vowForbidsAction v act)

def violatesActiveVow (s : WorldState) (act : Action) : Bool :=
  (blockingVow s act).isSome

/-- Formal Aporia Detector:
    An agent is in Aporia (tragic/structural deadlock) when either:
    1. Two active vows directly collide: e.g., `obeyLaw l` vs a symbolic law `l` that is already defied/conflicting, or
       `mustAvenge f` is triggered (agent believes `f = true`) while holding `neverBetray` on someone or while a law forbids the fact, OR
    2. An active `obeyLaw l1` and active `obeyLaw l2` coexist where one law is defied and the other is active (clash of two irreconcilable symbolic orders, e.g. Antigone's divine burial vs. Creon's state edict), OR
    3. High relational/symbolic tension (`>= 6`) with at least one defied law. -/
def agentInAporia (s : WorldState) (a : String) : Bool :=
  let myVows := s.inner.vows.filter (fun v => v.active && v.agent == a)
  let obeyedLaws := myVows.filterMap (fun v => match v.kind with | .obeyLaw lid => some lid | _ => none)
  let lawClash := obeyedLaws.length >= 2 && s.extra.laws.any (fun l => l.defied)
  let avengeTriggered := myVows.any (fun v =>
    match v.kind with
    | .mustAvenge fid => getBelief s.inner a fid == some true
    | _ => false)
  let hasNeverBetray := myVows.any (fun v =>
    match v.kind with
    | .neverBetray _ => true
    | _ => false)
  let avengeClash := avengeTriggered && hasNeverBetray
  let edictVsKinship :=
    s.extra.laws.any (fun l => l.active && l.defied && l.enforcer == a) &&
    myVows.any (fun v => match v.kind with | .neverBetray _ => true | .obeyLaw _ => true | _ => false)
  let forbiddenTruthExposed :=
    s.extra.laws.any (fun l => l.active && getFact s.env l.forbiddenFact == some true) &&
    myVows.any (fun v => match v.kind with | .obeyLaw _ => true | .keepSecret _ => true | _ => false)
  lawClash || avengeClash || edictVsKinship || forbiddenTruthExposed

def aporiaAgents (s : WorldState) : List String :=
  (s.agents.map (·.id)).filter (agentInAporia s)

def inAporia (s : WorldState) : Bool :=
  !(aporiaAgents s).isEmpty

/-! ## Formal Narrative Metrics (Dramatic Irony, Structural Tension, Lévi-Strauss Inversion) -/

/-- Exact Dramatic Irony score:
    1. First-order blindness: `agent` believes `fact = v` when `Env` reality is `!v` (+2 each).
    2. Second-order Theory-of-Mind blindness: `holder` believes `subject` believes `v`, when `subject` actually believes `!v` (+3 each). -/
def dramaticIrony (s : WorldState) : Nat :=
  let firstOrder := s.inner.beliefs.foldl (fun acc b =>
    match getFact s.env b.factId with
    | some realVal => if realVal != b.value then acc + 2 else acc
    | none => acc) 0
  let secondOrder := s.inner.metaBeliefs.foldl (fun acc m =>
    match getBelief s.inner m.subject m.factId with
    | some actualBelief => if actualBelief != m.value then acc + 3 else acc
    | none => acc) 0
  firstOrder + secondOrder

/-- Unconsumed Chekhov charge remaining in Environment. -/
def activeChekhovCharge (s : WorldState) : Nat :=
  s.env.items.foldl (fun acc it =>
    match it.holder with
    | .consumed _ => acc
    | _ => acc + it.chekhovWeight) 0

/-- Consumed Chekhov payoff realized so far. -/
def consumedChekhovPayoff (s : WorldState) : Nat :=
  s.env.items.foldl (fun acc it =>
    match it.holder with
    | .consumed _ => acc + it.chekhovWeight
    | _ => acc) 0

/-- Structural Tension across the Extra-Thought matrix:
    suspicion + negative trust + opposition tension + defied laws. -/
def structuralTension (s : WorldState) : Nat :=
  let relTension := s.extra.relations.foldl (fun acc r =>
    let negTrust := if r.trust < 0 then (-r.trust).toNat else 0
    let posSusp := if r.suspicion > 0 then r.suspicion.toNat else 0
    acc + negTrust + posSusp) 0
  let oppTension := s.extra.oppositions.foldl (fun acc op =>
    acc + (if op.tension > 0 then op.tension.toNat else 0)) 0
  let lawTension := s.extra.laws.foldl (fun acc l =>
    acc + (if l.defied then 5 else 0) + (if l.enforced then 3 else 0)) 0
  relTension + oppTension + lawTension

/-- Lévi-Strauss Canonical Role Inversion detector:
    True when an opposition has structurally inverted, OR when an item initially held by agent A
    is now held by agent B (B ≠ A) AND trust/suspicion polarity flipped across them. -/
def leviStraussInversion (s0 sN : WorldState) : Bool :=
  let oppInverted := sN.extra.oppositions.any (·.inverted)
  let holderSwapped := s0.env.items.any (fun it0 =>
    match it0.holder, getItem sN.env it0.id with
    | .heldBy a0, some itN =>
        match itN.holder with
        | .heldBy aN => a0 != aN
        | _ => false
    | _, _ => false)
  let trustFlipped := s0.extra.relations.any (fun r0 =>
    let rN := getRelation sN.extra r0.src r0.dst
    (r0.trust > 0 && rN.trust < 0) || (r0.trust < 0 && rN.trust > 0))
  oppInverted || holderSwapped || trustFlipped

/-- Count how many character goals are currently satisfied. -/
def goalSatisfied (s : WorldState) (g : Goal) : Bool :=
  match g.kind with
  | .holdItem itemId =>
      match getItem s.env itemId with
      | some it => it.holder == .heldBy g.agent
      | none => false
  | .agentKnows ag fid val =>
      getBelief s.inner ag fid == some val
  | .lawDefied lid =>
      match getLaw s.extra lid with
      | some l => l.defied
      | none => false
  | .lawEnforced lid =>
      match getLaw s.extra lid with
      | some l => l.enforced
      | none => false
  | .betrayalOf target =>
      (getRelation s.extra target g.agent).trust < 0

def satisfiedGoalsCount (s : WorldState) : Nat :=
  (s.inner.goals.filter (goalSatisfied s)).length

/-! ## Inference Rules: Legality (`legalReason`) & Deterministic Transition (`applyAction`) -/

/-- Returns `none` if `act` is completely legal in state `s`, or `some reason` explaining
    exactly which physical, epistemic, symbolic, or inviolable-vow constraint blocked it. -/
def checkActionBlocked (s : WorldState) (act : Action) : Option String :=
  -- Rule 0: Non-supplement actions can NEVER violate an active inviolable vow.
  match act with
  | .supplement actor lawId _ newFact =>
      if !s.allowSupplements then
        some "Supplements disabled (Strict Lévi-Strauss Mode)"
      else if !(inAporia s || structuralTension s >= 10) then
        some "Supplement requires active Aporia or high structural tension (>= 10)"
      else if s.extra.supplements.any (fun sup => sup.reframedLaw == lawId && sup.newFact == newFact) then
        some "This Derridean supplement has already been inscribed"
      else if (getLaw s.extra lawId).isNone then
        some s!"Unknown symbolic law '{lawId}'"
      else if (getAgentLoc s.env actor).isNone then
        some s!"Unknown actor '{actor}'"
      else
        none
  | .transmuteVow actor oldVowId _ _ =>
      if !(agentInAporia s actor || structuralTension s >= 12) then
        some "Vow metamorphosis requires Formal Aporia or high structural tension (>= 12)"
      else if !(s.inner.vows.any (fun v => v.id == oldVowId && v.agent == actor && v.active)) then
        some s!"No active vow '{oldVowId}' held by {actor} to transmute"
      else
        none
  | _ =>
      match blockingVow s act with
      | some v => some s!"Blocked by inviolable vow [{v.id}]: {v.label}"
      | none =>
          match act with
          | .move actor toLoc =>
              match getAgentLoc s.env actor with
              | none => some s!"Unknown actor '{actor}'"
              | some cur =>
                  if cur == toLoc then some "Already at destination"
                  else if !connected s.env cur toLoc then some s!"No path from {cur} to {toLoc}"
                  else none
          | .take actor itemId =>
              match getAgentLoc s.env actor, getItem s.env itemId with
              | some loc, some it =>
                  match it.holder with
                  | .atLoc iloc =>
                      if iloc == loc then none
                      else some s!"{it.name} is at {iloc}, not {loc}"
                  | .heldBy h => some s!"{it.name} is currently held by {h} (linear resource)"
                  | .consumed _ => some s!"{it.name} has already been consumed"
              | _, _ => some "Unknown actor or item"
          | .swap actor victim takenItem plantedItem =>
              if actor == victim then some "Cannot swap with self"
              else if !colocated s.env actor victim then some s!"{actor} and {victim} are not co-located"
              else
                match getItem s.env takenItem, getItem s.env plantedItem with
                | some itT, some itP =>
                    if itT.holder != .heldBy victim then
                      some s!"{victim} does not hold {itT.name}"
                    else if itP.holder != .heldBy actor then
                      some s!"{actor} does not hold replacement {itP.name}"
                    else none
                | _, _ => some "Unknown item in swap"
          | .useChekhov actor itemId target factId =>
              match getItem s.env itemId with
              | none => some "Unknown Chekhov item"
              | some it =>
                  if it.holder != .heldBy actor then
                    some s!"{actor} does not hold {it.name}"
                  else if target != actor && !colocated s.env actor target then
                    some s!"{actor} must be co-located with {target} to deploy {it.name}"
                  else if getFact s.env factId == some true then
                    some s!"Fact '{factId}' is already true"
                  else none
          | .observe actor factId =>
              match getFact s.env factId with
              | none => some s!"Unknown fact '{factId}'"
              | some realVal =>
                  let locOk :=
                    match s.factDefs.find? (fun fd => fd.id == factId) with
                    | some fd =>
                        if fd.locHint == "" then true
                        else getAgentLoc s.env actor == some fd.locHint
                    | none => true
                  if !locOk then some s!"{actor} is not at the site where '{factId}' is observable"
                  else if getBelief s.inner actor factId == some realVal then
                    some s!"{actor} already knows the truth of '{factId}'"
                  else none
          | .deduce actor subject factId =>
              if actor == subject then some "Cannot deduce own meta-belief"
              else
                match getBelief s.inner subject factId with
                | none => some s!"{subject} holds no belief about '{factId}'"
                | some subjVal =>
                    if getMetaBelief s.inner actor subject factId == some subjVal then
                      some s!"{actor} already accurately models {subject}'s belief about '{factId}'"
                    else none
          | .confess actor listener factId =>
              if actor == listener then some "Cannot confess to self"
              else if !colocated s.env actor listener then some s!"{actor} and {listener} must be co-located"
              else
                match getBelief s.inner actor factId with
                | none => some s!"{actor} has no belief about '{factId}' to confess"
                | some val =>
                    if getBelief s.inner listener factId == some val then
                      some s!"{listener} already shares that belief about '{factId}'"
                    else none
          | .deceive actor victim factId falseVal =>
              if actor == victim then some "Cannot deceive self"
              else if !colocated s.env actor victim then some s!"{actor} and {victim} must be co-located"
              else
                match getFact s.env factId with
                | none => some s!"Unknown fact '{factId}'"
                | some realVal =>
                    if realVal == falseVal then
                      some "Deception requires asserting a falsehood (use confess for truth)"
                    else if getBelief s.inner victim factId == some falseVal then
                      some s!"{victim} already holds that false belief"
                    else none
          | .realize actor factId =>
              match getFact s.env factId, getBelief s.inner actor factId with
              | some realVal, some belVal =>
                  if realVal == belVal then
                    some s!"{actor} has no false belief about '{factId}' to shatter"
                  else none
              | _, _ => some s!"{actor} has no active misbelief about '{factId}'"
          | .defyLaw actor lawId =>
              match getLaw s.extra lawId with
              | none => some s!"Unknown symbolic law '{lawId}'"
              | some l =>
                  if !l.active then some s!"Law '{l.name}' is no longer active"
                  else if l.defied then some s!"Law '{l.name}' has already been defied"
                  else if l.enforcer == actor then some s!"{actor} is the enforcer of '{l.name}'"
                  else none
          | .enforceLaw actor lawId target =>
              if actor == target then some "Cannot enforce law against self"
              else
                match getLaw s.extra lawId with
                | none => some s!"Unknown symbolic law '{lawId}'"
                | some l =>
                    if !l.active then some s!"Law '{l.name}' is inactive"
                    else if l.enforcer != actor then some s!"Only {l.enforcer} has symbolic authority to enforce '{l.name}'"
                    else if !l.defied then some s!"Law '{l.name}' has not been defied yet"
                    else if l.enforced then some s!"Law '{l.name}' has already been enforced"
                    else if !colocated s.env actor target then some s!"{actor} must confront {target} in the same location"
                    else none
          | .forgePact actor partner =>
              if actor == partner then some "Cannot forge pact with self"
              else if !colocated s.env actor partner then some s!"{actor} and {partner} must be co-located"
              else
                let r := getRelation s.extra actor partner
                if r.trust >= 4 then some s!"{actor} and {partner} already share a full pact"
                else none
          | .betray actor victim =>
              if actor == victim then some "Cannot betray self"
              else
                let r := getRelation s.extra victim actor
                if r.trust < 0 then some s!"{victim} already distrusts {actor}; no trust left to betray"
                else none
          | .give actor recipient itemId =>
              if actor == recipient then some "Cannot give item to self"
              else if !colocated s.env actor recipient then some s!"{actor} and {recipient} must be co-located to hand over item"
              else
                match getItem s.env itemId with
                | none => some "Unknown item"
                | some it =>
                    if it.holder != .heldBy actor then some s!"{actor} does not hold {it.name}"
                    else none
          | .steal actor victim itemId =>
              if actor == victim then some "Cannot steal from self"
              else if !colocated s.env actor victim then some s!"{actor} and {victim} must be co-located"
              else
                match getItem s.env itemId with
                | none => some "Unknown item"
                | some it =>
                    if it.holder != .heldBy victim then some s!"{victim} does not hold {it.name}"
                    else none
          | .hideItem actor itemId locId =>
              match getAgentLoc s.env actor, getItem s.env itemId with
              | some cur, some it =>
                  if cur != locId then some s!"{actor} is not at {locId}"
                  else if it.holder != .heldBy actor then some s!"{actor} does not hold {it.name}"
                  else none
              | _, _ => some "Unknown actor or item"
          | .summon actor guest =>
              if actor == guest then some "Cannot summon self"
              else if colocated s.env actor guest then some s!"{guest} is already in the same room as {actor}"
              else
                match getAgentLoc s.env actor, getAgentLoc s.env guest with
                | some la, some lg =>
                    if !connected s.env la lg then some s!"No connected path for {guest} to reach {actor}"
                    else none
                | _, _ => some "Unknown actor or guest"
          | .sabotage actor itemId factId =>
              match getItem s.env itemId, getFact s.env factId with
              | some it, some fv =>
                  if it.holder != .heldBy actor then some s!"{actor} does not hold {it.name}"
                  else if !fv then some s!"Fact '{factId}' is already false"
                  else none
              | _, _ => some "Unknown item or fact"
          | .catalyst actor locId factId _ =>
              match getAgentLoc s.env actor, getFact s.env factId with
              | some cur, some fv =>
                  if cur != locId then some s!"{actor} is not at {locId}"
                  else if fv then some s!"Catalyst fact '{factId}' has already occurred"
                  else none
              | _, _ => some "Unknown actor or fact"
          | .eavesdrop actor target factId =>
              if actor == target then some "Cannot eavesdrop on self"
              else if colocated s.env actor target then some "Use observe/confess when already in the same room"
              else
                match getAgentLoc s.env actor, getAgentLoc s.env target, getBelief s.inner target factId with
                | some la, some lt, some tv =>
                    if !connected s.env la lt then some s!"{actor} is too far to eavesdrop on {target}"
                    else if getBelief s.inner actor factId == some tv && getMetaBelief s.inner actor target factId == some tv then
                      some s!"{actor} already knows {target}'s take on '{factId}'"
                    else none
                | _, _, _ => some "Cannot eavesdrop without connected target belief"
          | .misread actor subject factId wrongVal =>
              if actor == subject then some "Cannot misread self"
              else if !colocated s.env actor subject then some s!"{actor} and {subject} must be co-located"
              else
                match getFact s.env factId with
                | none => some s!"Unknown fact '{factId}'"
                | some realVal =>
                    if realVal == wrongVal then some "Misread must produce a mistaken conclusion"
                    else if getBelief s.inner actor factId == some wrongVal then
                      some s!"{actor} already holds that mistaken impression"
                    else none
          | .forgive actor other =>
              if actor == other then some "Cannot forgive self"
              else if !colocated s.env actor other then some s!"{actor} and {other} must be co-located"
              else
                let r := getRelation s.extra actor other
                if r.trust >= 2 && r.suspicion <= 1 then some s!"No rift remains between {actor} and {other}"
                else none
          | .blackmail actor victim factId =>
              if actor == victim then some "Cannot blackmail self"
              else if !colocated s.env actor victim then some s!"{actor} and {victim} must be co-located"
              else
                match getFact s.env factId, getBelief s.inner actor factId with
                | some true, some true =>
                    let r := getRelation s.extra victim actor
                    if r.debt >= 6 then some s!"{victim} is already maximally indebted to {actor}"
                    else none
                | _, _ => some s!"{actor} lacks verified leverage on '{factId}'"
          | .exposePublicly actor factId =>
              match getAgentLoc s.env actor, getBelief s.inner actor factId with
              | some cur, some av =>
                  let audience := s.agents.filter (fun ag =>
                    ag.id != actor && getAgentLoc s.env ag.id == some cur && getBelief s.inner ag.id factId != some av)
                  if audience.isEmpty then some "No uninformed listeners in the room to expose this to"
                  else none
              | _, _ => some "Actor has no belief to expose"
          | .tempt actor target _factId =>
              if actor == target then some "Cannot tempt self"
              else if !colocated s.env actor target then some s!"{actor} and {target} must be co-located"
              else
                let r := getRelation s.extra target actor
                if r.desire >= 5 then some s!"{target} is already fully drawn to {actor}"
                else none
          | .shareMeal actor partner =>
              if actor == partner then some "Cannot share a meal with self"
              else if !colocated s.env actor partner then some s!"{actor} and {partner} must be co-located"
              else none
          | .linger actor locId =>
              match getAgentLoc s.env actor with
              | some cur => if cur == locId then none else some s!"{actor} is not at {locId}"
              | none => some s!"Unknown actor '{actor}'"
          | .confideTrivial actor listener =>
              if actor == listener then some "Cannot confide in self"
              else if !colocated s.env actor listener then some s!"{actor} and {listener} must be co-located"
              else none
          | .supplement .. => none
          | .transmuteVow .. => none

def legalAction (s : WorldState) (act : Action) : Bool :=
  (checkActionBlocked s act).isNone

/-- Deterministic state evolution `applyAction` over the 3-plane multi-matrix. -/
def applyAction (s : WorldState) (act : Action) : WorldState :=
  let nextStep := s.step + 1
  match act with
  | .move actor toLoc =>
      { s with
        step := nextStep
        env := setAgentLoc s.env actor toLoc }
  | .take actor itemId =>
      let env' := setItemHolder s.env itemId (.heldBy actor) (unhide := true)
      { s with step := nextStep, env := env' }
  | .swap actor victim takenItem plantedItem =>
      -- Linear-resource exchange: victim loses takenItem to actor, receives plantedItem.
      -- Crucially, victim's belief is NOT updated (creating dramatic irony & Lévi-Strauss inversion!).
      let env1 := setItemHolder s.env takenItem (.heldBy actor) (unhide := true)
      let env2 := setItemHolder env1 plantedItem (.heldBy victim) (unhide := false)
      let extra1 := updateRelation s.extra actor victim (fun r => { r with suspicion := r.suspicion + 1 })
      let extra2 := bumpOppositions extra1 2 (invertFlag := true)
      { s with step := nextStep, env := env2, extra := extra2 }
  | .useChekhov actor itemId target factId =>
      -- Consumes linear Chekhov resource, flips physical reality, spikes tension!
      let env1 := setItemHolder s.env itemId (.consumed actor) (unhide := true)
      let env2 := setFact env1 factId true
      let inner1 := setBelief s.inner actor factId true
      let inner2 := setBelief inner1 target factId true
      let extra1 := updateRelation s.extra target actor (fun r => { r with suspicion := r.suspicion + 3 })
      let extra2 := bumpOppositions extra1 3
      { s with step := nextStep, env := env2, inner := inner2, extra := extra2 }
  | .observe actor factId =>
      match getFact s.env factId with
      | some realVal =>
          let inner' := setBelief s.inner actor factId realVal
          { s with step := nextStep, inner := inner' }
      | none => { s with step := nextStep }
  | .deduce actor subject factId =>
      match getBelief s.inner subject factId with
      | some subjVal =>
          let inner' := setMetaBelief s.inner actor subject factId subjVal
          let extra' := updateRelation s.extra actor subject (fun r => { r with suspicion := r.suspicion + 2 })
          { s with step := nextStep, inner := inner', extra := extra' }
      | none => { s with step := nextStep }
  | .confess actor listener factId =>
      match getBelief s.inner actor factId with
      | some val =>
          let inner1 := setBelief s.inner listener factId val
          let inner2 := setMetaBelief inner1 listener actor factId val
          let inner3 := setMetaBelief inner2 actor listener factId val
          let extra1 := updateRelation s.extra listener actor (fun r => { r with trust := r.trust + 2, suspicion := r.suspicion - 1 })
          { s with step := nextStep, inner := inner3, extra := extra1 }
      | none => { s with step := nextStep }
  | .deceive actor victim factId falseVal =>
      let inner1 := setBelief s.inner victim factId falseVal
      let inner2 := setMetaBelief inner1 actor victim factId falseVal
      let extra1 := updateRelation s.extra victim actor (fun r => { r with trust := r.trust + 1 })
      let extra2 := updateRelation extra1 actor victim (fun r => { r with debt := r.debt + 2 })
      let extra3 := bumpOppositions extra2 1
      { s with step := nextStep, inner := inner2, extra := extra3 }
  | .realize actor factId =>
      -- Anagnorisis: shatters false belief, aligns Inner with Env, jolts structural tension!
      match getFact s.env factId with
      | some realVal =>
          let inner' := setBelief s.inner actor factId realVal
          let extra' := bumpOppositions s.extra 2
          { s with step := nextStep, inner := inner', extra := extra' }
      | none => { s with step := nextStep }
  | .defyLaw actor lawId =>
      let extra1 := updateLaw s.extra lawId (fun l => { l with defied := true })
      let env1 :=
        match getLaw s.extra lawId with
        | some l => setFact s.env l.forbiddenFact true
        | none => s.env
      let inner1 :=
        match getLaw s.extra lawId with
        | some l => setBelief s.inner actor l.forbiddenFact true
        | none => s.inner
      let extra2 :=
        match getLaw s.extra lawId with
        | some l =>
            updateRelation extra1 l.enforcer actor (fun r => { r with trust := r.trust - 4, suspicion := r.suspicion + 4 })
        | none => extra1
      let extra3 := bumpOppositions extra2 4
      { s with step := nextStep, env := env1, inner := inner1, extra := extra3 }
  | .enforceLaw actor lawId target =>
      let extra1 := updateLaw s.extra lawId (fun l => { l with enforced := true })
      let extra2 := updateRelation extra1 target actor (fun r => { r with trust := r.trust - 5, debt := r.debt + 4 })
      let extra3 := updateRelation extra2 actor target (fun r => { r with trust := r.trust - 3 })
      let extra4 := bumpOppositions extra3 3
      { s with step := nextStep, extra := extra4 }
  | .forgePact actor partner =>
      let extra1 := updateRelation s.extra actor partner (fun r => { r with trust := r.trust + 3, debt := r.debt + 1 })
      let extra2 := updateRelation extra1 partner actor (fun r => { r with trust := r.trust + 3, debt := r.debt + 1 })
      { s with step := nextStep, extra := extra2 }
  | .betray actor victim =>
      -- Peripeteia: sudden inversion of trust into hostile suspicion!
      let extra1 := updateRelation s.extra victim actor (fun r =>
        { r with trust := -(r.trust.natAbs + 4), suspicion := r.suspicion + 5, debt := r.debt + 3 })
      let extra2 := updateRelation extra1 actor victim (fun r =>
        { r with trust := r.trust - 2 })
      let extra3 := bumpOppositions extra2 3 (invertFlag := true)
      { s with step := nextStep, extra := extra3 }
  | .give actor recipient itemId =>
      let env' := setItemHolder s.env itemId (.heldBy recipient) (unhide := true)
      let extra1 := updateRelation s.extra recipient actor (fun r =>
        { r with trust := r.trust + 3, suspicion := r.suspicion - 1, debt := r.debt + 2 })
      let extra2 := updateRelation extra1 actor recipient (fun r =>
        { r with trust := r.trust + 1 })
      { s with step := nextStep, env := env', extra := extra2 }
  | .steal actor victim itemId =>
      -- Unilateral covert theft: linear conservation preserved, victim's belief untouched!
      let env' := setItemHolder s.env itemId (.heldBy actor) (unhide := false)
      let extra1 := updateRelation s.extra actor victim (fun r => { r with suspicion := r.suspicion + 2 })
      let extra2 := bumpOppositions extra1 2 (invertFlag := true)
      { s with step := nextStep, env := env', extra := extra2 }
  | .hideItem actor itemId locId =>
      let env' := { s.env with
        items := s.env.items.map (fun it =>
          if it.id == itemId then { it with holder := .atLoc locId, hidden := true } else it) }
      let extra' := bumpOppositions s.extra 1
      { s with step := nextStep, env := env', extra := extra' }
  | .summon actor guest =>
      match getAgentLoc s.env actor with
      | some dest =>
          let env' := setAgentLoc s.env guest dest
          let extra' := updateRelation s.extra guest actor (fun r => { r with suspicion := r.suspicion + 1 })
          { s with step := nextStep, env := env', extra := extra' }
      | none => { s with step := nextStep }
  | .sabotage actor itemId factId =>
      let env1 := setItemHolder s.env itemId (.consumed actor) (unhide := true)
      let env2 := setFact env1 factId false
      let inner' := setBelief s.inner actor factId false
      let extra' := bumpOppositions s.extra 3 (invertFlag := true)
      { s with step := nextStep, env := env2, inner := inner', extra := extra' }
  | .catalyst _actor locId factId _ =>
      let env' := setFact s.env factId true
      let present := s.agents.filter (fun ag => getAgentLoc s.env ag.id == some locId)
      let inner' := present.foldl (fun acc ag => setBelief acc ag.id factId true) s.inner
      let extra' := bumpOppositions s.extra 2
      { s with step := nextStep, env := env', inner := inner', extra := extra' }
  | .eavesdrop actor target factId =>
      match getBelief s.inner target factId with
      | some tv =>
          let inner1 := setBelief s.inner actor factId tv
          let inner2 := setMetaBelief inner1 actor target factId tv
          let extra' := updateRelation s.extra actor target (fun r => { r with suspicion := r.suspicion + 2 })
          { s with step := nextStep, inner := inner2, extra := extra' }
      | none => { s with step := nextStep }
  | .misread actor subject factId wrongVal =>
      let inner1 := setBelief s.inner actor factId wrongVal
      let inner2 := setMetaBelief inner1 actor subject factId wrongVal
      let extra' := updateRelation s.extra actor subject (fun r => { r with suspicion := r.suspicion + 2 })
      { s with step := nextStep, inner := inner2, extra := extra' }
  | .forgive actor other =>
      let extra1 := updateRelation s.extra actor other (fun r =>
        { r with trust := if r.trust < 0 then 2 else r.trust + 2, suspicion := if r.suspicion > 1 then r.suspicion - 2 else 0 })
      let extra2 := updateRelation extra1 other actor (fun r =>
        { r with trust := r.trust + 2, debt := if r.debt > 0 then r.debt - 1 else 0 })
      let extra3 := bumpOppositions extra2 (-2)
      { s with step := nextStep, extra := extra3 }
  | .blackmail actor victim factId =>
      let inner1 := setMetaBelief s.inner victim actor factId true
      let extra1 := updateRelation s.extra victim actor (fun r =>
        { r with trust := r.trust - 3, suspicion := r.suspicion + 3, debt := r.debt + 4 })
      let extra2 := bumpOppositions extra1 3
      { s with step := nextStep, inner := inner1, extra := extra2 }
  | .exposePublicly actor factId =>
      match getAgentLoc s.env actor, getBelief s.inner actor factId with
      | some cur, some av =>
          let audience := s.agents.filter (fun ag => ag.id != actor && getAgentLoc s.env ag.id == some cur)
          let inner' := audience.foldl (fun acc ag =>
            let i1 := setBelief acc ag.id factId av
            setMetaBelief i1 ag.id actor factId av) s.inner
          let extra' := bumpOppositions s.extra 3
          { s with step := nextStep, inner := inner', extra := extra' }
      | _, _ => { s with step := nextStep }
  | .tempt actor target factId =>
      let extra1 := updateRelation s.extra target actor (fun r =>
        { r with desire := r.desire + 3, trust := r.trust + 1, suspicion := if r.suspicion > 0 then r.suspicion - 1 else 0 })
      let inner' :=
        match getBelief s.inner actor factId with
        | some av => setMetaBelief s.inner target actor factId av
        | none => s.inner
      { s with step := nextStep, inner := inner', extra := extra1 }
  | .shareMeal actor partner =>
      -- Negative-space human warmth beat: deepens trust & lowers suspicion so future turns hurt more!
      let extra1 := updateRelation s.extra actor partner (fun r =>
        { r with trust := r.trust + 2, desire := r.desire + 1, suspicion := if r.suspicion > 0 then r.suspicion - 1 else 0 })
      let extra2 := updateRelation extra1 partner actor (fun r =>
        { r with trust := r.trust + 2, desire := r.desire + 1, suspicion := if r.suspicion > 0 then r.suspicion - 1 else 0 })
      let extra3 := bumpOppositions extra2 (-1)
      { s with step := nextStep, extra := extra3 }
  | .linger _actor _locId =>
      -- Breathing-room pause: softens opposition tension slightly so the novel's tension waveform breathes.
      let extra' := bumpOppositions s.extra (-1)
      { s with step := nextStep, extra := extra' }
  | .confideTrivial actor listener =>
      let extra1 := updateRelation s.extra listener actor (fun r =>
        { r with trust := r.trust + 2, suspicion := if r.suspicion > 0 then r.suspicion - 1 else 0 })
      let extra2 := updateRelation extra1 actor listener (fun r =>
        { r with trust := r.trust + 1 })
      { s with step := nextStep, extra := extra2 }
  | .supplement actor lawId label newFact =>
      -- Derridean Supplement: re-inscribes the symbolic frame, suspending the deadlocked law and introducing a mediating signifier.
      let env1 := setFact s.env newFact true
      let inner1 := s.agents.foldl (fun acc ag => setBelief acc ag.id newFact true) s.inner
      let extra1 := updateLaw s.extra lawId (fun l => { l with active := false })
      let recEntry : SupplementRecord := {
        id := s!"sup_{nextStep}"
        actor := actor
        label := label
        reframedLaw := lawId
        newFact := newFact
      }
      let extra2 := { extra1 with
        supplements := extra1.supplements ++ [recEntry]
        oppositions := extra1.oppositions.map (fun op => { op with tension := op.tension / 2, inverted := true })
      }
      { s with step := nextStep, env := env1, inner := inner1, extra := extra2 }
  | .transmuteVow actor oldVowId newKind newLabel =>
      -- Proof-Gated Vow Metamorphosis: under Formal Aporia / extreme tension, an old vow legally transforms into a new character axiom!
      let deactivated := s.inner.vows.map (fun v =>
        if v.id == oldVowId && v.agent == actor then { v with active := false } else v)
      let evolved : Vow := {
        id := s!"{oldVowId}_evo_{nextStep}"
        agent := actor
        kind := newKind
        label := newLabel
        active := true
      }
      let inner' := { s.inner with vows := deactivated ++ [evolved] }
      let extra' := { s.extra with
        oppositions := s.extra.oppositions.map (fun op => { op with tension := op.tension / 2, inverted := true })
      }
      { s with step := nextStep, inner := inner', extra := extra' }

/-! ## Formal Inductive Proof-Term Relation (Curry-Howard for Plot) -/

/-- A single verified narrative derivation step `s ⊢[act] s'`. -/
inductive Step : WorldState → Action → WorldState → Prop where
  | mk {s : WorldState} {act : Action} :
      legalAction s act = true →
      Step s act (applyAction s act)

/-- A Plot Proof Term witnessing that `sN` is mathematically reachable from `s0`
    via an unbroken chain of inviolable inference rules. -/
inductive PlotProof : WorldState → List Action → WorldState → Prop where
  | nil (s : WorldState) : PlotProof s [] s
  | cons {s s' s'' : WorldState} {act : Action} {rest : List Action} :
      Step s act s' →
      PlotProof s' rest s'' →
      PlotProof s (act :: rest) s''

/-- Computable executor for a sequence of actions; returns `none` if any single step is illegal. -/
def execActions (s : WorldState) : List Action → Option WorldState
  | [] => some s
  | act :: rest =>
      if legalAction s act then
        execActions (applyAction s act) rest
      else
        none

end Wonder
