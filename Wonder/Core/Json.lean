import Wonder.Engine.Search

namespace Wonder.Json

/-! ## Zero-Dependency JSON Serialization & Pipe-Protocol Mutation/Action Parsing -/

def escapeStr (s : String) : String :=
  s.foldl (fun acc c =>
    match c with
    | '"' => acc ++ "\\\""
    | '\\' => acc ++ "\\\\"
    | '\n' => acc ++ "\\n"
    | '\r' => acc ++ "\\r"
    | '\t' => acc ++ "\\t"
    | _ => acc.push c) ""

def jStr (s : String) : String := "\"" ++ escapeStr s ++ "\""
def jBool (b : Bool) : String := if b then "true" else "false"
def jNat (n : Nat) : String := toString n
def jInt (i : Int) : String := toString i
def jArr (xs : List String) : String := "[" ++ String.intercalate "," xs ++ "]"
def jObj (fields : List (String × String)) : String :=
  "{" ++ String.intercalate "," (fields.map (fun (k, v) => jStr k ++ ":" ++ v)) ++ "}"

def planeToStr : Plane → String
  | .env => "env"
  | .inner => "inner"
  | .extra => "extra"
  | .supplement => "supplement"

def holderToJson : ItemHolder → String
  | .atLoc l => jObj [("kind", jStr "atLoc"), ("id", jStr l)]
  | .heldBy a => jObj [("kind", jStr "heldBy"), ("id", jStr a)]
  | .consumed a => jObj [("kind", jStr "consumed"), ("id", jStr a)]

def vowKindToJson : VowKind → String
  | .neverBetray t => jObj [("kind", jStr "neverBetray"), ("target", jStr t)]
  | .neverDeceive t => jObj [("kind", jStr "neverDeceive"), ("target", jStr t)]
  | .keepSecret f => jObj [("kind", jStr "keepSecret"), ("target", jStr f)]
  | .obeyLaw l => jObj [("kind", jStr "obeyLaw"), ("target", jStr l)]
  | .protectItem i => jObj [("kind", jStr "protectItem"), ("target", jStr i)]
  | .mustAvenge f => jObj [("kind", jStr "mustAvenge"), ("target", jStr f)]

def vowKindToWire : VowKind → String
  | .neverBetray t => s!"neverBetray:{t}"
  | .neverDeceive t => s!"neverDeceive:{t}"
  | .keepSecret f => s!"keepSecret:{f}"
  | .obeyLaw l => s!"obeyLaw:{l}"
  | .protectItem i => s!"protectItem:{i}"
  | .mustAvenge f => s!"mustAvenge:{f}"

def parseVowKindWire (s : String) : Option VowKind :=
  match s.splitOn ":" with
  | ["neverBetray", t] => some (.neverBetray t)
  | ["neverDeceive", t] => some (.neverDeceive t)
  | ["keepSecret", f] => some (.keepSecret f)
  | ["obeyLaw", l] => some (.obeyLaw l)
  | ["protectItem", i] => some (.protectItem i)
  | ["mustAvenge", f] => some (.mustAvenge f)
  | _ => none

def actionToWire (act : Action) : String :=
  match act with
  | .move a l => s!"move|{a}|{l}"
  | .take a i => s!"take|{a}|{i}"
  | .swap a v t p => s!"swap|{a}|{v}|{t}|{p}"
  | .useChekhov a i t f => s!"useChekhov|{a}|{i}|{t}|{f}"
  | .observe a f => s!"observe|{a}|{f}"
  | .deduce a s f => s!"deduce|{a}|{s}|{f}"
  | .confess a l f => s!"confess|{a}|{l}|{f}"
  | .deceive a v f b => s!"deceive|{a}|{v}|{f}|{if b then "true" else "false"}"
  | .realize a f => s!"realize|{a}|{f}"
  | .defyLaw a l => s!"defyLaw|{a}|{l}"
  | .enforceLaw a l t => s!"enforceLaw|{a}|{l}|{t}"
  | .forgePact a p => s!"forgePact|{a}|{p}"
  | .betray a v => s!"betray|{a}|{v}"
  | .give a r it => s!"give|{a}|{r}|{it}"
  | .steal a v it => s!"steal|{a}|{v}|{it}"
  | .hideItem a it loc => s!"hideItem|{a}|{it}|{loc}"
  | .summon a g => s!"summon|{a}|{g}"
  | .sabotage a it f => s!"sabotage|{a}|{it}|{f}"
  | .catalyst a loc f lbl => s!"catalyst|{a}|{loc}|{f}|{lbl}"
  | .eavesdrop a t f => s!"eavesdrop|{a}|{t}|{f}"
  | .misread a subj f b => s!"misread|{a}|{subj}|{f}|{if b then "true" else "false"}"
  | .forgive a o => s!"forgive|{a}|{o}"
  | .blackmail a v f => s!"blackmail|{a}|{v}|{f}"
  | .exposePublicly a f => s!"exposePublicly|{a}|{f}"
  | .tempt a t f => s!"tempt|{a}|{t}|{f}"
  | .shareMeal a p => s!"shareMeal|{a}|{p}"
  | .linger a l => s!"linger|{a}|{l}"
  | .confideTrivial a l => s!"confideTrivial|{a}|{l}"
  | .supplement a l lbl nf => s!"supplement|{a}|{l}|{lbl}|{nf}"
  | .transmuteVow a ov nk nl => s!"transmuteVow|{a}|{ov}|{vowKindToWire nk}|{nl}"

def parseBool (s : String) : Bool :=
  s == "true" || s == "1"

def parseActionWire (wire : String) : Option Action :=
  match wire.splitOn "|" with
  | ["move", a, l] => some (.move a l)
  | ["take", a, i] => some (.take a i)
  | ["swap", a, v, t, p] => some (.swap a v t p)
  | ["useChekhov", a, i, t, f] => some (.useChekhov a i t f)
  | ["observe", a, f] => some (.observe a f)
  | ["deduce", a, s, f] => some (.deduce a s f)
  | ["confess", a, l, f] => some (.confess a l f)
  | ["deceive", a, v, f, b] => some (.deceive a v f (parseBool b))
  | ["realize", a, f] => some (.realize a f)
  | ["defyLaw", a, l] => some (.defyLaw a l)
  | ["enforceLaw", a, l, t] => some (.enforceLaw a l t)
  | ["forgePact", a, p] => some (.forgePact a p)
  | ["betray", a, v] => some (.betray a v)
  | ["give", a, r, it] => some (.give a r it)
  | ["steal", a, v, it] => some (.steal a v it)
  | ["hideItem", a, it, loc] => some (.hideItem a it loc)
  | ["summon", a, g] => some (.summon a g)
  | ["sabotage", a, it, f] => some (.sabotage a it f)
  | ["catalyst", a, loc, f, lbl] => some (.catalyst a loc f lbl)
  | ["eavesdrop", a, t, f] => some (.eavesdrop a t f)
  | ["misread", a, subj, f, b] => some (.misread a subj f (parseBool b))
  | ["forgive", a, o] => some (.forgive a o)
  | ["blackmail", a, v, f] => some (.blackmail a v f)
  | ["exposePublicly", a, f] => some (.exposePublicly a f)
  | ["tempt", a, t, f] => some (.tempt a t f)
  | ["shareMeal", a, p] => some (.shareMeal a p)
  | ["linger", a, l] => some (.linger a l)
  | ["confideTrivial", a, l] => some (.confideTrivial a l)
  | ["supplement", a, l, lbl, nf] => some (.supplement a l lbl nf)
  | ["transmuteVow", a, ov, nkStr, nl] =>
      (parseVowKindWire nkStr).map (fun nk => .transmuteVow a ov nk nl)
  | _ => none

def parseMutationWire (wire : String) : Option Wonder.Engine.Mutation :=
  match wire.splitOn "|" with
  | ["vow", vid, b] => some (.toggleVow vid (parseBool b))
  | ["belief", ag, fid, b] => some (.setBelief ag fid (parseBool b))
  | ["trust", src, dst, valStr] =>
      match valStr.toInt? with
      | some v => some (.setRelationTrust src dst v)
      | none => none
  | ["supplements", b] => some (.setAllowSupplements (parseBool b))
  | ["law", lid, b] => some (.toggleLaw lid (parseBool b))
  | _ => none

def actionToJson (s : WorldState) (act : Action) : String :=
  jObj [
    ("wire", jStr (actionToWire act)),
    ("kind", jStr act.kindName),
    ("actor", jStr act.actor),
    ("plane", jStr (planeToStr act.plane)),
    ("description", jStr (Wonder.Engine.describeAction s act))
  ]

def worldStateToJson (s : WorldState) : String :=
  jObj [
    ("step", jNat s.step),
    ("allowSupplements", jBool s.allowSupplements),
    ("metrics", jObj [
      ("dramaticIrony", jNat (dramaticIrony s)),
      ("structuralTension", jNat (structuralTension s)),
      ("activeChekhovCharge", jNat (activeChekhovCharge s)),
      ("consumedChekhovPayoff", jNat (consumedChekhovPayoff s)),
      ("inAporia", jBool (inAporia s)),
      ("aporiaAgents", jArr ((aporiaAgents s).map jStr)),
      ("satisfiedGoals", jNat (satisfiedGoalsCount s)),
      ("totalGoals", jNat s.inner.goals.length)
    ]),
    ("agents", jArr (s.agents.map (fun a =>
      jObj [("id", jStr a.id), ("name", jStr a.name), ("archetype", jStr a.archetype)]))),
    ("factDefs", jArr (s.factDefs.map (fun f =>
      jObj [("id", jStr f.id), ("label", jStr f.label), ("locHint", jStr f.locHint)]))),
    ("env", jObj [
      ("locations", jArr (s.env.locations.map (fun l =>
        jObj [("id", jStr l.id), ("name", jStr l.name)]))),
      ("edges", jArr (s.env.edges.map (fun e => jArr [jStr e.1, jStr e.2]))),
      ("agentLocs", jArr (s.env.agentLocs.map (fun p =>
        jObj [("agent", jStr p.1), ("loc", jStr p.2)]))),
      ("items", jArr (s.env.items.map (fun it =>
        jObj [
          ("id", jStr it.id),
          ("name", jStr it.name),
          ("holder", holderToJson it.holder),
          ("chekhovWeight", jNat it.chekhovWeight),
          ("hidden", jBool it.hidden)
        ]))),
      ("facts", jArr (s.env.facts.map (fun p =>
        jObj [("id", jStr p.1), ("value", jBool p.2)])))
    ]),
    ("inner", jObj [
      ("beliefs", jArr (s.inner.beliefs.map (fun b =>
        let real := getFact s.env b.factId
        let ironic := match real with | some rv => rv != b.value | none => false
        jObj [
          ("agent", jStr b.agent),
          ("factId", jStr b.factId),
          ("value", jBool b.value),
          ("ironic", jBool ironic)
        ]))),
      ("metaBeliefs", jArr (s.inner.metaBeliefs.map (fun m =>
        let actual := getBelief s.inner m.subject m.factId
        let ironic := match actual with | some av => av != m.value | none => false
        jObj [
          ("holder", jStr m.holder),
          ("subject", jStr m.subject),
          ("factId", jStr m.factId),
          ("value", jBool m.value),
          ("ironic", jBool ironic)
        ]))),
      ("vows", jArr (s.inner.vows.map (fun v =>
        jObj [
          ("id", jStr v.id),
          ("agent", jStr v.agent),
          ("kind", vowKindToJson v.kind),
          ("label", jStr v.label),
          ("active", jBool v.active)
        ]))),
      ("goals", jArr (s.inner.goals.map (fun g =>
        jObj [
          ("agent", jStr g.agent),
          ("label", jStr g.label),
          ("satisfied", jBool (goalSatisfied s g))
        ])))
    ]),
    ("extra", jObj [
      ("relations", jArr (s.extra.relations.map (fun r =>
        jObj [
          ("src", jStr r.src),
          ("dst", jStr r.dst),
          ("trust", jInt r.trust),
          ("desire", jInt r.desire),
          ("suspicion", jInt r.suspicion),
          ("debt", jInt r.debt)
        ]))),
      ("laws", jArr (s.extra.laws.map (fun l =>
        jObj [
          ("id", jStr l.id),
          ("name", jStr l.name),
          ("enforcer", jStr l.enforcer),
          ("forbiddenFact", jStr l.forbiddenFact),
          ("active", jBool l.active),
          ("defied", jBool l.defied),
          ("enforced", jBool l.enforced)
        ]))),
      ("oppositions", jArr (s.extra.oppositions.map (fun op =>
        jObj [
          ("id", jStr op.id),
          ("poleA", jStr op.poleA),
          ("poleB", jStr op.poleB),
          ("tension", jInt op.tension),
          ("inverted", jBool op.inverted)
        ]))),
      ("supplements", jArr (s.extra.supplements.map (fun sup =>
        jObj [
          ("id", jStr sup.id),
          ("actor", jStr sup.actor),
          ("label", jStr sup.label),
          ("reframedLaw", jStr sup.reframedLaw),
          ("newFact", jStr sup.newFact)
        ])))
    ])
  ]

def beatToJson (prevState : WorldState) (b : Wonder.Engine.BeatRecord) : String :=
  jObj [
    ("step", jNat b.stepIndex),
    ("action", actionToJson prevState b.action),
    ("description", jStr b.description),
    ("plane", jStr (planeToStr b.plane)),
    ("energy", jInt b.energy),
    ("tags", jArr (b.tags.map jStr)),
    ("stateAfter", worldStateToJson b.stateAfter)
  ]

def plotToJson (s0 : WorldState) (p : Wonder.Engine.PlotCandidate) : String :=
  let rec encodeBeats (prev : WorldState) : List Wonder.Engine.BeatRecord → List String
    | [] => []
    | b :: rest => beatToJson prev b :: encodeBeats b.stateAfter rest
  jObj [
    ("id", jStr p.id),
    ("title", jStr p.title),
    ("archetype", jStr p.archetype),
    ("totalScore", jInt p.totalScore),
    ("verified", jBool p.verified),
    ("leviStraussInversion", jBool (leviStraussInversion s0 p.finalState)),
    ("badges", jArr (p.badges.map jStr)),
    ("beats", jArr (encodeBeats s0 p.beats)),
    ("finalState", worldStateToJson p.finalState)
  ]

def blockedMoveToJson (s : WorldState) (bm : Wonder.Engine.BlockedMove) : String :=
  jObj [
    ("action", actionToJson s bm.action),
    ("description", jStr bm.description),
    ("reason", jStr bm.reason),
    ("vowBlocked", jBool bm.vowBlocked)
  ]

def worldSummaryToJson (w : Wonder.Engine.WorldEntry) : String :=
  jObj [
    ("id", jStr w.id),
    ("name", jStr w.name),
    ("subtitle", jStr w.subtitle),
    ("philosophicalFrame", jStr w.philosophicalFrame),
    ("canonicalTitle", jStr w.canonicalTitle),
    ("canonicalWires", jArr (w.canonicalActions.map (fun a => jStr (actionToWire a)))),
    ("initialState", worldStateToJson w.initialState)
  ]

def theoremsToJson : String :=
  let entries := [
    ("item_linear_conservation", "Wonder/Core/Theorems.lean",
      "Linear Logic Conservation: every legal Step preserves exact Chekhov item identities (no cloning or deletion)."),
    ("plot_preserves_item_conservation", "Wonder/Core/Theorems.lean",
      "Inductive Multi-Beat Conservation: item identity invariance holds across arbitrary-length PlotProof traces."),
    ("inviolable_vow_respected", "Wonder/Core/Theorems.lean",
      "Character Axiom Integrity: no non-supplement Step in any verified plot can violate an active inviolable vow."),
    ("step_monotonic_time", "Wonder/Core/Theorems.lean",
      "Temporal Monotonicity: every narrative Step strictly advances discrete time by +1."),
    ("plotProof_of_exec", "Wonder/Core/Theorems.lean",
      "Curry-Howard Soundness: every trace accepted by the computable engine constructs a genuine Lean PlotProof witness."),
    ("purloined_letter_canonical_plot", "Wonder/Worlds/PurloinedLetter.lean",
      "Poe/Lacan Canonical Proof: 5-beat Purloined Letter trace is a verified PlotProof achieving Lévi-Strauss role inversion."),
    ("antigone_tragic_aporia_reachable", "Wonder/Worlds/Antigone.lean",
      "Tragedy as Formal Aporia: Antigone's 5-beat clash of Polis vs. Oikos is a verified PlotProof reaching inAporia = true."),
    ("antigone_supplement_escape", "Wonder/Worlds/Antigone.lean",
      "Derridean Supplement Proof: from Antigone's tragic Aporia, a Supplement legally suspends the deadlocked Edict and inverts the opposition."),
    ("noir_chamber_twist_proof", "Wonder/Worlds/NoirChamber.lean",
      "The Glass Alibi Proof: 7-beat neo-noir trace verified with Lévi-Strauss inversion and Vance's tragic aporia.")
  ]
  jObj [
    ("leanToolchain", jStr "leanprover/lean4:v4.36.0"),
    ("sorryCount", jNat 0),
    ("theorems", jArr (entries.map (fun (name, file, desc) =>
      jObj [("name", jStr name), ("file", jStr file), ("statement", jStr desc), ("status", jStr "PROVED")])))
  ]

end Wonder.Json
