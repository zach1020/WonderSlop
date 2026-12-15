"""Wonder Engine v3 — Fractal Novel Engine (Showrunner's Corkboard & Stories-Within-Stories).

Architects novel-length multi-chapter works grounded in coupled Lean 4 formal proofs:
  - 7 Selectable & Randomizable Macro-Topologies (Scheherazade, Cloud Atlas Relay, Rashomon,
    Matryoshka, The Braid, The Spiral, The Dossier)
  - Fractal Proofs: Macro-Spine × self-contained Micro-Stories with formal Boundary Exports
  - Unreliable Narrator Diffs (`TrueProof` vs. `ToldProof` exposed via conserved objects)
  - Dormant Chekhov & Semantic Drift Echo Ledger (delayed 100-page payoffs + floating phrases)
  - Silent Offscreen World Ticks (`wonder-engine --offscreen` verified offstage evolution)
  - Target Tension Waveforms (`breather`, `tragic_arc`, `comedy_wave`, `crescendo`) + Negative-Space Beats
  - Structural Rhyme / Chiasmus + Proof-Gated Vow Metamorphosis
  - Multi-Voice & Multi-Medium Chapters (Literary Prose + Fountain Screenplay / Dossier Artifacts)
  - Second-Draft Retro-Seeding Pass (surgical Act I foreshadowing derived from Act II/III emergence)
"""

from __future__ import annotations

import json
import os
import random
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from ai_providers import DEFAULT_GEMINI_MODEL, call_anthropic_text, call_gemini_text, https_json_request
from book_export import build_docx_bytes, build_epub_bytes, build_pdf_bytes
from lean_bridge import run_offscreen_ticks, solve_world
from story_director import _extract_json_block, generate_title_candidates
from story_weaver import (
    compile_story_blueprint,
    export_story_markdown,
    weave_single_segment,
    weave_single_segment_redteamed,
)
from world_architect import conjure_world

ROOT_DIR = Path(__file__).resolve().parent.parent
NOVELS_DIR = ROOT_DIR / "novels"

MACRO_TOPOLOGIES: List[Dict[str, str]] = [
    {
        "id": "symphonic",
        "name": "Classic Interwoven Novel (Symphonic Threads)",
        "pattern": "Threads A ⇄ B ⇄ C Braiding Continuously",
        "desc": "One unified authorial voice weaving 3 continuous plot threads (intimate, moral/social, hidden truth) together across every chapter—no fragmented anthology jumps.",
    },
    {
        "id": "scheherazade",
        "name": "Scheherazade / Frame-Pressure",
        "pattern": "Frame ⇄ Trojan-Horse Stories",
        "desc": "A live high-stakes frame narrative where characters tell embedded stories to smuggle truths past inviolable vows, stall enemies, or test listeners.",
    },
    {
        "id": "cloud_atlas",
        "name": "Cloud Atlas / Linear Relay",
        "pattern": "Era 1 → Era 2 → Era 3 → Echo",
        "desc": "Distinct genres, voices, and casts linked across time by linearly conserved objects and floating phrases whose symbolic meaning mutates.",
    },
    {
        "id": "rashomon",
        "name": "Rashomon / Colliding POVs",
        "pattern": "POV A × POV B × POV C → Collision",
        "desc": "The same central mystery refracted through competing limited focalizers, lenses, and unreliable blindspots until everyone collides in the climax.",
    },
    {
        "id": "matryoshka",
        "name": "Matryoshka / Russian Doll",
        "pattern": "A → B → C → B′ → A′",
        "desc": "Dive layers deep into stories-within-stories, then unwind back out where the innermost secret detonates every outer layer.",
    },
    {
        "id": "braid",
        "name": "The Braid",
        "pattern": "Strand A ∥ Strand B ∥ Strand C → Knot",
        "desc": "Independent subplots that barely realize they share a book until a conserved prop or external catalyst slams them into one room.",
    },
    {
        "id": "spiral",
        "name": "The Spiral / Reframe",
        "pattern": "Event (t₁) → Event (t₂) → Event (t₃)",
        "desc": "Return repeatedly to the same charged gathering or crime with one hidden Lean truth flipped each pass so identical words invert in meaning.",
    },
    {
        "id": "dossier",
        "name": "The Dossier / Labyrinth",
        "pattern": "Narrative + Scripts + Depositions",
        "desc": "Main prose interleaved with verified Fountain screenplay transcripts, letters, and depositions that legally act as offstage reveals.",
    },
]

TENSION_WAVEFORMS: List[Dict[str, str]] = [
    {"id": "breather", "name": "Novel Breather (Peaks & Valleys)", "desc": "Alternates high-voltage turns with quiet negative-space warmth so climaxes land 10× harder."},
    {"id": "tragic_arc", "name": "Tragic Arc (Warmth → Shatter)", "desc": "Builds genuine human trust and ordinary tenderness early before aporia and betrayal strike."},
    {"id": "comedy_wave", "name": "Comedy Wave (Escalating Misreads)", "desc": "Rhythmic deadpan setups punctuated by eavesdrops, comic misreads, and public blowouts."},
    {"id": "crescendo", "name": "Slow-Burn Crescendo", "desc": "Quiet, tactile opening climbing steadily toward an explosive ensemble collision."},
]

_NOVEL_RANDOM_PITCHES = [
    (
        "scheherazade",
        "Five heirs snowed into an abandoned mountain observatory for one night while a probate clock counts down; each heir tells a seemingly unrelated tale—a 1920s smuggling caper, a backstage theater scandal, a drowned village fable—trying to smuggle the true identity of the murderer past their oath of silence.",
    ),
    (
        "cloud_atlas",
        "A tarnished brass tuning fork and a misquoted proverb ('never tune the bell before the flood') pass from a 1898 Venetian glassblower's wager, to a 1962 jazz club heist in Chicago, to a 2039 orbital seed-vault audit—mutating from a joke into a lover's alibi into forensic proof.",
    ),
    (
        "rashomon",
        "At a chaotic coastal ferry crossing where the harbor master's locked satchel vanishes mid-fog, four passengers each narrate the same crossing in completely different genres—a nervous farce, a cold noir, a bittersweet memoir, and a live Fountain interrogation script—exposing one narrator's blatant lie through a single stamped ticket.",
    ),
    (
        "matryoshka",
        "An archivist translating an unfinished 19th-century manuscript discovers the novel inside it contains a stage play whose third act describes the exact room she is sitting in—and someone in her building is already reenacting the play's final swap.",
    ),
    (
        "braid",
        "Three people who think they're in completely different stories—an exhausted diner cook hiding a stray dog, a paranoid corporate auditor eavesdropping through hotel vents, and a retired magician smuggling an antique watch—converge at a catastrophic midnight rehearsal dinner.",
    ),
    (
        "dossier",
        "The collapse of a small-town public-access television empire reconstructed through kitchen-table realism, leaked Fountain studio transcripts, a forged expense receipt, and a deathbed confession that flips hero and villain.",
    ),
    (
        "spiral",
        "We return three times to the exact same 40-minute wedding toast in a flooded conservatory—first as a comedy of errors, second as a slow-burn blackmail thriller, third as a devastating reconciliation—each pass unveiling one hidden Lean belief that rewrites every line already spoken.",
    ),
]

_SEMANTIC_DRIFT_ARCS = [
    ["a throwaway bar wager", "a quiet lover's alibi", "damning forensic proof", "a symbol of mercy"],
    ["a bureaucratic joke", "a hidden blackmail lever", "the price of a broken oath", "an heirloom of truce"],
    ["an embarrassing mistake", "a coded warning", "a counterfeit heirloom", "the only honest artifact left"],
    ["a forgotten debt", "a stage prop in an embedded tale", "the trigger of public exposure", "an ironic callback"],
]

_FLOATING_PHRASES = [
    "“Don't count the steps until the stairs stop moving.”",
    "“Whoever paid for the salt owns the table.”",
    "“It only looks stolen if you're holding the receipt.”",
    "“Keep the door cracked—the house likes to listen.”",
    "“Never trust an apology delivered with dry hands.”",
]

_VOICE_ROTATION_PROSE = [
    "raw_minimalist",
    "witty_satire",
    "rain_noir",
    "gothic_analytical",
    "calvino_modernist",
    "lyrical_tragedy",
]

_VOICE_ROTATION_SCRIPT = [
    "screenplay_coen",
    "screenplay_sorkin",
    "screenplay_pinter",
    "screenplay_wilder",
]


def _ensure_novels_dir() -> None:
    NOVELS_DIR.mkdir(parents=True, exist_ok=True)


def _novel_path(novel_id: str) -> Path:
    clean = re.sub(r"[^a-zA-Z0-9_\-]", "", str(novel_id or ""))
    if not clean:
        raise ValueError("Invalid novel ID")
    return NOVELS_DIR / f"{clean}.json"


def save_novel(novel: Dict[str, Any]) -> Dict[str, Any]:
    _ensure_novels_dir()
    novel["updatedAt"] = int(time.time())
    _novel_path(novel["id"]).write_text(json.dumps(novel, indent=2, ensure_ascii=False), encoding="utf-8")
    return novel


def get_novel(novel_id: str) -> Optional[Dict[str, Any]]:
    try:
        p = _novel_path(novel_id)
    except ValueError:
        return None
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def list_novels() -> List[Dict[str, Any]]:
    _ensure_novels_dir()
    out: List[Dict[str, Any]] = []
    for p in sorted(NOVELS_DIR.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            chs = d.get("chapters", [])
            written = sum(1 for c in chs if c.get("wovenStory") and c["wovenStory"].get("chapters"))
            words = sum(int(c.get("wovenStory", {}).get("wordCount", 0)) for c in chs)
            out.append(
                {
                    "id": d["id"],
                    "title": d.get("title", "Untitled Novel"),
                    "subtitle": d.get("subtitle", ""),
                    "macroTopology": d.get("macroTopology", "scheherazade"),
                    "chapterCount": len(chs),
                    "chaptersWritten": written,
                    "wordCount": words,
                    "bookPages": round(words / 275.0, 1),
                    "updatedAt": d.get("updatedAt", 0),
                }
            )
        except Exception:
            continue
    return out


def delete_novel(novel_id: str) -> bool:
    p = _novel_path(novel_id)
    if p.exists():
        p.unlink()
        return True
    return False


def generate_random_novel_pitch(seed: Optional[int] = None) -> Dict[str, Any]:
    rng = random.Random(seed if seed is not None else int(time.time() * 1000) % 999983)
    topo, blurb = rng.choice(_NOVEL_RANDOM_PITCHES)
    waveform = rng.choice([w["id"] for w in TENSION_WAVEFORMS])
    chapter_count = rng.choice([4, 5, 6])
    return {
        "blurb": blurb,
        "macroTopology": topo,
        "waveform": waveform,
        "chapterCount": chapter_count,
        "chaos": rng.randint(45, 80),
        "seed": rng.randint(101, 99999),
        "multiMedium": rng.choice([True, True, False]),
        "enableUnreliable": True,
        "enableOffscreen": True,
    }


def _build_plot_threads(
    macro_world: Dict[str, Any],
    agents: List[Dict[str, Any]],
    items: List[Dict[str, Any]],
    facts: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Constructs 3 continuous, interwoven narrative threads (A / B / C) that braid across every chapter."""
    a0 = agents[0]["name"] if len(agents) > 0 else "the narrator"
    a1 = agents[1]["name"] if len(agents) > 1 else "the rival"
    a2 = agents[2]["name"] if len(agents) > 2 else a0
    f0 = facts[0]["label"] if len(facts) > 0 else "the central unspoken truth"
    f1 = facts[1]["label"] if len(facts) > 1 else "the hidden debt or betrayal"
    it0 = items[0]["name"] if items else "the conserved keepsake"
    law0 = (macro_world.get("laws") or [{}])[0].get("name", "the household's unspoken code")
    return [
        {
            "id": "A",
            "name": "Thread A · Intimate & Moral Arc",
            "focus": f"The bruised pride, devotion, and unspoken longing between {a0} and {a1}, carried through everyday gestures and {it0}.",
        },
        {
            "id": "B",
            "name": "Thread B · Social & Institutional Pressure",
            "focus": f"The tightening pressure of {law0} and the quiet crisis surrounding {f1} drawing {a2} and the wider circle in.",
        },
        {
            "id": "C",
            "name": "Thread C · The Buried Truth & Echoes",
            "focus": f"The slow surfacing of {f0} through offhand remarks, memories, and embedded stories that reframe everything already lived.",
        },
    ]


def _plan_chapter_blueprints(
    macro_topo: str,
    chapter_count: int,
    agents: List[Dict[str, Any]],
    items: List[Dict[str, Any]],
    facts: List[Dict[str, Any]],
    multi_medium: bool,
    enable_unreliable: bool,
    rng: random.Random,
    waveform: str = "breather",
    unified_voice: bool = True,
    novel_style_id: str = "",
    pov_mode: str = "continuous_narrator",
    plot_threads: Optional[List[Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    """Designs the chapter architecture for either a unified Classic Interwoven Novel or nested Macro-Topologies."""
    specs: List[Dict[str, Any]] = []
    threads = plot_threads or _build_plot_threads({}, agents, items, facts)
    if waveform == "tragic_arc":
        lenses_pool = ["ensemble", "paranoia", "tragedy", "redemption", "balanced"]
    elif waveform == "comedy_wave":
        lenses_pool = ["farce", "heist", "ensemble", "absurdist", "paranoia"]
    else:
        lenses_pool = ["ensemble", "paranoia", "heist", "tragedy", "redemption", "balanced", "farce"]

    primary_voice = novel_style_id if novel_style_id and novel_style_id != "auto" else (
        "lyrical_tragedy" if waveform == "tragic_arc" else ("witty_satire" if waveform == "comedy_wave" else "gothic_analytical")
    )
    primary_focalizer = agents[0]["id"] if agents else "omniscient"

    for i in range(chapter_count):
        is_first = i == 0
        is_last = i == chapter_count - 1
        ag = agents[i % len(agents)] if agents else {"id": "omniscient", "name": "Lead"}
        next_ag = agents[(i + 1) % len(agents)] if agents else ag

        # Choose 2-3 interwoven threads active in this chapter
        if is_first:
            ch_thread_ids = ["A", "B"]
        elif is_last:
            ch_thread_ids = ["A", "B", "C"]
        else:
            pairs = [["A", "C"], ["B", "C"], ["A", "B"], ["A", "B", "C"]]
            ch_thread_ids = pairs[(i - 1) % len(pairs)]
        active_threads = [t for t in threads if t["id"] in ch_thread_ids]

        # Role, medium, lens, framing, and boundary export by macro-topology
        if macro_topo == "symphonic":
            mov_titles = [
                "Part I · Gathering Clouds",
                "Part II · Quiet Fractures",
                "Part III · The Undercurrent",
                "Part IV · Crossing Thresholds",
                "Part V · The Weight of What Was Said",
                "Part VI · Reckoning & Echo",
                "Part VII · The Long Shadow",
                "Part VIII · Aftermath",
            ]
            role = "collision_climax" if is_last else ("frame" if is_first else "braided_movement")
            label = mov_titles[i % len(mov_titles)]
            lens = "tragedy" if (is_last and waveform == "tragic_arc") else lenses_pool[i % len(lenses_pool)]
            open_m = "image_hook" if is_first else "in_medias_res"
            end_m = "ironic_echo" if is_last else "quiet_aftermath"
            med = "screenplay" if (multi_medium and i == max(1, chapter_count // 2)) else "short_story"
            t_names = " + ".join(t["id"] for t in active_threads)
            b_exp = (
                "Final Symphonic Convergence → Braids Threads A, B, and C into one irreversible moral & emotional reckoning."
                if is_last
                else f"Continuous Braid (Threads {t_names}) → Advances both threads simultaneously and carries their unresolved tension straight into Chapter {i + 2}."
            )
        elif macro_topo == "scheherazade":
            if is_first:
                role, label = "frame", "Frame I · The Locked Threshold"
                lens, open_m, end_m, med = "ensemble", "cold_dialogue", "open_aporia", "short_story"
                b_exp = f"Establishes the Frame deadlock & forces {ag['name']} to speak through an embedded story rather than breaking their vow."
            elif is_last:
                role, label = "collision_climax", "Frame Finale · The Trojan Truth Lands"
                lens, open_m, end_m, med = "tragedy", "in_medias_res", "ironic_echo", "short_story"
                b_exp = "Every embedded parable's secret clicks into place in the live Frame, triggering formal Anagnorisis and resolving the Macro-Law."
            else:
                role, label = "embedded_story", f"Embedded Tale {i} · Told by {ag['name']}"
                lens = lenses_pool[i % len(lenses_pool)]
                open_m, end_m = rng.choice(["image_hook", "in_medias_res", "artifact"]), rng.choice(["smash_cut", "quiet_aftermath"])
                med = "screenplay" if (multi_medium and i == 2) else "short_story"
                tgt_fact = facts[i % len(facts)]["label"] if facts else "the hidden truth"
                b_exp = f"Trojan-Horse Boundary Export → Smuggles «{tgt_fact}» past {ag['name']}'s vow into the Frame listener's mind."
        elif macro_topo == "cloud_atlas":
            eras = ["Movement I · The First Hand", "Movement II · Half a Century Later", "Movement III · The Counterfeit Era", "Movement IV · The Crossing", "Movement V · The Echo Chamber", "Movement VI · The Return"]
            role = "collision_climax" if is_last else ("frame" if is_first else "embedded_story")
            label = eras[i % len(eras)]
            lens = lenses_pool[(i * 2) % len(lenses_pool)]
            open_m = ["in_medias_res", "artifact", "cold_dialogue", "image_hook"][i % 4]
            end_m = "ironic_echo" if is_last else ["smash_cut", "quiet_aftermath", "open_aporia"][i % 3]
            med = "screenplay" if (multi_medium and i == max(1, chapter_count // 2)) else "short_story"
            it_name = items[0]["name"] if items else "the conserved relic"
            b_exp = (
                f"Final Relay Echo → Returns {it_name} to its origin with its meaning completely inverted."
                if is_last
                else f"Linear Relay Export → Passes {it_name} and its mutated meaning forward into Chapter {i + 2}."
            )
        elif macro_topo == "rashomon":
            role = "collision_climax" if is_last else "pov_strand"
            label = "Final Collision · Every Blindspot Shatters" if is_last else f"Testimony {i + 1} · {ag['name']}'s Version"
            lens = "ensemble" if is_last else lenses_pool[i % len(lenses_pool)]
            open_m = "cold_dialogue" if is_first else ("artifact" if i == 2 else "in_medias_res")
            end_m = "ironic_echo" if is_last else "smash_cut"
            med = "screenplay" if (multi_medium and i == 1) else "short_story"
            b_exp = (
                "Final Synthesis → Collides every contradictory testimony inside one room."
                if is_last
                else f"Epistemic Export → Reveals {ag['name']}'s blindspot while exposing a contradiction in {next_ag['name']}'s account."
            )
        elif macro_topo == "matryoshka":
            mid = chapter_count // 2
            depth_lvl = i if i <= mid else (chapter_count - 1 - i)
            role = "embedded_story" if depth_lvl > 0 else ("frame" if is_first else "mirror_echo")
            label = f"Layer {depth_lvl + 1} · {'Innermost Core' if i == mid else ('Descent' if i < mid else 'Unwinding')}"
            lens = "paranoia" if i == mid else ("tragedy" if is_last else lenses_pool[i % len(lenses_pool)])
            open_m = "artifact" if depth_lvl == 1 and i < mid else "in_medias_res"
            end_m = "ironic_echo" if is_last else "open_aporia"
            med = "screenplay" if (multi_medium and i == mid) else "short_story"
            b_exp = f"Nested Layer Export (depth {depth_lvl}) → Inverts the outer frame's assumption upon unwinding."
        elif macro_topo == "braid":
            role = "collision_climax" if is_last else "pov_strand"
            label = "The Knot · All Strands Collide" if is_last else f"Strand {chr(65 + (i % 3))} · {ag['name']}'s Orbit"
            lens = "ensemble" if is_last else lenses_pool[(i + 1) % len(lenses_pool)]
            open_m = ["image_hook", "cold_dialogue", "in_medias_res"][i % 3]
            end_m = "ironic_echo" if is_last else "smash_cut"
            med = "screenplay" if (multi_medium and i == chapter_count - 2) else "short_story"
            b_exp = "Convergence Export → Moves character & conserved prop onto collision course for the Knot."
        elif macro_topo == "spiral":
            role = "collision_climax" if is_last else "mirror_echo"
            label = (
                f"Final Pass ({i + 1}) · The Present Reckoning"
                if is_last
                else f"Pass {i + 1} · {ag['name']}'s Memory of the Hour"
            )
            lens = "tragedy" if is_last else lenses_pool[i % len(lenses_pool)]
            open_m = "cold_dialogue" if is_first else ("image_hook" if i % 2 == 1 else "in_medias_res")
            end_m = "ironic_echo" if is_last else "quiet_aftermath"
            med = "screenplay" if (multi_medium and i == 1) else "short_story"
            b_exp = (
                "Final Reframe → Unifies every prior memory pass into the irreversible present-day reckoning."
                if is_last
                else f"Reframe Export → Carries this chapter's revealed truths forward so Pass {i + 2} sees the same history in an inverted light."
            )
        else:  # dossier
            is_doc = (i % 2 == 1) and not is_last
            role = "dossier_artifact" if is_doc else ("collision_climax" if is_last else "frame")
            label = f"Exhibit {chr(65 + i)} · Transcript / Script" if is_doc else ("Dossier Finale · The Reckoning" if is_last else f"Case File {i + 1}")
            lens = "paranoia" if is_doc else ("ensemble" if is_last else lenses_pool[i % len(lenses_pool)])
            open_m = "artifact" if is_doc else "in_medias_res"
            end_m = "smash_cut" if is_doc else "quiet_aftermath"
            med = "screenplay" if (is_doc and multi_medium) else "short_story"
            b_exp = "Exhibit Export → Legally injects verified offstage evidence into the Macro-World."

        if med == "screenplay":
            voice_id = _VOICE_ROTATION_SCRIPT[i % len(_VOICE_ROTATION_SCRIPT)]
        elif unified_voice:
            voice_id = primary_voice
        else:
            voice_pool = (
                ["raw_minimalist", "gothic_analytical", "lyrical_tragedy", "calvino_modernist", "rain_noir"]
                if waveform == "tragic_arc"
                else _VOICE_ROTATION_PROSE
            )
            voice_id = voice_pool[i % len(voice_pool)]

        if med == "screenplay":
            focalizer = "omniscient"
        elif pov_mode == "single_focalizer":
            focalizer = primary_focalizer
        elif pov_mode == "continuous_narrator":
            focalizer = "omniscient"
        else:
            focalizer = ag["id"] if (macro_topo in ("rashomon", "braid", "spiral") and not is_last) else "omniscient"

        # Designate 1 unreliable chapter (Chapter 2 in a 4+ chapter novel) exposed near the end!
        unreliable_cfg = None
        if enable_unreliable and chapter_count >= 4 and i == 1:
            prop_name = items[0]["name"] if items else "the missing object"
            f_lbl = facts[0]["label"] if facts else "who actually started it"
            unreliable_cfg = {
                "enabled": True,
                "narratorName": ag["name"],
                "trueReality": f"TrueProof: {f_lbl} (and {prop_name} changed hands earlier than admitted).",
                "toldDistortion": f"ToldProof: {ag['name']} subtly omits their own mistake with {prop_name} and blames an innocent look or timing fluke.",
                "betrayingProp": prop_name,
                "exposedInChapter": chapter_count - 1,
            }

        specs.append(
            {
                "index": i,
                "roman": ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"][i % 8],
                "role": role,
                "label": label,
                "medium": med,
                "lens": lens,
                "styleId": voice_id,
                "focalizer": focalizer,
                "openingMode": open_m,
                "endingMode": end_m,
                "cameraMode": "focalizer" if focalizer != "omniscient" else "active_room",
                "targetPages": 10 if med == "screenplay" else 12,
                "depth": 6 if (is_first or is_last) else 5,
                "activeThreads": active_threads,
                "boundaryExport": b_exp,
                "unreliableDiff": unreliable_cfg,
                "locked": False,
                "nudgeBlurb": "",
                "chapterSummary": "",
                "offscreenTicks": [],
                "wovenStory": None,
                "blueprint": None,
            }
        )
    return specs


def _build_echo_ledger(
    items: List[Dict[str, Any]],
    chapter_count: int,
    rng: random.Random,
) -> List[Dict[str, Any]]:
    """Constructs the Dormant Chekhov & Semantic Drift Ledger across the full novel."""
    ledger: List[Dict[str, Any]] = []
    for idx, it in enumerate(items[:4]):
        arc = _SEMANTIC_DRIFT_ARCS[idx % len(_SEMANTIC_DRIFT_ARCS)]
        plant = 0 if idx < 2 else 1
        payoff = max(plant + 2, chapter_count - 1 - (idx % 2))
        payoff = min(chapter_count - 1, payoff)
        dormant_until = max(plant + 1, payoff - 1)
        ledger.append(
            {
                "kind": "linear_object",
                "id": it["id"],
                "name": it["name"],
                "plantedChapter": plant,
                "dormantThroughChapter": dormant_until,
                "payoffChapter": payoff,
                "semanticDrift": [
                    {"stage": f"Ch. {plant + 1} (Plant)", "meaning": arc[0]},
                    {"stage": f"Mid-Novel Drift", "meaning": arc[1]},
                    {"stage": f"Ch. {payoff + 1} (Detonation)", "meaning": arc[2]},
                ],
            }
        )
    phrase = rng.choice(_FLOATING_PHRASES)
    ledger.append(
        {
            "kind": "floating_phrase",
            "id": "floating_signifier_1",
            "name": phrase,
            "plantedChapter": 0,
            "dormantThroughChapter": max(1, chapter_count - 2),
            "payoffChapter": chapter_count - 1,
            "semanticDrift": [
                {"stage": "Ch. 1", "meaning": "Spoken offhandedly as a throwaway joke or proverb."},
                {"stage": "Mid-Novel", "meaning": "Misquoted by a different character in an embedded tale."},
                {"stage": f"Ch. {chapter_count}", "meaning": "Revealed as the literal key that unlocks the central secret."},
            ],
        }
    )
    return ledger


def _build_rhyme_plan(world: Dict[str, Any], chapter_count: int) -> Dict[str, Any]:
    locs = world.get("locations") or []
    items = world.get("items") or []
    loc0 = locs[0]["name"] if locs else "the opening room"
    item0 = items[0]["name"] if items else "the conserved artifact"
    return {
        "chiasticMirror": f"Ch. 1 opens inside {loc0} around {item0}; Ch. {chapter_count} returns to {loc0} with the power hierarchy and holder inverted.",
        "ruleOfThree": f"Repeat the core social gesture/ritual in Ch. 1 and Ch. {max(2, chapter_count // 2)}; break the pattern on the third occurrence in Ch. {chapter_count} via Vow Metamorphosis or a Derridean Supplement.",
    }


def _san_wspec(val: Any) -> str:
    return str(val or "").replace("|", "/").replace("\n", " ").replace("\r", " ").strip()


def _write_chained_wspec(
    macro_world: Dict[str, Any],
    lean_state: Dict[str, Any],
    ch_world_id: str,
    chapter_idx: int,
    extra_fact_label: str = "",
) -> Path:
    """Serializes an evolved Lean WorldState into a chained `.wspec` file for Chapter `chapter_idx`,
    carrying forward consumed items, revealed beliefs, shifted trust/debt, and transmuted vows so
    chapters NEVER replay the exact same beats from t=0!"""
    wdir = ROOT_DIR / "worlds_custom"
    wdir.mkdir(parents=True, exist_ok=True)
    lines = [
        f"WORLD|{_san_wspec(ch_world_id)}|{_san_wspec(macro_world['name'])}|{_san_wspec(macro_world.get('subtitle', ''))}|{_san_wspec(macro_world.get('philosophicalFrame', ''))}|true"
    ]
    agents = lean_state.get("agents", [])
    locs = lean_state.get("env", {}).get("locations", [])
    for a in agents:
        lines.append(f"AGENT|{a['id']}|{_san_wspec(a['name'])}|{_san_wspec(a.get('archetype', ''))}")
    for l in locs:
        lines.append(f"LOC|{l['id']}|{_san_wspec(l['name'])}")
    for e in lean_state.get("env", {}).get("edges", []):
        if len(e) >= 2:
            lines.append(f"EDGE|{e[0]}|{e[1]}")
    for al in lean_state.get("env", {}).get("agentLocs", []):
        lines.append(f"AGENTLOC|{al['agent']}|{al['loc']}")
    for it in lean_state.get("env", {}).get("items", []):
        h = it.get("holder", {})
        hk = h.get("kind", "atLoc")
        hid = h.get("id", locs[0]["id"] if locs else "loc_1")
        lines.append(
            f"ITEM|{it['id']}|{_san_wspec(it['name'])}|{hk}|{hid}|{int(it.get('chekhovWeight', 8))}|{'true' if it.get('hidden') else 'false'}"
        )

    fact_vals = {f["id"]: bool(f["value"]) for f in lean_state.get("env", {}).get("facts", [])}
    for fd in lean_state.get("factDefs", []):
        lines.append(f"FACTDEF|{fd['id']}|{_san_wspec(fd['label'])}|{fd.get('locHint', '')}")
        lines.append(f"FACT|{fd['id']}|{'true' if fact_vals.get(fd['id'], False) else 'false'}")

    # Inject a fresh chapter-specific unresolved rumor/turn on chapters >= 1 so later chapters always have new dramatic fuel!
    if chapter_idx >= 1 and extra_fact_label and agents and locs:
        nfid = f"ch{chapter_idx + 1}_turn"
        if nfid not in fact_vals:
            loc_h = locs[chapter_idx % len(locs)]["id"]
            lines.append(f"FACTDEF|{nfid}|{_san_wspec(extra_fact_label)}|{loc_h}")
            lines.append(f"FACT|{nfid}|true")
            knower = agents[chapter_idx % len(agents)]["id"]
            blind = agents[(chapter_idx + 1) % len(agents)]["id"]
            lines.append(f"BELIEF|{knower}|{nfid}|true")
            lines.append(f"BELIEF|{blind}|{nfid}|false")

    for b in lean_state.get("inner", {}).get("beliefs", []):
        lines.append(f"BELIEF|{b['agent']}|{b['factId']}|{'true' if b['value'] else 'false'}")
    for m in lean_state.get("inner", {}).get("metaBeliefs", []):
        lines.append(f"META|{m['holder']}|{m['subject']}|{m['factId']}|{'true' if m['value'] else 'false'}")
    for v in lean_state.get("inner", {}).get("vows", []):
        vk = v.get("kind", {})
        lines.append(
            f"VOW|{v['id']}|{v['agent']}|{vk.get('kind', 'keepSecret')}|{vk.get('target', '')}|{_san_wspec(v.get('label', ''))}|{'true' if v.get('active', True) else 'false'}"
        )
    for g in macro_world.get("goals", []):
        lines.append(
            f"GOAL|{g['agent']}|{g['kind']}|{g.get('arg1', '')}|{g.get('arg2', '')}|{g.get('arg3', 'true')}|{_san_wspec(g.get('label', ''))}"
        )
    for r in lean_state.get("extra", {}).get("relations", []):
        lines.append(f"REL|{r['src']}|{r['dst']}|{r.get('trust', 0)}|{r.get('desire', 0)}|{r.get('suspicion', 0)}|{r.get('debt', 0)}")
    for lw in lean_state.get("extra", {}).get("laws", []):
        # Carry active status cleanly (suspended laws stay suspended!)
        lines.append(f"LAW|{lw['id']}|{_san_wspec(lw['name'])}|{lw['enforcer']}|{lw['forbiddenFact']}|{'true' if lw.get('active', True) else 'false'}")
    for op in lean_state.get("extra", {}).get("oppositions", []):
        lines.append(f"OPP|{op['id']}|{_san_wspec(op['poleA'])}|{_san_wspec(op['poleB'])}|{op.get('tension', 5)}")

    out_path = wdir / f"{ch_world_id}.wspec"
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path


def _chapter_turn_seed(idx: int, agents: List[Dict[str, Any]], items: List[Dict[str, Any]], locs: List[Dict[str, Any]]) -> str:
    """Generates a grounded, non-generic fresh chapter secret/discovery when chaining into chapters II–VIII."""
    ag_a = agents[idx % len(agents)]["name"] if agents else "the host"
    ag_b = agents[(idx + 1) % len(agents)]["name"] if agents else "the guest"
    loc = locs[idx % len(locs)]["name"] if locs else "the back parlor"
    it = items[idx % len(items)]["name"] if items else "the missing letter"
    templates = [
        f"{ag_a} quietly wrote an unmailed confession inside {loc} that contradicts what everyone remembers",
        f"{ag_b} secretly paid off a humiliating debt on {ag_a}'s behalf years earlier and never spoke of it",
        f"a witness in {loc} overheard {ag_a} make a private promise concerning {it}",
        f"{ag_b} discovered that the version of events told about {ag_a} left out who was standing at the doorway",
        f"the real reason {ag_a} returned to {loc} had nothing to do with pride and everything to do with atonement",
        f"{ag_b} kept a hidden copy of the truth about {it} long after everyone assumed it was gone",
    ]
    return templates[(idx - 1) % len(templates)]


def spin_up_novel(
    blurb: str,
    options: Optional[Dict[str, Any]] = None,
    provider: str = "instant",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Builds a complete v3 Fractal Novel Cathedral with TRUE sequential state chaining:
    Macro-World (.wspec) → Ch.1 → Silent Offscreen Ticks → Ch.2 → ... → Ch.N (zero repeated beats!).
    """
    opts = options or {}
    clean_blurb = (blurb or "").strip()
    seed = int(opts.get("seed") or random.randint(101, 999999))
    rng = random.Random(seed)

    if not clean_blurb:
        rolled = generate_random_novel_pitch(seed=seed)
        clean_blurb = rolled["blurb"]
        opts.setdefault("macroTopology", rolled["macroTopology"])
        opts.setdefault("waveform", rolled["waveform"])
        opts.setdefault("chapterCount", rolled["chapterCount"])

    macro_topo = str(opts.get("macroTopology") or "symphonic").strip().lower()
    valid_topos = [t["id"] for t in MACRO_TOPOLOGIES]
    if macro_topo not in valid_topos:
        macro_topo = "symphonic" if macro_topo in ("", "default") else rng.choice(valid_topos)

    waveform = str(opts.get("waveform") or "breather").strip().lower()
    if waveform not in {w["id"] for w in TENSION_WAVEFORMS}:
        waveform = "breather"

    chapter_count = max(3, min(8, int(opts.get("chapterCount") or 5)))
    chaos = max(0, min(100, int(opts.get("chaos") if opts.get("chaos") is not None else 45)))
    multi_medium = bool(opts.get("multiMedium", False))
    unified_voice = bool(opts.get("unifiedVoice", True))
    novel_style_id = str(opts.get("styleId") or "auto").strip()
    pov_mode = str(opts.get("povMode") or ("continuous_narrator" if macro_topo == "symphonic" else "single_focalizer")).strip()
    enable_unreliable = bool(opts.get("enableUnreliable", True))
    enable_offscreen = bool(opts.get("enableOffscreen", True))

    # 1. Conjure the Macro-World (prefer ensemble / hub / journey for rich multi-chapter cast!)
    stage_topo = "ensemble" if macro_topo in ("symphonic", "scheherazade", "rashomon", "spiral") else ("journey" if macro_topo in ("cloud_atlas", "braid") else "hub")
    macro_world = conjure_world(
        user_prompt=clean_blurb,
        twist_mode="ensemble",
        provider=provider,
        model=model,
        api_key=api_key,
        topology=stage_topo,
        medium="short_story",
        lens="ensemble",
    )

    # 2. Solve the Macro-Spine in Lean 4 with Target Tension Waveform
    macro_solved = solve_world(
        world_id=macro_world["id"],
        depth=min(8, chapter_count + 2),
        beam=22,
        top_k=4,
        allow_supplements=True,
        seed=seed,
        chaos=chaos,
        lens="balanced",
        waveform=waveform,
    )
    init_state = macro_solved["initialState"]
    agents = init_state.get("agents", [])
    items = init_state.get("env", {}).get("items", [])
    locs = init_state.get("env", {}).get("locations", [])
    facts = init_state.get("factDefs", [])
    plot_threads = _build_plot_threads(macro_world, agents, items, facts)

    resolved_style = novel_style_id if novel_style_id and novel_style_id != "auto" else (
        macro_world.get("recommendedStyle") or ("lyrical_tragedy" if waveform == "tragic_arc" else "gothic_analytical")
    )

    # 3. Plan N Chapters (either unified Classic Interwoven Novel OR nested Macro-Topology)
    ch_specs = _plan_chapter_blueprints(
        macro_topo=macro_topo,
        chapter_count=chapter_count,
        agents=agents,
        items=items,
        facts=facts,
        multi_medium=multi_medium,
        enable_unreliable=enable_unreliable,
        rng=rng,
        waveform=waveform,
        unified_voice=unified_voice,
        novel_style_id=resolved_style,
        pov_mode=pov_mode,
        plot_threads=plot_threads,
    )

    novel_id = f"novel_{re.sub(r'[^a-z0-9]+', '_', macro_world['name'].lower()).strip('_')[:28]}_{int(time.time())}"

    # 4. TRUE SEQUENTIAL STATE CHAINING across Chapters + Offscreen Ticks!
    # Every chapter starts from the evolved finalState of the previous chapter (+ offscreen ticks + fresh chapter turn),
    # guaranteeing zero repeated exposures, zero re-sabotaging consumed items, and zero repeated offscreen ticks!
    running_state = init_state
    diversity_nudges = [
        ["shareMeal", "confideTrivial"],
        ["eavesdrop", "forgive"],
        ["give", "tempt"],
        ["blackmail", "realize"],
        ["forgePact", "confess"],
        ["transmuteVow", "supplement"],
    ]

    for idx, ch in enumerate(ch_specs):
        ch_seed = seed + (idx + 1) * 7919
        ch_world_id = f"{novel_id}_ch{idx + 1}"

        # Run Silent Offscreen Ticks from the CURRENT evolved running_state (not t=0!)
        if enable_offscreen and idx > 0 and len(agents) >= 3:
            pre_off_id = f"{ch_world_id}_pre"
            _write_chained_wspec(macro_world, running_state, pre_off_id, idx, extra_fact_label="")
            excl = [ch["focalizer"]] if ch["focalizer"] != "omniscient" else [agents[idx % len(agents)]["id"]]
            try:
                off = run_offscreen_ticks(
                    world_id=pre_off_id,
                    ticks=2,
                    exclude_agents=excl,
                    seed=ch_seed + 13,
                    chaos=max(45, chaos),
                )
                ch["offscreenTicks"] = [b["description"] for b in off.get("beats", [])]
                if off.get("finalState"):
                    running_state = off["finalState"]
            except Exception:
                ch["offscreenTicks"] = []

        # Write this chapter's chained starting state (+ fresh unresolved chapter turn on chapters >= 1)
        fresh_turn = _chapter_turn_seed(idx, agents, items, locs) if idx >= 1 else ""
        _write_chained_wspec(macro_world, running_state, ch_world_id, idx, extra_fact_label=fresh_turn)

        ch_solved = solve_world(
            world_id=ch_world_id,
            depth=ch["depth"],
            beam=18,
            top_k=3,
            allow_supplements=True,
            seed=ch_seed,
            chaos=max(35, chaos),
            lens=ch["lens"],
            require_kinds=diversity_nudges[idx % len(diversity_nudges)],
            waveform=waveform,
        )
        ch["chapterWorldId"] = ch_world_id
        ch["startState"] = ch_solved.get("initialState", running_state)
        ch["seed"] = ch_seed
        ch["chaos"] = chaos
        ch["waveform"] = waveform
        ch["plot"] = ch_solved["plots"][0] if ch_solved.get("plots") else macro_solved["plots"][0]
        ch["title"] = ch["label"]  # Distinct chapter title instead of repeated classifier names!

        # Advance running_state to this chapter's proven finalState!
        if ch["plot"].get("finalState"):
            running_state = ch["plot"]["finalState"]

    echo_ledger = _build_echo_ledger(items, chapter_count, rng)
    rhyme_plan = _build_rhyme_plan(macro_world, chapter_count)
    topo_meta = next((t for t in MACRO_TOPOLOGIES if t["id"] == macro_topo), MACRO_TOPOLOGIES[0])

    novel = {
        "id": novel_id,
        "title": macro_world["name"],
        "subtitle": f"{topo_meta['name']} · {chapter_count} Fractal Movements",
        "blurb": clean_blurb,
        "macroTopology": macro_topo,
        "macroTopologyMeta": topo_meta,
        "waveform": waveform,
        "seed": seed,
        "chaos": chaos,
        "multiMedium": multi_medium,
        "unifiedVoice": unified_voice,
        "styleId": resolved_style,
        "povMode": pov_mode,
        "plotThreads": plot_threads,
        "enableUnreliable": enable_unreliable,
        "enableOffscreen": enable_offscreen,
        "macroWorld": {**macro_world, "initialState": init_state},
        "macroSpine": macro_solved["plots"][0] if macro_solved.get("plots") else {},
        "echoLedger": echo_ledger,
        "rhymePlan": rhyme_plan,
        "retroSeeds": [],
        "chapters": ch_specs,
        "createdAt": int(time.time()),
        "updatedAt": int(time.time()),
    }
    return save_novel(novel)


def reroll_novel_chapter(
    novel_id: str,
    chapter_index: int,
    *,
    lens: Optional[str] = None,
    medium: Optional[str] = None,
    style_id: Optional[str] = None,
    waveform: Optional[str] = None,
    chaos: Optional[int] = None,
    nudge_blurb: Optional[str] = None,
) -> Dict[str, Any]:
    """Re-rolls a single unlocked chapter's Lean micro-proof & settings on the Showrunner's Corkboard."""
    novel = get_novel(novel_id)
    if not novel:
        raise ValueError(f"Novel '{novel_id}' not found.")
    chs = novel.get("chapters", [])
    if chapter_index < 0 or chapter_index >= len(chs):
        raise ValueError(f"Invalid chapter index {chapter_index}")
    ch = chs[chapter_index]
    if ch.get("locked"):
        raise ValueError("This chapter is locked on the Corkboard. Unlock it before re-rolling.")

    if lens:
        ch["lens"] = lens
    if medium in ("short_story", "screenplay"):
        ch["medium"] = medium
        if medium == "screenplay" and not str(ch.get("styleId", "")).startswith("screenplay_"):
            ch["styleId"] = _VOICE_ROTATION_SCRIPT[chapter_index % len(_VOICE_ROTATION_SCRIPT)]
        elif medium == "short_story" and str(ch.get("styleId", "")).startswith("screenplay_"):
            ch["styleId"] = _VOICE_ROTATION_PROSE[chapter_index % len(_VOICE_ROTATION_PROSE)]
    if style_id:
        ch["styleId"] = style_id
    if waveform:
        ch["waveform"] = waveform
    if chaos is not None:
        ch["chaos"] = max(0, min(100, int(chaos)))
    if nudge_blurb is not None:
        ch["nudgeBlurb"] = nudge_blurb.strip()

    new_seed = random.randint(101, 999999)
    ch["seed"] = new_seed
    req_kinds: List[str] = []
    low = (ch.get("nudgeBlurb") or "").lower()
    if any(k in low for k in ("meal", "coffee", "quiet", "warm")):
        req_kinds.append("shareMeal")
    if any(k in low for k in ("alliance", "pact", "truce")):
        req_kinds.append("forgePact")
    if any(k in low for k in ("forgiv", "reconcil")):
        req_kinds.append("forgive")
    if any(k in low for k in ("misread", "comedy", "funny")):
        req_kinds.append("misread")
    if any(k in low for k in ("steal", "heist")):
        req_kinds.append("steal")
    if any(k in low for k in ("blowout", "expose", "public")):
        req_kinds.append("exposePublicly")

    target_wid = ch.get("chapterWorldId") or novel["macroWorld"]["id"]
    solved = solve_world(
        world_id=target_wid,
        depth=int(ch.get("depth", 5)),
        beam=20,
        top_k=4,
        allow_supplements=True,
        seed=new_seed,
        chaos=max(55, int(ch.get("chaos", 65))),
        lens=ch["lens"],
        require_kinds=req_kinds,
        waveform=ch.get("waveform", novel.get("waveform", "breather")),
    )
    plots = solved.get("plots") or []
    if plots:
        # Prefer a plot whose beat sequence actually differs from the previous roll!
        old_sig = [b["action"]["wire"] for b in ch.get("plot", {}).get("beats", [])]
        picked = next((p for p in plots if [b["action"]["wire"] for b in p.get("beats", [])] != old_sig), plots[0])
        ch["plot"] = picked
        if solved.get("initialState"):
            ch["startState"] = solved["initialState"]
    ch["wovenStory"] = None
    ch["blueprint"] = None
    return save_novel(novel)


def toggle_lock_chapter(novel_id: str, chapter_index: int) -> Dict[str, Any]:
    novel = get_novel(novel_id)
    if not novel:
        raise ValueError(f"Novel '{novel_id}' not found.")
    ch = novel["chapters"][chapter_index]
    ch["locked"] = not bool(ch.get("locked", False))
    return save_novel(novel)


def _compose_chapter_memory_bible(novel: Dict[str, Any], chapter_index: int) -> str:
    """Assembles the 4-tier Novel Memory Bible injected as directorNotes into a chapter's weave:
    1. Macro-Topology & Boundary Export contract
    2. Dormant Chekhov & Semantic Drift instructions (plant vs. stay silent vs. detonate!)
    3. Unreliable Narrator Diff (if unreliable OR if this is the chapter exposing an earlier lie!)
    4. Silent Offscreen World Shock + Structural Rhyme + Mid-book User Nudge
    """
    ch = novel["chapters"][chapter_index]
    lines: List[str] = [
        f"NOVEL: «{novel['title']}» ({novel['macroTopologyMeta']['name']})",
        f"CHAPTER {ch['roman']} ({ch['label']} · role={ch['role']})",
        f"BOUNDARY EXPORT TO MACRO-NOVEL: {ch['boundaryExport']}",
        "COHESION & VOICE RULE: Write as ONE continuous, deeply interwoven literary novel—NEVER restart the premise from scratch or re-introduce characters the reader already met in earlier chapters!",
        "STYLE GUARD: Use completely natural English capitalization (NEVER Title-Case ordinary props, rooms, or unspoken rules in prose!) and never recycle character names from classic authors.",
    ]

    # Active Interwoven Plot Threads for this chapter
    if ch.get("activeThreads"):
        t_lines = [f"  * {t['name']}: {t['focus']}" for t in ch["activeThreads"]]
        lines.append("INTERWOVEN PLOT THREADS TO BRAID IN THIS CHAPTER:\n" + "\n".join(t_lines))

    # Cumulative Rolling Memory ('Previously in This Novel') from earlier chapters!
    prev_digests: List[str] = []
    for prev_ch in novel["chapters"][:chapter_index]:
        if prev_ch.get("chapterSummary"):
            prev_digests.append(f"- Ch. {prev_ch['roman']} ({prev_ch['title']}): {prev_ch['chapterSummary']}")
        elif prev_ch.get("plot", {}).get("beats"):
            beats_brief = "; ".join(b["description"] for b in prev_ch["plot"]["beats"][:3])
            prev_digests.append(f"- Ch. {prev_ch['roman']} ({prev_ch['title']}): {beats_brief}")
    if prev_digests:
        lines.append("PREVIOUSLY IN THIS NOVEL (continue seamlessly — do NOT repeat these events!):\n" + "\n".join(prev_digests[-4:]))

    # Dormancy & Semantic Drift instructions
    for entry in novel.get("echoLedger", []):
        p_ch = entry["plantedChapter"]
        d_ch = entry["dormantThroughChapter"]
        pay_ch = entry["payoffChapter"]
        drift = entry.get("semanticDrift", [])
        if chapter_index == p_ch:
            m0 = drift[0]["meaning"] if drift else ""
            lines.append(f"ECHO PLANT [{entry['name']}]: Plant this casually & concretely ({m0}). Do NOT over-explain its future importance!")
        elif p_ch < chapter_index <= d_ch and chapter_index != pay_ch:
            lines.append(f"DORMANT GUARD [{entry['name']}]: Keep dormant in this chapter — do NOT wink at or lecture about it.")
        elif chapter_index == pay_ch:
            m_end = drift[-1]["meaning"] if drift else "payoff"
            lines.append(f"ECHO DETONATION [{entry['name']}]: Bring this conserved motif back onto center stage with inverted meaning ({m_end})!")

    # Unreliable Narrator Diff (either executing the distortion OR exposing a previous chapter's lie!)
    unrel = ch.get("unreliableDiff")
    if unrel and unrel.get("enabled"):
        lines.append(
            f"UNRELIABLE NARRATOR DIFF: Subtly narrate {unrel['toldDistortion']} "
            f"(while keeping {unrel['betrayingProp']} physically accurate enough that a sharp reader can catch the lie later!)."
        )
    for earlier in novel["chapters"][:chapter_index]:
        eu = earlier.get("unreliableDiff")
        if eu and eu.get("enabled") and eu.get("exposedInChapter") == chapter_index:
            lines.append(
                f"EXPOSE EARLIER UNRELIABLE NARRATOR (Ch. {earlier['roman']}): "
                f"Casually surface {eu['betrayingProp']} or the conflicting timestamp so the reader realizes {eu['narratorName']} lied earlier ({eu['trueReality']})!"
            )

    # Silent Offscreen World Ticks
    if ch.get("offscreenTicks"):
        lines.append(
            "SILENT OFFSCREEN WORLD EVOLUTION (DO NOT narrate these as 'meanwhile across town'—surface ONLY their aftermath/clues when characters enter!): "
            + "; ".join(ch["offscreenTicks"])
        )

    # Structural Rhyme
    rhyme = novel.get("rhymePlan") or {}
    if chapter_index == 0 or chapter_index == len(novel["chapters"]) - 1:
        if rhyme.get("chiasticMirror"):
            lines.append(f"CHIASTIC MIRROR: {rhyme['chiasticMirror']}")
        if rhyme.get("ruleOfThree"):
            lines.append(f"BROKEN SYMMETRY: {rhyme['ruleOfThree']}")

    if ch.get("nudgeBlurb"):
        lines.append(f"SHOWRUNNER MID-BOOK NOTE: {ch['nudgeBlurb']}")

    return "\n".join(lines)


def _ensure_chapter_blueprint(novel: Dict[str, Any], chapter_index: int) -> Dict[str, Any]:
    ch = novel["chapters"][chapter_index]
    if ch.get("blueprint") and ch["blueprint"].get("scenes"):
        return ch["blueprint"]
    mw = novel["macroWorld"]
    memory_bible = _compose_chapter_memory_bible(novel, chapter_index)
    bp = compile_story_blueprint(
        world_meta=mw,
        initial_state=ch.get("startState") or mw["initialState"],
        plot=ch["plot"],
        target_pages=int(ch.get("targetPages", 10)),
        style_id=ch.get("styleId"),
        medium=ch.get("medium", "short_story"),
        section_mode="continuous",
        focalizer=ch.get("focalizer", "omniscient"),
        include_subtext=True,
        opening_mode=ch.get("openingMode", "in_medias_res"),
        ending_mode=ch.get("endingMode", "quiet_aftermath"),
        camera_mode=ch.get("cameraMode", "active_room"),
        director_notes=memory_bible,
    )
    ch["blueprint"] = bp
    return bp


def weave_novel_segment(
    novel_id: str,
    chapter_index: int,
    segment_index: int,
    provider: str = "gemini",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
    redteam_mode: str = "fast",
    reset_chapter: bool = False,
) -> Dict[str, Any]:
    """Weaves EXACTLY ONE passage (`segment_index`) of a novel chapter and persists immediately.
    Powers live multi-chapter progress bars, Pause/Resume, and instant hard STOP without losing progress!
    """
    novel = get_novel(novel_id)
    if not novel:
        raise ValueError(f"Novel '{novel_id}' not found.")
    ch = novel["chapters"][chapter_index]
    if reset_chapter or not ch.get("blueprint"):
        ch["blueprint"] = None
        if reset_chapter:
            ch["wovenStory"] = None
    bp = _ensure_chapter_blueprint(novel, chapter_index)
    scenes = bp.get("scenes", [])
    if segment_index < 0 or segment_index >= len(scenes):
        raise ValueError(f"segment_index {segment_index} out of bounds (0..{len(scenes) - 1})")

    ws = ch.get("wovenStory")
    if not ws or not isinstance(ws.get("chapters"), list):
        ws = {
            "id": f"{novel['id']}_ch_{chapter_index}",
            "medium": ch.get("medium", "short_story"),
            "title": f"Chapter {ch['roman']}: {ch['title']}",
            "subtitle": f"{ch['label']} · {bp['style']['name']}",
            "badges": ch["plot"].get("badges", ["LEAN VERIFIED"]),
            "wordCount": 0,
            "bookPages": 0.0,
            "chapters": [],
        }

    # Build continuity tail from previous segment in this chapter, OR end of previous woven chapter!
    tail = ""
    if segment_index > 0 and segment_index - 1 < len(ws["chapters"]):
        prev_p = ws["chapters"][segment_index - 1].get("paragraphs", [])
        tail = "\n\n".join(prev_p[-2:])[-1000:]
    elif chapter_index > 0:
        prev_story = novel["chapters"][chapter_index - 1].get("wovenStory")
        if prev_story and prev_story.get("chapters"):
            prev_p = prev_story["chapters"][-1].get("paragraphs", [])
            tail = "\n\n".join(prev_p[-2:])[-900:]

    sc = scenes[segment_index]
    if provider == "instant":
        if ch.get("medium") == "screenplay":
            paras = [
                f"INT. {sc.get('roomScope', {}).get('locationName', 'THE ROOM').upper()} - NIGHT",
                f"{sc['mandatoryEvent']}.",
                "VOICE (O.S.)\n(quietly)\nYou knew this was coming.",
            ]
        else:
            paras = [f"{sc['mandatoryEvent']}."]
        woven_seg = {
            "index": segment_index,
            "beatStep": sc["beatStep"],
            "chapterLabel": sc["chapterLabel"],
            "title": sc["title"],
            "plane": sc["plane"],
            "leanRule": sc["leanRule"],
            "dramaticTags": sc["dramaticTags"],
            "paragraphs": paras,
            "audit": {"wordCount": len(" ".join(paras).split()), "targetWords": sc["targetWords"]},
        }
    elif redteam_mode in ("redteam", "montecarlo"):
        res = weave_single_segment_redteamed(
            blueprint=bp,
            scene_index=segment_index,
            provider=provider,
            model=model,
            api_key=api_key,
            continuity_tail=tail,
            redteam_mode=redteam_mode,
        )
        woven_seg = res["chapter"]
    else:
        res = weave_single_segment(
            blueprint=bp,
            scene_index=segment_index,
            provider=provider,
            model=model,
            api_key=api_key,
            continuity_tail=tail,
        )
        woven_seg = res["chapter"]

    while len(ws["chapters"]) <= segment_index:
        ws["chapters"].append(None)
    ws["chapters"][segment_index] = woven_seg
    clean_segs = [x for x in ws["chapters"] if x is not None]
    total_words = sum(len(" ".join(c.get("paragraphs", [])).split()) for c in clean_segs)
    wpp = 190.0 if ch.get("medium") == "screenplay" else 275.0
    ws["wordCount"] = total_words
    ws["bookPages"] = round(total_words / wpp, 1)
    ch["wovenStory"] = ws

    # Update rolling chapter digest whenever segments land so the next chapter inherits exact memory!
    last_sent = " ".join(woven_seg.get("paragraphs", []))[:240].strip()
    beat_summary = "; ".join(b["description"] for b in ch.get("plot", {}).get("beats", [])[:3])
    ch["chapterSummary"] = f"{beat_summary} — Closing texture: «{last_sent}»"

    save_novel(novel)
    return {
        "ok": True,
        "novel": novel,
        "chapter": ch,
        "segmentIndex": segment_index,
        "segmentsTotal": len(scenes),
        "chapterDone": segment_index + 1 >= len(scenes),
    }


def weave_novel_chapter(
    novel_id: str,
    chapter_index: int,
    provider: str = "gemini",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
    redteam_mode: str = "fast",
    max_segments: Optional[int] = None,
) -> Dict[str, Any]:
    """Weaves one full chapter (or next segments) of a Fractal Novel with the 4-tier Memory Bible."""
    novel = get_novel(novel_id)
    if not novel:
        raise ValueError(f"Novel '{novel_id}' not found.")
    ch = novel["chapters"][chapter_index]
    mw = novel["macroWorld"]
    memory_bible = _compose_chapter_memory_bible(novel, chapter_index)

    bp = compile_story_blueprint(
        world_meta=mw,
        initial_state=ch.get("startState") or mw["initialState"],
        plot=ch["plot"],
        target_pages=int(ch.get("targetPages", 10)),
        style_id=ch.get("styleId"),
        medium=ch.get("medium", "short_story"),
        section_mode="continuous",
        focalizer=ch.get("focalizer", "omniscient"),
        include_subtext=True,
        opening_mode=ch.get("openingMode", "in_medias_res"),
        ending_mode=ch.get("endingMode", "quiet_aftermath"),
        camera_mode=ch.get("cameraMode", "active_room"),
        director_notes=memory_bible,
    )
    ch["blueprint"] = bp

    # Rolling continuity tail from previous woven chapter if same medium/frame
    prev_tail = ""
    if chapter_index > 0:
        prev_story = novel["chapters"][chapter_index - 1].get("wovenStory")
        if prev_story and prev_story.get("chapters"):
            prev_paras = prev_story["chapters"][-1].get("paragraphs", [])
            prev_tail = "\n\n".join(prev_paras[-2:])[-900:]

    woven_chapters: List[Dict[str, Any]] = []
    scenes = bp.get("scenes", [])
    limit = len(scenes) if max_segments is None else min(len(scenes), int(max_segments))
    tail = prev_tail

    for s_idx in range(limit):
        if provider == "instant":
            sc = scenes[s_idx]
            if ch.get("medium") == "screenplay":
                paras = [
                    f"INT. {sc.get('roomScope', {}).get('locationName', 'THE ROOM').upper()} - NIGHT",
                    f"{sc['mandatoryEvent']}.",
                    "VOICE (O.S.)\n(quietly)\nYou knew this was coming.",
                ]
            else:
                paras = [f"{sc['mandatoryEvent']}."]
            woven_ch = {
                "index": s_idx,
                "beatStep": sc["beatStep"],
                "chapterLabel": sc["chapterLabel"],
                "title": sc["title"],
                "plane": sc["plane"],
                "leanRule": sc["leanRule"],
                "dramaticTags": sc["dramaticTags"],
                "paragraphs": paras,
                "audit": {"wordCount": len(" ".join(paras).split()), "targetWords": sc["targetWords"]},
            }
        elif redteam_mode in ("redteam", "montecarlo"):
            res = weave_single_segment_redteamed(
                blueprint=bp,
                scene_index=s_idx,
                provider=provider,
                model=model,
                api_key=api_key,
                continuity_tail=tail,
                redteam_mode=redteam_mode,
            )
            woven_ch = res["chapter"]
        else:
            res = weave_single_segment(
                blueprint=bp,
                scene_index=s_idx,
                provider=provider,
                model=model,
                api_key=api_key,
                continuity_tail=tail,
            )
            woven_ch = res["chapter"]

        woven_chapters.append(woven_ch)
        tail = "\n\n".join(woven_ch.get("paragraphs", [])[-2:])[-1000:]

    total_words = sum(len(" ".join(c.get("paragraphs", [])).split()) for c in woven_chapters)
    wpp = 190.0 if ch.get("medium") == "screenplay" else 275.0
    ch["wovenStory"] = {
        "id": f"{novel['id']}_ch_{chapter_index}",
        "medium": ch.get("medium", "short_story"),
        "title": f"Chapter {ch['roman']}: {ch['title']}",
        "subtitle": f"{ch['label']} · {bp['style']['name']}",
        "badges": ch["plot"].get("badges", ["LEAN VERIFIED"]),
        "wordCount": total_words,
        "bookPages": round(total_words / wpp, 1),
        "chapters": woven_chapters,
    }
    save_novel(novel)
    return {"ok": True, "novel": novel, "chapter": ch}


def run_retro_seeding_pass(
    novel_id: str,
    apply_suggestions: bool = False,
    provider: str = "instant",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Second-Draft Retro-Seeding Pass: scans late-chapter emergent twists and proposes/applies
    surgical 1-2 sentence foreshadowing echoes back into Act I without violating POV or spoiling."""
    novel = get_novel(novel_id)
    if not novel:
        raise ValueError(f"Novel '{novel_id}' not found.")

    chs = novel.get("chapters", [])
    late_beats = []
    for c in chs[max(1, len(chs) // 2) :]:
        for b in c.get("plot", {}).get("beats", [])[:3]:
            late_beats.append(f"Ch. {c['roman']} ({c['label']}): {b['description']}")
    ledger_summary = [f"{e['name']} -> payoff Ch. {e['payoffChapter'] + 1}" for e in novel.get("echoLedger", [])]

    seeds: List[Dict[str, Any]] = []
    if provider not in ("instant", "showcase", "") and (
        provider == "ollama"
        or api_key
        or os.environ.get("GEMINI_API_KEY")
        or os.environ.get("GOOGLE_API_KEY")
        or os.environ.get("OPENAI_API_KEY")
        or os.environ.get("ANTHROPIC_API_KEY")
    ):
        prompt = f"""You are a master novel editor running a Second-Draft Retro-Seeding Pass on «{novel['title']}».
Propose 4 subtle, 1-2 sentence foreshadowing/echo lines to slip quietly into Chapters I–II so the emergent twists from the second half of the novel feel eerily inevitable on a reread (WITHOUT spoiling anything or breaking POV!).

LATE-NOVEL EMERGENT TURNS:
{chr(10).join('- ' + x for x in late_beats[:10])}

ECHO & DRIFT LEDGER:
{chr(10).join('- ' + x for x in ledger_summary)}

Return ONLY valid JSON:
{{
  "seeds": [
    {{
      "targetChapterIndex": 0,
      "echoOf": "Which later turn or object this quietly anticipates",
      "insertionLine": "1-2 vivid, understated sentences to weave seamlessly into the early chapter"
    }}
  ]
}}
"""
        try:
            if provider == "gemini":
                key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
                raw = call_gemini_text(prompt, api_key=key, model=model or DEFAULT_GEMINI_MODEL, max_tokens=600, temperature=0.8, response_mime_type="application/json", timeout=45)
                data = _extract_json_block(raw)
            elif provider == "anthropic":
                key = api_key or os.environ.get("ANTHROPIC_API_KEY") or ""
                raw = call_anthropic_text(prompt, api_key=key, model=model or "claude-sonnet-4-20250514", max_tokens=600, system="Return valid JSON only.")
                data = _extract_json_block(raw)
            elif provider == "openai":
                key = api_key or os.environ.get("OPENAI_API_KEY") or ""
                resp = https_json_request(
                    "https://api.openai.com/v1/chat/completions",
                    method="POST",
                    headers={"Authorization": f"Bearer {key}"},
                    payload={"model": model or "gpt-4.1-mini", "messages": [{"role": "user", "content": prompt}], "response_format": {"type": "json_object"}, "max_tokens": 600},
                    timeout=45,
                    track_provider="openai",
                    track_model=model or "gpt-4.1-mini",
                )
                data = _extract_json_block(resp["choices"][0]["message"]["content"])
            else:
                from world_architect import _call_ollama_json
                data = _call_ollama_json(prompt, model or "qwen2.5-coder:7b")
            seeds = list(data.get("seeds") or [])[:5]
        except Exception:
            seeds = []

    if not seeds:
        # Zero-API deterministic high-craft fallback retro-seeds grounded directly in the Lean Echo Ledger & Late Beats
        for i, e in enumerate(novel.get("echoLedger", [])[:3]):
            seeds.append(
                {
                    "targetChapterIndex": min(len(chs) - 1, e.get("plantedChapter", 0)),
                    "echoOf": f"Ch. {e.get('payoffChapter', len(chs) - 1) + 1} detonation of {e['name']}",
                    "insertionLine": f"Nobody at the table noticed how long {e['name']} sat within arm's reach, or who quietly shifted it an inch closer to the edge.",
                    "applied": False,
                }
            )
        if late_beats:
            seeds.append(
                {
                    "targetChapterIndex": 0,
                    "echoOf": late_beats[-1],
                    "insertionLine": "Even then, someone laughed half a beat too late—the unmistakable sound of a door latching in another room.",
                    "applied": False,
                }
            )

    if apply_suggestions:
        for s in seeds:
            idx = max(0, min(len(chs) - 1, int(s.get("targetChapterIndex", 0))))
            ws = chs[idx].get("wovenStory")
            if ws and ws.get("chapters"):
                ws["chapters"][0].setdefault("paragraphs", []).append(s["insertionLine"])
                ws["wordCount"] = int(ws.get("wordCount", 0)) + len(s["insertionLine"].split())
                s["applied"] = True
            else:
                # Store as a director nudge so it gets woven directly when Chapter I is written!
                prev_n = chs[idx].get("nudgeBlurb", "")
                line = f"[Retro-Seed] {s['insertionLine']}"
                if line not in prev_n:
                    chs[idx]["nudgeBlurb"] = (prev_n + "\n" + line).strip()
                s["applied"] = True

    novel["retroSeeds"] = seeds
    save_novel(novel)
    return {"ok": True, "novel": novel, "retroSeeds": seeds}


def export_novel_bytes(novel_id: str, fmt: str = "docx") -> Tuple[bytes, str, str]:
    """Exports the complete multi-chapter Fractal Novel as Word (.docx), PDF (.pdf), EPUB (.epub), or Markdown (.md)."""
    novel = get_novel(novel_id)
    if not novel:
        raise ValueError(f"Novel '{novel_id}' not found.")

    combined_chapters: List[Dict[str, Any]] = []
    breaks: List[int] = []
    total_words = 0

    for idx, ch in enumerate(novel.get("chapters", [])):
        if idx > 0:
            breaks.append(len(combined_chapters))
        ws = ch.get("wovenStory")
        paras: List[str] = []
        if ws and ws.get("chapters"):
            for seg in ws["chapters"]:
                paras.extend(seg.get("paragraphs", []))
        else:
            # Clean structured outline fallback for chapters not yet woven
            paras.append(f"[{ch['label']} · {ch['medium'].upper()} · Lens: {ch['lens']}]")
            paras.append(f"Boundary Export: {ch['boundaryExport']}")
            for b in ch.get("plot", {}).get("beats", []):
                paras.append(f"• {b['description']}")
        wc = len(" ".join(paras).split())
        total_words += wc
        combined_chapters.append(
            {
                "index": idx,
                "beatStep": idx,
                "title": f"{ch['roman']}. {ch['title']} ({ch['label']})",
                "paragraphs": paras,
            }
        )

    merged_story = {
        "title": novel["title"],
        "subtitle": novel.get("subtitle", ""),
        "medium": "short_story",
        "badges": ["LEAN VERIFIED", f"FRACTAL NOVEL · {novel['macroTopology'].upper()}"],
        "wordCount": total_words,
        "bookPages": round(total_words / 275.0, 1),
        "sectionMode": "manual",
        "breakStyle": "titled",
        "sectionBreaks": breaks,
        "chapters": combined_chapters,
    }
    slug = re.sub(r"[^a-z0-9\-_]+", "-", novel["title"].lower()).strip("-") or "wonderslop-novel"
    fmt_l = fmt.lower().strip()
    if fmt_l == "docx":
        return (
            build_docx_bytes(merged_story, section_mode="manual", break_style="titled", section_breaks=breaks),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            f"{slug}.docx",
        )
    if fmt_l == "pdf":
        return (
            build_pdf_bytes(merged_story, section_mode="manual", break_style="titled", section_breaks=breaks),
            "application/pdf",
            f"{slug}.pdf",
        )
    if fmt_l == "epub":
        return (
            build_epub_bytes(merged_story, section_mode="manual", break_style="titled", section_breaks=breaks),
            "application/epub+zip",
            f"{slug}.epub",
        )
    if fmt_l == "md":
        md = export_story_markdown(merged_story, section_mode="manual", break_style="titled", section_breaks=breaks)
        return md.encode("utf-8"), "text/markdown; charset=utf-8", f"{slug}.md"
    raise ValueError(f"Unsupported novel export format: {fmt}")
