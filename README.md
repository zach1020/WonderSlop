# WonderSlop (The Wonder Engine)

> **Formal Narrative Calculus in Lean 4 + Interactive Story Lab**  
> *"Reduce the plot of stories to a series of inviolable, yet surprising and emergent, logical propositions in Lean — characters interacting across a multi-matrix of Environment, Inner-Thought, and Extra-Thought through proof-based evolutions in time."*

---

## What Is WonderSlop?

**WonderSlop** is a machine-checked **Lean 4 (`v4.36.0`)** narrative calculus paired with a zero-dependency local Web Lab (**Story Architect**, **Interactive Design Interview Artifact**, **Live 3-Plane Multi-Matrix**, and **5–20 Book-Page Short Story Studio**).

- **Curry-Howard for Fiction:** Premises and character vows are typed axioms ($\Gamma_0$); scenes are linear, resource-sensitive inference rules (`Step : WorldState → Action → WorldState → Prop`); plots are genuine Lean 4 proof terms (`PlotProof`).
- **Tripartite Multi-Matrix (`Env × Inner × Extra`):**
  1. **Environment (*The Real*):** Spatial topology, agent positions, **linear-logic conserved Chekhov items** (uncloneable), and objective facts.
  2. **Inner-Thought (*Epistemic Tensor*):** 1st-order beliefs (`Agent × Fact`), 2nd-order Theory of Mind (`Agent × Agent × Fact` — *who thinks whom believes what*), inviolable character vows (`Vow`), and character goals.
  3. **Extra-Thought (*Symbolic Matrix*):** `Agent × Agent` relational heatmap (`trust`, `desire`, `suspicion`, `debt`), trans-individual Symbolic Laws, Lévi-Strauss / Greimas semiotic oppositions, and **Derridean Supplements**.
- **Lévi-Strauss × Derrida Toggle:** Run in **Strict Lévi-Strauss Mode** (closed structuralist necessity, role inversions, and formal tragic **Aporia**) or **Derrida Play Mode** (allowing frame-breaking **Supplements** only when deadlocked in Aporia / high tension).

---

## Core Features

### 1. Lean 4 Kernel (`Wonder/`, 0 external deps, **9 proved theorems, 0 `sorry`s**)
- `item_linear_conservation` & `plot_preserves_item_conservation` — Chekhov's guns cannot be cloned or deleted.
- `inviolable_vow_respected` — No non-supplement `Step` can violate an active character vow.
- `step_monotonic_time` & `plotProof_of_exec` — Computable soundness linking the beam-search proof explorer directly to formal `PlotProof` derivation terms.
- **3 Built-In Verified Literary Worlds:**
  - **The Purloined Letter** (`Wonder/Worlds/PurloinedLetter.lean`) — Poe / Lacan / Derrida benchmark (`purloined_letter_canonical_plot`, `purloined_letter_inversion_verified`).
  - **Antigone's Aporia** (`Wonder/Worlds/Antigone.lean`) — Sophocles / Hegel / Derrida clash of Polis vs. Oikos (`antigone_tragic_aporia_reachable`, `antigone_supplement_escape`).
  - **The Glass Alibi** (`Wonder/Worlds/NoirChamber.lean`) — Original neo-noir chamber sandbox (`noir_chamber_twist_proof`).

### 2. Story Architect & Interactive Design Interview Artifact
- **Prompt → Lean 4 Propositions:** Describe any wild premise in your own words (e.g., *"a wild sci-fi short story about telepathic orbital lizards with a crazy twist at the end"*). WonderSlop synthesizes a validated 3-plane `.wspec` world, suggests Lean propositions, solves emergent twist traces in milliseconds, and can emit + **live kernel-check a standalone `.lean` theorem file** (`lake env lean`, 0 `sorry`s).
- **Interactive Design Interview (Claude-Designer Style):** 5-step visual card interview (`Premise → Twist → Voice → Length & Breaks → Lean Prop Review`) with per-step **✨ Figure this step out** and 1-click **🎲 Figure EVERYTHING out for me**.

### 3. Story Studio & Proof-Synced Book Reader (`5–20` Book Pages)
- **Medium-Agnostic `StoryBlueprint` IR:** Compiles Lean proofs into scene contracts + a continuity ledger targeting `5–20` book-page short stories (`short_story` v1, architected for `screenplay`, `visual_short`, and `game_script` renderers next).
- **Pacing & Section Breaks:** Defaults to **Continuous (0 chapter breaks)** for authentic short-story flow, with **AI-Placed Breaks** (capped at 2–4 parts) and a clickable **Custom Break-Placer Ribbon** (`* * *`, Roman `I · II · III`, or Titled Movements).
- **Proof-Synchronized Reading:** Includes 2 handcrafted showcase stories (*The Inverted Gaze* `~7.4 pp` and *Dust Against Brass* `~5.3 pp`), Cream Paper / Obsidian Ink themes, clickable Lean margin anchors syncing the live 3-plane matrix, Local Ollama auto-discovery, BYOK Gemini/OpenAI support, Prompt Pack `.md`, and Story `.md` export.

---

## Quickstart

### Prerequisites
- [Lean 4 (`elan` / `lake`)](https://lean-lang.org/) — toolchain pinned to `leanprover/lean4:v4.36.0`
- Python 3.9+ (zero pip dependencies — standard library only!)
- *(Optional)* [Ollama](https://ollama.com/) running locally for offline LLM world-building & story weaving, or a `GEMINI_API_KEY` / `OPENAI_API_KEY`

### Build, Test & Launch

```bash
# 1. Build the Lean 4 kernel & native CLI binary (0 sorrys)
lake build

# 2. Run the full end-to-end verification suite
python3 tests/test_wonder_e2e.py

# 3. Launch the Wonder Engine Lab at http://127.0.0.1:8788
bash scripts/start_lab.sh
```

---

## License

MIT
