import Wonder.Engine.Search

namespace Wonder.WorldSpec

open Wonder
open Wonder.Engine

/-! ## Line-Oriented Dynamic World Loader (`.wspec`)
    Allows any user-prompted custom world synthesized by the World Architect to be
    solved, mutated, stepped, and formally verified by the compiled Lean 4 binary
    without recompilation latency — while inheriting all core theorems (`plotProof_of_exec`,
    `item_linear_conservation`, `inviolable_vow_respected`). -/

private def parseBool (s : String) : Bool :=
  s == "true" || s == "1"

private def parseVowKind (k target : String) : Option VowKind :=
  match k with
  | "neverBetray" => some (.neverBetray target)
  | "neverDeceive" => some (.neverDeceive target)
  | "keepSecret" => some (.keepSecret target)
  | "obeyLaw" => some (.obeyLaw target)
  | "protectItem" => some (.protectItem target)
  | "mustAvenge" => some (.mustAvenge target)
  | _ => none

private def parseGoalKind (k a1 a2 a3 : String) : Option GoalKind :=
  match k with
  | "holdItem" => some (.holdItem a1)
  | "agentKnows" => some (.agentKnows a1 a2 (parseBool a3))
  | "lawDefied" => some (.lawDefied a1)
  | "lawEnforced" => some (.lawEnforced a1)
  | "betrayalOf" => some (.betrayalOf a1)
  | _ => none

private def parseHolder (k id : String) : ItemHolder :=
  match k with
  | "atLoc" => .atLoc id
  | "consumed" => .consumed id
  | _ => .heldBy id

def emptyWorld : WorldEntry := {
  id := "custom-world"
  name := "Custom World"
  subtitle := "Prompt-Synthesized Formal World"
  philosophicalFrame := "Emergent formal world synthesized from natural language."
  initialState := {
    step := 0
    agents := []
    factDefs := []
    env := { locations := [], edges := [], agentLocs := [], items := [], facts := [] }
    inner := { beliefs := [], metaBeliefs := [], vows := [], goals := [] }
    extra := { relations := [], laws := [], oppositions := [], supplements := [] }
    allowSupplements := true
  }
  canonicalActions := []
  canonicalTitle := "Canonical Twist"
}

def parseLine (w : WorldEntry) (line : String) : WorldEntry :=
  let s := w.initialState
  match line.splitOn "|" with
  | ["WORLD", id, name, subtitle, phil, allowSup] =>
      { w with
        id := id
        name := name
        subtitle := subtitle
        philosophicalFrame := phil
        initialState := { s with allowSupplements := parseBool allowSup } }
  | ["AGENT", id, name, arch] =>
      { w with initialState := { s with agents := s.agents ++ [{ id := id, name := name, archetype := arch }] } }
  | ["LOC", id, name] =>
      { w with initialState := { s with env := { s.env with locations := s.env.locations ++ [{ id := id, name := name }] } } }
  | ["EDGE", l1, l2] =>
      { w with initialState := { s with env := { s.env with edges := s.env.edges ++ [(l1, l2)] } } }
  | ["AGENTLOC", a, l] =>
      { w with initialState := { s with env := { s.env with agentLocs := s.env.agentLocs ++ [(a, l)] } } }
  | ["ITEM", id, name, hk, hid, cw, hidFlag] =>
      let it : ItemState := {
        id := id
        name := name
        holder := parseHolder hk hid
        chekhovWeight := cw.toNat?.getD 8
        hidden := parseBool hidFlag
      }
      { w with initialState := { s with env := { s.env with items := s.env.items ++ [it] } } }
  | ["FACTDEF", id, label, locHint] =>
      { w with initialState := { s with factDefs := s.factDefs ++ [{ id := id, label := label, locHint := locHint }] } }
  | ["FACT", id, val] =>
      { w with initialState := { s with env := { s.env with facts := s.env.facts ++ [(id, parseBool val)] } } }
  | ["BELIEF", ag, fid, val] =>
      { w with initialState := { s with inner := { s.inner with beliefs := s.inner.beliefs ++ [{ agent := ag, factId := fid, value := parseBool val }] } } }
  | ["META", holder, subj, fid, val] =>
      { w with initialState := { s with inner := { s.inner with metaBeliefs := s.inner.metaBeliefs ++ [{ holder := holder, subject := subj, factId := fid, value := parseBool val }] } } }
  | ["VOW", id, ag, kind, target, label, active] =>
      match parseVowKind kind target with
      | some vk =>
          let v : Vow := { id := id, agent := ag, kind := vk, label := label, active := parseBool active }
          { w with initialState := { s with inner := { s.inner with vows := s.inner.vows ++ [v] } } }
      | none => w
  | ["GOAL", ag, kind, a1, a2, a3, label] =>
      match parseGoalKind kind a1 a2 a3 with
      | some gk =>
          let g : Goal := { agent := ag, kind := gk, label := label }
          { w with initialState := { s with inner := { s.inner with goals := s.inner.goals ++ [g] } } }
      | none => w
  | ["REL", src, dst, tr, des, sus, deb] =>
      let r : Relation := {
        src := src
        dst := dst
        trust := tr.toInt?.getD 0
        desire := des.toInt?.getD 0
        suspicion := sus.toInt?.getD 0
        debt := deb.toInt?.getD 0
      }
      { w with initialState := { s with extra := { s.extra with relations := s.extra.relations ++ [r] } } }
  | ["LAW", id, name, enforcer, ffact, active] =>
      let l : SymbolicLaw := {
        id := id
        name := name
        enforcer := enforcer
        forbiddenFact := ffact
        active := parseBool active
      }
      { w with initialState := { s with extra := { s.extra with laws := s.extra.laws ++ [l] } } }
  | ["OPP", id, pA, pB, tens] =>
      let o : SemioticOpposition := {
        id := id
        poleA := pA
        poleB := pB
        tension := tens.toInt?.getD 5
      }
      { w with initialState := { s with extra := { s.extra with oppositions := s.extra.oppositions ++ [o] } } }
  | _ => w

def parseWorldSpec (content : String) : WorldEntry :=
  let lines := (content.replace "\r" "").splitOn "\n"
  lines.foldl parseLine emptyWorld

end Wonder.WorldSpec
