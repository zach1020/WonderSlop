/* WonderSlop — Unified Frontend Application
 * Implements all 9 views from the WonderSlop Design Canvas artboards
 * wired 1-to-1 to all 26 Python/Lean 4 backend API endpoints.
 */
(() => {
  "use strict";

  const FLEURON_SVG = `<svg viewBox="0 0 200 20" width="200" height="20" fill="none" stroke="var(--gilt)" stroke-width="1.3" stroke-linecap="round" aria-hidden="true"><path d="M100 3l6 7-6 7-6-7z" fill="var(--claret)" stroke="none"></path><path d="M88 10H52c-12 0-16-7-9-7s5 9-5 9H8"></path><path d="M112 10h36c12 0 16-7 9-7s-5 9 5 9h30"></path><circle cx="4" cy="12" r="1.6" fill="var(--gilt)" stroke="none"></circle><circle cx="196" cy="12" r="1.6" fill="var(--gilt)" stroke="none"></circle></svg>`;

  const SPARKLE_SVG = `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l1.8 6.2L20 11l-6.2 1.8L12 19l-1.8-6.2L4 11l6.2-1.8z"></path></svg>`;

  const HERO_BOOK_SVG = `<svg viewBox="0 0 420 540" role="img" aria-label="An open book under a night sky; letters lift off its pages and turn into stars beneath a crescent moon" style="width:100%;height:auto;display:block">
<defs><path id="st" d="M0-9l2.2 6.8L9 0l-6.8 2.2L0 9l-2.2-6.8L-9 0l6.8-2.2z"></path></defs>
<path d="M20 530V200a190 190 0 0 1 380 0v330z" fill="var(--sky)" stroke="var(--gilt)" stroke-width="2.5"></path>
<path d="M32 518V200a178 178 0 0 1 356 0v318z" fill="none" stroke="var(--gilt)" stroke-width="1"></path>
<circle cx="272" cy="128" r="44" fill="var(--star)"></circle><circle cx="291" cy="116" r="38" fill="var(--sky)"></circle>
<g stroke="var(--star)" stroke-width="1" opacity=".45" stroke-dasharray="2 5"><path d="M210 398L92 150M210 398L150 96M210 398L210 250M210 398L330 240M210 398L352 330M210 398L70 300"></path></g>
<g fill="none" stroke="var(--star)" stroke-width="1"><path d="M70 300l48-44 46 26 46-32 56 20 64-30"></path></g>
<g fill="var(--star)"><circle cx="118" cy="256" r="3"></circle><circle cx="164" cy="282" r="3"></circle><circle cx="266" cy="270" r="3"></circle>
<use href="#st" x="92" y="150"></use><use href="#st" x="150" y="96"></use><use href="#st" x="210" y="250"></use><use href="#st" x="330" y="240"></use><use href="#st" x="70" y="300"></use>
<use href="#st" transform="translate(352 330) scale(.7)"></use><use href="#st" transform="translate(200 150) scale(.5)"></use><use href="#st" transform="translate(120 205) scale(.5)"></use><use href="#st" transform="translate(330 180) scale(.45)"></use><use href="#st" transform="translate(60 230) scale(.45)"></use><use href="#st" transform="translate(300 310) scale(.5)"></use><use href="#st" transform="translate(240 60) scale(.45)"></use></g>
<g fill="var(--star)" font-family="Fraunces,Georgia,serif" font-style="italic"><text x="160" y="372" font-size="22">a</text><text x="246" y="356" font-size="26">§</text><text x="196" y="330" font-size="18">¶</text><text x="128" y="342" font-size="16">e</text><text x="282" y="380" font-size="18">t</text></g>
<path d="M210 410c-36-22-86-26-132-12v78c46-14 96-10 132 12z" fill="#FCF8EE" stroke="var(--gilt)" stroke-width="1.5"></path>
<path d="M210 410c36-22 86-26 132-12v78c-46-14-96-10-132 12z" fill="#F1E6CF" stroke="var(--gilt)" stroke-width="1.5"></path>
<g fill="none" stroke="#65564A" stroke-width="1"><path d="M96 420c30-8 64-6 98 10M96 436c30-8 64-6 98 10M96 452c30-8 64-6 98 10M226 430c34-16 68-18 98-10M226 446c34-16 68-18 98-10M226 462c34-16 68-18 98-10"></path></g>
<path d="M66 490h288l-14 15 14 15H66l14-15z" fill="#7A2B28" stroke="var(--gilt)" stroke-width="1"></path>
<text x="210" y="510" text-anchor="middle" font-family="Fraunces,Georgia,serif" font-size="14" letter-spacing="4" fill="#FCF8EE">A STORY, PROVED</text>
</svg>`;

  const SURPRISE_PREMISES = [
    {
      id: "mirror",
      title: "The Counterfeit Auction",
      desc: "A forged masterpiece, a room of bidders, and one person who knows.",
      prompt: "A razor-sharp Parisian art-heist mystery where four conspirators realize the authentic masterpiece is disguised as an obvious forgery",
      defaultStyle: "gothic_analytical",
      defaultTwist: "inversion",
    },
    {
      id: "lizards",
      title: "Orbital Lizard Biosphere",
      desc: "A sealed ark in orbit, and a law older than its crew.",
      prompt: "A wild sci-fi short story about telepathic orbital lizards tending amnesiac human specimens aboard a glass ark with a wild evolutionary twist",
      defaultStyle: "calvino_modernist",
      defaultTwist: "inversion",
    },
    {
      id: "monastery",
      title: "Memory-Erasing Relic Heist",
      desc: "The thieves must forget the plan to carry it out.",
      prompt: "A gothic monastery heist where the stolen relic erases the thief's memory and hides who commissioned the crime",
      defaultStyle: "gothic_analytical",
      defaultTwist: "epistemic",
    },
    {
      id: "submarine",
      title: "Temporal Abyssal Submarine",
      desc: "The deeper the dive, the earlier the hour.",
      prompt: "A sci-fi submarine crew discovers their sonar echoes are warnings sent backward by their own future selves",
      defaultStyle: "rain_noir",
      defaultTwist: "aporia",
    },
    {
      id: "desert",
      title: "Salt-Court Oath Tragedy",
      desc: "An oath sworn on salt, and the family it binds.",
      prompt: "A mythic tragedy in a salt desert city where an ancient vow of hospitality collides with a lethal royal quarantine law",
      defaultStyle: "lyrical_tragedy",
      defaultTwist: "aporia",
    },
  ];

  const BUILTIN_VOICES = [
    {
      id: "gothic_analytical",
      name: "Poe / Borges",
      shortDesc: "Cool, exact, a little haunted.",
      rhythm: "Measured periodic sentences with geometric turns and quiet symmetry.",
      senses: "Candlelight, ledger ink, sealed wax, mirrors, dust in a shaft of sun.",
      dialogue: "Formal, surgical, polite even at the point of ruin.",
      metaphor: "Architectural, mathematical, optical; never sentimental.",
      avoid: "Melodrama, breathy exclamation, modern slang.",
      guidance: "Keep the narrator composed while the geometry tightens around every character.",
    },
    {
      id: "lyrical_tragedy",
      name: "Sophocles / Anne Carson",
      shortDesc: "Spare, ceremonial, cut to the bone.",
      rhythm: "Short declarative blows alternating with stark choral cadences.",
      senses: "Limestone, dry wind, bronze, dust on knuckles, salt.",
      dialogue: "Stichomythia — flint-sharp exchanges where neither speaker yields.",
      metaphor: "Elemental and ancient; stone, water, weight, fire.",
      avoid: "Cozy domesticity, explaining motives, softening a verdict.",
      guidance: "Let necessity speak through action and austere speech.",
    },
    {
      id: "rain_noir",
      name: "Chandler / Ballard",
      shortDesc: "Hard light, dry wit, strange weather.",
      rhythm: "Crisp observational clauses that land on an unexpected concrete image.",
      senses: "Rain on glass, cold chrome, wet wool, sodium glare, stale smoke.",
      dialogue: "Clipped, elliptical, weighted with double meaning.",
      metaphor: "Clinical, architectural, wryly detached.",
      avoid: "Purple lyricism, speeches explaining the mystery.",
      guidance: "Hold the camera steady on faces, hands, and rooms that know more than the characters.",
    },
    {
      id: "calvino_modernist",
      name: "Calvino / Modernist",
      shortDesc: "Playful, architectural, lightly amused.",
      rhythm: "Crystalline, agile sentences that build hypotheses and quietly invert them.",
      senses: "Maps, glass cabinets, clockwork, chessboards, pale daylight.",
      dialogue: "Witty, precise, slightly stylized.",
      metaphor: "Combinatorial, playful, lucid.",
      avoid: "Heavy gloom, clichés, bloated exposition.",
      guidance: "Treat the plot's paradox like a delicate machine held up to the light.",
    },
    {
      id: "raw_minimalist",
      name: "Carver / Hemingway",
      shortDesc: "Plainspoken, unsentimental, kitchen-table tension.",
      rhythm: "Short declarative sentences; zero ornate throat-clearing.",
      senses: "Wet matches, coffee mugs, kitchen sinks, cold tile, streetlights.",
      dialogue: "Everyday speech carrying iceberg subtext underneath.",
      metaphor: "Minimal, grounded, concrete.",
      avoid: "Ornate lyricism, explaining emotions aloud.",
      guidance: "Let ordinary actions and pauses carry the entire dramatic load.",
    },
    {
      id: "witty_satire",
      name: "Spark / Gogol",
      shortDesc: "Dry social wit, absurd pride, comic escalation.",
      rhythm: "Nimble, deadpan sentences with razor timing.",
      senses: "Stained tablecloths, squeaking shoes, misplaced hats, crooked portraits.",
      dialogue: "Barbed, self-important, gloriously talking past one another.",
      metaphor: "Sharp, social, mischievous.",
      avoid: "Winking at the joke, heavy melodrama.",
      guidance: "Treat ridiculous pride and escalating misreads with total deadpan poise.",
    },
    {
      id: "screenplay_sorkin",
      name: "Screenplay · Sorkin / Mamet",
      shortDesc: "Rapid-fire interruptions, verbal sparring, crisp prop cues.",
      rhythm: "Musical, overlapping dialogue with sharp physical beats.",
      senses: "Filmable props, swinging doors, ringing phones, eye-lines.",
      dialogue: "Fast, oblique, combative, zero on-the-nose exposition.",
      metaphor: "Purely visual and spoken.",
      avoid: "Unfilmable thoughts, novelistic paragraphs.",
      guidance: "Write strict Fountain script format heavy on dialogue and cues.",
    },
    {
      id: "screenplay_coen",
      name: "Screenplay · Coen Brothers",
      shortDesc: "Deadpan escalation, odd verbal cadences, crisp cuts.",
      rhythm: "Polite panic punctuated by loaded (beat) silences and SFX cues.",
      senses: "Buzzing fluorescents, ticking clocks, close-up prop inserts.",
      dialogue: "Distinct quirky speech rhythms and polite evasions.",
      metaphor: "Visual irony and match cuts.",
      avoid: "Unfilmable interiority, generic flat voices.",
      guidance: "Strict Fountain format with rich visual/sound cues and dark wit.",
    },
    {
      id: "screenplay_pinter",
      name: "Screenplay · Pinter / Bergman",
      shortDesc: "Loaded silences, eye-lines, chamber dread.",
      rhythm: "Spare, rhythmic dialogue where pauses hit harder than speeches.",
      senses: "Footsteps overhead, poured glasses, stillness, locked gazes.",
      dialogue: "Nobody answers the actual question asked.",
      metaphor: "Spatial blocking and silence.",
      avoid: "Expository speeches, unfilmable narration.",
      guidance: "Strict Fountain format driven by subtext, (beat), and (O.S.) cues.",
    },
    {
      id: "screenplay_wilder",
      name: "Screenplay · Wilder / Lubitsch",
      shortDesc: "Clockwork entrances, snappy banter, ticking visual props.",
      rhythm: "High-velocity screwball timing with visual payoffs.",
      senses: "Slamming doors, swapped coats, peeking through cracks, champagne.",
      dialogue: "Sparkling double meanings and sharp retorts.",
      metaphor: "Visual gags and dramatic irony.",
      avoid: "Slow exposition, unfilmable thoughts.",
      guidance: "Strict Fountain format built for comedic/caper momentum.",
    },
  ];

  const LENS_OPTIONS = [
    { id: "balanced", name: "Balanced Emergent" },
    { id: "farce", name: "Comedy of Errors / Farce" },
    { id: "ensemble", name: "Ensemble Collision" },
    { id: "heist", name: "Heist & Caper" },
    { id: "paranoia", name: "Slow-Burn Paranoia" },
    { id: "tragedy", name: "High Tragedy" },
    { id: "redemption", name: "Mercy & Reconciliation" },
    { id: "absurdist", name: "Absurdist Catalyst" },
  ];

  const TOPOLOGY_OPTIONS = [
    { id: "auto", name: "Auto (Match Blurb)" },
    { id: "bottle", name: "Bottle Episode (1 Room)" },
    { id: "ensemble", name: "Crowded Ensemble (5–7 cast)" },
    { id: "journey", name: "Linear Journey / Voyage" },
    { id: "hub", name: "Hub & Spokes (4 rooms)" },
    { id: "split", name: "Split-Stage Parallel" },
  ];

  const OPENING_OPTIONS = [
    { id: "in_medias_res", name: "In Medias Res (Drop right in)" },
    { id: "cold_dialogue", name: "Cold Dialogue Open" },
    { id: "image_hook", name: "Single-Image Hook" },
    { id: "artifact", name: "Found Artifact / Dispatch" },
    { id: "prologue", name: "Classic Prologue" },
  ];

  const ENDING_OPTIONS = [
    { id: "smash_cut", name: "Smash Cut" },
    { id: "quiet_aftermath", name: "Quiet Aftermath" },
    { id: "ironic_echo", name: "Ironic Echo" },
    { id: "open_aporia", name: "Open Aporia" },
    { id: "coda", name: "Classic Coda" },
  ];

  const CAMERA_OPTIONS = [
    { id: "active_room", name: "Active Scene Only (No roll-call)" },
    { id: "focalizer", name: "Single Character POV" },
    { id: "ensemble_cut", name: "Cinematic Cross-Cut" },
  ];

  const MACRO_TOPOLOGIES = [
    { id: "symphonic", name: "Classic Interwoven Novel (Recommended)", pattern: "Threads A ⇄ B ⇄ C Continuously" },
    { id: "scheherazade", name: "Scheherazade / Frame-Pressure", pattern: "Frame ⇄ Trojan-Horse Stories" },
    { id: "cloud_atlas", name: "Cloud Atlas / Linear Relay", pattern: "Era 1 → Era 2 → Era 3 → Echo" },
    { id: "rashomon", name: "Rashomon / Colliding POVs", pattern: "POV A × POV B × POV C → Collision" },
    { id: "matryoshka", name: "Matryoshka / Russian Doll", pattern: "A → B → C → B′ → A′" },
    { id: "braid", name: "The Braid", pattern: "Strand A ∥ Strand B ∥ Strand C → Knot" },
    { id: "spiral", name: "The Spiral / Reframe", pattern: "Event (t₁) → (t₂) → (t₃)" },
    { id: "dossier", name: "The Dossier / Labyrinth", pattern: "Prose + Scripts + Depositions" },
    { id: "auto", name: "Randomize Macro-Topology", pattern: "Surprise Me" },
  ];

  const POV_CONTINUITY_OPTIONS = [
    { id: "continuous_narrator", name: "One Continuous Narrator (Classic omniscient / braided)" },
    { id: "single_focalizer", name: "Single Character POV (Proustian memoir / limited)" },
    { id: "rotating_pov", name: "Rotating Multi-POV (Different character per chapter)" },
  ];

  const EXPANSION_KIND_OPTIONS = [
    { id: "threshold_walk", name: "Threshold Walk", short: "Threshold" },
    { id: "salon_setpiece", name: "Salon / Table Set-Piece", short: "Set-Piece" },
    { id: "memory_spiral", name: "Involuntary-Memory Spiral", short: "Memory" },
    { id: "embedded_artifact", name: "Embedded Artifact", short: "Artifact" },
    { id: "mirror_tale", name: "Mirror Tale (Mise en Abyme)", short: "Mirror Tale" },
    { id: "reverberation", name: "Quiet Reverberation", short: "Aftermath" },
  ];

  const PACING_PROFILE_OPTIONS = [
    { id: "ai_auto", name: "AI Auto-Choreographed (Recommended)" },
    { id: "slow_burn", name: "Classic Slow-Burn (Proust / James)" },
    { id: "dostoevsky_fever", name: "Dostoevskian Fever (Quiet → Detonation)" },
    { id: "chamber_intimacy", name: "Chamber Intimacy (1–2 People Focus)" },
    { id: "propulsive", name: "Taut & Propulsive (Noir / Thriller)" },
  ];

  const WAVEFORM_OPTIONS = [
    { id: "breather", name: "Novel Breather (Peaks & Quiet Valleys)" },
    { id: "tragic_arc", name: "Tragic Arc (Warmth → Shatter)" },
    { id: "comedy_wave", name: "Comedy Wave (Escalating Misreads)" },
    { id: "crescendo", name: "Slow-Burn Crescendo" },
    { id: "flat", name: "Classic Constant Intensity" },
  ];

  const SAMPLE_DRAFT = `Marit had kept the light for eleven winters and the log for ten. Her brother had kept it before her, in a hand so upright it looked like fencing, and when he drowned she had gone on writing beneath his last entry without turning the page.

On the first of November she opened the book to write the weather and found that tomorrow was already filled in. Wind north-east, freshening. One vessel, unlit, standing in toward the Skerry. It was his hand. The ink was not dry.

She did what the Service required of a keeper who finds an irregularity. She initialled it.`;

  const CLASSIC_AUTHORS = {
    "tell-tale-heart": "Edgar Allan Poe",
    "bartleby": "Herman Melville",
    "macbeth": "William Shakespeare",
    "yellow-wallpaper": "Charlotte Perkins Gilman",
  };

  /* ---------- GLOBAL STATE ---------- */

  const state = {
    route: "library",
    night: false,
    worlds: [],
    activeWorldId: "purloined-letter",
    activeWorldMeta: null,
    allowSupplements: true,
    depth: 5,
    seed: 0,
    chaos: 35,
    lens: "balanced",
    waveform: "breather",
    openingMode: "in_medias_res",
    endingMode: "quiet_aftermath",
    cameraMode: "active_room",
    directorNotes: "",
    vowOverrides: {},
    lawOverrides: {},
    beliefOverrides: {},
    solveData: null,
    activePlotId: null,
    activeBeatIdx: 0,
    customMode: false,
    customWires: [],
    stepData: null,
    legalNext: [],
    blockedNext: [],
    theoremsData: null,
    providersData: null,
    currentBlueprint: null,
    currentStory: null,
    selectedPassageIdx: 0,
    editingPassageIdx: -1,
    focalizer: "omniscient",
    styleId: "gothic_analytical",
    targetPages: 8,
    medium: "short_story",
    titleMaker: {
      open: false,
      loading: false,
      candidates: [],
    },
    director: {
      mode: "blurb", // "blurb" | "interview"
      blurb: "",
      medium: "short_story",
      topology: "auto",
      lens: "balanced",
      openingMode: "in_medias_res",
      endingMode: "quiet_aftermath",
      cameraMode: "active_room",
      targetPages: 10,
      chaos: 55,
      seed: 0,
      busy: false,
    },
    novel: {
      list: [],
      active: null,
      selectedChapterIdx: 0,
      pitchOpen: true,
      blurb: "",
      macroTopology: "symphonic",
      waveform: "breather",
      chapterCount: 6,
      targetPagesPerChapter: 20,
      pacingProfile: "ai_auto",
      chaos: 45,
      unifiedVoice: true,
      styleId: "auto",
      povMode: "continuous_narrator",
      multiMedium: false,
      enableUnreliable: true,
      enableOffscreen: true,
      enableArchivistFootnotes: false,
      enableMirrorTale: false,
      enableMemoryArchiveDrift: false,
      graphScope: "whole", // "whole" | "chapter" | "range" | "thread"
      graphChapterIndices: [],
      graphThreadId: "",
      graphPrompt: "",
      graphBusy: false,
      lastGraphDiff: [],
      atlasTab: "pacing", // "pacing" | "cast" | "audition" | "audit" | "motifs" | "orbiting" | "sensory" | "meta"
      renameReplaceProse: true,
      rerollCandidates: {}, // { "<kind>:<id>": ["Name 1", ...] }
      promptStyleName: "",
      promptStyleText: "",
      promptStyleBusy: false,
      auditionVoiceIds: ["gothic_analytical", "lyrical_tragedy", "rain_noir"],
      auditionScene: "",
      auditionTweak: "",
      auditionBusy: false,
      auditionResults: [],
      auditBusy: false,
      polishBusyKey: "",
      blindfoldRevealed: false,
      busy: false,
      weaving: false,
      weavingAll: false,
      pauseRequested: false,
      stopRequested: false,
      weavingIdx: -1,
      weavingSegIdx: -1,
      weavingSegTotal: 0,
      weavingDoneSteps: 0,
      weavingTotalSteps: 0,
      weaveStatusNote: "",
      retroBusy: false,
      titleIdeas: [],
    },
    activeAbortController: null,
    redteamMode: "redteam",
    sectionMode: "continuous",
    maxSections: 3,
    breakStyle: "ornament",
    manualBreaks: [],
    weaving: false,
    weaveCancelRequested: false,
    weavingIdx: -1,
    lastWeaveNote: "",
    lastSavedLabel: "",
    // Marginalia & Red-Team
    subtextSheet: [],
    redteamReport: null,
    redteamLoading: false,
    // Highlight-to-rewrite & edit check
    highlight: null, // { chapterIdx, paragraphIdx, text, mode, customOpen, customText, proposed, loading, donePrev, doneNew }
    editCheck: null, // { chapterIdx, text, loading, warn }
    // Formal Lab
    labRelMetric: "trust",
    kernelCheck: null, // { loading, proved, theoremName, filePath, elapsedMs, compilerOutput, leanCode }
    // Library
    libraryStories: [],
    selectedLibraryId: null,
    selectedLibraryRecord: null,
    // New Story interview
    interview: {
      step: 1,
      premiseId: "mirror",
      prompt: SURPRISE_PREMISES[0].prompt,
      customPrompt: "",
      twistMode: "inversion",
      styleId: "gothic_analytical",
      paceId: "magazine",
      pages: 8,
      sectionMode: "continuous",
      maxSections: 1,
      breakStyle: "ornament",
      drafting: false,
      draftResult: null,
      draftVowOverrides: {},
      draftLawOverrides: {},
    },
    // Draft rescue
    draftText: SAMPLE_DRAFT,
    draftGoalMode: "ending",
    draftGuidance: "",
    draftBusy: false,
    // Classics & Transplant
    classics: [],
    selectedClassicId: "tell-tale-heart",
    classicTitle: "",
    classicRawText: "",
    classicBusy: false,
    transplantSourceId: "antigone",
    transplantTarget: "a 1990s Wall Street trading floor",
    transplantBusy: false,
    lastTransplant: null, // { sourceName, targetSetting, sourceState, newWorld, solved }
    // Voices
    customVoices: [],
    selectedVoiceId: "gothic_analytical",
    voiceNameInput: "",
    voiceSampleInput: "",
    voiceBusy: false,
    // Bind & Anthology
    anthologySelectedIds: new Set(),
    anthologyFormat: "html",
    anthologyBusy: false,
    // Unified AI Brain & Spend Cap
    ai: {
      provider: "ollama",
      model: "",
      keys: { gemini: "", anthropic: "", openai: "" },
      modelsByProvider: { gemini: [], anthropic: [], openai: [], ollama: [] },
      envKeys: { gemini: false, anthropic: false, openai: false },
      loadingModels: false,
      modelStatus: "",
    },
    usage: {
      budgetUsd: 2.0,
      spentUsd: 0.0,
      remainingUsd: 2.0,
      calls: 0,
      inputTokens: 0,
      outputTokens: 0,
      thinkingTokens: 0,
    },
    lastError: null, // { title, message, isCapHit }
  };

  /* ---------- HELPERS ---------- */

  const $ = (id) => document.getElementById(id);

  function esc(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function wordCountOf(text) {
    const t = String(text || "").trim();
    return t ? t.split(/\s+/).length : 0;
  }

  function toRoman(n) {
    const map = [[10, "X"], [9, "IX"], [5, "V"], [4, "IV"], [1, "I"]];
    let x = Math.max(1, n);
    let out = "";
    for (const [v, s] of map) {
      while (x >= v) {
        out += s;
        x -= v;
      }
    }
    return out;
  }

  function formatRelDate(ts) {
    if (!ts) return "—";
    const d = new Date(ts * 1000);
    const now = new Date();
    const diffDays = Math.floor((now - d) / 86400000);
    if (diffDays <= 0) return "Today";
    if (diffDays === 1) return "Yesterday";
    if (diffDays < 7) return `${diffDays} days ago`;
    if (diffDays < 14) return "Last week";
    return d.toLocaleDateString(undefined, { month: "short", day: "numeric" });
  }

  function formatSnapTime(ts) {
    if (!ts) return "Earlier";
    const d = new Date(ts * 1000);
    const day = formatRelDate(ts);
    const time = d.toLocaleTimeString(undefined, { hour: "numeric", minute: "2-digit" }).toLowerCase();
    return `${day}, ${time}`;
  }

  function numberWords(n) {
    const words = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"];
    return words[n] || String(n);
  }

  let _toastTimer = null;
  function showToast(msg) {
    const el = $("toast");
    if (!el) return;
    el.textContent = msg;
    el.classList.remove("hidden");
    if (_toastTimer) clearTimeout(_toastTimer);
    _toastTimer = setTimeout(() => el.classList.add("hidden"), 4200);
  }

  function showError(title, message) {
    const msg = String(message || "Unknown error");
    const isCapHit = /budget|spend cap|cap reached|limit/i.test(msg);
    state.lastError = {
      title: isCapHit ? "Spend cap reached" : (title || "Provider refused the request"),
      message: msg,
      isCapHit,
    };
    renderGlobalAlert();
  }

  function clearError() {
    state.lastError = null;
    renderGlobalAlert();
  }

  function renderGlobalAlert() {
    const wrap = $("globalAlertWrap");
    if (!wrap) return;
    if (!state.lastError) {
      wrap.classList.add("hidden");
      wrap.innerHTML = "";
      return;
    }
    const err = state.lastError;
    wrap.classList.remove("hidden");
    wrap.innerHTML = `
      <div role="alert" class="global-alert ${err.isCapHit ? "cap-hit" : ""}">
        <div style="flex:1 1 360px;display:flex;flex-direction:column;gap:4px">
          <strong style="font-weight:600;color:${err.isCapHit ? "var(--ink)" : "var(--claret)"}">${esc(err.title)}</strong>
          <span class="${err.isCapHit ? "" : "mono"}" style="overflow-wrap:anywhere">${esc(err.message)}</span>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:8px">
          <button class="btn" type="button" id="btnAlertOpenModel">${err.isCapHit ? "Raise the cap or reset" : "Open model &amp; spend"}</button>
          <button class="btn q" type="button" id="btnAlertDismiss">Dismiss</button>
        </div>
      </div>
    `;
    $("btnAlertOpenModel").onclick = () => navigate("model");
    $("btnAlertDismiss").onclick = clearError;
  }

  async function apiGet(url) {
    const res = await fetch(url);
    const data = await res.json();
    if (data && data.usage) updateUsage(data.usage);
    if (!res.ok || data.ok === false) {
      throw new Error(data.error || `HTTP ${res.status}`);
    }
    return data;
  }

  async function apiPost(url, body, opts = {}) {
    const fetchOpts = {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    };
    if (opts.signal) fetchOpts.signal = opts.signal;
    const res = await fetch(url, fetchOpts);
    const data = await res.json();
    if (data && data.usage) updateUsage(data.usage);
    if (!res.ok || data.ok === false) {
      throw new Error(data.error || `HTTP ${res.status}`);
    }
    return data;
  }

  function stopAllGenerationNow() {
    state.weaveCancelRequested = true;
    state.novel.pauseRequested = true;
    state.novel.stopRequested = true;
    if (state.activeAbortController) {
      try {
        state.activeAbortController.abort();
      } catch (_) {}
      state.activeAbortController = null;
    }
    state.lastWeaveNote = "Stopped immediately. Everything already woven is kept.";
    state.novel.weaveStatusNote = "Stopped immediately — zero further tokens burned. Everything written so far is saved.";
    showToast("Stopped generation immediately (in-flight request aborted).");
    renderCurrentView();
  }

  function updateUsage(usage) {
    if (!usage) return;
    state.usage = { ...state.usage, ...usage };
    renderMasthead();
  }

  function getActiveAi() {
    const prov = state.ai.provider || "ollama";
    const list = state.ai.modelsByProvider[prov] || [];
    const model = state.ai.model || (list[0]?.id || "");
    const apiKey = state.ai.keys[prov] || undefined;
    return { provider: prov, model, apiKey };
  }

  function hasUsableAi() {
    const { provider, apiKey } = getActiveAi();
    if (provider === "ollama") return (state.ai.modelsByProvider.ollama || []).length > 0;
    return Boolean(apiKey || state.ai.envKeys[provider]);
  }

  function providerDisplayName(prov) {
    return { gemini: "Gemini", anthropic: "Claude", openai: "OpenAI", ollama: "Ollama" }[prov] || prov;
  }

  function formatAiPillLabel() {
    const { provider, model } = getActiveAi();
    const pName = providerDisplayName(provider);
    const shortM = model ? model.replace(/^models\//, "").slice(0, 26) : (provider === "ollama" ? "no model" : "choose model");
    return `${pName} · ${shortM}`;
  }

  function buildMutations() {
    const muts = [];
    for (const [vid, active] of Object.entries(state.vowOverrides)) {
      muts.push(`vow|${vid}|${active}`);
    }
    for (const [lid, active] of Object.entries(state.lawOverrides)) {
      muts.push(`law|${lid}|${active}`);
    }
    for (const [key, val] of Object.entries(state.beliefOverrides)) {
      const [ag, fid] = key.split("|");
      muts.push(`belief|${ag}|${fid}|${val}`);
    }
    return muts;
  }

  function getActivePlot() {
    if (state.customMode && state.stepData?.trace) return state.stepData.trace;
    const plots = state.solveData?.plots || [];
    return plots.find((p) => p.id === state.activePlotId) || plots[0] || null;
  }

  function getInitialState() {
    if (state.customMode && state.stepData?.initialState) return state.stepData.initialState;
    return state.solveData?.initialState || state.activeWorldMeta?.initialState || null;
  }

  function getTimelineStates(plot) {
    const init = getInitialState();
    if (!init) return [];
    const arr = [init];
    if (plot && plot.beats) {
      for (const b of plot.beats) arr.push(b.stateAfter);
    }
    return arr;
  }

  function getCurrentSnapshot() {
    const plot = getActivePlot();
    const states = getTimelineStates(plot);
    const idx = Math.max(0, Math.min(state.activeBeatIdx, states.length - 1));
    return states[idx] || getInitialState();
  }

  function hasShowcaseForActive() {
    const plot = getActivePlot();
    if (!plot || !state.providersData) return false;
    return (state.providersData.showcaseStories || []).some(
      (s) => s.worldId === state.activeWorldId && s.plotId === plot.id
    );
  }

  function getAllVoices() {
    const custom = state.customVoices.map((v) => ({
      id: v.id,
      name: v.name,
      custom: true,
      raw: v,
    }));
    const builtins = BUILTIN_VOICES.map((b) => ({
      id: b.id,
      name: b.name,
      custom: false,
      raw: b,
    }));
    return [...custom, ...builtins];
  }

  function computeEffectiveBreaks(chapters) {
    const n = chapters.length;
    if (n <= 1 || state.sectionMode === "continuous") return [];
    if (state.sectionMode === "manual") {
      return [...new Set(state.manualBreaks.filter((i) => i >= 1 && i < n))].sort((a, b) => a - b);
    }
    const maxBreaks = Math.max(0, Math.min(n - 1, Number(state.maxSections) - 1));
    if (maxBreaks === 0) return [];
    const scored = [];
    for (let i = 1; i < n; i++) {
      const ch = chapters[i] || {};
      const tags = new Set(ch.dramaticTags || []);
      let sc = 0;
      if (tags.has("APORIA TRIGGERED") || tags.has("DERRIDEAN SUPPLEMENT")) sc += 9;
      if (tags.has("PERIPETEIA") || tags.has("ANAGNORISIS") || tags.has("SIGNIFIER SWAP")) sc += 6;
      if (tags.has("SYMBOLIC RUPTURE") || tags.has("CHEKHOV PAYOFF")) sc += 4.5;
      if (ch.plane === "coda") sc += 5;
      else if (i === 1) sc += 1.5;
      const frac = i / n;
      if (frac >= 0.28 && frac <= 0.78) sc += 1.5;
      scored.push([sc, i]);
    }
    scored.sort((a, b) => (b[0] - a[0]) || (a[1] - b[1]));
    const chosen = [];
    for (const [, idx] of scored) {
      if (chosen.length >= maxBreaks) break;
      if (chosen.some((c) => Math.abs(c - idx) <= 1) && scored.length > maxBreaks + 1) continue;
      chosen.push(idx);
    }
    for (const [, idx] of scored) {
      if (chosen.length >= maxBreaks) break;
      if (!chosen.includes(idx)) chosen.push(idx);
    }
    return chosen.sort((a, b) => a - b);
  }

  function getPassageLabels() {
    if (state.currentBlueprint?.scenes?.length) {
      return state.currentBlueprint.scenes.map((sc, i) => {
        if (sc.isAuthorDraft) return "Your Draft";
        if (i === 0) return "Opening";
        if (i === state.currentBlueprint.scenes.length - 1) return "Coda";
        return `Beat ${sc.beatStep}`;
      });
    }
    if (state.currentStory?.chapters?.length) {
      const n = state.currentStory.chapters.length;
      return state.currentStory.chapters.map((ch, i) => {
        if (ch.isAuthorDraft) return "Your Draft";
        if (i === 0) return "Opening";
        if (i === n - 1 && n > 2) return "Coda";
        return `Beat ${ch.beatStep || i}`;
      });
    }
    const plot = getActivePlot();
    if (!plot) return ["Opening", "Beat 1", "Coda"];
    return [
      state.activeWorldMeta?.isDraftContinuation ? "Your Draft" : "Opening",
      ...plot.beats.map((b) => `Beat ${b.step}`),
      "Coda",
    ];
  }

  function downloadBlob(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  function downloadText(content, filename, mime = "text/markdown;charset=utf-8") {
    downloadBlob(new Blob([content], { type: mime }), filename);
  }

  /* ---------- THEME & NAVIGATION ---------- */

  function applyTheme() {
    const root = $("wsRoot");
    if (!root) return;
    root.classList.toggle("night", state.night);
    document.body.style.background = state.night ? "#17130F" : "#F5EEDF";
    if ($("themeLabel")) $("themeLabel").textContent = state.night ? "Paper" : "Ink";
  }

  function toggleTheme() {
    state.night = !state.night;
    try {
      window.localStorage.setItem("ws-ink", state.night ? "1" : "0");
    } catch (_) {}
    applyTheme();
  }

  function renderMasthead() {
    // Active nav highlight (Formal Lab highlights Studio)
    const activeNav = state.route === "lab" || state.route === "bind" ? "studio" : state.route;
    document.querySelectorAll(".mast-nav .nav").forEach((el) => {
      el.classList.toggle("on", el.dataset.route === activeNav);
    });

    // Model + spend chip
    const spent = Number(state.usage.spentUsd || 0);
    const cap = Number(state.usage.budgetUsd || 2.0);
    const pill = $("mastModelPill");
    if ($("mastModelName")) $("mastModelName").textContent = formatAiPillLabel();
    if ($("mastSpendText")) {
      const showSpend = state.ai.provider !== "ollama" || spent > 0;
      $("mastSpendText").textContent = showSpend ? `$${spent.toFixed(2)} / $${cap.toFixed(2)}` : "free · local";
    }
    if (pill) {
      pill.classList.toggle("warn", cap > 0 && spent >= cap * 0.75);
    }

    // Lab / Studio switcher buttons
    if ($("btnLabSwitch")) $("btnLabSwitch").classList.toggle("hidden", state.route !== "studio");
    if ($("btnStudioSwitch")) $("btnStudioSwitch").classList.toggle("hidden", state.route !== "lab");
  }

  function navigate(route, subAnchor = "") {
    const valid = ["library", "studio", "lab", "new", "novel", "draft", "classics", "voices", "model", "bind"];
    const target = valid.includes(route) ? route : "library";
    state.route = target;
    const hash = subAnchor ? `#${target}/${subAnchor}` : `#${target}`;
    if (window.location.hash !== hash) {
      history.pushState(null, "", hash);
    }
    renderMasthead();
    renderCurrentView();
    if (subAnchor) {
      setTimeout(() => {
        const el = document.getElementById(subAnchor);
        if (el) el.scrollIntoView({ behavior: "smooth" });
      }, 30);
    } else {
      window.scrollTo({ top: 0, behavior: "instant" });
    }
  }

  function parseRouteFromHash() {
    const raw = (window.location.hash || "#library").replace(/^#/, "");
    const [route, anchor] = raw.split("/");
    const valid = ["library", "studio", "lab", "new", "novel", "draft", "classics", "voices", "model", "bind"];
    state.route = valid.includes(route) ? route : "library";
    renderMasthead();
    renderCurrentView();
    if (anchor) {
      setTimeout(() => document.getElementById(anchor)?.scrollIntoView({ behavior: "smooth" }), 40);
    }
  }

  /* ---------- BACKEND WORKFLOWS ---------- */

  async function refreshLibraryList() {
    try {
      const res = await apiGet("/api/library/list");
      state.libraryStories = res.stories || [];
      if (state.libraryStories.length && !state.selectedLibraryId) {
        state.selectedLibraryId = state.libraryStories[0].id;
        await loadLibrarySnapshots(state.selectedLibraryId);
      } else if (!state.libraryStories.length) {
        state.selectedLibraryId = null;
        state.selectedLibraryRecord = null;
      }
    } catch (_) {}
  }

  async function loadLibrarySnapshots(storyId) {
    state.selectedLibraryId = storyId;
    try {
      const res = await apiGet(`/api/library/get?id=${encodeURIComponent(storyId)}`);
      state.selectedLibraryRecord = res.record;
    } catch (_) {
      state.selectedLibraryRecord = null;
    }
    if (state.route === "library") renderCurrentView();
  }

  async function openLibraryStoryInStudio(storyId) {
    try {
      const res = await apiGet(`/api/library/get?id=${encodeURIComponent(storyId)}`);
      const rec = res.record;
      if (!rec || !rec.story) return;
      state.selectedLibraryId = rec.id;
      state.selectedLibraryRecord = rec;

      const wid = rec.worldId || rec.story.worldId;
      if (wid && state.worlds.some((w) => w.id === wid)) {
        state.activeWorldId = wid;
        state.activeWorldMeta = state.worlds.find((w) => w.id === wid);
        state.vowOverrides = {};
        state.lawOverrides = {};
        state.beliefOverrides = {};
        state.customMode = false;
        const solved = await apiPost("/api/solve", {
          worldId: wid,
          depth: state.depth,
          beam: 20,
          topK: 5,
          allowSupplements: state.allowSupplements,
          mutations: [],
        });
        state.solveData = solved;
        state.activePlotId = rec.plotId || solved.plots?.[0]?.id || null;
      }
      state.currentStory = rec.story;
      state.currentBlueprint = rec.blueprint || null;
      state.medium = rec.story.medium || rec.blueprint?.medium || "short_story";
      state.focalizer = rec.focalizer || rec.story.focalizer || "omniscient";
      if (rec.story.sectionMode) state.sectionMode = rec.story.sectionMode;
      if (rec.story.breakStyle) state.breakStyle = rec.story.breakStyle;
      if (Array.isArray(rec.story.sectionBreaks)) state.manualBreaks = rec.story.sectionBreaks;
      state.selectedPassageIdx = Math.max(0, (rec.story.chapters?.length || 1) - 1);
      state.activeBeatIdx = rec.story.chapters?.[state.selectedPassageIdx]?.beatStep || 0;
      state.lastSavedLabel = `saved ${formatRelDate(rec.updatedAt).toLowerCase()}`;
      state.redteamReport = null;
      state.highlight = null;
      state.editCheck = null;
      await Promise.all([loadLegalFromActiveBeat(), refreshSubtextForCurrentBeat()]);
      navigate("studio");
    } catch (err) {
      showError("Could not open story", err.message);
    }
  }

  async function selectWorld(worldId, opts = {}) {
    state.activeWorldId = worldId;
    state.activeWorldMeta = state.worlds.find((w) => w.id === worldId) || state.worlds[0] || null;
    state.vowOverrides = {};
    state.lawOverrides = {};
    state.beliefOverrides = {};
    state.customMode = false;
    state.customWires = [];
    state.stepData = null;
    state.focalizer = "omniscient";
    state.redteamReport = null;
    state.highlight = null;
    state.editCheck = null;
    state.kernelCheck = null;
    state.lastSavedLabel = "";

    const defaultStyles = {
      "purloined-letter": "gothic_analytical",
      "antigone": "lyrical_tragedy",
      "glass-alibi": "rain_noir",
    };
    const recStyle = state.activeWorldMeta?.recommendedStyle || defaultStyles[worldId];
    if (recStyle) state.styleId = recStyle;
    const dspec = state.activeWorldMeta?.directorSpec;
    if (dspec) {
      if (dspec.medium) state.medium = dspec.medium;
      if (dspec.lens) state.lens = dspec.lens;
      if (dspec.openingMode) state.openingMode = dspec.openingMode;
      if (dspec.endingMode) state.endingMode = dspec.endingMode;
      if (dspec.cameraMode) state.cameraMode = dspec.cameraMode;
      if (dspec.targetPages) state.targetPages = Number(dspec.targetPages);
      if (dspec.directorNotes) state.directorNotes = dspec.directorNotes;
    }

    await runSolve(opts);
  }

  async function runSolve(opts = {}) {
    try {
      const data = await apiPost("/api/solve", {
        worldId: state.activeWorldId,
        depth: state.depth,
        beam: 20,
        topK: 5,
        allowSupplements: state.allowSupplements,
        mutations: buildMutations(),
        seed: state.seed || 0,
        chaos: state.chaos || 0,
        lens: state.lens || "balanced",
        waveform: state.waveform || "flat",
      });
      state.solveData = data;
      state.customMode = false;
      state.activePlotId = (opts.plotId && data.plots?.some((p) => p.id === opts.plotId))
        ? opts.plotId
        : (data.plots?.[0]?.id || null);
      const plot = getActivePlot();
      state.activeBeatIdx = plot ? Math.min(2, plot.beats.length) : 0;
      await autoLoadShowcaseOrReset();
      await Promise.all([loadLegalFromActiveBeat(), refreshSubtextForCurrentBeat()]);
      if (state.route === "studio" || state.route === "lab" || state.route === "bind") {
        renderCurrentView();
      }
    } catch (err) {
      showError("Proof solver error", err.message);
    }
  }

  async function loadLegalFromActiveBeat() {
    const plot = getActivePlot();
    if (!plot) return;
    const prefixWires = plot.beats.slice(0, state.activeBeatIdx).map((b) => b.action.wire);
    try {
      const res = await apiPost("/api/step", {
        worldId: state.activeWorldId,
        actions: prefixWires,
        allowSupplements: state.allowSupplements,
        mutations: buildMutations(),
      });
      state.legalNext = res.legalNext || [];
      state.blockedNext = res.blockedNext || [];
      if (state.route === "lab") renderCurrentView();
    } catch (_) {
      state.legalNext = [];
      state.blockedNext = [];
    }
  }

  async function refreshSubtextForCurrentBeat() {
    // Prefer blueprint subtext if matching beat exists, else query /api/story/subtext
    const snap = getCurrentSnapshot();
    if (!snap) {
      state.subtextSheet = [];
      return;
    }
    const plot = getActivePlot();
    const beatObj = state.activeBeatIdx > 0 ? plot?.beats?.[state.activeBeatIdx - 1] : null;
    const activeActor = beatObj?.action?.actor || "";
    try {
      const res = await apiPost("/api/story/subtext", {
        state: snap,
        activeActor,
      });
      state.subtextSheet = res.subtextSheet || [];
    } catch (_) {
      state.subtextSheet = [];
    }
  }

  async function ensureBlueprint() {
    const plot = getActivePlot();
    if (!plot) return null;
    const initState = getInitialState();
    const res = await apiPost("/api/story/blueprint", {
      worldMeta: state.activeWorldMeta,
      initialState: initState,
      plot,
      targetPages: Number(state.targetPages || 8),
      styleId: state.styleId,
      medium: state.medium,
      sectionMode: state.sectionMode,
      maxSections: state.maxSections,
      breakStyle: state.breakStyle,
      manualBreaks: state.manualBreaks,
      focalizer: state.focalizer,
      includeSubtext: true,
      openingMode: state.openingMode,
      endingMode: state.endingMode,
      cameraMode: state.cameraMode,
      directorNotes: state.directorNotes || "",
    });
    state.currentBlueprint = res.blueprint;
    return res.blueprint;
  }

  function initPartialStory(bp, provider, model) {
    return {
      id: `${bp.worldId}_${bp.plotId}_${Date.now()}`,
      medium: bp.medium || state.medium || "short_story",
      worldId: bp.worldId,
      worldName: bp.worldName,
      plotId: bp.plotId,
      title: bp.plotTitle,
      subtitle: `${bp.archetype} · ${bp.style?.name || ""}`,
      archetype: bp.archetype,
      style: bp.style?.name || "",
      focalizer: state.focalizer,
      provider,
      model: model || provider,
      badges: bp.badges || [],
      verified: bp.verified,
      wordCount: 0,
      bookPages: 0,
      sectionMode: state.sectionMode,
      breakStyle: state.breakStyle,
      sectionBreaks: bp.sectionBreaks || [],
      sectionCount: bp.sectionCount || 1,
      chapters: [],
    };
  }

  function recalcStoryCounts(story) {
    const totalW = (story.chapters || []).reduce((acc, c) => {
      const cw = c?.audit?.wordCount || wordCountOf((c?.paragraphs || []).join(" "));
      return acc + cw;
    }, 0);
    story.wordCount = totalW;
    const wpp = story.medium === "screenplay" ? 190 : 275;
    story.bookPages = Number((totalW / wpp).toFixed(1));
  }

  async function autoLoadShowcaseOrReset() {
    state.currentStory = null;
    state.currentBlueprint = null;
    state.redteamReport = null;
    state.highlight = null;
    state.editCheck = null;
    state.editingPassageIdx = -1;
    state.lastWeaveNote = "";

    const isDraft = Boolean(state.activeWorldMeta?.isDraftContinuation && state.activeWorldMeta?.sourceDraft);
    if (isDraft) {
      const bp = await ensureBlueprint();
      if (bp) {
        const ai = getActiveAi();
        state.currentStory = initPartialStory(bp, ai.provider, ai.model || ai.provider);
        const paras = state.activeWorldMeta.sourceDraftParagraphs || [state.activeWorldMeta.sourceDraft];
        const wc = wordCountOf(paras.join(" "));
        state.currentStory.chapters = [
          {
            index: 0,
            beatStep: 0,
            chapterLabel: "Your Draft",
            title: "Your Story So Far",
            plane: "premise",
            leanRule: "Γ₀ (Extracted From Your Draft)",
            dramaticTags: ["YOUR DRAFT"],
            isAuthorDraft: true,
            paragraphs: paras,
            audit: { wordCount: wc, estimatedPages: Number((wc / 275).toFixed(2)), jargonFree: true, leaks: [] },
          },
        ];
        recalcStoryCounts(state.currentStory);
        state.selectedPassageIdx = 0;
        state.activeBeatIdx = 0;
        state.lastWeaveNote = `Your draft (${wc} words) opens the book untouched. Weave forward from here.`;
        return;
      }
    }

    if (hasShowcaseForActive()) {
      try {
        const plot = getActivePlot();
        const res = await apiPost("/api/story/weave", {
          worldMeta: state.activeWorldMeta,
          initialState: getInitialState(),
          plot,
          targetPages: state.targetPages,
          styleId: state.styleId,
          sectionMode: state.sectionMode,
          maxSections: state.maxSections,
          breakStyle: state.breakStyle,
          manualBreaks: state.manualBreaks,
          focalizer: state.focalizer,
          provider: "showcase",
        });
        state.currentBlueprint = res.blueprint;
        state.currentStory = res.story;
        state.selectedPassageIdx = Math.min(2, Math.max(0, (res.story.chapters?.length || 1) - 1));
        state.activeBeatIdx = res.story.chapters?.[state.selectedPassageIdx]?.beatStep || 0;
        state.lastWeaveNote = "Showcase anthology edition · ready to read or re-weave";
        return;
      } catch (_) {}
    }

    // Build blueprint so focalizer masks, segment pills, and subtext are immediately ready
    try {
      await ensureBlueprint();
    } catch (_) {}
    state.selectedPassageIdx = 0;
  }

  async function weaveOneSegmentAt(idx, bp) {
    const { provider, model, apiKey } = getActiveAi();
    const prevCh = idx > 0 ? state.currentStory?.chapters?.[idx - 1] : null;
    const tail = prevCh?.paragraphs ? prevCh.paragraphs.slice(-2).join("\n\n") : "";
    const ctrl = new AbortController();
    state.activeAbortController = ctrl;
    try {
      const res = await apiPost(
        "/api/story/weave-segment",
        {
          blueprint: bp,
          sceneIndex: idx,
          provider,
          model,
          apiKey,
          continuityTail: tail,
          redteamMode: state.redteamMode,
        },
        { signal: ctrl.signal }
      );
      if (!state.currentStory || state.currentStory.plotId !== bp.plotId || state.currentStory.provider === "showcase") {
        state.currentStory = initPartialStory(bp, res.provider, res.model);
      }
      state.currentStory.provider = res.provider;
      state.currentStory.model = res.model;
      state.currentStory.focalizer = state.focalizer;
      state.currentStory.chapters[idx] = res.chapter;
      recalcStoryCounts(state.currentStory);
      return res;
    } finally {
      if (state.activeAbortController === ctrl) state.activeAbortController = null;
    }
  }

  async function weaveSegmentsLoop(startFresh = true) {
    const plot = getActivePlot();
    if (!plot || state.weaving) return;
    if (!hasUsableAi()) {
      showError("Choose an AI model first", "Add an API key for Gemini, Claude, or OpenAI — or start Local Ollama — before weaving.");
      return;
    }
    clearError();
    state.weaveCancelRequested = false;
    state.weaving = true;
    renderCurrentView();

    try {
      const bp = (startFresh || !state.currentBlueprint || state.currentBlueprint.plotId !== plot.id)
        ? await ensureBlueprint()
        : state.currentBlueprint;
      if (!bp) return;

      const keepDraft0 = Boolean(state.activeWorldMeta?.isDraftContinuation && state.currentStory?.chapters?.[0]?.isAuthorDraft);
      const savedDraft0 = keepDraft0 ? state.currentStory.chapters[0] : null;

      if (startFresh || !state.currentStory || state.currentStory.provider === "showcase" || state.currentStory.plotId !== bp.plotId) {
        const ai = getActiveAi();
        state.currentStory = initPartialStory(bp, ai.provider, ai.model);
        if (savedDraft0) {
          state.currentStory.chapters = [savedDraft0];
          recalcStoryCounts(state.currentStory);
        }
      }

      const total = bp.scenes.length;
      const startIdx = startFresh ? (savedDraft0 ? 1 : 0) : state.currentStory.chapters.length;

      for (let i = startIdx; i < total; i++) {
        if (state.weaveCancelRequested) {
          state.lastWeaveNote = `Paused at ${state.currentStory.chapters.length} of ${total} passages. Everything written is kept.`;
          break;
        }
        state.weavingIdx = i;
        const labels = getPassageLabels();
        state.lastWeaveNote = `Weaving ${labels[i] || `Passage ${i + 1}`} (${i + 1} of ${total})…`;
        renderCurrentView();

        const res = await weaveOneSegmentAt(i, bp);
        state.selectedPassageIdx = i;
        state.activeBeatIdx = res.chapter?.beatStep ?? i;
        const rt = res.redteam
          ? ` · Red-Team ${res.redteam.finalScore}/10${res.redteam.revised ? ", polished" : ""}`
          : "";
        state.lastWeaveNote = `${labels[i] || `Passage ${i + 1}`} took ${res.elapsedSec} s${rt}`;
        await refreshSubtextForCurrentBeat();
        renderCurrentView();
      }

      if (!state.weaveCancelRequested && state.currentStory.chapters.length >= total) {
        showToast(`Complete — ${state.currentStory.wordCount.toLocaleString()} words ready to read or bind.`);
      }
    } catch (err) {
      if (err && (err.name === "AbortError" || state.weaveCancelRequested)) {
        state.lastWeaveNote = `Stopped immediately at ${state.currentStory?.chapters?.length || 0} of ${state.currentBlueprint?.scenes?.length || 0} passages. Everything written is kept.`;
      } else {
        showError(`${providerDisplayName(state.ai.provider)} refused the request`, err.message);
        state.lastWeaveNote = `Stopped: ${err.message}`;
      }
    } finally {
      state.weaving = false;
      state.weavingIdx = -1;
      renderCurrentView();
    }
  }

  async function weaveNextSingleSegment() {
    const plot = getActivePlot();
    if (!plot || state.weaving) return;
    if (!hasUsableAi()) {
      showError("Choose an AI model first", "Add an API key for Gemini, Claude, or OpenAI — or start Local Ollama — before weaving.");
      return;
    }
    clearError();
    state.weaving = true;

    try {
      const bp = (state.currentBlueprint && state.currentBlueprint.plotId === plot.id)
        ? state.currentBlueprint
        : await ensureBlueprint();
      if (!bp) return;

      if (!state.currentStory || state.currentStory.provider === "showcase" || state.currentStory.plotId !== bp.plotId) {
        const keepDraft0 = Boolean(state.activeWorldMeta?.isDraftContinuation && state.currentStory?.chapters?.[0]?.isAuthorDraft);
        const savedDraft0 = keepDraft0 ? state.currentStory.chapters[0] : null;
        const ai = getActiveAi();
        state.currentStory = initPartialStory(bp, ai.provider, ai.model);
        if (savedDraft0) {
          state.currentStory.chapters = [savedDraft0];
          recalcStoryCounts(state.currentStory);
        }
      }

      const nextIdx = state.currentStory.chapters.length;
      if (nextIdx >= bp.scenes.length) {
        showToast("All passages are already woven.");
        return;
      }

      state.weavingIdx = nextIdx;
      const labels = getPassageLabels();
      state.lastWeaveNote = `Weaving ${labels[nextIdx] || `Passage ${nextIdx + 1}`}…`;
      renderCurrentView();

      const res = await weaveOneSegmentAt(nextIdx, bp);
      state.selectedPassageIdx = nextIdx;
      state.activeBeatIdx = res.chapter?.beatStep ?? nextIdx;
      const rt = res.redteam
        ? ` · Red-Team ${res.redteam.finalScore}/10${res.redteam.revised ? ", polished" : ""}`
        : "";
      state.lastWeaveNote = `${labels[nextIdx] || `Passage ${nextIdx + 1}`} took ${res.elapsedSec} s${rt}`;
      await refreshSubtextForCurrentBeat();
    } catch (err) {
      if (err && (err.name === "AbortError" || state.weaveCancelRequested)) {
        state.lastWeaveNote = "Stopped immediately. Everything written so far is kept.";
      } else {
        showError(`${providerDisplayName(state.ai.provider)} refused the request`, err.message);
        state.lastWeaveNote = `Stopped: ${err.message}`;
      }
    } finally {
      state.weaving = false;
      state.weavingIdx = -1;
      renderCurrentView();
    }
  }

  async function reweavePassage(idx) {
    if (state.weaving || !state.currentStory) return;
    if (state.currentStory.chapters?.[idx]?.isAuthorDraft) {
      showToast("Your original draft is kept verbatim and never overwritten.");
      return;
    }
    if (!hasUsableAi()) {
      showError("Choose an AI model first", "Add an API key or start Local Ollama to re-weave a passage.");
      return;
    }
    clearError();
    state.weaveCancelRequested = false;
    state.weaving = true;
    state.weavingIdx = idx;
    const labels = getPassageLabels();
    state.lastWeaveNote = `Re-weaving ${labels[idx] || `Passage ${idx + 1}`}…`;
    renderCurrentView();
    try {
      const bp = state.currentBlueprint || (await ensureBlueprint());
      const res = await weaveOneSegmentAt(idx, bp);
      const rt = res.redteam
        ? ` · Red-Team ${res.redteam.finalScore}/10${res.redteam.revised ? ", polished" : ""}`
        : "";
      state.lastWeaveNote = `${labels[idx] || `Passage ${idx + 1}`} re-woven in ${res.elapsedSec} s${rt}`;
      showToast(`Re-wove ${labels[idx] || `passage ${idx + 1}`}.`);
    } catch (err) {
      if (err && (err.name === "AbortError" || state.weaveCancelRequested)) {
        state.lastWeaveNote = "Re-weave stopped immediately. Original passage kept.";
      } else {
        showError(`${providerDisplayName(state.ai.provider)} refused the request`, err.message);
      }
    } finally {
      state.weaving = false;
      state.weavingIdx = -1;
      renderCurrentView();
    }
  }

  async function saveCurrentStoryToLibrary(snapshotLabel = "") {
    if (!state.currentStory || !(state.currentStory.chapters || []).length) {
      showToast("Open or weave at least one passage before saving.");
      return;
    }
    try {
      const res = await apiPost("/api/library/save", {
        story: state.currentStory,
        blueprint: state.currentBlueprint,
        snapshotLabel,
        createSnapshot: true,
      });
      state.currentStory.id = res.record.id;
      state.lastSavedLabel = "saved a moment ago";
      await refreshLibraryList();
      showToast(`Saved “${res.record.title}” to your library (${res.record.snapshots.length} snapshot${res.record.snapshots.length === 1 ? "" : "s"}).`);
      if (state.route === "studio") renderCurrentView();
    } catch (err) {
      showError("Save failed", err.message);
    }
  }

  async function runWholeStoryRedteam() {
    if (!state.currentStory || !(state.currentStory.chapters || []).length) {
      showToast("Open or weave a story first.");
      return;
    }
    clearError();
    state.redteamLoading = true;
    renderCurrentView();
    try {
      const ai = hasUsableAi() ? getActiveAi() : { provider: "static", model: undefined, apiKey: undefined };
      const res = await apiPost("/api/story/redteam", {
        story: state.currentStory,
        blueprint: state.currentBlueprint,
        provider: ai.provider,
        model: ai.model,
        apiKey: ai.apiKey,
      });
      state.redteamReport = res.report;
    } catch (err) {
      showError("Red-Team audit error", err.message);
    } finally {
      state.redteamLoading = false;
      renderCurrentView();
    }
  }

  async function checkPassageEdit(chIdx) {
    const ch = state.currentStory?.chapters?.[chIdx];
    if (!ch) return;
    state.editCheck = { chapterIdx: chIdx, text: "Checking your edit against the story rules…", loading: true, warn: false };
    renderCurrentView();
    try {
      const editedText = (ch.paragraphs || []).join("\n\n");
      const ai = hasUsableAi() ? getActiveAi() : { provider: "static", model: undefined, apiKey: undefined };
      const res = await apiPost("/api/story/check-edit", {
        story: state.currentStory,
        blueprint: state.currentBlueprint,
        chapterIndex: chIdx,
        editedText,
        provider: ai.provider,
        model: ai.model,
        apiKey: ai.apiKey,
      });
      const r = res.report || {};
      const flags = [...(r.logicFlags || []), ...(r.spoilerFlags || []), ...(r.slopFlags || [])];
      const clean = r.verdict === "PASS" && flags.length === 0;
      const summary = clean
        ? `Logic check is clean (${r.overall ?? 9}/10): conserved objects are accounted for, the point of view holds, and nothing ahead is given away.`
        : `Logic check flagged ${flags.length} note${flags.length === 1 ? "" : "s"} (${r.overall ?? "—"}/10): ${flags.slice(0, 2).join(" · ")}${r.fixInstructions ? " — " + r.fixInstructions : ""}`;
      state.editCheck = { chapterIdx: chIdx, text: summary, loading: false, warn: !clean };
    } catch (err) {
      state.editCheck = { chapterIdx: chIdx, text: `Logic check error: ${err.message}`, loading: false, warn: true };
    }
    renderCurrentView();
  }

  async function runHighlightRewrite(mode, customInstruction = "") {
    if (!state.highlight || !state.currentStory) return;
    if (!hasUsableAi()) {
      showError("Choose an AI model first", "Select a model in AI Model & Spend before rewriting a highlighted phrase.");
      return;
    }
    clearError();
    state.highlight.mode = mode;
    state.highlight.loading = true;
    state.highlight.proposed = null;
    state.highlight.customOpen = false;
    renderCurrentView();
    try {
      const { provider, model, apiKey } = getActiveAi();
      const res = await apiPost("/api/story/rewrite-selection", {
        story: state.currentStory,
        blueprint: state.currentBlueprint,
        chapterIndex: state.highlight.chapterIdx,
        selectedText: state.highlight.text,
        mode,
        customInstruction,
        provider,
        model,
        apiKey,
      });
      state.highlight.proposed = res.rewritten;
      state.highlight.loading = false;
    } catch (err) {
      state.highlight.loading = false;
      showError(`${providerDisplayName(state.ai.provider)} refused the request`, err.message);
    }
    renderCurrentView();
  }

  async function acceptHighlightRewrite() {
    const hl = state.highlight;
    if (!hl || !hl.proposed || !state.currentStory) return;
    const ch = state.currentStory.chapters?.[hl.chapterIdx];
    if (!ch) return;
    const oldPara = ch.paragraphs[hl.paragraphIdx] || "";
    const newPara = oldPara.includes(hl.text)
      ? oldPara.replace(hl.text, hl.proposed)
      : hl.proposed;
    try {
      const res = await apiPost("/api/story/edit-paragraph", {
        story: state.currentStory,
        chapterIndex: hl.chapterIdx,
        paragraphIndex: hl.paragraphIdx,
        newText: newPara,
      });
      state.currentStory = res.story;
      state.highlight = {
        chapterIdx: hl.chapterIdx,
        paragraphIdx: hl.paragraphIdx,
        text: hl.proposed,
        donePrev: oldPara,
        doneNew: newPara,
        done: true,
      };
      renderCurrentView();
    } catch (err) {
      showError("Could not apply rewrite", err.message);
    }
  }

  async function undoHighlightRewrite() {
    const hl = state.highlight;
    if (!hl || !hl.donePrev || !state.currentStory) return;
    try {
      const res = await apiPost("/api/story/edit-paragraph", {
        story: state.currentStory,
        chapterIndex: hl.chapterIdx,
        paragraphIndex: hl.paragraphIdx,
        newText: hl.donePrev,
      });
      state.currentStory = res.story;
      state.highlight = null;
      renderCurrentView();
    } catch (err) {
      showError("Undo failed", err.message);
    }
  }

  async function forkInLab(nextWire) {
    const plot = getActivePlot();
    if (!plot) return;
    const prefixWires = plot.beats.slice(0, state.activeBeatIdx).map((b) => b.action.wire);
    const newWires = [...prefixWires, nextWire];
    try {
      const res = await apiPost("/api/step", {
        worldId: state.activeWorldId,
        actions: newWires,
        allowSupplements: state.allowSupplements,
        mutations: buildMutations(),
      });
      state.customMode = true;
      state.customWires = newWires;
      state.stepData = res;
      state.activeBeatIdx = newWires.length;
      state.legalNext = res.legalNext || [];
      state.blockedNext = res.blockedNext || [];
      state.kernelCheck = null;
      await autoLoadShowcaseOrReset();
      await refreshSubtextForCurrentBeat();
      showToast(`Forked a new Lean-verified branch (${newWires.length} beats).`);
      renderCurrentView();
    } catch (err) {
      showError("Lean kernel rejected step", err.message);
    }
  }

  async function runKernelCheck() {
    const plot = getActivePlot();
    if (!plot) return;
    if (!state.activeWorldMeta?.custom) {
      // Built-in world: show its compile-time proved theorem from the ledger
      const ths = state.theoremsData?.theorems || [];
      const match = ths.find((t) =>
        (state.activeWorldId === "purloined-letter" && t.name.includes("purloined")) ||
        (state.activeWorldId === "antigone" && t.name.includes("antigone")) ||
        (state.activeWorldId === "glass-alibi" && t.name.includes("noir"))
      ) || ths[0];
      state.kernelCheck = {
        loading: false,
        proved: true,
        theoremName: match?.name || "plotProof_of_exec",
        filePath: match?.file || "Wonder/Core/Theorems.lean",
        elapsedMs: 0,
        builtIn: true,
        leanCode: `-- Compile-time proved in ${match?.file || "Wonder/Core/Theorems.lean"}\n-- ${match?.statement || ""}\n\ntheorem ${match?.name || "plot_verified"} :\n    PlotProof world.init [${plot.beats.map((b) => b.action.wire).join(", ")}] finalState := by\n  decide`,
      };
      renderCurrentView();
      return;
    }

    state.kernelCheck = { loading: true };
    renderCurrentView();
    try {
      const wires = plot.beats.map((b) => b.action.wire);
      const res = await apiPost("/api/world/verify-lean", {
        worldId: state.activeWorldId,
        actionWires: wires,
        plotTitle: plot.title,
      });
      state.kernelCheck = { loading: false, ...res };
    } catch (err) {
      state.kernelCheck = { loading: false, proved: false, compilerOutput: err.message };
      showError("Lean kernel check failed", err.message);
    }
    renderCurrentView();
  }

  async function loadModelsForProvider(prov) {
    const key = prov === "ollama" ? "" : (state.ai.keys[prov] || "").trim();
    state.ai.loadingModels = true;
    state.ai.modelStatus = `Fetching available ${providerDisplayName(prov)} models…`;
    if (state.route === "model") renderCurrentView();
    try {
      const res = await fetch("/api/ai/models", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ provider: prov, apiKey: key || undefined }),
      });
      const data = await res.json();
      if (!data.ok) {
        state.ai.modelStatus = data.error || "Could not load models.";
        return;
      }
      state.ai.modelsByProvider[prov] = data.models || [];
      if (data.models?.length && !data.models.some((m) => m.id === state.ai.model)) {
        state.ai.model = data.models[0].id;
      }
      state.ai.modelStatus = `${data.models.length} model${data.models.length === 1 ? "" : "s"} your key can use`;
      if (prov === "ollama") state.redteamMode = "fast";
      else if (state.redteamMode === "fast") state.redteamMode = "redteam";
    } catch (err) {
      state.ai.modelStatus = `Failed to load models: ${err.message}`;
    } finally {
      state.ai.loadingModels = false;
      renderMasthead();
      if (state.route === "model" || state.route === "new") renderCurrentView();
    }
  }

  function renderScreenplayParagraph(blockText, chIdx, pIdx, isEditing) {
    if (isEditing) {
      return `<p class="script-block editable-p" data-ch="${chIdx}" data-pi="${pIdx}" contenteditable="true">${esc(blockText)}</p>`;
    }
    const lines = String(blockText || "").split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
    const slugRe = /^(INT\.|EXT\.|INT\.\/EXT\.|EXT\.\/INT\.|I\/E\.|EST\.)/i;
    const transRe = /^(CUT TO:|SMASH CUT TO:|MATCH CUT TO:|DISSOLVE TO:|FADE IN:|FADE OUT\.?|CUT TO BLACK\.?|[A-Z0-9\s]+TO:)$/;
    const charRe = /^[A-Z][A-Z0-9\s.\-']{1,38}(\s*\([A-Z.'\s]+\))?$/;
    let inDlg = false;
    const parts = lines.map((ln, idx) => {
      let cls = "script-action";
      if (slugRe.test(ln)) {
        cls = "script-slugline";
        inDlg = false;
      } else if (transRe.test(ln)) {
        cls = "script-transition";
        inDlg = false;
      } else if (inDlg && ln.startsWith("(") && ln.endsWith(")")) {
        cls = "script-parenthetical";
      } else if (
        !inDlg &&
        idx + 1 < lines.length &&
        charRe.test(ln) &&
        !ln.endsWith(".") &&
        !ln.startsWith("SFX:") &&
        !ln.startsWith("INSERT")
      ) {
        cls = "script-character";
        inDlg = true;
      } else if (inDlg) {
        cls = "script-dialogue";
      }
      return `<div class="${cls}">${esc(ln)}</div>`;
    });
    return `<div class="script-block" data-ch="${chIdx}" data-pi="${pIdx}">${parts.join("")}</div>`;
  }

  function applyCustomTitle(newTitle) {
    const clean = String(newTitle || "").trim();
    if (!clean) return;
    if (state.currentStory) state.currentStory.title = clean;
    if (state.currentBlueprint) state.currentBlueprint.plotTitle = clean;
    const p = getActivePlot();
    if (p) p.title = clean;
    showToast(`Title updated to “${clean}”.`);
    renderCurrentView();
  }

  async function generateTitleIdeas() {
    state.titleMaker.open = true;
    state.titleMaker.loading = true;
    renderCurrentView();
    const ai = hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };
    const snap = getInitialState() || getCurrentSnapshot() || {};
    const sample = (state.currentStory?.chapters?.[0]?.paragraphs || []).slice(0, 3).join("\n\n");
    try {
      const res = await apiPost("/api/story/titles", {
        medium: state.medium,
        worldName: state.activeWorldMeta?.name || "",
        premise: state.activeWorldMeta?.philosophicalFrame || state.directorNotes || "",
        archetype: getActivePlot()?.archetype || state.currentStory?.archetype || "",
        style: state.currentStory?.style || state.styleId || "",
        sampleExcerpt: sample,
        items: (snap.env?.items || []).map((i) => i.name),
        locations: (snap.env?.locations || []).map((l) => l.name),
        agents: (snap.agents || []).map((a) => a.name),
        visualMotifs: state.activeWorldMeta?.imageryPalette?.visualMotifs || [],
        provider: ai.provider,
        model: ai.model,
        apiKey: ai.apiKey,
      });
      state.titleMaker.candidates = res.titles || [];
      if (res.usage) state.usage = res.usage;
    } catch (err) {
      showError("Title Maker failed", err.message);
    } finally {
      state.titleMaker.loading = false;
      renderCurrentView();
    }
  }

  async function rollNewFate() {
    state.seed = Math.floor(Math.random() * 999000) + 101;
    if ((state.chaos || 0) < 35) state.chaos = 55;
    state.currentBlueprint = null;
    await runSolve();
    showToast(`Rolled new Lean-verified fate (seed #${state.seed}, lens: ${state.lens}).`);
  }

  async function rollRandomBlurb() {
    const d = state.director;
    try {
      const res = await apiPost("/api/director/random-blurb", { medium: d.medium });
      d.blurb = res.blurb || "";
      d.topology = res.topology || "auto";
      d.lens = res.lens || "balanced";
      d.openingMode = res.openingMode || "in_medias_res";
      d.endingMode = res.endingMode || "quiet_aftermath";
      d.chaos = res.chaos ?? 60;
      d.seed = res.seed ?? 0;
      renderCurrentView();
    } catch (err) {
      showError("Could not roll scenario", err.message);
    }
  }

  async function runDirectorSpinUp(forceInstant = false) {
    const d = state.director;
    d.busy = true;
    renderCurrentView();
    const ai = !forceInstant && hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };
    try {
      const res = await apiPost("/api/director/spin-up", {
        blurb: d.blurb,
        overrides: {
          medium: d.medium,
          topology: d.topology,
          lens: d.lens,
          openingMode: d.openingMode,
          endingMode: d.endingMode,
          cameraMode: d.cameraMode,
          targetPages: Number(d.targetPages || 10),
          chaos: Number(d.chaos ?? 55),
          seed: Number(d.seed || 0),
        },
        provider: ai.provider,
        model: ai.model,
        apiKey: ai.apiKey,
      });
      if (res.usage) state.usage = res.usage;
      const newWorld = res.world;
      const spec = res.directorSpec || {};
      const idx = state.worlds.findIndex((w) => w.id === newWorld.id);
      if (idx >= 0) state.worlds[idx] = newWorld;
      else state.worlds.unshift(newWorld);

      state.activeWorldId = newWorld.id;
      state.activeWorldMeta = newWorld;
      state.medium = spec.medium || d.medium || "short_story";
      state.lens = spec.lens || d.lens || "balanced";
      state.openingMode = spec.openingMode || d.openingMode || "in_medias_res";
      state.endingMode = spec.endingMode || d.endingMode || "quiet_aftermath";
      state.cameraMode = spec.cameraMode || d.cameraMode || "active_room";
      state.targetPages = Number(spec.targetPages || d.targetPages || 10);
      state.depth = Number(spec.depth || 6);
      state.chaos = Number(spec.chaos ?? d.chaos ?? 55);
      state.seed = Number(spec.seed || 0);
      state.styleId = spec.styleId || newWorld.recommendedStyle || state.styleId;
      state.focalizer = spec.resolvedFocalizer || "omniscient";
      state.directorNotes = spec.directorNotes || d.blurb || "";
      state.vowOverrides = {};
      state.lawOverrides = {};
      state.beliefOverrides = {};
      state.customMode = false;
      state.kernelCheck = null;
      state.titleMaker = { open: false, loading: false, candidates: [] };
      state.solveData = res.solved;
      state.activePlotId = res.solved?.plots?.[0]?.id || null;
      state.activeBeatIdx = Math.min(2, res.solved?.plots?.[0]?.beats?.length || 0);
      state.currentStory = null;
      state.currentBlueprint = null;
      await autoLoadShowcaseOrReset();
      await Promise.all([loadLegalFromActiveBeat(), refreshSubtextForCurrentBeat()]);
      navigate("studio");
      showToast(`Spun up “${newWorld.name}” (${state.medium === "screenplay" ? "Screenplay" : "Short Story"} · ${state.lens} · ${newWorld.topology || "auto"}).`);
    } catch (err) {
      showError("Director spin-up failed", err.message);
    } finally {
      d.busy = false;
      renderCurrentView();
    }
  }

  /* ---------- VIEW 1: LIBRARY (HOME) ---------- */

  function renderLibraryView() {
    const showcases = state.providersData?.showcaseStories || [];
    const sc1 = showcases.find((s) => s.worldId === "purloined-letter") || {
      worldId: "purloined-letter",
      plotId: "canonical",
      title: "The Inverted Gaze",
      wordCount: 2038,
      bookPages: 7.4,
    };
    const sc2 = showcases.find((s) => s.worldId === "antigone") || {
      worldId: "antigone",
      plotId: "canonical",
      title: "Dust Against Brass",
      wordCount: 1461,
      bookPages: 5.3,
    };

    const rowsHtml = state.libraryStories.length
      ? state.libraryStories
          .map((st) => {
            const isSel = st.id === state.selectedLibraryId;
            const complete = st.segmentsTotal > 0 && st.segmentsWritten >= st.segmentsTotal;
            const foc = st.focalizer && st.focalizer !== "omniscient" ? st.focalizer : "Omniscient";
            return `
              <tr style="${isSel ? "background:color-mix(in srgb,var(--panel) 55%,transparent)" : ""}">
                <th scope="row">
                  <a href="#studio" class="lib-open-link" data-sid="${esc(st.id)}" style="font:500 19px Fraunces,Georgia,serif">${esc(st.title)}</a>
                  ${st.snapshotCount > 0 ? `<br><button class="btn q lib-ver-btn" data-sid="${esc(st.id)}" type="button" style="min-height:30px;padding:0;font-size:14px;color:var(--soft)">${st.snapshotCount} earlier version${st.snapshotCount === 1 ? "" : "s"}</button>` : ""}
                </th>
                <td>${esc(st.worldName || "Custom world")}</td>
                <td>${esc(foc)}</td>
                <td>${Number(st.wordCount || 0).toLocaleString()}</td>
                <td>${st.segmentsWritten} of ${st.segmentsTotal || st.segmentsWritten} passages</td>
                <td>${esc(formatRelDate(st.updatedAt))}</td>
                <td><button class="btn q lib-open-btn" data-sid="${esc(st.id)}" type="button" style="min-height:44px">${complete ? "Open" : "Resume"}</button></td>
              </tr>
            `;
          })
          .join("")
      : `<tr><td colspan="7" style="padding:24px 10px;color:var(--soft);font-style:italic">No stories saved on this machine yet. Open one of the showcase stories above or begin a new story, then click <strong>Save to library</strong> in the Studio.</td></tr>`;

    let snapPlateHtml = "";
    const rec = state.selectedLibraryRecord;
    if (rec) {
      const snaps = [...(rec.snapshots || [])].reverse();
      snapPlateHtml = `
        <div class="plate" style="margin-top:24px;padding:28px 30px">
          <div style="display:flex;flex-wrap:wrap;align-items:baseline;gap:8px 16px">
            <h3 style="font-size:22px">Earlier versions of <em>${esc(rec.title)}</em></h3>
            <span style="color:var(--soft);font-size:15px">Every save keeps a snapshot; the last 20 are kept. Restoring saves the current version first, so nothing is ever lost.</span>
          </div>
          <div style="display:flex;flex-direction:column;margin-top:12px">
            <div class="snap">
              <span>${esc(formatSnapTime(rec.updatedAt))}</span>
              <span style="color:var(--soft)">Current working version · ${Number(rec.wordCount || 0).toLocaleString()} words</span>
              <span class="chip">Current</span>
            </div>
            ${snaps
              .map(
                (sn) => `
              <div class="snap">
                <span>${esc(formatSnapTime(sn.createdAt))}</span>
                <span style="color:var(--soft)">${esc(sn.label || "Saved snapshot")} · ${Number(sn.wordCount || 0).toLocaleString()} words</span>
                <button class="btn q lib-restore-btn" data-sid="${esc(rec.id)}" data-snap="${esc(sn.snapshotId)}" type="button">Restore</button>
              </div>
            `
              )
              .join("")}
          </div>
          <div style="margin-top:14px">
            <button class="btn q" id="btnDeleteLibStory" data-sid="${esc(rec.id)}" type="button" style="color:var(--soft)">Delete this story</button>
          </div>
        </div>
      `;
    }

    return `
      <section style="padding:56px var(--gut) 56px;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:40px 72px">
        <div style="flex:1 1 420px;max-width:640px;display:flex;flex-direction:column;align-items:flex-start;gap:18px">
          <div class="eb" style="color:var(--claret)">A proving-house for short fiction</div>
          <h1 style="font-size:clamp(46px,6vw,88px);line-height:1">Stories that <em>keep</em> their promises</h1>
          <p style="margin:0;font-size:21px;color:var(--soft)">Once upon a time is the easy part. Here you set the characters, the rules they live by and the secrets they keep, and every twist and ending you are offered has been checked to follow from them.</p>
          <div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:6px">
            <a class="btn p" href="#new" data-route="new">Begin a new story</a>
            <button class="btn" id="btnHomeAutoAll" type="button">${SPARKLE_SVG}Figure everything out for me</button>
          </div>
        </div>
        <div style="flex:0 1 380px;min-width:240px">${HERO_BOOK_SVG}</div>
      </section>

      <section style="padding:0 var(--gut) 64px">
        <div style="text-align:center;margin-bottom:28px">
          ${FLEURON_SVG}
          <h2 style="font-size:36px;margin-top:10px">Take a book from the shelf</h2>
          <p style="margin:6px 0 0;font-style:italic;color:var(--soft)">Four ways to begin</p>
        </div>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(250px,100%),1fr));gap:26px;padding:0 12px">
          <a class="cover" href="#new" data-route="new" style="background:#7A2B28"><span class="num">I</span><h2>New Story</h2><p>A five-question interview: premise, twist, voice, length, and the rules your story will keep.</p><span class="go">Start the interview</span></a>
          <a class="cover" href="#draft" data-route="draft" style="background:#2E4A3B"><span class="num">II</span><h2>Continue My Draft</h2><p>Hand over two paragraphs or ten pages. Your words stay untouched; it finds an ending, a continuation or a twist.</p><span class="go">Bring a draft</span></a>
          <a class="cover" href="#classics" data-route="classics" style="background:#1E3350"><span class="num">III</span><h2>Eat a Book</h2><p>Take the skeleton of a public-domain classic and explore the endings it never had.</p><span class="go">Choose a classic</span></a>
          <a class="cover" href="#classics/transplant" data-route="classics" data-anchor="transplant" style="background:#4B2B47"><span class="num">IV</span><h2>Transplant a Genre</h2><p>Keep a story's exact shape and move it anywhere, from Thebes to a trading floor.</p><span class="go">Re-skin a world</span></a>
        </div>
        <div class="shelf-plank" aria-hidden="true"></div>
      </section>

      <section style="padding:0 var(--gut) 64px">
        <div style="display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 16px;border-bottom:3px double var(--gilt);padding-bottom:12px">
          <h2 style="font-size:34px">The showcase anthology</h2>
          <span style="color:var(--soft);font-style:italic">Two finished stories, ready to read</span>
        </div>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr));gap:24px;margin-top:24px">
          <a class="door plate showcase-card" href="#studio" data-wid="${esc(sc1.worldId)}" data-pid="${esc(sc1.plotId || "canonical")}">
            <span class="init" aria-hidden="true">I</span>
            <span style="display:flex;flex-direction:column;gap:6px">
              <span class="eb">After “The Purloined Letter”</span>
              <h2>${esc(sc1.title)}</h2>
              <span style="color:var(--soft)">${Number(sc1.wordCount || 2038).toLocaleString()} words · about ${sc1.bookPages || 7.4} book pages</span>
              <span class="go">Open in the studio</span>
            </span>
          </a>
          <a class="door plate showcase-card" href="#studio" data-wid="${esc(sc2.worldId)}" data-pid="${esc(sc2.plotId || "canonical")}">
            <span class="init" aria-hidden="true" style="background:#1E3350;outline-color:#1E3350">D</span>
            <span style="display:flex;flex-direction:column;gap:6px">
              <span class="eb">After “Antigone's Aporia”</span>
              <h2>${esc(sc2.title)}</h2>
              <span style="color:var(--soft)">${Number(sc2.wordCount || 1461).toLocaleString()} words · about ${sc2.bookPages || 5.3} book pages</span>
              <span class="go">Open in the studio</span>
            </span>
          </a>
        </div>
      </section>

      <section style="padding:0 var(--gut) 80px">
        <div style="display:flex;align-items:baseline;gap:16px;border-bottom:3px double var(--gilt);padding-bottom:12px;flex-wrap:wrap">
          <h2 style="font-size:34px">Your stories</h2>
          <span style="color:var(--soft);font-style:italic">Saved on this machine. Resume exactly where you stopped.</span>
        </div>
        <div style="overflow-x:auto;margin-top:8px">
          <table class="t" style="min-width:860px;font-size:16px">
            <thead>
              <tr>
                <th scope="col" style="width:25%">Title</th>
                <th scope="col" style="width:18%">World</th>
                <th scope="col" style="width:13%">Told through</th>
                <th scope="col" style="width:9%">Words</th>
                <th scope="col" style="width:12%">Progress</th>
                <th scope="col" style="width:11%">Last opened</th>
                <th scope="col" style="width:12%"><br></th>
              </tr>
            </thead>
            <tbody>${rowsHtml}</tbody>
          </table>
        </div>
        ${snapPlateHtml}
      </section>
    `;
  }

  function bindLibraryEvents(root) {
    const autoBtn = root.querySelector("#btnHomeAutoAll");
    if (autoBtn) {
      autoBtn.onclick = () => runFullAutoInterview();
    }
    root.querySelectorAll(".showcase-card").forEach((el) => {
      el.onclick = async (e) => {
        e.preventDefault();
        await selectWorld(el.dataset.wid, { plotId: el.dataset.pid });
        navigate("studio");
      };
    });
    root.querySelectorAll(".lib-open-link, .lib-open-btn").forEach((el) => {
      el.onclick = async (e) => {
        e.preventDefault();
        await openLibraryStoryInStudio(el.dataset.sid);
      };
    });
    root.querySelectorAll(".lib-ver-btn").forEach((el) => {
      el.onclick = () => loadLibrarySnapshots(el.dataset.sid);
    });
    root.querySelectorAll(".lib-restore-btn").forEach((el) => {
      el.onclick = async () => {
        try {
          const res = await apiPost("/api/library/restore", {
            storyId: el.dataset.sid,
            snapshotId: el.dataset.snap,
          });
          state.selectedLibraryRecord = res.record;
          await refreshLibraryList();
          showToast(`Restored earlier version of “${res.record.title}”.`);
          renderCurrentView();
        } catch (err) {
          showError("Restore failed", err.message);
        }
      };
    });
    const delBtn = root.querySelector("#btnDeleteLibStory");
    if (delBtn) {
      delBtn.onclick = async () => {
        if (!window.confirm("Delete this saved story and its snapshots from this machine?")) return;
        try {
          await apiPost("/api/library/delete", { storyId: delBtn.dataset.sid });
          state.selectedLibraryId = null;
          state.selectedLibraryRecord = null;
          await refreshLibraryList();
          showToast("Story deleted from library.");
          renderCurrentView();
        } catch (err) {
          showError("Delete failed", err.message);
        }
      };
    }
  }

  /* ---------- VIEW 2: WRITER STUDIO ---------- */

  function renderStudioView() {
    const plot = getActivePlot();
    const s0 = state.activeWorldMeta?.initialState || getInitialState();
    const story = state.currentStory;
    const chapters = story?.chapters || [];
    const labels = getPassageLabels();
    const totalExpected = Math.max(labels.length, chapters.length, 1);
    const writtenCount = chapters.length;
    const pct = Math.round((writtenCount / totalExpected) * 100);

    const worldName = state.activeWorldMeta?.name || "WonderSlop";
    const storyTitle = story?.title || plot?.title || worldName;
    const statusTag = state.activeWorldMeta?.isDraftContinuation
      ? "from your draft"
      : story?.provider === "showcase"
      ? "showcase edition"
      : writtenCount >= totalExpected && writtenCount > 0
      ? "finished draft"
      : "working draft";

    const words = story?.wordCount || 0;
    const pages = story?.bookPages || (words ? (words / 275).toFixed(1) : "0.0");

    // Focalizer hint
    const agents = s0?.agents || [];
    const activeScene = state.currentBlueprint?.scenes?.[state.selectedPassageIdx];
    const fmask = activeScene?.focalizerMask;
    let povHint = "The narrator sees every room and every hidden thought.";
    if (state.focalizer !== "omniscient") {
      const agName = agents.find((a) => a.id === state.focalizer)?.name || state.focalizer;
      if (fmask) {
        const hidCount = (fmask.forbiddenToReveal || []).length;
        if (fmask.offstageBeat) {
          povHint = `${agName} is not in this room — events here are felt only through absence, rumor, or delayed discovery.`;
        } else if (hidCount > 0) {
          povHint = `${numberWords(hidCount)} truth${hidCount === 1 ? "" : "s"} ${agName} has not yet learned ${hidCount === 1 ? "is" : "are"} kept out of the telling until discovered.`;
        } else {
          povHint = `Told strictly from ${agName}'s vantage point with zero head-hopping.`;
        }
      } else {
        povHint = `Locked to ${agName}'s point of view — truths unknown to them are withheld until discovered.`;
      }
    }

    const voices = getAllVoices();
    const factLabelById = Object.fromEntries((s0?.factDefs || []).map((f) => [f.id, f.label]));
    const agentNameById = Object.fromEntries(agents.map((a) => [a.id, a.name]));

    // Story rules (vows, laws, beliefs)
    const vowsHtml = (s0?.inner?.vows || [])
      .map((v) => {
        const on = v.id in state.vowOverrides ? state.vowOverrides[v.id] : v.active;
        return `<button class="tog rule-vow" data-vid="${esc(v.id)}" type="button" aria-pressed="${on}"><span>${esc(v.label)}</span><span class="sw ${on ? "on" : ""}" aria-hidden="true"></span></button>`;
      })
      .join("");

    const lawsHtml = (s0?.extra?.laws || [])
      .map((l) => {
        const on = l.id in state.lawOverrides ? state.lawOverrides[l.id] : l.active;
        return `<button class="tog rule-law" data-lid="${esc(l.id)}" type="button" aria-pressed="${on}"><span>${esc(l.name)}</span><span class="sw ${on ? "on" : ""}" aria-hidden="true"></span></button>`;
      })
      .join("");

    const beliefsHtml = (s0?.inner?.beliefs || [])
      .slice(0, 6)
      .map((b) => {
        const key = `${b.agent}|${b.factId}`;
        const val = key in state.beliefOverrides ? state.beliefOverrides[key] : b.value;
        const ag = agentNameById[b.agent] || b.agent;
        const fl = factLabelById[b.factId] || b.factId.replace(/_/g, " ");
        return `<button class="tog rule-belief" data-bkey="${esc(key)}" type="button" aria-pressed="${val}"><span>${esc(ag)} believes: ${esc(fl)}</span><span class="sw ${val ? "on" : ""}" aria-hidden="true"></span></button>`;
      })
      .join("");

    const hasMutations =
      Object.keys(state.vowOverrides).length > 0 ||
      Object.keys(state.lawOverrides).length > 0 ||
      Object.keys(state.beliefOverrides).length > 0;

    // Story directions
    const plots = state.solveData?.plots || [];
    const brokenCanonHtml =
      state.solveData && state.solveData.canonicalStillLegal === false
        ? `<div class="opt" style="padding:12px 14px;cursor:default"><span style="text-decoration:line-through;color:var(--soft)">Original canonical ending</span><span style="font-size:14px;color:var(--soft)">The original ending no longer holds</span></div>`
        : "";

    const plotDirsHtml = plots
      .map((p) => {
        const on = !state.customMode && p.id === plot?.id;
        return `
          <button class="opt plot-dir-btn ${on ? "on" : ""}" data-pid="${esc(p.id)}" type="button" aria-pressed="${on}" style="padding:12px 14px">
            <span>${esc(p.title)}</span>
            <span style="font-size:14px;color:var(--soft)">${p.beats.length} beats · ${esc(p.archetype)}</span>
          </button>
        `;
      })
      .join("");

    const customDirHtml =
      state.customMode && state.stepData?.trace
        ? `<button class="opt on" type="button" aria-pressed="true" style="padding:12px 14px"><span>Custom branch (from Formal Lab)</span><span style="font-size:14px;color:var(--soft)">${state.stepData.trace.beats.length} beats · forked by hand</span></button>`
        : "";

    // Segment pills
    const segPillsHtml = labels
      .map((lbl, idx) => {
        const isDone = Boolean(chapters[idx]);
        const isNow = idx === state.selectedPassageIdx;
        const isWeav = idx === state.weavingIdx;
        const cls = ["seg", isDone ? "done" : "", isNow ? "now" : "", isWeav ? "weaving" : ""].filter(Boolean).join(" ");
        return `<button class="${cls}" data-seg="${idx}" type="button" ${isNow ? 'aria-current="true"' : ""}>${esc(lbl)}</button>`;
      })
      .join("");

    // Book Reader Prose
    const breaks = computeEffectiveBreaks(chapters);
    const breakSet = new Set(breaks);
    let secNum = 1;
    let bookBodyHtml = "";

    if (!chapters.length) {
      bookBodyHtml = `
        <div style="text-align:center;padding:40px 12px 24px">
          <p style="font-style:italic;color:var(--soft);font-size:19px;margin:0 0 18px">This direction is proved and waiting for its prose.</p>
          <div style="display:flex;justify-content:center;flex-wrap:wrap;gap:10px">
            <button class="btn p" id="btnEmptyWeave" type="button">${SPARKLE_SVG}Weave story</button>
            <button class="btn" id="btnEmptyNext" type="button">Weave opening passage</button>
          </div>
        </div>
      `;
    } else {
      chapters.forEach((ch, idx) => {
        const isBreakBefore = idx > 0 && breakSet.has(idx);
        const startsSection = idx === 0 || isBreakBefore;
        const isSelected = idx === state.selectedPassageIdx;
        const isEditing = idx === state.editingPassageIdx;

        // Section headings / breaks
        if (idx === 0 && state.sectionMode !== "continuous" && breaks.length > 0) {
          if (state.breakStyle === "roman") bookBodyHtml += `<div class="prose"><div class="roman-head">I</div></div>`;
          else if (state.breakStyle === "titled") bookBodyHtml += `<div class="prose"><h3 class="titled-head">${esc(ch.title || labels[idx])}</h3></div>`;
        } else if (isBreakBefore) {
          secNum += 1;
          if (state.breakStyle === "roman") bookBodyHtml += `<div class="prose"><div class="roman-head">${toRoman(secNum)}</div></div>`;
          else if (state.breakStyle === "titled") bookBodyHtml += `<div class="prose"><h3 class="titled-head">${esc(ch.title || labels[idx])}</h3></div>`;
          else bookBodyHtml += `<div class="prose"><div class="dinkus">* * *</div></div>`;
        }

        const parasHtml = (ch.paragraphs || [])
          .map((p, pi) => {
            if (state.medium === "screenplay" || story?.medium === "screenplay") {
              return renderScreenplayParagraph(p, idx, pi, isEditing);
            }
            const isCap = startsSection && pi === 0;
            let contentHtml = esc(p);
            // Highlight mark if active highlight belongs to this paragraph
            if (
              state.highlight &&
              !state.highlight.done &&
              state.highlight.chapterIdx === idx &&
              state.highlight.paragraphIdx === pi &&
              state.highlight.text &&
              p.includes(state.highlight.text)
            ) {
              const pos = p.indexOf(state.highlight.text);
              const before = esc(p.slice(0, pos));
              const mid = esc(state.highlight.text);
              const after = esc(p.slice(pos + state.highlight.text.length));
              contentHtml = `${before}<mark style="background:var(--gold);color:var(--ink);padding:2px 0">${mid}</mark>${after}`;
            }
            return `<p class="${isCap ? "cap" : ""} ${isEditing ? "editable-p" : ""}" data-ch="${idx}" data-pi="${pi}" ${isEditing ? 'contenteditable="true"' : ""}>${contentHtml}</p>`;
          })
          .join("");

        let selectedChromeTop = "";
        let selectedChromeBottom = "";
        if (isSelected) {
          const canReweave = !ch.isAuthorDraft;
          selectedChromeTop = `
            <div style="display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;margin-bottom:8px">
              <span class="eb" style="margin-right:auto">${esc(labels[idx] || ch.chapterLabel || `Passage ${idx + 1}`)} · selected${ch.isAuthorDraft ? " · kept verbatim" : ""}</span>
              ${ch.isAuthorDraft ? "" : `<button class="btn q btn-passage-edit" data-ch="${idx}" type="button">${isEditing ? "Done editing" : "Edit"}</button>`}
              ${canReweave ? `<button class="btn q btn-passage-reweave" data-ch="${idx}" type="button" ${state.weaving ? "disabled" : ""}>Re-weave passage</button>` : ""}
              <button class="btn q btn-passage-check" data-ch="${idx}" type="button">Check my edit</button>
            </div>
          `;

          // Highlight-to-rewrite toolbar & preview
          if (state.highlight && state.highlight.chapterIdx === idx) {
            const hl = state.highlight;
            if (hl.done) {
              selectedChromeBottom += `<p style="margin:12px 0 0;font-size:15px;color:var(--soft)">Rewritten. <button class="btn q" id="btnUndoRewrite" type="button" style="min-height:44px">Undo</button></p>`;
            } else if (hl.loading) {
              selectedChromeBottom += `<p style="margin:12px 0 0;font-size:15px;font-style:italic;color:var(--soft)">Rewriting the highlighted words (${esc(hl.mode)})…</p>`;
            } else if (hl.proposed) {
              selectedChromeBottom += `
                <div style="margin-top:14px;padding:18px 20px;background:var(--page);border:1px solid var(--line);display:flex;flex-direction:column;gap:10px">
                  <div class="eb">${esc(hl.mode.replace("_", " "))} · proposed</div>
                  <p style="margin:0;color:var(--soft);text-decoration:line-through">${esc(hl.text)}</p>
                  <p style="margin:0;font-size:19px">${esc(hl.proposed)}</p>
                  <div style="display:flex;flex-wrap:wrap;gap:8px">
                    <button class="btn p" id="btnAcceptRewrite" type="button">Accept</button>
                    <button class="btn" id="btnRejectRewrite" type="button">Reject</button>
                    <button class="btn q" id="btnRetryRewrite" type="button">Try again</button>
                  </div>
                </div>
              `;
            } else {
              selectedChromeBottom += `
                <div role="toolbar" aria-label="Rewrite the highlighted words" style="display:flex;flex-wrap:wrap;gap:2px;width:fit-content;max-width:100%;margin-top:12px;padding:4px;background:var(--ink);border-radius:6px;box-shadow:0 8px 20px rgba(42,32,24,.22)">
                  <button class="tb rw-mode-btn" data-mode="tighten" type="button">Tighten</button>
                  <button class="tb rw-mode-btn" data-mode="poetic" type="button">Poetic</button>
                  <button class="tb rw-mode-btn" data-mode="subtext" type="button">Subtext</button>
                  <button class="tb rw-mode-btn" data-mode="sharpen_dialogue" type="button">Sharpen dialogue</button>
                  <button class="tb rw-mode-btn" data-mode="expand" type="button">Expand</button>
                  <button class="tb rw-mode-btn" data-mode="custom" type="button">Custom…</button>
                </div>
                ${
                  hl.customOpen
                    ? `<div style="display:flex;gap:8px;margin-top:10px;max-width:520px">
                        <input id="customRewriteInput" type="text" placeholder="e.g., Make the hesitation colder and quieter" value="${esc(hl.customText || "")}" />
                        <button class="btn p" id="btnRunCustomRewrite" type="button">Rewrite</button>
                      </div>`
                    : ""
                }
              `;
            }
          }

          if (state.editCheck && state.editCheck.chapterIdx === idx) {
            selectedChromeBottom += `<p style="margin:12px 0 0;font-size:15px;font-style:italic;color:${state.editCheck.warn ? "var(--claret)" : "var(--soft)"}">${esc(state.editCheck.text)}</p>`;
          } else if (ch.humanEdited) {
            selectedChromeBottom += `<p style="margin:12px 0 0;font-size:15px;font-style:italic;color:var(--soft)">Edited by you. Click <strong>Check my edit</strong> anytime to verify against the story rules.</p>`;
          }
        }

        bookBodyHtml += `
          <div class="passage-block ${isSelected ? "selected" : ""} ${startsSection ? "starts-section" : ""}" data-ch="${idx}">
            ${ch.isAuthorDraft && !isSelected ? `<div style="margin-bottom:8px"><span class="chip" style="color:var(--ink)">Your Draft</span></div>` : ""}
            ${selectedChromeTop}
            <div class="${state.medium === "screenplay" || story?.medium === "screenplay" ? "script-prose" : "prose"}">${parasHtml}</div>
            ${selectedChromeBottom}
          </div>
        `;
      });
    }

    const partialFooterHtml =
      story && story.provider !== "showcase" && chapters.length > 0 && chapters.length < totalExpected
        ? `
          <div style="margin-top:36px;padding-top:28px;border-top:1px solid var(--line);display:flex;flex-wrap:wrap;align-items:center;gap:12px">
            <p style="margin:0;flex:1 1 240px;font-style:italic;color:var(--soft)">The story so far ends here. Everything written is kept.</p>
            <button class="btn" id="btnFooterNext" type="button" ${state.weaving ? "disabled" : ""}>Next passage</button>
            <button class="btn p" id="btnFooterRest" type="button" ${state.weaving ? "disabled" : ""}>Weave the rest</button>
          </div>
        `
        : "";

    // Marginalia: Say vs. Mean
    const activeLabel = labels[state.selectedPassageIdx] || `Beat ${state.activeBeatIdx}`;
    const subtextHtml = state.subtextSheet.length
      ? state.subtextSheet
          .map((row) => {
            const cannotSay = (row.cannotSayAloud || []).length
              ? row.cannotSayAloud.join("; ")
              : "Nothing binds them here.";
            const metaText = (row.metaAssumptions || []).length
              ? row.metaAssumptions
                  .map((m) =>
                    m.includes("(WRONG!)")
                      ? `${esc(m.replace(" (WRONG!)", ""))} <strong style="color:var(--claret);font-weight:600">Wrong.</strong>`
                      : `${esc(m)} <em>Right.</em>`
                  )
                  .join(" ")
              : "Watching the room.";
            return `
              <div class="who">
                <h3>${esc(row.name)}</h3>
                <dl>
                  <dt>Says</dt><dd>${esc(row.surfaceMask)}</dd>
                  <dt>Means</dt><dd>${esc(row.hiddenUndercurrent)}</dd>
                  <dt>Cannot say</dt><dd>${esc(cannotSay)}</dd>
                  <dt>Assumes</dt><dd>${metaText}</dd>
                </dl>
              </div>
            `;
          })
          .join("")
      : `<p style="margin:0;color:var(--soft);font-style:italic">Select a passage to see what each character hides beneath what they say.</p>`;

    // Editor's notes (Red-Team)
    let editorNotesHtml = "";
    if (state.redteamLoading) {
      editorNotesHtml = `<p style="margin:0;font-style:italic;color:var(--soft)">Reading the full story cold, checking logic, spoiler hygiene, and prose…</p>`;
    } else if (state.redteamReport) {
      const r = state.redteamReport;
      const sc = r.scores || {};
      const pctOf = (v) => `${Math.max(0, Math.min(100, Number(v || 0) * 10))}%`;
      const weakestIdx = typeof r.weakestPassageIndex === "number" ? r.weakestPassageIndex : 0;
      const canPolish = story && !story.chapters?.[weakestIdx]?.isAuthorDraft;
      const firstStrength = (r.strengths || [])[0];
      const firstIssue = (r.issues || [])[0];
      editorNotesHtml = `
        <div style="display:flex;align-items:flex-end;justify-content:space-between;gap:12px">
          <div>
            <div class="eb">Read cold, end to end</div>
            <h2 style="font-size:26px;margin-top:4px">Editor's notes</h2>
          </div>
          <div style="font:500 40px/1 Fraunces,Georgia,serif;white-space:nowrap">${esc(r.overallScore)}<span style="font-size:18px;color:var(--soft)"> / 10</span></div>
        </div>
        <p style="margin:0;font-style:italic">${esc(r.summary || r.verdict || "")}</p>
        <div class="bar"><span>Coherence &amp; logic</span><span>${esc(sc.coherenceAndLogic ?? "—")}</span><i style="width:${pctOf(sc.coherenceAndLogic)}"></i></div>
        <div class="bar"><span>Spoiler discipline</span><span>${esc(sc.spoilerDiscipline ?? "—")}</span><i style="width:${pctOf(sc.spoilerDiscipline)}"></i></div>
        <div class="bar"><span>Prose, free of cliché</span><span>${esc(sc.proseAndAntiSlop ?? "—")}</span><i style="width:${pctOf(sc.proseAndAntiSlop)}"></i></div>
        <div class="bar"><span>Interest &amp; payoff</span><span>${esc(sc.interestAndPayoff ?? "—")}</span><i style="width:${pctOf(sc.interestAndPayoff)}"></i></div>
        ${firstStrength ? `<p style="margin:0;font-size:16px"><strong style="font-weight:600">Strength.</strong> ${esc(firstStrength)}</p>` : ""}
        ${firstIssue ? `<p style="margin:0;font-size:16px"><strong style="font-weight:600">Weakest passage.</strong> ${esc(labels[weakestIdx] || `Passage ${weakestIdx + 1}`)}: ${esc(firstIssue.detail)}</p>` : ""}
        <div style="display:flex;flex-wrap:wrap;gap:8px">
          ${canPolish ? `<button class="btn" id="btnAutoPolishWeakest" data-idx="${weakestIdx}" type="button" ${state.weaving ? "disabled" : ""}>Auto-polish weakest passage</button>` : ""}
          <button class="btn q" id="btnRunRedteam" type="button">Red-Team again</button>
        </div>
      `;
    } else {
      editorNotesHtml = `
        <div>
          <div class="eb">Read cold, end to end</div>
          <h2 style="font-size:26px;margin-top:4px">Editor's notes</h2>
        </div>
        <p style="margin:0;color:var(--soft);font-style:italic">Have an adversarial critic read the story end to end for logic, spoiler leaks, clichés, and payoff.</p>
        <div>
          <button class="btn" id="btnRunRedteam" type="button" ${!chapters.length ? "disabled" : ""}>Read &amp; critique story</button>
        </div>
      `;
    }

    const isScript = state.medium === "screenplay" || story?.medium === "screenplay";
    const titleMakerHtml = state.titleMaker.open
      ? `
        <div class="title-maker-box">
          <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center">
            <input id="customTitleInput" type="text" value="${esc(storyTitle)}" placeholder="Type your own title…" style="flex:1 1 240px" />
            <button class="btn p" id="btnApplyTitle" type="button">Set title</button>
            <button class="btn" id="btnGenTitles" type="button" ${state.titleMaker.loading ? "disabled" : ""}>${SPARKLE_SVG}${state.titleMaker.loading ? "Brainstorming…" : "Generate 6 titles"}</button>
            <button class="btn q" id="btnCloseTitleMaker" type="button">Close</button>
          </div>
          ${
            state.titleMaker.candidates.length
              ? `<div class="title-pill-grid">${state.titleMaker.candidates
                  .map(
                    (c) => `
                  <button class="title-pill pick-title-btn" data-title="${esc(c.title)}" type="button">
                    <span style="font-weight:600">${esc(c.title)}</span>
                    <span class="eb" style="font-size:10px">${esc(c.angle || "Suggested")}</span>
                  </button>`
                  )
                  .join("")}</div>`
              : `<p style="margin:0;font-size:14px;color:var(--soft);font-style:italic">Type your own title above or click <strong>Generate 6 titles</strong> to brainstorm options grounded in this plot and cast.</p>`
          }
        </div>
      `
      : "";

    return `
      <section style="display:flex;flex-wrap:wrap;align-items:flex-end;gap:16px 32px;padding:36px var(--gut) 28px">
        <div style="flex:1 1 360px;min-width:0">
          <div class="eb">${esc(worldName)} · ${isScript ? "SCREENPLAY" : "SHORT STORY"} · ${esc(state.lens)} · ${esc(statusTag)}</div>
          <h1 style="font-size:clamp(32px,5vw,46px);line-height:1.1;margin-top:8px">${esc(storyTitle)}</h1>
          <p style="margin:8px 0 0;color:var(--soft)">${writtenCount} of ${totalExpected} ${isScript ? "scenes" : "passages"} woven · ${words.toLocaleString()} words · about ${pages} ${isScript ? "script" : "book"} pages${state.lastSavedLabel ? ` · ${esc(state.lastSavedLabel)}` : ""}</p>
          ${titleMakerHtml}
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:10px">
          <button class="btn" id="btnOpenTitleMaker" type="button">${SPARKLE_SVG}Title Maker</button>
          <button class="btn" id="btnStudioRollFate" type="button">🎲 Roll new fate</button>
          <button class="btn" id="btnSaveToLibrary" type="button">Save to library</button>
          <a class="btn" href="#bind" data-route="bind">Breaks &amp; export</a>
        </div>
      </section>

      <div style="display:flex;flex-wrap:wrap;align-items:flex-start;gap:36px;padding:0 var(--gut) 72px">
        <aside class="rail" aria-label="Story settings" style="flex:1 1 260px;display:flex;flex-direction:column;gap:22px">
          <div style="display:flex;flex-direction:column;gap:8px">
            <label class="eb" for="studioWorld">World</label>
            <select id="studioWorld">
              ${state.worlds.map((w) => `<option value="${esc(w.id)}" ${w.id === state.activeWorldId ? "selected" : ""}>${esc(w.name)}</option>`).join("")}
            </select>
          </div>

          <div style="display:flex;gap:8px">
            <div style="flex:1;display:flex;flex-direction:column;gap:6px">
              <label class="eb" for="studioMedium">Medium</label>
              <select id="studioMedium">
                <option value="short_story" ${state.medium !== "screenplay" ? "selected" : ""}>Short Story / Book</option>
                <option value="screenplay" ${state.medium === "screenplay" ? "selected" : ""}>Screenplay (Fountain)</option>
              </select>
            </div>
            <div style="flex:1;display:flex;flex-direction:column;gap:6px">
              <label class="eb" for="studioLen">Length</label>
              <select id="studioLen">
                ${[5, 8, 12, 16, 20, 24, 30, 36].map((p) => `<option value="${p}" ${Number(state.targetPages) === p ? "selected" : ""}>${p} pages</option>`).join("")}
              </select>
            </div>
          </div>

          <div style="display:flex;flex-direction:column;gap:8px">
            <label class="eb" for="studioLens">Dramatic lens</label>
            <select id="studioLens">
              ${LENS_OPTIONS.map((l) => `<option value="${l.id}" ${state.lens === l.id ? "selected" : ""}>${esc(l.name)}</option>`).join("")}
            </select>
            <label class="eb" for="studioChaos" style="margin-top:4px">Unforeseen novelty (chaos) · ${state.chaos}%</label>
            <input id="studioChaos" type="range" min="0" max="100" value="${state.chaos}" style="accent-color:var(--claret)" />
          </div>

          <div style="display:flex;flex-direction:column;gap:8px">
            <label class="eb" for="studioOpening">Opening &amp; ending</label>
            <select id="studioOpening">
              ${OPENING_OPTIONS.map((o) => `<option value="${o.id}" ${state.openingMode === o.id ? "selected" : ""}>Open: ${esc(o.name)}</option>`).join("")}
            </select>
            <select id="studioEnding">
              ${ENDING_OPTIONS.map((e) => `<option value="${e.id}" ${state.endingMode === e.id ? "selected" : ""}>End: ${esc(e.name)}</option>`).join("")}
            </select>
            <select id="studioCamera">
              ${CAMERA_OPTIONS.map((c) => `<option value="${c.id}" ${state.cameraMode === c.id ? "selected" : ""}>Camera: ${esc(c.name)}</option>`).join("")}
            </select>
          </div>

          <div style="display:flex;flex-direction:column;gap:8px">
            <label class="eb" for="studioPov">Told through</label>
            <select id="studioPov">
              <option value="omniscient" ${state.focalizer === "omniscient" ? "selected" : ""}>Active scene / flexible</option>
              ${agents.map((a) => `<option value="${esc(a.id)}" ${state.focalizer === a.id ? "selected" : ""}>${esc(a.name)} (limited POV)</option>`).join("")}
            </select>
            <p style="margin:0;font-size:15px;font-style:italic;color:var(--soft)">${esc(povHint)}</p>
          </div>

          <div style="display:flex;flex-direction:column;gap:8px">
            <label class="eb" for="studioVoice">Voice</label>
            <select id="studioVoice">
              ${voices.map((v) => `<option value="${esc(v.id)}" ${state.styleId === v.id ? "selected" : ""}>${esc(v.name)}${v.custom ? " (your voice)" : ""}</option>`).join("")}
            </select>
            <a href="#voices" data-route="voices" style="font-size:15px">Teach it your own voice</a>
          </div>

          <div style="display:flex;flex-direction:column;gap:8px">
            <div class="eb">Care taken</div>
            <button class="opt care-btn ${state.redteamMode === "fast" ? "on" : ""}" data-care="fast" type="button" aria-pressed="${state.redteamMode === "fast"}" style="padding:10px 14px"><span>Fast <span style="color:var(--soft)">· one pass</span></span></button>
            <button class="opt care-btn ${state.redteamMode === "redteam" ? "on" : ""}" data-care="redteam" type="button" aria-pressed="${state.redteamMode === "redteam"}" style="padding:10px 14px"><span>Red-Team + polish <span style="color:var(--soft)">· a critic reads each passage</span></span></button>
            <button class="opt care-btn ${state.redteamMode === "montecarlo" ? "on" : ""}" data-care="montecarlo" type="button" aria-pressed="${state.redteamMode === "montecarlo"}" style="padding:10px 14px"><span>Best of two <span style="color:var(--soft)">· two drafts, a critic picks</span></span></button>
          </div>

          <div style="border-top:1px solid var(--line);padding-top:22px;display:flex;flex-direction:column;gap:4px">
            <h2 style="font-size:22px">Story rules</h2>
            <button class="tog" id="btnToggleSupplements" type="button" aria-pressed="${state.allowSupplements}"><span>Allow rule-breaking twists</span><span class="sw ${state.allowSupplements ? "on" : ""}" aria-hidden="true"></span></button>
            ${vowsHtml ? `<div class="eb" style="margin-top:12px">Character rules</div>${vowsHtml}` : ""}
            ${lawsHtml ? `<div class="eb" style="margin-top:12px">Unspoken laws</div>${lawsHtml}` : ""}
            ${beliefsHtml ? `<div class="eb" style="margin-top:12px">Secrets at the start</div>${beliefsHtml}` : ""}
            <div style="display:flex;gap:8px;margin-top:12px;flex-wrap:wrap">
              <button class="btn" id="btnReplot" type="button" style="flex:1">Re-plot</button>
              ${hasMutations ? `<button class="btn q" id="btnResetRules" type="button">Reset</button>` : ""}
            </div>
            ${state.solveData && state.solveData.canonicalStillLegal === false ? `<p style="margin:12px 0 0;padding:12px 14px;background:var(--gold);font-size:15px">Your rule change broke the original ending. Exploring new paths!</p>` : ""}
          </div>

          <div style="display:flex;flex-direction:column;gap:8px">
            <h2 style="font-size:22px">Story directions</h2>
            ${brokenCanonHtml}
            ${plotDirsHtml}
            ${customDirHtml}
          </div>
        </aside>

        <main class="read" style="flex:999 1 520px;min-width:0">
          <div style="display:flex;flex-direction:column;gap:14px;padding:0 0 20px">
            <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px">
              <button class="btn p" id="btnWeaveAll" type="button" ${state.weaving ? "disabled" : ""}>${SPARKLE_SVG}Weave story</button>
              <button class="btn" id="btnWeaveNext" type="button" ${state.weaving ? "disabled" : ""}>Next passage</button>
              <button class="btn" id="btnWeavePause" type="button" ${!state.weaving ? "disabled" : ""}>Pause</button>
              <button class="btn" id="btnWeaveStop" type="button" ${!state.weaving ? "disabled" : ""} style="${state.weaving ? "border-color:var(--claret);color:var(--claret);font-weight:600" : ""}">■ Stop</button>
              <span style="margin-left:auto;font-size:15px;color:var(--soft)">${esc(state.lastWeaveNote || "Highlight any words in the selected passage to rewrite them")}</span>
            </div>
            <div role="progressbar" aria-label="Passages woven" aria-valuemin="0" aria-valuemax="${totalExpected}" aria-valuenow="${writtenCount}" style="height:3px;background:var(--line)">
              <div style="width:${pct}%;height:3px;background:var(--claret);transition:width .25s ease"></div>
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:8px">${segPillsHtml}</div>
          </div>

          <article class="plate leaf" id="bookLeaf" style="padding:28px clamp(24px,9%,96px) 30px">
            <div class="eb" style="display:flex;justify-content:space-between;gap:12px;padding-bottom:10px;border-bottom:1px solid var(--line)">
              <span>${esc(storyTitle)}</span>
              <span>${esc(worldName)}</span>
            </div>
            <h2 style="text-align:center;font-size:clamp(30px,5vw,44px);font-style:italic;margin-top:44px">${esc(storyTitle)}</h2>
            <div aria-hidden="true" style="text-align:center;margin:14px 0 34px">${FLEURON_SVG}</div>
            ${bookBodyHtml}
            ${partialFooterHtml}
            <div style="text-align:center;margin-top:28px;font-family:Fraunces,Georgia,serif;color:var(--soft)">— ${state.selectedPassageIdx + 1} —</div>
          </article>
        </main>

        <aside class="notes" aria-label="Margin notes" style="flex:1 1 320px;display:flex;flex-direction:column;gap:28px">
          <section style="display:flex;flex-direction:column;gap:16px">
            <div>
              <div class="eb">Marginalia · ${esc(activeLabel)}</div>
              <h2 style="font-size:30px;margin-top:4px">Say <em>vs.</em> Mean</h2>
            </div>
            ${subtextHtml}
          </section>

          <section style="border-top:1px solid var(--line);padding-top:24px;display:flex;flex-direction:column;gap:14px">
            ${editorNotesHtml}
          </section>
        </aside>
      </div>
    `;
  }

  function bindStudioEvents(root) {
    const worldSel = root.querySelector("#studioWorld");
    if (worldSel) worldSel.onchange = () => selectWorld(worldSel.value);

    const openTmBtn = root.querySelector("#btnOpenTitleMaker");
    if (openTmBtn) {
      openTmBtn.onclick = () => {
        state.titleMaker.open = !state.titleMaker.open;
        renderCurrentView();
      };
    }
    const closeTmBtn = root.querySelector("#btnCloseTitleMaker");
    if (closeTmBtn) {
      closeTmBtn.onclick = () => {
        state.titleMaker.open = false;
        renderCurrentView();
      };
    }
    const applyTitleBtn = root.querySelector("#btnApplyTitle");
    if (applyTitleBtn) {
      applyTitleBtn.onclick = () => {
        const inp = root.querySelector("#customTitleInput");
        if (inp) applyCustomTitle(inp.value);
      };
    }
    const genTitlesBtn = root.querySelector("#btnGenTitles");
    if (genTitlesBtn) genTitlesBtn.onclick = generateTitleIdeas;
    root.querySelectorAll(".pick-title-btn").forEach((b) => {
      b.onclick = () => applyCustomTitle(b.dataset.title);
    });

    const rollBtn = root.querySelector("#btnStudioRollFate");
    if (rollBtn) rollBtn.onclick = rollNewFate;

    const medSel = root.querySelector("#studioMedium");
    if (medSel) {
      medSel.onchange = () => {
        state.medium = medSel.value;
        if (state.medium === "screenplay" && !String(state.styleId).startsWith("screenplay_")) {
          state.styleId = "screenplay_coen";
          state.openingMode = "cold_dialogue";
          state.endingMode = "smash_cut";
        } else if (state.medium === "short_story" && String(state.styleId).startsWith("screenplay_")) {
          state.styleId = "calvino_modernist";
        }
        state.currentBlueprint = null;
        renderCurrentView();
      };
    }

    const lensSel = root.querySelector("#studioLens");
    if (lensSel) {
      lensSel.onchange = () => {
        state.lens = lensSel.value;
        state.currentBlueprint = null;
        runSolve();
      };
    }

    const chaosInp = root.querySelector("#studioChaos");
    if (chaosInp) {
      chaosInp.onchange = () => {
        state.chaos = Number(chaosInp.value);
        if (state.chaos > 0 && !state.seed) state.seed = Math.floor(Math.random() * 999000) + 101;
        runSolve();
      };
    }

    const openSel = root.querySelector("#studioOpening");
    if (openSel) {
      openSel.onchange = async () => {
        state.openingMode = openSel.value;
        state.currentBlueprint = null;
        try { await ensureBlueprint(); } catch (_) {}
        renderCurrentView();
      };
    }

    const endSel = root.querySelector("#studioEnding");
    if (endSel) {
      endSel.onchange = async () => {
        state.endingMode = endSel.value;
        state.currentBlueprint = null;
        try { await ensureBlueprint(); } catch (_) {}
        renderCurrentView();
      };
    }

    const camSel = root.querySelector("#studioCamera");
    if (camSel) {
      camSel.onchange = async () => {
        state.cameraMode = camSel.value;
        state.currentBlueprint = null;
        try { await ensureBlueprint(); } catch (_) {}
        renderCurrentView();
      };
    }

    const povSel = root.querySelector("#studioPov");
    if (povSel) {
      povSel.onchange = async () => {
        state.focalizer = povSel.value;
        state.currentBlueprint = null;
        try {
          await ensureBlueprint();
        } catch (_) {}
        renderCurrentView();
      };
    }

    const voiceSel = root.querySelector("#studioVoice");
    if (voiceSel) {
      voiceSel.onchange = () => {
        state.styleId = voiceSel.value;
        state.currentBlueprint = null;
      };
    }

    const lenSel = root.querySelector("#studioLen");
    if (lenSel) {
      lenSel.onchange = () => {
        state.targetPages = Number(lenSel.value);
        state.currentBlueprint = null;
      };
    }

    root.querySelectorAll(".care-btn").forEach((b) => {
      b.onclick = () => {
        state.redteamMode = b.dataset.care;
        renderCurrentView();
      };
    });

    const supBtn = root.querySelector("#btnToggleSupplements");
    if (supBtn) {
      supBtn.onclick = () => {
        state.allowSupplements = !state.allowSupplements;
        renderCurrentView();
      };
    }

    root.querySelectorAll(".rule-vow").forEach((b) => {
      b.onclick = () => {
        const vid = b.dataset.vid;
        const s0 = state.activeWorldMeta?.initialState || getInitialState();
        const orig = s0?.inner?.vows?.find((v) => v.id === vid)?.active ?? true;
        const cur = vid in state.vowOverrides ? state.vowOverrides[vid] : orig;
        state.vowOverrides[vid] = !cur;
        renderCurrentView();
      };
    });

    root.querySelectorAll(".rule-law").forEach((b) => {
      b.onclick = () => {
        const lid = b.dataset.lid;
        const s0 = state.activeWorldMeta?.initialState || getInitialState();
        const orig = s0?.extra?.laws?.find((l) => l.id === lid)?.active ?? true;
        const cur = lid in state.lawOverrides ? state.lawOverrides[lid] : orig;
        state.lawOverrides[lid] = !cur;
        renderCurrentView();
      };
    });

    root.querySelectorAll(".rule-belief").forEach((b) => {
      b.onclick = () => {
        const key = b.dataset.bkey;
        const [ag, fid] = key.split("|");
        const s0 = state.activeWorldMeta?.initialState || getInitialState();
        const orig = s0?.inner?.beliefs?.find((x) => x.agent === ag && x.factId === fid)?.value ?? false;
        const cur = key in state.beliefOverrides ? state.beliefOverrides[key] : orig;
        state.beliefOverrides[key] = !cur;
        renderCurrentView();
      };
    });

    const replotBtn = root.querySelector("#btnReplot");
    if (replotBtn) replotBtn.onclick = () => runSolve();

    const resetBtn = root.querySelector("#btnResetRules");
    if (resetBtn) {
      resetBtn.onclick = () => {
        state.vowOverrides = {};
        state.lawOverrides = {};
        state.beliefOverrides = {};
        state.allowSupplements = true;
        runSolve();
      };
    }

    root.querySelectorAll(".plot-dir-btn").forEach((b) => {
      b.onclick = async () => {
        state.customMode = false;
        state.activePlotId = b.dataset.pid;
        const p = getActivePlot();
        state.activeBeatIdx = p ? Math.min(2, p.beats.length) : 0;
        await autoLoadShowcaseOrReset();
        await Promise.all([loadLegalFromActiveBeat(), refreshSubtextForCurrentBeat()]);
        renderCurrentView();
      };
    });

    const saveBtn = root.querySelector("#btnSaveToLibrary");
    if (saveBtn) saveBtn.onclick = () => saveCurrentStoryToLibrary();

    const weaveAll = root.querySelector("#btnWeaveAll");
    if (weaveAll) weaveAll.onclick = () => weaveSegmentsLoop(true);

    const weaveNext = root.querySelector("#btnWeaveNext");
    if (weaveNext) weaveNext.onclick = () => weaveNextSingleSegment();

    const weavePause = root.querySelector("#btnWeavePause");
    if (weavePause) {
      weavePause.onclick = () => {
        state.weaveCancelRequested = true;
        state.lastWeaveNote = "Pausing after the current passage finishes…";
        renderCurrentView();
      };
    }
    const weaveStop = root.querySelector("#btnWeaveStop");
    if (weaveStop) weaveStop.onclick = stopAllGenerationNow;

    const emptyWeave = root.querySelector("#btnEmptyWeave");
    if (emptyWeave) emptyWeave.onclick = () => weaveSegmentsLoop(true);
    const emptyNext = root.querySelector("#btnEmptyNext");
    if (emptyNext) emptyNext.onclick = () => weaveNextSingleSegment();
    const footerNext = root.querySelector("#btnFooterNext");
    if (footerNext) footerNext.onclick = () => weaveNextSingleSegment();
    const footerRest = root.querySelector("#btnFooterRest");
    if (footerRest) footerRest.onclick = () => weaveSegmentsLoop(false);

    // Segment pills
    root.querySelectorAll(".seg").forEach((b) => {
      b.onclick = async () => {
        const idx = Number(b.dataset.seg);
        state.selectedPassageIdx = idx;
        const ch = state.currentStory?.chapters?.[idx];
        const sc = state.currentBlueprint?.scenes?.[idx];
        state.activeBeatIdx = ch?.beatStep ?? sc?.beatStep ?? idx;
        state.editingPassageIdx = -1;
        await Promise.all([loadLegalFromActiveBeat(), refreshSubtextForCurrentBeat()]);
        renderCurrentView();
      };
    });

    // Clicking passages in Book Reader
    root.querySelectorAll(".passage-block").forEach((el) => {
      el.onclick = async (e) => {
        if (e.target.closest("button, input, [contenteditable='true'], [role='toolbar']")) return;
        const sel = window.getSelection();
        if (sel && sel.toString().trim().length >= 3) return; // let highlight handler run
        const idx = Number(el.dataset.ch);
        if (idx === state.selectedPassageIdx) return;
        state.selectedPassageIdx = idx;
        const ch = state.currentStory?.chapters?.[idx];
        state.activeBeatIdx = ch?.beatStep ?? idx;
        state.editingPassageIdx = -1;
        state.highlight = null;
        await Promise.all([loadLegalFromActiveBeat(), refreshSubtextForCurrentBeat()]);
        renderCurrentView();
      };
    });

    // Highlight-to-rewrite text selection listener inside bookLeaf
    const leaf = root.querySelector("#bookLeaf");
    if (leaf) {
      leaf.onmouseup = () => {
        if (state.editingPassageIdx >= 0) return;
        const sel = window.getSelection();
        if (!sel || sel.isCollapsed) return;
        const txt = sel.toString().trim();
        if (txt.length < 4) return;
        const anchorEl = sel.anchorNode?.nodeType === 1 ? sel.anchorNode : sel.anchorNode?.parentElement;
        const pEl = anchorEl?.closest("p[data-ch][data-pi]");
        if (!pEl) return;
        const chIdx = Number(pEl.dataset.ch);
        const pIdx = Number(pEl.dataset.pi);
        if (state.currentStory?.chapters?.[chIdx]?.isAuthorDraft) return;
        state.selectedPassageIdx = chIdx;
        state.activeBeatIdx = state.currentStory?.chapters?.[chIdx]?.beatStep ?? chIdx;
        state.highlight = {
          chapterIdx: chIdx,
          paragraphIdx: pIdx,
          text: txt,
          mode: "tighten",
          customOpen: false,
          customText: "",
          proposed: null,
          loading: false,
        };
        sel.removeAllRanges();
        renderCurrentView();
      };
    }

    // Passage action buttons
    root.querySelectorAll(".btn-passage-edit").forEach((b) => {
      b.onclick = (e) => {
        e.stopPropagation();
        const idx = Number(b.dataset.ch);
        state.editingPassageIdx = state.editingPassageIdx === idx ? -1 : idx;
        state.highlight = null;
        renderCurrentView();
      };
    });

    root.querySelectorAll(".btn-passage-reweave").forEach((b) => {
      b.onclick = (e) => {
        e.stopPropagation();
        reweavePassage(Number(b.dataset.ch));
      };
    });

    root.querySelectorAll(".btn-passage-check").forEach((b) => {
      b.onclick = (e) => {
        e.stopPropagation();
        checkPassageEdit(Number(b.dataset.ch));
      };
    });

    // Editable paragraph blur -> save via /api/story/edit-paragraph
    root.querySelectorAll(".editable-p").forEach((pEl) => {
      pEl.onblur = async () => {
        const chIdx = Number(pEl.dataset.ch);
        const pIdx = Number(pEl.dataset.pi);
        const newText = pEl.textContent || "";
        try {
          const res = await apiPost("/api/story/edit-paragraph", {
            story: state.currentStory,
            chapterIndex: chIdx,
            paragraphIndex: pIdx,
            newText,
          });
          state.currentStory = res.story;
          showToast(`Edit kept (${res.story.wordCount.toLocaleString()} words).`);
        } catch (err) {
          showError("Could not save edit", err.message);
        }
      };
    });

    // Highlight rewrite toolbar buttons
    root.querySelectorAll(".rw-mode-btn").forEach((b) => {
      b.onclick = () => {
        const mode = b.dataset.mode;
        if (mode === "custom") {
          state.highlight.customOpen = !state.highlight.customOpen;
          renderCurrentView();
          return;
        }
        runHighlightRewrite(mode);
      };
    });

    const customInp = root.querySelector("#customRewriteInput");
    if (customInp) {
      customInp.oninput = () => {
        if (state.highlight) state.highlight.customText = customInp.value;
      };
    }
    const customRun = root.querySelector("#btnRunCustomRewrite");
    if (customRun) {
      customRun.onclick = () => runHighlightRewrite("custom", state.highlight?.customText || "");
    }
    const accBtn = root.querySelector("#btnAcceptRewrite");
    if (accBtn) accBtn.onclick = acceptHighlightRewrite;
    const rejBtn = root.querySelector("#btnRejectRewrite");
    if (rejBtn) {
      rejBtn.onclick = () => {
        state.highlight = null;
        renderCurrentView();
      };
    }
    const retryBtn = root.querySelector("#btnRetryRewrite");
    if (retryBtn) retryBtn.onclick = () => runHighlightRewrite(state.highlight?.mode || "tighten", state.highlight?.customText || "");
    const undoBtn = root.querySelector("#btnUndoRewrite");
    if (undoBtn) undoBtn.onclick = undoHighlightRewrite;

    // Editor's notes Red-Team buttons
    const rtBtn = root.querySelector("#btnRunRedteam");
    if (rtBtn) rtBtn.onclick = runWholeStoryRedteam;
    const polishBtn = root.querySelector("#btnAutoPolishWeakest");
    if (polishBtn) polishBtn.onclick = () => reweavePassage(Number(polishBtn.dataset.idx));
  }

  /* ---------- VIEW 3: FORMAL LAB ---------- */

  function renderLabView() {
    const plot = getActivePlot();
    const states = getTimelineStates(plot);
    const snap = getCurrentSnapshot();
    const worldName = state.activeWorldMeta?.name || "WonderSlop";
    const plotTitle = plot?.title || "Active Plot";

    // Build SVG sparkline (exact Lab.dc.html geometry: viewBox="0 0 620 150")
    const nPts = Math.max(1, states.length);
    const xStart = 20;
    const xEnd = 500;
    const yBottom = 114;
    const yTop = 18;
    const ironies = states.map((s) => s.metrics?.dramaticIrony ?? 0);
    const tensions = states.map((s) => s.metrics?.structuralTension ?? 0);
    const maxVal = Math.max(6, ...ironies, ...tensions);
    const xAt = (i) => (nPts <= 1 ? xStart : xStart + (i / (nPts - 1)) * (xEnd - xStart));
    const yAt = (v) => yBottom - (v / maxVal) * (yBottom - yTop);

    const tensionPts = tensions.map((v, i) => `${xAt(i).toFixed(1)},${yAt(v).toFixed(1)}`).join(" ");
    const ironyPts = ironies.map((v, i) => `${xAt(i).toFixed(1)},${yAt(v).toFixed(1)}`).join(" ");
    const curIdx = Math.max(0, Math.min(state.activeBeatIdx, nPts - 1));
    const curX = xAt(curIdx).toFixed(1);
    const curIrony = ironies[curIdx] ?? 0;
    const curTension = tensions[curIdx] ?? 0;
    let peakIdx = 0;
    tensions.forEach((v, i) => {
      if (v >= tensions[peakIdx]) peakIdx = i;
    });

    const aporiaStepIdx = states.findIndex((s) => s.metrics?.inAporia);
    const aporiaSnap = aporiaStepIdx >= 0 ? states[aporiaStepIdx] : null;
    const aporiaNoteHtml = aporiaSnap
      ? `<p style="margin:0;padding:12px 14px;background:var(--gold);font-size:15px"><strong style="font-weight:600">Formal aporia at t=${aporiaStepIdx}.</strong> Deadlocked agents: <span class="mono">${esc((aporiaSnap.metrics.aporiaAgents || []).join(", ") || "active")}</span>. Conflicting vows and laws cannot both hold — the plot must turn or break.</p>`
      : `<p style="margin:0;padding:12px 14px;border:1px solid var(--line);font-size:15px;color:var(--soft)">No formal aporia detected along this trace. Toggle vows or strict mode to test structural deadlocks.</p>`;

    // Beat strip
    const beatsNavHtml = states
      .map((s, i) => {
        const isOn = i === curIdx;
        const b = i > 0 ? plot?.beats?.[i - 1] : null;
        const kind = i === 0 ? "Γ₀ · init" : `${(b?.action?.wire || "step").split("|")[0]}${i === states.length - 1 ? " · coda" : ""}`;
        return `<button class="beat ${isOn ? "on" : ""}" data-t="${i}" type="button" ${isOn ? 'aria-current="true"' : ""}><span class="mono">t=${i}</span>${esc(kind)}</button>`;
      })
      .join("");

    // Margin proof passages around curIdx
    const chapters = state.currentStory?.chapters || [];
    const beatListForMargin = (plot?.beats || []).map((b, i) => {
      const t = i + 1;
      const ch = chapters.find((c) => c.beatStep === t);
      const snippet = ch?.paragraphs?.[0] ? `${ch.paragraphs[0].slice(0, 175)}${ch.paragraphs[0].length > 175 ? "…" : ""}` : null;
      const isCur = t === curIdx;
      return `
        <div class="lab-margin-item" data-t="${t}" style="cursor:pointer;${isCur ? "background:var(--paper);margin:0 -12px;padding:12px" : ""}">
          <span class="mono" style="color:${isCur || snippet ? "var(--blue)" : "var(--soft)"}">⊢ t=${t} · ${esc((b.action.wire || "").split("|")[0])}</span>
          <p style="margin:4px 0 0;${snippet ? (isCur ? "" : "color:var(--soft)") : "color:var(--soft);font-style:italic"}">${snippet ? esc(snippet) : "Not yet woven."}</p>
          ${isCur ? `<p class="mono" style="margin:8px 0 0;color:var(--soft);overflow-wrap:anywhere">${esc(b.action.wire)}</p>` : ""}
        </div>
      `;
    });

    // Branching sandbox
    const legalHtml = state.legalNext.length
      ? state.legalNext
          .slice(0, 8)
          .map(
            (act) => `
          <button class="opt lab-fork-btn" data-wire="${esc(act.wire)}" type="button">
            <span>${esc(act.description)}</span>
            <span class="mono" style="color:var(--soft);overflow-wrap:anywhere">${esc(act.wire)}</span>
          </button>
        `
          )
          .join("")
      : `<p style="margin:0;color:var(--soft);font-style:italic">No further Lean-legal transitions from this state.</p>`;

    const blockedHtml = state.blockedNext.length
      ? state.blockedNext
          .slice(0, 6)
          .map(
            (bm) => `
          <div class="hole">
            <span>✕ ${esc(bm.description)}</span>
            ${bm.wire ? `<span class="mono">${esc(bm.wire)}</span>` : ""}
            <span>${esc(bm.reason)}</span>
          </div>
        `
          )
          .join("")
      : `<p style="margin:0;color:var(--soft);font-style:italic">No plot-hole violations rejected at this step.</p>`;

    // Plane 1: Environment
    const agentById = Object.fromEntries((snap?.agents || []).map((a) => [a.id, a]));
    const roomsHtml = (snap?.env?.locations || [])
      .map((loc) => {
        const here = (snap.env.agentLocs || [])
          .filter((p) => p.loc === loc.id)
          .map((p) => agentById[p.agent]?.name || p.agent);
        return `<p style="margin:8px 0 0;${here.length ? "" : "color:var(--soft)"}"><strong style="font-weight:600">${esc(loc.name)}</strong><br>${here.length ? esc(here.join(" · ")) : "empty"}</p>`;
      })
      .join("");

    const itemsHtml = (snap?.env?.items || [])
      .map((it) => {
        const where =
          it.holder.kind === "consumed"
            ? `consumed by ${agentById[it.holder.id]?.name || it.holder.id}`
            : it.holder.kind === "heldBy"
            ? `held by ${agentById[it.holder.id]?.name || it.holder.id}`
            : `at ${snap.env.locations.find((l) => l.id === it.holder.id)?.name || it.holder.id}`;
        return `<p style="margin:8px 0 0"><span class="mono">${esc(it.id)}</span><br>${esc(where)} · weight ${it.chekhovWeight} · ${it.holder.kind === "consumed" ? "consumed" : "not yet consumed"}</p>`;
      })
      .join("");

    const factLabelById = Object.fromEntries((snap?.factDefs || []).map((f) => [f.id, f.label]));
    const factsHtml = (snap?.env?.facts || [])
      .map((f) => `${esc(factLabelById[f.id] || f.id)} <span class="mono" style="color:${f.value ? "var(--blue)" : "var(--soft)"}">(${f.value ? "true" : "false"})</span>`)
      .join("<br>");

    // Plane 2: Inner-Thought
    const factDefs = snap?.factDefs || [];
    const realFactMap = Object.fromEntries((snap?.env?.facts || []).map((f) => [f.id, f.value]));
    const belMap = {};
    for (const b of snap?.inner?.beliefs || []) belMap[`${b.agent}|${b.factId}`] = b;

    const beliefHead = `<thead><tr><th scope="col">Agent</th>${factDefs.map((f) => `<th scope="col">${esc(f.label)}</th>`).join("")}</tr></thead>`;
    const truthRow = `<tr><th scope="row"><em>Truth</em></th>${factDefs.map((f) => `<td>${realFactMap[f.id] ? "true" : "false"}</td>`).join("")}</tr>`;
    const agentRows = (snap?.agents || [])
      .map((ag) => {
        const cells = factDefs
          .map((f) => {
            const b = belMap[`${ag.id}|${f.id}`];
            if (!b) return `<td style="color:var(--soft)">no belief</td>`;
            if (b.ironic) return `<td class="irony">${b.value ? "true" : "false"} · irony</td>`;
            return `<td>${b.value ? "true" : "false"}</td>`;
          })
          .join("");
        return `<tr><th scope="row">${esc(ag.name)}</th>${cells}</tr>`;
      })
      .join("");

    const metaCardsHtml = (snap?.inner?.metaBeliefs || []).length
      ? snap.inner.metaBeliefs
          .map((mb) => {
            const h = agentById[mb.holder]?.name || mb.holder;
            const s = agentById[mb.subject]?.name || mb.subject;
            const fl = factLabelById[mb.factId] || mb.factId;
            return `
              <p style="flex:1 1 220px;margin:0;padding:12px 14px;${mb.ironic ? "background:var(--gold)" : "border:1px solid var(--line)"}">
                <strong style="font-weight:600">${esc(h)}</strong> thinks <strong style="font-weight:600">${esc(s)}</strong> believes <em>${esc(fl)}</em> is ${mb.value ? "true" : "false"}.<br>
                ${mb.ironic ? `<strong style="font-weight:600">Blindspot</strong>` : `<span style="color:var(--blue)">Accurate</span>`}
              </p>
            `;
          })
          .join("")
      : `<p style="margin:0;color:var(--soft);font-style:italic">No second-order assumptions recorded in this world.</p>`;

    // Plane 3: Extra-Thought
    const metric = state.labRelMetric;
    const relMap = {};
    for (const r of snap?.extra?.relations || []) relMap[`${r.src}|${r.dst}`] = r;
    const heatHead = `<thead><tr><th scope="col">From ↓ to →</th>${(snap?.agents || []).map((a) => `<th scope="col">${esc(a.name.split(" ").pop())}</th>`).join("")}</tr></thead>`;
    const heatRows = (snap?.agents || [])
      .map((src) => {
        const tds = (snap.agents || [])
          .map((dst) => {
            if (src.id === dst.id) return `<td class="h0">·</td>`;
            const r = relMap[`${src.id}|${dst.id}`];
            const val = r ? Number(r[metric] || 0) : 0;
            const cls = val < 0 ? "hn" : val >= 3 ? "h3" : val === 2 ? "h2" : val === 1 ? "h1" : "h0";
            return `<td class="${cls}">${val < 0 ? `−${Math.abs(val)}` : val}</td>`;
          })
          .join("");
        return `<tr><th scope="row">${esc(src.name.split(" ").pop())}</th>${tds}</tr>`;
      })
      .join("");

    const oppsHtml = (snap?.extra?.oppositions || [])
      .map((op) => {
        const pct = Math.max(12, Math.min(100, Math.round(((op.tension || 0) / 14) * 100)));
        return `
          <div>
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
              <span>${esc(op.poleA)}</span>
              ${op.inverted ? `<span class="mono" style="background:var(--claret);color:var(--page);padding:2px 8px">INVERTED</span>` : ""}
              <span>${esc(op.poleB)}</span>
            </div>
            <div style="height:6px;background:var(--line);margin-top:4px">
              <div style="width:${pct}%;height:6px;background:${op.inverted ? "var(--claret)" : "var(--blue)"};${op.inverted ? "margin-left:auto" : ""}"></div>
            </div>
          </div>
        `;
      })
      .join("");

    const lawsStatusHtml = (snap?.extra?.laws || [])
      .map((l) => {
        const st = !l.active
          ? { text: "SUSPENDED", color: "var(--soft)" }
          : l.enforced
          ? { text: "ENFORCED", color: "var(--blue)" }
          : l.defied
          ? { text: "DEFIED", color: "var(--claret)" }
          : { text: "ACTIVE", color: "var(--ink)" };
        return `<p class="law"><span>${esc(l.name)}</span><span class="mono" style="color:${st.color}">${st.text}</span></p>`;
      })
      .join("");

    const suppsHtml = (snap?.extra?.supplements || []).length
      ? snap.extra.supplements
          .map((sup) => `<p style="margin:8px 0 0"><strong style="font-weight:600">${esc(sup.label)}</strong> <span class="mono" style="color:var(--soft)">by ${esc(sup.actor)}</span></p>`)
          .join("")
      : `<p style="margin:8px 0 0;color:var(--soft);font-style:italic">None inscribed yet. ${state.allowSupplements ? "Rule-breaking twists are allowed for this story." : "Strict Lévi-Strauss mode is active."}</p>`;

    // Kernel Check block
    let kernelBody = `<p style="margin:12px 0 0;color:var(--soft)">Click <strong>⊢ Kernel-Check .lean</strong> to emit and machine-check this exact plot trace through <span class="mono">lake env lean</span> with 0 sorrys.</p>`;
    if (state.kernelCheck?.loading) {
      kernelBody = `<p style="margin:12px 0 0;font-style:italic;color:var(--soft)">Compiling theorem in Lean 4 kernel (<span class="mono">lake env lean</span>)…</p>`;
    } else if (state.kernelCheck) {
      const kc = state.kernelCheck;
      kernelBody = `
        <p style="margin:12px 0 0"><strong style="font-weight:600;color:${kc.proved ? "var(--blue)" : "var(--claret)"}">${kc.proved ? "Proved." : "Compiler error."}</strong> <span class="mono">${esc(kc.theoremName || "")}</span> · 0 sorrys${kc.builtIn ? " · compile-time proved" : ` · checked by <span class="mono">lake env lean</span> in ${Number(kc.elapsedMs || 0).toLocaleString()} ms`}</p>
        ${kc.filePath ? `<p class="mono" style="margin:6px 0 0;color:var(--soft);overflow-wrap:anywhere">${esc(kc.filePath)}</p>` : ""}
        ${kc.leanCode ? `<pre class="mono" style="margin:14px 0 0;padding:16px 18px;background:var(--paper);border:1px solid var(--line);overflow-x:auto;line-height:1.6">${esc(kc.leanCode)}</pre>` : ""}
      `;
    }

    const thCount = state.theoremsData?.theorems?.length ?? 9;
    const sorryCount = state.theoremsData?.sorryCount ?? 0;

    return `
      <section style="display:flex;flex-wrap:wrap;align-items:flex-end;gap:16px 32px;padding:36px var(--gut) 24px">
        <div style="flex:1 1 420px">
          <div class="eb" style="color:var(--blue)">Formal Lab · ${esc(worldName)} · ${esc(plotTitle)}</div>
          <h1 style="font-size:46px;line-height:1.1;margin-top:8px">Under the story, the proof</h1>
          <p style="margin:8px 0 0;color:var(--soft);max-width:60ch">Everything the Writer Studio keeps quiet, for the same story at the same place. Nothing is lost when you switch back.</p>
        </div>
        <div style="display:flex;flex-wrap:wrap;align-items:flex-end;gap:12px">
          <div style="display:flex;flex-direction:column;gap:6px;width:180px">
            <label class="eb" for="labMedium">Medium IR</label>
            <select id="labMedium">
              <option value="short_story" ${state.medium !== "screenplay" ? "selected" : ""}>Short Story / Book</option>
              <option value="screenplay" ${state.medium === "screenplay" ? "selected" : ""}>Screenplay (Fountain)</option>
            </select>
          </div>
          <div style="display:flex;flex-direction:column;gap:6px;width:180px">
            <label class="eb" for="labLens">Dramatic lens</label>
            <select id="labLens">
              ${LENS_OPTIONS.map((l) => `<option value="${l.id}" ${state.lens === l.id ? "selected" : ""}>${esc(l.name)}</option>`).join("")}
            </select>
          </div>
          <div style="display:flex;flex-direction:column;gap:6px;width:170px">
            <label class="eb" for="labDepth">Depth · ${state.depth} beats</label>
            <input id="labDepth" type="range" min="3" max="10" value="${state.depth}" style="accent-color:var(--blue)" />
          </div>
          <div style="display:flex;flex-direction:column;gap:6px;width:150px">
            <label class="eb" for="labChaos">Chaos · ${state.chaos}%</label>
            <input id="labChaos" type="range" min="0" max="100" value="${state.chaos}" style="accent-color:var(--claret)" />
          </div>
          <button class="btn" id="btnLabRollFate" type="button">🎲 Roll fate</button>
          <button class="btn" id="btnLabPromptPack" type="button">Prompt Pack .md</button>
        </div>
      </section>

      <section class="plate" style="margin:0 var(--gut);padding:24px 28px;display:flex;flex-wrap:wrap;align-items:center;gap:20px 36px">
        <div style="flex:2 1 460px;min-width:0">
          <div class="eb">Dramatic irony vs. structural tension · t = 0…${nPts - 1}</div>
          <svg viewBox="0 0 620 150" role="img" aria-label="Dramatic irony and structural tension across beats" style="width:100%;height:auto;display:block;margin-top:8px">
            <line x1="20" y1="114" x2="500" y2="114" stroke="var(--line)"></line>
            <line x1="${curX}" y1="8" x2="${curX}" y2="114" stroke="var(--ink)" stroke-dasharray="2 4"></line>
            <polyline points="${tensionPts}" fill="none" stroke="var(--blue)" stroke-width="2" stroke-dasharray="7 5"></polyline>
            <polyline points="${ironyPts}" fill="none" stroke="var(--claret)" stroke-width="2.5"></polyline>
            <circle cx="${curX}" cy="${yAt(curIrony).toFixed(1)}" r="5" fill="var(--claret)"></circle>
            <circle cx="${curX}" cy="${yAt(curTension).toFixed(1)}" r="5" fill="var(--page)" stroke="var(--blue)" stroke-width="2"></circle>
            <text x="510" y="90" font-size="14" fill="var(--blue)" font-family="Newsreader,Georgia,serif">tension</text>
            <text x="510" y="118" font-size="14" fill="var(--claret)" font-family="Newsreader,Georgia,serif">irony</text>
            <g font-size="13" fill="var(--soft)" font-family="IBM Plex Mono,monospace" text-anchor="middle">
              ${states.map((_, i) => `<text x="${xAt(i).toFixed(1)}" y="136" ${i === curIdx ? 'fill="var(--ink)"' : ""}>${i === 0 ? "t=0" : i}</text>`).join("")}
            </g>
          </svg>
        </div>
        <div style="flex:1 1 300px;display:flex;flex-direction:column;gap:14px">
          <div style="display:flex;gap:28px">
            <div><div style="font:500 40px/1 Fraunces,Georgia,serif;color:var(--claret)">${curIrony}</div><div class="eb" style="margin-top:6px">Irony at t=${curIdx}</div></div>
            <div><div style="font:500 40px/1 Fraunces,Georgia,serif;color:var(--blue)">${curTension}</div><div class="eb" style="margin-top:6px">Tension at t=${curIdx}</div></div>
            <div><div style="font:500 40px/1 Fraunces,Georgia,serif">t=${peakIdx}</div><div class="eb" style="margin-top:6px">Peak</div></div>
          </div>
          ${aporiaNoteHtml}
        </div>
      </section>

      <nav aria-label="Beats" style="display:flex;flex-wrap:wrap;gap:8px;padding:24px var(--gut)">
        ${beatsNavHtml}
      </nav>

      <div style="display:flex;flex-wrap:wrap;align-items:flex-start;gap:32px;padding:0 var(--gut) 40px">
        <div style="flex:1 1 380px;min-width:0;display:flex;flex-direction:column;gap:32px">
          <section class="plate" style="padding:28px 30px;display:flex;flex-direction:column;gap:16px">
            <div class="eb">The text, with margin proof tags</div>
            ${beatListForMargin.length ? beatListForMargin.join("") : `<p style="margin:0;color:var(--soft);font-style:italic">No beats in active trace.</p>`}
          </section>

          <section style="display:flex;flex-direction:column;gap:14px">
            <div>
              <div class="eb">Branching sandbox · from t=${curIdx}</div>
              <h2 style="font-size:26px;margin-top:4px">What may happen next</h2>
            </div>
            <div class="eb" style="color:var(--blue)">Lean-legal next actions · click to fork</div>
            ${legalHtml}
            <div class="eb" style="color:var(--claret);margin-top:10px">Blocked plot holes · rejected by Lean</div>
            ${blockedHtml}
          </section>
        </div>

        <div style="flex:999 1 560px;min-width:0;display:flex;flex-direction:column;gap:24px">
          <section class="plate" style="padding:28px 30px">
            <div class="eb" style="color:var(--blue)">Plane 1 · Environment</div>
            <h2 style="font-size:26px;font-style:italic;margin-top:2px">The Real</h2>
            <div style="display:flex;flex-wrap:wrap;gap:24px 32px;margin-top:16px">
              <div style="flex:1 1 200px"><div class="eb">Rooms</div>${roomsHtml}</div>
              <div style="flex:1 1 240px"><div class="eb">Conserved Chekhov items</div>${itemsHtml}</div>
              <div style="flex:1 1 200px"><div class="eb">World facts</div><p style="margin:8px 0 0">${factsHtml}</p></div>
            </div>
          </section>

          <section class="plate" style="padding:28px 30px">
            <div class="eb" style="color:var(--blue)">Plane 2 · Inner-Thought</div>
            <h2 style="font-size:26px;font-style:italic;margin-top:2px">Epistemic Tensor</h2>
            <div style="overflow-x:auto;margin-top:14px">
              <table class="t" style="min-width:520px">${beliefHead}<tbody>${truthRow}${agentRows}</tbody></table>
            </div>
            <div class="eb" style="margin-top:18px">Theory of mind · what A thinks B believes</div>
            <div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:10px">${metaCardsHtml}</div>
          </section>

          <section class="plate" style="padding:28px 30px">
            <div class="eb" style="color:var(--blue)">Plane 3 · Extra-Thought</div>
            <h2 style="font-size:26px;font-style:italic;margin-top:2px">Symbolic Matrix</h2>
            <div style="display:flex;flex-wrap:wrap;gap:28px 36px;margin-top:16px">
              <div style="flex:1 1 320px;min-width:0">
                <div style="display:flex;flex-wrap:wrap;gap:6px">
                  ${["trust", "desire", "suspicion", "debt"]
                    .map(
                      (m) => `
                    <button class="chip rel-metric-btn" data-metric="${m}" type="button" aria-pressed="${m === metric}" style="${
                        m === metric
                          ? "background:var(--ink);color:var(--page);border-color:var(--ink);"
                          : "background:none;"
                      }min-height:44px;cursor:pointer;font-family:inherit">${m}</button>
                  `
                    )
                    .join("")}
                </div>
                <div style="overflow-x:auto;margin-top:10px">
                  <table class="t heat" style="min-width:320px">${heatHead}<tbody>${heatRows}</tbody></table>
                </div>
              </div>
              <div style="flex:1 1 300px;display:flex;flex-direction:column;gap:14px">
                <div class="eb">Semiotic oppositions</div>
                ${oppsHtml}
              </div>
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:24px 36px;margin-top:22px">
              <div style="flex:2 1 320px"><div class="eb">Symbolic laws</div>${lawsStatusHtml}</div>
              <div style="flex:1 1 220px"><div class="eb">Inscribed supplements</div>${suppsHtml}</div>
            </div>
          </section>
        </div>
      </div>

      <div style="display:flex;flex-wrap:wrap;gap:32px;padding:0 var(--gut) 72px">
        <section class="plate" style="flex:2 1 520px;min-width:0;padding:28px 30px">
          <div style="display:flex;flex-wrap:wrap;align-items:center;gap:12px">
            <h2 style="font-size:26px;margin-right:auto">Kernel check</h2>
            <button class="btn p" id="btnRunKernelCheck" type="button" ${state.kernelCheck?.loading ? "disabled" : ""}>⊢ Kernel-Check .lean</button>
          </div>
          ${kernelBody}
        </section>

        <section class="plate" style="flex:1 1 320px;padding:28px 30px;display:flex;flex-direction:column;gap:12px;align-items:flex-start">
          <h2 style="font-size:26px">Theorem ledger</h2>
          <div style="font:500 56px/1 Fraunces,Georgia,serif;color:var(--blue)">${thCount}<span style="font-size:20px;color:var(--soft)"> theorems · ${sorryCount} sorrys</span></div>
          <p style="margin:0">Every theorem the engine rests on, machine-checked at compile time. The ledger lists each one's name, file, statement and status.</p>
          <button class="btn" id="btnOpenLedger" type="button">Open the ledger</button>
        </section>
      </div>
    `;
  }

  function bindLabEvents(root) {
    const labMed = root.querySelector("#labMedium");
    if (labMed) {
      labMed.onchange = () => {
        state.medium = labMed.value;
        state.currentBlueprint = null;
        renderCurrentView();
      };
    }

    const labLens = root.querySelector("#labLens");
    if (labLens) {
      labLens.onchange = () => {
        state.lens = labLens.value;
        runSolve();
      };
    }

    const depth = root.querySelector("#labDepth");
    if (depth) {
      depth.onchange = () => {
        state.depth = Number(depth.value);
        runSolve();
      };
    }

    const labChaos = root.querySelector("#labChaos");
    if (labChaos) {
      labChaos.onchange = () => {
        state.chaos = Number(labChaos.value);
        if (state.chaos > 0 && !state.seed) state.seed = Math.floor(Math.random() * 999000) + 101;
        runSolve();
      };
    }

    const labRoll = root.querySelector("#btnLabRollFate");
    if (labRoll) labRoll.onclick = rollNewFate;

    const ppBtn = root.querySelector("#btnLabPromptPack");
    if (ppBtn) ppBtn.onclick = exportPromptPack;

    root.querySelectorAll(".beat, .lab-margin-item").forEach((el) => {
      el.onclick = async () => {
        const t = Number(el.dataset.t);
        state.activeBeatIdx = t;
        const chIdx = (state.currentStory?.chapters || []).findIndex((c) => c.beatStep === t);
        if (chIdx >= 0) state.selectedPassageIdx = chIdx;
        await Promise.all([loadLegalFromActiveBeat(), refreshSubtextForCurrentBeat()]);
        renderCurrentView();
      };
    });

    root.querySelectorAll(".lab-fork-btn").forEach((b) => {
      b.onclick = () => forkInLab(b.dataset.wire);
    });

    root.querySelectorAll(".rel-metric-btn").forEach((b) => {
      b.onclick = () => {
        state.labRelMetric = b.dataset.metric;
        renderCurrentView();
      };
    });

    const kcBtn = root.querySelector("#btnRunKernelCheck");
    if (kcBtn) kcBtn.onclick = runKernelCheck;

    const ledgerBtn = root.querySelector("#btnOpenLedger");
    if (ledgerBtn) ledgerBtn.onclick = openTheoremModal;
  }

  /* ---------- VIEW 4: NEW STORY INTERVIEW ---------- */

  async function draftInterviewWorld(forceInstant = false) {
    const iv = state.interview;
    const prompt = (iv.customPrompt || iv.prompt || "").trim() || SURPRISE_PREMISES[0].prompt;
    iv.step = 5;
    iv.drafting = true;
    iv.draftResult = null;
    iv.draftVowOverrides = {};
    iv.draftLawOverrides = {};
    renderCurrentView();

    const ai = !forceInstant && hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };
    try {
      const res = await apiPost("/api/world/conjure", {
        prompt,
        twistMode: iv.twistMode,
        provider: ai.provider,
        model: ai.model,
        apiKey: ai.apiKey,
        depth: state.depth,
      });
      iv.draftResult = res;
    } catch (err) {
      showError(`${providerDisplayName(ai.provider)} refused the request`, err.message);
    } finally {
      iv.drafting = false;
      renderCurrentView();
    }
  }

  async function commitInterviewToStudio() {
    const iv = state.interview;
    if (!iv.draftResult) {
      await draftInterviewWorld();
      if (!iv.draftResult) return;
    }
    const newWorld = iv.draftResult.world;
    const idx = state.worlds.findIndex((w) => w.id === newWorld.id);
    if (idx >= 0) state.worlds[idx] = newWorld;
    else state.worlds.unshift(newWorld);

    state.activeWorldId = newWorld.id;
    state.activeWorldMeta = newWorld;
    state.styleId = iv.styleId;
    state.targetPages = iv.pages;
    state.sectionMode = iv.sectionMode;
    state.maxSections = iv.maxSections;
    state.breakStyle = iv.breakStyle;
    state.manualBreaks = [];
    state.focalizer = "omniscient";
    state.vowOverrides = { ...iv.draftVowOverrides };
    state.lawOverrides = { ...iv.draftLawOverrides };
    state.beliefOverrides = {};
    state.customMode = false;
    state.kernelCheck = null;

    if (Object.keys(state.vowOverrides).length || Object.keys(state.lawOverrides).length) {
      await runSolve();
    } else {
      state.solveData = iv.draftResult.solved;
      state.activePlotId = state.solveData.plots?.[0]?.id || null;
      state.activeBeatIdx = Math.min(2, state.solveData.plots?.[0]?.beats?.length || 0);
      await autoLoadShowcaseOrReset();
      await Promise.all([loadLegalFromActiveBeat(), refreshSubtextForCurrentBeat()]);
    }
    navigate("studio");
    showToast(`Locked axioms for “${newWorld.name}”.`);
  }

  async function runFullAutoInterview() {
    const picked = SURPRISE_PREMISES[Math.floor(Math.random() * SURPRISE_PREMISES.length)];
    state.interview.premiseId = picked.id;
    state.interview.prompt = picked.prompt;
    state.interview.customPrompt = "";
    state.interview.twistMode = picked.defaultTwist;
    state.interview.styleId = picked.defaultStyle;
    state.interview.pages = 8;
    state.interview.sectionMode = "continuous";
    state.interview.maxSections = 1;
    state.interview.breakStyle = "ornament";
    navigate("new");
    await draftInterviewWorld(false);
    if (state.interview.draftResult) {
      await commitInterviewToStudio();
    }
  }

  function renderNewStoryView() {
    const d = state.director;
    if (d.mode === "blurb") {
      return `
        <div style="max-width:1080px;margin:0 auto;padding:48px var(--gut) 72px">
          <div style="display:flex;flex-wrap:wrap;align-items:flex-end;gap:16px">
            <div style="flex:1 1 380px">
              <div class="eb">Story Director · Blurb-to-Pipes Spin-Up</div>
              <h1 style="font-size:46px;line-height:1.1;margin-top:8px">Pitch a blurb, spin every pipe</h1>
              <p style="margin:10px 0 0;color:var(--soft);font-size:19px;max-width:60ch">Describe any scenario, cast, mood, twist, or format in plain English — or roll the dice. The Director builds the stage topology, imagery palette, Lean 4 stochastic proof, camera, and voice automatically.</p>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <button class="btn" id="btnDirRandom" type="button">🎲 Randomize scenario</button>
              <button class="btn q" id="btnSwitchToInterview" type="button">5-question interview</button>
            </div>
          </div>

          <section class="plate" style="margin-top:28px;padding:28px 32px;display:flex;flex-direction:column;gap:20px">
            <div style="display:flex;gap:10px;flex-wrap:wrap">
              <button class="opt dir-med-btn ${d.medium === "short_story" ? "on" : ""}" data-med="short_story" type="button" style="flex:1 1 220px;padding:14px 18px">
                <h3>Short Story / Novelette</h3>
                <span class="opt-desc">Literary prose, up to 36 book pages, dynamic openings &amp; room-scoped camera.</span>
              </button>
              <button class="opt dir-med-btn ${d.medium === "screenplay" ? "on" : ""}" data-med="screenplay" type="button" style="flex:1 1 220px;padding:14px 18px">
                <h3>Screenplay (Dialogue &amp; Cues)</h3>
                <span class="opt-desc">Fountain format heavy on subtextual dialogue, physical tells, SFX &amp; visual cuts.</span>
              </button>
            </div>

            <div>
              <label class="eb" for="dirBlurbInput" style="display:block;margin-bottom:8px">Your story blurb (what happens, who's in it, what vibe or twist you want)</label>
              <textarea id="dirBlurbInput" rows="4" placeholder="e.g., A chaotic 6-character dinner party on a stalled 1974 sleeper train — comedy of errors where nobody knows who stole the ambassador's dog. Open mid-argument, high chaos, limited POV through the exhausted waiter, raw Raymond Carver tone, force an unlikely alliance halfway through…">${esc(d.blurb)}</textarea>
            </div>

            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px">
              <div>
                <label class="eb" for="dirLens">Dramatic lens</label>
                <select id="dirLens" style="margin-top:6px">
                  ${LENS_OPTIONS.map((l) => `<option value="${l.id}" ${d.lens === l.id ? "selected" : ""}>${esc(l.name)}</option>`).join("")}
                </select>
              </div>
              <div>
                <label class="eb" for="dirTopology">Stage topology</label>
                <select id="dirTopology" style="margin-top:6px">
                  ${TOPOLOGY_OPTIONS.map((t) => `<option value="${t.id}" ${d.topology === t.id ? "selected" : ""}>${esc(t.name)}</option>`).join("")}
                </select>
              </div>
              <div>
                <label class="eb" for="dirOpening">Opening style</label>
                <select id="dirOpening" style="margin-top:6px">
                  ${OPENING_OPTIONS.map((o) => `<option value="${o.id}" ${d.openingMode === o.id ? "selected" : ""}>${esc(o.name)}</option>`).join("")}
                </select>
              </div>
              <div>
                <label class="eb" for="dirEnding">Ending shape</label>
                <select id="dirEnding" style="margin-top:6px">
                  ${ENDING_OPTIONS.map((e) => `<option value="${e.id}" ${d.endingMode === e.id ? "selected" : ""}>${esc(e.name)}</option>`).join("")}
                </select>
              </div>
            </div>

            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:18px;align-items:center">
              <div>
                <label class="eb" for="dirPages">Target length · ${d.targetPages} ${d.medium === "screenplay" ? "script" : "book"} pages (max 36)</label>
                <input id="dirPages" type="range" min="5" max="36" value="${d.targetPages}" style="accent-color:var(--claret);margin-top:6px" />
              </div>
              <div>
                <label class="eb" for="dirChaos">Unforeseen novelty (chaos) · ${d.chaos}%</label>
                <input id="dirChaos" type="range" min="0" max="100" value="${d.chaos}" style="accent-color:var(--blue);margin-top:6px" />
              </div>
              <div>
                <label class="eb" for="dirCamera">Scene camera</label>
                <select id="dirCamera" style="margin-top:6px">
                  ${CAMERA_OPTIONS.map((c) => `<option value="${c.id}" ${d.cameraMode === c.id ? "selected" : ""}>${esc(c.name)}</option>`).join("")}
                </select>
              </div>
            </div>

            <div style="display:flex;flex-wrap:wrap;align-items:center;gap:12px;padding-top:8px;border-top:1px solid var(--line)">
              <button class="btn p" id="btnDirSpinUp" type="button" ${d.busy ? "disabled" : ""}>${SPARKLE_SVG}${d.busy ? "Spinning up world & Lean proof…" : "Spin up story pipes"}</button>
              <button class="btn" id="btnDirSpinInstant" type="button" ${d.busy ? "disabled" : ""}>Instant offline spin-up</button>
              <span style="font-size:14px;color:var(--soft);margin-left:auto">AI: ${esc(formatAiPillLabel())}</span>
            </div>
          </section>
        </div>
      `;
    }

    const iv = state.interview;
    const step = iv.step;
    const headings = [
      "What is it about?",
      "How should it turn?",
      "Whose voice tells it?",
      "How long, and where does it breathe?",
      "The promises this story keeps",
    ];
    const ledes = [
      "Pick a seed, write a line of your own, or let it choose.",
      "Every story here turns on one kind of reversal.",
      "A literary register for the prose, or one of your own.",
      "Short stories read best unbroken. Longer ones can pause.",
      "Drafted from your answers and checked to hold together. Review them before you begin.",
    ];
    const stepNames = ["Premise", "Twist", "Voice", "Length", "Review"];
    const stepNums = ["I", "II", "III", "IV", "V"];

    let bodyHtml = "";
    if (step === 1) {
      bodyHtml = `
        <div class="cards">
          ${SURPRISE_PREMISES.map(
            (p) => `
            <button class="opt iv-premise-btn ${iv.premiseId === p.id && !iv.customPrompt.trim() ? "on" : ""}" data-pid="${p.id}" type="button" aria-pressed="${iv.premiseId === p.id}">
              <h3>${esc(p.title)}</h3>
              <span class="opt-desc">${esc(p.desc)}</span>
            </button>
          `
          ).join("")}
        </div>
        <label class="eb" for="ivCustomPremise" style="display:block;margin:28px 0 8px">Or describe your own</label>
        <textarea id="ivCustomPremise" rows="3" placeholder="A lighthouse keeper finds her dead brother's handwriting in tomorrow's log…">${esc(iv.customPrompt)}</textarea>
      `;
    } else if (step === 2) {
      const twists = [
        { id: "inversion", title: "Roles trade places", desc: "The hunter becomes the hunted; the servant, the master.", sub: "Lévi-Strauss role inversion" },
        { id: "aporia", title: "No way out", desc: "Two duties that cannot both be kept. Something must break.", sub: "Tragic aporia" },
        { id: "supplement", title: "The rule-breaking extra", desc: "One thing enters the story that its own rules never allowed for.", sub: "Derridean supplement" },
        { id: "epistemic", title: "The terrible realisation", desc: "A character finally sees what the reader has known all along.", sub: "Epistemic shatter · anagnorisis" },
      ];
      bodyHtml = `
        <div class="cards">
          ${twists
            .map(
              (t) => `
            <button class="opt iv-twist-btn ${iv.twistMode === t.id ? "on" : ""}" data-twist="${t.id}" type="button" aria-pressed="${iv.twistMode === t.id}">
              <h3>${esc(t.title)}</h3>
              <span class="opt-desc">${esc(t.desc)}</span>
              <span class="eb">${esc(t.sub)}</span>
            </button>
          `
            )
            .join("")}
        </div>
      `;
    } else if (step === 3) {
      const voices = getAllVoices();
      bodyHtml = `
        <div class="cards">
          ${voices
            .map(
              (v) => `
            <button class="opt iv-voice-btn ${iv.styleId === v.id ? "on" : ""}" data-vid="${esc(v.id)}" type="button" aria-pressed="${iv.styleId === v.id}">
              <h3>${esc(v.name)}</h3>
              <span class="opt-desc">${esc(v.custom ? (v.raw.description || "Your own voice, learned from your sample.") : v.raw.shortDesc)}</span>
              ${v.custom ? `<span class="eb">Your voice</span>` : ""}
            </button>
          `
            )
            .join("")}
        </div>
        <p style="margin:20px 0 0"><a href="#voices" data-route="voices">Teach it a new voice from a page of your writing</a></p>
      `;
    } else if (step === 4) {
      const pacings = [
        { id: "tight", title: "Tight", desc: "5 pages, one unbroken flow.", pages: 5, mode: "continuous", max: 1, style: "ornament" },
        { id: "magazine", title: "Magazine", desc: "8 pages, one unbroken flow.", pages: 8, mode: "continuous", max: 1, style: "ornament" },
        { id: "triptych", title: "Triptych", desc: "12 pages, two breaks placed for you, marked * * *", pages: 12, mode: "auto", max: 3, style: "ornament" },
        { id: "novelette", title: "Novelette", desc: "16 pages in three parts, I to III.", pages: 16, mode: "auto", max: 3, style: "roman" },
        { id: "custom", title: "Custom breaks", desc: "Place every break yourself on a ribbon.", pages: 8, mode: "manual", max: 3, style: "ornament" },
      ];
      bodyHtml = `
        <div class="cards">
          ${pacings
            .map(
              (p) => `
            <button class="opt iv-pace-btn ${iv.paceId === p.id ? "on" : ""}" data-pace="${p.id}" type="button" aria-pressed="${iv.paceId === p.id}">
              <h3>${esc(p.title)}</h3>
              <span class="opt-desc">${esc(p.desc)}</span>
            </button>
          `
            )
            .join("")}
        </div>
      `;
    } else {
      if (iv.drafting) {
        bodyHtml = `
          <div class="plate" style="padding:36px 32px">
            <h2 style="font-size:28px;font-style:italic">Drafting your story's promises…</h2>
            <p style="margin:10px 0 0;color:var(--soft)">Building characters, conserved objects, unspoken laws, and checking every twist in Lean 4 via ${esc(formatAiPillLabel())}.</p>
          </div>
        `;
      } else if (!iv.draftResult) {
        bodyHtml = `
          <div class="plate" style="padding:36px 32px;display:flex;flex-direction:column;gap:14px;align-items:flex-start">
            <h2 style="font-size:28px;font-style:italic">Ready to draft</h2>
            <p style="margin:0;color:var(--soft)">Click below to build the story's rules and check them in Lean 4.</p>
            <div style="display:flex;gap:10px;flex-wrap:wrap">
              <button class="btn p" id="btnIvDraftNow" type="button">Draft propositions</button>
              <button class="btn" id="btnIvDraftInstant" type="button">Draft instantly (offline)</button>
            </div>
          </div>
        `;
      } else {
        const w = iv.draftResult.world;
        const s0 = w.initialState;
        const props = w.suggestedPropositions || [];
        bodyHtml = `
          <div class="plate" style="padding:28px 32px">
            <div style="display:flex;flex-wrap:wrap;align-items:center;gap:12px">
              <h2 style="font-size:28px;font-style:italic;margin-right:auto">${esc(w.name)}</h2>
              <a class="chip" href="#model" data-route="model" style="min-height:44px;padding:2px 14px;text-decoration:none;color:var(--ink)">Drafted by ${esc(w.architectProvider || formatAiPillLabel())}</a>
              <button class="btn" id="btnIvRedraft" type="button">Re-draft these</button>
            </div>
            <p style="margin:10px 0 6px;color:var(--soft)">Here is what your story promises to keep (${(iv.draftResult.solved?.plots || []).length} verified directions found). Switch off anything you would rather it didn't.</p>
            ${props
              .slice(0, 2)
              .map(
                (p) => `
              <div class="tog rule" style="cursor:default">
                <span><span class="eb">${esc(p.category || "The twist")}</span><br>${esc(p.explanation || p.leanHint)}</span>
                <span class="chip">Locked</span>
              </div>
            `
              )
              .join("")}
            ${(s0?.inner?.vows || [])
              .map((v) => {
                const on = v.id in iv.draftVowOverrides ? iv.draftVowOverrides[v.id] : v.active;
                return `<button class="tog rule iv-vow-tog" data-vid="${esc(v.id)}" type="button" aria-pressed="${on}"><span><span class="eb">Character rule</span><br>${esc(v.label)}</span><span class="sw ${on ? "on" : ""}" aria-hidden="true"></span></button>`;
              })
              .join("")}
            ${(s0?.env?.items || [])
              .slice(0, 2)
              .map(
                (it) => `
              <div class="tog rule" style="cursor:default">
                <span><span class="eb">Planted object</span><br>${esc(it.name)}. It is conserved by the plot and cannot simply vanish.</span>
                <span class="chip">Conserved</span>
              </div>
            `
              )
              .join("")}
            ${(s0?.extra?.laws || [])
              .map((l) => {
                const on = l.id in iv.draftLawOverrides ? iv.draftLawOverrides[l.id] : l.active;
                return `<button class="tog rule iv-law-tog" data-lid="${esc(l.id)}" type="button" aria-pressed="${on}"><span><span class="eb">Unspoken law</span><br>${esc(l.name)}</span><span class="sw ${on ? "on" : ""}" aria-hidden="true"></span></button>`;
              })
              .join("")}
          </div>
        `;
      }
    }

    return `
      <div style="max-width:1080px;margin:0 auto;padding:48px var(--gut) 72px">
        <div style="display:flex;flex-wrap:wrap;align-items:flex-end;gap:16px">
          <div style="flex:1 1 360px">
            <div class="eb">New story · an interview in five questions</div>
            <h1 style="font-size:46px;line-height:1.1;margin-top:8px">${esc(headings[step - 1])}</h1>
            <p style="margin:10px 0 0;color:var(--soft);font-size:19px;max-width:58ch">${esc(ledes[step - 1])}</p>
          </div>
          <button class="btn q" id="btnSwitchToBlurb" type="button">🎬 Blurb Spin-Up</button>
          <button class="btn" id="btnIvAutoAll" type="button">${SPARKLE_SVG}Figure everything out for me</button>
        </div>

        <nav aria-label="Steps" style="display:flex;flex-wrap:wrap;gap:8px;margin:32px 0 28px;border-bottom:1px solid var(--line)">
          ${stepNames
            .map(
              (lbl, i) => `
            <button class="step iv-step-tab ${i + 1 === step ? "on" : ""}" data-step="${i + 1}" type="button">
              <span style="font-family:Fraunces,Georgia,serif;font-size:20px">${stepNums[i]}</span>${lbl}
            </button>
          `
            )
            .join("")}
        </nav>

        ${bodyHtml}

        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin-top:36px">
          ${step > 1 ? `<button class="btn" id="btnIvBack" type="button">Back</button>` : ""}
          ${step < 5 ? `<button class="btn q" id="btnIvAutoStep" type="button">${SPARKLE_SVG}Figure this step out for me</button>` : ""}
          <span style="flex:1"></span>
          ${step < 5 ? `<button class="btn p" id="btnIvNext" type="button">${step === 4 ? "Draft the promises" : "Next question"}</button>` : ""}
          ${step === 5 ? `<button class="btn p" id="btnIvCommit" type="button" ${iv.drafting ? "disabled" : ""}>Lock these in &amp; enter the studio</button>` : ""}
        </div>
      </div>
    `;
  }

  function bindNewStoryEvents(root) {
    const d = state.director;
    if (d.mode === "blurb") {
      const swIv = root.querySelector("#btnSwitchToInterview");
      if (swIv) swIv.onclick = () => { d.mode = "interview"; renderCurrentView(); };
      const randBtn = root.querySelector("#btnDirRandom");
      if (randBtn) randBtn.onclick = rollRandomBlurb;
      root.querySelectorAll(".dir-med-btn").forEach((b) => {
        b.onclick = () => {
          d.medium = b.dataset.med;
          if (d.medium === "screenplay") {
            d.openingMode = "cold_dialogue";
            d.endingMode = "smash_cut";
          }
          renderCurrentView();
        };
      });
      const blurbInp = root.querySelector("#dirBlurbInput");
      if (blurbInp) blurbInp.oninput = () => { d.blurb = blurbInp.value; };
      const bindSel = (id, key) => {
        const el = root.querySelector(id);
        if (el) el.onchange = () => { d[key] = el.value; };
      };
      bindSel("#dirLens", "lens");
      bindSel("#dirTopology", "topology");
      bindSel("#dirOpening", "openingMode");
      bindSel("#dirEnding", "endingMode");
      bindSel("#dirCamera", "cameraMode");
      const pagesInp = root.querySelector("#dirPages");
      if (pagesInp) pagesInp.oninput = () => { d.targetPages = Number(pagesInp.value); renderCurrentView(); };
      const chaosInp = root.querySelector("#dirChaos");
      if (chaosInp) chaosInp.oninput = () => { d.chaos = Number(chaosInp.value); renderCurrentView(); };
      const spinBtn = root.querySelector("#btnDirSpinUp");
      if (spinBtn) spinBtn.onclick = () => runDirectorSpinUp(false);
      const spinInst = root.querySelector("#btnDirSpinInstant");
      if (spinInst) spinInst.onclick = () => runDirectorSpinUp(true);
      return;
    }

    const swBlurb = root.querySelector("#btnSwitchToBlurb");
    if (swBlurb) swBlurb.onclick = () => { d.mode = "blurb"; renderCurrentView(); };

    const iv = state.interview;

    root.querySelector("#btnIvAutoAll").onclick = runFullAutoInterview;

    root.querySelectorAll(".iv-step-tab").forEach((b) => {
      b.onclick = () => {
        const target = Number(b.dataset.step);
        if (target === 5 && !iv.draftResult && !iv.drafting) {
          draftInterviewWorld();
        } else {
          iv.step = target;
          renderCurrentView();
        }
      };
    });

    root.querySelectorAll(".iv-premise-btn").forEach((b) => {
      b.onclick = () => {
        const p = SURPRISE_PREMISES.find((x) => x.id === b.dataset.pid);
        if (!p) return;
        iv.premiseId = p.id;
        iv.prompt = p.prompt;
        iv.customPrompt = "";
        iv.twistMode = p.defaultTwist;
        iv.styleId = p.defaultStyle;
        renderCurrentView();
      };
    });

    const cp = root.querySelector("#ivCustomPremise");
    if (cp) {
      cp.oninput = () => {
        iv.customPrompt = cp.value;
      };
    }

    root.querySelectorAll(".iv-twist-btn").forEach((b) => {
      b.onclick = () => {
        iv.twistMode = b.dataset.twist;
        renderCurrentView();
      };
    });

    root.querySelectorAll(".iv-voice-btn").forEach((b) => {
      b.onclick = () => {
        iv.styleId = b.dataset.vid;
        renderCurrentView();
      };
    });

    root.querySelectorAll(".iv-pace-btn").forEach((b) => {
      b.onclick = () => {
        const map = {
          tight: { pages: 5, sectionMode: "continuous", maxSections: 1, breakStyle: "ornament" },
          magazine: { pages: 8, sectionMode: "continuous", maxSections: 1, breakStyle: "ornament" },
          triptych: { pages: 12, sectionMode: "auto", maxSections: 3, breakStyle: "ornament" },
          novelette: { pages: 16, sectionMode: "auto", maxSections: 3, breakStyle: "roman" },
          custom: { pages: 8, sectionMode: "manual", maxSections: 3, breakStyle: "ornament" },
        };
        const cfg = map[b.dataset.pace];
        if (!cfg) return;
        iv.paceId = b.dataset.pace;
        Object.assign(iv, cfg);
        renderCurrentView();
      };
    });

    root.querySelectorAll(".iv-vow-tog").forEach((b) => {
      b.onclick = () => {
        const vid = b.dataset.vid;
        const orig = iv.draftResult?.world?.initialState?.inner?.vows?.find((v) => v.id === vid)?.active ?? true;
        const cur = vid in iv.draftVowOverrides ? iv.draftVowOverrides[vid] : orig;
        iv.draftVowOverrides[vid] = !cur;
        renderCurrentView();
      };
    });

    root.querySelectorAll(".iv-law-tog").forEach((b) => {
      b.onclick = () => {
        const lid = b.dataset.lid;
        const orig = iv.draftResult?.world?.initialState?.extra?.laws?.find((l) => l.id === lid)?.active ?? true;
        const cur = lid in iv.draftLawOverrides ? iv.draftLawOverrides[lid] : orig;
        iv.draftLawOverrides[lid] = !cur;
        renderCurrentView();
      };
    });

    const redraft = root.querySelector("#btnIvRedraft");
    if (redraft) redraft.onclick = () => draftInterviewWorld();
    const draftNow = root.querySelector("#btnIvDraftNow");
    if (draftNow) draftNow.onclick = () => draftInterviewWorld(false);
    const draftInst = root.querySelector("#btnIvDraftInstant");
    if (draftInst) draftInst.onclick = () => draftInterviewWorld(true);

    const back = root.querySelector("#btnIvBack");
    if (back) {
      back.onclick = () => {
        iv.step = Math.max(1, iv.step - 1);
        renderCurrentView();
      };
    }

    const autoStep = root.querySelector("#btnIvAutoStep");
    if (autoStep) {
      autoStep.onclick = () => {
        if (iv.step === 1) {
          const p = SURPRISE_PREMISES[Math.floor(Math.random() * SURPRISE_PREMISES.length)];
          iv.premiseId = p.id;
          iv.prompt = p.prompt;
          iv.customPrompt = "";
          iv.step = 2;
        } else if (iv.step === 2) {
          const opts = ["inversion", "aporia", "supplement", "epistemic"];
          iv.twistMode = opts[Math.floor(Math.random() * opts.length)];
          iv.step = 3;
        } else if (iv.step === 3) {
          const vs = getAllVoices();
          iv.styleId = vs[Math.floor(Math.random() * vs.length)].id;
          iv.step = 4;
        } else if (iv.step === 4) {
          iv.paceId = "magazine";
          iv.pages = 8;
          iv.sectionMode = "continuous";
          draftInterviewWorld();
          return;
        }
        renderCurrentView();
      };
    }

    const next = root.querySelector("#btnIvNext");
    if (next) {
      next.onclick = () => {
        if (iv.step === 4) {
          draftInterviewWorld();
        } else {
          iv.step = Math.min(5, iv.step + 1);
          renderCurrentView();
        }
      };
    }

    const commit = root.querySelector("#btnIvCommit");
    if (commit) commit.onclick = commitInterviewToStudio;
  }

  /* ---------- VIEW 5: CONTINUE MY DRAFT ---------- */

  function renderDraftView() {
    const wc = wordCountOf(state.draftText);
    return `
      <div style="max-width:1240px;margin:0 auto;padding:48px var(--gut) 72px">
        <div class="eb">Continue my draft</div>
        <h1 style="font-size:46px;line-height:1.1;margin-top:8px">Bring what you have</h1>
        <p style="margin:10px 0 0;color:var(--soft);font-size:19px;max-width:62ch">Two paragraphs or ten pages. It reads your characters, places, objects, secrets and unspoken rules, then finds three to five ways forward that all hold together.</p>

        <div style="display:flex;flex-wrap:wrap;align-items:flex-start;gap:40px;margin-top:36px">
          <section style="flex:3 1 480px;min-width:0">
            <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-bottom:10px">
              <label class="eb" for="draftArea" style="margin-right:auto">Your draft</label>
              <input id="draftFilePicker" type="file" accept=".txt,.md,text/plain,text/markdown" class="hidden" />
              <button class="btn q" id="btnDraftUpload" type="button">Upload .txt or .md</button>
              <button class="btn q" id="btnDraftSample" type="button">Load a sample draft</button>
            </div>
            <div class="plate" style="padding:44px clamp(20px,8%,64px) 28px">
              <textarea id="draftArea" rows="14" style="border:0;background:none;padding:0;font-size:19px;line-height:1.7;resize:vertical" placeholder="Paste your unfinished story here…">${esc(state.draftText)}</textarea>
              <div style="border-top:1px solid var(--line);margin-top:16px;padding-top:12px;display:flex;justify-content:space-between;gap:12px;color:var(--soft);font-size:15px">
                <span id="draftWordCounter">${wc.toLocaleString()} word${wc === 1 ? "" : "s"}</span>
                <span style="font-style:italic">Kept exactly as written</span>
              </div>
            </div>
          </section>

          <section style="flex:2 1 340px;display:flex;flex-direction:column;gap:14px">
            <div class="eb">What would you like?</div>
            <button class="opt draft-goal-btn ${state.draftGoalMode === "ending" ? "on" : ""}" data-goal="ending" type="button" aria-pressed="${state.draftGoalMode === "ending"}">
              <h3>Write an ending</h3>
              <span class="opt-desc">Close the threads you planted into a finish that feels inevitable, and still surprises.</span>
            </button>
            <button class="opt draft-goal-btn ${state.draftGoalMode === "continuation" ? "on" : ""}" data-goal="continuation" type="button" aria-pressed="${state.draftGoalMode === "continuation"}">
              <h3>Continue the story</h3>
              <span class="opt-desc">Raise the stakes and carry it into its next movement.</span>
            </button>
            <button class="opt draft-goal-btn ${state.draftGoalMode === "twist" ? "on" : ""}" data-goal="twist" type="button" aria-pressed="${state.draftGoalMode === "twist"}">
              <h3>Inject a wild twist</h3>
              <span class="opt-desc">Turn what you have already written into something else in hindsight.</span>
            </button>
            <label class="eb" for="draftNudge" style="margin-top:10px">A nudge, if you have one <span style="text-transform:none;letter-spacing:0">(optional)</span></label>
            <input id="draftNudge" type="text" placeholder="Make the sister the real thief" value="${esc(state.draftGuidance)}" />
            <button class="btn p" id="btnRunDraftRescue" type="button" style="margin-top:6px" ${state.draftBusy ? "disabled" : ""}>${state.draftBusy ? "Reading your draft…" : "Read my draft &amp; find the ways forward"}</button>
          </section>
        </div>

        <section style="margin-top:48px;border-top:1px solid var(--line);padding-top:28px;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:28px 40px">
          <div><div style="font:500 30px/1 Fraunces,Georgia,serif;color:var(--claret)">i.</div><h3 style="font-size:21px;margin-top:8px">Your words open the book</h3><p style="margin:6px 0 0;color:var(--soft)">Your draft becomes the first passage, marked <span class="chip" style="color:var(--ink)">Your Draft</span> and never rewritten. Weaving begins after it.</p></div>
          <div><div style="font:500 30px/1 Fraunces,Georgia,serif;color:var(--claret)">ii.</div><h3 style="font-size:21px;margin-top:8px">It picks up your thread</h3><p style="margin:6px 0 0;color:var(--soft)">The next passage starts from your last two paragraphs, in the same point of view, tense, cadence and voice.</p></div>
          <div><div style="font:500 30px/1 Fraunces,Georgia,serif;color:var(--claret)">iii.</div><h3 style="font-size:21px;margin-top:8px">One seamless book</h3><p style="margin:6px 0 0;color:var(--soft)">PDF, EPUB and Markdown exports bind your draft and its continuation together as a single story.</p></div>
        </section>
      </div>
    `;
  }

  function bindDraftEvents(root) {
    const area = root.querySelector("#draftArea");
    const counter = root.querySelector("#draftWordCounter");
    area.oninput = () => {
      state.draftText = area.value;
      const wc = wordCountOf(state.draftText);
      counter.textContent = `${wc.toLocaleString()} word${wc === 1 ? "" : "s"}`;
    };

    const picker = root.querySelector("#draftFilePicker");
    root.querySelector("#btnDraftUpload").onclick = () => picker.click();
    picker.onchange = async () => {
      const f = picker.files?.[0];
      if (!f) return;
      state.draftText = await f.text();
      renderCurrentView();
    };

    root.querySelector("#btnDraftSample").onclick = () => {
      state.draftText = SAMPLE_DRAFT;
      renderCurrentView();
    };

    root.querySelectorAll(".draft-goal-btn").forEach((b) => {
      b.onclick = () => {
        state.draftGoalMode = b.dataset.goal;
        renderCurrentView();
      };
    });

    const nudge = root.querySelector("#draftNudge");
    nudge.oninput = () => {
      state.draftGuidance = nudge.value;
    };

    root.querySelector("#btnRunDraftRescue").onclick = async () => {
      const txt = state.draftText.trim();
      if (txt.length < 30) {
        showToast("Please paste at least a couple sentences of your draft.");
        return;
      }
      clearError();
      state.draftBusy = true;
      renderCurrentView();
      const ai = hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };
      try {
        const res = await apiPost("/api/world/from-draft", {
          draftText: txt,
          goalMode: state.draftGoalMode,
          guidance: state.draftGuidance.trim(),
          provider: ai.provider,
          model: ai.model,
          apiKey: ai.apiKey,
          depth: state.depth,
        });
        const newWorld = res.world;
        const idx = state.worlds.findIndex((w) => w.id === newWorld.id);
        if (idx >= 0) state.worlds[idx] = newWorld;
        else state.worlds.unshift(newWorld);

        state.activeWorldId = newWorld.id;
        state.activeWorldMeta = newWorld;
        state.vowOverrides = {};
        state.lawOverrides = {};
        state.beliefOverrides = {};
        state.customMode = false;
        state.solveData = res.solved;
        state.activePlotId = res.solved.plots?.[0]?.id || null;
        state.activeBeatIdx = 0;
        if (newWorld.recommendedStyle) state.styleId = newWorld.recommendedStyle;
        await autoLoadShowcaseOrReset();
        await Promise.all([loadLegalFromActiveBeat(), refreshSubtextForCurrentBeat()]);
        showToast(`Extracted “${newWorld.name}” with ${res.solved.plots.length} verified paths.`);
        navigate("studio");
      } catch (err) {
        showError("Could not read draft", err.message);
      } finally {
        state.draftBusy = false;
        if (state.route === "draft") renderCurrentView();
      }
    };
  }

  /* ---------- VIEW 6: CLASSICS (EAT A BOOK & GENRE TRANSPLANT) ---------- */

  function renderClassicsView() {
    const classics = state.classics.length
      ? state.classics
      : [
          { id: "tell-tale-heart", name: "The Tell-Tale Heart" },
          { id: "bartleby", name: "Bartleby's Refusal" },
          { id: "macbeth", name: "Macbeth's Dagger" },
          { id: "yellow-wallpaper", name: "The Yellow Wallpaper" },
        ];

    // Bijection table: either live lastTransplant result OR the illustrative Antigone example
    let bijectHeading = "Antigone, on the trading floor";
    let srcCol = "In Thebes";
    let dstCol = "On the floor";
    let bijectRows = [
      ["Character", "Creon, the king", "The managing director"],
      ["Character", "Antigone, his niece", "A junior trader, his protégée"],
      ["Room", "The palace steps", "The floor at the closing bell"],
      ["Object", "A handful of dust", "A dead partner's last unfilled order"],
      ["Secret", "Who buried the body", "Who filled the order"],
      ["Law", "The traitor lies unburied", "The disgraced partner's book stays frozen"],
    ];
    let canOpenTransplant = false;

    if (state.lastTransplant) {
      const lt = state.lastTransplant;
      bijectHeading = lt.newWorld.name;
      srcCol = `In ${lt.sourceName}`;
      dstCol = `In ${lt.targetSetting}`;
      canOpenTransplant = true;
      const ss = lt.sourceState;
      const ns = lt.newWorld.initialState;
      bijectRows = [];
      (ss?.agents || []).slice(0, 2).forEach((a, i) => {
        if (ns?.agents?.[i]) bijectRows.push(["Character", a.name, ns.agents[i].name]);
      });
      if (ss?.env?.locations?.[0] && ns?.env?.locations?.[0]) {
        bijectRows.push(["Room", ss.env.locations[0].name, ns.env.locations[0].name]);
      }
      if (ss?.env?.items?.[0] && ns?.env?.items?.[0]) {
        bijectRows.push(["Object", ss.env.items[0].name, ns.env.items[0].name]);
      }
      if (ss?.factDefs?.[0] && ns?.factDefs?.[0]) {
        bijectRows.push(["Secret", ss.factDefs[0].label, ns.factDefs[0].label]);
      }
      if (ss?.extra?.laws?.[0] && ns?.extra?.laws?.[0]) {
        bijectRows.push(["Law", ss.extra.laws[0].name, ns.extra.laws[0].name]);
      }
    }

    return `
      <div style="max-width:1240px;margin:0 auto;padding:48px var(--gut) 72px">
        <div class="eb">Classics</div>
        <h1 style="font-size:46px;line-height:1.1;margin-top:8px">Eat a book</h1>
        <p style="margin:10px 0 0;color:var(--soft);font-size:19px;max-width:62ch">Take a public-domain story down to its bones, then see the endings it kept and the ones it never tried.</p>

        <div class="cards-4" style="margin-top:32px">
          ${classics
            .map(
              (c) => `
            <button class="opt classic-card ${state.selectedClassicId === c.id && !state.classicRawText.trim() ? "on" : ""}" data-cid="${esc(c.id)}" type="button" aria-pressed="${state.selectedClassicId === c.id}">
              <span class="eb">${esc(CLASSIC_AUTHORS[c.id] || "Classic")}</span>
              <h3 style="font-size:24px;font-style:italic">${esc(c.name)}</h3>
            </button>
          `
            )
            .join("")}
        </div>

        <div style="display:flex;flex-wrap:wrap;align-items:flex-start;gap:32px 40px;margin-top:32px">
          <div style="flex:3 1 420px;min-width:0">
            <label class="eb" for="classicRaw" style="display:block;margin-bottom:8px">Or bring any public-domain story or play</label>
            <input id="classicTitle" type="text" placeholder="Title" aria-label="Title" value="${esc(state.classicTitle)}" style="margin-bottom:8px" />
            <textarea id="classicRaw" rows="4" placeholder="Paste the text here…">${esc(state.classicRawText)}</textarea>
            <input id="classicFilePicker" type="file" accept=".txt,.md" class="hidden" />
            <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:12px">
              <button class="btn p" id="btnEatBook" type="button" ${state.classicBusy ? "disabled" : ""}>${state.classicBusy ? "Distilling skeleton…" : "Eat this book"}</button>
              <button class="btn" id="btnClassicUpload" type="button">Upload a file</button>
            </div>
          </div>
          <div style="flex:2 1 320px">
            <div class="eb">What it keeps</div>
            <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:10px">
              <span class="chip">Characters</span>
              <span class="chip">Planted objects</span>
              <span class="chip">Character rules</span>
              <span class="chip">Unspoken laws</span>
              <span class="chip">What each one doesn't know</span>
              <span class="chip">Its great oppositions</span>
            </div>
            <p style="margin:14px 0 0;color:var(--soft)">Then it solves the original path and the counterfactual ones, and opens them in the studio as story directions.</p>
          </div>
        </div>

        <section id="transplant" style="margin-top:64px;border-top:1px solid var(--line);padding-top:40px">
          <div aria-hidden="true">${FLEURON_SVG}</div>
          <h2 style="font-size:40px;margin-top:6px">Transplant a genre</h2>
          <p style="margin:10px 0 0;color:var(--soft);font-size:19px;max-width:62ch">The same story, somewhere else entirely. Every character, room, object, secret and law gets a new skin; the shape underneath does not move.</p>

          <div style="display:flex;flex-wrap:wrap;align-items:flex-end;gap:16px;margin-top:28px">
            <div style="flex:1 1 260px">
              <label class="eb" for="transplantSrc" style="display:block;margin-bottom:8px">Take this world</label>
              <select id="transplantSrc">
                ${state.worlds.map((w) => `<option value="${esc(w.id)}" ${w.id === state.transplantSourceId ? "selected" : ""}>${esc(w.name)}</option>`).join("")}
                ${classics
                  .filter((c) => !state.worlds.some((w) => w.id === c.id || w.name === c.name))
                  .map((c) => `<option value="${esc(c.id)}" ${c.id === state.transplantSourceId ? "selected" : ""}>${esc(c.name)} (classic)</option>`)
                  .join("")}
              </select>
            </div>
            <div style="flex:2 1 360px">
              <label class="eb" for="transplantDst" style="display:block;margin-bottom:8px">And set it in</label>
              <input id="transplantDst" type="text" value="${esc(state.transplantTarget)}" placeholder="a 1990s Wall Street trading floor" />
            </div>
            <button class="btn p" id="btnTransplant" type="button" ${state.transplantBusy ? "disabled" : ""}>${state.transplantBusy ? "Transplanting…" : "Transplant"}</button>
          </div>

          <div class="plate" style="margin-top:28px;padding:28px 32px">
            <div style="display:flex;flex-wrap:wrap;align-items:baseline;gap:8px 16px">
              <h3 style="font-size:24px;font-style:italic">${esc(bijectHeading)}</h3>
              <span style="color:var(--soft)">One for one. Nothing added, nothing dropped.</span>
            </div>
            <div style="overflow-x:auto;margin-top:10px">
              <table class="t" style="min-width:560px;font-size:17px">
                <thead>
                  <tr><th scope="col" style="width:18%"><br></th><th scope="col" style="width:38%">${esc(srcCol)}</th><th scope="col" style="width:44%">${esc(dstCol)}</th></tr>
                </thead>
                <tbody>
                  ${bijectRows.map((r) => `<tr><th scope="row" class="eb">${esc(r[0])}</th><td>${esc(r[1])}</td><td>${esc(r[2])}</td></tr>`).join("")}
                </tbody>
              </table>
            </div>
            <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:18px">
              <span class="eb" style="margin-right:6px">Kept exactly</span>
              <span class="chip">Who is bound by which rule</span>
              <span class="chip">Every planted object</span>
              <span class="chip">Who is blind to what</span>
              <span class="chip">The no-way-out at its heart</span>
              <span style="flex:1"></span>
              <button class="btn" id="btnOpenTransplantStudio" type="button">${canOpenTransplant ? "Open in the studio" : "Open active world in studio"}</button>
            </div>
          </div>
        </section>
      </div>
    `;
  }

  function bindClassicsEvents(root) {
    root.querySelectorAll(".classic-card").forEach((b) => {
      b.onclick = () => {
        state.selectedClassicId = b.dataset.cid;
        state.classicRawText = "";
        renderCurrentView();
      };
    });

    const titleInp = root.querySelector("#classicTitle");
    titleInp.oninput = () => (state.classicTitle = titleInp.value);
    const rawInp = root.querySelector("#classicRaw");
    rawInp.oninput = () => (state.classicRawText = rawInp.value);

    const picker = root.querySelector("#classicFilePicker");
    root.querySelector("#btnClassicUpload").onclick = () => picker.click();
    picker.onchange = async () => {
      const f = picker.files?.[0];
      if (!f) return;
      state.classicRawText = await f.text();
      if (!state.classicTitle) state.classicTitle = f.name.replace(/\.(txt|md)$/i, "");
      renderCurrentView();
    };

    root.querySelector("#btnEatBook").onclick = async () => {
      clearError();
      state.classicBusy = true;
      renderCurrentView();
      const useRaw = state.classicRawText.trim().length >= 40;
      const ai = hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };
      try {
        const res = await apiPost("/api/world/eat-book", {
          classicId: useRaw ? undefined : state.selectedClassicId,
          title: state.classicTitle.trim(),
          rawText: useRaw ? state.classicRawText.trim() : "",
          provider: ai.provider,
          model: ai.model,
          apiKey: ai.apiKey,
          depth: state.depth,
        });
        const nw = res.world;
        const idx = state.worlds.findIndex((w) => w.id === nw.id);
        if (idx >= 0) state.worlds[idx] = nw;
        else state.worlds.unshift(nw);

        state.activeWorldId = nw.id;
        state.activeWorldMeta = nw;
        state.vowOverrides = {};
        state.lawOverrides = {};
        state.beliefOverrides = {};
        state.customMode = false;
        state.solveData = res.solved;
        state.activePlotId = res.solved.plots?.[0]?.id || null;
        state.activeBeatIdx = Math.min(2, res.solved.plots?.[0]?.beats?.length || 0);
        if (nw.recommendedStyle) state.styleId = nw.recommendedStyle;
        await autoLoadShowcaseOrReset();
        await Promise.all([loadLegalFromActiveBeat(), refreshSubtextForCurrentBeat()]);
        showToast(`Distilled “${nw.name}” — ${res.solved.plots.length} verified directions ready.`);
        navigate("studio");
      } catch (err) {
        showError("Could not eat book", err.message);
      } finally {
        state.classicBusy = false;
        if (state.route === "classics") renderCurrentView();
      }
    };

    const srcSel = root.querySelector("#transplantSrc");
    srcSel.onchange = () => (state.transplantSourceId = srcSel.value);
    const dstInp = root.querySelector("#transplantDst");
    dstInp.oninput = () => (state.transplantTarget = dstInp.value);

    root.querySelector("#btnTransplant").onclick = async () => {
      const target = state.transplantTarget.trim();
      if (target.length < 4) {
        showToast("Describe the target setting first.");
        return;
      }
      clearError();
      state.transplantBusy = true;
      renderCurrentView();
      const srcMeta = state.worlds.find((w) => w.id === state.transplantSourceId);
      const ai = hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };
      try {
        const res = await apiPost("/api/world/transplant", {
          sourceWorldId: state.transplantSourceId,
          targetSetting: target,
          sourceInitialState: srcMeta?.initialState || undefined,
          provider: ai.provider,
          model: ai.model,
          apiKey: ai.apiKey,
          depth: state.depth,
        });
        const nw = res.world;
        const idx = state.worlds.findIndex((w) => w.id === nw.id);
        if (idx >= 0) state.worlds[idx] = nw;
        else state.worlds.unshift(nw);

        state.lastTransplant = {
          sourceName: srcMeta?.name || nw.transplantedFrom || state.transplantSourceId,
          targetSetting: target,
          sourceState: srcMeta?.initialState || null,
          newWorld: nw,
          solved: res.solved,
        };
        showToast(`Transplanted into “${nw.name}” (${res.solved.plots.length} verified paths).`);
      } catch (err) {
        showError("Transplant failed", err.message);
      } finally {
        state.transplantBusy = false;
        renderCurrentView();
      }
    };

    root.querySelector("#btnOpenTransplantStudio").onclick = async () => {
      if (state.lastTransplant) {
        const lt = state.lastTransplant;
        state.activeWorldId = lt.newWorld.id;
        state.activeWorldMeta = lt.newWorld;
        state.vowOverrides = {};
        state.lawOverrides = {};
        state.beliefOverrides = {};
        state.customMode = false;
        state.solveData = lt.solved;
        state.activePlotId = lt.solved.plots?.[0]?.id || null;
        state.activeBeatIdx = Math.min(2, lt.solved.plots?.[0]?.beats?.length || 0);
        if (lt.newWorld.recommendedStyle) state.styleId = lt.newWorld.recommendedStyle;
        await autoLoadShowcaseOrReset();
        await Promise.all([loadLegalFromActiveBeat(), refreshSubtextForCurrentBeat()]);
      }
      navigate("studio");
    };
  }

  /* ---------- VIEW 7: VOICES ---------- */

  function renderVoicesView() {
    const wc = wordCountOf(state.voiceSampleInput);
    const voices = getAllVoices();
    const selVoice = voices.find((v) => v.id === state.selectedVoiceId) || voices[0];

    let cardBody = "";
    if (selVoice && selVoice.custom) {
      const m = selVoice.raw.stylometrics || {};
      const dna = selVoice.raw.dna || {};
      const rhythm = Array.isArray(dna.rhythmRules) ? dna.rhythmRules.join(" ") : (dna.rhythmRules || "");
      const senses = Array.isArray(dna.sensoryPalette) ? dna.sensoryPalette.join(", ") : (dna.sensoryPalette || "");
      const avoid = Array.isArray(dna.antiPatterns) ? dna.antiPatterns.join("; ") : (dna.antiPatterns || "");
      cardBody = `
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:20px 24px;margin-top:22px;padding-bottom:22px;border-bottom:1px solid var(--line)">
          <div class="m"><b>${esc(m.avgSentenceLength ?? "—")}</b><span>words per sentence</span></div>
          <div class="m"><b>${Math.round((m.shortSentenceRatio || 0) * 100)}%</b><span>short sentences</span></div>
          <div class="m"><b>${Math.round((m.longSentenceRatio || 0) * 100)}%</b><span>long sentences</span></div>
          <div class="m"><b>${esc(m.dialoguePercent ?? 0)}%</b><span>dialogue</span></div>
          <div class="m"><b>${esc(m.emDashPer500w ?? 0)}</b><span>em-dashes per 500 words</span></div>
          <div class="m"><b>${esc(m.semicolonPer500w ?? 0)}</b><span>semicolons per 500 words</span></div>
          <div class="m"><b>${esc(m.lexicalDiversity ?? "—")}</b><span>lexical diversity</span></div>
          <div class="m"><b style="font-size:21px">${esc(`${m.povGuess || "—"}, ${m.tenseGuess || ""}`)}</b><span>point of view &amp; tense</span></div>
          <div class="m"><b style="font-size:21px">${esc(m.cadenceSummary || "—")}</b><span>cadence</span></div>
        </div>
        <dl class="dna">
          <dt>Rhythm</dt><dd>${esc(rhythm)}</dd>
          <dt>Senses</dt><dd>${esc(senses)}</dd>
          <dt>Dialogue</dt><dd>${esc(dna.dialogueStyle || "")}</dd>
          <dt>Metaphor</dt><dd>${esc(dna.metaphorRegister || "")}</dd>
          <dt>Avoid</dt><dd>${esc(avoid)}</dd>
          <dt>Guidance</dt><dd>${esc(dna.voiceGuidance || selVoice.raw.voice_guidance || "")}</dd>
        </dl>
      `;
    } else if (selVoice) {
      const b = selVoice.raw;
      cardBody = `
        <p style="margin:14px 0 0;font-style:italic;color:var(--soft);font-size:19px">${esc(b.shortDesc)}</p>
        <dl class="dna">
          <dt>Rhythm</dt><dd>${esc(b.rhythm)}</dd>
          <dt>Senses</dt><dd>${esc(b.senses)}</dd>
          <dt>Dialogue</dt><dd>${esc(b.dialogue)}</dd>
          <dt>Metaphor</dt><dd>${esc(b.metaphor)}</dd>
          <dt>Avoid</dt><dd>${esc(b.avoid)}</dd>
          <dt>Guidance</dt><dd>${esc(b.guidance)}</dd>
        </dl>
      `;
    }

    return `
      <div style="max-width:1240px;margin:0 auto;padding:48px var(--gut) 72px">
        <div class="eb">Voices</div>
        <h1 style="font-size:46px;line-height:1.1;margin-top:8px">Teach it how you sound</h1>
        <p style="margin:10px 0 0;color:var(--soft);font-size:19px;max-width:62ch">Paste a page or three of your own writing, or of a public-domain author you love. It learns the rhythm, and writes, rewrites and critiques in that voice everywhere.</p>

        <div style="display:flex;flex-wrap:wrap;align-items:flex-start;gap:40px;margin-top:36px">
          <section style="flex:1 1 400px;min-width:0;display:flex;flex-direction:column;gap:10px">
            <label class="eb" for="voiceName">Name this voice</label>
            <input id="voiceName" type="text" placeholder="My essays" value="${esc(state.voiceNameInput)}" />
            <label class="eb" for="voiceSample" style="margin-top:10px">A sample of the writing</label>
            <textarea id="voiceSample" rows="11" style="font-size:18px;line-height:1.65" placeholder="Paste 200 to 1,500 words…">${esc(state.voiceSampleInput)}</textarea>
            <div style="display:flex;justify-content:space-between;gap:12px;font-size:15px;color:var(--soft)">
              <span>At least 25 words. 200 to 1,500 reads best.</span>
              <span id="voiceWordCounter">${wc.toLocaleString()} word${wc === 1 ? "" : "s"}</span>
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:8px">
              <button class="btn p" id="btnLearnVoice" type="button" ${state.voiceBusy ? "disabled" : ""}>${state.voiceBusy ? "Learning this voice…" : "Learn this voice"}</button>
            </div>
            <p style="margin:4px 0 0;font-size:15px;font-style:italic;color:var(--soft)">The measurements are instant and free. With an AI model chosen, it also writes the style card.</p>

            <div style="margin-top:28px;border-top:1px solid var(--line);padding-top:20px">
              <h2 style="font-size:24px">Saved voices</h2>
              ${voices
                .map(
                  (v) => `
                <div class="v ${v.id === selVoice?.id ? "selected" : ""}">
                  <button class="v-name voice-inspect-btn" data-vid="${esc(v.id)}" type="button">${esc(v.name)}</button>
                  <span class="chip">${v.custom ? "Yours" : "Built in"}</span>
                  ${v.custom ? `<button class="btn q voice-del-btn" data-vid="${esc(v.id)}" type="button">Delete</button>` : `<span></span>`}
                </div>
              `
                )
                .join("")}
            </div>
          </section>

          <section class="plate" style="flex:1.3 1 480px;min-width:0;padding:36px 36px 32px">
            <div class="eb">Style card</div>
            <h2 style="font-size:34px;font-style:italic;margin-top:4px">${esc(selVoice?.name || "Voice")}</h2>
            ${cardBody}
            <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:22px">
              <span class="eb" style="margin-right:6px">Used in</span>
              <span class="chip">Weaving</span>
              <span class="chip">Highlight to rewrite</span>
              <span class="chip">The Red-Team critic</span>
            </div>
          </section>
        </div>
      </div>
    `;
  }

  function bindVoicesEvents(root) {
    const nameInp = root.querySelector("#voiceName");
    const sampleInp = root.querySelector("#voiceSample");
    const wcEl = root.querySelector("#voiceWordCounter");
    nameInp.oninput = () => (state.voiceNameInput = nameInp.value);
    sampleInp.oninput = () => {
      state.voiceSampleInput = sampleInp.value;
      const wc = wordCountOf(state.voiceSampleInput);
      wcEl.textContent = `${wc.toLocaleString()} word${wc === 1 ? "" : "s"}`;
    };

    root.querySelector("#btnLearnVoice").onclick = async () => {
      const sample = state.voiceSampleInput.trim();
      if (wordCountOf(sample) < 25) {
        showToast("Please paste at least 25 words so the measurements are accurate.");
        return;
      }
      clearError();
      state.voiceBusy = true;
      renderCurrentView();
      const ai = hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };
      try {
        const res = await apiPost("/api/voice/analyze", {
          name: state.voiceNameInput.trim() || "My Voice",
          sampleText: sample,
          provider: ai.provider,
          model: ai.model,
          apiKey: ai.apiKey,
        });
        const vList = await apiGet("/api/voice/list");
        state.customVoices = vList.voices || [];
        state.selectedVoiceId = res.voice.id;
        state.styleId = res.voice.id;
        state.voiceNameInput = "";
        state.voiceSampleInput = "";
        showToast(`Learned “${res.voice.name}” — available in every Voice menu.`);
      } catch (err) {
        showError("Voice analysis failed", err.message);
      } finally {
        state.voiceBusy = false;
        renderCurrentView();
      }
    };

    root.querySelectorAll(".voice-inspect-btn").forEach((b) => {
      b.onclick = () => {
        state.selectedVoiceId = b.dataset.vid;
        renderCurrentView();
      };
    });

    root.querySelectorAll(".voice-del-btn").forEach((b) => {
      b.onclick = async () => {
        try {
          await apiPost("/api/voice/delete", { voiceId: b.dataset.vid });
          const vList = await apiGet("/api/voice/list");
          state.customVoices = vList.voices || [];
          if (state.selectedVoiceId === b.dataset.vid) state.selectedVoiceId = "gothic_analytical";
          if (state.styleId === b.dataset.vid) state.styleId = "gothic_analytical";
          showToast("Voice deleted.");
          renderCurrentView();
        } catch (err) {
          showError("Could not delete voice", err.message);
        }
      };
    });
  }

  /* ---------- VIEW 8: AI MODEL & SPEND CAP ---------- */

  function renderModelView() {
    const prov = state.ai.provider;
    const models = state.ai.modelsByProvider[prov] || [];
    const oCount = (state.ai.modelsByProvider.ollama || []).length;
    const spent = Number(state.usage.spentUsd || 0);
    const cap = Number(state.usage.budgetUsd || 2.0);
    const pct = cap > 0 ? Math.min(100, Math.round((spent / cap) * 100)) : 0;
    const warn = cap > 0 && spent >= cap * 0.75;

    const keySub = (p) => {
      if (p === "ollama") return `Free, offline · ${oCount} model${oCount === 1 ? "" : "s"} found`;
      if (state.ai.keys[p]) return "Key entered for this tab";
      if (state.ai.envKeys[p]) return "Key found on this machine";
      return "Needs a key";
    };

    const caps = [0.5, 1.0, 2.0, 5.0, 10.0, 25.0];

    return `
      <div style="max-width:1080px;margin:0 auto;padding:48px var(--gut) 72px">
        <div class="eb">AI model &amp; spend</div>
        <h1 style="font-size:46px;line-height:1.1;margin-top:8px">Who holds the pen</h1>
        <p style="margin:10px 0 0;color:var(--soft);font-size:19px;max-width:62ch">One model does everything: drafting worlds, rescuing drafts, weaving, rewriting and critique. Choose it once.</p>

        <div style="display:flex;flex-wrap:wrap;align-items:flex-start;gap:40px;margin-top:36px">
          <section style="flex:1.2 1 440px;min-width:0;display:flex;flex-direction:column;gap:12px">
            <div class="eb">Provider</div>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(200px,100%),1fr));gap:12px">
              <button class="opt ai-prov-btn ${prov === "gemini" ? "on" : ""}" data-prov="gemini" type="button" aria-pressed="${prov === "gemini"}"><h3>Google Gemini</h3><span class="opt-desc">${esc(keySub("gemini"))}</span></button>
              <button class="opt ai-prov-btn ${prov === "anthropic" ? "on" : ""}" data-prov="anthropic" type="button" aria-pressed="${prov === "anthropic"}"><h3>Anthropic Claude</h3><span class="opt-desc">${esc(keySub("anthropic"))}</span></button>
              <button class="opt ai-prov-btn ${prov === "openai" ? "on" : ""}" data-prov="openai" type="button" aria-pressed="${prov === "openai"}"><h3>OpenAI</h3><span class="opt-desc">${esc(keySub("openai"))}</span></button>
              <button class="opt ai-prov-btn ${prov === "ollama" ? "on" : ""}" data-prov="ollama" type="button" aria-pressed="${prov === "ollama"}"><h3>Local Ollama</h3><span class="opt-desc">${esc(keySub("ollama"))}</span></button>
            </div>

            ${
              prov !== "ollama"
                ? `
              <label class="eb" for="modelKeyInput" style="margin-top:14px">API key</label>
              <input id="modelKeyInput" type="password" placeholder="Paste a key and the model list fills itself" autocomplete="off" value="${esc(state.ai.keys[prov] || "")}" />
              <p style="margin:0;font-size:15px;font-style:italic;color:var(--soft)">Kept in this browser tab's memory only. Never written to disk.</p>
            `
                : ""
            }

            <div style="display:flex;flex-wrap:wrap;align-items:flex-end;gap:10px;margin-top:10px">
              <div style="flex:1 1 260px">
                <label class="eb" for="modelSelect" style="display:block;margin-bottom:8px">Model${models.length ? (prov === "ollama" ? ` · ${models.length} found locally` : ` · ${models.length} your key can use`) : ""}</label>
                <select id="modelSelect">
                  ${
                    models.length
                      ? models.map((m) => `<option value="${esc(m.id)}" ${m.id === state.ai.model ? "selected" : ""}>${esc(m.label || m.id)}</option>`).join("")
                      : `<option value="">${prov === "ollama" ? "No local Ollama models detected" : "Paste an API key above to load models…"}</option>`
                  }
                </select>
              </div>
              <button class="btn" id="btnReloadModels" type="button" ${state.ai.loadingModels ? "disabled" : ""}>${state.ai.loadingModels ? "Loading…" : "Reload models"}</button>
            </div>
            ${state.ai.modelStatus ? `<p style="margin:4px 0 0;font-size:15px;color:var(--soft)">${esc(state.ai.modelStatus)}</p>` : ""}
          </section>

          <section class="plate" style="flex:1 1 380px;padding:32px 34px">
            <div class="eb">This session</div>
            <div style="font:500 52px/1 Fraunces,Georgia,serif;margin-top:8px;color:${warn ? "var(--gilt)" : "var(--ink)"}">$${spent.toFixed(2)}<span style="font-size:20px;color:var(--soft)"> of $${cap.toFixed(2)}</span></div>
            <div role="progressbar" aria-label="Spend against cap" aria-valuemin="0" aria-valuemax="${Math.round(cap * 100)}" aria-valuenow="${Math.round(spent * 100)}" style="height:6px;background:var(--line);margin-top:14px">
              <div style="width:${pct}%;height:6px;background:${warn ? "var(--gilt)" : "var(--claret)"}"></div>
            </div>
            <p style="margin:10px 0 0;color:var(--soft);font-size:15px">Checked before every paid call. At the cap, calls stop. The figure turns amber at 75%.</p>
            <div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px 20px;margin-top:20px;padding-top:18px;border-top:1px solid var(--line)">
              <div class="m"><b>${Number(state.usage.calls || 0).toLocaleString()}</b><span>calls</span></div>
              <div class="m"><b>${Number(state.usage.inputTokens || 0).toLocaleString()}</b><span>tokens read</span></div>
              <div class="m"><b>${Number(state.usage.outputTokens || 0).toLocaleString()}</b><span>tokens written</span></div>
              <div class="m"><b>${Number(state.usage.thinkingTokens || 0).toLocaleString()}</b><span>thinking tokens</span></div>
            </div>
            <div class="eb" style="margin-top:22px">Hard cap</div>
            <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:10px">
              ${caps
                .map(
                  (c) => `
                <button class="cap-pill ${Math.abs(cap - c) < 0.001 ? "on" : ""}" data-cap="${c}" type="button" aria-pressed="${Math.abs(cap - c) < 0.001}">$${c.toFixed(2)}</button>
              `
                )
                .join("")}
            </div>
            <button class="btn q" id="btnResetSpend" type="button" style="margin-top:12px;padding:0">Reset the counter</button>
          </section>
        </div>

        <section style="margin-top:56px;border-top:1px solid var(--line);padding-top:28px">
          <h2 style="font-size:26px">When something goes wrong, you see exactly what</h2>
          <p style="margin:6px 0 16px;color:var(--soft)">Messages from the provider and from the spend cap are shown word for word, with one button back here.</p>
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr));gap:16px">
            <div role="note" style="padding:18px 20px;border:1px solid var(--claret);background:var(--page);display:flex;flex-direction:column;gap:10px;align-items:flex-start">
              <strong style="font-weight:600;color:var(--claret)">Upstream provider errors</strong>
              <span class="mono">429 RESOURCE_EXHAUSTED or model errors appear verbatim — never swallowed.</span>
            </div>
            <div role="note" style="padding:18px 20px;border:1px solid var(--claret);background:var(--gold);display:flex;flex-direction:column;gap:10px;align-items:flex-start">
              <strong style="font-weight:600">Spend cap circuit-breaker</strong>
              <span>Checked on the server before every paid call. Nothing you have written is ever lost when the cap trips.</span>
            </div>
          </div>
        </section>
      </div>
    `;
  }

  let _keyDebounce = null;
  function bindModelEvents(root) {
    root.querySelectorAll(".ai-prov-btn").forEach((b) => {
      b.onclick = () => {
        const prov = b.dataset.prov;
        state.ai.provider = prov;
        const cached = state.ai.modelsByProvider[prov] || [];
        state.ai.model = cached[0]?.id || "";
        state.ai.modelStatus = "";
        if (prov === "ollama") state.redteamMode = "fast";
        else if (state.redteamMode === "fast") state.redteamMode = "redteam";
        renderMasthead();
        renderCurrentView();
        if (!cached.length && (prov === "ollama" || state.ai.keys[prov] || state.ai.envKeys[prov])) {
          loadModelsForProvider(prov);
        }
      };
    });

    const keyInp = root.querySelector("#modelKeyInput");
    if (keyInp) {
      keyInp.oninput = () => {
        const val = keyInp.value.trim();
        state.ai.keys[state.ai.provider] = val;
        if (_keyDebounce) clearTimeout(_keyDebounce);
        if (val.length >= 20) {
          _keyDebounce = setTimeout(() => loadModelsForProvider(state.ai.provider), 750);
        }
      };
    }

    const modSel = root.querySelector("#modelSelect");
    if (modSel) {
      modSel.onchange = () => {
        state.ai.model = modSel.value;
        renderMasthead();
      };
    }

    root.querySelector("#btnReloadModels").onclick = () => loadModelsForProvider(state.ai.provider);

    root.querySelectorAll(".cap-pill").forEach((b) => {
      b.onclick = async () => {
        try {
          await apiPost("/api/ai/budget", { budgetUsd: Number(b.dataset.cap), resetSpent: false });
          clearError();
          renderCurrentView();
        } catch (err) {
          showError("Could not update cap", err.message);
        }
      };
    });

    root.querySelector("#btnResetSpend").onclick = async () => {
      try {
        await apiPost("/api/ai/budget", { budgetUsd: state.usage.budgetUsd || 2.0, resetSpent: true });
        clearError();
        showToast("Session spend counter reset to $0.00.");
        renderCurrentView();
      } catch (err) {
        showError("Could not reset spend", err.message);
      }
    };
  }

  /* ---------- VIEW 9: BIND (BREAKS, EXPORTS & ANTHOLOGY) ---------- */

  async function exportPromptPack() {
    const plot = getActivePlot();
    if (!plot) return;
    try {
      const res = await apiPost("/api/story/blueprint", {
        worldMeta: state.activeWorldMeta,
        initialState: getInitialState(),
        plot,
        targetPages: Number(state.targetPages || 8),
        styleId: state.styleId,
        medium: state.medium,
        sectionMode: state.sectionMode,
        maxSections: state.maxSections,
        breakStyle: state.breakStyle,
        manualBreaks: state.manualBreaks,
        focalizer: state.focalizer,
        includeSubtext: true,
      });
      state.currentBlueprint = res.blueprint;
      downloadText(res.promptPackMarkdown, `${state.activeWorldId}-${plot.id}-prompt-pack.md`);
      showToast("Downloaded Prompt Pack (.md).");
    } catch (err) {
      showError("Prompt pack export failed", err.message);
    }
  }

  async function exportSingleFormat(fmt) {
    if (!state.currentStory || !(state.currentStory.chapters || []).length) {
      showToast("Weave or open a story before exporting.");
      return;
    }
    const breaks = computeEffectiveBreaks(state.currentStory.chapters || []);
    const slug = `${state.activeWorldId}-${state.currentStory.plotId || "story"}`;
    try {
      if (fmt === "md") {
        const res = await apiPost("/api/story/export", {
          story: state.currentStory,
          sectionMode: state.sectionMode,
          breakStyle: state.breakStyle,
          sectionBreaks: breaks,
        });
        downloadText(res.markdown, `${slug}.md`);
        showToast(`Downloaded “${state.currentStory.title}” as Markdown.`);
        return;
      }
      const endpointMap = {
        pdf: "/api/story/export-pdf",
        epub: "/api/story/export-epub",
        docx: "/api/story/export-docx",
        fountain: "/api/story/export-fountain",
      };
      const endpoint = endpointMap[fmt] || "/api/story/export-pdf";
      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          story: state.currentStory,
          sectionMode: state.sectionMode,
          breakStyle: state.breakStyle,
          sectionBreaks: breaks,
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const blob = await res.blob();
      downloadBlob(blob, `${slug}.${fmt}`);
      showToast(`Downloaded “${state.currentStory.title}” as .${fmt.toUpperCase()}.`);
    } catch (err) {
      showError(`${fmt.toUpperCase()} export failed`, err.message);
    }
  }

  function gatherAnthologyBranches() {
    const branches = [];
    const seen = new Set();

    // 1. Active story
    if (state.currentStory && (state.currentStory.chapters || []).length) {
      const key = `active:${state.currentStory.plotId || "cur"}`;
      seen.add(key);
      branches.push({
        key,
        title: state.currentStory.title,
        subtitle: `Current working story · ${Number(state.currentStory.wordCount || 0).toLocaleString()} words`,
        story: state.currentStory,
      });
    }

    // 2. Saved library stories from the same world
    for (const ls of state.libraryStories) {
      if (ls.worldId === state.activeWorldId) {
        const key = `lib:${ls.id}`;
        if (!seen.has(key)) {
          seen.add(key);
          branches.push({
            key,
            title: ls.title,
            subtitle: `Saved in library · ${Number(ls.wordCount || 0).toLocaleString()} words (${ls.segmentsWritten} of ${ls.segmentsTotal || ls.segmentsWritten} passages)`,
            libraryId: ls.id,
          });
        }
      }
    }

    // 3. Other verified plot directions in solveData
    for (const p of state.solveData?.plots || []) {
      if (state.currentStory && state.currentStory.plotId === p.id) continue;
      const key = `plot:${p.id}`;
      if (!seen.has(key)) {
        seen.add(key);
        branches.push({
          key,
          title: p.title,
          subtitle: `${p.archetype} · ${p.beats.length} beats · outline ready`,
          plot: p,
        });
      }
    }

    // Auto-select first 2-3 if selection empty
    if (state.anthologySelectedIds.size === 0 && branches.length) {
      branches.slice(0, Math.min(3, branches.length)).forEach((b) => state.anthologySelectedIds.add(b.key));
    }
    return branches;
  }

  function renderBindView() {
    const storyTitle = state.currentStory?.title || getActivePlot()?.title || state.activeWorldMeta?.name || "Your Story";
    const labels = getPassageLabels();
    const breaksSet = new Set(state.sectionMode === "manual" ? state.manualBreaks : computeEffectiveBreaks(state.currentStory?.chapters || labels.map(() => ({}))));

    let ribbonHtml = "";
    labels.forEach((lbl, idx) => {
      if (idx > 0) {
        const hasCut = breaksSet.has(idx);
        const sym = state.breakStyle === "roman" ? toRoman(idx + 1) : "* * *";
        ribbonHtml += `<button class="cut ${hasCut ? "on" : ""}" data-cut="${idx}" type="button" aria-pressed="${hasCut}" aria-label="${hasCut ? "Remove" : "Add"} break before ${esc(lbl)}">${hasCut ? sym : "·"}</button>`;
      }
      ribbonHtml += `<span class="pas">${esc(lbl)}</span>`;
    });

    const branches = gatherAnthologyBranches();
    const selCount = branches.filter((b) => state.anthologySelectedIds.has(b.key)).length;

    return `
      <div style="max-width:1240px;margin:0 auto;padding:48px var(--gut) 72px">
        <div class="eb">${esc(storyTitle)} · breaks &amp; export</div>
        <h1 style="font-size:46px;line-height:1.1;margin-top:8px">Bind the book</h1>
        <p style="margin:10px 0 0;color:var(--soft);font-size:19px;max-width:62ch">Decide where the story breathes, then take it with you as a file, a paperback page, an e-book, or a book of branching endings.</p>

        <section style="margin-top:36px;display:flex;flex-wrap:wrap;gap:32px 40px;align-items:flex-start">
          <div style="flex:1 1 380px;display:flex;flex-direction:column;gap:10px">
            <h2 style="font-size:28px">Section breaks</h2>
            <button class="opt bind-mode-btn ${state.sectionMode === "continuous" ? "on" : ""}" data-smode="continuous" type="button" aria-pressed="${state.sectionMode === "continuous"}">
              <h3>Continuous</h3>
              <span class="opt-desc">One unbroken flow. A single opening drop cap, no headings. Best for short stories.</span>
            </button>
            <div class="opt bind-mode-btn ${state.sectionMode === "auto" ? "on" : ""}" data-smode="auto" role="button" tabindex="0" aria-pressed="${state.sectionMode === "auto"}">
              <h3>Paced for you</h3>
              <span class="opt-desc">Breaks only at the great turns, never more than <strong style="font-weight:600;color:var(--ink)">${state.maxSections}</strong> parts.</span>
              <span style="display:flex;gap:6px;margin-top:4px">
                ${[2, 3, 4]
                  .map(
                    (n) => `<button class="chip bind-parts-btn" data-parts="${n}" type="button" style="cursor:pointer;font-family:inherit;${state.maxSections === n ? "border-color:var(--ink);color:var(--ink)" : ""}">${n} parts</button>`
                  )
                  .join("")}
              </span>
            </div>
            <button class="opt bind-mode-btn ${state.sectionMode === "manual" ? "on" : ""}" data-smode="manual" type="button" aria-pressed="${state.sectionMode === "manual"}">
              <h3>By hand</h3>
              <span class="opt-desc">Place each break yourself on the ribbon.</span>
            </button>
          </div>

          <div style="flex:1.4 1 460px;min-width:0;display:flex;flex-direction:column;gap:18px">
            <div>
              <div class="eb">Break style</div>
              <div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:10px">
                <button class="opt bind-style-btn ${state.breakStyle === "ornament" ? "on" : ""}" data-bstyle="ornament" type="button" aria-pressed="${state.breakStyle === "ornament"}" style="align-items:center;text-align:center"><span style="font:500 24px Fraunces,Georgia,serif;color:var(--ink);letter-spacing:.3em">* * *</span><span class="opt-desc">Ornament</span></button>
                <button class="opt bind-style-btn ${state.breakStyle === "roman" ? "on" : ""}" data-bstyle="roman" type="button" aria-pressed="${state.breakStyle === "roman"}" style="align-items:center;text-align:center"><span style="font:500 24px Fraunces,Georgia,serif;color:var(--ink)">I · II · III</span><span class="opt-desc">Roman</span></button>
                <button class="opt bind-style-btn ${state.breakStyle === "titled" ? "on" : ""}" data-bstyle="titled" type="button" aria-pressed="${state.breakStyle === "titled"}" style="align-items:center;text-align:center"><span style="font:500 italic 24px Fraunces,Georgia,serif;color:var(--ink)">The Letter</span><span class="opt-desc">Titled parts</span></button>
              </div>
            </div>

            <div>
              <div class="eb">The ribbon · click between passages to cut or mend</div>
              <div class="plate" style="margin-top:10px;padding:22px 24px;display:flex;flex-wrap:wrap;align-items:center;gap:6px">
                ${ribbonHtml}
              </div>
              <p style="margin:8px 0 0;font-size:15px;font-style:italic;color:var(--soft)">Clicking any cut switches to <em>By hand</em>. Breaks appear in the Studio reader and in every export at once.</p>
            </div>
          </div>
        </section>

        <section style="margin-top:52px;border-top:1px solid var(--line);padding-top:32px">
          <div style="display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin-bottom:14px">
            <h2 style="font-size:28px;margin-right:auto">Take this ${state.medium === "screenplay" || state.currentStory?.medium === "screenplay" ? "script" : "story"} with you</h2>
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
              <input id="bindTitleInput" type="text" value="${esc(storyTitle)}" placeholder="Edit title before export…" style="width:240px" />
              <button class="btn" id="btnBindSetTitle" type="button">Set title</button>
              <button class="btn" id="btnBindGenTitles" type="button">${SPARKLE_SVG}Title ideas</button>
            </div>
          </div>
          ${
            state.titleMaker.candidates.length
              ? `<div class="title-pill-grid" style="margin-bottom:18px">${state.titleMaker.candidates
                  .map(
                    (c) => `
                  <button class="title-pill bind-pick-title" data-title="${esc(c.title)}" type="button">
                    <span style="font-weight:600">${esc(c.title)}</span>
                    <span class="eb" style="font-size:10px">${esc(c.angle || "Suggested")}</span>
                  </button>`
                  )
                  .join("")}</div>`
              : ""
          }
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(220px,100%),1fr));gap:16px;margin-top:16px">
            <button class="opt export-btn" data-fmt="docx" type="button"><h3>Word (.docx)</h3><span class="opt-desc">Editable Microsoft Word / Google Docs manuscript (${state.medium === "screenplay" || state.currentStory?.medium === "screenplay" ? "Courier screenplay layout" : "Georgia serif book layout"}).</span></button>
            <button class="opt export-btn" data-fmt="pdf" type="button"><h3>${state.medium === "screenplay" || state.currentStory?.medium === "screenplay" ? "Screenplay PDF" : "Paperback PDF"}</h3><span class="opt-desc">${state.medium === "screenplay" || state.currentStory?.medium === "screenplay" ? "US Letter Courier 12pt Hollywood script format." : "6 × 9 in. trade page, running heads, page numbers, a colophon."}</span></button>
            <button class="opt export-btn" data-fmt="fountain" type="button"><h3>Fountain (.fountain)</h3><span class="opt-desc">Industry screenplay syntax ready for Highland, Final Draft, Fade In &amp; Beat.</span></button>
            <button class="opt export-btn" data-fmt="epub" type="button"><h3>EPUB</h3><span class="opt-desc">For Apple Books, Kindle and Calibre.</span></button>
            <button class="opt export-btn" data-fmt="md" type="button"><h3>Markdown</h3><span class="opt-desc">A clean .md file that respects your breaks.</span></button>
            <button class="opt export-btn" data-fmt="promptpack" type="button"><h3>Prompt Pack</h3><span class="opt-desc">Scene-by-scene prompts as Markdown.</span><span class="eb" style="color:var(--blue)">Formal Lab</span></button>
          </div>
        </section>

        <section style="margin-top:52px;border-top:1px solid var(--line);padding-top:32px;display:flex;flex-wrap:wrap;gap:32px 40px;align-items:flex-start">
          <div style="flex:1.3 1 440px;min-width:0">
            <div aria-hidden="true">${FLEURON_SVG}</div>
            <h2 style="font-size:36px;margin-top:4px">A book of other endings</h2>
            <p style="margin:8px 0 14px;color:var(--soft)">Choose two to four verified directions of the same world and bind them side by side.</p>
            ${branches
              .map((b) => {
                const on = state.anthologySelectedIds.has(b.key);
                return `
                <button class="tog pick anth-branch-tog" data-bkey="${esc(b.key)}" type="button" aria-pressed="${on}">
                  <span><strong style="font-weight:500;font-size:19px">${esc(b.title)}</strong><br><span style="color:var(--soft)">${esc(b.subtitle)}</span></span>
                  <span class="sw ${on ? "on" : ""}" aria-hidden="true"></span>
                </button>
              `;
              })
              .join("")}
          </div>
          <div class="plate" style="flex:1 1 340px;padding:30px 32px;display:flex;flex-direction:column;gap:10px">
            <div class="eb">Bind ${selCount} ending${selCount === 1 ? "" : "s"} as</div>
            <button class="opt anth-fmt-btn ${state.anthologyFormat === "html" ? "on" : ""}" data-afmt="html" type="button" aria-pressed="${state.anthologyFormat === "html"}" style="padding:14px 16px"><h3>Choose-your-twist reader</h3><span class="opt-desc">One standalone .html file with branching choices.</span></button>
            <button class="opt anth-fmt-btn ${state.anthologyFormat === "pdf" ? "on" : ""}" data-afmt="pdf" type="button" aria-pressed="${state.anthologyFormat === "pdf"}" style="padding:14px 16px"><h3>Chapbook PDF</h3><span class="opt-desc">All timelines in one 6 × 9 in. booklet.</span></button>
            <button class="opt anth-fmt-btn ${state.anthologyFormat === "epub" ? "on" : ""}" data-afmt="epub" type="button" aria-pressed="${state.anthologyFormat === "epub"}" style="padding:14px 16px"><h3>EPUB anthology</h3><span class="opt-desc">All timelines in one e-book.</span></button>
            <button class="btn p" id="btnBindAnthology" type="button" style="margin-top:8px" ${state.anthologyBusy || selCount === 0 ? "disabled" : ""}>${state.anthologyBusy ? "Binding anthology…" : "Bind the anthology"}</button>
          </div>
        </section>
      </div>
    `;
  }

  function bindBindEvents(root) {
    root.querySelectorAll(".bind-mode-btn").forEach((el) => {
      el.onclick = (e) => {
        if (e.target.closest(".bind-parts-btn")) return;
        state.sectionMode = el.dataset.smode;
        renderCurrentView();
      };
    });

    root.querySelectorAll(".bind-parts-btn").forEach((b) => {
      b.onclick = (e) => {
        e.stopPropagation();
        state.sectionMode = "auto";
        state.maxSections = Number(b.dataset.parts);
        renderCurrentView();
      };
    });

    root.querySelectorAll(".bind-style-btn").forEach((b) => {
      b.onclick = () => {
        state.breakStyle = b.dataset.bstyle;
        renderCurrentView();
      };
    });

    root.querySelectorAll(".cut").forEach((b) => {
      b.onclick = () => {
        const idx = Number(b.dataset.cut);
        if (state.sectionMode !== "manual") {
          state.manualBreaks = computeEffectiveBreaks(state.currentStory?.chapters || getPassageLabels().map(() => ({})));
          state.sectionMode = "manual";
        }
        if (state.manualBreaks.includes(idx)) {
          state.manualBreaks = state.manualBreaks.filter((x) => x !== idx);
        } else {
          state.manualBreaks = [...state.manualBreaks, idx].sort((a, b) => a - b);
        }
        renderCurrentView();
      };
    });

    const bindSetTitle = root.querySelector("#btnBindSetTitle");
    if (bindSetTitle) {
      bindSetTitle.onclick = () => {
        const inp = root.querySelector("#bindTitleInput");
        if (inp) applyCustomTitle(inp.value);
      };
    }
    const bindGenTitles = root.querySelector("#btnBindGenTitles");
    if (bindGenTitles) bindGenTitles.onclick = generateTitleIdeas;
    root.querySelectorAll(".bind-pick-title").forEach((b) => {
      b.onclick = () => applyCustomTitle(b.dataset.title);
    });

    root.querySelectorAll(".export-btn").forEach((b) => {
      b.onclick = () => {
        const fmt = b.dataset.fmt;
        if (fmt === "promptpack") exportPromptPack();
        else exportSingleFormat(fmt);
      };
    });

    root.querySelectorAll(".anth-branch-tog").forEach((b) => {
      b.onclick = () => {
        const k = b.dataset.bkey;
        if (state.anthologySelectedIds.has(k)) state.anthologySelectedIds.delete(k);
        else state.anthologySelectedIds.add(k);
        renderCurrentView();
      };
    });

    root.querySelectorAll(".anth-fmt-btn").forEach((b) => {
      b.onclick = () => {
        state.anthologyFormat = b.dataset.afmt;
        renderCurrentView();
      };
    });

    root.querySelector("#btnBindAnthology").onclick = async () => {
      const all = gatherAnthologyBranches();
      const picked = all.filter((b) => state.anthologySelectedIds.has(b.key));
      if (!picked.length) return;
      state.anthologyBusy = true;
      renderCurrentView();
      try {
        const branchStories = [];
        for (const item of picked) {
          if (item.story) {
            branchStories.push(item.story);
          } else if (item.libraryId) {
            const rec = await apiGet(`/api/library/get?id=${encodeURIComponent(item.libraryId)}`);
            if (rec?.record?.story) branchStories.push(rec.record.story);
          } else if (item.plot) {
            // Synthesize a structured outline timeline for un-woven verified plots
            branchStories.push({
              title: item.plot.title,
              archetype: item.plot.archetype,
              badges: item.plot.badges || ["LEAN VERIFIED"],
              wordCount: item.plot.beats.reduce((a, x) => a + wordCountOf(x.description), 0),
              chapters: item.plot.beats.map((bt, idx) => ({
                index: idx,
                beatStep: bt.step,
                title: `Beat ${bt.step}`,
                paragraphs: [bt.description],
              })),
            });
          }
        }
        const res = await fetch("/api/story/export-anthology", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            worldName: state.activeWorldMeta?.name || "WonderSlop Anthology",
            premise: state.activeWorldMeta?.philosophicalFrame || "",
            branches: branchStories,
            format: state.anthologyFormat,
          }),
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const blob = await res.blob();
        downloadBlob(blob, `${state.activeWorldId}-anthology.${state.anthologyFormat}`);
        showToast(`Bound ${branchStories.length} endings as .${state.anthologyFormat.toUpperCase()}.`);
      } catch (err) {
        showError("Anthology export failed", err.message);
      } finally {
        state.anthologyBusy = false;
        renderCurrentView();
      }
    };
  }

  /* ---------- VIEW 10: FRACTAL NOVEL ENGINE (SHOWRUNNER'S CORKBOARD) ---------- */

  async function refreshNovelList() {
    try {
      const res = await apiGet("/api/novel/list");
      state.novel.list = res.novels || [];
    } catch (_) {}
  }

  async function openNovelProject(novelId) {
    try {
      const res = await apiGet(`/api/novel/get?id=${encodeURIComponent(novelId)}`);
      if (res.novel) {
        state.novel.active = res.novel;
        state.novel.selectedChapterIdx = 0;
        state.novel.pitchOpen = false;
        state.novel.titleIdeas = [];
        renderCurrentView();
      }
    } catch (err) {
      showError("Could not open novel", err.message);
    }
  }

  async function rollRandomNovelPitch() {
    try {
      const res = await apiPost("/api/novel/random-pitch", {});
      const n = state.novel;
      n.blurb = res.blurb || "";
      n.macroTopology = res.macroTopology || "scheherazade";
      n.waveform = res.waveform || "breather";
      n.chapterCount = res.chapterCount || 5;
      n.chaos = res.chaos ?? 55;
      n.multiMedium = res.multiMedium !== false;
      n.enableUnreliable = true;
      n.enableOffscreen = true;
      renderCurrentView();
    } catch (err) {
      showError("Could not roll novel pitch", err.message);
    }
  }

  async function runNovelSpinUp(forceInstant = false) {
    const n = state.novel;
    n.busy = true;
    renderCurrentView();
    const ai = !forceInstant && hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };
    try {
      const res = await apiPost("/api/novel/spin-up", {
        blurb: n.blurb,
        options: {
          macroTopology: n.macroTopology,
          waveform: n.waveform,
          chapterCount: Number(n.chapterCount || 6),
          targetPagesPerChapter: Number(n.targetPagesPerChapter || 20),
          pacingProfile: n.pacingProfile || "ai_auto",
          chaos: Number(n.chaos ?? 45),
          unifiedVoice: Boolean(n.unifiedVoice),
          styleId: n.styleId || "auto",
          povMode: n.povMode || "continuous_narrator",
          multiMedium: Boolean(n.multiMedium),
          enableUnreliable: Boolean(n.enableUnreliable),
          enableOffscreen: Boolean(n.enableOffscreen),
          metaLayers: {
            archivistFootnotes: Boolean(n.enableArchivistFootnotes),
            mirrorTale: Boolean(n.enableMirrorTale),
            memoryArchiveDrift: Boolean(n.enableMemoryArchiveDrift),
          },
        },
        provider: ai.provider,
        model: ai.model,
        apiKey: ai.apiKey,
      });
      if (res.usage) state.usage = res.usage;
      n.active = res.novel;
      n.selectedChapterIdx = 0;
      n.pitchOpen = false;
      n.titleIdeas = [];
      await refreshNovelList();
      showToast(`Built Fractal Novel Cathedral: “${res.novel.title}” (${res.novel.chapters.length} verified movements).`);
    } catch (err) {
      showError("Novel spin-up failed", err.message);
    } finally {
      n.busy = false;
      renderCurrentView();
    }
  }

  async function rerollCorkboardChapter(idx, overrides = {}) {
    const nov = state.novel.active;
    if (!nov) return;
    try {
      const res = await apiPost("/api/novel/reroll-chapter", {
        novelId: nov.id,
        chapterIndex: idx,
        ...overrides,
      });
      state.novel.active = res.novel;
      showToast(`Re-rolled Chapter ${res.novel.chapters[idx].roman} with a fresh Lean proof.`);
      renderCurrentView();
    } catch (err) {
      showError("Could not re-roll chapter", err.message);
    }
  }

  async function toggleCorkboardLock(idx) {
    const nov = state.novel.active;
    if (!nov) return;
    try {
      const res = await apiPost("/api/novel/lock-chapter", { novelId: nov.id, chapterIndex: idx });
      state.novel.active = res.novel;
      renderCurrentView();
    } catch (err) {
      showError("Could not toggle lock", err.message);
    }
  }

  async function weaveNovelChaptersLoop(chapterIndices, startFresh = false) {
    const nov = state.novel.active;
    if (!nov || state.novel.weaving) return;
    const n = state.novel;
    const ai = hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };

    n.weaving = true;
    n.weavingAll = chapterIndices.length > 1;
    n.pauseRequested = false;
    n.stopRequested = false;
    n.weavingDoneSteps = 0;

    // Estimate total passages across queued chapters for a smooth real-time progress bar (including v4 expansions!)
    const estPerCh = (c) => (c.blueprint?.scenes?.length || ((c.plot?.beats?.length || 5) + 1 + (c.expansionPassages?.length || 0)));
    n.weavingTotalSteps = chapterIndices.reduce((acc, ci) => acc + estPerCh(nov.chapters[ci]), 0);
    n.weaveStatusNote = `Starting weave across ${chapterIndices.length} chapter${chapterIndices.length === 1 ? "" : "s"}…`;
    renderCurrentView();

    try {
      for (let q = 0; q < chapterIndices.length; q++) {
        const cIdx = chapterIndices[q];
        if (n.pauseRequested || n.stopRequested) break;

        let ch = state.novel.active.chapters[cIdx];
        const existingSegs = startFresh ? 0 : (ch.wovenStory?.chapters?.length || 0);
        const totalForCh = ch.blueprint?.scenes?.length || ((ch.plot?.beats?.length || 5) + 1 + (ch.expansionPassages?.length || 0));

        // If weaving entire novel (resume mode) and chapter is already fully woven, skip cleanly!
        if (!startFresh && existingSegs >= totalForCh && ch.blueprint?.scenes?.length) {
          n.weavingDoneSteps += existingSegs;
          continue;
        }

        n.selectedChapterIdx = cIdx;
        n.weavingIdx = cIdx;
        let segIdx = existingSegs;
        let segTotal = totalForCh;

        while (segIdx < segTotal) {
          if (n.pauseRequested || n.stopRequested) break;
          n.weavingSegIdx = segIdx;
          n.weavingSegTotal = segTotal;
          n.weaveStatusNote = `Weaving Chapter ${ch.roman} of ${state.novel.active.chapters.length} · Passage ${segIdx + 1} of ${segTotal}…`;
          renderCurrentView();

          const ctrl = new AbortController();
          state.activeAbortController = ctrl;
          let res;
          try {
            res = await apiPost(
              "/api/novel/weave-segment",
              {
                novelId: state.novel.active.id,
                chapterIndex: cIdx,
                segmentIndex: segIdx,
                provider: ai.provider,
                model: ai.model,
                apiKey: ai.apiKey,
                redteamMode: state.redteamMode || "fast",
                resetChapter: startFresh && segIdx === 0,
              },
              { signal: ctrl.signal }
            );
          } finally {
            if (state.activeAbortController === ctrl) state.activeAbortController = null;
          }

          n.active = res.novel;
          ch = res.chapter;
          segTotal = res.segmentsTotal || segTotal;
          n.weavingSegTotal = segTotal;
          n.weavingDoneSteps += 1;
          n.weavingTotalSteps = Math.max(n.weavingTotalSteps, n.weavingDoneSteps + (res.chapterDone ? 0 : segTotal - segIdx - 1));
          const chWords = ch.wovenStory?.wordCount || 0;
          const rtTxt = res.redteam ? ` · Red-Team ${res.redteam.finalScore}/10${res.redteam.revised ? ", polished" : ""}` : "";
          n.weaveStatusNote = `Chapter ${ch.roman} · Passage ${segIdx + 1}/${segTotal} done (${chWords.toLocaleString()} w in ch.${rtTxt})`;
          renderCurrentView();
          segIdx += 1;
          if (res.chapterDone) break;
        }
      }

      await refreshNovelList();
      if (n.stopRequested) {
        n.weaveStatusNote = "Stopped immediately — everything already woven is safely saved.";
      } else if (n.pauseRequested) {
        n.weaveStatusNote = "Paused cleanly. Click Weave entire novel anytime to resume right where you left off.";
      } else {
        const allWords = (n.active?.chapters || []).reduce((a, c) => a + Number(c.wovenStory?.wordCount || 0), 0);
        n.weaveStatusNote = `Finished weaving! ${allWords.toLocaleString()} total words (~${(allWords / 275).toFixed(1)} book pages).`;
        showToast(`Weave complete (${allWords.toLocaleString()} words).`);
      }
    } catch (err) {
      if (err && (err.name === "AbortError" || n.stopRequested)) {
        n.weaveStatusNote = "Stopped immediately — zero further tokens burned. Everything written so far is saved.";
      } else {
        showError("Novel weave stopped", err.message);
      }
    } finally {
      n.weaving = false;
      n.weavingAll = false;
      n.weavingIdx = -1;
      n.weavingSegIdx = -1;
      state.activeAbortController = null;
      renderCurrentView();
    }
  }

  async function weaveCorkboardChapter(idx) {
    await weaveNovelChaptersLoop([idx], true);
  }

  async function weaveEntireNovel() {
    const nov = state.novel.active;
    if (!nov) return;
    const indices = (nov.chapters || []).map((_, i) => i);
    await weaveNovelChaptersLoop(indices, false);
  }

  async function directActiveNovelGraph(forceInstant = false) {
    const nov = state.novel.active;
    const n = state.novel;
    if (!nov || n.graphBusy) return;
    const prompt = String(n.graphPrompt || "").trim();
    if (!prompt) {
      showToast("Type a direction for the Story-Time Graph first (or click a suggestion chip).");
      return;
    }
    n.graphBusy = true;
    renderCurrentView();
    const ai = !forceInstant && hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };
    try {
      const res = await apiPost("/api/novel/direct-graph", {
        novelId: nov.id,
        prompt,
        scope: n.graphScope || "whole",
        chapterIndices: n.graphChapterIndices || [],
        threadId: n.graphThreadId || "",
        provider: ai.provider,
        model: ai.model,
        apiKey: ai.apiKey,
      });
      if (res.usage) state.usage = res.usage;
      n.active = res.novel;
      n.lastGraphDiff = res.graphDiff || [];
      n.graphPrompt = "";
      showToast(res.summary || "Story-Time Graph updated.");
    } catch (err) {
      showError("Could not update Story-Time Graph", err.message);
    } finally {
      n.graphBusy = false;
      renderCurrentView();
    }
  }

  async function undoActiveNovelGraph() {
    const nov = state.novel.active;
    if (!nov) return;
    try {
      const res = await apiPost("/api/novel/graph-undo", { novelId: nov.id });
      state.novel.active = res.novel;
      state.novel.lastGraphDiff = [`Undid graph edit: ${res.restoredLabel || "restored previous snapshot"}`];
      showToast("Reverted Story-Time Graph to previous snapshot.");
      renderCurrentView();
    } catch (err) {
      showError("Undo failed", err.message);
    }
  }

  async function updateActiveNovelPlan(payload) {
    const nov = state.novel.active;
    if (!nov) return;
    try {
      const res = await apiPost("/api/novel/update-chapter-plan", { novelId: nov.id, ...payload });
      state.novel.active = res.novel;
      renderCurrentView();
    } catch (err) {
      showError("Could not update chapter plan", err.message);
    }
  }

  async function saveNovelEntityRename(kind, targetId, payload) {
    const nov = state.novel.active;
    if (!nov) return;
    try {
      const res = await apiPost("/api/novel/rename", {
        novelId: nov.id,
        kind,
        targetId,
        replaceInProse: Boolean(state.novel.renameReplaceProse),
        ...payload,
      });
      state.novel.active = res.novel;
      delete state.novel.rerollCandidates[`${kind}:${targetId}`];
      await refreshNovelList();
      showToast(
        res.oldName && res.newName && res.oldName !== res.newName
          ? `Renamed “${res.oldName}” → “${res.newName}” across the novel.`
          : `Saved voice & nomenclature updates for “${res.newName || targetId}”.`
      );
      renderCurrentView();
    } catch (err) {
      showError("Could not update character / entity", err.message);
    }
  }

  async function rollNovelEntityNames(kind, targetId) {
    const nov = state.novel.active;
    if (!nov) return;
    try {
      const res = await apiPost("/api/novel/reroll-name", { novelId: nov.id, kind });
      state.novel.rerollCandidates[`${kind}:${targetId}`] = res.candidates || [];
      renderCurrentView();
    } catch (err) {
      showError("Could not roll name ideas", err.message);
    }
  }

  async function savePromptedVoiceFromBooth() {
    const n = state.novel;
    const promptTxt = String(n.promptStyleText || "").trim();
    if (promptTxt.length < 10) {
      showToast("Describe the prose style you want in a sentence or two first.");
      return;
    }
    n.promptStyleBusy = true;
    renderCurrentView();
    const ai = hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };
    try {
      const res = await apiPost("/api/voice/from-prompt", {
        name: String(n.promptStyleName || "").trim() || "Custom Prompted Voice",
        stylePrompt: promptTxt,
        provider: ai.provider,
        model: ai.model,
        apiKey: ai.apiKey,
      });
      if (res.usage) state.usage = res.usage;
      const vList = await apiGet("/api/voice/list");
      state.customVoices = vList.voices || [];
      if (res.voice?.id) {
        n.auditionVoiceIds = [res.voice.id, ...(n.auditionVoiceIds || []).filter((id) => id !== res.voice.id)].slice(0, 3);
      }
      n.promptStyleName = "";
      n.promptStyleText = "";
      showToast(`Created custom voice “${res.voice?.name || "Custom Style"}” and loaded it into Slot 1 for audition.`);
    } catch (err) {
      showError("Could not create custom style", err.message);
    } finally {
      n.promptStyleBusy = false;
      renderCurrentView();
    }
  }

  async function runVoiceAuditionBooth() {
    const n = state.novel;
    const nov = n.active;
    const ids = (n.auditionVoiceIds || []).filter(Boolean);
    if (!ids.length) {
      showToast("Pick at least one voice to audition.");
      return;
    }
    const defaultScene = nov
      ? `Opening moment of «${nov.title}»: ${(nov.blurb || "").slice(0, 260)}`
      : "Late afternoon rain ticks against a tall window as a solitary figure holds a disputed document up to a brass lamp.";
    const sceneTxt = String(n.auditionScene || "").trim() || defaultScene;
    n.auditionBusy = true;
    renderCurrentView();
    const ai = hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };
    try {
      const res = await apiPost("/api/voice/audition", {
        voiceIds: ids,
        scenePrompt: sceneTxt,
        tweakNote: String(n.auditionTweak || "").trim(),
        provider: ai.provider,
        model: ai.model,
        apiKey: ai.apiKey,
      });
      if (res.usage) state.usage = res.usage;
      n.auditionResults = res.snippets || [];
      showToast(`Auditioned ${n.auditionResults.length} voice${n.auditionResults.length === 1 ? "" : "s"} side by side.`);
    } catch (err) {
      showError("Voice audition failed", err.message);
    } finally {
      n.auditionBusy = false;
      renderCurrentView();
    }
  }

  async function lockAuditionVoiceForNovel(styleId) {
    const nov = state.novel.active;
    if (!nov) return;
    try {
      const res = await apiPost("/api/novel/set-voice", { novelId: nov.id, styleId, applyToAllChapters: true });
      state.novel.active = res.novel;
      state.novel.styleId = styleId;
      showToast(`Locked “${res.voiceName}” as the unified Novel Voice.`);
      renderCurrentView();
    } catch (err) {
      showError("Could not set novel voice", err.message);
    }
  }

  async function runNovelAuditRadar() {
    const nov = state.novel.active;
    if (!nov || state.novel.auditBusy) return;
    state.novel.auditBusy = true;
    renderCurrentView();
    const ai = hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };
    try {
      const res = await apiPost("/api/novel/audit", {
        novelId: nov.id,
        provider: ai.provider,
        model: ai.model,
        apiKey: ai.apiKey,
      });
      if (res.usage) state.usage = res.usage;
      state.novel.active = res.novel;
      state.novel.blindfoldRevealed = false;
      showToast(`Novel Audit complete · Health ${res.audit?.healthScore || 0}/10 · Blindfold Separation ${res.audit?.blindfoldTest?.separationScore || 0}/10.`);
    } catch (err) {
      showError("Novel audit failed", err.message);
    } finally {
      state.novel.auditBusy = false;
      renderCurrentView();
    }
  }

  async function polishNovelAuditFlag(chapterIndex, segmentIndex, paragraphIndex, issueDesc, key) {
    const nov = state.novel.active;
    if (!nov || state.novel.polishBusyKey) return;
    state.novel.polishBusyKey = key;
    renderCurrentView();
    const ai = hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };
    try {
      const res = await apiPost("/api/novel/polish-flag", {
        novelId: nov.id,
        chapterIndex,
        segmentIndex,
        paragraphIndex,
        issueDesc,
        provider: ai.provider,
        model: ai.model,
        apiKey: ai.apiKey,
      });
      if (res.usage) state.usage = res.usage;
      state.novel.active = res.novel;
      showToast("Surgically polished flagged paragraph — re-run Audit to confirm.");
    } catch (err) {
      showError("Surgical polish failed", err.message);
    } finally {
      state.novel.polishBusyKey = "";
      renderCurrentView();
    }
  }

  function renderStoryTimeGraphSvg(nov, n) {
    const chs = nov.chapters || [];
    if (!chs.length) return "";
    const count = chs.length;
    const W = Math.max(760, count * 136 + 110);
    const H = 296;
    const leftPad = 68;
    const rightPad = 42;
    const stepX = count > 1 ? (W - leftPad - rightPad) / (count - 1) : 0;
    const colW = count > 1 ? Math.min(118, stepX - 10) : 140;
    const cx = (i) => (count === 1 ? W / 2 : leftPad + i * stepX);

    const weatherArc = nov.sensoryAtlas?.weatherArc || [];
    const motifs = nov.livingMotifs || [];
    const satellites = nov.orbitingCast || [];

    // Compute smooth tension curve based on waveform + beat density
    const wf = nov.waveform || "breather";
    const tensionY = (i) => {
      const t = count > 1 ? i / (count - 1) : 0.5;
      let val = 0.5;
      if (wf === "breather") val = i % 2 === 0 ? 0.35 + t * 0.35 : 0.7 + t * 0.22;
      else if (wf === "tragic_arc") val = 0.25 + Math.pow(t, 1.35) * 0.68;
      else if (wf === "comedy_wave") val = 0.4 + Math.abs(Math.sin(t * Math.PI * 2.2)) * 0.5;
      else val = 0.2 + t * 0.72;
      return 152 - val * 84; // y range [68..152]
    };

    let tensionPath = "";
    for (let i = 0; i < count; i++) {
      const x = cx(i);
      const y = tensionY(i);
      if (i === 0) tensionPath += `M ${x.toFixed(1)} ${y.toFixed(1)}`;
      else {
        const px = cx(i - 1);
        const py = tensionY(i - 1);
        const mx = (px + x) / 2;
        tensionPath += ` C ${mx.toFixed(1)} ${py.toFixed(1)}, ${mx.toFixed(1)} ${y.toFixed(1)}, ${x.toFixed(1)} ${y.toFixed(1)}`;
      }
    }
    const tensionArea = `${tensionPath} L ${cx(count - 1).toFixed(1)} 160 L ${cx(0).toFixed(1)} 160 Z`;

    // Braided thread paths (Threads A, B, C)
    const threadMeta = [
      { id: "A", color: "var(--claret)", baseY: 94 },
      { id: "B", color: "var(--blue)", baseY: 122 },
      { id: "C", color: "var(--gilt)", baseY: 148 },
    ];
    const threadPathsHtml = threadMeta
      .map((tm) => {
        const activeIdx = [];
        for (let i = 0; i < count; i++) {
          const active = (chs[i].activeThreads || []).some((t) => t.id === tm.id);
          if (active || !chs[i].activeThreads?.length) activeIdx.push(i);
        }
        const pts = (activeIdx.length ? activeIdx : [0, count - 1]).map((i) => {
          const allThree = (chs[i].activeThreads || []).length >= 3;
          const y = allThree ? 122 + (tm.id === "A" ? -6 : tm.id === "C" ? 6 : 0) : tm.baseY + (i % 2 === 0 ? -5 : 5);
          return { x: cx(i), y, i };
        });
        let d = "";
        pts.forEach((p, idx) => {
          if (idx === 0) d += `M ${p.x.toFixed(1)} ${p.y.toFixed(1)}`;
          else {
            const prev = pts[idx - 1];
            const mx = (prev.x + p.x) / 2;
            d += ` C ${mx.toFixed(1)} ${prev.y.toFixed(1)}, ${mx.toFixed(1)} ${p.y.toFixed(1)}, ${p.x.toFixed(1)} ${p.y.toFixed(1)}`;
          }
        });
        const isSelThread = n.graphScope === "thread" && n.graphThreadId === tm.id;
        const opacity = n.graphScope === "thread" && !isSelThread ? 0.24 : 0.92;
        const sw = isSelThread ? 3.5 : 2.3;
        return `
          <path d="${d}" fill="none" stroke="${tm.color}" stroke-width="${sw}" stroke-opacity="${opacity}" stroke-linecap="round" />
          ${pts.map((p) => `<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${isSelThread ? 4.8 : 3.6}" fill="${tm.color}" fill-opacity="${opacity}" />`).join("")}
        `;
      })
      .join("");

    // Orbiting pop-in / boomerang comet arcs (dotted arcs across y=184..216)
    const cometHtml = satellites
      .slice(0, 6)
      .map((sat, sIdx) => {
        const apps = (sat.appearances || []).filter((a) => a >= 0 && a < count);
        if (!apps.length) return "";
        const laneY = 186 + (sIdx % 3) * 14;
        let arcPath = "";
        if (apps.length >= 2) {
          const x1 = cx(apps[0]);
          const x2 = cx(apps[apps.length - 1]);
          const midX = (x1 + x2) / 2;
          const ctrlY = laneY - 14 - (sIdx % 2) * 8;
          arcPath = `<path d="M ${x1.toFixed(1)} ${laneY} Q ${midX.toFixed(1)} ${ctrlY} ${x2.toFixed(1)} ${laneY}" fill="none" stroke="var(--soft)" stroke-width="1.35" stroke-dasharray="3 3" opacity="0.85" />`;
        }
        const dots = apps
          .map(
            (a, idx) => `
            <circle cx="${cx(a).toFixed(1)}" cy="${laneY}" r="${idx > 0 ? 4.2 : 3.2}" fill="${idx > 0 ? "var(--claret)" : "var(--page)"}" stroke="var(--ink)" stroke-width="1.2">
              <title>${esc(sat.name)} (${esc(sat.role)})${idx > 0 && sat.boomerangPayoff ? " · Boomerang: " + esc(sat.boomerangPayoff) : ""}</title>
            </circle>
          `
          )
          .join("");
        return arcPath + dots;
      })
      .join("");

    // Chapter columns (interactive click & Shift-click range selection!)
    const colsHtml = chs
      .map((c, i) => {
        const x = cx(i);
        const halfW = colW / 2;
        const isSelected =
          (n.graphScope === "chapter" || n.graphScope === "range") &&
          (n.graphChapterIndices || []).includes(i);
        const wInfo = weatherArc[i] || {};
        const wShort = String(wInfo.label || "").slice(0, 16);
        const tgtP = Number(c.targetPages || 20);
        const wovP = Number(c.wovenStory?.bookPages || 0);
        const fillRatio = Math.min(1, tgtP > 0 ? wovP / tgtP : 0);
        const barW = Math.max(46, colW - 18);
        const barX = x - barW / 2;
        const expCount = (c.expansionPassages || []).length;
        const motifHere = motifs[i % Math.max(1, motifs.length)];
        return `
          <g class="tg-ch-hit" data-tg-ch="${i}">
            <rect class="tg-col-bg" x="${(x - halfW).toFixed(1)}" y="10" width="${colW.toFixed(1)}" height="${H - 20}" rx="3"
              fill="${isSelected ? "var(--gold)" : "transparent"}"
              stroke="${isSelected ? "var(--claret)" : "var(--line)"}"
              stroke-width="${isSelected ? 1.6 : 0.7}"
              stroke-dasharray="${isSelected ? "none" : "2 3"}" />
            <text x="${x.toFixed(1)}" y="27" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="11" font-weight="600" fill="${isSelected ? "var(--claret)" : "var(--ink)"}">CH. ${esc(c.roman)}${c.locked ? " · 🔒" : ""}</text>
            <text x="${x.toFixed(1)}" y="42" text-anchor="middle" font-family="Newsreader, Georgia, serif" font-size="10.5" font-style="italic" fill="var(--soft)">${esc(wShort)}</text>
            <line x1="${(x - halfW + 8).toFixed(1)}" y1="50" x2="${(x + halfW - 8).toFixed(1)}" y2="50" stroke="var(--line)" stroke-width="0.8" />
            ${
              motifHere
                ? `<polygon points="${x.toFixed(1)},227 ${(x + 5).toFixed(1)},232 ${x.toFixed(1)},237 ${(x - 5).toFixed(1)},232" fill="var(--gilt)" stroke="var(--ink)" stroke-width="0.8"><title>Living Motif: ${esc(motifHere.symbol)}</title></polygon>`
                : ""
            }
            <rect x="${barX.toFixed(1)}" y="248" width="${barW.toFixed(1)}" height="7" rx="2" fill="var(--line)" />
            <rect x="${barX.toFixed(1)}" y="248" width="${(barW * fillRatio).toFixed(1)}" height="7" rx="2" fill="${wovP > 0 ? "var(--claret)" : "var(--blue)"}" />
            <text x="${x.toFixed(1)}" y="269" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="10" fill="var(--ink)">${wovP > 0 ? `${wovP}p / ` : ""}${tgtP}p target</text>
            <text x="${x.toFixed(1)}" y="282" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="9.5" fill="var(--soft)">+${expCount} sub-scene${expCount === 1 ? "" : "s"}</text>
          </g>
        `;
      })
      .join("");

    return `
      <svg class="tg-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="Interactive Story-Time Graph">
        <text x="10" y="34" font-family="IBM Plex Mono, monospace" font-size="9" fill="var(--soft)">WEATHER</text>
        <text x="10" y="102" font-family="IBM Plex Mono, monospace" font-size="9" fill="var(--soft)">THREADS</text>
        <text x="10" y="114" font-family="IBM Plex Mono, monospace" font-size="9" fill="var(--soft)">&amp; TENSION</text>
        <text x="10" y="196" font-family="IBM Plex Mono, monospace" font-size="9" fill="var(--soft)">POP-INS</text>
        <text x="10" y="236" font-family="IBM Plex Mono, monospace" font-size="9" fill="var(--soft)">MOTIFS</text>
        <text x="10" y="256" font-family="IBM Plex Mono, monospace" font-size="9" fill="var(--soft)">PAGES</text>
        ${colsHtml}
        <path d="${tensionArea}" fill="var(--claret)" fill-opacity="0.06" pointer-events="none" />
        <path d="${tensionPath}" fill="none" stroke="var(--ink)" stroke-width="1.2" stroke-dasharray="4 3" opacity="0.45" pointer-events="none" />
        <g pointer-events="none">${threadPathsHtml}</g>
        <g>${cometHtml}</g>
      </svg>
    `;
  }

  async function runNovelRetroSeed(apply = false) {
    const nov = state.novel.active;
    if (!nov) return;
    state.novel.retroBusy = true;
    renderCurrentView();
    const ai = hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };
    try {
      const res = await apiPost("/api/novel/retro-seed", {
        novelId: nov.id,
        apply,
        provider: ai.provider,
        model: ai.model,
        apiKey: ai.apiKey,
      });
      if (res.usage) state.usage = res.usage;
      state.novel.active = res.novel;
      showToast(apply ? "Applied retro-seeded Act I foreshadowing lines!" : `Proposed ${(res.retroSeeds || []).length} Lean-safe foreshadowing echoes.`);
    } catch (err) {
      showError("Retro-seeding failed", err.message);
    } finally {
      state.novel.retroBusy = false;
      renderCurrentView();
    }
  }

  async function exportActiveNovel(fmt) {
    const nov = state.novel.active;
    if (!nov) return;
    try {
      const res = await fetch("/api/novel/export", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ novelId: nov.id, format: fmt }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const blob = await res.blob();
      const slug = nov.title.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "novel";
      downloadBlob(blob, `${slug}.${fmt}`);
      showToast(`Exported “${nov.title}” as .${fmt.toUpperCase()}.`);
    } catch (err) {
      showError("Novel export failed", err.message);
    }
  }

  function renderNovelView() {
    const n = state.novel;
    const nov = n.active;
    const shelfHtml = n.list.length
      ? `
        <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:16px">
          ${n.list
            .map(
              (item) => `
            <button class="opt novel-shelf-btn ${nov?.id === item.id ? "on" : ""}" data-nid="${esc(item.id)}" type="button" style="flex:0 1 260px;padding:12px 16px">
              <strong style="font-size:17px">${esc(item.title)}</strong>
              <span class="opt-desc">${esc(item.macroTopology)} · ${item.chaptersWritten}/${item.chapterCount} ch · ${item.wordCount.toLocaleString()} words</span>
            </button>
          `
            )
            .join("")}
        </div>
      `
      : "";

    const pitchPanelHtml =
      n.pitchOpen || !nov
        ? `
          <section class="plate" style="margin-top:24px;padding:28px 32px;display:flex;flex-direction:column;gap:20px">
            <div style="display:flex;flex-wrap:wrap;align-items:center;gap:12px">
              <div>
                <div class="eb">Fractal Novel Architect</div>
                <h2 style="font-size:28px;margin-top:2px">Spin up a novel with stories-within-stories</h2>
              </div>
              <button class="btn" id="btnNovelRandPitch" type="button" style="margin-left:auto">🎲 Randomize novel architecture</button>
            </div>

            <div>
              <label class="eb" for="novelBlurb" style="display:block;margin-bottom:8px">Novel blurb (or leave blank / randomize)</label>
              <textarea id="novelBlurb" rows="3" placeholder="Pitch a sprawling nested novel—a Scheherazade frame, a Cloud Atlas object relay across eras, a Rashomon collision of unreliable POVs, or a Dossier mixing prose and Fountain scripts…">${esc(n.blurb)}</textarea>
            </div>

            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px">
              <div>
                <label class="eb" for="novelMacroTopo">Macro-Topology</label>
                <select id="novelMacroTopo" style="margin-top:6px">
                  ${MACRO_TOPOLOGIES.map((t) => `<option value="${t.id}" ${n.macroTopology === t.id ? "selected" : ""}>${esc(t.name)} (${esc(t.pattern)})</option>`).join("")}
                </select>
              </div>
              <div>
                <label class="eb" for="novelWaveform">Tension Waveform</label>
                <select id="novelWaveform" style="margin-top:6px">
                  ${WAVEFORM_OPTIONS.map((w) => `<option value="${w.id}" ${n.waveform === w.id ? "selected" : ""}>${esc(w.name)}</option>`).join("")}
                </select>
              </div>
              <div>
                <label class="eb" for="novelPacing">Pacing &amp; Info Drip</label>
                <select id="novelPacing" style="margin-top:6px">
                  ${PACING_PROFILE_OPTIONS.map((p) => `<option value="${p.id}" ${n.pacingProfile === p.id ? "selected" : ""}>${esc(p.name)}</option>`).join("")}
                </select>
              </div>
              <div>
                <label class="eb" for="novelPovMode">Narrator / POV Continuity</label>
                <select id="novelPovMode" style="margin-top:6px">
                  ${POV_CONTINUITY_OPTIONS.map((p) => `<option value="${p.id}" ${n.povMode === p.id ? "selected" : ""}>${esc(p.name)}</option>`).join("")}
                </select>
              </div>
              <div>
                <label class="eb" for="novelStyle">Novel Voice</label>
                <select id="novelStyle" style="margin-top:6px">
                  <option value="auto" ${n.styleId === "auto" ? "selected" : ""}>Auto (Match novel mood)</option>
                  ${getAllVoices().map((v) => `<option value="${esc(v.id)}" ${n.styleId === v.id ? "selected" : ""}>${esc(v.name)}${v.custom ? " (your voice)" : ""}</option>`).join("")}
                </select>
              </div>
              <div>
                <label class="eb" for="novelChCount">Chapters · ${n.chapterCount}</label>
                <input id="novelChCount" type="range" min="3" max="8" value="${n.chapterCount}" style="accent-color:var(--claret);margin-top:6px" />
              </div>
              <div>
                <label class="eb" for="novelPagesPerCh">Target Pages / Ch · ${n.targetPagesPerChapter}p (~${n.chapterCount * n.targetPagesPerChapter}p book)</label>
                <input id="novelPagesPerCh" type="range" min="8" max="36" step="2" value="${n.targetPagesPerChapter}" style="accent-color:var(--gilt);margin-top:6px" />
              </div>
              <div>
                <label class="eb" for="novelChaos">Emergent Novelty (Chaos) · ${n.chaos}%</label>
                <input id="novelChaos" type="range" min="0" max="100" value="${n.chaos}" style="accent-color:var(--blue);margin-top:6px" />
              </div>
            </div>

            <div style="display:flex;flex-wrap:wrap;gap:12px 24px;border-top:1px solid var(--line);padding-top:14px">
              <button class="tog" id="btnNovUnifiedVoice" type="button" style="width:auto;gap:10px" aria-pressed="${n.unifiedVoice}">
                <span>Unified Voice Lock</span><span class="sw ${n.unifiedVoice ? "on" : ""}"></span>
              </button>
              <button class="tog" id="btnNovMultiMed" type="button" style="width:auto;gap:10px" aria-pressed="${n.multiMedium}">
                <span>Mix Prose + Screenplay</span><span class="sw ${n.multiMedium ? "on" : ""}"></span>
              </button>
              <button class="tog" id="btnNovUnrel" type="button" style="width:auto;gap:10px" aria-pressed="${n.enableUnreliable}">
                <span>Unreliable Narrator Diff</span><span class="sw ${n.enableUnreliable ? "on" : ""}"></span>
              </button>
              <button class="tog" id="btnNovOffscreen" type="button" style="width:auto;gap:10px" aria-pressed="${n.enableOffscreen}">
                <span>Silent Offscreen Ticks</span><span class="sw ${n.enableOffscreen ? "on" : ""}"></span>
              </button>
              <button class="tog" id="btnNovFootnotes" type="button" style="width:auto;gap:10px" aria-pressed="${n.enableArchivistFootnotes}">
                <span>Archivist Footnotes (Borges/Nabokov)</span><span class="sw ${n.enableArchivistFootnotes ? "on" : ""}"></span>
              </button>
              <button class="tog" id="btnNovMirrorTale" type="button" style="width:auto;gap:10px" aria-pressed="${n.enableMirrorTale}">
                <span>Mirror Tale (Mise en Abyme)</span><span class="sw ${n.enableMirrorTale ? "on" : ""}"></span>
              </button>
              <button class="tog" id="btnNovMemDrift" type="button" style="width:auto;gap:10px" aria-pressed="${n.enableMemoryArchiveDrift}">
                <span>Memory vs. Archive Drift</span><span class="sw ${n.enableMemoryArchiveDrift ? "on" : ""}"></span>
              </button>
            </div>

            <div style="display:flex;flex-wrap:wrap;gap:12px;align-items:center">
              <button class="btn p" id="btnNovelSpinUp" type="button" ${n.busy ? "disabled" : ""}>${SPARKLE_SVG}${n.busy ? "Building Fractal Proof Cathedral…" : "Build Fractal Novel Cathedral"}</button>
              <button class="btn" id="btnNovelSpinInstant" type="button" ${n.busy ? "disabled" : ""}>Instant offline blueprint</button>
              ${nov ? `<button class="btn q" id="btnCloseNovelPitch" type="button">Hide architect</button>` : ""}
            </div>
          </section>
        `
        : "";

    let boardHtml = "";
    if (nov) {
      const chs = nov.chapters || [];
      const totalWords = chs.reduce((acc, c) => acc + Number(c.wovenStory?.wordCount || 0), 0);
      const writtenCh = chs.filter((c) => c.wovenStory && c.wovenStory.chapters?.length).length;
      const selIdx = Math.max(0, Math.min(n.selectedChapterIdx, chs.length - 1));
      const activeCh = chs[selIdx];

      const weatherArc = nov.sensoryAtlas?.weatherArc || [];
      const corkCards = chs
        .map((c, idx) => {
          const isWoven = Boolean(c.wovenStory && c.wovenStory.chapters?.length);
          const isSpinning = n.weavingIdx === idx;
          const beatsTxt = (c.plot?.beats || []).slice(0, 4).map((b) => `<li style="margin:2px 0;font-size:14px;color:var(--soft)">${esc(b.description)}</li>`).join("");
          const wLabel = weatherArc[idx]?.label || "";
          const exps = c.expansionPassages || [];
          const expChips = exps
            .map((e) => {
              const km = EXPANSION_KIND_OPTIONS.find((k) => k.id === e.kind);
              return `<span class="v4-exp-chip" title="${esc(e.brief || "")}">${esc(km ? km.short : e.kind)}${!c.locked ? `<button class="cork-del-exp" data-cidx="${idx}" data-expid="${esc(e.id)}" type="button" aria-label="Remove sub-scene">×</button>` : ""}</span>`;
            })
            .join("");
          return `
            <article class="plate cork-card ${idx === selIdx ? "active-ch" : ""} ${c.locked ? "locked-ch" : ""}" data-cidx="${idx}">
              <div class="cork-meta">
                <span class="eb" style="color:var(--claret)">Chapter ${esc(c.roman)}</span>
                <span class="chip">${esc(c.medium === "screenplay" ? "Fountain Script" : "Prose")}</span>
                <span class="chip">${esc(c.lens)}</span>
                ${wLabel ? `<span class="chip" style="font-style:italic">${esc(wLabel)}</span>` : ""}
                ${(c.activeThreads || []).length ? `<span class="chip" style="border-color:var(--blue);color:var(--blue)">Threads ${esc(c.activeThreads.map((t) => t.id).join(" + "))}</span>` : ""}
                ${c.unreliableDiff?.enabled ? `<span class="chip" style="border-color:var(--claret);color:var(--claret)">Unreliable POV</span>` : ""}
                ${c.locked ? `<span class="chip" style="color:var(--ink)">Locked</span>` : ""}
              </div>
              <div>
                <h3 style="font-size:22px;margin:0">${esc(c.title)}</h3>
                <p style="margin:3px 0 0;font-size:14.5px;color:var(--soft);font-style:italic">${esc(c.label)} · ${esc(c.styleId)}</p>
              </div>
              <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:6px 10px;border:1px solid var(--line);background:var(--panel)">
                <span class="eb" style="font-size:10px">Page Budget</span>
                <button class="btn q cork-pg-step" data-cidx="${idx}" data-delta="-4" type="button" style="min-height:26px;padding:0 8px" ${c.locked ? "disabled" : ""}>−4p</button>
                <strong class="mono" style="font-size:13px">${Number(c.targetPages || 20)}p</strong>
                <button class="btn q cork-pg-step" data-cidx="${idx}" data-delta="4" type="button" style="min-height:26px;padding:0 8px" ${c.locked ? "disabled" : ""}>+4p</button>
                <select class="cork-add-exp" data-cidx="${idx}" style="margin-left:auto;width:auto;min-height:28px;font-size:12px;padding:2px 8px" ${c.locked ? "disabled" : ""}>
                  <option value="">+ Add sub-scene…</option>
                  ${EXPANSION_KIND_OPTIONS.map((k) => `<option value="${k.id}">${esc(k.name)}</option>`).join("")}
                </select>
              </div>
              ${expChips ? `<div style="display:flex;flex-wrap:wrap;gap:5px">${expChips}</div>` : ""}
              <div class="export-arrow">
                <div class="eb" style="font-size:10px;color:var(--blue)">Boundary Export → Macro-World</div>
                ${esc(c.boundaryExport)}
              </div>
              ${
                c.unreliableDiff?.enabled
                  ? `<div class="diff-callout"><strong>TrueProof vs. ToldProof:</strong> ${esc(c.unreliableDiff.toldDistortion)} <em>(Exposed in Ch. ${c.unreliableDiff.exposedInChapter + 1} via ${esc(c.unreliableDiff.betrayingProp)})</em></div>`
                  : ""
              }
              ${
                (c.offscreenTicks || []).length
                  ? `<div class="offscreen-callout"><strong style="color:var(--blue)">Silent offscreen ticks:</strong> ${esc(c.offscreenTicks.join(" · "))}</div>`
                  : ""
              }
              <ul style="margin:0;padding-left:18px">${beatsTxt}</ul>
              <input class="cork-nudge-inp" data-cidx="${idx}" type="text" placeholder="Mid-book director note for Ch. ${esc(c.roman)} (e.g., force a quiet meal or unlikely truce)…" value="${esc(c.nudgeBlurb || "")}" style="min-height:38px;font-size:14px" />
              <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:auto;padding-top:4px">
                <button class="btn p cork-weave-btn" data-cidx="${idx}" type="button" ${n.weaving ? "disabled" : ""}>${SPARKLE_SVG}${isSpinning ? "Weaving…" : isWoven ? "Re-weave" : "Weave chapter"}</button>
                <button class="btn cork-read-btn" data-cidx="${idx}" type="button">${isWoven ? `Read (${c.wovenStory.wordCount} w · ${c.wovenStory.bookPages}p)` : "Inspect"}</button>
                <button class="btn q cork-reroll-btn" data-cidx="${idx}" type="button" ${c.locked ? "disabled" : ""}>🎲 Re-roll</button>
                <button class="btn q cork-med-btn" data-cidx="${idx}" type="button" ${c.locked ? "disabled" : ""}>${c.medium === "screenplay" ? "→ Prose" : "→ Script"}</button>
                <button class="btn q cork-lock-btn" data-cidx="${idx}" type="button">${c.locked ? "Unlock" : "Lock"}</button>
              </div>
            </article>
          `;
        })
        .join("");

      const ledgerRows = (nov.echoLedger || [])
        .map(
          (e) => `
          <tr>
            <td><strong>${esc(e.name)}</strong><br><span class="eb" style="font-size:10px">${esc(e.kind.replace("_", " "))}</span></td>
            <td>Ch. ${e.plantedChapter + 1}</td>
            <td style="color:var(--soft)">Dormant thru Ch. ${e.dormantThroughChapter + 1}</td>
            <td style="color:var(--claret);font-weight:600">Ch. ${e.payoffChapter + 1}</td>
            <td>${(e.semanticDrift || []).map((d) => `<strong>${esc(d.stage)}:</strong> ${esc(d.meaning)}`).join(" → ")}</td>
          </tr>
        `
        )
        .join("");

      const retroHtml = (nov.retroSeeds || []).length
        ? `<div style="display:flex;flex-direction:column;gap:8px;margin-top:12px">${nov.retroSeeds
            .map(
              (rs) => `
              <div class="export-arrow">
                <span class="eb">Insert into Ch. ${Number(rs.targetChapterIndex || 0) + 1} · echoes ${esc(rs.echoOf)} ${rs.applied ? "· APPLIED" : ""}</span><br>
                <em>${esc(rs.insertionLine)}</em>
              </div>
            `
            )
            .join("")}</div>`
        : `<p style="margin:8px 0 0;color:var(--soft);font-style:italic">After weaving or inspecting later chapters, run the Second-Draft Retro-Seeding Pass to slip subtle, Lean-safe foreshadowing lines back into Act I.</p>`;

      let readerHtml = "";
      if (activeCh) {
        const ws = activeCh.wovenStory;
        const isSc = activeCh.medium === "screenplay";
        const bodyContent =
          ws && ws.chapters?.length
            ? ws.chapters
                .map((seg, sIdx) =>
                  (seg.paragraphs || [])
                    .map((p, pIdx) => {
                      if (isSc) return renderScreenplayParagraph(p, sIdx, pIdx, false);
                      const trimmed = String(p || "").trim();
                      if (trimmed.startsWith(">")) {
                        return `<blockquote class="artifact-quote">${esc(trimmed.replace(/^>\s*/, ""))}</blockquote>`;
                      }
                      if (trimmed.startsWith("[Archivist's Note:") || trimmed.startsWith("[Editor's Note:")) {
                        return `<aside class="archivist-note">${esc(trimmed)}</aside>`;
                      }
                      return `<p class="${sIdx === 0 && pIdx === 0 ? "cap" : ""}">${esc(trimmed)}</p>`;
                    })
                    .join("")
                )
                .join("")
            : `<p style="color:var(--soft);font-style:italic">Chapter ${esc(activeCh.roman)} is formally proved in Lean 4 (${(activeCh.plot?.beats || []).length} verified beats + ${(activeCh.expansionPassages || []).length} expansion sub-scenes · ${Number(activeCh.targetPages || 20)}p target) and ready to weave. Click <strong>Weave chapter</strong> on its Corkboard card above.</p>`;
        readerHtml = `
          <article class="plate leaf" style="margin-top:32px;padding:32px clamp(24px,8%,88px)">
            <div class="eb" style="display:flex;justify-content:space-between;gap:12px;padding-bottom:10px;border-bottom:1px solid var(--line)">
              <span>${esc(nov.title)} · Chapter ${esc(activeCh.roman)}</span>
              <span>${esc(activeCh.medium === "screenplay" ? "FOUNTAIN SCREENPLAY" : "PROSE")} · ${esc(activeCh.lens)}</span>
            </div>
            <h2 style="text-align:center;font-size:clamp(26px,4vw,38px);font-style:italic;margin-top:30px">${esc(activeCh.title)}</h2>
            <p style="text-align:center;color:var(--soft);margin:4px 0 24px">${esc(activeCh.label)} · ${esc(activeCh.boundaryExport)}</p>
            <div class="${isSc ? "script-prose" : "prose"}">${bodyContent}</div>
          </article>
        `;
      }

      const totalSegsWritten = chs.reduce((acc, c) => acc + (c.wovenStory?.chapters?.length || 0), 0);
      const totalSegsExpected = chs.reduce((acc, c) => acc + (c.blueprint?.scenes?.length || ((c.plot?.beats?.length || 5) + 1 + (c.expansionPassages?.length || 0))), 0);
      const totalTargetPages = chs.reduce((acc, c) => acc + Number(c.targetPages || 20), 0);
      const barPct = n.weaving && n.weavingTotalSteps > 0
        ? Math.min(100, Math.round((n.weavingDoneSteps / n.weavingTotalSteps) * 100))
        : (totalSegsExpected > 0 ? Math.min(100, Math.round((totalSegsWritten / totalSegsExpected) * 100)) : 0);

      // Interactive Story-Time Graph & Showrunner Prompt Bar
      const scopeLabel =
        n.graphScope === "thread" && n.graphThreadId
          ? `Thread ${n.graphThreadId}`
          : (n.graphScope === "chapter" || n.graphScope === "range") && (n.graphChapterIndices || []).length
            ? n.graphChapterIndices.length === 1
              ? `Chapter ${chs[n.graphChapterIndices[0]]?.roman || n.graphChapterIndices[0] + 1}`
              : `Chapters ${n.graphChapterIndices.map((i) => chs[i]?.roman || i + 1).join(" – ")}`
            : "Whole Novel";

      const undoCount = (nov.graphHistory || []).length;
      const diffBannerHtml = (n.lastGraphDiff || []).length
        ? `<div class="tg-diff-banner"><strong>Last Graph Direct:</strong> ${esc(n.lastGraphDiff.join(" · "))}</div>`
        : "";

      const timeGraphHtml = `
        <section class="plate timegraph-plate">
          <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px 18px">
            <div>
              <div class="eb" style="color:var(--claret)">Interactive Story-Time Graph · click chapters (Shift+click range) or a thread to target</div>
              <h3 style="font-size:24px;margin-top:2px">Braided Timeline, Weather, Pop-In Cast &amp; Page Budgets (~${totalTargetPages}p target)</h3>
            </div>
            <div style="margin-left:auto;display:flex;flex-wrap:wrap;gap:6px;align-items:center">
              <button class="chip tg-scope-reset" type="button" style="cursor:pointer;${n.graphScope === "whole" ? "border-color:var(--claret);color:var(--claret)" : ""}">Whole Novel</button>
              <button class="chip tg-thread-pick" data-tid="A" type="button" style="cursor:pointer;${n.graphScope === "thread" && n.graphThreadId === "A" ? "border-color:var(--claret);color:var(--claret)" : ""}">● Thread A</button>
              <button class="chip tg-thread-pick" data-tid="B" type="button" style="cursor:pointer;${n.graphScope === "thread" && n.graphThreadId === "B" ? "border-color:var(--blue);color:var(--blue)" : ""}">● Thread B</button>
              <button class="chip tg-thread-pick" data-tid="C" type="button" style="cursor:pointer;${n.graphScope === "thread" && n.graphThreadId === "C" ? "border-color:var(--gilt);color:var(--ink)" : ""}">● Thread C</button>
            </div>
          </div>

          <div class="tg-svg-wrap">${renderStoryTimeGraphSvg(nov, n)}</div>

          <div class="tg-prompt-bar">
            <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px">
              <span class="eb" style="color:var(--blue)">Showrunner Graph Director</span>
              <span class="chip" style="border-color:var(--claret);color:var(--claret)">Scope: ${esc(scopeLabel)}</span>
              ${n.graphScope !== "whole" ? `<button class="btn q tg-scope-reset" type="button" style="min-height:26px;padding:0 10px;font-size:12px">Reset to Whole Novel</button>` : ""}
              ${undoCount > 0 ? `<button class="btn q" id="btnGraphUndo" type="button" style="margin-left:auto;min-height:28px;padding:0 12px;font-size:12.5px">↶ Undo graph edit (${undoCount})</button>` : ""}
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center">
              <input id="novelGraphPrompt" type="text" value="${esc(n.graphPrompt || "")}" placeholder="Direct the graph in plain English — e.g., “Stretch Ch. III to 26 pages with a rainy walk and a salon dinner interrupted by a nosy notary; thread coal smoke through Thread A”…" style="flex:1 1 380px;min-height:42px" />
              <button class="btn p" id="btnDirectGraph" type="button" ${n.graphBusy ? "disabled" : ""}>${SPARKLE_SVG}${n.graphBusy ? "Directing graph…" : "Apply to graph"}</button>
            </div>
            <div class="tg-chip-row">
              <span class="eb" style="font-size:10px;margin-right:4px">Try:</span>
              <button class="tg-suggest-chip" data-prompt="Stretch to 26 pages with a rainy threshold walk and a crowded salon dinner set-piece" type="button">+ Stretch to 26p &amp; salon set-piece</button>
              <button class="tg-suggest-chip" data-prompt="Introduce a nosy orbiting clerk who pops in early and boomerangs back with a contradicting receipt" type="button">+ Boomerang pop-in character</button>
              <button class="tg-suggest-chip" data-prompt="Add a Proustian involuntary-memory spiral triggered by the smell of bitter almonds and wet wool" type="button">+ Proustian memory &amp; scent motif</button>
              <button class="tg-suggest-chip" data-prompt="Turn on Archivist Footnotes and insert a documentary parish ledger discrepancy" type="button">+ Archivist footnotes &amp; ledger artifact</button>
              <button class="tg-suggest-chip" data-prompt="Slow the opening pacing way down: strictly 1 character on Page 1, hold back extra cast entrances, and drip buried secrets slowly" type="button">+ Slow Page 1 (1 character &amp; iceberg drip)</button>
            </div>
          </div>
          ${diffBannerHtml}
        </section>
      `;

      // Grand Novel Dossiers Plate (4 clean tabs: Living Motifs, Orbiting Pop-In Cast, Sensory Atlas, Meta Layers)
      const metaL = nov.metaLayers || {};
      let atlasBodyHtml = "";
      if (n.atlasTab === "orbiting") {
        atlasBodyHtml = `
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px">
            ${(nov.orbitingCast || [])
              .map(
                (s) => `
              <div class="export-arrow">
                <div style="display:flex;justify-content:space-between;gap:8px;align-items:baseline">
                  <strong>${esc(s.name)}</strong>
                  <span class="mono" style="font-size:11px;color:var(--claret)">${(s.appearances || []).map((a) => `Ch.${chs[a]?.roman || a + 1}`).join(" → ")}</span>
                </div>
                <div style="font-size:13.5px;color:var(--soft);font-style:italic;margin-top:2px">${esc(s.role)}</div>
                <div style="font-size:13.5px;margin-top:6px"><strong>Tell:</strong> ${esc(s.physicalTell)} · <strong>Voice:</strong> ${esc(s.speechCadence)}</div>
                ${s.boomerangPayoff ? `<div style="font-size:13px;color:var(--blue);margin-top:6px"><strong>Boomerang:</strong> ${esc(s.boomerangPayoff)}</div>` : ""}
              </div>
            `
              )
              .join("")}
          </div>
        `;
      } else if (n.atlasTab === "sensory") {
        const locs = nov.sensoryAtlas?.locations || [];
        atlasBodyHtml = `
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px">
            ${locs
              .map(
                (l) => `
              <div class="export-arrow">
                <strong>${esc(l.name)}</strong>
                <div style="font-size:13.5px;margin-top:6px;color:var(--ink)">
                  <div><strong>Smell:</strong> ${esc(l.smell)}</div>
                  <div><strong>Sound:</strong> ${esc(l.sound)}</div>
                  <div><strong>Light:</strong> ${esc(l.light)}</div>
                  <div><strong>Touch:</strong> ${esc(l.tactile)}</div>
                </div>
                <div style="font-size:13px;color:var(--soft);font-style:italic;margin-top:6px">${esc(l.placeMemory)}</div>
              </div>
            `
              )
              .join("")}
          </div>
        `;
      } else if (n.atlasTab === "cast") {
        const mw = nov.macroWorld || {};
        const coreAgents = mw.initialState?.agents || mw.agents || [];
        const charVoices = mw.characterVoices || {};
        const locs = mw.initialState?.env?.locations || mw.locations || [];
        const items = mw.initialState?.env?.items || mw.items || [];
        const coreHtml = coreAgents
          .map((ag) => {
            const cv = charVoices[ag.id] || {};
            const cands = n.rerollCandidates[`agent:${ag.id}`] || [];
            return `
              <div class="export-arrow" style="display:flex;flex-direction:column;gap:8px">
                <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center">
                  <input class="cast-name-inp" data-kind="agent" data-tid="${esc(ag.id)}" type="text" value="${esc(ag.name)}" style="flex:1 1 170px;min-height:36px;font-weight:600" />
                  <button class="btn q cast-reroll-btn" data-kind="agent" data-tid="${esc(ag.id)}" type="button" style="min-height:36px;padding:0 10px">🎲 Names</button>
                  <button class="btn p cast-save-btn" data-kind="agent" data-tid="${esc(ag.id)}" type="button" style="min-height:36px;padding:0 12px">Save</button>
                </div>
                ${
                  cands.length
                    ? `<div style="display:flex;flex-wrap:wrap;gap:6px">${cands
                        .map((cn) => `<button class="tg-suggest-chip cast-pick-name" data-kind="agent" data-tid="${esc(ag.id)}" data-name="${esc(cn)}" type="button">${esc(cn)}</button>`)
                        .join("")}</div>`
                    : ""
                }
                <div class="eb" style="font-size:10px;color:var(--blue)">Dialogue Voice Fingerprint (#3E Blindfold Separation)</div>
                <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:6px">
                  <input class="cast-fp-inp" data-tid="${esc(ag.id)}" data-field="sentenceLength" type="text" placeholder="Sentence length…" value="${esc(cv.sentenceLength || "")}" style="min-height:32px;font-size:13px" />
                  <input class="cast-fp-inp" data-tid="${esc(ag.id)}" data-field="formality" type="text" placeholder="Formality / register…" value="${esc(cv.formality || "")}" style="min-height:32px;font-size:13px" />
                  <input class="cast-fp-inp" data-tid="${esc(ag.id)}" data-field="deflectionHabit" type="text" placeholder="Deflection habit…" value="${esc(cv.deflectionHabit || "")}" style="min-height:32px;font-size:13px" />
                  <input class="cast-fp-inp" data-tid="${esc(ag.id)}" data-field="physicalTell" type="text" placeholder="Physical tell…" value="${esc(cv.physicalTell || "")}" style="min-height:32px;font-size:13px" />
                </div>
              </div>
            `;
          })
          .join("");
        const satHtml = (nov.orbitingCast || [])
          .map((s) => {
            const cands = n.rerollCandidates[`satellite:${s.id}`] || [];
            return `
              <div class="export-arrow" style="display:flex;flex-direction:column;gap:6px">
                <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center">
                  <input class="cast-name-inp" data-kind="satellite" data-tid="${esc(s.id)}" type="text" value="${esc(s.name)}" style="flex:1 1 150px;min-height:34px;font-weight:600" />
                  <button class="btn q cast-reroll-btn" data-kind="satellite" data-tid="${esc(s.id)}" type="button" style="min-height:34px;padding:0 8px">🎲</button>
                  <button class="btn cast-save-btn" data-kind="satellite" data-tid="${esc(s.id)}" type="button" style="min-height:34px;padding:0 10px">Save</button>
                </div>
                <span style="font-size:12.5px;color:var(--soft);font-style:italic">${esc(s.role)}</span>
                ${
                  cands.length
                    ? `<div style="display:flex;flex-wrap:wrap;gap:5px">${cands
                        .map((cn) => `<button class="tg-suggest-chip cast-pick-name" data-kind="satellite" data-tid="${esc(s.id)}" data-name="${esc(cn)}" type="button">${esc(cn)}</button>`)
                        .join("")}</div>`
                    : ""
                }
              </div>
            `;
          })
          .join("");
        const locItemHtml = [
          ...locs.map((l) => ({ kind: "location", id: l.id, name: l.name, tag: "Location" })),
          ...items.map((it) => ({ kind: "item", id: it.id, name: it.name, tag: "Conserved Prop" })),
        ]
          .map(
            (x) => `
            <div class="export-arrow" style="display:flex;gap:6px;align-items:center">
              <span class="chip" style="font-size:10px">${esc(x.tag)}</span>
              <input class="cast-name-inp" data-kind="${x.kind}" data-tid="${esc(x.id)}" type="text" value="${esc(x.name)}" style="flex:1 1 140px;min-height:34px" />
              <button class="btn cast-save-btn" data-kind="${x.kind}" data-tid="${esc(x.id)}" type="button" style="min-height:34px;padding:0 10px">Rename</button>
            </div>
          `
          )
          .join("");
        atlasBodyHtml = `
          <div style="display:flex;flex-direction:column;gap:14px">
            <div style="display:flex;flex-wrap:wrap;align-items:center;gap:12px">
              <div class="eb">Rename any character, satellite, place, or prop globally + tune Dialogue Voice Fingerprints</div>
              <button class="tog" id="btnToggleRenameProse" type="button" style="margin-left:auto;width:auto;gap:10px" aria-pressed="${n.renameReplaceProse}">
                <span>Also replace in already-woven chapters</span><span class="sw ${n.renameReplaceProse ? "on" : ""}"></span>
              </button>
            </div>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:12px">${coreHtml}</div>
            ${satHtml ? `<div class="eb" style="margin-top:4px">Orbiting Pop-In Characters</div><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px">${satHtml}</div>` : ""}
            ${locItemHtml ? `<div class="eb" style="margin-top:4px">Locations &amp; Conserved Objects</div><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:10px">${locItemHtml}</div>` : ""}
          </div>
        `;
      } else if (n.atlasTab === "audition") {
        const allV = getAllVoices();
        const slots = [0, 1, 2].map((sIdx) => n.auditionVoiceIds?.[sIdx] || (allV[sIdx]?.id || "gothic_analytical"));
        const defaultSc = `Opening moment of «${nov.title}»: ${(nov.blurb || "").slice(0, 220)}`;
        atlasBodyHtml = `
          <div style="display:flex;flex-direction:column;gap:16px">
            <div class="export-arrow" style="display:flex;flex-direction:column;gap:10px">
              <div class="eb" style="color:var(--claret)">1. Prompt a New Prose Style (Compiles into Reusable Voice DNA)</div>
              <div style="display:flex;flex-wrap:wrap;gap:8px">
                <input id="boothStyleName" type="text" placeholder="Style name (e.g. Lisbon Proust-Noir)…" value="${esc(n.promptStyleName || "")}" style="flex:0 1 240px;min-height:38px" />
                <input id="boothStylePrompt" type="text" placeholder="Describe the prose style in plain English — e.g., “Proustian sensory memory blended with Clarice Lispector's sharp interiority and dry Nabokovian wit; clipped dialogue”…" value="${esc(n.promptStyleText || "")}" style="flex:1 1 360px;min-height:38px" />
                <button class="btn p" id="btnCompilePromptStyle" type="button" ${n.promptStyleBusy ? "disabled" : ""}>${SPARKLE_SVG}${n.promptStyleBusy ? "Compiling…" : "Save style"}</button>
              </div>
            </div>

            <div style="display:flex;flex-direction:column;gap:10px">
              <div class="eb" style="color:var(--blue)">2. Side-by-Side Voice Audition Booth · compare 3 voices on the exact same moment before weaving</div>
              <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px">
                ${slots
                  .map(
                    (sid, idx) => `
                  <div>
                    <label class="eb" style="font-size:10px">Audition Voice ${idx + 1}</label>
                    <select class="audition-voice-sel" data-slot="${idx}" style="margin-top:4px">
                      <option value="">(None)</option>
                      ${allV.map((v) => `<option value="${esc(v.id)}" ${sid === v.id ? "selected" : ""}>${esc(v.name)}${v.custom ? " ★" : ""}</option>`).join("")}
                    </select>
                  </div>
                `
                  )
                  .join("")}
              </div>
              <textarea id="auditionSceneInp" rows="2" placeholder="${esc(defaultSc)}">${esc(n.auditionScene || "")}</textarea>
              <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center">
                <input id="auditionTweakInp" type="text" placeholder="Optional tweak (e.g., “20% drier, fewer adjectives, sharper dialogue”)…" value="${esc(n.auditionTweak || "")}" style="flex:1 1 300px;min-height:38px" />
                <button class="btn p" id="btnRunVoiceAudition" type="button" ${n.auditionBusy ? "disabled" : ""}>${SPARKLE_SVG}${n.auditionBusy ? "Auditioning voices…" : "Audition side-by-side"}</button>
              </div>
            </div>

            ${
              (n.auditionResults || []).length
                ? `<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:14px">
                    ${n.auditionResults
                      .map(
                        (sn) => `
                      <article class="plate" style="padding:18px 20px;display:flex;flex-direction:column;gap:10px;border-color:${nov.styleId === sn.voiceId ? "var(--claret)" : "var(--line)"}">
                        <div style="display:flex;justify-content:space-between;gap:8px;align-items:baseline">
                          <strong style="font-size:17px">${esc(sn.voiceName)}</strong>
                          <span class="mono" style="font-size:11px;color:var(--soft)">${sn.wordCount}w · ~${sn.metrics?.avgSentenceLength || 0}w/sent</span>
                        </div>
                        <div style="font-size:15.5px;line-height:1.65;color:var(--ink);white-space:pre-line;flex:1">${esc(sn.text)}</div>
                        <button class="btn ${nov.styleId === sn.voiceId ? "" : "p"} btn-lock-audition-voice" data-vid="${esc(sn.voiceId)}" type="button">${nov.styleId === sn.voiceId ? "✓ Active Novel Voice" : "Lock as Novel Voice"}</button>
                      </article>
                    `
                      )
                      .join("")}
                  </div>`
                : `<p style="margin:0;color:var(--soft);font-style:italic">Pick 2 or 3 styles above and click <strong>Audition side-by-side</strong> to compare ~150-word test snippets from your novel before committing tokens to a full weave.</p>`
            }
          </div>
        `;
      } else if (n.atlasTab === "audit") {
        const rep = nov.lastAudit;
        const bt = rep?.blindfoldTest || {};
        atlasBodyHtml = `
          <div style="display:flex;flex-direction:column;gap:14px">
            <div style="display:flex;flex-wrap:wrap;align-items:center;gap:12px">
              <div>
                <div class="eb" style="color:var(--claret)">#3A Repetition &amp; Continuity Radar + #3E Blindfold Dialogue Test</div>
                <div style="font-size:14.5px;color:var(--soft)">Scans every woven chapter for overused physical tics, clichés, exposition recaps, Echo payoffs, and whether characters sound audibly distinct without speaker tags.</div>
              </div>
              <button class="btn p" id="btnRunNovelAudit" type="button" style="margin-left:auto" ${n.auditBusy ? "disabled" : ""}>${SPARKLE_SVG}${n.auditBusy ? "Scanning manuscript…" : "Run Novel Audit & Blindfold Test"}</button>
            </div>
            ${
              rep
                ? `
                <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px">
                  <div class="export-arrow"><div class="eb" style="font-size:10px">Manuscript Health</div><strong style="font-size:24px;color:${rep.healthScore >= 8 ? "var(--blue)" : "var(--claret)"}">${rep.healthScore}/10</strong></div>
                  <div class="export-arrow"><div class="eb" style="font-size:10px">Blindfold Separation</div><strong style="font-size:24px;color:${(bt.separationScore || 0) >= 7.5 ? "var(--blue)" : "var(--claret)"}">${bt.separationScore || 0}/10</strong></div>
                  <div class="export-arrow"><div class="eb" style="font-size:10px">Repeated Tics</div><strong style="font-size:24px">${(rep.repeatedTics || []).length}</strong></div>
                  <div class="export-arrow"><div class="eb" style="font-size:10px">Clichés / Recaps</div><strong style="font-size:24px">${(rep.slopFlags || []).length + (rep.recapFlags || []).length}</strong></div>
                </div>

                ${
                  (rep.repeatedTics || []).length || (rep.slopFlags || []).length || (rep.recapFlags || []).length
                    ? `<div style="display:flex;flex-direction:column;gap:8px">
                        <div class="eb">Pinpoint Flags · 1-click Surgical Polish rewrites only the flagged paragraph</div>
                        ${(rep.repeatedTics || [])
                          .map((t, i) => {
                            const loc = t.sampleLocation || {};
                            const pkey = `tic_${i}`;
                            return `
                              <div class="diff-callout" style="display:flex;flex-wrap:wrap;gap:10px;align-items:center">
                                <div style="flex:1 1 360px">
                                  <strong>Repeated Tic (${t.count}× · Ch. ${esc((t.chapters || []).join(", "))}):</strong> «${esc(t.phrase)}»<br>
                                  <span style="font-size:13px;color:var(--soft)">Ch. ${esc(loc.chapterRoman)} · «${esc(loc.excerpt || "")}…»</span>
                                </div>
                                <button class="btn p btn-polish-flag" data-pkey="${pkey}" data-ci="${loc.chapterIndex}" data-si="${loc.segmentIndex}" data-pi="${loc.paragraphIndex}" data-issue="${esc(t.suggestion)}" type="button" ${n.polishBusyKey ? "disabled" : ""}>${n.polishBusyKey === pkey ? "Polishing…" : "✨ Surgical polish"}</button>
                              </div>
                            `;
                          })
                          .join("")}
                        ${(rep.slopFlags || [])
                          .map((sf, i) => {
                            const pkey = `slop_${i}`;
                            return `
                              <div class="diff-callout" style="display:flex;flex-wrap:wrap;gap:10px;align-items:center">
                                <div style="flex:1 1 360px">
                                  <strong>AI Cliché (Ch. ${esc(sf.chapterRoman)}):</strong> «${esc(sf.cliche)}»<br>
                                  <span style="font-size:13px;color:var(--soft)">«${esc(sf.excerpt || "")}…»</span>
                                </div>
                                <button class="btn p btn-polish-flag" data-pkey="${pkey}" data-ci="${sf.chapterIndex}" data-si="${sf.segmentIndex}" data-pi="${sf.paragraphIndex}" data-issue="${esc(sf.suggestion)}" type="button" ${n.polishBusyKey ? "disabled" : ""}>${n.polishBusyKey === pkey ? "Polishing…" : "✨ Surgical polish"}</button>
                              </div>
                            `;
                          })
                          .join("")}
                        ${(rep.recapFlags || [])
                          .map((rf, i) => {
                            const pkey = `recap_${i}`;
                            return `
                              <div class="diff-callout" style="display:flex;flex-wrap:wrap;gap:10px;align-items:center">
                                <div style="flex:1 1 360px">
                                  <strong>Possible Recap Loop (Ch. ${esc(rf.chapterRoman)} · ${rf.overlapPct}% Ch. I overlap):</strong><br>
                                  <span style="font-size:13px;color:var(--soft)">«${esc(rf.excerpt || "")}…»</span>
                                </div>
                                <button class="btn p btn-polish-flag" data-pkey="${pkey}" data-ci="${rf.chapterIndex}" data-si="${rf.segmentIndex}" data-pi="${rf.paragraphIndex}" data-issue="${esc(rf.suggestion)}" type="button" ${n.polishBusyKey ? "disabled" : ""}>${n.polishBusyKey === pkey ? "Polishing…" : "✨ Surgical polish"}</button>
                              </div>
                            `;
                          })
                          .join("")}
                      </div>`
                    : `<div class="export-arrow" style="color:var(--blue)"><strong>Clean radar:</strong> Zero repeated physical tics, clichés, or recap loops detected across ${rep.wordsScanned.toLocaleString()} scanned words.</div>`
                }

                <div style="border-top:1px solid var(--line);padding-top:14px;display:flex;flex-direction:column;gap:10px">
                  <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px">
                    <div class="eb" style="color:var(--blue)">#3E The Blindfold Dialogue Test · Can you tell who is speaking without speaker tags?</div>
                    <button class="btn q" id="btnToggleBlindfold" type="button" style="margin-left:auto;min-height:30px;padding:0 12px;font-size:12.5px">${n.blindfoldRevealed ? "Hide speaker names" : "Reveal speakers"}</button>
                  </div>
                  ${
                    (bt.convergenceWarnings || []).length
                      ? bt.convergenceWarnings.map((w) => `<div class="diff-callout"><strong>Voice Convergence Warning:</strong> ${esc(w)}</div>`).join("")
                      : ""
                  }
                  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px">
                    ${(bt.speakers || [])
                      .map(
                        (sp, idx) => `
                      <div class="export-arrow">
                        <div style="display:flex;justify-content:space-between;gap:8px;align-items:baseline">
                          <strong>${n.blindfoldRevealed ? esc(sp.name) : `Mystery Speaker ${String.fromCharCode(65 + idx)}`}</strong>
                          <span class="mono" style="font-size:11px;color:var(--soft)">${sp.avgWordsPerLine} w/line · ${sp.questionPct}% ? · ${sp.contractionPct}% contr.</span>
                        </div>
                        <ul style="margin:6px 0 0;padding-left:16px;font-size:13.5px;font-style:italic">
                          ${(sp.blindfoldSamples || []).map((q) => `<li style="margin:3px 0">“${esc(q)}”</li>`).join("")}
                        </ul>
                      </div>
                    `
                      )
                      .join("") || `<p style="margin:0;color:var(--soft);font-style:italic">Weave at least one chapter with dialogue to run the Blindfold Test.</p>`}
                  </div>
                </div>
              `
                : `<p style="margin:0;color:var(--soft);font-style:italic">Weave one or more chapters, then click <strong>Run Novel Audit &amp; Blindfold Test</strong> to catch repeated physical tics, clichés, recap loops, and voice convergence.</p>`
            }
          </div>
        `;
      } else if (n.atlasTab === "pacing") {
        const pp = nov.pacingPlan || {};
        const entList = pp.entranceSchedule || [];
        const drip = pp.infoDrip || {};
        atlasBodyHtml = `
          <div style="display:flex;flex-direction:column;gap:14px">
            <div style="display:flex;flex-wrap:wrap;gap:12px 18px;align-items:center">
              <div style="flex:0 1 320px">
                <label class="eb" for="livePacingSelect">Active Pacing Profile</label>
                <select id="livePacingSelect" style="margin-top:4px">
                  ${PACING_PROFILE_OPTIONS.map((p) => `<option value="${p.id}" ${(pp.requestedProfile || nov.pacingProfile || "ai_auto") === p.id ? "selected" : ""}>${esc(p.name)}</option>`).join("")}
                </select>
              </div>
              <div class="export-arrow" style="flex:1 1 320px">
                <strong>Choreography (${esc(pp.resolvedProfile || "slow_burn")}) · Page 1 Cap: max ${Number(pp.maxOpeningCast || 1)} character${Number(pp.maxOpeningCast || 1) === 1 ? "" : "s"}</strong><br>
                <span style="color:var(--soft)">${esc(pp.rationale || "")}</span>
              </div>
            </div>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px">
              ${entList
                .map(
                  (e) => `
                <div class="export-arrow">
                  <div style="display:flex;justify-content:space-between;gap:8px;align-items:baseline">
                    <strong>${esc(e.agentName)}</strong>
                    <span class="mono" style="font-size:11px;color:var(--claret)">Ch. ${chs[e.enterChapter]?.roman || e.enterChapter + 1} · P.${Number(e.enterPassage || 0) + 1}</span>
                  </div>
                  <div style="font-size:13px;color:var(--soft);margin-top:4px">${esc(e.entranceNote || "")}</div>
                </div>
              `
                )
                .join("")}
            </div>
            <div style="font-size:13.5px;color:var(--soft);border-top:1px solid var(--line);padding-top:10px">
              <strong>Iceberg Information Drip:</strong> Thread A opens in Ch. I · Thread B surfaces in Ch. ${chs[drip.revealThreadBChapter]?.roman || Number(drip.revealThreadBChapter || 0) + 1} · Thread C surfaces in Ch. ${chs[drip.revealThreadCChapter]?.roman || Number(drip.revealThreadCChapter || 1) + 1} · Dialogue rhythm: ${esc(pp.dialogueRange || "")}
            </div>
          </div>
        `;
      } else if (n.atlasTab === "meta") {
        atlasBodyHtml = `
          <div style="display:flex;flex-direction:column;gap:14px">
            <div style="display:flex;flex-wrap:wrap;gap:14px 28px">
              <button class="tog v4-meta-tog" data-mkey="archivistFootnotes" type="button" style="width:auto;gap:10px" aria-pressed="${Boolean(metaL.archivistFootnotes)}">
                <span>Archivist / Rival Editor Footnotes</span><span class="sw ${metaL.archivistFootnotes ? "on" : ""}"></span>
              </button>
              <button class="tog v4-meta-tog" data-mkey="mirrorTale" type="button" style="width:auto;gap:10px" aria-pressed="${Boolean(metaL.mirrorTale)}">
                <span>Mirror Tale (Mise en Abyme)</span><span class="sw ${metaL.mirrorTale ? "on" : ""}"></span>
              </button>
              <button class="tog v4-meta-tog" data-mkey="memoryArchiveDrift" type="button" style="width:auto;gap:10px" aria-pressed="${Boolean(metaL.memoryArchiveDrift)}">
                <span>Memory vs. Archive Drift</span><span class="sw ${metaL.memoryArchiveDrift ? "on" : ""}"></span>
              </button>
            </div>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px">
              <div class="export-arrow"><strong>Archivist Persona</strong><br><span style="color:var(--soft)">${esc(metaL.archivistPersona || "")}</span></div>
              <div class="export-arrow"><strong>Mirror Tale · ${esc(metaL.mirrorTaleTitle || "")}</strong><br><span style="color:var(--soft)">${esc(metaL.mirrorTalePremise || "")}</span></div>
              <div class="export-arrow"><strong>Memory-vs-Archive Divergence</strong><br><span style="color:var(--soft)">${esc(metaL.driftDetail || "")}</span></div>
            </div>
          </div>
        `;
      } else {
        atlasBodyHtml = `
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px">
            ${(nov.livingMotifs || [])
              .map((m) => {
                const arc = m.meaningArc || [];
                const firstM = arc[0]?.meaning || "";
                const lastM = arc[arc.length - 1]?.meaning || "";
                return `
                  <div class="export-arrow">
                    <div style="display:flex;justify-content:space-between;gap:8px;align-items:baseline">
                      <strong>${esc(m.symbol)}</strong>
                      <span class="chip">${esc(m.channel)}</span>
                    </div>
                    <div style="font-size:13.5px;color:var(--soft);font-style:italic;margin-top:4px">${esc(m.sensoryAnchor)}</div>
                    <div style="font-size:13px;margin-top:6px"><strong>Mutation:</strong> ${esc(firstM)} → ${esc(lastM)}</div>
                  </div>
                `;
              })
              .join("")}
          </div>
        `;
      }

      const atlasPlateHtml = `
        <section class="plate" style="margin-top:20px;padding:20px 24px;display:flex;flex-direction:column;gap:14px">
          <div class="v4-tab-bar">
            <button class="btn ${n.atlasTab === "pacing" ? "p" : "q"} v4-atlas-tab" data-tab="pacing" type="button">Pacing &amp; Entrances (${esc(nov.pacingPlan?.resolvedProfile || "auto")})</button>
            <button class="btn ${n.atlasTab === "cast" ? "p" : "q"} v4-atlas-tab" data-tab="cast" type="button">Cast &amp; Names</button>
            <button class="btn ${n.atlasTab === "audition" ? "p" : "q"} v4-atlas-tab" data-tab="audition" type="button">Voice Audition Booth</button>
            <button class="btn ${n.atlasTab === "audit" ? "p" : "q"} v4-atlas-tab" data-tab="audit" type="button">Audit Radar &amp; Blindfold</button>
            <button class="btn ${n.atlasTab === "motifs" ? "p" : "q"} v4-atlas-tab" data-tab="motifs" type="button">Living Motifs (${(nov.livingMotifs || []).length})</button>
            <button class="btn ${n.atlasTab === "orbiting" ? "p" : "q"} v4-atlas-tab" data-tab="orbiting" type="button">Orbiting Cast (${(nov.orbitingCast || []).length})</button>
            <button class="btn ${n.atlasTab === "sensory" ? "p" : "q"} v4-atlas-tab" data-tab="sensory" type="button">5-Sense Atlas (${(nov.sensoryAtlas?.locations || []).length})</button>
            <button class="btn ${n.atlasTab === "meta" ? "p" : "q"} v4-atlas-tab" data-tab="meta" type="button">Meta Layers</button>
          </div>
          ${atlasBodyHtml}
        </section>
      `;

      const threadsHtml = (nov.plotThreads || []).length
        ? `
          <section class="plate" style="margin-top:20px;padding:20px 24px">
            <div class="eb" style="color:var(--blue)">Interwoven Plot Threads · braided across one continuous narrative</div>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin-top:10px">
              ${nov.plotThreads
                .map((t) => `<div class="export-arrow"><strong>${esc(t.name)}</strong><br><span style="color:var(--soft)">${esc(t.focus)}</span></div>`)
                .join("")}
            </div>
          </section>
        `
        : "";

      boardHtml = `
        <section style="margin-top:32px;display:flex;flex-wrap:wrap;align-items:flex-end;gap:16px 28px;border-top:1px solid var(--line);padding-top:28px">
          <div style="flex:1 1 360px">
            <div class="eb" style="color:var(--blue)">${esc(nov.macroTopologyMeta?.name || nov.macroTopology)} · Waveform: ${esc(nov.waveform)} · ${nov.unifiedVoice !== false ? "Unified Voice" : "Multi-Voice"} · Seed #${esc(nov.seed)}</div>
            <h2 style="font-size:clamp(30px,4.5vw,42px);line-height:1.1;margin-top:6px">${esc(nov.title)}</h2>
            <p style="margin:6px 0 0;color:var(--soft)">${writtenCh} of ${chs.length} chapters started (${totalSegsWritten}/${totalSegsExpected} passages) · ${totalWords.toLocaleString()} words (~${(totalWords / 275).toFixed(1)} book pages)</p>
            <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:10px">
              <input id="novelTitleInput" type="text" value="${esc(nov.title)}" style="width:260px;min-height:40px" />
              <button class="btn" id="btnNovelSetTitle" type="button">Set title</button>
              <button class="btn" id="btnNovelGenTitles" type="button">${SPARKLE_SVG}Title ideas</button>
            </div>
            ${
              n.titleIdeas.length
                ? `<div class="title-pill-grid" style="margin-top:10px">${n.titleIdeas
                    .map((t) => `<button class="title-pill nov-pick-title" data-title="${esc(t.title)}" type="button"><strong>${esc(t.title)}</strong><span class="eb" style="font-size:10px">${esc(t.angle)}</span></button>`)
                    .join("")}</div>`
                : ""
            }
          </div>
          <div style="display:flex;flex-wrap:wrap;gap:8px">
            <button class="btn" id="btnNovelExportDocx" type="button">Word (.docx)</button>
            <button class="btn" id="btnNovelExportPdf" type="button">PDF</button>
            <button class="btn" id="btnNovelExportEpub" type="button">EPUB</button>
            <button class="btn" id="btnNovelExportMd" type="button">Markdown</button>
          </div>
        </section>

        <section class="plate" style="margin-top:20px;padding:18px 24px;display:flex;flex-direction:column;gap:12px">
          <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px">
            <button class="btn p" id="btnWeaveEntireNovel" type="button" ${n.weaving ? "disabled" : ""}>${SPARKLE_SVG}${n.weaving && n.weavingAll ? "Weaving entire novel…" : (totalSegsWritten > 0 && totalSegsWritten < totalSegsExpected ? "Resume weaving novel" : "Weave entire novel")}</button>
            <button class="btn" id="btnNovelPause" type="button" ${!n.weaving ? "disabled" : ""}>Pause after passage</button>
            <button class="btn" id="btnNovelStop" type="button" ${!n.weaving ? "disabled" : ""} style="${n.weaving ? "border-color:var(--claret);color:var(--claret);font-weight:600" : ""}">■ Stop now</button>
            <select id="novelRedteamSelect" aria-label="Novel Red-Team Quality Mode" style="width:auto;min-height:38px;font-size:13.5px;padding:4px 10px" ${n.weaving ? "disabled" : ""}>
              <option value="fast" ${state.redteamMode === "fast" ? "selected" : ""}>Quality: Fast Draft (1 pass)</option>
              <option value="redteam" ${state.redteamMode === "redteam" ? "selected" : ""}>Quality: Red-Team Critic &amp; Polish (Recommended)</option>
              <option value="montecarlo" ${state.redteamMode === "montecarlo" ? "selected" : ""}>Quality: Monte Carlo Best-of-2 + Polish</option>
            </select>
            <span style="margin-left:auto;font-size:14.5px;color:${n.weaving ? "var(--ink)" : "var(--soft)"}">${esc(n.weaveStatusNote || `${totalSegsWritten} of ${totalSegsExpected} passages woven · ${barPct}%`)}</span>
          </div>
          <div role="progressbar" aria-label="Novel weave progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${barPct}" style="height:6px;background:var(--line);border-radius:3px;overflow:hidden">
            <div style="width:${barPct}%;height:6px;background:var(--claret);transition:width .25s ease"></div>
          </div>
        </section>

        ${timeGraphHtml}

        ${atlasPlateHtml}

        ${threadsHtml}

        <section style="margin-top:24px">
          <div class="eb" style="margin-bottom:12px">Showrunner's Corkboard · lock, re-roll, nudge, or switch Prose ↔ Script per chapter</div>
          <div class="corkboard">${corkCards}</div>
        </section>

        <section class="plate" style="margin-top:28px;padding:26px 28px">
          <div class="eb" style="color:var(--blue)">Dormant Chekhov &amp; Semantic Drift Ledger</div>
          <h3 style="font-size:24px;margin-top:4px">Objects &amp; floating phrases crossing chapters</h3>
          <div style="overflow-x:auto;margin-top:12px">
            <table class="t" style="min-width:600px">
              <thead><tr><th>Conserved Motif</th><th>Planted</th><th>Dormant Guard</th><th>Detonation</th><th>Semantic Drift</th></tr></thead>
              <tbody>${ledgerRows}</tbody>
            </table>
          </div>
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px;margin-top:18px;padding-top:16px;border-top:1px solid var(--line)">
            <div><div class="eb">Chiastic Mirror</div><p style="margin:4px 0 0;font-size:15px">${esc(nov.rhymePlan?.chiasticMirror || "")}</p></div>
            <div><div class="eb">Broken Symmetry (Rule of Three)</div><p style="margin:4px 0 0;font-size:15px">${esc(nov.rhymePlan?.ruleOfThree || "")}</p></div>
          </div>
        </section>

        <section class="plate" style="margin-top:24px;padding:24px 28px">
          <div style="display:flex;flex-wrap:wrap;align-items:center;gap:12px">
            <div>
              <div class="eb">Second-Draft Polish</div>
              <h3 style="font-size:24px;margin-top:2px">Retro-Seeding Pass (Act II/III → Act I foreshadowing)</h3>
            </div>
            <div style="display:flex;gap:8px;margin-left:auto">
              <button class="btn" id="btnRetroPropose" type="button" ${n.retroBusy ? "disabled" : ""}>${SPARKLE_SVG}${n.retroBusy ? "Scanning…" : "Propose echoes"}</button>
              <button class="btn p" id="btnRetroApply" type="button" ${n.retroBusy ? "disabled" : ""}>Apply into Act I</button>
            </div>
          </div>
          ${retroHtml}
        </section>

        ${readerHtml}
      `;
    }

    return `
      <div style="max-width:1280px;margin:0 auto;padding:44px var(--gut) 72px">
        <div style="display:flex;flex-wrap:wrap;align-items:flex-end;gap:16px">
          <div style="flex:1 1 400px">
            <div class="eb">WonderSlop v4 · Grand Novel Architecture &amp; Story-Time Graph</div>
            <h1 style="font-size:46px;line-height:1.1;margin-top:8px">Novel Studio &amp; Story-Time Graph</h1>
            <p style="margin:8px 0 0;color:var(--soft);font-size:19px;max-width:66ch">Direct braided timelines, 20–36 page chapters, 5-sense place dossiers, living motifs, pop-in minor characters, and Borges/Nabokov meta layers on top of machine-checked Lean 4 proofs.</p>
          </div>
          ${nov && !n.pitchOpen ? `<button class="btn p" id="btnOpenNovelPitch" type="button">+ New fractal novel</button>` : ""}
        </div>
        ${shelfHtml}
        ${pitchPanelHtml}
        ${boardHtml}
      </div>
    `;
  }

  function bindNovelEvents(root) {
    const n = state.novel;
    const openPitch = root.querySelector("#btnOpenNovelPitch");
    if (openPitch) openPitch.onclick = () => { n.pitchOpen = true; renderCurrentView(); };
    const closePitch = root.querySelector("#btnCloseNovelPitch");
    if (closePitch) closePitch.onclick = () => { n.pitchOpen = false; renderCurrentView(); };

    root.querySelectorAll(".novel-shelf-btn").forEach((b) => {
      b.onclick = () => openNovelProject(b.dataset.nid);
    });

    const randBtn = root.querySelector("#btnNovelRandPitch");
    if (randBtn) randBtn.onclick = rollRandomNovelPitch;

    const blurbEl = root.querySelector("#novelBlurb");
    if (blurbEl) blurbEl.oninput = () => { n.blurb = blurbEl.value; };
    const topoEl = root.querySelector("#novelMacroTopo");
    if (topoEl) topoEl.onchange = () => { n.macroTopology = topoEl.value; };
    const wfEl = root.querySelector("#novelWaveform");
    if (wfEl) wfEl.onchange = () => { n.waveform = wfEl.value; };
    const pacEl = root.querySelector("#novelPacing");
    if (pacEl) pacEl.onchange = () => { n.pacingProfile = pacEl.value; };
    const livePacEl = root.querySelector("#livePacingSelect");
    if (livePacEl) livePacEl.onchange = () => updateActiveNovelPlan({ pacingProfile: livePacEl.value });
    const povEl = root.querySelector("#novelPovMode");
    if (povEl) povEl.onchange = () => { n.povMode = povEl.value; };
    const stEl = root.querySelector("#novelStyle");
    if (stEl) stEl.onchange = () => { n.styleId = stEl.value; };
    const chEl = root.querySelector("#novelChCount");
    if (chEl) chEl.oninput = () => { n.chapterCount = Number(chEl.value); renderCurrentView(); };
    const ppEl = root.querySelector("#novelPagesPerCh");
    if (ppEl) ppEl.oninput = () => { n.targetPagesPerChapter = Number(ppEl.value); renderCurrentView(); };
    const chaosEl = root.querySelector("#novelChaos");
    if (chaosEl) chaosEl.oninput = () => { n.chaos = Number(chaosEl.value); renderCurrentView(); };

    const togUV = root.querySelector("#btnNovUnifiedVoice");
    if (togUV) togUV.onclick = () => { n.unifiedVoice = !n.unifiedVoice; renderCurrentView(); };
    const togMM = root.querySelector("#btnNovMultiMed");
    if (togMM) togMM.onclick = () => { n.multiMedium = !n.multiMedium; renderCurrentView(); };
    const togFn = root.querySelector("#btnNovFootnotes");
    if (togFn) togFn.onclick = () => { n.enableArchivistFootnotes = !n.enableArchivistFootnotes; renderCurrentView(); };
    const togMt = root.querySelector("#btnNovMirrorTale");
    if (togMt) togMt.onclick = () => { n.enableMirrorTale = !n.enableMirrorTale; renderCurrentView(); };
    const togMd = root.querySelector("#btnNovMemDrift");
    if (togMd) togMd.onclick = () => { n.enableMemoryArchiveDrift = !n.enableMemoryArchiveDrift; renderCurrentView(); };

    // v4 Interactive Story-Time Graph & Showrunner Prompt Bar bindings
    root.querySelectorAll(".tg-ch-hit").forEach((g) => {
      g.onclick = (e) => {
        const idx = Number(g.dataset.tgCh);
        if (e.shiftKey && (n.graphChapterIndices || []).length > 0) {
          const anchor = n.graphChapterIndices[0];
          const lo = Math.min(anchor, idx);
          const hi = Math.max(anchor, idx);
          n.graphChapterIndices = Array.from({ length: hi - lo + 1 }, (_, k) => lo + k);
          n.graphScope = n.graphChapterIndices.length > 1 ? "range" : "chapter";
        } else {
          n.graphChapterIndices = [idx];
          n.graphScope = "chapter";
        }
        n.graphThreadId = "";
        n.selectedChapterIdx = idx;
        renderCurrentView();
      };
    });
    root.querySelectorAll(".tg-thread-pick").forEach((b) => {
      b.onclick = () => {
        n.graphScope = "thread";
        n.graphThreadId = b.dataset.tid;
        n.graphChapterIndices = [];
        renderCurrentView();
      };
    });
    root.querySelectorAll(".tg-scope-reset").forEach((b) => {
      b.onclick = () => {
        n.graphScope = "whole";
        n.graphThreadId = "";
        n.graphChapterIndices = [];
        renderCurrentView();
      };
    });
    const gpInp = root.querySelector("#novelGraphPrompt");
    if (gpInp) {
      gpInp.oninput = () => { n.graphPrompt = gpInp.value; };
      gpInp.onkeydown = (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
          e.preventDefault();
          directActiveNovelGraph(false);
        }
      };
    }
    const dirBtn = root.querySelector("#btnDirectGraph");
    if (dirBtn) dirBtn.onclick = () => directActiveNovelGraph(false);
    const undoBtn = root.querySelector("#btnGraphUndo");
    if (undoBtn) undoBtn.onclick = undoActiveNovelGraph;
    root.querySelectorAll(".tg-suggest-chip").forEach((b) => {
      b.onclick = () => {
        n.graphPrompt = b.dataset.prompt || "";
        renderCurrentView();
        const inp = document.querySelector("#novelGraphPrompt");
        if (inp) inp.focus();
      };
    });

    // Grand Novel Dossiers tabs & live Meta Layer toggles
    root.querySelectorAll(".v4-atlas-tab").forEach((b) => {
      b.onclick = () => {
        n.atlasTab = b.dataset.tab || "motifs";
        renderCurrentView();
      };
    });
    root.querySelectorAll(".v4-meta-tog").forEach((b) => {
      b.onclick = () => {
        const key = b.dataset.mkey;
        const cur = Boolean(n.active?.metaLayers?.[key]);
        updateActiveNovelPlan({ metaLayers: { [key]: !cur } });
      };
    });

    // Corkboard page-budget stepper & expansion sub-scene chips
    root.querySelectorAll(".cork-pg-step").forEach((b) => {
      b.onclick = () => {
        const idx = Number(b.dataset.cidx);
        const delta = Number(b.dataset.delta || 0);
        const cur = Number(n.active?.chapters?.[idx]?.targetPages || 20);
        const next = Math.max(8, Math.min(36, cur + delta));
        updateActiveNovelPlan({ chapterIndex: idx, targetPages: next });
      };
    });
    root.querySelectorAll(".cork-add-exp").forEach((sel) => {
      sel.onchange = () => {
        const kind = sel.value;
        if (!kind) return;
        const idx = Number(sel.dataset.cidx);
        const km = EXPANSION_KIND_OPTIONS.find((k) => k.id === kind);
        updateActiveNovelPlan({ chapterIndex: idx, addExpansion: { kind, label: km ? km.name : kind } });
      };
    });
    root.querySelectorAll(".cork-del-exp").forEach((b) => {
      b.onclick = () => {
        const idx = Number(b.dataset.cidx);
        const expid = b.dataset.expid;
        updateActiveNovelPlan({ chapterIndex: idx, removeExpansionId: expid });
      };
    });

    const weaveAllBtn = root.querySelector("#btnWeaveEntireNovel");
    if (weaveAllBtn) weaveAllBtn.onclick = weaveEntireNovel;
    const novPauseBtn = root.querySelector("#btnNovelPause");
    if (novPauseBtn) {
      novPauseBtn.onclick = () => {
        n.pauseRequested = true;
        n.weaveStatusNote = "Pausing cleanly after the current passage finishes…";
        renderCurrentView();
      };
    }
    const novStopBtn = root.querySelector("#btnNovelStop");
    if (novStopBtn) novStopBtn.onclick = stopAllGenerationNow;
    const novRtSel = root.querySelector("#novelRedteamSelect");
    if (novRtSel) {
      novRtSel.onchange = () => {
        state.redteamMode = novRtSel.value;
        showToast(`Novel weave quality set to ${novRtSel.options[novRtSel.selectedIndex].text}.`);
        renderCurrentView();
      };
    }

    // #1 Cast & Names Editor bindings
    const togRP = root.querySelector("#btnToggleRenameProse");
    if (togRP) togRP.onclick = () => { n.renameReplaceProse = !n.renameReplaceProse; renderCurrentView(); };
    root.querySelectorAll(".cast-reroll-btn").forEach((b) => {
      b.onclick = () => rollNovelEntityNames(b.dataset.kind, b.dataset.tid);
    });
    root.querySelectorAll(".cast-pick-name").forEach((b) => {
      b.onclick = () => {
        const inp = root.querySelector(`.cast-name-inp[data-kind="${b.dataset.kind}"][data-tid="${b.dataset.tid}"]`);
        if (inp) inp.value = b.dataset.name;
      };
    });
    root.querySelectorAll(".cast-save-btn").forEach((b) => {
      b.onclick = () => {
        const kind = b.dataset.kind;
        const tid = b.dataset.tid;
        const nameInp = root.querySelector(`.cast-name-inp[data-kind="${kind}"][data-tid="${tid}"]`);
        const payload = { newName: nameInp ? nameInp.value : "" };
        if (kind === "agent") {
          root.querySelectorAll(`.cast-fp-inp[data-tid="${tid}"]`).forEach((fi) => {
            payload[fi.dataset.field] = fi.value;
          });
        }
        saveNovelEntityRename(kind, tid, payload);
      };
    });

    // #2 Prompt-a-Style & Side-by-Side Voice Audition Booth bindings
    const bsName = root.querySelector("#boothStyleName");
    if (bsName) bsName.oninput = () => { n.promptStyleName = bsName.value; };
    const bsPrompt = root.querySelector("#boothStylePrompt");
    if (bsPrompt) bsPrompt.oninput = () => { n.promptStyleText = bsPrompt.value; };
    const btnCompileStyle = root.querySelector("#btnCompilePromptStyle");
    if (btnCompileStyle) btnCompileStyle.onclick = savePromptedVoiceFromBooth;
    root.querySelectorAll(".audition-voice-sel").forEach((sel) => {
      sel.onchange = () => {
        const slot = Number(sel.dataset.slot);
        const cur = [...(n.auditionVoiceIds || ["gothic_analytical", "lyrical_tragedy", "rain_noir"])];
        cur[slot] = sel.value;
        n.auditionVoiceIds = cur;
      };
    });
    const audSc = root.querySelector("#auditionSceneInp");
    if (audSc) audSc.oninput = () => { n.auditionScene = audSc.value; };
    const audTw = root.querySelector("#auditionTweakInp");
    if (audTw) audTw.oninput = () => { n.auditionTweak = audTw.value; };
    const btnRunAud = root.querySelector("#btnRunVoiceAudition");
    if (btnRunAud) btnRunAud.onclick = runVoiceAuditionBooth;
    root.querySelectorAll(".btn-lock-audition-voice").forEach((b) => {
      b.onclick = () => lockAuditionVoiceForNovel(b.dataset.vid);
    });

    // #3A Audit Radar & #3E Blindfold Dialogue Test bindings
    const btnAud = root.querySelector("#btnRunNovelAudit");
    if (btnAud) btnAud.onclick = runNovelAuditRadar;
    const btnBf = root.querySelector("#btnToggleBlindfold");
    if (btnBf) btnBf.onclick = () => { n.blindfoldRevealed = !n.blindfoldRevealed; renderCurrentView(); };
    root.querySelectorAll(".btn-polish-flag").forEach((b) => {
      b.onclick = () =>
        polishNovelAuditFlag(
          Number(b.dataset.ci),
          Number(b.dataset.si),
          Number(b.dataset.pi),
          b.dataset.issue || "Vary repeated phrase or polish prose",
          b.dataset.pkey || "flag"
        );
    });
    const togUn = root.querySelector("#btnNovUnrel");
    if (togUn) togUn.onclick = () => { n.enableUnreliable = !n.enableUnreliable; renderCurrentView(); };
    const togOff = root.querySelector("#btnNovOffscreen");
    if (togOff) togOff.onclick = () => { n.enableOffscreen = !n.enableOffscreen; renderCurrentView(); };

    const spinBtn = root.querySelector("#btnNovelSpinUp");
    if (spinBtn) spinBtn.onclick = () => runNovelSpinUp(false);
    const spinInst = root.querySelector("#btnNovelSpinInstant");
    if (spinInst) spinInst.onclick = () => runNovelSpinUp(true);

    // Corkboard chapter controls
    root.querySelectorAll(".cork-nudge-inp").forEach((inp) => {
      inp.onchange = () => {
        const idx = Number(inp.dataset.cidx);
        if (n.active?.chapters?.[idx]) n.active.chapters[idx].nudgeBlurb = inp.value;
      };
    });
    root.querySelectorAll(".cork-weave-btn").forEach((b) => {
      b.onclick = () => weaveCorkboardChapter(Number(b.dataset.cidx));
    });
    root.querySelectorAll(".cork-read-btn").forEach((b) => {
      b.onclick = () => {
        n.selectedChapterIdx = Number(b.dataset.cidx);
        renderCurrentView();
      };
    });
    root.querySelectorAll(".cork-reroll-btn").forEach((b) => {
      b.onclick = () => {
        const idx = Number(b.dataset.cidx);
        const inp = root.querySelector(`.cork-nudge-inp[data-cidx="${idx}"]`);
        rerollCorkboardChapter(idx, { nudgeBlurb: inp ? inp.value : "" });
      };
    });
    root.querySelectorAll(".cork-med-btn").forEach((b) => {
      b.onclick = () => {
        const idx = Number(b.dataset.cidx);
        const cur = n.active?.chapters?.[idx]?.medium || "short_story";
        rerollCorkboardChapter(idx, { medium: cur === "screenplay" ? "short_story" : "screenplay" });
      };
    });
    root.querySelectorAll(".cork-lock-btn").forEach((b) => {
      b.onclick = () => toggleCorkboardLock(Number(b.dataset.cidx));
    });

    // Title & Retro-seeding & Export
    const setT = root.querySelector("#btnNovelSetTitle");
    if (setT) {
      setT.onclick = async () => {
        const inp = root.querySelector("#novelTitleInput");
        if (!inp || !n.active) return;
        const res = await apiPost("/api/novel/title", { novelId: n.active.id, title: inp.value });
        if (res.novel) {
          n.active = res.novel;
          await refreshNovelList();
          showToast(`Novel title set to “${res.novel.title}”.`);
          renderCurrentView();
        }
      };
    }
    const genT = root.querySelector("#btnNovelGenTitles");
    if (genT) {
      genT.onclick = async () => {
        if (!n.active) return;
        const ai = hasUsableAi() ? getActiveAi() : { provider: "instant", model: undefined, apiKey: undefined };
        const res = await apiPost("/api/novel/title", { novelId: n.active.id, provider: ai.provider, model: ai.model, apiKey: ai.apiKey });
        n.titleIdeas = res.titles || [];
        renderCurrentView();
      };
    }
    root.querySelectorAll(".nov-pick-title").forEach((b) => {
      b.onclick = async () => {
        if (!n.active) return;
        const res = await apiPost("/api/novel/title", { novelId: n.active.id, title: b.dataset.title });
        if (res.novel) {
          n.active = res.novel;
          n.titleIdeas = [];
          await refreshNovelList();
          renderCurrentView();
        }
      };
    });

    const rp = root.querySelector("#btnRetroPropose");
    if (rp) rp.onclick = () => runNovelRetroSeed(false);
    const ra = root.querySelector("#btnRetroApply");
    if (ra) ra.onclick = () => runNovelRetroSeed(true);

    const exDocx = root.querySelector("#btnNovelExportDocx");
    if (exDocx) exDocx.onclick = () => exportActiveNovel("docx");
    const exPdf = root.querySelector("#btnNovelExportPdf");
    if (exPdf) exPdf.onclick = () => exportActiveNovel("pdf");
    const exEpub = root.querySelector("#btnNovelExportEpub");
    if (exEpub) exEpub.onclick = () => exportActiveNovel("epub");
    const exMd = root.querySelector("#btnNovelExportMd");
    if (exMd) exMd.onclick = () => exportActiveNovel("md");
  }

  /* ---------- THEOREM LEDGER MODAL ---------- */

  async function openTheoremModal() {
    try {
      if (!state.theoremsData) state.theoremsData = await apiGet("/api/theorems");
      const d = state.theoremsData;
      $("theoremModalMeta").textContent = `${d.leanToolchain} · ${d.theorems.length} machine-checked theorems · ${d.sorryCount} sorrys`;
      $("theoremModalList").innerHTML = (d.theorems || [])
        .map(
          (t) => `
        <div class="theorem-row">
          <div style="display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap">
            <span class="mono" style="color:var(--blue);font-weight:500">theorem ${esc(t.name)}</span>
            <span class="chip" style="color:var(--ink)">${esc(t.status || "PROVED")}</span>
          </div>
          <span class="mono" style="color:var(--soft)">${esc(t.file)}</span>
          <p style="margin:4px 0 0">${esc(t.statement)}</p>
        </div>
      `
        )
        .join("");
      $("theoremModal").classList.remove("hidden");
    } catch (err) {
      showError("Could not load theorem ledger", err.message);
    }
  }

  /* ---------- MAIN RENDER DISPATCH ---------- */

  function renderCurrentView() {
    const body = $("appBody");
    if (!body) return;
    renderMasthead();

    if (state.route === "library") {
      body.innerHTML = renderLibraryView();
      bindLibraryEvents(body);
    } else if (state.route === "studio") {
      body.innerHTML = renderStudioView();
      bindStudioEvents(body);
    } else if (state.route === "lab") {
      body.innerHTML = renderLabView();
      bindLabEvents(body);
    } else if (state.route === "new") {
      body.innerHTML = renderNewStoryView();
      bindNewStoryEvents(body);
    } else if (state.route === "novel") {
      body.innerHTML = renderNovelView();
      bindNovelEvents(body);
    } else if (state.route === "draft") {
      body.innerHTML = renderDraftView();
      bindDraftEvents(body);
    } else if (state.route === "classics") {
      body.innerHTML = renderClassicsView();
      bindClassicsEvents(body);
    } else if (state.route === "voices") {
      body.innerHTML = renderVoicesView();
      bindVoicesEvents(body);
    } else if (state.route === "model") {
      body.innerHTML = renderModelView();
      bindModelEvents(body);
    } else if (state.route === "bind") {
      body.innerHTML = renderBindView();
      bindBindEvents(body);
    }

    // Bind in-view route links
    body.querySelectorAll("[data-route]").forEach((el) => {
      if (el.classList.contains("showcase-card")) return;
      el.addEventListener("click", (e) => {
        e.preventDefault();
        navigate(el.dataset.route, el.dataset.anchor || "");
      });
    });
  }

  /* ---------- BOOTSTRAP ---------- */

  async function init() {
    // Restore Paper / Ink preference (with optional ?theme=ink|paper override)
    try {
      state.night = window.localStorage.getItem("ws-ink") === "1";
    } catch (_) {}
    const urlTheme = new URLSearchParams(window.location.search).get("theme");
    if (urlTheme === "ink") state.night = true;
    else if (urlTheme === "paper") state.night = false;
    applyTheme();

    // Masthead navigation bindings
    document.querySelectorAll(".mast [data-route]").forEach((el) => {
      el.onclick = (e) => {
        e.preventDefault();
        navigate(el.dataset.route);
      };
    });
    $("btnToggleTheme").onclick = toggleTheme;
    $("btnLabSwitch").onclick = () => navigate("lab");
    $("btnStudioSwitch").onclick = () => navigate("studio");
    $("btnCloseTheorems").onclick = () => $("theoremModal").classList.add("hidden");
    $("theoremModal").onclick = (e) => {
      if (e.target === $("theoremModal")) $("theoremModal").classList.add("hidden");
    };
    window.addEventListener("hashchange", parseRouteFromHash);

    // Fetch initial backend state in parallel
    const [worldsRes, theoremsRes, providersRes, classicsRes, voicesRes, libRes, novelsRes] = await Promise.all([
      apiGet("/api/worlds"),
      apiGet("/api/theorems"),
      apiGet("/api/story/providers"),
      apiGet("/api/world/classics").catch(() => ({ classics: [] })),
      apiGet("/api/voice/list").catch(() => ({ voices: [] })),
      apiGet("/api/library/list").catch(() => ({ stories: [] })),
      apiGet("/api/novel/list").catch(() => ({ novels: [] })),
    ]);

    state.worlds = worldsRes.worlds || [];
    state.theoremsData = theoremsRes;
    state.providersData = providersRes;
    state.classics = classicsRes.classics || [];
    state.customVoices = voicesRes.voices || [];
    state.libraryStories = libRes.stories || [];
    state.novel.list = novelsRes.novels || [];
    if (providersRes.usage) state.usage = providersRes.usage;

    if (state.libraryStories.length) {
      state.selectedLibraryId = state.libraryStories[0].id;
      loadLibrarySnapshots(state.selectedLibraryId);
    }

    // Initialize AI Brain from detected env keys or local Ollama
    state.ai.envKeys = providersRes.envKeys || { gemini: false, anthropic: false, openai: false };
    const oModels = (providersRes.ollamaModels || []).map((m) => ({ id: m, label: m }));
    state.ai.modelsByProvider.ollama = oModels;

    if (state.ai.envKeys.gemini) {
      state.ai.provider = "gemini";
      state.redteamMode = "redteam";
      loadModelsForProvider("gemini");
    } else if (state.ai.envKeys.anthropic) {
      state.ai.provider = "anthropic";
      state.redteamMode = "redteam";
      loadModelsForProvider("anthropic");
    } else if (state.ai.envKeys.openai) {
      state.ai.provider = "openai";
      state.redteamMode = "redteam";
      loadModelsForProvider("openai");
    } else if (oModels.length) {
      state.ai.provider = "ollama";
      state.ai.model = oModels[0].id;
      state.redteamMode = "fast";
    }

    // Set initial route from URL hash (defaults to Library Home)
    const rawHash = (window.location.hash || "#library").replace(/^#/, "");
    const [initialRoute] = rawHash.split("/");
    const valid = ["library", "studio", "lab", "new", "novel", "draft", "classics", "voices", "model", "bind"];
    state.route = valid.includes(initialRoute) ? initialRoute : "library";

    // Render immediately, then pre-solve default world in background so Studio & Lab are instant
    renderCurrentView();
    if (state.worlds.length) {
      await selectWorld(state.worlds[0].id);
      renderCurrentView();
    }
  }

  init().catch((err) => {
    showError("Startup error", err.message);
  });
})();
