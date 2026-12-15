"""Wonder Engine Story Director — Blurb-to-Pipes Spin-Up Engine, Random Scenario Generator & Title Maker.

Turns a single casual natural-language blurb (or a "Surprise Me" dice roll) into a coordinated
Production Spec that drives EVERY pipe in WonderSlop:
  1. World Architect Pipe (variable cast 2-7, topology: bottle/ensemble/journey/hub/split, imagery palette, voice cadences)
  2. Lean 4 Stochastic Solver Pipe (dramatic lens, chaos temperature, seed, depth 4-10, required beat nudges)
  3. Framing & Camera Pipe (opening/ending grammar, room-scoped camera, POV/Voice auto-sync)
  4. Medium Pipe (literary short story up to 36 book pages OR dialogue/cue-heavy Fountain screenplay)
  5. Title Maker Pipe (generate 6 evocative titles or lock in your own custom title)
"""

from __future__ import annotations

import json
import os
import random
import re
import time
from typing import Any, Dict, List, Optional

from ai_providers import DEFAULT_GEMINI_MODEL, call_anthropic_text, call_gemini_text, https_json_request
from lean_bridge import solve_world
from world_architect import _extract_json_block, conjure_world, save_custom_world

DRAMATIC_LENSES = [
    {"id": "balanced", "name": "Balanced Emergent", "desc": "Organic mix of collisions, reversals, secrets, and payoffs."},
    {"id": "farce", "name": "Comedy of Errors / Farce", "desc": "Misreads, eavesdropping, hidden objects, rapid room collisions, and public blowouts."},
    {"id": "ensemble", "name": "Ensemble Collision", "desc": "Crowded room confrontations, sudden alliances, public exposures, and reconciliations."},
    {"id": "heist", "name": "Heist & Caper", "desc": "Covert theft, swaps, stashed caches, sabotage, and double-crosses."},
    {"id": "paranoia", "name": "Slow-Burn Paranoia", "desc": "Eavesdropping, 2nd-order suspicion, blackmail, and creeping dread."},
    {"id": "tragedy", "name": "High Tragedy", "desc": "Colliding vows, defied laws, betrayal, anagnorisis, and formal aporia."},
    {"id": "redemption", "name": "Mercy & Reconciliation", "desc": "Confessions, voluntary handoffs, unlikely alliances, and forgiveness."},
    {"id": "absurdist", "name": "Absurdist Catalyst", "desc": "Unforeseen world shocks, comic misreads, sabotage, and frame-breaking reframes."},
]

STAGE_TOPOLOGIES = [
    {"id": "auto", "name": "Auto (Match Blurb)", "desc": "Pick the spatial geometry that best serves the premise."},
    {"id": "bottle", "name": "Bottle Episode (1 Room)", "desc": "2–4 characters trapped face-to-face in one pressure-cooker space."},
    {"id": "ensemble", "name": "Crowded Ensemble", "desc": "5–7 characters colliding in a shared gathering space + side rooms."},
    {"id": "journey", "name": "Linear Journey / Voyage", "desc": "4 connected stops, train cars, or stages along a route."},
    {"id": "hub", "name": "Hub & Spokes", "desc": "Central crossroads opening onto 3 distinct adjacent spaces."},
    {"id": "split", "name": "Split-Stage Parallel", "desc": "Asymmetric groupings across connected locations."},
]

OPENING_MODES = [
    {"id": "in_medias_res", "name": "In Medias Res (Drop Right In)", "desc": "Skip the setup tour; start inside Beat 1 mid-action."},
    {"id": "cold_dialogue", "name": "Cold Dialogue Open", "desc": "Open on a sharp spoken exchange before explaining anything."},
    {"id": "image_hook", "name": "Single-Image Hook", "desc": "Open on one vivid physical object, sound, or sensory detail."},
    {"id": "artifact", "name": "Found Artifact / Dispatch", "desc": "Open with a brief voicemail, receipt, memo, or dispatch."},
    {"id": "prologue", "name": "Classic Prologue", "desc": "Traditional atmospheric setup beat before Beat 1."},
]

ENDING_MODES = [
    {"id": "smash_cut", "name": "Smash Cut", "desc": "Cut immediately on the final beat's turn—no tidy epilogue."},
    {"id": "quiet_aftermath", "name": "Quiet Aftermath", "desc": "A spare single-room beat letting the emotional dust settle."},
    {"id": "ironic_echo", "name": "Ironic Echo", "desc": "Callback to an opening image or line, now inverted."},
    {"id": "open_aporia", "name": "Open Aporia", "desc": "Stop on an unanswered look, door, or impossible choice."},
    {"id": "coda", "name": "Classic Coda", "desc": "Full epilogue crystallizing the final state."},
]

CAMERA_MODES = [
    {"id": "active_room", "name": "Active Scene Only (No Roll-Call)", "desc": "Stay strictly inside the room where the beat happens—no 'meanwhile across town' tours."},
    {"id": "focalizer", "name": "Single POV Lens", "desc": "Locked to one character's knowledge and physical presence."},
    {"id": "ensemble_cut", "name": "Cinematic Cross-Cut", "desc": "Focused scene with at most one sharp visual cut when another room directly interrupts."},
]

# Combinatorial Random Scenario Engine (millions of distinct scenarios!)
_RANDOM_SETTINGS = [
    "a stalled 1974 sleeper train trapped in an Alpine tunnel",
    "a bankrupt 24-hour laundromat during a Gulf Coast hurricane",
    "the back kitchen of a Michelin-starred restaurant twenty minutes before a critic arrives",
    "a cramped Antarctic weather station on the last day of winter darkness",
    "an all-night probate reading inside a flooded Victorian conservatory",
    "a luxury orbital shuttle whose gravity stabilizer keeps glitching every four minutes",
    "a fluorescent-lit county fair butter-sculpture pavilion at 2 a.m.",
    "a chaotic family wedding rehearsal dinner in a noisy Brooklyn trattoria",
    "a sunken Cold War submarine converted into an illicit jazz club",
    "a sun-baked desert motel pool where three strangers accidentally checked into the same room",
    "a medieval Venetian glassblowing workshop on the night of a plague quarantine",
    "a small-town public-access TV studio during a live telethon going off the rails",
    "the VIP green room of a fading rock band ten minutes before their reunion encore",
    "a misty ferry crossing from Ocracoke Island with the engine idling dead in the fog",
    "an underground botanical seed vault during an unscheduled international audit",
    "a crowded Tokyo izakaya tucked under vibrating commuter train tracks",
    "a dusty Midwestern auction house moments before an estate safe is cracked open",
    "a high-altitude mountain cable car stopped mid-span above a pine valley",
    "the night shift of a municipal lost-and-found depot",
    "a sweltering Rome soundstage in 1966 where the director has vanished mid-shoot",
]

_RANDOM_CONFLICTS = [
    "someone swapped a priceless heirloom for a glaringly obvious counterfeit and nobody will admit which bag it is in",
    "an old debt comes due at the exact moment two bitter rivals realize they need each other's alibi",
    "a misheard remark through a thin wall sets off a chain reaction of frantic cover-ups and wrong accusations",
    "a mysterious envelope addressed to the wrong guest exposes a decade-old pact everyone swore was buried",
    "the one person trying to keep the peace accidentally triggers the very scandal they were hired to prevent",
    "an unexpected stranger walks in carrying proof that the person in charge isn't who they claim to be",
    "three people are each secretly trying to hand off the same incriminating object before midnight",
    "a sudden mechanical failure forces an estranged family to bargain over the single honest secret in the room",
    "an overconfident con artist gets outmaneuvered by the quietest employee on the payroll",
    "two people trying to confess completely different sins accidentally talk past each other for an hour",
    "a stolen prize dog, a forged signature, and a locked briefcase keep changing hands behind everyone's back",
    "the junior apprentice discovers the master's greatest triumph was actually a fluke—and the client is listening",
]

_RANDOM_TONES_FICTION = [
    "dry Raymond Carver realism with razor-sharp everyday dialogue",
    "deadpan Coen-brothers escalation where smart people make terrible decisions",
    "warm, bittersweet Chekhovian comedy with vivid physical textures",
    "taut neo-noir momentum with neon reflections and clipped exchanges",
    "playful Nabokovian wit full of tactile oddities and unreliable glances",
    "spare, high-voltage Hemingway minimalism where everything important sits underneath the conversation",
]

_RANDOM_TONES_SCREENPLAY = [
    "rapid-fire Sorkin/Mamet dialogue with overlapping interruptions and sharp prop cues",
    "deadpan Coen Brothers dark comedy with crisp visual match-cuts and loaded pauses",
    "taut Harold Pinter chamber drama built on unspoken threats, eye-lines, and sudden silences",
    "Billy Wilder screwball timing with fast entrances, slamming doors, and ticking visual gags",
]


def generate_random_scenario_blurb(
    medium: str = "short_story",
    seed: Optional[int] = None,
) -> Dict[str, Any]:
    """Rolls a wildly fresh, non-repetitive scenario blurb + matching pipe settings."""
    rng = random.Random(seed if seed is not None else int(time.time() * 1000) % 999983)
    setting = rng.choice(_RANDOM_SETTINGS)
    conflict = rng.choice(_RANDOM_CONFLICTS)
    topo = rng.choice(["bottle", "ensemble", "journey", "hub", "split"])
    lens = rng.choice(["farce", "ensemble", "heist", "paranoia", "tragedy", "redemption", "absurdist"])
    opening = rng.choice(["in_medias_res", "cold_dialogue", "image_hook", "artifact"])
    ending = rng.choice(["smash_cut", "quiet_aftermath", "ironic_echo", "open_aporia"])
    cast_n = rng.choice([3, 4, 5, 6]) if topo != "bottle" else rng.choice([2, 3, 4])
    tone = rng.choice(_RANDOM_TONES_SCREENPLAY if medium == "screenplay" else _RANDOM_TONES_FICTION)
    chaos = rng.randint(45, 85)
    roll_seed = rng.randint(100, 99999)

    blurb = (
        f"A {cast_n}-character {lens} set in {setting}, where {conflict}. "
        f"Play it with {tone}. Open with {opening.replace('_', ' ')} energy and land on a {ending.replace('_', ' ')}."
    )
    return {
        "blurb": blurb,
        "medium": medium,
        "topology": topo,
        "lens": lens,
        "openingMode": opening,
        "endingMode": ending,
        "cameraMode": "active_room",
        "chaos": chaos,
        "seed": roll_seed,
    }


def _heuristic_parse_blurb(blurb: str, overrides: Dict[str, Any]) -> Dict[str, Any]:
    low = (blurb or "").lower()

    # Medium detection
    medium = str(overrides.get("medium") or "").strip().lower()
    if medium not in ("short_story", "screenplay"):
        if any(k in low for k in ("screenplay", "script", "fountain", "dialogue-heavy", "stage play", "teleplay", "short film", "movie scene", "slugline")):
            medium = "screenplay"
        else:
            medium = "short_story"

    # Dramatic lens detection
    lens = str(overrides.get("lens") or "").strip().lower()
    if lens not in {x["id"] for x in DRAMATIC_LENSES} or lens == "auto":
        if any(k in low for k in ("comedy", "farce", "funny", "hilarious", "misunderstanding", "screwball", "satire", "chaotic", "errors")):
            lens = "farce"
        elif any(k in low for k in ("heist", "caper", "steal", "stolen", "con artist", "vault", "smuggl", "grift")):
            lens = "heist"
        elif any(k in low for k in ("dinner party", "wedding", "ensemble", "family", "courtroom", "reunion", "crowded", "boardroom")):
            lens = "ensemble"
        elif any(k in low for k in ("paranoi", "spy", "surveillance", "stalk", "eavesdrop", "conspiracy", "blackmail", "noir")):
            lens = "paranoia"
        elif any(k in low for k in ("forgiv", "mercy", "redeem", "reconcil", "heal", "warm", "heartfelt", "truce")):
            lens = "redemption"
        elif any(k in low for k in ("absurd", "surreal", "weird", "bizarre", "kafka", "fever dream", "glitch", "lizard")):
            lens = "absurdist"
        elif any(k in low for k in ("traged", "doom", "fatal", "myth", "curse", "oath", "vengeance")):
            lens = "tragedy"
        else:
            lens = "balanced"

    # Topology detection
    topology = str(overrides.get("topology") or "").strip().lower()
    if topology not in ("bottle", "ensemble", "journey", "hub", "split"):
        if any(k in low for k in ("bottle", "one room", "single room", "elevator", "trapped in", "interrogation room", "cable car", "two-hander", "2-character")):
            topology = "bottle"
        elif any(k in low for k in ("dinner", "party", "wedding", "ensemble", "5-character", "6-character", "7-character", "courtroom", "crowded", "family")):
            topology = "ensemble"
        elif any(k in low for k in ("train", "road", "voyage", "ferry", "ship", "journey", "cars", "stops", "cross-country")):
            topology = "journey"
        elif any(k in low for k in ("hotel", "motel", "station", "house", "mansion", "lobby", "hub", "workshop")):
            topology = "hub"
        else:
            topology = "auto"

    # Opening mode detection
    opening = str(overrides.get("openingMode") or "").strip().lower()
    if opening not in {x["id"] for x in OPENING_MODES}:
        if any(k in low for k in ("cold dialogue", "mid-argument", "open on dialogue", "start talking", "starts with an argument")):
            opening = "cold_dialogue"
        elif any(k in low for k in ("letter", "voicemail", "memo", "transcript", "artifact", "dispatch", "epistolary")):
            opening = "artifact"
        elif any(k in low for k in ("image hook", "single image", "close-up", "open on an object")):
            opening = "image_hook"
        elif any(k in low for k in ("classic prologue", "slow setup")):
            opening = "prologue"
        else:
            opening = "cold_dialogue" if medium == "screenplay" else "in_medias_res"

    # Ending mode detection
    ending = str(overrides.get("endingMode") or "").strip().lower()
    if ending not in {x["id"] for x in ENDING_MODES}:
        if any(k in low for k in ("smash cut", "abrupt", "cut to black", "cliffhanger", "sudden cut")):
            ending = "smash_cut"
        elif any(k in low for k in ("ironic echo", "callback", "full circle")):
            ending = "ironic_echo"
        elif any(k in low for k in ("open ending", "unanswered", "ambiguous", "aporia")):
            ending = "open_aporia"
        elif any(k in low for k in ("classic coda", "epilogue")):
            ending = "coda"
        else:
            ending = "smash_cut" if medium == "screenplay" else "quiet_aftermath"

    # Camera mode
    camera = str(overrides.get("cameraMode") or "").strip().lower()
    if camera not in {x["id"] for x in CAMERA_MODES}:
        camera = "active_room"

    # Required Lean beat nudges extracted from blurb
    req: List[str] = list(overrides.get("requireKinds") or [])
    nudge_map = [
        (("alliance", "team up", "pact", "truce"), "forgePact"),
        (("forgiv", "reconcil", "make up"), "forgive"),
        (("misunderstand", "wrong conclusion", "comedy of errors", "misread"), "misread"),
        (("eavesdrop", "overhear", "listening at the door", "thin wall"), "eavesdrop"),
        (("blowout", "public", "expose everyone", "scandal", "dinner table"), "exposePublicly"),
        (("steal", "stolen", "pickpocket", "heist", "lift"), "steal"),
        (("blackmail", "extort", "leverage"), "blackmail"),
        (("storm", "power out", "blackout", "sudden arrival", "catalyst", "stranger walks in"), "catalyst"),
        (("sabotag", "destroy", "ruin"), "sabotage"),
        (("summon", "barges in", "walks in", "bring everyone"), "summon"),
        (("gift", "hand over", "give away", "sacrifice"), "give"),
        (("tempt", "seduc", "lure", "bribe"), "tempt"),
    ]
    for keys, kind in nudge_map:
        if any(k in low for k in keys) and kind not in req:
            req.append(kind)
    req = req[:3]

    # Target pages (supports 5 to 36 book pages!)
    target_pages = int(overrides.get("targetPages") or 0)
    if target_pages <= 0:
        m = re.search(r"(\d{1,2})\s*(?:book\s*)?pages?", low)
        if m:
            target_pages = int(m.group(1))
        else:
            target_pages = 12 if medium == "screenplay" else 10
    target_pages = max(5, min(36, target_pages))

    # Depth scales naturally with targetPages (up to 10 beats for 24-36 page novelettes/scripts!)
    depth = int(overrides.get("depth") or 0)
    if depth <= 0:
        if target_pages >= 26:
            depth = 9
        elif target_pages >= 18:
            depth = 7
        elif target_pages >= 12:
            depth = 6
        else:
            depth = 5
    depth = max(3, min(10, depth))

    # Chaos & seed
    chaos = overrides.get("chaos")
    if chaos is None or chaos == "":
        if any(k in low for k in ("wild", "chaotic", "unpredictable", "unforeseen", "crazy", "random", "surprise")):
            chaos = 72
        elif any(k in low for k in ("tight", "strict", "controlled", "classic")):
            chaos = 20
        else:
            chaos = 45
    chaos = max(0, min(100, int(chaos)))

    seed = int(overrides.get("seed") or 0)
    if seed <= 0:
        seed = random.randint(101, 999999)

    # Style / Voice selection
    style_id = str(overrides.get("styleId") or "").strip()
    if not style_id:
        if medium == "screenplay":
            if any(k in low for k in ("sorkin", "mamet", "rapid", "fast", "walk-and-talk", "argument")):
                style_id = "screenplay_sorkin"
            elif any(k in low for k in ("coen", "deadpan", "dark comedy", "farce", "absurd")):
                style_id = "screenplay_coen"
            elif any(k in low for k in ("pinter", "bergman", "silence", "dread", "paranoia", "tragedy")):
                style_id = "screenplay_pinter"
            else:
                style_id = "screenplay_wilder" if lens in ("farce", "heist", "ensemble") else "screenplay_coen"
        else:
            if any(k in low for k in ("carver", "hemingway", "raw", "minimal", "sparse", "realistic")):
                style_id = "raw_minimalist"
            elif any(k in low for k in ("satire", "witty", "funny", "comedy", "farce", "sharp", "playful")):
                style_id = "witty_satire"
            elif any(k in low for k in ("noir", "rain", "chandler", "detective", "neon")):
                style_id = "rain_noir"
            elif any(k in low for k in ("traged", "myth", "poetic", "lyrical", "ancient")):
                style_id = "lyrical_tragedy"
            elif any(k in low for k in ("gothic", "borges", "poe", "labyrinth")):
                style_id = "gothic_analytical"
            else:
                style_id = "raw_minimalist" if lens in ("ensemble", "redemption") else "witty_satire" if lens in ("farce", "absurdist") else "calvino_modernist"

    # POV / Focalizer preference
    focalizer_pref = str(overrides.get("focalizer") or "").strip()
    if not focalizer_pref:
        if any(k in low for k in ("first person", "first-person", "limited pov", "through the eyes of", "pov through", "memoir", "unreliable narrator")):
            focalizer_pref = "limited_auto"
        elif medium == "screenplay":
            focalizer_pref = "omniscient"
        else:
            # Default to active_room or limited so we don't fall back to 3-room drone tours!
            focalizer_pref = "omniscient"

    return {
        "blurb": blurb,
        "medium": medium,
        "topology": topology,
        "lens": lens,
        "openingMode": opening,
        "endingMode": ending,
        "cameraMode": camera,
        "styleId": style_id,
        "targetPages": target_pages,
        "depth": depth,
        "chaos": chaos,
        "seed": seed,
        "requireKinds": req,
        "focalizerPreference": focalizer_pref,
        "allowSupplements": bool(overrides.get("allowSupplements", True)),
        "directorNotes": blurb.strip()[:500],
    }


def spin_up_from_blurb(
    blurb: str,
    overrides: Optional[Dict[str, Any]] = None,
    provider: str = "instant",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """One-call Blurb-to-Pipes Spin-Up:
    Blurb → Production Spec → Variable-Topology World (.wspec/.json) → Stochastic Lens Lean Solve → Ready Studio State!
    """
    ov = overrides or {}
    clean_blurb = (blurb or "").strip()
    if not clean_blurb:
        rolled = generate_random_scenario_blurb(medium=str(ov.get("medium") or "short_story"))
        clean_blurb = rolled["blurb"]
        for k in ("topology", "lens", "openingMode", "endingMode", "chaos", "seed"):
            ov.setdefault(k, rolled[k])

    spec = _heuristic_parse_blurb(clean_blurb, ov)

    # 1. Conjure variable-topology world tailored to medium, topology & dramatic lens
    world = conjure_world(
        user_prompt=clean_blurb,
        twist_mode=spec["lens"],
        provider=provider,
        model=model,
        api_key=api_key,
        topology=spec["topology"],
        medium=spec["medium"],
        lens=spec["lens"],
    )
    world["directorSpec"] = spec
    save_custom_world(world)

    # 2. Solve immediately through Lean 4 with lens + seed + chaos + blurb beat nudges
    solved = solve_world(
        world_id=world["id"],
        depth=spec["depth"],
        beam=22,
        top_k=5,
        allow_supplements=spec["allowSupplements"],
        seed=spec["seed"],
        chaos=spec["chaos"],
        lens=spec["lens"],
        require_kinds=spec["requireKinds"],
    )

    # 3. Resolve focalizer if limited POV was requested
    agents = solved.get("initialState", {}).get("agents", [])
    resolved_focalizer = spec["focalizerPreference"]
    if resolved_focalizer == "limited_auto":
        # Try to match a character mentioned in the blurb, else pick agent 0
        low = clean_blurb.lower()
        matched = next(
            (a["id"] for a in agents if a["name"].lower() in low or a["archetype"].lower() in low),
            agents[0]["id"] if agents else "omniscient",
        )
        resolved_focalizer = matched
    elif resolved_focalizer != "omniscient" and not any(a["id"] == resolved_focalizer for a in agents):
        resolved_focalizer = "omniscient"
    spec["resolvedFocalizer"] = resolved_focalizer

    return {
        "ok": True,
        "world": {
            **world,
            "initialState": solved["initialState"],
        },
        "directorSpec": spec,
        "solved": solved,
        "provider": world.get("architectProvider"),
        "model": world.get("architectModel"),
        "note": world.get("architectNote", ""),
    }


# ============================================================================
# TITLE MAKER — Generate 6 Literary / Screenplay Title Candidates
# ============================================================================

def _fallback_titles(ctx: Dict[str, Any]) -> List[Dict[str, str]]:
    world_name = str(ctx.get("worldName") or "Untitled").strip()
    archetype = str(ctx.get("archetype") or "").strip()
    medium = str(ctx.get("medium") or "short_story")
    items = [str(x).strip() for x in (ctx.get("items") or []) if str(x).strip()]
    locs = [str(x).strip() for x in (ctx.get("locations") or []) if str(x).strip()]
    agents = [str(x).strip() for x in (ctx.get("agents") or []) if str(x).strip()]
    motifs = [str(x).strip() for x in (ctx.get("visualMotifs") or []) if str(x).strip()]

    obj = items[0] if items else (motifs[0] if motifs else "The Last Alibi")
    loc = locs[0] if locs else "Room Four"
    ag = agents[0].split()[-1] if agents else "Stranger"
    obj_clean = re.sub(r"^(The|A|An)\s+", "", obj, flags=re.IGNORECASE)
    loc_clean = re.sub(r"^(The|A|An)\s+", "", loc, flags=re.IGNORECASE)

    if medium == "screenplay":
        return [
            {"title": world_name, "angle": "Original World Title"},
            {"title": f"ALL NIGHT IN {loc_clean.upper()}", "angle": "Cinematic / Location Hook"},
            {"title": f"DON'T TOUCH THE {obj_clean.upper()}", "angle": "Punchy Dialogue / Prop Hook"},
            {"title": f"THE {ag.upper()} ARRANGEMENT", "angle": "Character-Driven"},
            {"title": f"WHAT {ag.upper()} DIDN'T HEAR", "angle": "Subtext & Dramatic Irony"},
            {"title": f"LAST CALL AT {loc_clean.upper()}", "angle": "Late-Night Escalation"},
        ]
    return [
        {"title": world_name, "angle": "Original World Title"},
        {"title": f"The {obj_clean}", "angle": "Concrete Object"},
        {"title": f"After {loc_clean}", "angle": "Atmospheric / Spare"},
        {"title": f"A Small Matter of {obj_clean}", "angle": "Ironic / Literary"},
        {"title": f"What {ag} Left Behind", "angle": "Character & Aftermath"},
        {"title": f"Notes Toward {archetype or 'an Exit'}", "angle": "Modernist / Conceptual"},
    ]


def generate_title_candidates(
    ctx: Dict[str, Any],
    provider: str = "instant",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Generates 6 distinct, high-craft title candidates for a story or screenplay."""
    medium = str(ctx.get("medium") or "short_story")
    world_name = str(ctx.get("worldName") or "")
    premise = str(ctx.get("premise") or ctx.get("philosophicalFrame") or "")
    archetype = str(ctx.get("archetype") or "")
    style = str(ctx.get("style") or "")
    sample = str(ctx.get("sampleExcerpt") or "")[:900]
    items = ", ".join(ctx.get("items") or [])
    locs = ", ".join(ctx.get("locations") or [])
    agents = ", ".join(ctx.get("agents") or [])

    if provider in ("instant", "showcase", "") or not (
        provider == "ollama"
        or api_key
        or os.environ.get("GEMINI_API_KEY")
        or os.environ.get("GOOGLE_API_KEY")
        or os.environ.get("OPENAI_API_KEY")
        or os.environ.get("ANTHROPIC_API_KEY")
    ):
        return {"ok": True, "titles": _fallback_titles(ctx), "provider": "instant"}

    prompt = f"""You are a master book editor and film titlist.
Generate 6 genuinely memorable, non-cliché title options for this {medium.replace('_', ' ')}.

WORLD / WORKING TITLE: {world_name}
PREMISE: {premise}
ARCHETYPE / TONE: {archetype} · {style}
CAST: {agents}
LOCATIONS: {locs}
KEY PROPS / OBJECTS: {items}
OPENING EXCERPT:
\"\"\"{sample}\"\"\"

RULES:
- Never use generic AI slop words ("Echoes of", "Whispers of", "Shadows of", "Tapestry", "Labyrinth of").
- Make each of the 6 titles genuinely distinct in angle:
  1. Concrete object / prop title
  2. Sharp ironic or witty title
  3. Spare 1–3 word literary/cinematic title
  4. Dialogue-line or subtext-driven title
  5. Place / atmosphere title
  6. Unexpected poetic or mischievous wildcard

Return ONLY valid JSON:
{{
  "titles": [
    {{"title": "Title Text", "angle": "2-4 word angle label"}}
  ]
}}
"""
    try:
        if provider == "gemini":
            key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
            raw = call_gemini_text(
                prompt,
                api_key=key,
                model=model or DEFAULT_GEMINI_MODEL,
                max_tokens=512,
                temperature=0.92,
                response_mime_type="application/json",
                timeout=45,
            )
            data = _extract_json_block(raw)
        elif provider == "anthropic":
            key = api_key or os.environ.get("ANTHROPIC_API_KEY") or ""
            raw = call_anthropic_text(
                prompt,
                api_key=key,
                model=model or "claude-sonnet-4-20250514",
                max_tokens=512,
                system="Output strictly valid JSON.",
            )
            data = _extract_json_block(raw)
        elif provider == "openai":
            key = api_key or os.environ.get("OPENAI_API_KEY") or ""
            resp = https_json_request(
                "https://api.openai.com/v1/chat/completions",
                method="POST",
                headers={"Authorization": f"Bearer {key}"},
                payload={
                    "model": model or "gpt-4.1-mini",
                    "messages": [
                        {"role": "system", "content": "Output strictly valid JSON."},
                        {"role": "user", "content": prompt},
                    ],
                    "response_format": {"type": "json_object"},
                    "temperature": 0.92,
                    "max_tokens": 512,
                },
                timeout=45,
                track_provider="openai",
                track_model=model or "gpt-4.1-mini",
            )
            data = _extract_json_block(resp["choices"][0]["message"]["content"])
        else:
            # Ollama or fallback
            from world_architect import _call_ollama_json
            data = _call_ollama_json(prompt, model or "qwen2.5-coder:7b")

        titles = [
            {"title": str(t.get("title", "")).strip(), "angle": str(t.get("angle", "Generated")).strip()}
            for t in (data.get("titles") or [])
            if isinstance(t, dict) and str(t.get("title", "")).strip()
        ]
        if titles:
            return {"ok": True, "titles": titles[:6], "provider": provider}
    except Exception:
        pass

    return {"ok": True, "titles": _fallback_titles(ctx), "provider": "instant"}
