import Wonder

open Wonder
open Wonder.Engine
open Wonder.WorldSpec
open Wonder.Json

structure CliConfig where
  mode : String := "worlds"
  worldId : String := "purloined-letter"
  worldFile : Option String := none
  depth : Nat := 5
  beam : Nat := 18
  topK : Nat := 5
  seed : Nat := 0
  chaos : Nat := 0
  lens : String := "balanced"
  waveform : String := "flat"
  requireKinds : List String := []
  offscreenTicks : Nat := 2
  excludeAgents : List String := []
  allowSupplements : Option Bool := none
  mutations : List String := []
  actions : List String := []

def parseArgs : List String → CliConfig → CliConfig
  | [], cfg => cfg
  | "--worlds" :: rest, cfg => parseArgs rest { cfg with mode := "worlds" }
  | "--theorems" :: rest, cfg => parseArgs rest { cfg with mode := "theorems" }
  | "--solve" :: rest, cfg => parseArgs rest { cfg with mode := "solve" }
  | "--step" :: rest, cfg => parseArgs rest { cfg with mode := "step" }
  | "--offscreen" :: rest, cfg => parseArgs rest { cfg with mode := "offscreen" }
  | "--world" :: w :: rest, cfg => parseArgs rest { cfg with worldId := w }
  | "--world-file" :: wf :: rest, cfg => parseArgs rest { cfg with worldFile := some wf }
  | "--depth" :: d :: rest, cfg =>
      let dn := d.toNat?.getD 5
      parseArgs rest { cfg with depth := dn }
  | "--beam" :: b :: rest, cfg =>
      let bn := b.toNat?.getD 18
      parseArgs rest { cfg with beam := bn }
  | "--topk" :: k :: rest, cfg =>
      let kn := k.toNat?.getD 5
      parseArgs rest { cfg with topK := kn }
  | "--seed" :: s :: rest, cfg =>
      let sn := s.toNat?.getD 0
      parseArgs rest { cfg with seed := sn }
  | "--chaos" :: c :: rest, cfg =>
      let cn := c.toNat?.getD 0
      parseArgs rest { cfg with chaos := cn }
  | "--lens" :: l :: rest, cfg =>
      parseArgs rest { cfg with lens := l }
  | "--waveform" :: wf :: rest, cfg =>
      parseArgs rest { cfg with waveform := wf }
  | "--require" :: rk :: rest, cfg =>
      parseArgs rest { cfg with requireKinds := cfg.requireKinds ++ [rk] }
  | "--ticks" :: t :: rest, cfg =>
      let tn := t.toNat?.getD 2
      parseArgs rest { cfg with offscreenTicks := tn }
  | "--exclude" :: ex :: rest, cfg =>
      parseArgs rest { cfg with excludeAgents := cfg.excludeAgents ++ [ex] }
  | "--no-supplements" :: rest, cfg =>
      parseArgs rest { cfg with allowSupplements := some false }
  | "--allow-supplements" :: rest, cfg =>
      parseArgs rest { cfg with allowSupplements := some true }
  | "--mutate" :: m :: rest, cfg =>
      parseArgs rest { cfg with mutations := cfg.mutations ++ [m] }
  | "--action" :: a :: rest, cfg =>
      parseArgs rest { cfg with actions := cfg.actions ++ [a] }
  | _ :: rest, cfg => parseArgs rest cfg

def loadTargetWorld (cfg : CliConfig) : IO (Option WorldEntry) := do
  match cfg.worldFile with
  | some path =>
      try
        let content ← IO.FS.readFile path
        return some (parseWorldSpec content)
      catch _ =>
        return none
  | none =>
      return findWorld cfg.worldId

def main (args : List String) : IO UInt32 := do
  let cfg := parseArgs args {}
  match cfg.mode with
  | "worlds" =>
      let out := jObj [
        ("ok", jBool true),
        ("worlds", jArr (allWorlds.map worldSummaryToJson))
      ]
      IO.println out
      return 0
  | "theorems" =>
      IO.println theoremsToJson
      return 0
  | "solve" =>
      match ← loadTargetWorld cfg with
      | none =>
          IO.println (jObj [("ok", jBool false), ("error", jStr s!"Unknown world: {cfg.worldId}")])
          return 1
      | some w =>
          let muts := cfg.mutations.filterMap parseMutationWire
          let s1 := applyMutations w.initialState muts
          let s0 := match cfg.allowSupplements with
            | some allow => { s1 with allowSupplements := allow }
            | none => s1
          let canonicalOpt :=
            if w.canonicalActions.isEmpty then none
            else buildPlotFromActions s0 "canonical" w.canonicalTitle w.canonicalActions
          let emergent := searchPlots s0 cfg.depth cfg.beam cfg.topK cfg.seed cfg.chaos cfg.lens cfg.requireKinds cfg.waveform
          let plots :=
            match canonicalOpt with
            | some cp => cp :: emergent
            | none => emergent
          let legal0 := (legalActions s0).map (actionToJson s0)
          let blocked0 := (blockedMoves s0).map (blockedMoveToJson s0)
          let out := jObj [
            ("ok", jBool true),
            ("worldId", jStr w.id),
            ("worldName", jStr w.name),
            ("seed", jNat cfg.seed),
            ("chaos", jNat cfg.chaos),
            ("lens", jStr cfg.lens),
            ("waveform", jStr cfg.waveform),
            ("initialState", worldStateToJson s0),
            ("canonicalStillLegal", jBool (w.canonicalActions.isEmpty || canonicalOpt.isSome)),
            ("plots", jArr (plots.map (plotToJson s0))),
            ("legalNextFromInit", jArr legal0),
            ("blockedFromInit", jArr blocked0)
          ]
          IO.println out
          return 0
  | "step" =>
      match ← loadTargetWorld cfg with
      | none =>
          IO.println (jObj [("ok", jBool false), ("error", jStr s!"Unknown world: {cfg.worldId}")])
          return 1
      | some w =>
          let muts := cfg.mutations.filterMap parseMutationWire
          let s1 := applyMutations w.initialState muts
          let s0 := match cfg.allowSupplements with
            | some allow => { s1 with allowSupplements := allow }
            | none => s1
          let parsedActs := cfg.actions.filterMap parseActionWire
          match buildPlotFromActions s0 "custom" "Interactive Proof Trace" parsedActs with
          | none =>
              IO.println (jObj [("ok", jBool false), ("error", jStr "One or more actions violate Lean legality constraints")])
              return 1
          | some trace =>
              let cur := trace.finalState
              let legalNext := (legalActions cur).map (actionToJson cur)
              let blockedNext := (blockedMoves cur).map (blockedMoveToJson cur)
              let out := jObj [
                ("ok", jBool true),
                ("worldId", jStr w.id),
                ("initialState", worldStateToJson s0),
                ("trace", plotToJson s0 trace),
                ("currentState", worldStateToJson cur),
                ("legalNext", jArr legalNext),
                ("blockedNext", jArr blockedNext)
              ]
              IO.println out
              return 0
  | "offscreen" =>
      match ← loadTargetWorld cfg with
      | none =>
          IO.println (jObj [("ok", jBool false), ("error", jStr s!"Unknown world: {cfg.worldId}")])
          return 1
      | some w =>
          let muts := cfg.mutations.filterMap parseMutationWire
          let s1 := applyMutations w.initialState muts
          let s0 := match cfg.allowSupplements with
            | some allow => { s1 with allowSupplements := allow }
            | none => s1
          let (sFinal, offBeats) := runOffscreenTicks s0 cfg.offscreenTicks cfg.excludeAgents cfg.seed cfg.chaos
          let acts := offBeats.map (·.action)
          let verified := (execActions s0 acts) == some sFinal
          let rec encodeB (prev : WorldState) : List BeatRecord → List String
            | [] => []
            | b :: rest => beatToJson prev b :: encodeB b.stateAfter rest
          let out := jObj [
            ("ok", jBool true),
            ("worldId", jStr w.id),
            ("verified", jBool verified),
            ("ticks", jNat offBeats.length),
            ("beats", jArr (encodeB s0 offBeats)),
            ("finalState", worldStateToJson sFinal)
          ]
          IO.println out
          return 0
  | other =>
      IO.println (jObj [("ok", jBool false), ("error", jStr s!"Unknown mode: {other}")])
      return 1
