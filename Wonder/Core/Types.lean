namespace Wonder

/-- Narrative Plane classification matching the tripartite architecture:
    Environment (The Real), Inner-Thought (Epistemic/Imaginary), Extra-Thought (Symbolic/Unconscious). -/
inductive Plane where
  | env
  | inner
  | extra
  | supplement
  deriving Repr, BEq, DecidableEq

structure Agent where
  id : String
  name : String
  archetype : String
  deriving Repr, BEq, DecidableEq

structure Location where
  id : String
  name : String
  deriving Repr, BEq, DecidableEq

/-- Linear Resource Holder: an item exists in exactly one place or is consumed.
    Guarantees linear-logic conservation (no cloning of Chekhov's guns). -/
inductive ItemHolder where
  | atLoc (locId : String)
  | heldBy (agentId : String)
  | consumed (byAgent : String)
  deriving Repr, BEq, DecidableEq

structure ItemState where
  id : String
  name : String
  holder : ItemHolder
  chekhovWeight : Nat
  hidden : Bool := false
  deriving Repr, BEq, DecidableEq

structure FactDef where
  id : String
  label : String
  locHint : String := ""
  deriving Repr, BEq, DecidableEq

/-- Plane 1: Environment (The Real) — objective spatial topology, linear items, physical facts. -/
structure EnvState where
  locations : List Location
  edges : List (String × String)
  agentLocs : List (String × String)
  items : List ItemState
  facts : List (String × Bool)
  deriving Repr, BEq, DecidableEq

/-- Inviolable Character Axioms (Vows). Once active, non-supplement transitions cannot violate them. -/
inductive VowKind where
  | neverBetray (target : String)
  | neverDeceive (target : String)
  | keepSecret (factId : String)
  | obeyLaw (lawId : String)
  | protectItem (itemId : String)
  | mustAvenge (factId : String)
  deriving Repr, BEq, DecidableEq

structure Vow where
  id : String
  agent : String
  kind : VowKind
  label : String
  active : Bool := true
  deriving Repr, BEq, DecidableEq

structure Belief where
  agent : String
  factId : String
  value : Bool
  deriving Repr, BEq, DecidableEq

/-- 2nd-order Theory of Mind (3D Epistemic Tensor):
    `holder` believes that `subject` believes `factId = value`. -/
structure MetaBelief where
  holder : String
  subject : String
  factId : String
  value : Bool
  deriving Repr, BEq, DecidableEq

inductive GoalKind where
  | holdItem (itemId : String)
  | agentKnows (agent : String) (factId : String) (val : Bool)
  | lawDefied (lawId : String)
  | lawEnforced (lawId : String)
  | betrayalOf (target : String)
  deriving Repr, BEq, DecidableEq

structure Goal where
  agent : String
  kind : GoalKind
  label : String
  deriving Repr, BEq, DecidableEq

/-- Plane 2: Inner-Thought (The Imaginary / Epistemic) — conscious beliefs, 2nd-order mindreading, vows, goals. -/
structure InnerState where
  beliefs : List Belief
  metaBeliefs : List MetaBelief
  vows : List Vow
  goals : List Goal
  deriving Repr, BEq, DecidableEq

/-- Relational Matrix entry (Agent × Agent) inside Extra-Thought. -/
structure Relation where
  src : String
  dst : String
  trust : Int
  desire : Int
  suspicion : Int
  debt : Int
  deriving Repr, BEq, DecidableEq

/-- Trans-individual Symbolic Law / Taboo operating outside any single agent's head. -/
structure SymbolicLaw where
  id : String
  name : String
  enforcer : String
  forbiddenFact : String
  active : Bool := true
  defied : Bool := false
  enforced : Bool := false
  deriving Repr, BEq, DecidableEq

/-- Lévi-Strauss / Greimas Semiotic Opposition tracked across time. -/
structure SemioticOpposition where
  id : String
  poleA : String
  poleB : String
  tension : Int
  inverted : Bool := false
  deriving Repr, BEq, DecidableEq

/-- Derridean Supplement: an explicit frame-breaking signifier introduced under Aporia. -/
structure SupplementRecord where
  id : String
  actor : String
  label : String
  reframedLaw : String
  newFact : String
  deriving Repr, BEq, DecidableEq

/-- Plane 3: Extra-Thought (The Symbolic / Unconscious) — relational matrix, symbolic laws, semiotic oppositions, supplements. -/
structure ExtraState where
  relations : List Relation
  laws : List SymbolicLaw
  oppositions : List SemioticOpposition
  supplements : List SupplementRecord
  deriving Repr, BEq, DecidableEq

/-- Complete coupled multi-matrix WorldState at discrete narrative time `step`. -/
structure WorldState where
  step : Nat
  agents : List Agent
  factDefs : List FactDef
  env : EnvState
  inner : InnerState
  extra : ExtraState
  allowSupplements : Bool := true
  deriving Repr, BEq, DecidableEq

/-- Narrative Inference Rules spanning Environment, Inner-Thought, Extra-Thought, and Derridean Supplements. -/
inductive Action where
  -- Plane 1: Environment (The Real)
  | move (actor : String) (toLoc : String)
  | take (actor : String) (itemId : String)
  | swap (actor : String) (victim : String) (takenItem : String) (plantedItem : String)
  | useChekhov (actor : String) (itemId : String) (target : String) (factId : String)
  -- Plane 2: Inner-Thought (Epistemic / Psychological)
  | observe (actor : String) (factId : String)
  | deduce (actor : String) (subject : String) (factId : String)
  | confess (actor : String) (listener : String) (factId : String)
  | deceive (actor : String) (victim : String) (factId : String) (falseVal : Bool)
  | realize (actor : String) (factId : String)
  -- Plane 3: Extra-Thought (Symbolic / Structural)
  | defyLaw (actor : String) (lawId : String)
  | enforceLaw (actor : String) (lawId : String) (target : String)
  | forgePact (actor : String) (partner : String)
  | betray (actor : String) (victim : String)
  -- Derridean Supplement (Frame-Breaking under Aporia)
  | supplement (actor : String) (lawId : String) (label : String) (newFact : String)
  deriving Repr, BEq, DecidableEq

def Action.plane : Action → Plane
  | .move .. => .env
  | .take .. => .env
  | .swap .. => .env
  | .useChekhov .. => .env
  | .observe .. => .inner
  | .deduce .. => .inner
  | .confess .. => .inner
  | .deceive .. => .inner
  | .realize .. => .inner
  | .defyLaw .. => .extra
  | .enforceLaw .. => .extra
  | .forgePact .. => .extra
  | .betray .. => .extra
  | .supplement .. => .supplement

def Action.actor : Action → String
  | .move a _ => a
  | .take a _ => a
  | .swap a _ _ _ => a
  | .useChekhov a _ _ _ => a
  | .observe a _ => a
  | .deduce a _ _ => a
  | .confess a _ _ => a
  | .deceive a _ _ _ => a
  | .realize a _ => a
  | .defyLaw a _ => a
  | .enforceLaw a _ _ => a
  | .forgePact a _ => a
  | .betray a _ => a
  | .supplement a _ _ _ => a

def Action.kindName : Action → String
  | .move .. => "move"
  | .take .. => "take"
  | .swap .. => "swap"
  | .useChekhov .. => "useChekhov"
  | .observe .. => "observe"
  | .deduce .. => "deduce"
  | .confess .. => "confess"
  | .deceive .. => "deceive"
  | .realize .. => "realize"
  | .defyLaw .. => "defyLaw"
  | .enforceLaw .. => "enforceLaw"
  | .forgePact .. => "forgePact"
  | .betray .. => "betray"
  | .supplement .. => "supplement"

end Wonder
