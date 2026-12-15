"""Eat-a-Book Classic Plot Importer & Isomorphic Genre Transplanter for WonderSlop.

1. `eat_classic_text`: Ingests any public-domain story/play (or built-in classic seed) and
   distills its pure Lean 4 narrative skeleton (`Env × Inner × Extra`).
2. `transplant_world_skeleton`: Applies a 1-to-1 structural bijection to re-skin ANY world's
   exact Lean 4 mathematical topology (vow collisions, linear conservation, epistemic blindspots,
   symbolic laws, Lévi-Strauss oppositions) into a completely new genre/setting while preserving
   exact structural isomorphism!
"""

from __future__ import annotations

import json
import os
import re
from typing import Any, Dict, List, Optional

from ai_providers import call_anthropic_text, https_json_request
from world_architect import (
    _extract_json_block,
    _slugify,
    extract_world_from_draft,
    get_custom_world_paths,
    normalize_and_repair_world,
    save_custom_world,
)

OLLAMA_URL = "http://127.0.0.1:11434"

# Built-in public-domain structural seeds (ready for 1-click tasting or genre transplanting!)
CLASSIC_SEEDS: Dict[str, Dict[str, Any]] = {
    "tell-tale-heart": {
        "id": "classic-tell_tale_heart",
        "name": "The Tell-Tale Heart",
        "subtitle": "Poe — Acoustic Guilt, Concealed Object & Self-Betrayal",
        "philosophicalFrame": "An unreliable narrator buries a crime beneath the floorboards while insisting on perfect sanity—until the Extra-Thought sound of guilt shatters his own composure before blind investigators.",
        "recommendedStyle": "gothic_analytical",
        "agents": [
            {"id": "narrator", "name": "The Caretaker", "archetype": "Unreliable Confessor"},
            {"id": "officer_a", "name": "Inspector Hale", "archetype": "Polite Blindness"},
            {"id": "officer_b", "name": "Sergeant Reed", "archetype": "Quiet Observer"},
            {"id": "neighbor", "name": "The Upstairs Neighbor", "archetype": "Distant Witness"},
        ],
        "locations": [
            {"id": "parlor", "name": "The Floorboard Chamber"},
            {"id": "hallway", "name": "Narrow Stairwell"},
            {"id": "street", "name": "Gaslit Street"},
        ],
        "edges": [["parlor", "hallway"], ["hallway", "street"], ["parlor", "street"]],
        "agentLocs": [
            {"agent": "narrator", "loc": "parlor"},
            {"agent": "officer_a", "loc": "parlor"},
            {"agent": "officer_b", "loc": "hallway"},
            {"agent": "neighbor", "loc": "street"},
        ],
        "items": [
            {"id": "lantern", "name": "Shuttered Dark Lantern", "holderKind": "heldBy", "holderId": "narrator", "chekhovWeight": 8, "hidden": False},
            {"id": "floor_plank", "name": "Loose Oak Floorboard", "holderKind": "atLoc", "holderId": "parlor", "chekhovWeight": 10, "hidden": True},
            {"id": "pocket_watch", "name": "Ticking Silver Watch", "holderKind": "heldBy", "holderId": "officer_a", "chekhovWeight": 7, "hidden": False},
        ],
        "facts": [
            {"id": "body_under_floor", "label": "The old man's remains lie directly beneath the parlor chairs", "value": True, "locHint": "parlor"},
            {"id": "officers_hear_nothing", "label": "The officers hear no heartbeat at all—only the narrator's own guilt", "value": True, "locHint": "parlor"},
            {"id": "confession_torn_open", "label": "The floorboards have been pried open in full confession", "value": False, "locHint": "parlor"},
        ],
        "beliefs": [
            {"agent": "narrator", "factId": "body_under_floor", "value": True},
            {"agent": "narrator", "factId": "officers_hear_nothing", "value": False},
            {"agent": "officer_a", "factId": "body_under_floor", "value": False},
            {"agent": "officer_a", "factId": "officers_hear_nothing", "value": True},
            {"agent": "officer_b", "factId": "body_under_floor", "value": False},
            {"agent": "neighbor", "factId": "body_under_floor", "value": False},
        ],
        "metaBeliefs": [
            {"holder": "narrator", "subject": "officer_a", "factId": "body_under_floor", "value": True},
            {"holder": "officer_a", "subject": "narrator", "factId": "body_under_floor", "value": False},
        ],
        "vows": [
            {"id": "v_nar_calm", "agent": "narrator", "kind": "keepSecret", "target": "body_under_floor", "label": "The Caretaker vows to maintain calm composure and never confess"},
            {"id": "v_off_decorum", "agent": "officer_a", "kind": "obeyLaw", "target": "politeness_code", "label": "Inspector Hale remains bound by domestic courtesy until proof appears"},
            {"id": "v_nar_lantern", "agent": "narrator", "kind": "protectItem", "target": "lantern", "label": "The Caretaker will not surrender the shuttered lantern"},
        ],
        "goals": [
            {"agent": "officer_a", "kind": "agentKnows", "arg1": "officer_a", "arg2": "body_under_floor", "arg3": "true", "label": "Uncover what caused the midnight shriek"},
            {"agent": "narrator", "kind": "agentKnows", "arg1": "officer_a", "arg2": "body_under_floor", "arg3": "false", "label": "Convince the officers nothing is hidden"},
        ],
        "relations": [
            {"src": "narrator", "dst": "officer_a", "trust": -2, "desire": 0, "suspicion": 5, "debt": 0},
            {"src": "officer_a", "dst": "narrator", "trust": 3, "desire": 0, "suspicion": 1, "debt": 0},
            {"src": "officer_b", "dst": "narrator", "trust": 1, "desire": 0, "suspicion": 2, "debt": 0},
        ],
        "laws": [
            {"id": "politeness_code", "name": "Facade of Polite Sanity", "enforcer": "officer_a", "forbiddenFact": "body_under_floor"},
        ],
        "oppositions": [
            {"id": "sanity_guilt", "poleA": "Cold Rationality", "poleB": "Acoustic Guilt", "tension": 6},
            {"id": "surface_beneath", "poleA": "Swept Parlor Floor", "poleB": "What Beats Beneath", "tension": 5},
        ],
    },
    "bartleby": {
        "id": "classic-bartleby",
        "name": "Bartleby's Refusal",
        "subtitle": "Melville — Passive Aporia Breaking Institutional Law",
        "philosophicalFrame": "A single quiet negative ('I would prefer not to') neither obeys nor rebels—jamming the entire Symbolic Order of Wall Street into inescapable Aporia.",
        "recommendedStyle": "calvino_modernist",
        "agents": [
            {"id": "lawyer", "name": "The Lawyer", "archetype": "Prudent Sovereign"},
            {"id": "bartleby", "name": "Bartleby", "archetype": "Absolute Refusal"},
            {"id": "turkey", "name": "Turkey", "archetype": "Noon Agitator"},
            {"id": "nippers", "name": "Nippers", "archetype": "Restless Clerk"},
        ],
        "locations": [
            {"id": "chambers", "name": "Wall Street Chambers"},
            {"id": "screen_alcove", "name": "The Green Screen Alcove"},
            {"id": "tombs", "name": "The Tombs Courtyard"},
        ],
        "edges": [["chambers", "screen_alcove"], ["chambers", "tombs"], ["screen_alcove", "tombs"]],
        "agentLocs": [
            {"agent": "lawyer", "loc": "chambers"},
            {"agent": "bartleby", "loc": "screen_alcove"},
            {"agent": "turkey", "loc": "chambers"},
            {"agent": "nippers", "loc": "chambers"},
        ],
        "items": [
            {"id": "unverified_deed", "name": "Unchecked Quadruplicate Deed", "holderKind": "heldBy", "holderId": "lawyer", "chekhovWeight": 9, "hidden": False},
            {"id": "dead_letter", "name": "Undelivered Dead Letter", "holderKind": "heldBy", "holderId": "bartleby", "chekhovWeight": 10, "hidden": True},
            {"id": "office_key", "name": "Chambers Brass Key", "holderKind": "atLoc", "holderId": "chambers", "chekhovWeight": 7, "hidden": False},
        ],
        "facts": [
            {"id": "dead_letter_past", "label": "Bartleby once burned hopeless undelivered mail at the Dead Letter Office", "value": True, "locHint": "screen_alcove"},
            {"id": "chambers_paralyzed", "label": "Quiet non-compliance has paralyzed the entire office", "value": True, "locHint": "chambers"},
            {"id": "eviction_executed", "label": "The Lawyer abandons his own chambers to escape Bartleby's stillness", "value": False, "locHint": "tombs"},
        ],
        "beliefs": [
            {"agent": "lawyer", "factId": "dead_letter_past", "value": False},
            {"agent": "lawyer", "factId": "chambers_paralyzed", "value": False},
            {"agent": "bartleby", "factId": "dead_letter_past", "value": True},
            {"agent": "bartleby", "factId": "chambers_paralyzed", "value": True},
            {"agent": "turkey", "factId": "chambers_paralyzed", "value": True},
        ],
        "metaBeliefs": [
            {"holder": "lawyer", "subject": "bartleby", "factId": "chambers_paralyzed", "value": False},
            {"holder": "turkey", "subject": "lawyer", "factId": "chambers_paralyzed", "value": False},
        ],
        "vows": [
            {"id": "v_law_charity", "agent": "lawyer", "kind": "neverBetray", "target": "bartleby", "label": "The Lawyer's conscience refuses to violently discard Bartleby"},
            {"id": "v_law_commerce", "agent": "lawyer", "kind": "obeyLaw", "target": "wall_street_duty", "label": "The Lawyer is bound by Wall Street commercial decorum"},
            {"id": "v_bart_secret", "agent": "bartleby", "kind": "keepSecret", "target": "dead_letter_past", "label": "Bartleby never explains his past at the Dead Letter Office"},
        ],
        "goals": [
            {"agent": "lawyer", "kind": "lawEnforced", "arg1": "wall_street_duty", "arg2": "", "arg3": "", "label": "Restore ordinary office compliance"},
            {"agent": "bartleby", "kind": "lawDefied", "arg1": "wall_street_duty", "arg2": "", "arg3": "", "label": "Prefer not to copy or leave"},
        ],
        "relations": [
            {"src": "lawyer", "dst": "bartleby", "trust": 2, "desire": 0, "suspicion": 2, "debt": 3},
            {"src": "bartleby", "dst": "lawyer", "trust": 0, "desire": 0, "suspicion": 0, "debt": 0},
            {"src": "turkey", "dst": "bartleby", "trust": -2, "desire": 0, "suspicion": 3, "debt": 0},
        ],
        "laws": [
            {"id": "wall_street_duty", "name": "Law of Commercial Utility", "enforcer": "lawyer", "forbiddenFact": "chambers_paralyzed"},
        ],
        "oppositions": [
            {"id": "utility_refusal", "poleA": "Productive Commerce", "poleB": "I Would Prefer Not To", "tension": 6},
            {"id": "charity_property", "poleA": "Human Conscience", "poleB": "Property Order", "tension": 5},
        ],
    },
    "macbeth": {
        "id": "classic-macbeth",
        "name": "Macbeth's Dagger",
        "subtitle": "Shakespeare — Prophecy, Paranoia & Self-Fulfilling Usurpation",
        "philosophicalFrame": "An ambiguous prophecy turns loyal generals into suspicious rivals; every act taken to secure the crown accelerates the exact inversion foretold.",
        "recommendedStyle": "lyrical_tragedy",
        "agents": [
            {"id": "macbeth", "name": "Macbeth", "archetype": "Haunted Usurper"},
            {"id": "lady_m", "name": "Lady Macbeth", "archetype": "Iron Will"},
            {"id": "banquo", "name": "Banquo", "archetype": "Watchful Witness"},
            {"id": "macduff", "name": "Macduff", "archetype": "Avenging Blade"},
        ],
        "locations": [
            {"id": "inverness", "name": "Inverness Hall"},
            {"id": "heath", "name": "Blasted Heath"},
            {"id": "dunsinane", "name": "Dunsinane Battlements"},
        ],
        "edges": [["inverness", "heath"], ["inverness", "dunsinane"], ["heath", "dunsinane"]],
        "agentLocs": [
            {"agent": "macbeth", "loc": "inverness"},
            {"agent": "lady_m", "loc": "inverness"},
            {"agent": "banquo", "loc": "inverness"},
            {"agent": "macduff", "loc": "dunsinane"},
        ],
        "items": [
            {"id": "blood_dagger", "name": "Chamberlain's Dagger", "holderKind": "heldBy", "holderId": "macbeth", "chekhovWeight": 10, "hidden": True},
            {"id": "scottish_crown", "name": "Crown of Scotland", "holderKind": "atLoc", "holderId": "inverness", "chekhovWeight": 9, "hidden": False},
            {"id": "prophecy_scroll", "name": "Equivocal Prophecy", "holderKind": "heldBy", "holderId": "banquo", "chekhovWeight": 8, "hidden": False},
        ],
        "facts": [
            {"id": "king_murdered", "label": "Duncan was slain by his own host under guest-right", "value": True, "locHint": "inverness"},
            {"id": "prophecy_trap", "label": "The prophecy conceals a fatal literal loophole", "value": True, "locHint": "heath"},
            {"id": "birnam_moves", "label": "Birnam Wood has marched against Dunsinane", "value": False, "locHint": "dunsinane"},
        ],
        "beliefs": [
            {"agent": "macbeth", "factId": "king_murdered", "value": True},
            {"agent": "macbeth", "factId": "prophecy_trap", "value": False},
            {"agent": "lady_m", "factId": "king_murdered", "value": True},
            {"agent": "banquo", "factId": "king_murdered", "value": True},
            {"agent": "macduff", "factId": "king_murdered", "value": False},
        ],
        "metaBeliefs": [
            {"holder": "macbeth", "subject": "banquo", "factId": "king_murdered", "value": True},
            {"holder": "macbeth", "subject": "macduff", "factId": "king_murdered", "value": False},
        ],
        "vows": [
            {"id": "v_mac_secret", "agent": "macbeth", "kind": "keepSecret", "target": "king_murdered", "label": "Macbeth will never openly confess regicide"},
            {"id": "v_macduff_avenge", "agent": "macduff", "kind": "mustAvenge", "target": "king_murdered", "label": "Once Macduff learns the truth, vengeance is inviolable"},
            {"id": "v_lady_loyal", "agent": "lady_m", "kind": "neverBetray", "target": "macbeth", "label": "Lady Macbeth stands bound to Macbeth's fate"},
        ],
        "goals": [
            {"agent": "macbeth", "kind": "holdItem", "arg1": "scottish_crown", "arg2": "", "arg3": "", "label": "Hold the Crown of Scotland"},
            {"agent": "macduff", "kind": "agentKnows", "arg1": "macduff", "arg2": "king_murdered", "arg3": "true", "label": "Expose the usurper's crime"},
        ],
        "relations": [
            {"src": "macbeth", "dst": "banquo", "trust": -2, "desire": 0, "suspicion": 5, "debt": 1},
            {"src": "banquo", "dst": "macbeth", "trust": -1, "desire": 0, "suspicion": 4, "debt": 0},
            {"src": "macbeth", "dst": "lady_m", "trust": 4, "desire": 3, "suspicion": 0, "debt": 3},
            {"src": "macduff", "dst": "macbeth", "trust": 1, "desire": 0, "suspicion": 3, "debt": 0},
        ],
        "laws": [
            {"id": "guest_right", "name": "Sacred Law of Guest-Right & Kingship", "enforcer": "macduff", "forbiddenFact": "king_murdered"},
        ],
        "oppositions": [
            {"id": "foul_fair", "poleA": "Fair Appearance", "poleB": "Foul Usurpation", "tension": 6},
            {"id": "fate_agency", "poleA": "Prophetic Fate", "poleB": "Guilty Choice", "tension": 5},
        ],
    },
    "yellow-wallpaper": {
        "id": "classic-yellow_wallpaper",
        "name": "The Yellow Wallpaper",
        "subtitle": "Gilman — Medical Edict vs. Subversive Perception",
        "philosophicalFrame": "A domestic 'rest cure' forbids writing and speech—turning the barred nursery wallpaper itself into a Derridean supplement that cracks open the patriarch's authority.",
        "recommendedStyle": "gothic_analytical",
        "agents": [
            {"id": "narrator", "name": "The Woman", "archetype": "Confined Perceiver"},
            {"id": "john", "name": "Dr. John", "archetype": "Clinical Authority"},
            {"id": "jennie", "name": "Jennie", "archetype": "Vigilant Housekeeper"},
            {"id": "figure", "name": "The Woman Behind the Pattern", "archetype": "Split Double"},
        ],
        "locations": [
            {"id": "nursery", "name": "Barred Upstairs Nursery"},
            {"id": "veranda", "name": "Shaded Veranda"},
            {"id": "garden", "name": "Walled Garden"},
        ],
        "edges": [["nursery", "veranda"], ["veranda", "garden"], ["nursery", "garden"]],
        "agentLocs": [
            {"agent": "narrator", "loc": "nursery"},
            {"agent": "john", "loc": "nursery"},
            {"agent": "jennie", "loc": "veranda"},
            {"agent": "figure", "loc": "nursery"},
        ],
        "items": [
            {"id": "hidden_journal", "name": "Hidden Dead-Paper Journal", "holderKind": "heldBy", "holderId": "narrator", "chekhovWeight": 9, "hidden": True},
            {"id": "nursery_key", "name": "Brass Nursery Key", "holderKind": "heldBy", "holderId": "john", "chekhovWeight": 10, "hidden": False},
            {"id": "torn_strip", "name": "Torn Yellow Pattern Strip", "holderKind": "atLoc", "holderId": "nursery", "chekhovWeight": 8, "hidden": False},
        ],
        "facts": [
            {"id": "cure_is_prison", "label": "The rest cure is exacerbating captivity, not healing", "value": True, "locHint": "nursery"},
            {"id": "secret_writing", "label": "She has been secretly writing despite John's prohibition", "value": True, "locHint": "nursery"},
            {"id": "pattern_peeled", "label": "The wallpaper has been stripped bare and the door locked from within", "value": False, "locHint": "nursery"},
        ],
        "beliefs": [
            {"agent": "narrator", "factId": "cure_is_prison", "value": True},
            {"agent": "narrator", "factId": "secret_writing", "value": True},
            {"agent": "john", "factId": "cure_is_prison", "value": False},
            {"agent": "john", "factId": "secret_writing", "value": False},
            {"agent": "jennie", "factId": "secret_writing", "value": True},
        ],
        "metaBeliefs": [
            {"holder": "john", "subject": "narrator", "factId": "cure_is_prison", "value": False},
            {"holder": "narrator", "subject": "john", "factId": "secret_writing", "value": False},
        ],
        "vows": [
            {"id": "v_nar_secret", "agent": "narrator", "kind": "keepSecret", "target": "secret_writing", "label": "She hides her journal whenever footsteps approach"},
            {"id": "v_john_cure", "agent": "john", "kind": "obeyLaw", "target": "rest_cure", "label": "Dr. John enforces the clinical Rest Cure"},
            {"id": "v_jennie_cure", "agent": "jennie", "kind": "obeyLaw", "target": "rest_cure", "label": "Jennie upholds John's household regimen"},
        ],
        "goals": [
            {"agent": "narrator", "kind": "lawDefied", "arg1": "rest_cure", "arg2": "", "arg3": "", "label": "Break free of the pattern and rest cure"},
            {"agent": "john", "kind": "lawEnforced", "arg1": "rest_cure", "arg2": "", "arg3": "", "label": "Maintain clinical compliance"},
        ],
        "relations": [
            {"src": "john", "dst": "narrator", "trust": 3, "desire": 1, "suspicion": 1, "debt": 0},
            {"src": "narrator", "dst": "john", "trust": -2, "desire": 0, "suspicion": 4, "debt": 0},
            {"src": "jennie", "dst": "narrator", "trust": 1, "desire": 0, "suspicion": 3, "debt": 0},
        ],
        "laws": [
            {"id": "rest_cure", "name": "Clinical Prohibition Against Writing", "enforcer": "john", "forbiddenFact": "secret_writing"},
        ],
        "oppositions": [
            {"id": "reason_pattern", "poleA": "Clinical Rationalism", "poleB": "Creeping Pattern", "tension": 6},
            {"id": "patient_captive", "poleA": "Cared-For Patient", "poleB": "Imprisoned Self", "tension": 5},
        ],
    },
}


def list_classic_seeds() -> List[Dict[str, str]]:
    return [
        {
            "id": k,
            "name": v["name"],
            "subtitle": v["subtitle"],
            "philosophicalFrame": v["philosophicalFrame"],
        }
        for k, v in CLASSIC_SEEDS.items()
    ]


def eat_classic_book(
    classic_id: Optional[str] = None,
    title: str = "",
    raw_text: str = "",
    provider: str = "ollama",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Extracts a formal Lean 4 skeleton from either a built-in classic seed OR pasted public-domain text."""
    if classic_id and classic_id in CLASSIC_SEEDS:
        base = json.loads(json.dumps(CLASSIC_SEEDS[classic_id]))
        norm = normalize_and_repair_world(base, base["philosophicalFrame"])
        norm["id"] = base["id"]
        norm["sourceClassic"] = base["name"]
        norm["architectProvider"] = "classic-anthology"
        norm["architectModel"] = "canonical-skeleton-v1"
        _, wp = save_custom_world(norm)
        norm["wspecPath"] = str(wp)
        return norm

    clean = raw_text.strip()
    if len(clean) < 40:
        raise ValueError("Pick a built-in classic seed OR paste at least a paragraph of a story/play to eat.")

    world = extract_world_from_draft(
        draft_text=clean,
        goal_mode="twist",
        guidance=f"Extract the pure structural skeleton of '{title or 'Classic Text'}' for formal Lean analysis and genre transplanting.",
        provider=provider,
        model=model,
        api_key=api_key,
    )
    # Eating a book creates a pure skeleton (not a draft continuation verbatim opener)
    world["isDraftContinuation"] = False
    world["sourceDraft"] = ""
    world["sourceDraftParagraphs"] = []
    if title.strip():
        world["name"] = title.strip()
        world["sourceClassic"] = title.strip()
    _, wp = save_custom_world(world)
    world["wspecPath"] = str(wp)
    return world


def _load_source_world_dict(source_world_id: str, initial_state_fallback: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    if source_world_id in CLASSIC_SEEDS:
        return json.loads(json.dumps(CLASSIC_SEEDS[source_world_id]))
    cpaths = get_custom_world_paths(source_world_id)
    if cpaths:
        return json.loads(cpaths[0].read_text(encoding="utf-8"))
    if initial_state_fallback:
        s = initial_state_fallback
        return {
            "id": source_world_id,
            "name": source_world_id.replace("-", " ").title(),
            "agents": s.get("agents", []),
            "locations": s.get("env", {}).get("locations", []),
            "edges": s.get("env", {}).get("edges", []),
            "agentLocs": s.get("env", {}).get("agentLocs", []),
            "items": [
                {
                    "id": it["id"],
                    "name": it["name"],
                    "holderKind": it["holder"]["kind"],
                    "holderId": it["holder"]["id"],
                    "chekhovWeight": it["chekhovWeight"],
                    "hidden": it.get("hidden", False),
                }
                for it in s.get("env", {}).get("items", [])
            ],
            "facts": [
                {
                    "id": fd["id"],
                    "label": fd["label"],
                    "locHint": fd.get("locHint", ""),
                    "value": next((f["value"] for f in s.get("env", {}).get("facts", []) if f["id"] == fd["id"]), True),
                }
                for fd in s.get("factDefs", [])
            ],
            "beliefs": s.get("inner", {}).get("beliefs", []),
            "metaBeliefs": s.get("inner", {}).get("metaBeliefs", []),
            "vows": [
                {
                    "id": v["id"],
                    "agent": v["agent"],
                    "kind": v["kind"]["kind"],
                    "target": v["kind"]["target"],
                    "label": v["label"],
                    "active": v.get("active", True),
                }
                for v in s.get("inner", {}).get("vows", [])
            ],
            "goals": [
                {"agent": g["agent"], "kind": "agentKnows", "arg1": g["agent"], "arg2": s.get("factDefs", [{}])[0].get("id", ""), "arg3": "true", "label": g["label"]}
                for g in s.get("inner", {}).get("goals", [])
            ],
            "relations": s.get("extra", {}).get("relations", []),
            "laws": s.get("extra", {}).get("laws", []),
            "oppositions": s.get("extra", {}).get("oppositions", []),
        }
    raise ValueError(f"Source world '{source_world_id}' not found for transplanting.")


def _apply_bijection(src: Dict[str, Any], mapping: Dict[str, Any], target_setting: str) -> Dict[str, Any]:
    """Applies a 1-to-1 structural isomorphism bijection so every vow, belief, metaBelief,
    linear item holder, law, and semiotic opposition preserves EXACT mathematical topology!"""
    ag_map: Dict[str, str] = {}
    new_agents = []
    m_agents = mapping.get("agents") or []
    for idx, a in enumerate(src["agents"]):
        ma = m_agents[idx] if idx < len(m_agents) and isinstance(m_agents[idx], dict) else {}
        nid = _slugify(str(ma.get("id") or ma.get("name") or f"{a['id']}_t"))
        if nid in ag_map.values():
            nid = f"{nid}_{idx+1}"
        ag_map[a["id"]] = nid
        new_agents.append({
            "id": nid,
            "name": str(ma.get("name") or f"{a['name']} ({target_setting[:18]})"),
            "archetype": str(ma.get("archetype") or a.get("archetype", "Persona")),
        })

    loc_map: Dict[str, str] = {}
    new_locs = []
    m_locs = mapping.get("locations") or []
    for idx, l in enumerate(src["locations"]):
        ml = m_locs[idx] if idx < len(m_locs) and isinstance(m_locs[idx], dict) else {}
        nid = _slugify(str(ml.get("id") or ml.get("name") or f"{l['id']}_t"))
        if nid in loc_map.values():
            nid = f"{nid}_{idx+1}"
        loc_map[l["id"]] = nid
        new_locs.append({"id": nid, "name": str(ml.get("name") or l["name"])})

    it_map: Dict[str, str] = {}
    new_items = []
    m_items = mapping.get("items") or []
    for idx, it in enumerate(src["items"]):
        mi = m_items[idx] if idx < len(m_items) and isinstance(m_items[idx], dict) else {}
        nid = _slugify(str(mi.get("id") or mi.get("name") or f"{it['id']}_t"))
        if nid in it_map.values():
            nid = f"{nid}_{idx+1}"
        it_map[it["id"]] = nid
        hk = it["holderKind"]
        hid = ag_map.get(it["holderId"], it["holderId"]) if hk == "heldBy" else loc_map.get(it["holderId"], it["holderId"])
        new_items.append({
            "id": nid,
            "name": str(mi.get("name") or it["name"]),
            "holderKind": hk,
            "holderId": hid,
            "chekhovWeight": it["chekhovWeight"],
            "hidden": it.get("hidden", False),
        })

    f_map: Dict[str, str] = {}
    new_facts = []
    m_facts = mapping.get("facts") or []
    for idx, f in enumerate(src["facts"]):
        mf = m_facts[idx] if idx < len(m_facts) and isinstance(m_facts[idx], dict) else {}
        nid = _slugify(str(mf.get("id") or f"{f['id']}_t"))
        if nid in f_map.values():
            nid = f"{nid}_{idx+1}"
        f_map[f["id"]] = nid
        new_facts.append({
            "id": nid,
            "label": str(mf.get("label") or f["label"]),
            "value": bool(f["value"]),
            "locHint": loc_map.get(f.get("locHint", ""), new_locs[0]["id"]),
        })

    law_map: Dict[str, str] = {}
    new_laws = []
    m_laws = mapping.get("laws") or []
    for idx, l in enumerate(src["laws"]):
        ml = m_laws[idx] if idx < len(m_laws) and isinstance(m_laws[idx], dict) else {}
        nid = _slugify(str(ml.get("id") or f"{l['id']}_t"))
        if nid in law_map.values():
            nid = f"{nid}_{idx+1}"
        law_map[l["id"]] = nid
        new_laws.append({
            "id": nid,
            "name": str(ml.get("name") or l["name"]),
            "enforcer": ag_map.get(l["enforcer"], new_agents[0]["id"]),
            "forbiddenFact": f_map.get(l["forbiddenFact"], new_facts[0]["id"]),
        })

    def map_target(vk: str, tgt: str) -> str:
        if vk in ("neverBetray", "neverDeceive"):
            return ag_map.get(tgt, tgt)
        if vk in ("keepSecret", "mustAvenge"):
            return f_map.get(tgt, tgt)
        if vk == "obeyLaw":
            return law_map.get(tgt, tgt)
        if vk == "protectItem":
            return it_map.get(tgt, tgt)
        return tgt

    m_vows = mapping.get("vowLabels") or []
    new_vows = []
    for idx, v in enumerate(src["vows"]):
        new_vows.append({
            "id": f"v_{idx+1}",
            "agent": ag_map.get(v["agent"], new_agents[0]["id"]),
            "kind": v["kind"],
            "target": map_target(v["kind"], v["target"]),
            "label": str(m_vows[idx] if idx < len(m_vows) else v["label"]),
            "active": v.get("active", True),
        })

    m_opps = mapping.get("oppositions") or []
    new_opps = []
    for idx, op in enumerate(src["oppositions"]):
        mo = m_opps[idx] if idx < len(m_opps) and isinstance(m_opps[idx], dict) else {}
        new_opps.append({
            "id": f"opp_{idx+1}",
            "poleA": str(mo.get("poleA") or op["poleA"]),
            "poleB": str(mo.get("poleB") or op["poleB"]),
            "tension": op.get("tension", 5),
        })

    transplanted = {
        "name": str(mapping.get("name") or f"{src['name']} — {target_setting[:24].title()}"),
        "subtitle": str(mapping.get("subtitle") or f"Isomorphic Transplant of {src['name']} into {target_setting[:48]}"),
        "philosophicalFrame": str(mapping.get("philosophicalFrame") or f"Preserves the exact Lean 4 structural skeleton of {src['name']}, transplanted into: {target_setting}."),
        "recommendedStyle": str(mapping.get("recommendedStyle") or src.get("recommendedStyle", "calvino_modernist")),
        "agents": new_agents,
        "locations": new_locs,
        "edges": [[loc_map.get(e[0], e[0]), loc_map.get(e[1], e[1])] for e in src.get("edges", [])],
        "agentLocs": [{"agent": ag_map.get(al["agent"], al["agent"]), "loc": loc_map.get(al["loc"], al["loc"])} for al in src["agentLocs"]],
        "items": new_items,
        "facts": new_facts,
        "beliefs": [{"agent": ag_map.get(b["agent"], b["agent"]), "factId": f_map.get(b["factId"], b["factId"]), "value": bool(b["value"])} for b in src["beliefs"]],
        "metaBeliefs": [
            {"holder": ag_map.get(m["holder"], m["holder"]), "subject": ag_map.get(m["subject"], m["subject"]), "factId": f_map.get(m["factId"], m["factId"]), "value": bool(m["value"])}
            for m in src.get("metaBeliefs", [])
        ],
        "vows": new_vows,
        "goals": [
            {
                "agent": ag_map.get(g["agent"], new_agents[0]["id"]),
                "kind": g["kind"],
                "arg1": map_target("protectItem" if g["kind"] == "holdItem" else "obeyLaw" if "law" in g["kind"] else "neverBetray", g.get("arg1", "")),
                "arg2": f_map.get(g.get("arg2", ""), g.get("arg2", "")),
                "arg3": g.get("arg3", "true"),
                "label": str(g.get("label", "Goal")),
            }
            for g in src.get("goals", [])
        ],
        "relations": [
            {
                "src": ag_map.get(r["src"], r["src"]),
                "dst": ag_map.get(r["dst"], r["dst"]),
                "trust": r["trust"],
                "desire": r["desire"],
                "suspicion": r["suspicion"],
                "debt": r["debt"],
            }
            for r in src.get("relations", [])
        ],
        "laws": new_laws,
        "oppositions": new_opps,
        "suggestedPropositions": [
            {"category": "Structural Isomorphism", "leanHint": f"Bijection({src['name']} ≅ {mapping.get('name', 'Transplant')})", "explanation": "Exact same vows, linear items, and epistemic blindspots preserved in the new genre."},
            {"category": "Transplanted Law", "leanHint": f"SymbolicLaw({new_laws[0]['name']})", "explanation": f"Enforced by {new_agents[0]['name']} — maps 1:1 from {src['laws'][0]['name']}."} if new_laws and src.get("laws") else {},
            {"category": "Transplanted Chekhov", "leanHint": f"LinearItem({new_items[0]['name']})", "explanation": f"Maps 1:1 from {src['items'][0]['name']}."} if new_items and src.get("items") else {},
        ],
    }
    transplanted["suggestedPropositions"] = [p for p in transplanted["suggestedPropositions"] if p]
    return transplanted


def transplant_world_skeleton(
    source_world_id: str,
    target_setting: str,
    source_initial_state: Optional[Dict[str, Any]] = None,
    provider: str = "ollama",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Transplants any world's exact Lean 4 mathematical skeleton into a brand-new genre/setting."""
    clean_setting = target_setting.strip()
    if len(clean_setting) < 4:
        raise ValueError("Describe the target genre or setting (e.g., '1990s Wall Street trading floor' or 'orbital lizard ark').")

    src = _load_source_world_dict(source_world_id, source_initial_state)

    prompt = f"""You are performing a STRUCTURAL ISOMORPHISM TRANSPLANT for WonderSlop.
Re-skin EVERY element of the source literary skeleton below into the TARGET GENRE/SETTING, keeping exact 1-to-1 counts and parallel dramatic roles!

SOURCE WORLD: {src['name']}
TARGET GENRE / SETTING: \"\"\"{clean_setting}\"\"\"

SOURCE ELEMENTS (MUST KEEP EXACT SAME ARRAY LENGTHS IN ORDER):
- Agents ({len(src['agents'])}): {json.dumps(src['agents'])}
- Locations ({len(src['locations'])}): {json.dumps(src['locations'])}
- Linear Chekhov Items ({len(src['items'])}): {json.dumps([{'name': i['name'], 'chekhovWeight': i['chekhovWeight']} for i in src['items']])}
- Facts ({len(src['facts'])}): {json.dumps([{'label': f['label'], 'value': f['value']} for f in src['facts']])}
- Symbolic Laws ({len(src['laws'])}): {json.dumps([{'name': l['name']} for l in src['laws']])}
- Vow Labels ({len(src['vows'])}): {json.dumps([v['label'] for v in src['vows']])}
- Oppositions ({len(src['oppositions'])}): {json.dumps([{'poleA': o['poleA'], 'poleB': o['poleB']} for o in src['oppositions']])}

Return ONLY valid JSON:
{{
  "name": "Evocative 2-5 word title in the target genre",
  "subtitle": "Short tagline",
  "philosophicalFrame": "1-2 sentences describing the transplanted tension",
  "recommendedStyle": "gothic_analytical" | "lyrical_tragedy" | "rain_noir" | "calvino_modernist",
  "agents": [{{"id": "snake_id", "name": "New Name", "archetype": "New Role"}}],
  "locations": [{{"id": "loc_id", "name": "New Location"}}],
  "items": [{{"id": "item_id", "name": "New Linear Artifact"}}],
  "facts": [{{"id": "fact_id", "label": "New parallel truth/twist matching same boolean polarity"}}],
  "laws": [{{"id": "law_id", "name": "New Symbolic Law/Protocol"}}],
  "vowLabels": ["New plain-English vow label for each vow in order"],
  "oppositions": [{{"poleA": "New Pole A", "poleB": "New Pole B"}}]
}}
"""

    mapping: Dict[str, Any] = {}
    used_prov = provider
    used_model = model or ""
    try:
        if provider == "gemini":
            key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
            if key:
                used_model = model or "gemini-2.5-flash"
                data = https_json_request(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{used_model}:generateContent?key={key}",
                    method="POST",
                    payload={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"temperature": 0.8, "maxOutputTokens": 1800, "responseMimeType": "application/json"},
                    },
                    timeout=90,
                    track_provider="gemini",
                    track_model=used_model,
                )
                mapping = _extract_json_block("".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"]))
        elif provider == "anthropic":
            key = api_key or os.environ.get("ANTHROPIC_API_KEY") or ""
            if key:
                used_model = model or "claude-sonnet-4-20250514"
                mapping = _extract_json_block(call_anthropic_text(prompt, api_key=key, model=used_model, max_tokens=1800, system="Return strictly valid JSON."))
        elif provider == "openai":
            key = api_key or os.environ.get("OPENAI_API_KEY") or ""
            if key:
                used_model = model or "gpt-4.1-mini"
                data = https_json_request(
                    "https://api.openai.com/v1/chat/completions",
                    method="POST",
                    headers={"Authorization": f"Bearer {key}"},
                    payload={
                        "model": used_model,
                        "messages": [{"role": "user", "content": prompt}],
                        "response_format": {"type": "json_object"},
                        "temperature": 0.8,
                        "max_tokens": 1800,
                    },
                    timeout=90,
                    track_provider="openai",
                    track_model=used_model,
                )
                mapping = _extract_json_block(data["choices"][0]["message"]["content"])
        elif provider == "ollama":
            import urllib.request
            used_model = model or "qwen2.5-coder:7b"
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            req = urllib.request.Request(
                f"{OLLAMA_URL}/api/generate",
                data=json.dumps({
                    "model": used_model,
                    "prompt": prompt,
                    "format": "json",
                    "stream": False,
                    "options": {"temperature": 0.78, "num_predict": 1600},
                }).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with opener.open(req, timeout=90) as resp:
                mapping = _extract_json_block(json.loads(resp.read().decode("utf-8")).get("response", ""))
    except Exception:
        used_prov = "instant-isomorphism"
        used_model = "bijection-v1"

    if not mapping:
        used_prov = "instant-isomorphism"
        used_model = "bijection-v1"
        tag = clean_setting[:28].title()
        mapping = {
            "name": f"{src['name']} in {tag}",
            "subtitle": f"Isomorphic Transplant of {src['name']} → {clean_setting[:60]}",
            "philosophicalFrame": f"Exact Lean 4 structural skeleton of {src['name']} transplanted into {clean_setting}.",
            "recommendedStyle": "calvino_modernist",
            "agents": [{"id": f"{a['id']}_x", "name": f"{a['name']} ({tag.split()[0]})", "archetype": a.get("archetype", "Role")} for a in src["agents"]],
            "locations": [{"id": f"{l['id']}_x", "name": f"{tag.split()[0]} {l['name']}"} for l in src["locations"]],
            "items": [{"id": f"{i['id']}_x", "name": f"{tag.split()[0]} {i['name']}"} for i in src["items"]],
            "facts": [{"id": f"{f['id']}_x", "label": f"[{tag}] {f['label']}"} for f in src["facts"]],
            "laws": [{"id": f"{l['id']}_x", "name": f"{tag} — {l['name']}"} for l in src["laws"]],
            "vowLabels": [f"[{tag}] {v['label']}" for v in src["vows"]],
            "oppositions": [{"poleA": f"{o['poleA']} ({tag.split()[0]})", "poleB": f"{o['poleB']} ({tag.split()[0]})"} for o in src["oppositions"]],
        }

    bijected = _apply_bijection(src, mapping, clean_setting)
    norm = normalize_and_repair_world(bijected, f"Transplant {src['name']} into {clean_setting}")
    norm["transplantedFrom"] = src["name"]
    norm["targetSetting"] = clean_setting
    norm["architectProvider"] = used_prov
    norm["architectModel"] = used_model
    _, wp = save_custom_world(norm)
    norm["wspecPath"] = str(wp)
    return norm
