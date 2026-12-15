# WonderSlop (The Wonder Engine)

> **Formal Narrative Calculus in Lean 4 + Fiction, Screenplay & Fractal Novel Studio**  
> *"Reduce the plot of stories—and nested novels—to inviolable, surprising, emergent logical propositions in Lean 4, then weave them into 5–36 page short stories, dialogue-heavy Fountain screenplays, or multi-chapter fractal novels with zero plot holes."*

![WonderSlop Library — Stories that keep their promises](docs/screenshots/library-home.png)

<details open>
<summary><strong>Tour the UI — Paper &amp; Obsidian Ink Studio, 1-Click Formal Lab &amp; Genre Transplant</strong></summary>

| Calm Writer Studio (Paper Stock) | Writer Studio (Obsidian Ink) |
| :---: | :---: |
| ![Writer Studio in Paper mode](docs/screenshots/writer-studio.png) | ![Writer Studio in Obsidian Ink mode](docs/screenshots/writer-studio-ink.png) |
| *Illuminated drop caps, POV epistemic masking, Story Rules, Highlight-to-Rewrite, and live **Say vs. Mean** marginalia.* | *Switch between cream paper and obsidian ink anytime for late-night writing &amp; reading.* |

| 1-Click Formal Lab (`Env × Inner × Extra`) | Eat a Book &amp; Isomorphic Genre Transplant |
| :---: | :---: |
| ![Formal Lab 3-plane multi-matrix and sparkline](docs/screenshots/formal-lab.png) | ![Eat a Book and Genre Transplant bijection](docs/screenshots/classics-transplant.png) |
| *Live Dramatic Irony vs. Tension sparkline, Formal Aporia detection, blocked plot holes, and `⊢ Kernel-Check .lean`.* | *Distill public-domain classics to their Lean 4 skeleton and re-skin them 1-to-1 into any setting.* |

</details>

---

## ⚡ Easiest Way to Run This (Hand It to Your AI!)

Not a coder? No problem. Open **Claude Code, Antigravity, Cursor, Codex, or Gemini CLI** and paste this single message:

> **"Clone `https://github.com/zach1020/WonderSlop`, follow the `Instructions for AI Agents` section in its README.md to install Lean 4 if needed, build it, run the tests, start the local server, and open it in my browser."**

Once it opens in your browser:
1. Click the **AI Model** button in the top-right corner, pick **Google Gemini**, **Anthropic Claude**, **OpenAI** *(paste your API key — it automatically lists every model your key can use!)*, or **Local Ollama** (free & offline).
2. Click **✨ New Story** *(Blurb-to-Pipes Story Director with **🎲 Randomize scenario**, Short Story vs. Fountain Screenplay, Dramatic Lenses, Stage Topologies, Openings/Endings & up to **36 pages**)*, **📚 Novel** *(v3 **Fractal Novel Studio & Showrunner's Corkboard** with stories-within-stories, Unreliable Narrator Diffs, Dormant Chekhov Ledgers, Silent Offscreen Ticks & Retro-Seeding)*, or **✍️ Continue My Draft** *(paste a half-baked story to extract its hidden logic and generate airtight endings/continuations)*.
3. Use the **Title Maker** to type or generate 6 title options, weave with **Red-Team / Monte-Carlo**, and export directly to **Microsoft Word (`.docx`)**, **PDF** (`6×9"` paperback or US Letter Courier 12pt screenplay), **Fountain (`.fountain`)**, **EPUB 3**, or **Markdown**!
4. Browse real exported outputs in **[zach1020/WonderSlop-samples](https://github.com/zach1020/WonderSlop-samples)**!

---

## 🤖 Instructions for AI Agents & LLMs Installing WonderSlop

*If a user asked you to install, run, or extend WonderSlop, follow these exact steps in order.*

### Step 1 — Clone & Check Prerequisites
WonderSlop has **zero Python/npm dependencies** (Python 3.9+ stdlib only) and **zero external Lean package dependencies**. It only needs `lean`/`lake` (via `elan`) and `python3`.

```bash
git clone https://github.com/zach1020/WonderSlop.git
cd WonderSlop
which python3 lake elan || true
```

- **If `lake` / `elan` is NOT installed** (macOS / Linux):
  ```bash
  curl https://elan.lean-lang.org/elan-init.sh -sSf | sh -s -- -y --default-toolchain leanprover/lean4:v4.36.0
  export PATH="$HOME/.elan/bin:$PATH"
  ```
  *(On Windows, use WSL2 or install `elan` via `winget install LeanProver.elan`.)*
- `lean-toolchain` pins `leanprover/lean4:v4.36.0`; `lake build` will automatically fetch it if `elan` is installed.

### Step 2 — Build the Lean 4 Kernel & Verify Everything Passes
```bash
lake build
python3 tests/test_wonder_e2e.py
```
- Expected: `Build completed successfully (36 jobs)` with **0 errors, 0 `sorry`s**, and `ALL WONDER ENGINE E2E TESTS PASSED!`.
- **Never skip `lake build`** — the Python web backend shells out to the compiled native binary at `.lake/build/bin/wonder-engine`.

### Step 3 — Start the Server Without Disturbing Other Local Apps
Default port is **`8788`**. Check if `8788` is free first; if another app is using it, pass any free port (e.g. `8799`).

```bash
# Default (http://127.0.0.1:8788)
bash scripts/start_lab.sh 8788

# Or directly via Python:
python3 web/server.py --host 127.0.0.1 --port 8788
```

Verify the server is healthy (use `--noproxy '*'` if the machine has a local HTTP proxy):
```bash
curl --noproxy '*' -sf http://127.0.0.1:8788/api/health
# Expected: {"ok": true, "service": "wonder-engine-lab"}
```
Then open `http://127.0.0.1:8788` in the user's browser (`open http://127.0.0.1:8788` on macOS, `xdg-open` on Linux) and tell the user the URL.

### Step 4 — Help the User Pick Their Best AI Model (Important!)
- **Best story quality (Recommended):** Tell the user to click the **AI Model** pill in the top bar and paste a **Google Gemini**, **Anthropic Claude**, or **OpenAI** API key. The app calls `POST /api/ai/models` to populate a dropdown of every model their key can access — and uses that model **from the very top** (proposition formation, draft extraction, design interview, Monte-Carlo red-teaming, and prose weaving).
  - Keys entered in the UI stay strictly in browser memory (never written to disk).
  - Alternatively, if the user already has `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, or `OPENAI_API_KEY` exported in their shell environment before running `web/server.py`, WonderSlop auto-detects and uses it!
- **Free / Offline Local Option (Ollama):** If the user wants 100% local offline generation without an API key, check `ollama list`. Small coding models (like 7B coder models) work for testing, but for much better literary prose recommend pulling a stronger general/writing model if their machine has RAM (e.g., `ollama pull gemma3:12b` or `ollama pull qwen3:8b`). WonderSlop talks to `http://127.0.0.1:11434` automatically with proxy bypass built in.

### Agent Guardrails (If Modifying This Repo)
- **Zero `sorry`s:** Never introduce `sorry` into `Wonder/**/*.lean`. Re-run `lake build && python3 tests/test_wonder_e2e.py` after any Lean or Python edit.
- **Keep Zero Pip Dependencies:** `web/` uses only Python 3 standard library (`http.server`, `urllib`, `zipfile`, `json`, `subprocess`, etc.) so any user can run it with zero `pip install` friction.
- **Never Commit Secrets or Runtime Artifacts:** `.gitignore` excludes `.lake/`, `worlds_custom/`, and `Wonder/Worlds/Generated/`.
- **Architecture Map for Quick Edits:**
  - `Wonder/Core/{Types,Semantics,Theorems,WorldSpec,Json}.lean` — Formal 3-plane narrative calculus (`Env × Inner × Extra`, **30 verified verbs** including negative-space beats and proof-gated Vow Metamorphosis), linear item conservation, inviolable vows, formal Aporia, and `PlotProof` soundness.
  - `Wonder/Engine/Search.lean` & `Main.lean` — Seeded stochastic beam-search explorer (`--seed`, `--chaos`, `--lens`, `--waveform`, `--require`, `--offscreen` silent offscreen ticks, depth `3..10`).
  - `Wonder/Worlds/{PurloinedLetter,Antigone,NoirChamber}.lean` — 3 machine-checked canonical literary worlds.
  - `web/story_director.py` — **Blurb-to-Pipes Story Director**, Random Scenario Generator, and **Title Maker**.
  - `web/novel_engine.py` — **v3 Fractal Novel Engine & Showrunner's Corkboard** (7 Macro-Topologies, Boundary Exports, `TrueProof vs. ToldProof` Unreliable Narrator Diffs, Dormant Chekhov & Semantic Drift Ledger, Silent Offscreen Ticks, Tension Waveforms, Multi-Voice/Medium Chapters, Second-Draft Retro-Seeding Pass).
  - `web/ai_providers.py` — Live `/api/ai/models` discovery (Gemini, Anthropic Claude, OpenAI, Ollama) + spend cap circuit-breaker.
  - `web/world_architect.py` — Variable-topology (`2–7` cast, `1–5` rooms) Prompt → Lean `.wspec` compiler with Imagery Palettes, character voice cadences/tells, Half-Baked Draft Rescue, and live `.lean` theorem verifier.
  - `web/story_weaver.py` — Medium-agnostic `StoryBlueprint` IR (`5–36` pages, dynamic openings/endings, room-scoped camera, Prose + **Fountain Screenplay engine**), Adversarial Red-Teamer + Monte-Carlo Best-of-2.
  - `web/book_export.py` — Zero-dep **Microsoft Word (`.docx`)**, **`6×9"` Book PDF**, **US Letter Courier 12pt Screenplay PDF**, **`.fountain`**, **EPUB 3**, and **Split-Timeline Anthology** exporters.
  - `web/static/{index.html,styles.css,app.js}` — Editorial Paper & Obsidian Ink UI across 10 views (including **Novel / Showrunner's Corkboard** and 1-click **`🔬 Formal Lab`**).

---

## What Is WonderSlop?

**WonderSlop** is a machine-checked **Lean 4 (`v4.36.0`)** narrative calculus paired with a calm literary writing studio — and a 1-click Formal Lab under the hood.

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

### 3. Story Studio, Red-Teaming & PDF / EPUB Export (`5–20` Book Pages)
- **Unified AI Model Picker (Gemini, Claude, OpenAI, or Local Ollama):** Paste an API key once in the top bar and WonderSlop queries the provider live (`/api/ai/models`) to populate a dropdown of every model your key can use — powering **everything from the very top** (proposition formation, draft extraction, design interview, and story weaving), while keeping free local Ollama one click away.
- **Adversarial Literary Red-Teamer & Monte-Carlo Best-of-2 (`🔍 Red-Team`):** Toggle between *Fast (1-Pass)*, *Red-Team + Polish* (critic audits every passage for Lean logic, premature spoilers, AI clichés/slop, and dramatic interest → auto-revises if `< 8.2/10`), and *Monte-Carlo Best-of-2 + Red-Team* (competing rollouts scored head-to-head), plus a 1-click whole-story audit card with **Auto-Polish Weakest Passage**.
- **Segment-by-Segment Weaving + Live Progress Bar:** Streams one passage at a time (`/api/story/weave-segment`) with an animated progress bar, **✦ Weave Story**, **▶ Next Segment**, and **⏸ Pause** so you can start reading immediately while the next passage cooks.
- **Medium-Agnostic `StoryBlueprint` IR:** Compiles Lean proofs into scene contracts + a continuity ledger targeting `5–20` book-page short stories (`short_story` v1, architected for `screenplay`, `visual_short`, and `game_script` renderers next).
- **Pacing & Section Breaks:** Defaults to **Continuous (0 chapter breaks)** for authentic short-story flow, with **AI-Placed Breaks** (capped at 2–4 parts) and a clickable **Custom Break-Placer Ribbon** (`* * *`, Roman `I · II · III`, or Titled Sections).
- **Zero-Dependency Exports (`web/book_export.py`):** Download your finished story as a **`6×9"` Trade-Paperback PDF** (`↓ PDF`), an **Apple Books / Kindle EPUB 3** (`↓ EPUB`), or **Markdown** (`↓ .md`). Includes 2 handcrafted showcase stories (*The Inverted Gaze* `~7.4 pp` and *Dust Against Brass* `~5.3 pp`).

---

## License

MIT
