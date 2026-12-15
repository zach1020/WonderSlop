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

### 2. Calm Writer Studio (Default) + 1-Click `🔬 Formal Lab` Toggle
- **Writer-Friendly Default:** Opens into a serene, cream-paper literary studio (*Read & Weave*, *Continue My Draft*, *New Story*) with plain-English controls — keeping all matrices, wire codes, theorem ledgers, and blocked-plot-hole controls tucked cleanly behind a single **`🔬 Formal Lab`** toggle.
- **Half-Baked Draft Rescue (`✍️ Continue My Draft`):** Paste or upload `.txt`/`.md` of any unfinished story; WonderSlop extracts your characters, objects, secrets, and character rules into tweakable propositions (`POST /api/world/from-draft`), preserves your draft verbatim as Segment 0, and weaves airtight continuations, endings, or twists straight off your last sentence.
- **Prompt → Lean 4 Propositions & Interactive Design Interview:** Describe any wild premise or step through the 5-step Claude-Designer-style visual interview (with per-step **✨ Figure this step out** and 1-click **🎲 Figure EVERYTHING out for me**), solve emergent twist traces in milliseconds, and optionally emit + **live kernel-check a standalone `.lean` theorem file** (`lake env lean`, 0 `sorry`s).

### 3. Story Studio, Segment Weaving & PDF / EPUB Export (`5–20` Book Pages)
- **Unified AI Model Picker (Gemini, Claude, OpenAI, or Local Ollama):** Paste an API key once in the top bar and WonderSlop queries the provider live (`/api/ai/models`) to populate a dropdown of every model your key can use — powering **everything from the very top** (proposition formation, draft extraction, design interview, and story weaving), while keeping free local Ollama one click away.
- **Adversarial Literary Red-Teamer & Monte-Carlo Best-of-2 (`🔍 Red-Team`):** Toggle between *Fast (1-Pass)*, *Red-Team + Polish* (critic audits every passage for Lean logic, premature spoilers, AI clichés/slop, and dramatic interest → auto-revises if `< 8.2/10`), and *Monte-Carlo Best-of-2 + Red-Team* (competing rollouts scored head-to-head), plus a 1-click whole-story audit card with **Auto-Polish Weakest Passage**.
- **Segment-by-Segment Weaving + Live Progress Bar:** Streams one passage at a time (`/api/story/weave-segment`) with an animated progress bar, **✦ Weave Story**, **▶ Next Segment**, and **⏸ Pause** so you can start reading immediately while the next passage cooks.
- **Medium-Agnostic `StoryBlueprint` IR:** Compiles Lean proofs into scene contracts + a continuity ledger targeting `5–20` book-page short stories (`short_story` v1, architected for `screenplay`, `visual_short`, and `game_script` renderers next).
- **Pacing & Section Breaks:** Defaults to **Continuous (0 chapter breaks)** for authentic short-story flow, with **AI-Placed Breaks** (capped at 2–4 parts) and a clickable **Custom Break-Placer Ribbon** (`* * *`, Roman `I · II · III`, or Titled Sections).
- **Zero-Dependency Exports (`web/book_export.py`):** Download your finished story as a **`6×9"` Trade-Paperback PDF** (`↓ PDF`), an **Apple Books / Kindle EPUB 3** (`↓ EPUB`), or **Markdown** (`↓ .md`). Includes 2 handcrafted showcase stories (*The Inverted Gaze* `~7.4 pp` and *Dust Against Brass* `~5.3 pp`), Local Ollama auto-discovery, and optional BYOK Gemini/OpenAI support.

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
