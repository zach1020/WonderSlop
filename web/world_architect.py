"""World Architect — Natural-Language Prompt → Formal Lean 4 WorldSpec & Suggested Propositions.

Takes any wild user premise (e.g., "a wild sci-fi short story about lizards with a crazy twist at the end"),
synthesizes a complete 3-plane multi-matrix world (`Env × Inner × Extra`) with suggested Lean propositions
via Local Ollama / BYOK LLM / Smart Creative Fallback, validates & repairs structural invariants,
persists `.json` + `.wspec` for instant Lean 4 proof search, and can emit + kernel-check a real `.lean` theorem file.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from ai_providers import DEFAULT_GEMINI_MODEL, call_anthropic_text, call_gemini_text, https_json_request

ROOT_DIR = Path(__file__).resolve().parent.parent
CUSTOM_WORLDS_DIR = ROOT_DIR / "worlds_custom"
GENERATED_LEAN_DIR = ROOT_DIR / "Wonder" / "Worlds" / "Generated"
OLLAMA_URL = "http://127.0.0.1:11434"


def _local_opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _slugify(text: str, prefix: str = "world") -> str:
    clean = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    if not clean:
        clean = f"{prefix}_{int(time.time())}"
    if clean[0].isdigit():
        clean = f"{prefix}_{clean}"
    return clean[:32].rstrip("_") or prefix


def _san(text: Any) -> str:
    """Sanitize strings for pipe-delimited `.wspec` files."""
    return str(text or "").replace("|", "/").replace("\n", " ").replace("\r", " ").strip()


def _extract_json_block(raw: str) -> Dict[str, Any]:
    s = raw.strip()
    # Strip markdown code fences if present
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", s, flags=re.DOTALL)
    if m:
        s = m.group(1)
    else:
        start = s.find("{")
        end = s.rfind("}")
        if start != -1 and end > start:
            s = s[start : end + 1]
    return json.loads(s)


TOPOLOGY_GUIDES: Dict[str, str] = {
    "bottle": (
        "TOPOLOGY — BOTTLE EPISODE (PRESSURE COOKER): "
        "Provide 2 to 4 agents ALL starting in 1 single claustrophobic location (plus at most 1 adjacent vestibule/balcony if needed). "
        "Every glance, handoff, lie, and realization happens face-to-face with nowhere to hide."
    ),
    "ensemble": (
        "TOPOLOGY — CROWDED ENSEMBLE COLLISION: "
        "Provide 5 to 7 distinct agents across 2 to 3 connected rooms, with AT LEAST 4 agents starting together in the main gathering space "
        "(dinner table, train dining car, courtroom, wedding tent, boardroom) so public exposures, side-room eavesdrops, and alliances explode."
    ),
    "journey": (
        "TOPOLOGY — LINEAR JOURNEY / VOYAGE: "
        "Provide 3 to 5 agents across 4 linearly connected stops/cars/stages (A—B—C—D, NOT a flat clique!) "
        "so moving forward or summoning someone across thresholds physically reshapes who is together."
    ),
    "hub": (
        "TOPOLOGY — HUB & SPOKES: "
        "Provide 4 to 6 agents across 4 locations (1 central hub connected to 3 distinct side spaces) "
        "so eavesdropping, hiding objects, and surprise entrances through the hub create constant spatial interplay."
    ),
    "split": (
        "TOPOLOGY — SPLIT-STAGE PARALLEL: "
        "Provide 4 to 5 agents across 3 connected locations with asymmetric groupings and converging objectives."
    ),
}


def _architect_prompt(
    user_prompt: str,
    twist_mode: str,
    topology: str = "auto",
    medium: str = "short_story",
    lens: str = "balanced",
) -> str:
    twist_guidance = {
        "inversion": "Design the world so the climax forces a Lévi-Strauss Role Inversion (hunter becomes prey, jailer becomes prisoner, creator becomes creation).",
        "aporia": "Design two irreconcilable Symbolic Laws and colliding Inviolable Vows so the climax triggers a genuine Tragic Aporia.",
        "supplement": "Design a rigid binary Symbolic Law that deadlocks until an outsider introduces a reality-shattering Derridean Supplement.",
        "epistemic": "Pack the world with explosive hidden identity/memory twists and asymmetric 2nd-order Theory of Mind blindspots.",
        "farce": "Design overlapping misunderstandings, eavesdroppable rooms, stolen/hidden props, and conflicting secrets ready to detonate in public.",
        "ensemble": "Design a volatile ensemble with tangled debts, unspoken desires, hidden loyalties, and a powder-keg secret.",
        "heist": "Design a multi-layered caper with high-value conserved objects, double-crosses, hidden caches, and moving targets.",
        "redemption": "Design bruised relationships with real history, guilty secrets, and a difficult path toward forgiveness or sacrifice.",
    }.get(
        twist_mode,
        "Design a fresh, surprising premise grounded in clashing desires, hidden facts, conserved physical objects, and strong character vows.",
    )
    topo_text = TOPOLOGY_GUIDES.get(
        topology,
        "Choose the stage topology that BEST fits the premise: 2–7 agents across 1–5 locations (e.g., 1-room bottle episode, crowded 5–6 person ensemble, 4-stop voyage, or hub-and-spokes). DO NOT default to a generic 2-1-1 split unless the story truly demands it!",
    )
    medium_note = (
        "MEDIUM: SCREENPLAY (Dialogue & Visual Cues). Give every character a sharply distinct spoken voice, verbal rhythm, and physical tell/business, and anchor locations with vivid filmable lighting, soundscapes, and props!"
        if medium == "screenplay"
        else "MEDIUM: LITERARY FICTION. Give the world a distinct, tactile imagery palette (light, weather, sound, textures, recurring visual motifs) and vivid character habits."
    )

    return f"""You are the World Architect for the Wonder Engine, a Lean 4 formal narrative calculus.
Convert the user's story prompt into a rich, imaginative, mathematically tight 3-plane narrative world JSON.

USER STORY IDEA:
\"\"\"{user_prompt}\"\"\"

DRAMATIC LENS / TWIST DIRECTION ({lens}):
{twist_guidance}

{topo_text}

{medium_note}

RETURN ONLY VALID JSON (no commentary before or after) matching this EXACT schema:
{{
  "name": "Evocative 2-5 word title",
  "subtitle": "Short genre/premise tagline",
  "topology": "bottle" | "ensemble" | "journey" | "hub" | "split",
  "philosophicalFrame": "1-2 sentences describing the central paradox, emotional engine, and structural tension",
  "recommendedStyle": "gothic_analytical" | "lyrical_tragedy" | "rain_noir" | "calvino_modernist" | "raw_minimalist" | "witty_satire" | "screenplay_sorkin" | "screenplay_coen" | "screenplay_pinter" | "screenplay_wilder",
  "imageryPalette": {{
    "visualMotifs": ["3-5 concrete recurring visual images/objects specific to this story"],
    "lightingAndWeather": "Concrete visual atmosphere (e.g. buzzing fluorescent tubes, sodium fog, slant of 4pm kitchen sun)",
    "soundscape": ["3-4 concrete ambient/foley audio cues (e.g. dripping radiator, clinking ice, muffled bass upstairs)"],
    "physicalBusiness": ["3-5 concrete actions characters do with their hands/bodies during scenes"]
  }},
  "agents": [
    {{
      "id": "short_snake_id",
      "name": "Full Evocative Name",
      "archetype": "2-3 word role",
      "speechCadence": "How they actually talk (e.g. clipped interruptions, rambling apologies, deadpan one-liners, formal legalisms)",
      "physicalTell": "Observable gesture/habit when nervous or lying (e.g. peels beer labels, checks watch twice, refills everyone's glass)"
    }}
  ],
  "locations": [
    {{"id": "loc_id", "name": "natural location name in ordinary sentence case unless a genuine proper noun (e.g. 'the conservatory', 'the back parlor', 'Hotel Miramar')"}}
  ],
  "edges": [
    ["loc_a", "loc_b"]
  ],
  "agentLocs": [
    {{"agent": "agent_id", "loc": "loc_id"}}
  ],
  "items": [
    {{"id": "item_id", "name": "ordinary lowercase physical prop name unless a genuine proper noun (e.g. 'a chipped brass key', 'the folded ferry stub', 'an unmarked ledger')", "holderKind": "heldBy" | "atLoc", "holderId": "agent_or_loc_id", "chekhovWeight": 9, "hidden": false}}
  ],
  "facts": [
    {{"id": "fact_id", "label": "Clear proposition about the world, secret, or catalyst", "value": true, "locHint": "loc_id"}}
  ],
  "beliefs": [
    {{"agent": "agent_id", "factId": "fact_id", "value": false}}
  ],
  "metaBeliefs": [
    {{"holder": "agent_a", "subject": "agent_b", "factId": "fact_id", "value": false}}
  ],
  "vows": [
    {{"id": "v_1", "agent": "agent_id", "kind": "neverBetray" | "neverDeceive" | "keepSecret" | "obeyLaw" | "protectItem" | "mustAvenge", "target": "valid_id", "label": "Inviolable character axiom in plain English"}}
  ],
  "goals": [
    {{"agent": "agent_id", "kind": "holdItem" | "agentKnows" | "lawDefied" | "lawEnforced" | "betrayalOf", "arg1": "id", "arg2": "optional_fact_id", "arg3": "true", "label": "Goal description"}}
  ],
  "relations": [
    {{"src": "agent_a", "dst": "agent_b", "trust": 2, "desire": 1, "suspicion": 3, "debt": 1}}
  ],
  "laws": [
    {{"id": "law_1", "name": "unspoken social code or rule in natural lowercase unless a real named statute (e.g. 'the unspoken rule against naming the debt', 'house silence after midnight')", "enforcer": "agent_id", "forbiddenFact": "fact_id"}}
  ],
  "oppositions": [
    {{"id": "opp_1", "poleA": "Structural Pole A", "poleB": "Structural Pole B", "tension": 6}}
  ],
  "suggestedPropositions": [
    {{"category": "Twist Axiom" | "Inviolable Vow" | "Symbolic Law" | "Linear Chekhov" | "Epistemic Blindspot", "leanHint": "Formal proposition summary", "explanation": "Why this creates emergent turns"}}
  ]
}}

STRUCTURAL RULES:
1. Choose between 2 and 7 distinct agents and 1 to 5 locations matching the topology above (never force 4 agents / 3 rooms unless appropriate!).
2. Start at least 2 agents in the same location (or 4+ in an ensemble, or everyone in 1 room for a bottle episode) so immediate interactions, exposures, handoffs, and misunderstandings are legal.
3. Provide 2 to 5 conserved physical items (distinct, tangible props!).
4. Provide 3 to 6 facts: at least 2 TRUE secrets/realities that some agents believe are FALSE, and at least 1–2 FALSE facts (so catalysts, Chekhov payoffs, or sabotage can flip reality!).
5. Provide 3 to 6 vows whose `target` matches a valid agent/fact/law/item ID for that vow `kind`.
6. Provide 1 to 2 Symbolic Laws / Social Codes whose `enforcer` is a valid agent ID and `forbiddenFact` is a valid fact ID.
7. Include rich `relations` (mix of trust, desire, suspicion, debt — not just hostility!) and genuinely distinct `speechCadence` + `physicalTell` for every agent.
8. ORIGINAL, UNEXPECTED CHARACTER NAMES (CRITICAL): NEVER recycle or rehash names from authors/books that inspired the prompt (e.g. NEVER use Ivan, Alyosha, Fyodor, Semyon, Marfa, Dmitri, Marcel, Swann, Albertine, Odette, Borges, Pierre, Menard, Dupin, Poe, Tolstoy) and NEVER use overused AI names (Vance, Sterling, Kael, Lyra, Elara, Thorne, Sable, Rostova, Kestrel, Elena, Marco, Julian, Clara, Silas). Invent fresh, ordinary, culturally grounded, surprising human names with distinct first letters so the cast feels unmistakably alive!
9. NATURAL CAPITALIZATION (CRITICAL): Do NOT Title-Case ordinary physical objects, rooms, habits, or unspoken social rules! Write `"a dented tin of mints"`, `"the upstairs hallway"`, `"the house rule against borrowing"` — NEVER `"The Dented Tin of Mints"` or `"The Unspoken Silence Protocol"`. Only capitalize true proper nouns (people, cities, specific named buildings/businesses).
"""


def _call_ollama_json(prompt: str, model: str) -> Dict[str, Any]:
    payload = json.dumps(
        {
            "model": model,
            "prompt": prompt,
            "format": "json",
            "stream": False,
            "options": {"temperature": 0.72, "num_predict": 2200},
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with _local_opener().open(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return _extract_json_block(data.get("response", ""))


def _call_gemini_json(prompt: str, api_key: str, model: str = DEFAULT_GEMINI_MODEL) -> Dict[str, Any]:
    txt = call_gemini_text(
        prompt,
        api_key=api_key,
        model=model or DEFAULT_GEMINI_MODEL,
        max_tokens=2048,
        temperature=0.78,
        response_mime_type="application/json",
        timeout=90,
    )
    return _extract_json_block(txt)


def _call_openai_json(prompt: str, api_key: str, model: str = "gpt-4.1-mini") -> Dict[str, Any]:
    data = https_json_request(
        "https://api.openai.com/v1/chat/completions",
        method="POST",
        headers={"Authorization": f"Bearer {api_key}"},
        payload={
            "model": model,
            "messages": [
                {"role": "system", "content": "Output strictly valid JSON matching the requested schema."},
                {"role": "user", "content": prompt},
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.78,
            "max_tokens": 2048,
        },
        timeout=90,
        track_provider="openai",
        track_model=model,
    )
    return _extract_json_block(data["choices"][0]["message"]["content"])


def _call_anthropic_json(prompt: str, api_key: str, model: str = "claude-sonnet-4-20250514") -> Dict[str, Any]:
    txt = call_anthropic_text(
        prompt,
        api_key=api_key,
        model=model,
        max_tokens=2048,
        system="Output strictly valid JSON matching the requested schema. No markdown fences or extra prose.",
    )
    return _extract_json_block(txt)


def _procedural_fallback_world(user_prompt: str, twist_mode: str) -> Dict[str, Any]:
    """Creative, theme-aware deterministic World Architect fallback (guarantees instant, wild, valid worlds)."""
    low = user_prompt.lower()
    is_lizard = any(k in low for k in ("lizard", "reptil", "gecko", "iguana", "scale", "cold-blood", "saurian", "chameleon"))
    is_scifi = any(k in low for k in ("sci-fi", "scifi", "space", "orbit", "star", "alien", "cyber", "quantum", "ship", "planet", "ai", "robot"))
    is_fantasy = any(k in low for k in ("dragon", "wizard", "magic", "sword", "kingdom", "curse", "fae"))

    if is_lizard:
        return {
            "name": "The Terrarium of Cold Suns",
            "subtitle": "Saurian Sci-Fi Twist — Orbital Shedding & Inverted Evolution",
            "philosophicalFrame": (
                "Aboard an orbital glass biosphere governed by cold-blooded telepathic lizards, "
                "the 'wild human specimens' kept in the lower vivarium are actually the amnesiac architects who built the ship—and the molt key can invert who is zookeeper and who is kept."
            ),
            "recommendedStyle": "calvino_modernist",
            "agents": [
                {"id": "vex", "name": "Arch-Saurian Vex", "archetype": "Cold-Blooded Sovereign"},
                {"id": "lyra", "name": "Xeno-Biologist Lyra", "archetype": "Amnesiac Captive"},
                {"id": "skink", "name": "Chameleon-Spy Skink", "archetype": "Double-Tongued Mimic"},
                {"id": "solis", "name": "Heat-Lamp Oracle Solis", "archetype": "Solar Archivist"},
            ],
            "locations": [
                {"id": "basking_dome", "name": "Orbital Basking Dome"},
                {"id": "molt_vault", "name": "Cryo-Molt Archive"},
                {"id": "glass_terrarium", "name": "Lower Glass Terrarium"},
            ],
            "agentLocs": [
                {"agent": "vex", "loc": "basking_dome"},
                {"agent": "skink", "loc": "basking_dome"},
                {"agent": "lyra", "loc": "glass_terrarium"},
                {"agent": "solis", "loc": "molt_vault"},
            ],
            "items": [
                {"id": "molt_key", "name": "Iridescent Molt Key", "holderKind": "heldBy", "holderId": "vex", "chekhovWeight": 10, "hidden": False},
                {"id": "shed_skin", "name": "Counterfeit Shed-Skin Cipher", "holderKind": "heldBy", "holderId": "skink", "chekhovWeight": 7, "hidden": True},
                {"id": "star_egg", "name": "Dormant Star-Clutch Egg", "holderKind": "atLoc", "holderId": "glass_terrarium", "chekhovWeight": 9, "hidden": False},
            ],
            "facts": [
                {"id": "humans_built_ship", "label": "The captive humans originally engineered the lizard crew to survive deep space", "value": True, "locHint": "molt_vault"},
                {"id": "vex_is_cloned_human", "label": "Arch-Saurian Vex carries Lyra's own overwritten neural cortex", "value": True, "locHint": "basking_dome"},
                {"id": "terrarium_unsealed", "label": "The orbital glass shell has inverted, exposing the true starfield", "value": False, "locHint": "glass_terrarium"},
                {"id": "symbiosis_accord", "label": "Warm-blood and cold-blood share a single chimeric lineage", "value": False, "locHint": "basking_dome"},
            ],
            "beliefs": [
                {"agent": "vex", "factId": "humans_built_ship", "value": True},
                {"agent": "vex", "factId": "vex_is_cloned_human", "value": False},
                {"agent": "lyra", "factId": "humans_built_ship", "value": False},
                {"agent": "lyra", "factId": "vex_is_cloned_human", "value": False},
                {"agent": "skink", "factId": "humans_built_ship", "value": True},
                {"agent": "skink", "factId": "vex_is_cloned_human", "value": True},
                {"agent": "solis", "factId": "humans_built_ship", "value": True},
                {"agent": "solis", "factId": "vex_is_cloned_human", "value": True},
            ],
            "metaBeliefs": [
                {"holder": "vex", "subject": "lyra", "factId": "humans_built_ship", "value": False},
                {"holder": "vex", "subject": "skink", "factId": "vex_is_cloned_human", "value": False},
                {"holder": "lyra", "subject": "vex", "factId": "humans_built_ship", "value": False},
                {"holder": "solis", "subject": "vex", "factId": "vex_is_cloned_human", "value": False},
            ],
            "vows": [
                {"id": "v_vex_law", "agent": "vex", "kind": "obeyLaw", "target": "protocol_cold_sun", "label": "Vex is sworn to enforce the Protocol of the Cold Sun"},
                {"id": "v_vex_secret", "agent": "vex", "kind": "keepSecret", "target": "humans_built_ship", "label": "Vex will never confess that humans built the ark"},
                {"id": "v_lyra_avenge", "agent": "lyra", "kind": "mustAvenge", "target": "humans_built_ship", "label": "Once Lyra remembers the ark's origin, she must reclaim command"},
                {"id": "v_skink_loyal", "agent": "skink", "kind": "neverDeceive", "target": "solis", "label": "Skink cannot lie to the Solar Archivist"},
                {"id": "v_solis_keep", "agent": "solis", "kind": "keepSecret", "target": "vex_is_cloned_human", "label": "Solis is bound not to blurt out Vex's neural origin directly"},
            ],
            "goals": [
                {"agent": "lyra", "kind": "agentKnows", "arg1": "lyra", "arg2": "humans_built_ship", "arg3": "true", "label": "Lyra remembers who really built the terrarium"},
                {"agent": "skink", "kind": "holdItem", "arg1": "molt_key", "arg2": "", "arg3": "", "label": "Skink seizes the Iridescent Molt Key"},
                {"agent": "vex", "kind": "lawEnforced", "arg1": "protocol_cold_sun", "arg2": "", "arg3": "", "label": "Vex preserves the Cold Sun hierarchy"},
            ],
            "relations": [
                {"src": "vex", "dst": "skink", "trust": 3, "desire": 0, "suspicion": 1, "debt": 1},
                {"src": "skink", "dst": "vex", "trust": -1, "desire": 2, "suspicion": 4, "debt": 2},
                {"src": "vex", "dst": "lyra", "trust": -2, "desire": 1, "suspicion": 3, "debt": 0},
                {"src": "lyra", "dst": "vex", "trust": -3, "desire": 0, "suspicion": 5, "debt": 0},
                {"src": "solis", "dst": "lyra", "trust": 3, "desire": 0, "suspicion": 0, "debt": 2},
            ],
            "laws": [
                {"id": "protocol_cold_sun", "name": "Protocol of the Cold Sun (Never Reveal Origin)", "enforcer": "vex", "forbiddenFact": "humans_built_ship"},
            ],
            "oppositions": [
                {"id": "keeper_specimen", "poleA": "Cold-Blooded Zookeeper", "poleB": "Warm-Blooded Specimen", "tension": 6},
                {"id": "molt_memory", "poleA": "Shedding Skin (Forgetting)", "poleB": "Fossilized Memory", "tension": 5},
            ],
            "suggestedPropositions": [
                {"category": "Twist Axiom", "leanHint": "Env.facts[vex_is_cloned_human] = true ∧ Inner.belief[vex] = false", "explanation": "Arch-Saurian Vex himself does not realize he is a neural graft of his own captive, setting up a shattering Anagnorisis."},
                {"category": "Linear Chekhov", "leanHint": "Linear Item(molt_key, w=10) ⊗ Item(shed_skin, w=7)", "explanation": "Co-locating Vex and Skink enables a Purloined-Letter-style signifier swap for the ship's master Molt Key."},
                {"category": "Symbolic Law", "leanHint": "SymbolicLaw(protocol_cold_sun, forbidden=humans_built_ship)", "explanation": "Exposing who built the ark triggers formal Aporia between Vex's sovereign oath and his newly revealed identity."},
                {"category": "Lévi-Strauss Inversion", "leanHint": "Opposition(Zookeeper ⟷ Specimen)", "explanation": "Swapping the key or breaking the protocol mathematically flips captor and captive."},
            ],
        }

    # Generic creative prompt builder for any sci-fi / fantasy / mystery / literary prompt
    theme_tag = "Sci-Fi Paradox" if is_scifi else ("Mythic Fantasy" if is_fantasy else "Speculative Twist")
    short_title = " ".join(w.capitalize() for w in re.findall(r"[A-Za-z]+", user_prompt)[:4]) or "The Unseen Axis"
    return {
        "name": f"The {short_title} Theorem",
        "subtitle": f"{theme_tag} — Prompt-Synthesized Formal World",
        "philosophicalFrame": f"Formal narrative matrix generated from: «{user_prompt[:180]}». Built around a conserved artifact, an inverted identity secret, and a colliding Symbolic Law.",
        "recommendedStyle": "rain_noir" if is_scifi else "calvino_modernist",
        "agents": [
            {"id": "warden", "name": "Director Kael", "archetype": "Keeper of Order"},
            {"id": "seeker", "name": "Nadia Sol", "archetype": "Truth Seeker"},
            {"id": "trickster", "name": "Sable", "archetype": "Mirror Agent"},
            {"id": "witness", "name": "The Archivist", "archetype": "Silent Memory"},
        ],
        "locations": [
            {"id": "atrium", "name": "Central Atrium"},
            {"id": "sanctum", "name": "Sealed Sanctum"},
            {"id": "observatory", "name": "High Observatory"},
        ],
        "agentLocs": [
            {"agent": "warden", "loc": "atrium"},
            {"agent": "trickster", "loc": "atrium"},
            {"agent": "seeker", "loc": "observatory"},
            {"agent": "witness", "loc": "sanctum"},
        ],
        "items": [
            {"id": "prime_relic", "name": "The Prime Cipher", "holderKind": "heldBy", "holderId": "warden", "chekhovWeight": 10, "hidden": False},
            {"id": "false_relic", "name": "Mirrored Decoy", "holderKind": "heldBy", "holderId": "trickster", "chekhovWeight": 7, "hidden": True},
            {"id": "trigger_core", "name": "Resonance Core", "holderKind": "atLoc", "holderId": "observatory", "chekhovWeight": 9, "hidden": False},
        ],
        "facts": [
            {"id": "origin_inverted", "label": "The supposed guardian is actually the original culprit", "value": True, "locHint": "sanctum"},
            {"id": "reality_simulated", "label": "The entire premise rests on a fabricated memory", "value": True, "locHint": "observatory"},
            {"id": "seal_broken", "label": "The sealed threshold has been permanently opened", "value": False, "locHint": "sanctum"},
        ],
        "beliefs": [
            {"agent": "warden", "factId": "origin_inverted", "value": True},
            {"agent": "warden", "factId": "reality_simulated", "value": False},
            {"agent": "seeker", "factId": "origin_inverted", "value": False},
            {"agent": "seeker", "factId": "reality_simulated", "value": False},
            {"agent": "trickster", "factId": "origin_inverted", "value": True},
            {"agent": "witness", "factId": "reality_simulated", "value": True},
        ],
        "metaBeliefs": [
            {"holder": "warden", "subject": "seeker", "factId": "origin_inverted", "value": False},
            {"holder": "warden", "subject": "trickster", "factId": "origin_inverted", "value": False},
            {"holder": "seeker", "subject": "warden", "factId": "origin_inverted", "value": False},
        ],
        "vows": [
            {"id": "v_warden_law", "agent": "warden", "kind": "obeyLaw", "target": "silence_edict", "label": "Kael must enforce the Silence Protocol"},
            {"id": "v_warden_secret", "agent": "warden", "kind": "keepSecret", "target": "origin_inverted", "label": "Kael will never confess the inverted origin"},
            {"id": "v_seeker_avenge", "agent": "seeker", "kind": "mustAvenge", "target": "origin_inverted", "label": "Once Nadia learns the truth, she must overturn the order"},
            {"id": "v_trickster_honest", "agent": "trickster", "kind": "neverDeceive", "target": "witness", "label": "Sable never lies to The Archivist"},
        ],
        "goals": [
            {"agent": "seeker", "kind": "agentKnows", "arg1": "seeker", "arg2": "origin_inverted", "arg3": "true", "label": "Uncover the inverted origin"},
            {"agent": "trickster", "kind": "holdItem", "arg1": "prime_relic", "arg2": "", "arg3": "", "label": "Steal the Prime Cipher"},
            {"agent": "warden", "kind": "lawEnforced", "arg1": "silence_edict", "arg2": "", "arg3": "", "label": "Maintain the Silence Protocol"},
        ],
        "relations": [
            {"src": "warden", "dst": "trickster", "trust": 3, "desire": 0, "suspicion": 1, "debt": 1},
            {"src": "trickster", "dst": "warden", "trust": -1, "desire": 1, "suspicion": 4, "debt": 2},
            {"src": "seeker", "dst": "warden", "trust": 1, "desire": 0, "suspicion": 3, "debt": 0},
            {"src": "witness", "dst": "seeker", "trust": 3, "desire": 0, "suspicion": 0, "debt": 1},
        ],
        "laws": [
            {"id": "silence_edict", "name": "The Silence Protocol", "enforcer": "warden", "forbiddenFact": "origin_inverted"},
        ],
        "oppositions": [
            {"id": "illusion_truth", "poleA": "Constructed Illusion", "poleB": "Hidden Origin", "tension": 6},
            {"id": "keeper_captive", "poleA": "Sovereign Authority", "poleB": "Insurgent Memory", "tension": 5},
        ],
        "suggestedPropositions": [
            {"category": "Twist Axiom", "leanHint": "Env.facts[reality_simulated] = true ∧ Inner.belief[warden] = false", "explanation": "Even the enforcer holds a fatal blindspot waiting to shatter in Anagnorisis."},
            {"category": "Linear Chekhov", "leanHint": "Linear Item(prime_relic) ⊗ Item(false_relic)", "explanation": "Conserved artifacts guarantee swaps and payoffs never cheat causality."},
            {"category": "Symbolic Law", "leanHint": "SymbolicLaw(silence_edict, forbidden=origin_inverted)", "explanation": "Defying the law cascades into formal Aporia or a Derridean Supplement."},
        ],
    }


def normalize_and_repair_world(
    raw: Dict[str, Any],
    user_prompt: str,
    topology_hint: str = "auto",
) -> Dict[str, Any]:
    """Validates and repairs LLM-generated world specs so Lean 4 always receives a rich, legal 3-plane graph
    with variable cast size (2-7), variable room topologies (1-5), imagery palette, and distinct character voices."""
    fallback = _procedural_fallback_world(user_prompt, "surprise")
    topology = str(raw.get("topology") or topology_hint or "auto").strip().lower()
    if topology not in ("bottle", "ensemble", "journey", "hub", "split", "auto"):
        topology = "auto"

    # 1. Agents (2 to 7 agents — no longer hardcoded to 4!)
    raw_agents = raw.get("agents") if isinstance(raw.get("agents"), list) else []
    agents: List[Dict[str, str]] = []
    seen_a = set()
    for i, a in enumerate(raw_agents[:7]):
        if not isinstance(a, dict):
            continue
        aid = _slugify(str(a.get("id") or a.get("name") or f"agent_{i+1}"), "ag")
        if aid in seen_a:
            aid = f"{aid}_{i+1}"
        seen_a.add(aid)
        agents.append(
            {
                "id": aid,
                "name": _san(a.get("name") or aid.title()),
                "archetype": _san(a.get("archetype") or "Dramatis Persona"),
                "speechCadence": _san(a.get("speechCadence") or ""),
                "physicalTell": _san(a.get("physicalTell") or ""),
            }
        )
    if len(agents) < 2:
        agents = fallback["agents"]
    agent_ids = [a["id"] for a in agents]

    # 2. Locations (1 to 5 locations depending on topology!)
    raw_locs = raw.get("locations") if isinstance(raw.get("locations"), list) else []
    max_locs = 2 if topology == "bottle" else 5
    locations: List[Dict[str, str]] = []
    seen_l = set()
    for i, l in enumerate(raw_locs[:max_locs]):
        if not isinstance(l, dict):
            continue
        lid = _slugify(str(l.get("id") or l.get("name") or f"loc_{i+1}"), "loc")
        if lid in seen_l:
            lid = f"{lid}_{i+1}"
        seen_l.add(lid)
        locations.append({"id": lid, "name": _san(l.get("name") or lid.title())})
    if not locations:
        locations = fallback["locations"][:1] if topology == "bottle" else fallback["locations"]
    loc_ids = [l["id"] for l in locations]

    # Topology-aware room edges (preserve valid LLM edges or synthesize topology-faithful graph!)
    edges: List[List[str]] = []
    seen_e = set()
    raw_edges = raw.get("edges") if isinstance(raw.get("edges"), list) else []
    for e in raw_edges:
        if isinstance(e, (list, tuple)) and len(e) >= 2:
            a, b = _slugify(str(e[0]), "loc"), _slugify(str(e[1]), "loc")
            if a in loc_ids and b in loc_ids and a != b:
                key = tuple(sorted((a, b)))
                if key not in seen_e:
                    seen_e.add(key)
                    edges.append([a, b])
    if not edges and len(loc_ids) > 1:
        if topology == "journey":
            # Linear chain A - B - C - D
            for i in range(len(loc_ids) - 1):
                edges.append([loc_ids[i], loc_ids[i + 1]])
        elif topology == "hub":
            # Hub loc_0 connected to all spokes
            for i in range(1, len(loc_ids)):
                edges.append([loc_ids[0], loc_ids[i]])
        else:
            for i in range(len(loc_ids)):
                for j in range(i + 1, len(loc_ids)):
                    edges.append([loc_ids[i], loc_ids[j]])

    # 3. Agent Locations (topology-faithful placement — kills the hardcoded 2-1-1 split!)
    loc_by_agent: Dict[str, str] = {}
    for al in raw.get("agentLocs", []) if isinstance(raw.get("agentLocs"), list) else []:
        if isinstance(al, dict):
            ag = _slugify(str(al.get("agent", "")), "ag")
            lc = _slugify(str(al.get("loc", "")), "loc")
            if ag in agent_ids and lc in loc_ids:
                loc_by_agent[ag] = lc
    for idx, aid in enumerate(agent_ids):
        if aid not in loc_by_agent:
            if topology == "bottle":
                loc_by_agent[aid] = loc_ids[0]
            elif topology == "ensemble":
                # Pack majority into the main gathering room!
                loc_by_agent[aid] = loc_ids[0] if idx < max(3, len(agent_ids) - 1) else loc_ids[-1]
            elif topology == "journey":
                loc_by_agent[aid] = loc_ids[min(idx // 2, len(loc_ids) - 1)]
            else:
                loc_by_agent[aid] = loc_ids[0] if idx < 2 else loc_ids[idx % len(loc_ids)]
    # Enforce bottle/ensemble co-location invariants if topology explicitly requested
    if topology == "bottle":
        for aid in agent_ids:
            loc_by_agent[aid] = loc_ids[0]
    elif len(set(loc_by_agent.values())) == len(agent_ids) and len(agent_ids) >= 2:
        loc_by_agent[agent_ids[1]] = loc_by_agent[agent_ids[0]]
    agent_locs = [{"agent": aid, "loc": loc_by_agent[aid]} for aid in agent_ids]

    # 4. Conserved Linear Items (2 to 5 items)
    items: List[Dict[str, Any]] = []
    seen_it = set()
    for i, it in enumerate((raw.get("items") or [])[:5]):
        if not isinstance(it, dict):
            continue
        iid = _slugify(str(it.get("id") or it.get("name") or f"item_{i+1}"), "it")
        if iid in seen_it:
            iid = f"{iid}_{i+1}"
        seen_it.add(iid)
        hk = str(it.get("holderKind", "heldBy"))
        hid = _slugify(str(it.get("holderId", "")), "h")
        if hk == "atLoc" and hid in loc_ids:
            pass
        elif hid in agent_ids:
            hk = "heldBy"
        else:
            hk = "heldBy" if i < 2 else "atLoc"
            hid = agent_ids[i % len(agent_ids)] if hk == "heldBy" else loc_ids[-1]
        cw = max(5, min(10, int(it.get("chekhovWeight", 8))))
        items.append(
            {
                "id": iid,
                "name": _san(it.get("name") or iid.replace("_", " ").title()),
                "holderKind": hk,
                "holderId": hid,
                "chekhovWeight": cw,
                "hidden": bool(it.get("hidden", i == 1)),
            }
        )
    if len(items) < 2:
        items = [
            {"id": "prime_artifact", "name": "Primary Signifier", "holderKind": "heldBy", "holderId": agent_ids[0], "chekhovWeight": 10, "hidden": False},
            {"id": "decoy_artifact", "name": "Counterfeit Replica", "holderKind": "heldBy", "holderId": agent_ids[1], "chekhovWeight": 7, "hidden": True},
            {"id": "catalyst_object", "name": "Hidden Catalyst", "holderKind": "atLoc", "holderId": loc_ids[-1], "chekhovWeight": 9, "hidden": False},
        ]
    item_ids = [i["id"] for i in items]

    # 5. Facts (3 to 6 facts: ensure at least 1 true and 1 false for Chekhov/Catalyst)
    facts: List[Dict[str, Any]] = []
    seen_f = set()
    for i, f in enumerate((raw.get("facts") or [])[:6]):
        if not isinstance(f, dict):
            continue
        fid = _slugify(str(f.get("id") or f"fact_{i+1}"), "f")
        if fid in seen_f:
            fid = f"{fid}_{i+1}"
        seen_f.add(fid)
        lhint = _slugify(str(f.get("locHint", "")), "loc")
        if lhint not in loc_ids:
            lhint = loc_ids[i % len(loc_ids)]
        facts.append(
            {
                "id": fid,
                "label": _san(f.get("label") or fid.replace("_", " ")),
                "value": bool(f.get("value", i < 2)),
                "locHint": lhint,
            }
        )
    if len(facts) < 2:
        facts = [
            {"id": "hidden_twist", "label": "The central premise hides an inverted truth", "value": True, "locHint": loc_ids[0]},
            {"id": "second_secret", "label": "The authority figure is compromised by the secret", "value": True, "locHint": loc_ids[-1]},
            {"id": "rupture_triggered", "label": "The irreversible reveal has occurred", "value": False, "locHint": loc_ids[0]},
        ]
    if not any(f["value"] is True for f in facts):
        facts[0]["value"] = True
    if not any(f["value"] is False for f in facts):
        facts.append({"id": "climax_unleashed", "label": "The final threshold has permanently opened", "value": False, "locHint": loc_ids[-1]})
    fact_ids = [f["id"] for f in facts]
    fact_val = {f["id"]: f["value"] for f in facts}

    # 6. Beliefs (guarantee rich Dramatic Irony!)
    beliefs: List[Dict[str, Any]] = []
    seen_b = set()
    for b in raw.get("beliefs", []) if isinstance(raw.get("beliefs"), list) else []:
        if not isinstance(b, dict):
            continue
        ag = _slugify(str(b.get("agent", "")), "ag")
        fid = _slugify(str(b.get("factId", "")), "f")
        if ag in agent_ids and fid in fact_ids and (ag, fid) not in seen_b:
            seen_b.add((ag, fid))
            beliefs.append({"agent": ag, "factId": fid, "value": bool(b.get("value", False))})
    # Ensure at least 2 ironic blindspots & 2 true beliefs so confession/anagnorisis fire!
    true_facts = [f["id"] for f in facts if f["value"]]
    if true_facts:
        f0 = true_facts[0]
        if (agent_ids[0], f0) not in seen_b:
            beliefs.append({"agent": agent_ids[0], "factId": f0, "value": True})
            seen_b.add((agent_ids[0], f0))
        if (agent_ids[2 % len(agent_ids)], f0) not in seen_b:
            beliefs.append({"agent": agent_ids[2 % len(agent_ids)], "factId": f0, "value": False})
            seen_b.add((agent_ids[2 % len(agent_ids)], f0))
        if len(true_facts) > 1:
            f1 = true_facts[1]
            if (agent_ids[0], f1) not in seen_b:
                beliefs.append({"agent": agent_ids[0], "factId": f1, "value": False})
                seen_b.add((agent_ids[0], f1))
            if (agent_ids[1], f1) not in seen_b:
                beliefs.append({"agent": agent_ids[1], "factId": f1, "value": True})
                seen_b.add((agent_ids[1], f1))

    # 7. 2nd-order MetaBeliefs (3D epistemic tensor)
    meta_beliefs: List[Dict[str, Any]] = []
    seen_m = set()
    for m in raw.get("metaBeliefs", []) if isinstance(raw.get("metaBeliefs"), list) else []:
        if not isinstance(m, dict):
            continue
        h = _slugify(str(m.get("holder", "")), "ag")
        s = _slugify(str(m.get("subject", "")), "ag")
        fid = _slugify(str(m.get("factId", "")), "f")
        if h in agent_ids and s in agent_ids and h != s and fid in fact_ids and (h, s, fid) not in seen_m:
            seen_m.add((h, s, fid))
            meta_beliefs.append({"holder": h, "subject": s, "factId": fid, "value": bool(m.get("value", False))})
    if not meta_beliefs and true_facts:
        meta_beliefs.append({"holder": agent_ids[0], "subject": agent_ids[1], "factId": true_facts[0], "value": False})
        if len(agent_ids) >= 3:
            meta_beliefs.append({"holder": agent_ids[0], "subject": agent_ids[2], "factId": true_facts[0], "value": False})

    # 8. Symbolic Laws (1-2 laws)
    laws: List[Dict[str, Any]] = []
    seen_law = set()
    for i, l in enumerate((raw.get("laws") or [])[:2]):
        if not isinstance(l, dict):
            continue
        lid = _slugify(str(l.get("id") or f"law_{i+1}"), "law")
        if lid in seen_law:
            lid = f"{lid}_{i+1}"
        seen_law.add(lid)
        enf = _slugify(str(l.get("enforcer", "")), "ag")
        if enf not in agent_ids:
            enf = agent_ids[0]
        ff = _slugify(str(l.get("forbiddenFact", "")), "f")
        if ff not in fact_ids:
            ff = fact_ids[0]
        laws.append({"id": lid, "name": _san(l.get("name") or "Primary Symbolic Taboo"), "enforcer": enf, "forbiddenFact": ff})
    if not laws:
        laws = [{"id": "primary_taboo", "name": "The Unspoken Protocol", "enforcer": agent_ids[0], "forbiddenFact": fact_ids[0]}]
    law_ids = [l["id"] for l in laws]

    # 9. Inviolable Vows
    valid_vow_kinds = {"neverBetray", "neverDeceive", "keepSecret", "obeyLaw", "protectItem", "mustAvenge"}
    vows: List[Dict[str, Any]] = []
    seen_v = set()
    for i, v in enumerate((raw.get("vows") or [])[:6]):
        if not isinstance(v, dict):
            continue
        ag = _slugify(str(v.get("agent", "")), "ag")
        vk = str(v.get("kind", ""))
        tgt = _slugify(str(v.get("target", "")), "t")
        if ag not in agent_ids or vk not in valid_vow_kinds:
            continue
        if vk in ("neverBetray", "neverDeceive") and tgt not in agent_ids:
            continue
        if vk in ("keepSecret", "mustAvenge") and tgt not in fact_ids:
            continue
        if vk == "obeyLaw" and tgt not in law_ids:
            continue
        if vk == "protectItem" and tgt not in item_ids:
            continue
        vid = _slugify(str(v.get("id") or f"v_{i+1}"), "v")
        if vid in seen_v:
            vid = f"{vid}_{i+1}"
        seen_v.add(vid)
        vows.append({"id": vid, "agent": ag, "kind": vk, "target": tgt, "label": _san(v.get("label") or f"{ag} vow ({vk} {tgt})"), "active": True})
    if len(vows) < 3:
        vows = [
            {"id": "v_1", "agent": agent_ids[0], "kind": "obeyLaw", "target": law_ids[0], "label": f"{agents[0]['name']} must uphold {laws[0]['name']}", "active": True},
            {"id": "v_2", "agent": agent_ids[0], "kind": "keepSecret", "target": fact_ids[0], "label": f"{agents[0]['name']} will never confess {facts[0]['label']}", "active": True},
            {"id": "v_3", "agent": agent_ids[2 % len(agent_ids)], "kind": "mustAvenge", "target": fact_ids[0], "label": f"{agents[2 % len(agent_ids)]['name']} must overturn the order upon learning the truth", "active": True},
            {"id": "v_4", "agent": agent_ids[1], "kind": "neverDeceive", "target": agent_ids[-1], "label": f"{agents[1]['name']} will never deceive {agents[-1]['name']}", "active": True},
        ]

    # 10. Goals
    goals: List[Dict[str, str]] = []
    for g in (raw.get("goals") or [])[:4]:
        if not isinstance(g, dict):
            continue
        ag = _slugify(str(g.get("agent", "")), "ag")
        gk = str(g.get("kind", ""))
        a1 = _slugify(str(g.get("arg1", "")), "x")
        a2 = _slugify(str(g.get("arg2", "")), "x") if g.get("arg2") else ""
        a3 = "true" if str(g.get("arg3", "true")).lower() in ("true", "1") else "false"
        if ag not in agent_ids:
            continue
        ok = (
            (gk == "holdItem" and a1 in item_ids)
            or (gk == "agentKnows" and a1 in agent_ids and a2 in fact_ids)
            or (gk in ("lawDefied", "lawEnforced") and a1 in law_ids)
            or (gk == "betrayalOf" and a1 in agent_ids)
        )
        if ok:
            goals.append({"agent": ag, "kind": gk, "arg1": a1, "arg2": a2, "arg3": a3, "label": _san(g.get("label") or f"{ag} goal")})
    if not goals:
        goals = [
            {"agent": agent_ids[1], "kind": "holdItem", "arg1": item_ids[0], "arg2": "", "arg3": "", "label": f"{agents[1]['name']} seizes {items[0]['name']}"},
            {"agent": agent_ids[2 % len(agent_ids)], "kind": "agentKnows", "arg1": agent_ids[2 % len(agent_ids)], "arg2": fact_ids[0], "arg3": "true", "label": f"{agents[2 % len(agent_ids)]['name']} uncovers the hidden truth"},
        ]

    # 11. Relations
    relations: List[Dict[str, Any]] = []
    seen_r = set()
    for r in raw.get("relations", []) if isinstance(raw.get("relations"), list) else []:
        if not isinstance(r, dict):
            continue
        src = _slugify(str(r.get("src", "")), "ag")
        dst = _slugify(str(r.get("dst", "")), "ag")
        if src in agent_ids and dst in agent_ids and src != dst and (src, dst) not in seen_r:
            seen_r.add((src, dst))
            relations.append(
                {
                    "src": src,
                    "dst": dst,
                    "trust": max(-5, min(5, int(r.get("trust", 0)))),
                    "desire": max(0, min(5, int(r.get("desire", 0)))),
                    "suspicion": max(0, min(5, int(r.get("suspicion", 1)))),
                    "debt": max(0, min(5, int(r.get("debt", 0)))),
                }
            )
    if len(relations) < 3:
        relations = [
            {"src": agent_ids[0], "dst": agent_ids[1], "trust": 3, "desire": 0, "suspicion": 1, "debt": 1},
            {"src": agent_ids[1], "dst": agent_ids[0], "trust": -1, "desire": 1, "suspicion": 4, "debt": 2},
            {"src": agent_ids[2 % len(agent_ids)], "dst": agent_ids[0], "trust": -2, "desire": 0, "suspicion": 4, "debt": 0},
            {"src": agent_ids[-1], "dst": agent_ids[2 % len(agent_ids)], "trust": 3, "desire": 0, "suspicion": 0, "debt": 1},
        ]

    # 12. Oppositions
    oppositions: List[Dict[str, Any]] = []
    for i, op in enumerate((raw.get("oppositions") or [])[:2]):
        if not isinstance(op, dict):
            continue
        oppositions.append(
            {
                "id": _slugify(str(op.get("id") or f"opp_{i+1}"), "opp"),
                "poleA": _san(op.get("poleA") or "Order"),
                "poleB": _san(op.get("poleB") or "Truth"),
                "tension": max(2, min(8, int(op.get("tension", 5)))),
            }
        )
    if not oppositions:
        oppositions = fallback["oppositions"]

    # 13. Suggested Propositions
    suggestions = raw.get("suggestedPropositions")
    if not isinstance(suggestions, list) or not suggestions:
        suggestions = [
            {"category": "Inviolable Vow", "leanHint": f"Vow({vows[0]['agent']}, {vows[0]['kind']} {vows[0]['target']})", "explanation": vows[0]["label"]},
            {"category": "Hidden Twist", "leanHint": f"Env.facts[{facts[0]['id']}] = {facts[0]['value']}", "explanation": facts[0]["label"]},
            {"category": "Symbolic Law", "leanHint": f"SymbolicLaw({laws[0]['id']}, forbidden={laws[0]['forbiddenFact']})", "explanation": laws[0]["name"]},
            {"category": "Linear Chekhov", "leanHint": f"LinearItem({items[0]['id']}, w={items[0]['chekhovWeight']})", "explanation": f"{items[0]['name']} is conserved across every beat."},
        ]

    name = _san(raw.get("name") or fallback["name"])
    world_id = f"custom-{_slugify(name, 'world')}"
    valid_styles = {
        "gothic_analytical",
        "lyrical_tragedy",
        "rain_noir",
        "calvino_modernist",
        "raw_minimalist",
        "witty_satire",
        "screenplay_sorkin",
        "screenplay_coen",
        "screenplay_pinter",
        "screenplay_wilder",
    }
    style_rec = str(raw.get("recommendedStyle", "calvino_modernist"))
    if style_rec not in valid_styles:
        style_rec = "calvino_modernist"

    raw_palette = raw.get("imageryPalette") if isinstance(raw.get("imageryPalette"), dict) else {}
    imagery_palette = {
        "visualMotifs": [str(x).strip() for x in (raw_palette.get("visualMotifs") or []) if str(x).strip()][:5],
        "lightingAndWeather": str(raw_palette.get("lightingAndWeather") or "").strip(),
        "soundscape": [str(x).strip() for x in (raw_palette.get("soundscape") or []) if str(x).strip()][:5],
        "physicalBusiness": [str(x).strip() for x in (raw_palette.get("physicalBusiness") or []) if str(x).strip()][:5],
    }
    character_voices = {
        a["id"]: {
            "name": a["name"],
            "archetype": a["archetype"],
            "speechCadence": a.get("speechCadence") or "",
            "physicalTell": a.get("physicalTell") or "",
        }
        for a in agents
    }
    inferred_topo = topology if topology != "auto" else (
        "bottle" if len(locations) == 1 else ("ensemble" if len(agents) >= 5 else "split")
    )

    return {
        "id": world_id,
        "name": name,
        "subtitle": _san(raw.get("subtitle") or fallback["subtitle"]),
        "topology": inferred_topo,
        "philosophicalFrame": _san(raw.get("philosophicalFrame") or fallback["philosophicalFrame"]),
        "recommendedStyle": style_rec,
        "imageryPalette": imagery_palette,
        "characterVoices": character_voices,
        "userPrompt": user_prompt,
        "custom": True,
        "agents": agents,
        "locations": locations,
        "edges": edges,
        "agentLocs": agent_locs,
        "items": items,
        "facts": facts,
        "beliefs": beliefs,
        "metaBeliefs": meta_beliefs,
        "vows": vows,
        "goals": goals,
        "relations": relations,
        "laws": laws,
        "oppositions": oppositions,
        "suggestedPropositions": suggestions,
    }


def world_dict_to_wspec(w: Dict[str, Any]) -> str:
    """Serializes a normalized custom world dict to Lean 4 `.wspec` format."""
    lines = [
        f"WORLD|{_san(w['id'])}|{_san(w['name'])}|{_san(w['subtitle'])}|{_san(w['philosophicalFrame'])}|true"
    ]
    for a in w["agents"]:
        lines.append(f"AGENT|{a['id']}|{_san(a['name'])}|{_san(a['archetype'])}")
    for l in w["locations"]:
        lines.append(f"LOC|{l['id']}|{_san(l['name'])}")
    for e in w["edges"]:
        lines.append(f"EDGE|{e[0]}|{e[1]}")
    for al in w["agentLocs"]:
        lines.append(f"AGENTLOC|{al['agent']}|{al['loc']}")
    for it in w["items"]:
        lines.append(
            f"ITEM|{it['id']}|{_san(it['name'])}|{it['holderKind']}|{it['holderId']}|{it['chekhovWeight']}|{'true' if it.get('hidden') else 'false'}"
        )
    for f in w["facts"]:
        lines.append(f"FACTDEF|{f['id']}|{_san(f['label'])}|{f.get('locHint', '')}")
        lines.append(f"FACT|{f['id']}|{'true' if f['value'] else 'false'}")
    for b in w["beliefs"]:
        lines.append(f"BELIEF|{b['agent']}|{b['factId']}|{'true' if b['value'] else 'false'}")
    for m in w["metaBeliefs"]:
        lines.append(f"META|{m['holder']}|{m['subject']}|{m['factId']}|{'true' if m['value'] else 'false'}")
    for v in w["vows"]:
        lines.append(
            f"VOW|{v['id']}|{v['agent']}|{v['kind']}|{v['target']}|{_san(v['label'])}|{'true' if v.get('active', True) else 'false'}"
        )
    for g in w["goals"]:
        lines.append(
            f"GOAL|{g['agent']}|{g['kind']}|{g.get('arg1','')}|{g.get('arg2','')}|{g.get('arg3','')}|{_san(g['label'])}"
        )
    for r in w["relations"]:
        lines.append(f"REL|{r['src']}|{r['dst']}|{r['trust']}|{r['desire']}|{r['suspicion']}|{r['debt']}")
    for l in w["laws"]:
        lines.append(f"LAW|{l['id']}|{_san(l['name'])}|{l['enforcer']}|{l['forbiddenFact']}|true")
    for op in w["oppositions"]:
        lines.append(f"OPP|{op['id']}|{_san(op['poleA'])}|{_san(op['poleB'])}|{op['tension']}")
    return "\n".join(lines) + "\n"


def save_custom_world(w: Dict[str, Any]) -> Tuple[Path, Path]:
    CUSTOM_WORLDS_DIR.mkdir(parents=True, exist_ok=True)
    slug = w["id"]
    json_path = CUSTOM_WORLDS_DIR / f"{slug}.json"
    wspec_path = CUSTOM_WORLDS_DIR / f"{slug}.wspec"
    json_path.write_text(json.dumps(w, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    wspec_path.write_text(world_dict_to_wspec(w), encoding="utf-8")
    return json_path, wspec_path


def get_custom_world_paths(world_id: str) -> Optional[Tuple[Path, Path]]:
    if not world_id or "/" in world_id or ".." in world_id:
        return None
    jp = CUSTOM_WORLDS_DIR / f"{world_id}.json"
    wp = CUSTOM_WORLDS_DIR / f"{world_id}.wspec"
    if jp.exists() and wp.exists():
        return jp, wp
    return None


def list_custom_worlds_meta() -> List[Dict[str, Any]]:
    if not CUSTOM_WORLDS_DIR.exists():
        return []
    out: List[Dict[str, Any]] = []
    for jp in sorted(CUSTOM_WORLDS_DIR.glob("*.json")):
        try:
            d = json.loads(jp.read_text(encoding="utf-8"))
            out.append(d)
        except Exception:
            continue
    return out


def conjure_world(
    user_prompt: str,
    twist_mode: str = "surprise",
    provider: str = "ollama",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
    topology: str = "auto",
    medium: str = "short_story",
    lens: str = "balanced",
) -> Dict[str, Any]:
    """Synthesizes a brand-new custom world from a plain-English story prompt and saves `.json` + `.wspec`."""
    prompt_text = _architect_prompt(user_prompt, twist_mode, topology=topology, medium=medium, lens=lens)
    note = ""
    raw_world: Optional[Dict[str, Any]] = None
    used_provider = provider
    used_model = model or ""

    if provider == "ollama":
        try:
            # Prefer a general/coder model installed locally
            chosen = model or "qwen2.5-coder:7b"
            used_model = chosen
            raw_world = _call_ollama_json(prompt_text, chosen)
        except Exception as exc:
            note = f"Local Ollama Architect fallback ({exc}); synthesized via Smart Creative Architect."
            used_provider = "instant"
            used_model = "wonder-architect-v1"
            raw_world = _procedural_fallback_world(user_prompt, twist_mode)
    elif provider == "gemini":
        key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if not key:
            raise ValueError("Gemini API key required (enter in Architect panel or GEMINI_API_KEY env).")
        used_model = model or DEFAULT_GEMINI_MODEL
        raw_world = _call_gemini_json(prompt_text, key, used_model)
    elif provider == "openai":
        key = api_key or os.environ.get("OPENAI_API_KEY")
        if not key:
            raise ValueError("OpenAI API key required (open 🧠 AI Brain in top bar or set OPENAI_API_KEY).")
        used_model = model or "gpt-4.1-mini"
        raw_world = _call_openai_json(prompt_text, key, used_model)
    elif provider == "anthropic":
        key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise ValueError("Anthropic API key required (open 🧠 AI Brain in top bar or set ANTHROPIC_API_KEY).")
        used_model = model or "claude-sonnet-4-20250514"
        raw_world = _call_anthropic_json(prompt_text, key, used_model)
    else:
        used_provider = "instant"
        used_model = "wonder-architect-v1"
        raw_world = _procedural_fallback_world(user_prompt, twist_mode)

    normalized = normalize_and_repair_world(raw_world or {}, user_prompt, topology_hint=topology)
    normalized["architectProvider"] = used_provider
    normalized["architectModel"] = used_model
    if note:
        normalized["architectNote"] = note
    _, wspec_path = save_custom_world(normalized)
    normalized["wspecPath"] = str(wspec_path)
    return normalized


def _draft_extraction_prompt(draft_text: str, goal_mode: str, guidance: str) -> str:
    goal_desc = {
        "ending": "Set up the world right at the current turning point of the draft so the next 4–5 Lean transitions deliver a devastating, inevitable, unforgettable ENDING.",
        "continuation": "Set up the world right where the draft leaves off so the next 4–5 Lean transitions escalate the stakes, deepen secrets, and open a gripping next movement.",
        "twist": "Uncover a hidden reinterpretation of what already happened in the draft (an unseen betrayal, inverted identity, or secret motive) so the next 4–5 Lean transitions detonate a jaw-dropping twist.",
    }.get(goal_mode, "Continue the draft faithfully into a surprising, logically airtight climax.")

    extra_note = f"\nAUTHOR'S EXTRA GUIDANCE:\n{guidance}\n" if guidance.strip() else ""

    return f"""You are a literary story analyst and formal narrative architect for WonderSlop.
Read the author's UNFINISHED STORY DRAFT below and reduce its current narrative state—right at the moment the draft stops—into a mathematically tight 3-plane narrative world JSON (`Env × Inner × Extra`) so our Lean 4 engine can derive airtight continuations and endings.

AUTHOR'S UNFINISHED DRAFT:
\"\"\"{draft_text[:9000]}\"\"\"
{extra_note}
GOAL FOR WHAT HAPPENS NEXT:
{goal_desc}

RETURN ONLY VALID JSON (no commentary before or after) matching this EXACT schema:
{{
  "name": "Evocative 2-5 word title fitting the author's draft",
  "subtitle": "Short continuation/ending tagline",
  "philosophicalFrame": "1-2 sentences summarizing the core tension at the exact moment the draft pauses",
  "recommendedStyle": "gothic_analytical" | "lyrical_tragedy" | "rain_noir" | "calvino_modernist",
  "agents": [
    {{"id": "short_snake_id", "name": "Character Name from the draft", "archetype": "2-3 word role"}}
  ],
  "locations": [
    {{"id": "loc_id", "name": "Location from (or adjacent to) the draft"}}
  ],
  "agentLocs": [
    {{"agent": "agent_id", "loc": "loc_id"}}
  ],
  "items": [
    {{"id": "item_id", "name": "Key physical object / Chekhov's gun in the draft", "holderKind": "heldBy" | "atLoc", "holderId": "agent_or_loc_id", "chekhovWeight": 9, "hidden": false}}
  ],
  "facts": [
    {{"id": "fact_id", "label": "Key truth or hidden twist implied by the draft", "value": true, "locHint": "loc_id"}}
  ],
  "beliefs": [
    {{"agent": "agent_id", "factId": "fact_id", "value": false}}
  ],
  "metaBeliefs": [
    {{"holder": "agent_a", "subject": "agent_b", "factId": "fact_id", "value": false}}
  ],
  "vows": [
    {{"id": "v_1", "agent": "agent_id", "kind": "neverBetray" | "neverDeceive" | "keepSecret" | "obeyLaw" | "protectItem" | "mustAvenge", "target": "valid_id", "label": "Plain-English unbreakable character rule extracted from the draft"}}
  ],
  "goals": [
    {{"agent": "agent_id", "kind": "holdItem" | "agentKnows" | "lawDefied" | "lawEnforced" | "betrayalOf", "arg1": "id", "arg2": "optional_fact_id", "arg3": "true", "label": "What this character wants next"}}
  ],
  "relations": [
    {{"src": "agent_a", "dst": "agent_b", "trust": 2, "desire": 1, "suspicion": 3, "debt": 1}}
  ],
  "laws": [
    {{"id": "law_1", "name": "Unspoken rule, social taboo, or institution governing the draft", "enforcer": "agent_id", "forbiddenFact": "fact_id"}}
  ],
  "oppositions": [
    {{"id": "opp_1", "poleA": "Thematic Pole A", "poleB": "Thematic Pole B", "tension": 6}}
  ],
  "suggestedPropositions": [
    {{"category": "Extracted Character Rule" | "Hidden Secret" | "Chekhov Object" | "Unspoken Taboo" | "Possible Twist", "leanHint": "Formal proposition summary", "explanation": "Plain-English explanation tied directly to the author's draft"}}
  ]
}}

STRICT RULES:
1. Preserve the EXACT character names, places, and key objects from the author's draft (if fewer than 4 characters appear, introduce 1-2 natural implied characters like an unseen witness or rival to round out 4 agents).
2. Place at least 2 characters in the SAME location where the draft currently pauses so the continuation moves immediately.
3. Extract 3 conserved physical objects from the draft (or natural latent Chekhov items).
4. Include at least 2 true hidden facts that key characters currently believe are FALSE (so revelations & twists can detonate!) and 1 FALSE fact that an irreversible climax action can make TRUE.
"""


def _heuristic_extract_from_draft(draft_text: str, goal_mode: str, guidance: str) -> Dict[str, Any]:
    """Smart, zero-latency NLP-style heuristic extractor for unfinished drafts when Ollama/API is unavailable."""
    # Extract candidate proper names (capitalized words not at sentence start)
    stop_caps = {
        "The", "A", "An", "In", "On", "At", "To", "From", "By", "With", "For", "Of", "And", "But", "Or",
        "He", "She", "They", "We", "You", "It", "This", "That", "There", "Here", "When", "Where", "While",
        "After", "Before", "Inside", "Outside", "Still", "Yet", "Then", "Now", "Once", "Even", "Every",
        "Nothing", "Something", "Someone", "No", "Yes", "Not", "Never", "Always", "All", "My", "His", "Her",
        "Their", "Our", "If", "As", "So", "What", "Who", "Why", "How", "Chapter", "Part", "Prologue",
        "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
        "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December",
    }
    place_preps = {"from", "in", "to", "at", "off", "near", "into", "across", "through"}
    tokens = re.findall(r"[A-Za-z']+", draft_text)
    freq: Dict[str, int] = {}
    first_pos: Dict[str, int] = {}
    for idx_t, tok in enumerate(tokens):
        base = tok.split("'")[0]
        if len(base) < 3 or not base[0].isupper() or not base[1:].islower():
            continue
        if base in stop_caps:
            continue
        prev = tokens[idx_t - 1].lower() if idx_t > 0 else ""
        # Skip likely place names immediately following spatial prepositions unless seen elsewhere as a person
        if prev in place_preps and base not in freq:
            continue
        freq[base] = freq.get(base, 0) + 1
        if base not in first_pos:
            first_pos[base] = idx_t

    top_names = [k for k, _ in sorted(freq.items(), key=lambda kv: (-kv[1], first_pos[kv[0]]))[:4]]
    defaults = ["Mara", "Julian", "Evelyn", "The Stranger"]
    while len(top_names) < 4:
        cand = defaults[len(top_names)]
        if cand not in top_names:
            top_names.append(cand)

    agents = [
        {"id": _slugify(top_names[0], "a1"), "name": top_names[0], "archetype": "Protagonist"},
        {"id": _slugify(top_names[1], "a2"), "name": top_names[1], "archetype": "Confidant / Foil"},
        {"id": _slugify(top_names[2], "a3"), "name": top_names[2], "archetype": "Keeper of the Secret"},
        {"id": _slugify(top_names[3], "a4"), "name": top_names[3], "archetype": "Unseen Catalyst"},
    ]
    a0, a1, a2, a3 = [a["id"] for a in agents]

    # Detect evocative physical nouns / objects mentioned in the draft
    low = draft_text.lower()
    obj_bank = [
        ("letter", "Unopened Letter"), ("key", "Tarnished Key"), ("ring", "Signet Ring"),
        ("notebook", "Stained Notebook"), ("ledger", "Hidden Ledger"), ("photograph", "Faded Photograph"),
        ("knife", "Ivory Knife"), ("gun", "Loaded Revolver"), ("vial", "Glass Vial"),
        ("locket", "Silver Locket"), ("map", "Folded Map"), ("tape", "Cassette Tape"),
        ("phone", "Locked Phone"), ("watch", "Stopped Watch"), ("mirror", "Cracked Mirror"),
        ("diary", "Locked Diary"), ("coat", "Rain-Soaked Coat"), ("file", "Sealed Dossier"),
        ("card", "Marked Card"), ("bottle", "Amber Bottle"), ("box", "Brass Box"),
        ("coin", "Old Coin"), ("egg", "Strange Egg"), ("glass", "Shattered Glass"),
    ]
    found_objs = [(k, lbl) for k, lbl in obj_bank if k in low][:3]
    fallback_objs = [("sealed_note", "The Unread Note"), ("false_token", "The Decoy Token"), ("hidden_key", "The Kept Key")]
    while len(found_objs) < 3:
        found_objs.append(fallback_objs[len(found_objs)])

    loc_bank = [
        ("kitchen", "The Kitchen"), ("attic", "The Attic"), ("library", "The Library"),
        ("hall", "The Main Hall"), ("station", "The Train Station"), ("bar", "The Dim Bar"),
        ("office", "The Locked Office"), ("garden", "The Rain Garden"), ("room", "The Quiet Room"),
        ("cabin", "The Cabin"), ("ship", "The Observation Deck"), ("street", "The Wet Street"),
        ("house", "The Old House"), ("archive", "The Archive"), ("cafe", "The Corner Cafe"),
    ]
    found_locs = [(k, lbl) for k, lbl in loc_bank if k in low][:3]
    fallback_locs = [("main_room", "The Present Room"), ("back_chamber", "The Inner Chamber"), ("threshold", "The Outer Threshold")]
    while len(found_locs) < 3:
        found_locs.append(fallback_locs[len(found_locs)])

    l0, l1, l2 = found_locs[0][0], found_locs[1][0], found_locs[2][0]

    # Derive a poetic title from the opening words
    first_line = next((ln.strip() for ln in draft_text.splitlines() if ln.strip()), "Untitled Draft")
    title_words = [w for w in re.findall(r"[A-Za-z']+", first_line) if len(w) > 2][:4]
    title = " ".join(w.capitalize() for w in title_words) if title_words else f"{top_names[0]}'s Turning Point"
    if len(title) > 36:
        title = title[:36].rsplit(" ", 1)[0]

    goal_phrase = {
        "ending": "Airtight Ending Continuation",
        "continuation": "Next Movement Expansion",
        "twist": "Hidden-Twist Continuation",
    }.get(goal_mode, "Draft Continuation")

    return {
        "name": title,
        "subtitle": f"{goal_phrase} · Built from your draft ({len(draft_text.split())} words)",
        "philosophicalFrame": (
            f"Extracted right where your draft pauses with {top_names[0]} and {top_names[1]}. "
            + (f"Author guidance: {guidance[:140]}" if guidance.strip() else "Built around the unspoken secret and physical objects already planted in your pages.")
        ),
        "recommendedStyle": "calvino_modernist",
        "agents": agents,
        "locations": [{"id": lid, "name": lname} for lid, lname in found_locs],
        "agentLocs": [
            {"agent": a0, "loc": l0},
            {"agent": a1, "loc": l0},
            {"agent": a2, "loc": l1},
            {"agent": a3, "loc": l2},
        ],
        "items": [
            {"id": found_objs[0][0], "name": found_objs[0][1], "holderKind": "heldBy", "holderId": a0, "chekhovWeight": 10, "hidden": False},
            {"id": found_objs[1][0], "name": found_objs[1][1], "holderKind": "heldBy", "holderId": a1, "chekhovWeight": 7, "hidden": True},
            {"id": found_objs[2][0], "name": found_objs[2][1], "holderKind": "atLoc", "holderId": l1, "chekhovWeight": 9, "hidden": False},
        ],
        "facts": [
            {"id": "hidden_motive", "label": f"{top_names[1]} has been concealing the real reason they are here", "value": True, "locHint": l1},
            {"id": "past_betrayal", "label": f"The event that set the draft in motion was engineered by {top_names[2]}", "value": True, "locHint": l2},
            {"id": "final_reckoning", "label": f"The truth surrounding {found_objs[0][1]} has broken into the open", "value": False, "locHint": l0},
        ],
        "beliefs": [
            {"agent": a0, "factId": "hidden_motive", "value": False},
            {"agent": a0, "factId": "past_betrayal", "value": False},
            {"agent": a1, "factId": "hidden_motive", "value": True},
            {"agent": a1, "factId": "past_betrayal", "value": False},
            {"agent": a2, "factId": "hidden_motive", "value": True},
            {"agent": a2, "factId": "past_betrayal", "value": True},
            {"agent": a3, "factId": "past_betrayal", "value": True},
        ],
        "metaBeliefs": [
            {"holder": a1, "subject": a0, "factId": "hidden_motive", "value": False},
            {"holder": a2, "subject": a1, "factId": "past_betrayal", "value": False},
            {"holder": a0, "subject": a1, "factId": "hidden_motive", "value": False},
        ],
        "vows": [
            {"id": "v_1", "agent": a0, "kind": "neverBetray", "target": a1, "label": f"{top_names[0]} refuses to betray {top_names[1]}"},
            {"id": "v_2", "agent": a1, "kind": "keepSecret", "target": "hidden_motive", "label": f"{top_names[1]} is determined not to confess their hidden motive"},
            {"id": "v_3", "agent": a2, "kind": "obeyLaw", "target": "unspoken_pact", "label": f"{top_names[2]} enforces the unspoken pact of silence"},
            {"id": "v_4", "agent": a0, "kind": "mustAvenge", "target": "past_betrayal", "label": f"Once {top_names[0]} learns who engineered the past, they cannot stay passive"},
        ],
        "goals": [
            {"agent": a0, "kind": "agentKnows", "arg1": a0, "arg2": "past_betrayal", "arg3": "true", "label": f"{top_names[0]} uncovers what really happened"},
            {"agent": a1, "kind": "holdItem", "arg1": found_objs[0][0], "arg2": "", "arg3": "", "label": f"{top_names[1]} secures {found_objs[0][1]}"},
            {"agent": a2, "kind": "lawEnforced", "arg1": "unspoken_pact", "arg2": "", "arg3": "", "label": f"{top_names[2]} keeps the silence intact"},
        ],
        "relations": [
            {"src": a0, "dst": a1, "trust": 3, "desire": 1, "suspicion": 1, "debt": 1},
            {"src": a1, "dst": a0, "trust": 1, "desire": 1, "suspicion": 3, "debt": 2},
            {"src": a2, "dst": a0, "trust": -1, "desire": 0, "suspicion": 4, "debt": 1},
            {"src": a3, "dst": a0, "trust": 2, "desire": 0, "suspicion": 0, "debt": 1},
        ],
        "laws": [
            {"id": "unspoken_pact", "name": "The Unspoken Pact of Silence", "enforcer": a2, "forbiddenFact": "past_betrayal"},
        ],
        "oppositions": [
            {"id": "loyalty_truth", "poleA": "Loyalty to the Familiar", "poleB": "The Uncomfortable Truth", "tension": 6},
            {"id": "silence_reckoning", "poleA": "Kept Silence", "poleB": "Open Reckoning", "tension": 5},
        ],
        "suggestedPropositions": [
            {"category": "Extracted Character Rule", "leanHint": f"{top_names[0]} will never betray {top_names[1]}", "explanation": "Toggle this off if you want your protagonist capable of a cold betrayal."},
            {"category": "Hidden Secret", "leanHint": f"{top_names[1]} hides their real motive while {top_names[0]} trusts them", "explanation": "Creates dramatic irony ready to detonate in a reveal."},
            {"category": "Chekhov Object", "leanHint": f"{found_objs[0][1]} (conserved object)", "explanation": f"Detected in your draft — Lean guarantees {found_objs[0][1]} pays off cleanly."},
            {"category": "Unspoken Taboo", "leanHint": "The Unspoken Pact of Silence", "explanation": f"Enforced by {top_names[2]}; breaking it forces the climax."},
        ],
    }


def extract_world_from_draft(
    draft_text: str,
    goal_mode: str = "ending",
    guidance: str = "",
    provider: str = "ollama",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Reduces an author's unfinished short story draft into formal Lean 4 propositions + `.wspec` world,
    preserving the author's exact draft text so StoryWeaver can seamlessly continue or finish it!"""
    clean_draft = draft_text.strip()
    if len(clean_draft) < 30:
        raise ValueError("Please paste at least a couple of sentences of your draft so WonderSlop has something to work with.")

    prompt_text = _draft_extraction_prompt(clean_draft, goal_mode, guidance)
    note = ""
    raw_world: Optional[Dict[str, Any]] = None
    used_provider = provider
    used_model = model or ""

    if provider == "ollama":
        try:
            chosen = model or "qwen2.5-coder:7b"
            used_model = chosen
            raw_world = _call_ollama_json(prompt_text, chosen)
        except Exception as exc:
            note = f"Ollama extraction fallback ({exc}); extracted via Instant Literary Analyzer."
            used_provider = "instant"
            used_model = "wonder-draft-analyzer-v1"
            raw_world = _heuristic_extract_from_draft(clean_draft, goal_mode, guidance)
    elif provider == "gemini":
        key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if not key:
            raise ValueError("Gemini API key required.")
        used_model = model or DEFAULT_GEMINI_MODEL
        raw_world = _call_gemini_json(prompt_text, key, used_model)
    elif provider == "openai":
        key = api_key or os.environ.get("OPENAI_API_KEY")
        if not key:
            raise ValueError("OpenAI API key required.")
        used_model = model or "gpt-4.1-mini"
        raw_world = _call_openai_json(prompt_text, key, used_model)
    elif provider == "anthropic":
        key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise ValueError("Anthropic API key required.")
        used_model = model or "claude-sonnet-4-20250514"
        raw_world = _call_anthropic_json(prompt_text, key, used_model)
    else:
        used_provider = "instant"
        used_model = "wonder-draft-analyzer-v1"
        raw_world = _heuristic_extract_from_draft(clean_draft, goal_mode, guidance)

    normalized = normalize_and_repair_world(raw_world or {}, guidance or clean_draft[:200])
    normalized["isDraftContinuation"] = True
    normalized["draftGoalMode"] = goal_mode
    normalized["draftGuidance"] = guidance
    normalized["sourceDraft"] = clean_draft
    normalized["sourceDraftParagraphs"] = [
        p.strip() for p in re.split(r"\n\s*\n+", clean_draft) if p.strip()
    ] or [clean_draft]
    normalized["architectProvider"] = used_provider
    normalized["architectModel"] = used_model
    if note:
        normalized["architectNote"] = note
    _, wspec_path = save_custom_world(normalized)
    normalized["wspecPath"] = str(wspec_path)
    return normalized


def _lean_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _wire_to_lean_action(wire: str) -> str:
    parts = wire.split("|")
    k = parts[0]
    if k == "move":
        return f".move {_lean_str(parts[1])} {_lean_str(parts[2])}"
    if k == "take":
        return f".take {_lean_str(parts[1])} {_lean_str(parts[2])}"
    if k == "swap":
        return f".swap {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])} {_lean_str(parts[4])}"
    if k == "useChekhov":
        return f".useChekhov {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])} {_lean_str(parts[4])}"
    if k == "observe":
        return f".observe {_lean_str(parts[1])} {_lean_str(parts[2])}"
    if k == "deduce":
        return f".deduce {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])}"
    if k == "confess":
        return f".confess {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])}"
    if k == "deceive":
        return f".deceive {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])} {parts[4]}"
    if k == "realize":
        return f".realize {_lean_str(parts[1])} {_lean_str(parts[2])}"
    if k == "defyLaw":
        return f".defyLaw {_lean_str(parts[1])} {_lean_str(parts[2])}"
    if k == "enforceLaw":
        return f".enforceLaw {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])}"
    if k == "forgePact":
        return f".forgePact {_lean_str(parts[1])} {_lean_str(parts[2])}"
    if k == "betray":
        return f".betray {_lean_str(parts[1])} {_lean_str(parts[2])}"
    if k == "give":
        return f".give {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])}"
    if k == "steal":
        return f".steal {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])}"
    if k == "hideItem":
        return f".hideItem {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])}"
    if k == "summon":
        return f".summon {_lean_str(parts[1])} {_lean_str(parts[2])}"
    if k == "sabotage":
        return f".sabotage {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])}"
    if k == "catalyst":
        return f".catalyst {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])} {_lean_str(parts[4])}"
    if k == "eavesdrop":
        return f".eavesdrop {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])}"
    if k == "misread":
        return f".misread {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])} {parts[4]}"
    if k == "forgive":
        return f".forgive {_lean_str(parts[1])} {_lean_str(parts[2])}"
    if k == "blackmail":
        return f".blackmail {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])}"
    if k == "exposePublicly":
        return f".exposePublicly {_lean_str(parts[1])} {_lean_str(parts[2])}"
    if k == "tempt":
        return f".tempt {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])}"
    if k == "shareMeal":
        return f".shareMeal {_lean_str(parts[1])} {_lean_str(parts[2])}"
    if k == "linger":
        return f".linger {_lean_str(parts[1])} {_lean_str(parts[2])}"
    if k == "confideTrivial":
        return f".confideTrivial {_lean_str(parts[1])} {_lean_str(parts[2])}"
    if k == "supplement":
        return f".supplement {_lean_str(parts[1])} {_lean_str(parts[2])} {_lean_str(parts[3])} {_lean_str(parts[4])}"
    if k == "transmuteVow":
        nk_kind, nk_tgt = parts[3].split(":", 1)
        return f".transmuteVow {_lean_str(parts[1])} {_lean_str(parts[2])} (.{nk_kind} {_lean_str(nk_tgt)}) {_lean_str(parts[4])}"
    raise ValueError(f"Unsupported action wire: {wire}")


def _lean_bool(b: bool) -> str:
    return "true" if b else "false"


def _lean_holder(kind: str, hid: str) -> str:
    if kind == "atLoc":
        return f".atLoc {_lean_str(hid)}"
    if kind == "consumed":
        return f".consumed {_lean_str(hid)}"
    return f".heldBy {_lean_str(hid)}"


def _lean_vow_kind(kind: str, target: str) -> str:
    return f".{kind} {_lean_str(target)}"


def _lean_goal_kind(g: Dict[str, Any]) -> str:
    k = g["kind"]
    if k == "agentKnows":
        val = "true" if str(g.get("arg3", "true")).lower() in ("true", "1") else "false"
        return f".agentKnows {_lean_str(g['arg1'])} {_lean_str(g['arg2'])} {val}"
    return f".{k} {_lean_str(g['arg1'])}"


def _world_dict_to_lean_literal(w: Dict[str, Any]) -> str:
    agents_s = ",\n    ".join(
        f"{{ id := {_lean_str(a['id'])}, name := {_lean_str(a['name'])}, archetype := {_lean_str(a['archetype'])} }}"
        for a in w["agents"]
    )
    fdefs_s = ",\n    ".join(
        f"{{ id := {_lean_str(f['id'])}, label := {_lean_str(f['label'])}, locHint := {_lean_str(f.get('locHint', ''))} }}"
        for f in w["facts"]
    )
    locs_s = ",\n      ".join(
        f"{{ id := {_lean_str(l['id'])}, name := {_lean_str(l['name'])} }}"
        for l in w["locations"]
    )
    edges_s = ", ".join(f"({_lean_str(e[0])}, {_lean_str(e[1])})" for e in w["edges"])
    alocs_s = ", ".join(f"({_lean_str(al['agent'])}, {_lean_str(al['loc'])})" for al in w["agentLocs"])
    items_s = ",\n      ".join(
        f"{{ id := {_lean_str(it['id'])}, name := {_lean_str(it['name'])}, holder := {_lean_holder(it['holderKind'], it['holderId'])}, chekhovWeight := {int(it['chekhovWeight'])}, hidden := {_lean_bool(bool(it.get('hidden', False)))} }}"
        for it in w["items"]
    )
    facts_s = ",\n      ".join(
        f"({_lean_str(f['id'])}, {_lean_bool(bool(f['value']))})" for f in w["facts"]
    )
    bels_s = ",\n      ".join(
        f"{{ agent := {_lean_str(b['agent'])}, factId := {_lean_str(b['factId'])}, value := {_lean_bool(bool(b['value']))} }}"
        for b in w["beliefs"]
    )
    metas_s = ",\n      ".join(
        f"{{ holder := {_lean_str(m['holder'])}, subject := {_lean_str(m['subject'])}, factId := {_lean_str(m['factId'])}, value := {_lean_bool(bool(m['value']))} }}"
        for m in w["metaBeliefs"]
    )
    vows_s = ",\n      ".join(
        f"{{ id := {_lean_str(v['id'])}, agent := {_lean_str(v['agent'])}, kind := {_lean_vow_kind(v['kind'], v['target'])}, label := {_lean_str(v['label'])}, active := {_lean_bool(bool(v.get('active', True)))} }}"
        for v in w["vows"]
    )
    goals_s = ",\n      ".join(
        f"{{ agent := {_lean_str(g['agent'])}, kind := {_lean_goal_kind(g)}, label := {_lean_str(g['label'])} }}"
        for g in w["goals"]
    )
    rels_s = ",\n      ".join(
        f"{{ src := {_lean_str(r['src'])}, dst := {_lean_str(r['dst'])}, trust := {int(r['trust'])}, desire := {int(r['desire'])}, suspicion := {int(r['suspicion'])}, debt := {int(r['debt'])} }}"
        for r in w["relations"]
    )
    laws_s = ",\n      ".join(
        f"{{ id := {_lean_str(l['id'])}, name := {_lean_str(l['name'])}, enforcer := {_lean_str(l['enforcer'])}, forbiddenFact := {_lean_str(l['forbiddenFact'])}, active := true }}"
        for l in w["laws"]
    )
    opps_s = ",\n      ".join(
        f"{{ id := {_lean_str(o['id'])}, poleA := {_lean_str(o['poleA'])}, poleB := {_lean_str(o['poleB'])}, tension := {int(o['tension'])} }}"
        for o in w["oppositions"]
    )

    return f"""{{
  step := 0
  allowSupplements := true
  agents := [
    {agents_s}
  ]
  factDefs := [
    {fdefs_s}
  ]
  env := {{
    locations := [
      {locs_s}
    ]
    edges := [{edges_s}]
    agentLocs := [{alocs_s}]
    items := [
      {items_s}
    ]
    facts := [
      {facts_s}
    ]
  }}
  inner := {{
    beliefs := [
      {bels_s}
    ]
    metaBeliefs := [
      {metas_s}
    ]
    vows := [
      {vows_s}
    ]
    goals := [
      {goals_s}
    ]
  }}
  extra := {{
    relations := [
      {rels_s}
    ]
    laws := [
      {laws_s}
    ]
    oppositions := [
      {opps_s}
    ]
    supplements := []
  }}
}}"""


def emit_and_verify_lean_world(world_id: str, action_wires: List[str], plot_title: str = "Emergent Twist") -> Dict[str, Any]:
    """Emits a real, idiomatic Lean 4 module (`Wonder/Worlds/Generated/<Mod>.lean`) with a `PlotProof` theorem
    and runs the Lean 4 kernel (`lake env lean`) to formally machine-check it with 0 sorrys!"""
    paths = get_custom_world_paths(world_id)
    if not paths:
        raise ValueError(f"Custom world '{world_id}' not found.")
    jp, _ = paths
    w = json.loads(jp.read_text(encoding="utf-8"))

    ident = _slugify(world_id, "custom")
    mod_name = "".join(p.capitalize() for p in ident.split("_") if p)
    GENERATED_LEAN_DIR.mkdir(parents=True, exist_ok=True)
    lean_file = GENERATED_LEAN_DIR / f"{mod_name}.lean"

    lean_actions = ",\n  ".join(_wire_to_lean_action(wire) for wire in action_wires)
    init_literal = _world_dict_to_lean_literal(w)

    lean_code = f"""import Wonder.Core.Theorems

namespace Wonder.Worlds.Generated.{mod_name}

open Wonder

/-- Prompt-synthesized formal world: {w['name']}
    Original premise: {w.get('userPrompt', '')} -/
def initState : WorldState := {init_literal}

/-- Verified emergent twist trace: {plot_title} -/
def twistActions : List Action := [
  {lean_actions}
]

def endState : WorldState :=
  match execActions initState twistActions with
  | some s => s
  | none => initState

/-- **Machine-Checked Custom Story Theorem (0 sorrys):**
    Proves that every beat of «{w['name']} — {plot_title}» is a valid Lean 4 `PlotProof`
    respecting linear item conservation and all active inviolable character vows. -/
theorem {ident}_twist_proof :
    PlotProof initState twistActions endState := by
  apply plotProof_by_decide
  decide

end Wonder.Worlds.Generated.{mod_name}
"""
    lean_file.write_text(lean_code, encoding="utf-8")

    t0 = time.time()
    proc = subprocess.run(
        ["lake", "env", "lean", str(lean_file)],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    dt_ms = round((time.time() - t0) * 1000, 1)
    proved = proc.returncode == 0
    return {
        "proved": proved,
        "theoremName": f"Wonder.Worlds.Generated.{mod_name}.{ident}_twist_proof",
        "filePath": str(lean_file),
        "elapsedMs": dt_ms,
        "compilerOutput": (proc.stdout + "\n" + proc.stderr).strip(),
        "leanCode": lean_code,
    }
