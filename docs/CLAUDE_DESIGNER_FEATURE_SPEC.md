# WonderSlop — Complete Feature & API Specification (For UI Redesign / Claude Designer)

> **Purpose of this document:** A complete, zero-omission specification of every backend capability, user workflow, data contract, subtle literary/formal nuance, and HTTP endpoint implemented in **WonderSlop** (`/Users/cappy/Projects/wonder-engine`, `https://github.com/zach1020/WonderSlop`).  
> **Frontend Constraint:** The backend is 100% zero-dependency Python 3 (`web/server.py`) serving static files from `web/static/` (`index.html`, `styles.css`, `app.js` — or any built static bundle dropped into `web/static/`). All APIs below are **already implemented and E2E-tested**.

---

## 1. Product Philosophy & Dual-Surface Mandate

WonderSlop is a **machine-checked Lean 4 formal narrative calculus** wrapped in a **serene literary writing studio**. Its core tension — and design superpower — is serving two modes of the same mind without overwhelming the writer:

### Surface A: **Calm Writer Studio (Default on Load)**
- **Target persona:** An English major, short-story writer, or curious creative who hates staring at 40 buttons, wire syntax, or "evil scientist control rooms."
- **Visual feel:** Editorial, bookish, serene, spacious (think *iA Writer* × *The New Yorker* × *Scrivener* × Claude's interactive design cards). Warm cream book-paper reading surface by default, with a dark obsidian-ink toggle.
- **Plain-English translation of formal terms:**
  - `Inviolable Vows` → **Character Rules**
  - `Symbolic Laws` → **Unspoken Laws / Taboos**
  - `Derridean Supplements` → **Allow Rule-Breaking Twists**
  - `PlotProof` / `PlotCandidate` → **Story Directions / Endings**
  - `Step` / `Action` → **Story Beats**
- **Hidden by default in Writer Studio:**
  - The 3-Plane Multi-Matrix inspector column (`Env × Inner × Extra`)
  - Raw Lean wire syntax (`swap|minister|queen|royal_letter|minister_decoy`)
  - Dramatic Irony vs. Structural Tension SVG sparkline & KPI tiles
  - Blocked Plot Holes & Manual Beat-Forking sandbox
  - Proof Search Depth slider, Theorem Ledger badge, and Margin Proof Tags (`⊢ t=2`)

### Surface B: **Formal Lab (`🔬 Formal Lab` — 1-Click Toggle in Top Bar)**
- **Target persona:** The formal-methods / philosophy / structuralist nerd inspecting the Lean 4 engine underneath.
- **Reveals everything without losing state:**
  - Live **3-Plane Multi-Matrix Inspector** synced to the currently selected beat `t = 0..N`:
    - **Plane 1 · Environment (*The Real*):** Spatial rooms, agent locations, **linear-logic conserved Chekhov items** (with weight & consumed status), objective world facts.
    - **Plane 2 · Inner-Thought (*Epistemic Tensor*):** `Agent × Fact` Belief Grid with glowing **Dramatic Irony** highlights (`belief ≠ truth`) + **3D Theory-of-Mind** cards (*what A thinks B believes*, flagging blindspots).
    - **Plane 3 · Extra-Thought (*Symbolic Matrix*):** `Agent × Agent` relational heatmap (`trust`, `desire`, `suspicion`, `debt`), **Lévi-Strauss / Greimas Semiotic Oppositions** bars (with live `INVERTED` chiasmus badge), Symbolic Laws (`ACTIVE / DEFIED / ENFORCED / SUSPENDED`), and Inscribed Derridean Supplements.
  - **Dramatic Irony vs. Structural Tension SVG Sparkline** across time `t = 0..N` + **Formal Aporia** warning banner.
  - **Interactive Beat Stepper & Branching Sandbox:** Click any beat `t` to see **Lean-Legal Next Actions** (click to fork a custom branch!) side-by-side with **Blocked Plot Holes** (exact illegal moves Lean rejected and *which inviolable vow/law* stopped them).
  - **`⊢ Kernel-Check .lean`:** Emits a real `.lean` file (`Wonder/Worlds/Generated/*.lean`) for custom worlds and runs `lake env lean` live to machine-check the custom story theorem (`0 sorrys`), displaying the generated Lean source code and compiler timing.
  - **9-Theorem Ledger Modal:** Displays all compile-time machine-checked Lean 4 theorems (`0 sorrys`).
  - **Margin Proof Tags (`⊢ t=k · rule`)** inside the Book Reader + **Prompt Pack (`.md`)** export + **Medium IR** selector (`Short Story v1`, with future `Screenplay`, `Visual Short`, `Game Script` placeholders).

---

## 2. Every Core Workflow & Feature (Complete Inventory — Do Not Omit Any!)

### Workflow 1: Unified AI Model Picker & Hard Safety Spend Cap
- **Top-bar persistent pill:** Displays active model + live spend when using a cloud API (e.g., `Gemini · gemini-2.5-flash  $0.04 / $2.00`).
- **4 Providers Supported:**
  1. **Google Gemini** (API key → live model list via `POST /api/ai/models`, sorted free-tier-friendly `gemini-2.5-flash` first, with Pro / 3 / 4 models right below)
  2. **Anthropic Claude** (API key → live model list via `POST /api/ai/models`)
  3. **OpenAI** (API key → live model list via `POST /api/ai/models`)
  4. **Local Ollama** (free, offline, auto-discovers models from `127.0.0.1:11434`)
- **Zero manual model typing:** Pasting an API key automatically fetches and populates a `<select>` dropdown of every model that key can actually use (plus a manual `↻ Load Models` button).
- **Used from the VERY TOP:** The single chosen AI model drives **Proposition Formation**, **Half-Baked Draft Rescue**, **Eat-a-Book / Genre Transplant**, **Interactive Design Interview**, **Voice DNA Analysis**, **Story Weaving**, **Inline Highlight-to-Rewrite**, and **Adversarial Red-Teaming**.
- **Privacy:** Keys entered in the browser live in JS memory only (never written to disk). Env vars (`GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) are auto-detected if present.
- **Hard Session Spend Circuit-Breaker:**
  - Server tracks exact `inputTokens`, `outputTokens`, `thinkingTokens`, `calls`, and estimated `spentUsd` from real provider `usageMetadata` / `usage` fields.
  - Default hard cap: **`$2.00`** (user-selectable `$0.50 / $1.00 / $2.00 / $5.00 / $10.00 / $25.00` + `Reset Counter` button).
  - Checked *before* every billed API call — physically blocks overspend with a clear error message.
  - Spend pill turns amber at `>= 75%` of cap.

---

### Workflow 2: Interactive Story Design Interview ("New Story")
- Claude-Designer-style **5-step interactive card wizard** (modal or dedicated canvas):
  1. **Premise & World:** Clickable visual seed cards (e.g., *Orbital Lizard Biosphere*, *Memory-Erasing Relic Heist*, *Temporal Abyssal Submarine*, *Salt-Court Oath Tragedy*, *The Counterfeit Auction*), inline free-text prompt box, OR **✨ Figure it out for me**.
  2. **Mathematical Twist Bias:** *Lévi-Strauss Role Inversion*, *Tragic Aporia*, *Derridean Supplement*, *Epistemic Shatter (Anagnorisis)*, OR **✨ Figure it out for me**.
  3. **Literary Voice:** Built-in literary presets (*Poe / Borges*, *Sophocles / Anne Carson*, *Chandler / Ballard*, *Calvino / Modernist*) + any saved **Custom Voice DNA profiles** + **✨ Figure it out for me**.
  4. **Length & Section Breaks:** *Tight 5 pp (Continuous)*, *Magazine 8 pp (Continuous)*, *Triptych 12 pp (2 AI `* * *` breaks)*, *Novelette 16 pp (I–III)*, *Custom Breaks (manual ribbon)*, OR **✨ Figure it out for me**.
  5. **Interactive Lean Proposition Review:** Live-drafts the 3-plane world via `POST /api/world/conjure`, shows all **Suggested Lean 4 Propositions** (`Twist Axiom`, `Inviolable Vow`, `Linear Chekhov`, `Symbolic Law`), lets the user toggle individual vows on/off or **↻ Re-draft Props** or switch AI model before clicking **Lock Axioms & Enter Studio**.
- **Escape hatches everywhere:** Per-step **✨ Figure this step out** AND persistent **🎲 Figure EVERYTHING out for me** (1 click from anywhere → conjures a world, solves plots, opens in studio).

---

### Workflow 3: Half-Baked Draft Rescue ("Continue My Draft")
- Dedicated calm editorial canvas where a writer hands over an unfinished story (2 paragraphs or 10 pages):
  - **Paste text** OR **Upload `.txt` / `.md` file** OR **Load a Sample Unfinished Draft** (1-click demo).
  - Live word counter.
  - **3 Goal Cards:**
    - `ending` — **Write an Ending** (close planted threads into an inevitable, surprising finish)
    - `continuation` — **Continue the Story** (escalate stakes into the next movement)
    - `twist` — **Inject a Wild Twist** (re-contextualize what was already written)
  - Optional 1-line author nudge (`guidance`, e.g., *"Make the sister the real thief"*).
  - Calls `POST /api/world/from-draft` → extracts the author's exact characters, places, objects, secrets, and unspoken rules into a validated Lean 4 world AND solves 3–5 airtight continuation/ending paths.
- **CRITICAL NUANCE — Verbatim Segment 0 Preservation:**
  - The author's existing draft is preserved **100% verbatim as Segment 0** (`isAuthorDraft: true`, tagged `Your Draft`).
  - Segment 1 picks up seamlessly from the author's exact last two paragraphs (matching POV, tense, cadence, and voice).
  - Exporting to PDF / EPUB / Markdown produces **the complete combined story (Author's Draft + Verified Continuation/Ending)** as one seamless book.

---

### Workflow 4: "Eat a Book" Classic Plot Importer & Isomorphic Genre Transplanter
- **Eat a Book (`POST /api/world/eat-book`):**
  - Pick from **4 built-in public-domain classic skeletons** (`GET /api/world/classics`: *The Tell-Tale Heart*, *Bartleby's Refusal*, *Macbeth's Dagger*, *The Yellow Wallpaper*) OR paste/upload ANY public-domain story/play text!
  - Distills its pure Lean 4 formal skeleton (characters, linear Chekhov items, vows, symbolic laws, epistemic blindspots, semiotic oppositions) and immediately solves canonical & counterfactual paths.
- **Isomorphic Genre Transplanter (`POST /api/world/transplant`):**
  - Pick ANY existing world (built-in *Antigone*, *The Purloined Letter*, *The Glass Alibi*, an eaten classic like *Macbeth*, or a custom world) and type ANY target genre/setting (e.g., *"an orbital lizard ark"* or *"a 1990s Wall Street trading floor"*).
  - Performs a **1-to-1 mathematical bijection** preserving exact vow topology, linear conservation, epistemic blindspots, and Lévi-Strauss / Aporia structure while re-skinning every character, room, artifact, secret, and law into the new world!

---

### Workflow 5: Voice Sampler / Style DNA Cloner
- Dedicated drawer/modal or tab (`POST /api/voice/analyze`, `GET /api/voice/list`, `POST /api/voice/delete`):
  - Paste 1–3 pages (minimum 25 words; ideally 200–1,500 words) of **your own writing** (or a favorite public-domain author) + give the voice a name.
  - Computes **instant zero-token stylometrics** (avg sentence length, short/long sentence ratios, dialogue %, em-dashes/500w, semicolons/500w, lexical diversity, POV/tense guess, cadence) PLUS (when using an AI model) an **LLM Style DNA Card** (rhythm rules, sensory palette, dialogue style, metaphor register, anti-patterns, voice guidance).
  - Saved persistently under `voices/<id>.json` and immediately appears in **every Voice dropdown** across the app!
  - Injected into **scene weaving prompts**, **inline Highlight-to-Rewrite**, AND the **Red-Team Critic rubric**.

---

### Workflow 6: Story Rules, Secrets & Counterfactual Exploration
- Interactive **Rule Tweaker** for the active world:
  - Toggle **Allow Rule-Breaking Twists** (`allowSupplements`: Derrida Play vs. Strict Lévi-Strauss Mode).
  - Toggle individual **Character Rules** (`vow|id|true/false`).
  - Toggle **Unspoken Laws** (`law|id|true/false`).
  - Flip **Initial Beliefs / Secrets** (`belief|agent|factId|true/false`).
  - *(Formal Lab only)* Adjust **Proof Search Depth** (`3–7` beats).
  - Click **Re-Plot** (`POST /api/solve`) → Lean 4 re-solves emergent twist paths in ~25ms!
  - **Canonical Broken Indicator:** If a user's rule tweak mathematically breaks a classic world's canonical plot (`canonicalStillLegal: false`), surface a celebratory badge (*"Your rule change broke the original ending — exploring new paths!"*).

---

### Workflow 7: POV / Focalizer Lens Switcher
- Dropdown populated dynamically with `Omniscient (All Seeing)` + **every character in the active world** (e.g. `The King (Limited POV)`, `Creon (Limited POV)`, `Arch-Saurian Vex (Limited POV)`).
- Passed as `focalizer` to `/api/story/blueprint` and `/api/story/weave-segment`.
- **Lean-Driven Epistemic Masking (Crucial Nuance!):**
  - Whenever a specific character is chosen as Focalizer, `compile_story_blueprint` computes a `focalizerMask` on every scene directly from Lean's `InnerState`:
    - Facts true in `Env` that the focalizer does NOT yet know are listed in `forbiddenToReveal` — the writer AND Red-Team Critic strictly forbid revealing them until the exact beat of *Anagnorisis*!
    - Beats occurring in a different room than the focalizer are flagged `offstageBeat: true` — narrated only through absence, rumor, or delayed discovery (zero head-hopping!).
  - **UI suggestion:** Show a subtle badge or tooltip indicating *"POV locked to [Character]: X hidden truths withheld from narration until discovered."*

---

### Workflow 8: Character Voice & Subtext Matrix ("Say vs. Mean")
- Automatically computed for every beat in `StoryBlueprint.scenes[i].subtextSheet` AND queryable directly via `POST /api/story/subtext`.
- For each character in the scene, provides:
  - `surfaceMask` (what they project aloud)
  - `hiddenUndercurrent` (what they secretly know, suspect, or are blind to)
  - `cannotSayAloud` (vows/laws gagging them)
  - `metaAssumptions` (what they think others think — flagged `(WRONG!)` when ironic!)
- Injected into prose generation (`includeSubtext: true`) so dialogue carries genuine unspoken tension; can be viewed as a collapsible **Subtext Drawer** in Writer Studio or inside the Formal Lab!

---

### Workflow 9: Segment-by-Segment Weaving, Progress Bar & Monte-Carlo Red-Teamer
- **Target Length:** `5`, `8`, `12`, `16`, or `20` book pages (`275 words/page`).
- **3 Quality / Red-Team Modes** (`redteamMode` on `/api/story/weave-segment`):
  1. `fast` — **Fast (1-Pass)** (auto-default for Local Ollama).
  2. `redteam` — **Red-Team + Polish** (auto-default for Cloud API keys: 1 Draft → 1 Adversarial Critic grading Logic, Spoiler Hygiene, Anti-Slop, Interest, Continuity → 1 compact surgical rewrite if score `< 8.0` or any flag triggers!).
  3. `montecarlo` — **Monte-Carlo Best-of-2 + Red-Team** (2 temperature rollouts `0.72` vs. `0.92` → ONE head-to-head Tournament Critic picking the winner → 1 surgical polish pass if needed!).
- **Non-blocking Incremental Streaming:**
  - Frontend loops segment-by-segment calling `POST /api/story/weave-segment` (passing last 2 paragraphs of previous segment as `continuityTail`).
  - **Live Progress Bar** + clickable **Segment Status Pills** (`[✓ Γ₀] [✓ t=1] [◉ t=2] [· t=3] ... [· Coda]`) + per-segment timing & Red-Team score (`RT 8.8/10 (polished)`).
  - **Read while it cooks:** Each finished segment renders into the Book Reader immediately!
  - **Controls:** **✦ Weave Story** (full loop), **▶ Next Segment** (just 1 segment, plus an inline continuation bar at the bottom of partial stories!), **⏸ Pause** (gracefully stops after current segment, keeping all text written so far), and **↻ Re-weave Passage** on any individual passage.
- **Whole-Story Adversarial Audit (`🔍 Red-Team` → `POST /api/story/redteam`):**
  - Reads the complete story end-to-end and outputs an editorial scorecard (`overallScore`, `verdict`, 4 sub-scores: `coherenceAndLogic`, `spoilerDiscipline`, `proseAndAntiSlop`, `interestAndPayoff`, `summary`, `strengths`, per-passage `issues`, and `weakestPassageIndex` + 1-click **↻ Auto-Polish Weakest Passage**!).

---

### Workflow 10: Inline Literary Editor + Highlight-to-Rewrite + Logic Check
- **Direct Inline Editing (`✎ Edit`):**
  - Click any paragraph in the Book Reader to edit text directly in place.
  - Saves cleanly via `POST /api/story/edit-paragraph` (recalculates exact word count & book pages, marks passage `humanEdited: true`).
- **Highlight-to-Rewrite Floating Toolbar (`POST /api/story/rewrite-selection`):**
  - When a user highlights any sentence or paragraph inside the Book Reader, pop up a sleek floating toolbar with:
    - `Tighten` (cut 20–35% fluff, sharper verbs)
    - `Poetic` (elevate imagery & cadence)
    - `Subtext` (less on-the-nose, deeper unspoken tension)
    - `Sharpen Dialogue` (snappier character voices)
    - `Expand` (+40% sensory room & interiority without advancing past the beat)
    - `Custom...` (inline 1-line custom instruction)
  - Returns `{ original, rewritten }` so the UI can show a crisp **Accept / Reject / Retry** preview before replacing!
- **Human-Edit Logic Check (`POST /api/story/check-edit`):**
  - Audits any manually edited passage against the Lean 4 `SceneContract` (conserved Chekhov items, locations, inviolable vows, POV focalizer mask, future-beat spoilers, and AI cliché scan) — works both as instant zero-token local check (`provider: "static"`) or full LLM critic audit!

---

### Workflow 11: Section Breaks, Book Reader & Multi-Format Exports
- **Section Break Modes** (Short stories default to **Continuous — 0 chapter breaks**!):
  - `continuous` — One unbroken literary flow (single opening drop cap, clean paragraph indents, zero chapter headers).
  - `auto` — AI/Structural pacing capped at `maxSections` (`2`, `3`, or `4` parts max), breaking ONLY at high-impact dramatic pivots (*Aporia*, *Peripeteia*, *Anagnorisis*, *Supplement*, or location shifts).
  - `manual` — Interactive **Break-Placer Ribbon** between passages (`[Γ₀] · [t=1] ✂ [t=2] ... [Coda]`); clicking toggles breaks live in the reader and in all exports.
- **Break Styles:** `ornament` (`* * *` literary dinkus), `roman` (`I · II · III`), or `titled` (named movements for longer 15–20 page novelettes).
- **Bidirectional Beat↔Passage Sync:** Clicking any passage in the Book Reader highlights it and syncs the Formal Lab's 3-plane multi-matrix (and Beat Timeline) to that passage's exact Lean step `t`; clicking a beat in the timeline highlights the corresponding passage in the Book Reader.
- **Built-In Showcase Anthology:** *The Purloined Letter* canonical proof ships with handcrafted ***The Inverted Gaze*** (`2,038` words / `~7.4` pp) and *Antigone's Aporia* ships with ***Dust Against Brass*** (`1,461` words / `~5.3` pp) — auto-loaded immediately so new users experience real literature on first open.
- **Single-Story Exports:**
  - `↓ .md` (`POST /api/story/export`) — Clean Markdown respecting section breaks.
  - `↓ PDF` (`POST /api/story/export-pdf`) — Pure-Python `6×9"` trade-paperback PDF 1.4 (`Times-Roman`, proper em-dashes & curly quotes, running headers, centered page numbers, colophon).
  - `↓ EPUB` (`POST /api/story/export-epub`) — Valid EPUB 3 archive for Apple Books, Kindle, and Calibre.
  - `☰ Prompt Pack` (`POST /api/story/blueprint`) — Self-contained scene-by-scene Markdown prompt pack (Formal Lab).
- **Split-Timeline / Parallel-Ending Anthology Export (`POST /api/story/export-anthology`):**
  - Select 2–4 alternate verified plot branches of the same world (e.g., Strict Tragedy + Derridean Supplement + Vow-Broken Counterfactual) and export as:
    - `format: "html"` → **Self-contained Interactive "Choose-Your-Twist" Branching HTML Reader** (1 standalone `.html` file!)
    - `format: "pdf"` → **Multi-Timeline Chapbook PDF (`6×9"`)**
    - `format: "epub"` → **Multi-Timeline EPUB 3 Anthology**

---

### Workflow 12: Persistent Story Library & Version Snapshots
- **Saved Projects Drawer / Tab** (`library/*.json`, `.gitignore`d):
  - `GET /api/library/list` — Shows all saved stories with title, world, focalizer, word count, progress (`3/7 segments`), last modified timestamp, and snapshot count.
  - `POST /api/library/save` — Saves current story + `StoryBlueprint` + auto-creates a timestamped version snapshot (keeps last 20 snapshots per story).
  - `GET /api/library/get?id=<id>` — Resumes any saved complete or partial story right where you left off (e.g., Segment 4 of 7).
  - `POST /api/library/restore` — Restores any prior snapshot (while snapshotting the pre-restore state first so nothing is ever lost!).
  - `POST /api/library/delete` — Deletes a saved story.

---

## 3. Complete HTTP API Reference (All 26 Endpoints)

Base URL: `http://127.0.0.1:8788` (same origin as static UI). All JSON errors return `{"ok": false, "error": "<clear message>"}`.

### System, Lean Kernel & Worlds
| Method | Endpoint | Request Body / Query | Response |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | — | `{"ok": true, "service": "wonder-engine-lab"}` |
| `GET` | `/api/worlds` | — | `{"ok": true, "worlds": [WorldMeta...]}` (3 built-in + all saved custom/draft/classic/transplanted worlds) |
| `GET` | `/api/theorems` | — | `{"leanToolchain", "sorryCount": 0, "theorems": [{name, file, statement, status}]}` |
| `POST` | `/api/solve` | `{worldId, depth, beam, topK, allowSupplements, mutations: ["vow\|id\|bool", "law\|id\|bool", "belief\|ag\|fid\|bool", "trust\|src\|dst\|int"]}` | `{ok, worldId, worldName, initialState, canonicalStillLegal, plots: [PlotCandidate], legalNextFromInit, blockedFromInit}` |
| `POST` | `/api/step` | `{worldId, actions: [wire...], allowSupplements, mutations}` | `{ok, worldId, initialState, trace: PlotCandidate, currentState, legalNext, blockedNext}` |
| `POST` | `/api/world/conjure` | `{prompt, twistMode, provider, model, apiKey, depth}` | `{ok, world, solved, usage}` |
| `POST` | `/api/world/from-draft` | `{draftText, goalMode: "ending"\|"continuation"\|"twist", guidance, provider, model, apiKey, depth}` | `{ok, world (with isDraftContinuation, sourceDraft, sourceDraftParagraphs), solved, usage}` |
| `GET` | `/api/world/classics` | — | `{ok, classics: [{id, name, subtitle, philosophicalFrame}]}` |
| `POST` | `/api/world/eat-book` | `{classicId?, title?, rawText?, provider, model, apiKey, depth}` | `{ok, world, solved, usage}` |
| `POST` | `/api/world/transplant` | `{sourceWorldId, targetSetting, sourceInitialState?, provider, model, apiKey, depth}` | `{ok, world (with transplantedFrom, targetSetting), solved, usage}` |
| `POST` | `/api/world/verify-lean` | `{worldId, actionWires: [wire...], plotTitle}` | `{ok, proved: bool, theoremName, filePath, elapsedMs, compilerOutput, leanCode}` |

### AI Providers, Live Model Discovery & Budget Guardrail
| Method | Endpoint | Request Body / Query | Response |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/story/providers` | — | `{ok, ollamaAvailable, ollamaModels, envKeys: {gemini, openai, anthropic}, styles: [built-in + custom voices], wordsPerBookPage: 275, showcaseStories, usage}` |
| `POST` | `/api/ai/models` | `{provider: "gemini"\|"anthropic"\|"openai"\|"ollama", apiKey?}` | `{ok, provider, count, models: [{id, label}]}` |
| `GET` | `/api/ai/usage` | — | `{ok, usage: {budgetUsd, spentUsd, remainingUsd, calls, inputTokens, outputTokens, thinkingTokens}}` |
| `POST` | `/api/ai/budget` | `{budgetUsd: number, resetSpent: bool}` | `{ok, usage}` |

### Story Blueprint, Subtext, Segment Weaving, Red-Teaming & Inline Editing
| Method | Endpoint | Request Body / Query | Response |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/story/blueprint` | `{worldMeta, initialState, plot, targetPages, styleId, medium, sectionMode, maxSections, breakStyle, manualBreaks, focalizer, includeSubtext}` | `{ok, blueprint (scenes with subtextSheet & focalizerMask), promptPackMarkdown}` |
| `POST` | `/api/story/weave` | `{worldMeta, initialState, plot, blueprint?, targetPages, styleId, sectionMode, maxSections, breakStyle, manualBreaks, focalizer, provider, model, apiKey, onlySceneIndex?, existingChapters?}` | `{ok, blueprint, story, usage}` |
| `POST` | `/api/story/weave-segment` | `{blueprint (or worldMeta/initialState/plot...), sceneIndex, provider, model, apiKey, continuityTail, redteamMode: "fast"\|"redteam"\|"montecarlo"}` | `{ok, blueprint, chapter (with optional redteam scorecard), provider, model, elapsedSec, redteam?, usage}` |
| `POST` | `/api/story/redteam` | `{story, blueprint?, provider, model, apiKey}` | `{ok, report: {overallScore, verdict, scores, summary, strengths, issues, weakestPassageIndex, provider, model, elapsedSec}, usage}` |
| `POST` | `/api/story/subtext` | `{state: WorldState, activeActor?}` | `{ok, subtextSheet: [{agentId, name, archetype, location, isActiveActor, surfaceMask, hiddenUndercurrent, cannotSayAloud, metaAssumptions}]}` |
| `POST` | `/api/story/edit-paragraph` | `{story, chapterIndex, paragraphIndex, newText}` | `{ok, story}` |
| `POST` | `/api/story/rewrite-selection` | `{story, blueprint?, chapterIndex, selectedText, mode: "tighten"\|"poetic"\|"subtext"\|"sharpen_dialogue"\|"expand"\|"custom", customInstruction?, provider, model, apiKey}` | `{ok, original, rewritten, mode, provider, model, elapsedSec, usage}` |
| `POST` | `/api/story/check-edit` | `{story, blueprint?, chapterIndex, editedText, provider: "static"\|"ollama"\|"gemini"\|"anthropic"\|"openai", model?, apiKey?}` | `{ok, report, usage}` |

### Voice Sampler, Persistent Library & Book Exports
| Method | Endpoint | Request Body / Query | Response |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/voice/list` | — | `{ok, voices: [VoiceProfile...]}` |
| `POST` | `/api/voice/analyze` | `{name, sampleText, provider, model?, apiKey?}` | `{ok, voice: VoiceProfile, usage}` |
| `POST` | `/api/voice/delete` | `{voiceId}` | `{ok, deleted: bool}` |
| `GET` | `/api/library/list` | — | `{ok, stories: [LibrarySummary...]}` |
| `GET` | `/api/library/get?id=<id>` | query `id` | `{ok, record: {id, title, story, blueprint, snapshots, ...}}` |
| `POST` | `/api/library/save` | `{story, blueprint?, snapshotLabel?, createSnapshot: bool}` | `{ok, record}` |
| `POST` | `/api/library/restore` | `{storyId, snapshotId}` | `{ok, record}` |
| `POST` | `/api/library/delete` | `{storyId}` | `{ok, deleted: bool}` |
| `POST` | `/api/story/export` | `{story, sectionMode?, breakStyle?, sectionBreaks?, includeProofNotes?}` | `{ok, markdown}` |
| `POST` | `/api/story/export-pdf` | `{story, sectionMode?, breakStyle?, sectionBreaks?}` | Binary `application/pdf` (`6×9"` paperback) |
| `POST` | `/api/story/export-epub` | `{story, sectionMode?, breakStyle?, sectionBreaks?}` | Binary `application/epub+zip` (EPUB 3) |
| `POST` | `/api/story/export-anthology` | `{worldName, premise, branches: [Story...], format: "html"\|"pdf"\|"epub"}` | Binary `text/html`, `application/pdf`, or `application/epub+zip` |

---

## 4. Crucial Nuances & Design Guardrails (Do Not Overlook!)

1. **Progressive Disclosure First:** Never dump the 3-plane matrices, wire strings, or Lean jargon on a first-time writer. Keep `Formal Lab` cleanly toggleable with 1 click and zero state loss.
2. **Never Lose the Author's Draft:** In Draft Rescue worlds (`isDraftContinuation: true`), Segment 0 (`chapters[0].isAuthorDraft === true`) MUST remain visually distinguished as *"Your Draft"* and NEVER overwritten when clicking *Weave Story* (start weaving at Segment 1!).
3. **Never Block the UI on Weaving:** Always call `/api/story/weave-segment` sequentially (NEVER `/api/story/weave` for cloud/Ollama multi-segment loops!) so the progress bar updates, finished segments appear immediately for reading, and **Pause** works gracefully.
4. **Always Show Real Upstream Errors:** Never swallow server errors into generic text; if a provider returns `429` or hits the `$2.00` safety spend cap, show the exact message with a 1-click button to open the AI Model / Budget modal.
5. **Respect Short-Story Typography:** Default to **Continuous (0 chapter breaks)** and warm cream paper typography (serif, proper indents, single opening drop cap). Never force `Chapter I / Chapter II` onto a 7-page short story unless the user explicitly chooses `Titled Sections`.
6. **Make POV Masking & Subtext Legible, Not Cluttered:** When a limited `focalizer` is selected, show a quiet indicator of what the narrator is *withholding* from the reader. Put the **Subtext Matrix ("Say vs. Mean")** in an on-demand drawer/tab per scene rather than cluttering the reading margin.
7. **Live Spend Awareness:** Every POST response from a billed endpoint includes `usage`; update the top-bar spend pill immediately after every call so the user always trusts they won't get a surprise bill.
8. **Zero Build-Tool Friction Preferred (or Pre-Built Static Output):** `web/server.py` serves everything directly out of `web/static/`. If redesigning in React/Tailwind/Vite, build into `web/static/` (or write clean modular vanilla HTML/CSS/JS) so `bash scripts/start_lab.sh` stays a zero-dependency 1-command launch!
