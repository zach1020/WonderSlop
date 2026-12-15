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
    SLOP_CLICHES,
    compile_story_blueprint,
    export_story_markdown,
    resolve_style_profile,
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

EXPANSION_KINDS: List[Dict[str, str]] = [
    {
        "id": "threshold_walk",
        "name": "Threshold Walk",
        "short": "Threshold",
        "desc": "The dread-filled or observant approach toward a room or confrontation — weather, street texture, rehearsed speeches, and bodily tension before the knock.",
    },
    {
        "id": "salon_setpiece",
        "name": "Salon / Table Set-Piece",
        "short": "Set-Piece",
        "desc": "A crowded social scene (dinner, parlor, bathhouse, train car) where orbiting minor figures interrupt, polite chatter flows on top, and quiet tension hums underneath.",
    },
    {
        "id": "memory_spiral",
        "name": "Involuntary-Memory Spiral",
        "short": "Memory",
        "desc": "A Proustian detour triggered by one concrete smell, sound, or tactile object — opening into an earlier year before snapping cleanly back to the present room.",
    },
    {
        "id": "embedded_artifact",
        "name": "Embedded Artifact",
        "short": "Artifact",
        "desc": "A verbatim in-world document — an unmailed letter, parish ledger excerpt, creditor's notice, or diary page — framed inside the chapter.",
    },
    {
        "id": "mirror_tale",
        "name": "Mirror Tale (Mise en Abyme)",
        "short": "Mirror Tale",
        "desc": "An embedded anecdote, ballad, or local chronicle recounted inside the scene whose miniature conflict quietly reflects or inverts the main plot.",
    },
    {
        "id": "reverberation",
        "name": "Quiet Reverberation",
        "short": "Aftermath",
        "desc": "Spare physical aftermath once the room empties — cooling tea, footsteps on the stair, an altered object, and the unspoken price of what just occurred.",
    },
]

PACING_PROFILES: List[Dict[str, Any]] = [
    {
        "id": "ai_auto",
        "name": "AI Auto-Choreographed (Recommended)",
        "desc": "Automatically selects the ideal pacing curve, staggered character entrances (max 1–2 on Page 1), iceberg information drip, and per-passage Genette tempo for your premise.",
    },
    {
        "id": "slow_burn",
        "name": "Classic Slow-Burn (Proust / James)",
        "desc": "Strictly 1 character on Page 1, narrow closeup aperture, heavy sensory stretch, unhurried entrance stagger, and gradual iceberg revelation across chapters.",
    },
    {
        "id": "dostoevsky_fever",
        "name": "Dostoevskian Fever (Quiet → Detonation)",
        "desc": "Claustrophobic solo approaches and interrupted escalations building toward sudden crowded ensemble blowups.",
    },
    {
        "id": "chamber_intimacy",
        "name": "Chamber Intimacy (1–2 People Focus)",
        "desc": "Almost exclusively closeup and two-hander scenes; deep psychological subtext with minimal crowd roll-calls.",
    },
    {
        "id": "propulsive",
        "name": "Taut & Propulsive (Noir / Thriller)",
        "desc": "Crisp real-time scenes, hard ellipsis cuts between rooms, high dialogue ratio, and lean, economical exposition.",
    },
]

_PACING_BASE_SPECS: Dict[str, Dict[str, Any]] = {
    "slow_burn": {
        "maxOpeningCast": 1,
        "dialogueRange": "20–35% (unhurried interiority, sensory texture, quiet pauses)",
        "openingAperture": "closeup",
        "openingTempo": "stretch",
        "interrupted": True,
        "revealB": 1,
        "revealC": 2,
    },
    "dostoevsky_fever": {
        "maxOpeningCast": 1,
        "dialogueRange": "40–60% (feverish interior dread breaking into sharp volatile exchanges)",
        "openingAperture": "closeup",
        "openingTempo": "stretch",
        "interrupted": True,
        "revealB": 0,
        "revealC": 1,
    },
    "chamber_intimacy": {
        "maxOpeningCast": 2,
        "dialogueRange": "45–60% (intimate two-hander dialogue heavy on unspoken subtext)",
        "openingAperture": "two_hander",
        "openingTempo": "scene",
        "interrupted": True,
        "revealB": 1,
        "revealC": 2,
    },
    "propulsive": {
        "maxOpeningCast": 2,
        "dialogueRange": "55–70% (taut, volleying dialogue and crisp physical action)",
        "openingAperture": "two_hander",
        "openingTempo": "scene",
        "interrupted": False,
        "revealB": 0,
        "revealC": 1,
    },
}

_SATELLITE_POOL: List[Dict[str, str]] = [
    {"name": "Balthasar Kroll", "role": "coughing notary's clerk", "tell": "taps ink off his nib onto his cuff", "cadence": "clipped, deferential, overly precise about dates"},
    {"name": "Hanna Sorensen", "role": "visiting piano tuner and copyist", "tell": "rests two fingers on wood to feel vibrations", "cadence": "unhurried, candid, notices pauses others gloss over"},
    {"name": "Willem Broek", "role": "garrulous station porter", "tell": "hefts luggage handles like a butcher weighing meat", "cadence": "booming, anecdotal, drops town gossip mid-sentence"},
    {"name": "Maren Lindholm", "role": "observant neighborhood apothecary", "tell": "wipes spectacles on her apron before answering", "cadence": "dry, measured, speaks in small diagnostic metaphors"},
    {"name": "Anselm Dietz", "role": "retired orchestral violinist", "tell": "counts silent bars with his thumb against his coat button", "cadence": "theatrical, nostalgic, remembers every slight from twenty years ago"},
    {"name": "Oskarina Varga", "role": "head linen-keeper", "tell": "folds corners square without looking down", "cadence": "low-voiced, brisk, fiercely protective of house secrets"},
    {"name": "Gideon Talsma", "role": "insolent creditor's runner", "tell": "stands half a step too close inside doorways", "cadence": "oily politeness laced with casual arithmetic"},
    {"name": "Sabine Falk", "role": "widowed confectioner", "tell": "ties twine with one swift snap of the wrist", "cadence": "warm on the surface, razor-sharp about who owes whom"},
    {"name": "Ludvik Horak", "role": "lame parish bell-ringer", "tell": "leans on the doorframe to favor his left knee", "cadence": "laconic, wry, speaks as if everyone is late"},
    {"name": "Celia Pinter", "role": "conservatory accompanist", "tell": "turns pages by the very top corner so they never crackle", "cadence": "poised, wry, deflects intrusion with bright courtesy"},
]

_WEATHER_PROGRESSION_SETS: List[List[Dict[str, str]]] = [
    [
        {"label": "Damp November Fog", "seasonCue": "low mist clinging to iron railings and wet cobblestones", "lightCue": "pale pewter afternoon light", "temperature": "raw chill"},
        {"label": "Cold Rain & Coal Smoke", "seasonCue": "steady rain drumming on windowpanes, chimneys smoking low", "lightCue": "amber oil lamps against bruised dusk", "temperature": "wet cold"},
        {"label": "Sleet at the Windows", "seasonCue": "fine sleet ticking against glass and pooling in carriage ruts", "lightCue": "sharp white glare off wet slate", "temperature": "biting wind"},
        {"label": "Hard Black Frost", "seasonCue": "iron-hard ground, breath hanging white inside unheated halls", "lightCue": "brittle winter noon with long shadows", "temperature": "freezing stillness"},
        {"label": "Silent Snowfall", "seasonCue": "thick snow muffling hooves, bells, and footsteps outside", "lightCue": "silver reflected ceiling light", "temperature": "deep hush"},
        {"label": "Grey Thaw & Dripping Eaves", "seasonCue": "icicles dripping steadily into slush along the gutters", "lightCue": "washed-out silver morning", "temperature": "damp thaw"},
        {"label": "Windy Late-Winter Clear", "seasonCue": "high scudding clouds and dry gusts rattling shutters", "lightCue": "cold golden slanting sun", "temperature": "brisk air"},
        {"label": "Pale Early-Spring Light", "seasonCue": "wet earth, swollen ditches, and the first bare branches gleaming", "lightCue": "clear, unforgiving morning brightness", "temperature": "cool clarity"},
    ],
    [
        {"label": "Heavy Late-Summer Heat", "seasonCue": "dust suspended in warm air, cicadas in the shutters", "lightCue": "bleached ochre sunlight", "temperature": "stifling warmth"},
        {"label": "Gathering Barometric Haze", "seasonCue": "coppery clouds banking behind the ridge, curtains dead still", "lightCue": "yellowish pre-storm dusk", "temperature": "humid pressure"},
        {"label": "First Autumn Squall", "seasonCue": "blown leaves plastered to stone steps, sudden gusts", "lightCue": "flickering candle and gaslight", "temperature": "sharp drop"},
        {"label": "Clear October Chill", "seasonCue": "woodsmoke drifting across gardens, crisp dry leaves underfoot", "lightCue": "slanted honey-colored afternoon", "temperature": "crisp cold"},
        {"label": "River Mist at Dawn", "seasonCue": "blanketing white vapor erasing the far bank", "lightCue": "milky diffused glare", "temperature": "clammy chill"},
        {"label": "Early Frost & Bare Trees", "seasonCue": "rime on gate latches, distant train whistles carrying far", "lightCue": "hard blue twilight", "temperature": "cold snap"},
        {"label": "Blowing Rain at Night", "seasonCue": "gutters overflowing, wet coats steaming near the stove", "lightCue": "narrow pools of lamplight", "temperature": "bone-damp"},
        {"label": "Still Morning After Storm", "seasonCue": "broken twigs on gravel, puddles mirroring clean sky", "lightCue": "cool translucent daylight", "temperature": "fresh and spare"},
    ],
]

_SENSORY_PLACE_POOL: List[Dict[str, str]] = [
    {"smell": "damp wool, beeswax polish, and faint coal smoke", "sound": "the slow tick of a pendulum clock and distant footsteps overhead", "light": "filtered through tall lace curtains onto scuffed parquet", "tactile": "cool marble sills and velvet worn thin at the armrests"},
    {"smell": "old rag paper, iron-gall ink, and dried lavender", "sound": "dry pages turning, a radiator knocking twice in the corner", "light": "a single green-shaded reading lamp leaving the shelves in shadow", "tactile": "brittle leather bindings and dusty brass latches"},
    {"smell": "bitter almonds, roasted coffee, and wet stone", "sound": "clinking porcelain spoons and muffled voices through double doors", "light": "pale grey daylight catching the rim of water glasses", "tactile": "starched linen napkins and chilled silver handles"},
    {"smell": "turpentine, damp plaster, and cedarwood shavings", "sound": "rain tapping on skylight glass and an occasional creak of floorboards", "light": "high diffused north light sharpening every crack in the wall", "tactile": "chalky plaster dust and rough unpainted timber"},
    {"smell": "mineral steam, pine soap, and tarnished copper", "sound": "water dripping into tiled basins with a hollow echo", "light": "misty amber sconces reflected in wet stone", "tactile": "condensation beading on cold iron railings"},
    {"smell": "cigar ash, damp overcoat tweed, and candle wax", "sound": "streetcar bells far off and the soft hiss of a coal grate", "light": "low firelight throwing elongated shadows across the wallpaper", "tactile": "heavy brass keys and rough-grained oak tabletops"},
]

_LIVING_MOTIF_TEMPLATES: List[Dict[str, Any]] = [
    {
        "symbol": "the scent of coal smoke and wet wool",
        "channel": "smell",
        "sensoryAnchor": "clings to sleeves and doorways whenever someone arrives from outside",
        "meanings": ["the ordinary comfort of shelter against the season", "the uneasy intrusion of outside debt into a closed parlor", "suffocating guilt that cannot be aired out", "cold clarity once the windows are finally thrown open"],
    },
    {
        "symbol": "a hairline crack in a porcelain cup",
        "channel": "touch",
        "sensoryAnchor": "felt under the thumb whenever tea or coffee is served in polite company",
        "meanings": ["a minor, forgivable flaw in domestic politeness", "an unspoken fracture everyone pretends not to notice", "the fragile boundary keeping a confession from spilling", "honest proof that what broke can no longer be glazed over"],
    },
    {
        "symbol": "a single flat piano note from an adjoining room",
        "channel": "sound",
        "sensoryAnchor": "struck hesitantly behind closed double doors during a lull in talk",
        "meanings": ["a nostalgic echo of a happier season years ago", "an irritating reminder of an unresolved obligation", "a quiet warning that someone nearby is listening", "the last lingering chord after every illusion has fallen silent"],
    },
    {
        "symbol": "slanting afternoon light across ledgers and dust",
        "channel": "sight",
        "sensoryAnchor": "illuminates ink erasures, dust motes, and fingerprints on polished wood",
        "meanings": ["the drowsy stillness of an archive left undisturbed", "scrutiny that makes small discrepancies impossible to hide", "an unforgiving spotlight on forged or selective memory", "clean winter daylight strip-searching the whole house"],
    },
    {
        "symbol": "cold iron latches and stuck pocket-watches",
        "channel": "object",
        "sensoryAnchor": "the tiny mechanical resistance of doors, clasps, and stopped timepieces",
        "meanings": ["habits of an orderly household keeping time", "delay, stalled departures, and unfinished business", "the trap snapping shut around an old alibi", "release—the quiet click of a door finally opening"],
    },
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
    nov = json.loads(p.read_text(encoding="utf-8"))
    return _ensure_v4_novel_fields(nov)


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


def _build_sensory_atlas(
    macro_world: Dict[str, Any],
    locs: List[Dict[str, Any]],
    chapter_count: int,
    rng: random.Random,
) -> Dict[str, Any]:
    """Builds per-location 5-sense dossiers + a novel-wide weather/season progression arc."""
    palette = macro_world.get("imageryPalette") or {}
    loc_dossiers: List[Dict[str, Any]] = []
    pool = list(_SENSORY_PLACE_POOL)
    rng.shuffle(pool)
    for i, loc in enumerate(locs or [{"id": "loc_1", "name": "the main parlor"}]):
        base = pool[i % len(pool)]
        loc_dossiers.append(
            {
                "id": loc.get("id", f"loc_{i+1}"),
                "name": loc.get("name", f"Room {i+1}"),
                "smell": base["smell"],
                "sound": (palette.get("soundCues") or [base["sound"]])[i % max(1, len(palette.get("soundCues") or [base["sound"]]))] if i == 0 and palette.get("soundCues") else base["sound"],
                "light": (palette.get("lightingCues") or [base["light"]])[i % max(1, len(palette.get("lightingCues") or [base["light"]]))] if i == 0 and palette.get("lightingCues") else base["light"],
                "tactile": base["tactile"],
                "placeMemory": f"Carries the quiet imprint of an earlier season—what was promised or left unsaid inside {loc.get('name', 'this room')} still colors how people stand near the doorway.",
            }
        )
    weather_set = rng.choice(_WEATHER_PROGRESSION_SETS)
    weather_arc: List[Dict[str, Any]] = []
    for idx in range(chapter_count):
        step = weather_set[min(len(weather_set) - 1, int(round(idx * (len(weather_set) - 1) / max(1, chapter_count - 1))))]
        weather_arc.append({"chapterIndex": idx, **step})
    return {"locations": loc_dossiers, "weatherArc": weather_arc}


def _build_living_motifs(
    macro_world: Dict[str, Any],
    items: List[Dict[str, Any]],
    facts: List[Dict[str, Any]],
    chapter_count: int,
    rng: random.Random,
) -> List[Dict[str, Any]]:
    """Constructs 4 tracked living symbols/images whose meaning mutates across the novel."""
    templates = list(_LIVING_MOTIF_TEMPLATES)
    rng.shuffle(templates)
    chosen = templates[:4]
    motifs: List[Dict[str, Any]] = []
    for m_idx, tpl in enumerate(chosen):
        meanings = tpl["meanings"]
        arc = []
        for ch_idx in range(chapter_count):
            stage = min(len(meanings) - 1, int(round(ch_idx * (len(meanings) - 1) / max(1, chapter_count - 1))))
            arc.append({"chapterIndex": ch_idx, "meaning": meanings[stage]})
        motifs.append(
            {
                "id": f"motif_{m_idx + 1}",
                "symbol": tpl["symbol"],
                "channel": tpl["channel"],
                "sensoryAnchor": tpl["sensoryAnchor"],
                "meaningArc": arc,
            }
        )
    # Anchor the 4th motif to a real conserved object from the world if present
    if items and motifs:
        it0 = items[0]["name"]
        motifs[-1]["symbol"] = f"the tactile weight of {it0}"
        motifs[-1]["sensoryAnchor"] = f"noticed in how hands rest near or recoil from {it0}"
    return motifs


def _build_orbiting_cast(
    macro_world: Dict[str, Any],
    agents: List[Dict[str, Any]],
    locs: List[Dict[str, Any]],
    chapter_count: int,
    rng: random.Random,
) -> List[Dict[str, Any]]:
    """Generates 5–6 transient pop-in/pop-out minor characters (with boomerang cameos) to populate the world."""
    core_names_low = {str(a.get("name", "")).lower() for a in agents}
    core_firsts = {n.split()[0] for n in core_names_low if n}
    pool = [
        p for p in _SATELLITE_POOL
        if p["name"].lower() not in core_names_low and p["name"].split()[0].lower() not in core_firsts
    ]
    rng.shuffle(pool)
    count = min(len(pool), max(4, min(6, chapter_count + 1)))
    satellites: List[Dict[str, Any]] = []
    for s_idx, sat in enumerate(pool[:count]):
        first_ch = s_idx % chapter_count
        appearances = [first_ch]
        boomerang = ""
        # Make half of the satellites boomerang back later with a quiet devastating detail!
        if s_idx % 2 == 0 and chapter_count >= 3:
            second_ch = min(chapter_count - 1, first_ch + max(2, chapter_count // 2))
            if second_ch != first_ch:
                appearances.append(second_ch)
                loc_nm = locs[second_ch % len(locs)]["name"] if locs else "the hallway"
                boomerang = (
                    f"Reappears casually in Chapter {second_ch + 1} near {loc_nm} and lets slip an ordinary, "
                    f"unprompted detail about timing, a receipt, or an overheard remark that quietly upends a core character's certainty."
                )
        satellites.append(
            {
                "id": f"sat_{s_idx + 1}",
                "name": sat["name"],
                "role": sat["role"],
                "physicalTell": sat["tell"],
                "speechCadence": sat["cadence"],
                "appearances": sorted(set(appearances)),
                "boomerangPayoff": boomerang,
            }
        )
    return satellites


def _build_meta_layers(
    macro_world: Dict[str, Any],
    items: List[Dict[str, Any]],
    facts: List[Dict[str, Any]],
    opts: Dict[str, Any],
) -> Dict[str, Any]:
    """Configures toggleable Borges/Nabokov/Proust literary meta layers (opt-in by default)."""
    meta_in = opts.get("metaLayers") or {}
    it0 = items[0]["name"] if items else "the missing ledger"
    f0 = facts[0]["label"] if facts else "what happened on that earlier winter evening"
    return {
        "archivistFootnotes": bool(meta_in.get("archivistFootnotes", opts.get("enableArchivistFootnotes", False))),
        "archivistPersona": str(
            meta_in.get("archivistPersona")
            or "An unnamed municipal archivist editing these papers thirty years later—dry, scrupulous, quietly skeptical of family legend"
        ),
        "mirrorTale": bool(meta_in.get("mirrorTale", opts.get("enableMirrorTale", False))),
        "mirrorTaleTitle": str(meta_in.get("mirrorTaleTitle") or "The Parable of the Double Survey"),
        "mirrorTalePremise": str(
            meta_in.get("mirrorTalePremise")
            or f"A local winter anecdote or serialized pamphlet about two heirs disputing a boundary that mirrors {f0} from an oblique angle."
        ),
        "memoryArchiveDrift": bool(meta_in.get("memoryArchiveDrift", opts.get("enableMemoryArchiveDrift", False))),
        "driftDetail": str(
            meta_in.get("driftDetail")
            or f"In early recollection a witness is certain {it0} was sealed in bright afternoon light before rain fell; a later documentary ledger records a wet midnight signature."
        ),
    }


def _plan_chapter_expansions(
    ch_idx: int,
    chapter_count: int,
    target_pages: int,
    medium: str,
    beats_count: int,
    orbiting_cast: List[Dict[str, Any]],
    living_motifs: List[Dict[str, Any]],
    sensory_atlas: Dict[str, Any],
    meta_layers: Dict[str, Any],
    rng: random.Random,
) -> List[Dict[str, Any]]:
    """Schedules structured non-repetitive expansion sub-scenes around a chapter's Lean beats to hit targetPages (8–36p)."""
    if medium == "screenplay" or target_pages <= 11:
        return []
    # How many expansion passages should we interleave based on target_pages?
    if target_pages <= 15:
        desired = 2
    elif target_pages <= 22:
        desired = 3
    elif target_pages <= 28:
        desired = 4
    else:
        desired = 5

    cameos_here = [s for s in orbiting_cast if ch_idx in (s.get("appearances") or [])]
    motif_a = living_motifs[ch_idx % len(living_motifs)] if living_motifs else None
    motif_b = living_motifs[(ch_idx + 1) % len(living_motifs)] if len(living_motifs) > 1 else motif_a
    weather_arc = (sensory_atlas or {}).get("weatherArc") or []
    w_cue = weather_arc[ch_idx] if ch_idx < len(weather_arc) else {"label": "cold dusk", "seasonCue": "wet stone and drafty halls"}

    expansions: List[Dict[str, Any]] = []
    # 1. Threshold Walk (before beat 0) — Dostoevskian dread/approach & sense of place
    expansions.append(
        {
            "id": f"exp_ch{ch_idx + 1}_threshold",
            "kind": "threshold_walk",
            "label": "Threshold Approach",
            "afterBeatIdx": -1,
            "targetWords": 650,
            "brief": (
                f"Follow the focal character approaching the opening room through {w_cue.get('label', 'the weather').lower()} "
                f"({w_cue.get('seasonCue', '')}). Ground the reader in smell, temperature, rehearsed thoughts, and physical hesitation before entering—do NOT trigger the first Lean plot action yet."
            ),
            "motifId": motif_a["id"] if motif_a else "",
            "cameoIds": [cameos_here[0]["id"]] if cameos_here else [],
        }
    )

    # 2. Salon / Table Set-Piece (around beat 1) — crowded social texture + orbiting cameo interruption
    if desired >= 2:
        sat_txt = (
            f"Have {cameos_here[0]['name']} ({cameos_here[0]['role']}) pop in briefly—{cameos_here[0]['physicalTell']}—disrupting the room with mundane talk or an errand."
            if cameos_here
            else "Fill the room with ordinary social business—pouring tea, clinking cutlery, polite surface talk masking unspoken strain."
        )
        expansions.append(
            {
                "id": f"exp_ch{ch_idx + 1}_salon",
                "kind": "salon_setpiece",
                "label": "Parlor & Social Texture",
                "afterBeatIdx": min(max(0, beats_count - 2), 1),
                "targetWords": 750,
                "brief": f"Hold the room open in a rich social set-piece before the next major turn lands. {sat_txt} Keep all dialogue layered with subtext.",
                "motifId": motif_b["id"] if motif_b else "",
                "cameoIds": [s["id"] for s in cameos_here[:2]],
            }
        )

    # 3. Proustian Memory Spiral OR Embedded Documentary Artifact (around midpoint)
    if desired >= 3:
        use_artifact = (ch_idx % 2 == 1) and (ch_idx > 0)
        if use_artifact:
            expansions.append(
                {
                    "id": f"exp_ch{ch_idx + 1}_artifact",
                    "kind": "embedded_artifact",
                    "label": "Documentary Excerpt",
                    "afterBeatIdx": min(max(0, beats_count - 2), max(1, beats_count // 2)),
                    "targetWords": 550,
                    "brief": (
                        "Pause inside the scene as a character examines a concrete paper artifact—an unmailed letter, parish ledger page, promissory note, or old survey marginalia. "
                        "Include 1–2 short verbatim block-quoted excerpts prefixed with '> ' showing handwriting, dates, or a quiet discrepancy, followed by the character's physical reaction."
                    ),
                    "motifId": motif_a["id"] if motif_a else "",
                    "cameoIds": [],
                }
            )
        else:
            cue = motif_a["symbol"] if motif_a else "a sharp household scent"
            expansions.append(
                {
                    "id": f"exp_ch{ch_idx + 1}_memory",
                    "kind": "memory_spiral",
                    "label": "Involuntary Memory",
                    "afterBeatIdx": min(max(0, beats_count - 2), max(1, beats_count // 2)),
                    "targetWords": 700,
                    "brief": (
                        f"Triggered spontaneously by {cue}, let the narrative spiral into a vivid, tactile memory of an earlier year—specific weather, voices, a small betrayal or tenderness—then snap sharply back to the present room where the other person is still waiting for a reply."
                    ),
                    "motifId": motif_a["id"] if motif_a else "",
                    "cameoIds": [],
                }
            )

    # 4. Mirror Tale (if metaLayers.mirrorTale is ON) OR Quiet Reverberation
    if desired >= 4:
        if meta_layers.get("mirrorTale") and ch_idx in (1, max(2, chapter_count - 2)):
            expansions.append(
                {
                    "id": f"exp_ch{ch_idx + 1}_mirror",
                    "kind": "mirror_tale",
                    "label": meta_layers.get("mirrorTaleTitle") or "Embedded Mirror Tale",
                    "afterBeatIdx": max(1, beats_count - 2),
                    "targetWords": 720,
                    "brief": (
                        f"Weave in an embedded anecdote, pamphlet reading, or fireside tale titled «{meta_layers.get('mirrorTaleTitle', 'the local parable')}»: "
                        f"{meta_layers.get('mirrorTalePremise', '')} Let listeners react unevenly without anyone explicitly stating the parallel."
                    ),
                    "motifId": motif_b["id"] if motif_b else "",
                    "cameoIds": [cameos_here[-1]["id"]] if cameos_here else [],
                }
            )
        else:
            expansions.append(
                {
                    "id": f"exp_ch{ch_idx + 1}_reverb",
                    "kind": "reverberation",
                    "label": "Room Cooling Down",
                    "afterBeatIdx": max(1, beats_count - 1),
                    "targetWords": 600,
                    "brief": (
                        "Linger in the physical aftermath after the chapter's climactic exchange—chairs pushed back, wax cooling, footsteps fading down the corridor, "
                        "and one lingering sensory echo that carries the emotional weight into the next chapter."
                    ),
                    "motifId": motif_b["id"] if motif_b else "",
                    "cameoIds": [],
                }
            )

    # 5. Extra Proustian / Documentary / Cameo beat for 29–36p chapters
    if desired >= 5:
        extra_kind = "memory_spiral" if any(e["kind"] == "embedded_artifact" for e in expansions) else "embedded_artifact"
        expansions.append(
            {
                "id": f"exp_ch{ch_idx + 1}_deep",
                "kind": extra_kind,
                "label": "Deepening Detour" if extra_kind == "memory_spiral" else "Archival Folio",
                "afterBeatIdx": max(0, beats_count - 2),
                "targetWords": 680,
                "brief": (
                    "Deepen the emotional and historical stakes through a second concrete sensory detour—never repeating earlier scenes—illuminating what was lost before the story began."
                    if extra_kind == "memory_spiral"
                    else "Surface a second brief documentary trace (a margin annotation, receipt, or postmarked envelope prefixed with '> ') that complicates what everyone believes."
                ),
                "motifId": motif_a["id"] if motif_a else "",
                "cameoIds": [cameos_here[-1]["id"]] if cameos_here else [],
            }
        )

    return expansions


def _build_pacing_plan(
    blurb: str,
    agents: List[Dict[str, Any]],
    chapter_count: int,
    pacing_profile: str = "ai_auto",
    waveform: str = "breather",
    macro_topo: str = "symphonic",
    provider: str = "instant",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Creates a formal Curtain-Raise Entrance Schedule, Iceberg Information-Drip throttle,
    and Genette Tempo / Camera Aperture choreography (AI Auto-Choreographed or user-selected)."""
    req = str(pacing_profile or "ai_auto").strip().lower()
    if req not in {p["id"] for p in PACING_PROFILES}:
        req = "ai_auto"

    low = (blurb or "").lower()
    if req == "ai_auto":
        # Smart heuristic + optional LLM refinement for AI Auto-Choreographed pacing
        if any(w in low for w in ("salon", "memory", "autumn", "estate", "parish", "archive", "proust", "189", "190", "winter", "spa")):
            resolved = "slow_burn"
            rationale = "AI Auto-Pacing chose Classic Slow-Burn: opens on a single figure in narrow closeup, staggers cast entrances across Chapter I–II, and drips buried secrets gradually."
        elif any(w in low for w in ("debt", "confess", "guilt", "gambl", "bankrupt", "parlor", "dostoev", "humiliat", "fever")):
            resolved = "dostoevsky_fever"
            rationale = "AI Auto-Pacing chose Dostoevskian Fever: begins with claustrophobic solo dread and interrupted escalations before erupting into ensemble confrontations."
        elif waveform == "comedy_wave" or any(w in low for w in ("heist", "noir", "murder", "detective", "train", "ferry", "clock", "chase")):
            resolved = "propulsive"
            rationale = "AI Auto-Pacing chose Taut & Propulsive: crisp 2-person openings, hard ellipsis cuts between locations, and brisk subtextual dialogue."
        elif macro_topo in ("spiral", "matryoshka"):
            resolved = "chamber_intimacy"
            rationale = "AI Auto-Pacing chose Chamber Intimacy: keeps the aperture tightly on 1–2 people at a time so each psychological reframe lands with maximum clarity."
        else:
            resolved = "slow_burn"
            rationale = "AI Auto-Pacing chose Classic Slow-Burn: prevents Page 1 roll-calls by staggering character entrances and holding back deeper threads under the iceberg."
    else:
        resolved = req
        pmeta = next((p for p in PACING_PROFILES if p["id"] == resolved), PACING_PROFILES[1])
        rationale = f"User-selected {pmeta['name']}: {pmeta['desc']}"

    spec = _PACING_BASE_SPECS.get(resolved, _PACING_BASE_SPECS["slow_burn"])
    max_open = int(spec["maxOpeningCast"])

    # Build Curtain-Raise Entrance Schedule so NEVER 4 characters get dumped on Page 1!
    entrance_schedule: List[Dict[str, Any]] = []
    for idx, ag in enumerate(agents):
        if idx == 0:
            ent_ch, ent_seg = 0, 0
            note = "Opens Chapter I alone (or with one focal counterweight) in tight sensory closeup."
        elif idx == 1:
            ent_ch = 0
            ent_seg = 0 if max_open >= 2 else 1
            note = "Enters as the first human counterweight once the opening atmosphere has settled."
        elif idx == 2:
            ent_ch = 0
            ent_seg = 3 if resolved in ("slow_burn", "dostoevsky_fever", "chamber_intimacy") else 2
            note = "Crosses the threshold mid-chapter—never named or described in the opening roll-call."
        elif idx == 3:
            ent_ch = 1 if (resolved in ("slow_burn", "chamber_intimacy") and chapter_count >= 3) else 0
            ent_seg = 0 if ent_ch == 1 else 4
            note = "Held back until the second wave so the reader absorbs the first dynamic before widening the circle."
        else:
            ent_ch = min(chapter_count - 1, 1 + ((idx - 3) % max(1, chapter_count - 1)))
            ent_seg = 1
            note = "Enters later as a widening social/moral complication."
        entrance_schedule.append(
            {
                "agentId": ag["id"],
                "agentName": ag["name"],
                "enterChapter": ent_ch,
                "enterPassage": ent_seg,
                "entranceNote": note,
            }
        )

    rev_b = min(max(0, chapter_count - 2), int(spec["revealB"]))
    rev_c = min(max(1, chapter_count - 1), int(spec["revealC"]))
    interrupted_chs = [0, 1] if (spec["interrupted"] and chapter_count >= 4) else ([0] if spec["interrupted"] else [])

    return {
        "requestedProfile": req,
        "resolvedProfile": resolved,
        "rationale": rationale,
        "maxOpeningCast": max_open,
        "dialogueRange": spec["dialogueRange"],
        "openingAperture": spec["openingAperture"],
        "openingTempo": spec["openingTempo"],
        "entranceSchedule": entrance_schedule,
        "infoDrip": {
            "openingThreads": ["A"],
            "revealThreadBChapter": rev_b,
            "revealThreadCChapter": rev_c,
            "ruleOfOne": True,
        },
        "interruptedEscalations": interrupted_chs,
    }


_DIALOGUE_FINGERPRINT_PRESETS: List[Dict[str, str]] = [
    {
        "sentenceLength": "short & clipped (4–10 words, crisp stops)",
        "formality": "plainspoken & guarded",
        "deflectionHabit": "answers uncomfortable questions with a flat counter-question",
        "speechCadence": "economical, pauses before naming people or money",
        "physicalTell": "checks cufflinks or aligns an object along the table edge",
    },
    {
        "sentenceLength": "long, winding clauses with polite parentheticals (18–28 words)",
        "formality": "polished, formal, lightly aristocratic",
        "deflectionHabit": "redirects tension toward weather, etiquette, or an old anecdote",
        "speechCadence": "unhurried, musical, drops the sharpest truth at the very end of a sentence",
        "physicalTell": "rests fingertips briefly against porcelain or folds a handkerchief twice",
    },
    {
        "sentenceLength": "uneven bursts — sudden declarations cut off mid-thought (8–16 words)",
        "formality": "candid, slightly abrasive, colloquial",
        "deflectionHabit": "laughs half a beat too early or changes the subject to practical arithmetic",
        "speechCadence": "impatient, interrupts polite silences",
        "physicalTell": "leans forward on both elbows or taps knuckles against wood",
    },
    {
        "sentenceLength": "measured, dry aphoristic statements (11–18 words)",
        "formality": "scholarly, understated, ironic",
        "deflectionHabit": "corrects a minor date or word choice instead of answering the real accusation",
        "speechCadence": "soft-spoken, deliberate, rarely raises volume",
        "physicalTell": "removes spectacles to clean them before delivering bad news",
    },
    {
        "sentenceLength": "hesitant fragments that gather sudden certainty (6–15 words)",
        "formality": "intimate, observant, unadorned",
        "deflectionHabit": "falls silent for two beats and looks at a doorway or window",
        "speechCadence": "quiet, notices small contradictions aloud",
        "physicalTell": "turns a ring or pencil slowly between thumb and forefinger",
    },
]

_REROLL_NAME_POOLS: Dict[str, List[str]] = {
    "european": [
        "Matilda Lindner", "Clemens Bauer", "Helena Novakova", "Anselm Vogt", "Klara Breitenbach",
        "Simeon Krall", "Dorothea Weissgerber", "Lukas Halvorsen", "Paulina Marek", "Frederik Holm",
        "Agnes Kottler", "Bastian Reuter", "Nadia Kowalska", "Oskar Lindholm",
    ],
    "iberian": [
        "Mafalda Correia", "Beatriz Mendonça", "Henrique Tavares", "Duarte Silveira", "Clara Nogueira",
        "Inês Echeverría", "Tomás Salgado", "Rafael Mendizábal", "Nicanor Pezoa", "Leonor Azevedo",
        "Gaspar Vasconcelos", "Catarina Magalhães", "Sebastião Mendes", "Paloma Quiroga",
    ],
    "general": [
        "Maren Halvorsen", "Gideon Talsma", "Sabine Falk", "Celia Pinter", "Willem Broek",
        "Oskarina Varga", "Ludvik Horak", "Hanna Sorensen", "Anselm Dietz", "Balthasar Kroll",
        "Corinne Delacroix", "Tadeusz Zielinski", "Miriam Adler", "Ronan Gallagher",
    ],
}


def _ensure_dialogue_fingerprints(novel: Dict[str, Any]) -> None:
    """Ensures every core character has a distinct Dialogue Voice Fingerprint (#3E Blindfold Separation)."""
    mw = novel.get("macroWorld") or {}
    init_st = mw.get("initialState") or {}
    agents = init_st.get("agents") or mw.get("agents") or []
    voices = mw.setdefault("characterVoices", {})
    for idx, ag in enumerate(agents):
        aid = ag.get("id")
        if not aid:
            continue
        preset = _DIALOGUE_FINGERPRINT_PRESETS[idx % len(_DIALOGUE_FINGERPRINT_PRESETS)]
        cur = dict(voices.get(aid) or {})
        cur.setdefault("name", ag.get("name", aid))
        cur.setdefault("archetype", ag.get("archetype", ""))
        cur.setdefault("sentenceLength", preset["sentenceLength"])
        cur.setdefault("formality", preset["formality"])
        cur.setdefault("deflectionHabit", preset["deflectionHabit"])
        if not cur.get("speechCadence"):
            cur["speechCadence"] = preset["speechCadence"]
        if not cur.get("physicalTell"):
            cur["physicalTell"] = preset["physicalTell"]
        voices[aid] = cur


def _ensure_v4_novel_fields(novel: Dict[str, Any]) -> Dict[str, Any]:
    """Lazily backfills v4 Grand Novel fields on legacy v3 novels so existing saved projects open cleanly in the Time-Graph."""
    if not isinstance(novel, dict):
        return novel
    chs = novel.get("chapters") or []
    ch_count = max(1, len(chs))
    mw = novel.get("macroWorld") or {}
    init_st = mw.get("initialState") or {}
    agents = init_st.get("agents") or mw.get("agents") or []
    items = (init_st.get("env") or {}).get("items") or mw.get("items") or []
    locs = (init_st.get("env") or {}).get("locations") or mw.get("locations") or []
    facts = init_st.get("factDefs") or mw.get("facts") or []
    rng = random.Random(int(novel.get("seed") or 42))

    if not novel.get("plotThreads"):
        novel["plotThreads"] = _build_plot_threads(mw, agents, items, facts)
    if not novel.get("sensoryAtlas"):
        novel["sensoryAtlas"] = _build_sensory_atlas(mw, locs, ch_count, rng)
    if not novel.get("livingMotifs"):
        novel["livingMotifs"] = _build_living_motifs(mw, items, facts, ch_count, rng)
    if not novel.get("orbitingCast"):
        novel["orbitingCast"] = _build_orbiting_cast(mw, agents, locs, ch_count, rng)
    if not novel.get("metaLayers"):
        novel["metaLayers"] = _build_meta_layers(mw, items, facts, {})
    if not novel.get("pacingPlan"):
        novel["pacingPlan"] = _build_pacing_plan(
            blurb=novel.get("blurb", ""),
            agents=agents,
            chapter_count=ch_count,
            pacing_profile=str(novel.get("pacingProfile") or "ai_auto"),
            waveform=str(novel.get("waveform") or "breather"),
            macro_topo=str(novel.get("macroTopology") or "symphonic"),
        )
    novel.setdefault("pacingProfile", novel["pacingPlan"].get("requestedProfile", "ai_auto"))
    novel.setdefault("illustrations", [])
    novel.setdefault("graphHistory", [])
    _ensure_dialogue_fingerprints(novel)

    for idx, ch in enumerate(chs):
        ch.setdefault("plate", None)
        if "expansionPassages" not in ch:
            ch["expansionPassages"] = _plan_chapter_expansions(
                ch_idx=idx,
                chapter_count=ch_count,
                target_pages=int(ch.get("targetPages") or 12),
                medium=ch.get("medium", "short_story"),
                beats_count=len((ch.get("plot") or {}).get("beats") or []) or 5,
                orbiting_cast=novel["orbitingCast"],
                living_motifs=novel["livingMotifs"],
                sensory_atlas=novel["sensoryAtlas"],
                meta_layers=novel["metaLayers"],
                rng=rng,
            )
    return novel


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
    default_target_pages: int = 20,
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
                "targetPages": 12 if med == "screenplay" else max(8, min(36, int(default_target_pages or 20))),
                "depth": 6 if (is_first or is_last) else 5,
                "activeThreads": active_threads,
                "boundaryExport": b_exp,
                "unreliableDiff": unreliable_cfg,
                "expansionPassages": [],
                "plate": None,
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
    target_pages_per_chapter = max(8, min(36, int(opts.get("targetPagesPerChapter") or 20)))
    pacing_profile = str(opts.get("pacingProfile") or "ai_auto").strip().lower()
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
    sensory_atlas = _build_sensory_atlas(macro_world, locs, chapter_count, rng)
    living_motifs = _build_living_motifs(macro_world, items, facts, chapter_count, rng)
    orbiting_cast = _build_orbiting_cast(macro_world, agents, locs, chapter_count, rng)
    meta_layers = _build_meta_layers(macro_world, items, facts, opts)
    pacing_plan = _build_pacing_plan(
        blurb=clean_blurb,
        agents=agents,
        chapter_count=chapter_count,
        pacing_profile=pacing_profile,
        waveform=waveform,
        macro_topo=macro_topo,
        provider=provider,
        model=model,
        api_key=api_key,
    )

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
        default_target_pages=target_pages_per_chapter,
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
        ch["expansionPassages"] = _plan_chapter_expansions(
            ch_idx=idx,
            chapter_count=chapter_count,
            target_pages=int(ch.get("targetPages") or target_pages_per_chapter),
            medium=ch.get("medium", "short_story"),
            beats_count=len((ch["plot"] or {}).get("beats") or []) or 5,
            orbiting_cast=orbiting_cast,
            living_motifs=living_motifs,
            sensory_atlas=sensory_atlas,
            meta_layers=meta_layers,
            rng=rng,
        )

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
        "targetPagesPerChapter": target_pages_per_chapter,
        "pacingProfile": pacing_plan["requestedProfile"],
        "pacingPlan": pacing_plan,
        "multiMedium": multi_medium,
        "unifiedVoice": unified_voice,
        "styleId": resolved_style,
        "povMode": pov_mode,
        "plotThreads": plot_threads,
        "sensoryAtlas": sensory_atlas,
        "livingMotifs": living_motifs,
        "orbitingCast": orbiting_cast,
        "metaLayers": meta_layers,
        "illustrations": [],
        "graphHistory": [],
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
    _ensure_dialogue_fingerprints(novel)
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

    # Active Interwoven Plot Threads for this chapter (respecting v4.1 Iceberg Information-Drip throttle!)
    pacing_plan = novel.get("pacingPlan") or {}
    drip = pacing_plan.get("infoDrip") or {}
    rev_b = int(drip.get("revealThreadBChapter", 0))
    rev_c = int(drip.get("revealThreadCChapter", 1))
    if ch.get("activeThreads"):
        visible_threads = []
        withheld_threads = []
        for t in ch["activeThreads"]:
            tid = t.get("id")
            if tid == "B" and chapter_index < rev_b:
                withheld_threads.append(t["name"])
            elif tid == "C" and chapter_index < rev_c:
                withheld_threads.append(t["name"])
            else:
                visible_threads.append(t)
        if not visible_threads:
            visible_threads = ch["activeThreads"][:1]
        t_lines = [f"  * {t['name']}: {t['focus']}" for t in visible_threads]
        lines.append("INTERWOVEN PLOT THREADS TO BRAID IN THIS CHAPTER:\n" + "\n".join(t_lines))
        if withheld_threads:
            lines.append(
                f"ICEBERG INFORMATION DRIP (HOLD BACK FOR LATER CHAPTERS): Do NOT dump or explain {', '.join(withheld_threads)} yet — let only faint, unannotated surface traces exist."
            )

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

    # v4 Weather, Sensory Atlas & Living Symbolism
    atlas = novel.get("sensoryAtlas") or {}
    w_arc = atlas.get("weatherArc") or []
    if chapter_index < len(w_arc):
        wc = w_arc[chapter_index]
        lines.append(
            f"CHAPTER ATMOSPHERE & WEATHER: {wc.get('label', '')} — {wc.get('seasonCue', '')}; light: {wc.get('lightCue', '')}; air: {wc.get('temperature', '')}."
        )
    motifs = novel.get("livingMotifs") or []
    if motifs:
        m_lines = []
        for m in motifs[:3]:
            arc = m.get("meaningArc") or []
            m_stage = next((x["meaning"] for x in arc if x.get("chapterIndex") == chapter_index), arc[-1]["meaning"] if arc else "")
            m_lines.append(f"  * {m['symbol']} ({m.get('channel', 'image')}): {m.get('sensoryAnchor', '')} -> subtle emotional resonance here: {m_stage}")
        lines.append(
            "LIVING MOTIFS & SYMBOLISM (SHOW NEVER ANNOUNCE — weave through sensory detail without ever declaring 'this symbolized X'):\n"
            + "\n".join(m_lines)
        )

    # v4 Orbiting Pop-In / Pop-Out Cast scheduled in this chapter
    satellites_here = [s for s in (novel.get("orbitingCast") or []) if chapter_index in (s.get("appearances") or [])]
    if satellites_here:
        s_lines = []
        for s in satellites_here:
            apps = s.get("appearances") or []
            is_boomerang = len(apps) >= 2 and chapter_index == apps[-1] and s.get("boomerangPayoff")
            note = f" [BOOMERANG PAYOFF: {s['boomerangPayoff']}]" if is_boomerang else ""
            s_lines.append(
                f"  * {s['name']} ({s['role']}) — tell: {s.get('physicalTell', '')}; cadence: {s.get('speechCadence', '')}{note}"
            )
        lines.append("ORBITING MINOR CAST POPPING IN THIS CHAPTER (let them interrupt, carry errands, or add social friction naturally):\n" + "\n".join(s_lines))

    # v4 Literary Meta Layers (opt-in)
    meta = novel.get("metaLayers") or {}
    if meta.get("archivistFootnotes"):
        lines.append(
            f"META LAYER — ARCHIVIST FOOTNOTES (ACTIVE): Persona: {meta.get('archivistPersona', 'Later archivist')}. "
            "On key passages where memory or dates feel suspect, you may append ONE concise, restrained final paragraph starting literally with '[Archivist's Note: ...]' that quietly questions a date, notes a torn margin, or flags an omission."
        )
    if meta.get("memoryArchiveDrift"):
        lines.append(
            f"META LAYER — MEMORY VS. ARCHIVE DRIFT: {meta.get('driftDetail', '')} "
            "Keep the divergence subtle and concrete—never explain it outright."
        )
    if meta.get("mirrorTale"):
        lines.append(
            f"META LAYER — MIRROR TALE (MISE EN ABYME): «{meta.get('mirrorTaleTitle', '')}» — {meta.get('mirrorTalePremise', '')}"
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


def _lookup_sensory_brief(novel: Dict[str, Any], chapter_index: int, room_name: str) -> Dict[str, Any]:
    atlas = novel.get("sensoryAtlas") or {}
    locs = atlas.get("locations") or []
    rn_low = (room_name or "").lower()
    matched = next((l for l in locs if rn_low and rn_low in str(l.get("name", "")).lower()), locs[0] if locs else {})
    w_arc = atlas.get("weatherArc") or []
    wc = w_arc[chapter_index] if chapter_index < len(w_arc) else {}
    return {
        "locationName": matched.get("name", room_name or "the room"),
        "smell": matched.get("smell", ""),
        "sound": matched.get("sound", ""),
        "light": matched.get("light", ""),
        "tactile": matched.get("tactile", ""),
        "placeMemory": matched.get("placeMemory", ""),
        "weather": wc.get("label", ""),
        "seasonCue": wc.get("seasonCue", ""),
        "weatherLight": wc.get("lightCue", ""),
        "temperature": wc.get("temperature", ""),
    }


def _ensure_chapter_blueprint(novel: Dict[str, Any], chapter_index: int) -> Dict[str, Any]:
    ch = novel["chapters"][chapter_index]
    if ch.get("blueprint") and ch["blueprint"].get("scenes"):
        return ch["blueprint"]
    mw = novel["macroWorld"]
    memory_bible = _compose_chapter_memory_bible(novel, chapter_index)
    target_pages = max(8, min(36, int(ch.get("targetPages") or 20)))
    exps = list(ch.get("expansionPassages") or [])
    bp = compile_story_blueprint(
        world_meta=mw,
        initial_state=ch.get("startState") or mw["initialState"],
        plot=ch["plot"],
        target_pages=target_pages,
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

    # Interleave v4 Expansion Sub-Scenes around Lean beats for meaningful 20–36p chapter density!
    base_scenes = list(bp.get("scenes", []))
    motifs = novel.get("livingMotifs") or []
    motifs_by_id = {m["id"]: m for m in motifs}
    sats_by_id = {s["id"]: s for s in (novel.get("orbitingCast") or [])}
    meta = novel.get("metaLayers") or {}

    if exps and base_scenes and ch.get("medium", "short_story") != "screenplay":
        # Map Lean beat order -> expansion entries inserted right before beat 0 (-1) or after beat k
        before_first = [e for e in exps if int(e.get("afterBeatIdx", 0)) < 0]
        after_map: Dict[int, List[Dict[str, Any]]] = {}
        for e in exps:
            pos = int(e.get("afterBeatIdx", 0))
            if pos >= 0:
                after_map.setdefault(min(len(base_scenes) - 1, pos), []).append(e)

        def _make_exp_scene(exp: Dict[str, Any], anchor_scene: Dict[str, Any]) -> Dict[str, Any]:
            ekind = str(exp.get("kind") or "salon_setpiece")
            kind_meta = next((k for k in EXPANSION_KINDS if k["id"] == ekind), EXPANSION_KINDS[1])
            return {
                "index": 0,
                "beatStep": anchor_scene.get("beatStep", 0),
                "chapterLabel": f"{kind_meta['short']} · {exp.get('label', kind_meta['name'])}",
                "title": exp.get("label") or kind_meta["name"],
                "plane": "expansion",
                "expansionKind": ekind,
                "expansionId": exp.get("id", ""),
                "leanRule": f"v4 Expansion ({kind_meta['name']}) — preserves Lean state Γ_{anchor_scene.get('beatStep', 0)}",
                "targetWords": max(420, min(1100, int(exp.get("targetWords") or 650))),
                "openingDirective": "",
                "endingDirective": "",
                "mandatoryEvent": exp.get("brief") or kind_meta["desc"],
                "stateDeltas": ["Do NOT alter conserved item ownership or resolve the next Lean plot turn prematurely — deepen atmosphere, memory, subtext, and lived place."],
                "snapshot": anchor_scene.get("snapshot", {}),
                "roomScope": anchor_scene.get("roomScope", {}),
                "directing": anchor_scene.get("directing", {}),
                "subtextSheet": anchor_scene.get("subtextSheet", []),
                "focalizerMask": anchor_scene.get("focalizerMask"),
                "dramaticTags": [kind_meta["short"].upper(), "V4 EXPANSION"],
                "hardConstraints": anchor_scene.get("hardConstraints", []),
                "_motifId": exp.get("motifId", ""),
                "_cameoIds": list(exp.get("cameoIds") or []),
            }

        merged_scenes: List[Dict[str, Any]] = []
        for e in before_first:
            merged_scenes.append(_make_exp_scene(e, base_scenes[0]))
        for b_idx, sc in enumerate(base_scenes):
            merged_scenes.append(sc)
            for e in after_map.get(b_idx, []):
                merged_scenes.append(_make_exp_scene(e, sc))
        base_scenes = merged_scenes

    # Re-index & rebalance targetWords cleanly across all scenes so chapter length genuinely matches targetPages!
    wpp = 190 if ch.get("medium") == "screenplay" else 275
    total_target_words = max(1400, target_pages * wpp)
    per_scene_target = max(420, min(1150, int(total_target_words / max(1, len(base_scenes)))))
    chapter_sats = [s for s in (novel.get("orbitingCast") or []) if chapter_index in (s.get("appearances") or [])]

    # v4.1 Pacing, Curtain-Raise Entrance Stagger, Genette Tempo & Iceberg Throttle per passage!
    pacing_plan = novel.get("pacingPlan") or {}
    resolved_prof = pacing_plan.get("resolvedProfile", "slow_burn")
    ent_sched = pacing_plan.get("entranceSchedule") or []
    drip = pacing_plan.get("infoDrip") or {}
    interrupted_chs = set(pacing_plan.get("interruptedEscalations") or [])
    all_cast_agents = (mw.get("initialState") or {}).get("agents") or mw.get("agents") or []
    id_to_name = {a["id"]: a["name"] for a in all_cast_agents if isinstance(a, dict) and a.get("id")}
    # Track cumulative introduced agents so once a character enters, they stay introduced!
    introduced_names_so_far: List[str] = []

    for s_idx, sc in enumerate(base_scenes):
        sc["index"] = s_idx
        sc["targetWords"] = per_scene_target
        room_nm = (sc.get("roomScope") or {}).get("locationName", "")
        sc["sensoryBrief"] = _lookup_sensory_brief(novel, chapter_index, room_nm)

        # Compute Curtain-Raise Staggered Cast for this exact (chapter_index, s_idx)
        for ent in ent_sched:
            e_ch = int(ent.get("enterChapter", 0))
            e_seg = int(ent.get("enterPassage", 0))
            if (e_ch < chapter_index) or (e_ch == chapter_index and e_seg <= s_idx):
                nm = ent.get("agentName", "")
                if nm and nm not in introduced_names_so_far:
                    introduced_names_so_far.append(nm)

        # Always unlock any agent actively required by this Lean beat's mandatoryEvent (so Lean proof is never broken!)
        if not sc.get("expansionKind"):
            ev_low = str(sc.get("mandatoryEvent", "")).lower()
            for nm in id_to_name.values():
                if nm.lower() in ev_low and nm not in introduced_names_so_far:
                    introduced_names_so_far.append(nm)

        # On Chapter I Passage 0 (Threshold/Opening), strictly cap to maxOpeningCast (1 or 2 people — NEVER 4!)
        max_open = int(pacing_plan.get("maxOpeningCast", 1))
        if chapter_index == 0 and s_idx == 0 and len(introduced_names_so_far) > max_open:
            allowed_now = introduced_names_so_far[:max_open]
        else:
            allowed_now = list(introduced_names_so_far) if introduced_names_so_far else list(id_to_name.values())[:max_open]
        withheld_now = [nm for nm in id_to_name.values() if nm not in allowed_now]

        # Genette 4-Speed Tempo & Camera Aperture choreography per passage
        ekind = sc.get("expansionKind", "")
        if ekind in ("threshold_walk", "memory_spiral", "reverberation"):
            tempo = "stretch"
            aperture = "closeup" if s_idx == 0 or ekind == "memory_spiral" else "two_hander"
        elif ekind == "salon_setpiece":
            tempo = "scene"
            aperture = "ensemble_wide" if len(allowed_now) >= 3 else "two_hander"
        elif ekind in ("embedded_artifact", "mirror_tale"):
            tempo = "stretch"
            aperture = "closeup"
        elif s_idx == 0 and chapter_index == 0:
            tempo = pacing_plan.get("openingTempo", "stretch")
            aperture = pacing_plan.get("openingAperture", "closeup")
        elif resolved_prof == "propulsive" and s_idx > 0 and s_idx % 3 == 0:
            tempo = "ellipsis"
            aperture = "two_hander"
        elif s_idx == len(base_scenes) - 1 and chapter_index > 0:
            tempo = "scene"
            aperture = "ensemble_wide" if (resolved_prof == "dostoevsky_fever" and len(allowed_now) >= 3) else "two_hander"
        elif s_idx % 4 == 3 and resolved_prof == "slow_burn":
            tempo = "summary"
            aperture = "closeup"
        else:
            tempo = "scene"
            aperture = "two_hander" if len(allowed_now) <= 2 or resolved_prof == "chamber_intimacy" else "scene_focused"

        # Information Drip / Rule of One throttle
        if chapter_index == 0 and s_idx <= 1:
            drip_note = "STRICT ICEBERG OPENING (RULE OF ONE): Introduce NO backstory dump and NO parlor roll-call. Anchor on ONE physical place, ONE mood, and at most ONE subtle unspoken question."
        elif drip.get("ruleOfOne", True):
            drip_note = "INFORMATION DRIP (RULE OF ONE): Advance at most ONE new character entrance OR ONE new concrete clue/turn in this passage — leave the rest unspoken beneath the surface."
        else:
            drip_note = ""

        # Interrupted Escalation cue on mid-passage of early chapters
        interrupt_note = ""
        if chapter_index in interrupted_chs and s_idx == max(1, len(base_scenes) // 2) and not ekind:
            interrupt_note = "INTERRUPTED ESCALATION: Let the underlying tension sharpen, then interrupt or deflect it before a full verbal blowout (a knock, an errand, a sudden change of subject) so pressure accumulates for later chapters."

        sc["pacingBrief"] = {
            "profile": resolved_prof,
            "tempo": tempo,
            "aperture": aperture,
            "dialogueRange": pacing_plan.get("dialogueRange", "35–55%"),
            "allowedCast": allowed_now,
            "withheldCast": withheld_now,
            "infoDripNote": drip_note,
            "interruptedEscalation": interrupt_note,
        }

        # Filter scene roomScope presentAgentNames so withheld cast doesn't trigger accidental roll-calls!
        if withheld_now and isinstance(sc.get("roomScope"), dict):
            rs_copy = dict(sc["roomScope"])
            rs_copy["presentAgentNames"] = [nm for nm in (rs_copy.get("presentAgentNames") or []) if nm in allowed_now] or allowed_now[:max_open]
            sc["roomScope"] = rs_copy

        # Attach living motif cue
        m_id = sc.pop("_motifId", "")
        motif = motifs_by_id.get(m_id) or (motifs[(chapter_index + s_idx) % len(motifs)] if motifs else None)
        if motif:
            arc = motif.get("meaningArc") or []
            m_meaning = next((x["meaning"] for x in arc if x.get("chapterIndex") == chapter_index), arc[-1]["meaning"] if arc else "")
            sc["motifCue"] = {
                "symbol": motif["symbol"],
                "channel": motif.get("channel", "image"),
                "sensoryAnchor": motif.get("sensoryAnchor", ""),
                "meaning": m_meaning,
            }

        # Attach orbiting cameo cues (scheduled on expansion scenes or mid-chapter beats)
        c_ids = sc.pop("_cameoIds", [])
        if c_ids:
            sc["cameoCues"] = [sats_by_id[cid] for cid in c_ids if cid in sats_by_id]
        elif chapter_sats and s_idx in (1, max(2, len(base_scenes) // 2)):
            sc["cameoCues"] = [chapter_sats[s_idx % len(chapter_sats)]]
        else:
            sc["cameoCues"] = []

        # Attach opt-in Archivist Footnote cue on 1–2 strategic passages per chapter
        if meta.get("archivistFootnotes") and (sc.get("expansionKind") in ("embedded_artifact", "memory_spiral") or s_idx == len(base_scenes) // 2):
            sc["archivistFootnoteCue"] = {
                "persona": meta.get("archivistPersona", "Later municipal archivist"),
                "driftHint": meta.get("driftDetail", "") if meta.get("memoryArchiveDrift") else "",
            }
        else:
            sc["archivistFootnoteCue"] = None

        sc["sectionBreakBefore"] = False
        sc["sectionIndex"] = 1
        sc["sectionRoman"] = "I"

    bp["scenes"] = base_scenes
    bp["targetPages"] = target_pages
    bp["targetWords"] = total_target_words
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
    rt_report = None
    if provider == "instant":
        if ch.get("medium") == "screenplay":
            paras = [
                f"INT. {sc.get('roomScope', {}).get('locationName', 'THE ROOM').upper()} - NIGHT",
                f"{sc['mandatoryEvent']}.",
                "VOICE (O.S.)\n(quietly)\nYou knew this was coming.",
            ]
        elif sc.get("expansionKind") == "embedded_artifact":
            paras = [
                f"> EXTRACT FROM THE ESTATE ARCHIVE — {sc.get('title', 'FOLIO')}",
                f"> {sc['mandatoryEvent']}",
                f"The ink at the lower margin had blurred where a damp cuff once rested against the page.",
            ]
        else:
            paras = [f"{sc['mandatoryEvent']}."]
        if sc.get("archivistFootnoteCue"):
            paras.append(f"[Archivist's Note: The parish register for this week is missing two leaves; the date reported above rests solely on household recollection.]")
        woven_seg = {
            "index": segment_index,
            "beatStep": sc["beatStep"],
            "chapterLabel": sc["chapterLabel"],
            "title": sc["title"],
            "plane": sc["plane"],
            "expansionKind": sc.get("expansionKind", ""),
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
        rt_report = res.get("redteam")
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
        "redteam": rt_report,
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
    """Weaves one full chapter (or next segments) of a Fractal Novel with the full v4 blueprint & Memory Bible."""
    novel = get_novel(novel_id)
    if not novel:
        raise ValueError(f"Novel '{novel_id}' not found.")
    ch = novel["chapters"][chapter_index]
    ch["blueprint"] = None
    bp = _ensure_chapter_blueprint(novel, chapter_index)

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


def _push_graph_snapshot(novel: Dict[str, Any], label: str) -> None:
    """Stores a lightweight undo snapshot of the Time-Graph (excluding heavy wovenStory prose)."""
    hist = list(novel.get("graphHistory") or [])
    snap = {
        "ts": int(time.time()),
        "label": label[:120],
        "sensoryAtlas": json.loads(json.dumps(novel.get("sensoryAtlas") or {})),
        "livingMotifs": json.loads(json.dumps(novel.get("livingMotifs") or [])),
        "orbitingCast": json.loads(json.dumps(novel.get("orbitingCast") or [])),
        "metaLayers": json.loads(json.dumps(novel.get("metaLayers") or {})),
        "pacingPlan": json.loads(json.dumps(novel.get("pacingPlan") or {})),
        "pacingProfile": novel.get("pacingProfile", "ai_auto"),
        "plotThreads": json.loads(json.dumps(novel.get("plotThreads") or [])),
        "chapters": [
            {
                "targetPages": c.get("targetPages", 20),
                "expansionPassages": json.loads(json.dumps(c.get("expansionPassages") or [])),
                "nudgeBlurb": c.get("nudgeBlurb", ""),
                "lens": c.get("lens", "balanced"),
                "title": c.get("title", ""),
            }
            for c in novel.get("chapters", [])
        ],
    }
    hist.append(snap)
    novel["graphHistory"] = hist[-8:]


def undo_novel_graph(novel_id: str) -> Dict[str, Any]:
    """Restores the previous Time-Graph state while preserving all already-woven prose."""
    novel = get_novel(novel_id)
    if not novel:
        raise ValueError(f"Novel '{novel_id}' not found.")
    hist = list(novel.get("graphHistory") or [])
    if not hist:
        raise ValueError("No graph edit to undo.")
    snap = hist.pop()
    novel["graphHistory"] = hist
    novel["sensoryAtlas"] = snap.get("sensoryAtlas", novel.get("sensoryAtlas"))
    novel["livingMotifs"] = snap.get("livingMotifs", novel.get("livingMotifs"))
    novel["orbitingCast"] = snap.get("orbitingCast", novel.get("orbitingCast"))
    novel["metaLayers"] = snap.get("metaLayers", novel.get("metaLayers"))
    if snap.get("pacingPlan"):
        novel["pacingPlan"] = snap["pacingPlan"]
        novel["pacingProfile"] = snap.get("pacingProfile", novel.get("pacingProfile", "ai_auto"))
    novel["plotThreads"] = snap.get("plotThreads", novel.get("plotThreads"))
    saved_chs = snap.get("chapters") or []
    for idx, ch in enumerate(novel.get("chapters", [])):
        if idx < len(saved_chs):
            sc = saved_chs[idx]
            ch["targetPages"] = sc.get("targetPages", ch.get("targetPages", 20))
            ch["expansionPassages"] = sc.get("expansionPassages", ch.get("expansionPassages", []))
            ch["nudgeBlurb"] = sc.get("nudgeBlurb", ch.get("nudgeBlurb", ""))
            ch["lens"] = sc.get("lens", ch.get("lens", "balanced"))
            if not (ch.get("wovenStory") and ch["wovenStory"].get("chapters")):
                ch["blueprint"] = None
    save_novel(novel)
    return {"ok": True, "novel": novel, "restoredLabel": snap.get("label", "previous graph")}


def update_chapter_plan(
    novel_id: str,
    chapter_index: Optional[int] = None,
    *,
    target_pages: Optional[int] = None,
    add_expansion: Optional[Dict[str, Any]] = None,
    remove_expansion_id: Optional[str] = None,
    meta_layers: Optional[Dict[str, Any]] = None,
    pacing_profile: Optional[str] = None,
) -> Dict[str, Any]:
    """Directly updates a chapter's page budget, expansion passages, novel-level meta layers, or pacing profile."""
    novel = get_novel(novel_id)
    if not novel:
        raise ValueError(f"Novel '{novel_id}' not found.")
    _push_graph_snapshot(novel, "Manual Time-Graph update")
    chs = novel.get("chapters", [])
    rng = random.Random(int(novel.get("seed") or 42) + int(time.time()) % 997)

    if pacing_profile:
        mw = novel.get("macroWorld") or {}
        agents = (mw.get("initialState") or {}).get("agents") or mw.get("agents") or []
        new_pp = _build_pacing_plan(
            blurb=novel.get("blurb", ""),
            agents=agents,
            chapter_count=max(1, len(chs)),
            pacing_profile=pacing_profile,
            waveform=str(novel.get("waveform") or "breather"),
            macro_topo=str(novel.get("macroTopology") or "symphonic"),
        )
        novel["pacingProfile"] = new_pp["requestedProfile"]
        novel["pacingPlan"] = new_pp
        for c in chs:
            if not (c.get("wovenStory") and c["wovenStory"].get("chapters")):
                c["blueprint"] = None

    if isinstance(meta_layers, dict):
        cur_meta = dict(novel.get("metaLayers") or {})
        for k in ("archivistFootnotes", "archivistPersona", "mirrorTale", "mirrorTaleTitle", "mirrorTalePremise", "memoryArchiveDrift", "driftDetail"):
            if k in meta_layers:
                cur_meta[k] = meta_layers[k]
        novel["metaLayers"] = cur_meta
        for c in chs:
            if not (c.get("wovenStory") and c["wovenStory"].get("chapters")):
                c["blueprint"] = None

    if chapter_index is not None and 0 <= int(chapter_index) < len(chs):
        idx = int(chapter_index)
        ch = chs[idx]
        if target_pages is not None:
            new_tp = max(8, min(36, int(target_pages)))
            old_tp = int(ch.get("targetPages") or 20)
            ch["targetPages"] = new_tp
            # Re-plan expansions smoothly if user dramatically changes page budget and no manual removal happened
            if abs(new_tp - old_tp) >= 4 and not ch.get("locked"):
                ch["expansionPassages"] = _plan_chapter_expansions(
                    ch_idx=idx,
                    chapter_count=len(chs),
                    target_pages=new_tp,
                    medium=ch.get("medium", "short_story"),
                    beats_count=len((ch.get("plot") or {}).get("beats") or []) or 5,
                    orbiting_cast=novel.get("orbitingCast") or [],
                    living_motifs=novel.get("livingMotifs") or [],
                    sensory_atlas=novel.get("sensoryAtlas") or {},
                    meta_layers=novel.get("metaLayers") or {},
                    rng=rng,
                )
        if remove_expansion_id:
            ch["expansionPassages"] = [e for e in (ch.get("expansionPassages") or []) if e.get("id") != remove_expansion_id]
        if isinstance(add_expansion, dict):
            ekind = str(add_expansion.get("kind") or "salon_setpiece")
            kmeta = next((k for k in EXPANSION_KINDS if k["id"] == ekind), EXPANSION_KINDS[1])
            exps = list(ch.get("expansionPassages") or [])
            exps.append(
                {
                    "id": f"exp_ch{idx + 1}_{ekind}_{int(time.time() * 1000) % 100000}",
                    "kind": ekind,
                    "label": str(add_expansion.get("label") or kmeta["name"]),
                    "afterBeatIdx": int(add_expansion.get("afterBeatIdx") if add_expansion.get("afterBeatIdx") is not None else 1),
                    "targetWords": max(420, min(1100, int(add_expansion.get("targetWords") or 680))),
                    "brief": str(add_expansion.get("brief") or kmeta["desc"]),
                    "motifId": str(add_expansion.get("motifId") or ""),
                    "cameoIds": list(add_expansion.get("cameoIds") or []),
                }
            )
            ch["expansionPassages"] = exps
        if not (ch.get("wovenStory") and ch["wovenStory"].get("chapters")):
            ch["blueprint"] = None

    save_novel(novel)
    return {"ok": True, "novel": novel}


def direct_novel_graph(
    novel_id: str,
    prompt: str,
    *,
    scope: str = "whole",
    chapter_indices: Optional[List[int]] = None,
    thread_id: Optional[str] = None,
    provider: str = "instant",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """AI Showrunner Graph Director: translates a plain-English user prompt into structured mutations
    across the Story-Time Graph (page budgets, expansion passages, orbiting cameos, living motifs,
    weather/sensory dossiers, meta layers, and chapter nudges) while preserving locked/woven chapters!
    """
    novel = get_novel(novel_id)
    if not novel:
        raise ValueError(f"Novel '{novel_id}' not found.")
    clean_prompt = (prompt or "").strip()
    if not clean_prompt:
        raise ValueError("Please enter a Showrunner direction for the Story-Time Graph.")

    chs = novel.get("chapters", [])
    ch_count = len(chs)
    if not ch_count:
        raise ValueError("Novel has no chapters.")

    # Resolve target chapter indices from scope
    if scope in ("chapter", "range") and chapter_indices:
        targets = sorted({max(0, min(ch_count - 1, int(i))) for i in chapter_indices})
    elif scope == "thread" and thread_id:
        targets = [
            i for i, c in enumerate(chs)
            if any(t.get("id") == thread_id for t in (c.get("activeThreads") or []))
        ] or list(range(ch_count))
    else:
        targets = list(range(ch_count))

    _push_graph_snapshot(novel, f"[{scope}] {clean_prompt[:75]}")

    patch: Dict[str, Any] = {}
    if provider != "instant":
        ch_summary_lines = [
            f"Ch {i + 1} ({c['roman']} - {c['title']}): targetPages={c.get('targetPages', 20)}, lens={c.get('lens')}, locked={bool(c.get('locked'))}, woven={bool(c.get('wovenStory') and c['wovenStory'].get('chapters'))}, expansions={[e['kind'] for e in c.get('expansionPassages', [])]}"
            for i, c in enumerate(chs)
        ]
        llm_prompt = f"""You are a literary Showrunner Graph Architect editing a novel's Story-Time Graph.
NOVEL: «{novel['title']}»
SELECTED SCOPE: {scope} (0-based target chapter indices: {targets}{f', thread={thread_id}' if thread_id else ''})
CURRENT CHAPTERS:
{chr(10).join(ch_summary_lines)}

CURRENT ORBITING CAST: {json.dumps([{"id": s["id"], "name": s["name"], "role": s["role"], "appearances": s["appearances"]} for s in novel.get("orbitingCast", [])])}
CURRENT LIVING MOTIFS: {json.dumps([{"id": m["id"], "symbol": m["symbol"], "channel": m["channel"]} for m in novel.get("livingMotifs", [])])}
CURRENT META LAYERS: {json.dumps(novel.get("metaLayers", {}))}

USER DIRECTION:
\"\"\"{clean_prompt}\"\"\"

Return ONLY valid JSON with ANY subset of these keys that fulfill the user's request (use original, non-derivative character names and natural English capitalization):
{{
  "chapterUpdates": [
    {{
      "chapterIndex": 0,
      "targetPages": 24,
      "nudgeAppend": "concrete atmospheric/dramatic note for this chapter",
      "lens": "optional: ensemble|tragedy|paranoia|redemption|farce|heist|balanced",
      "addExpansions": [
        {{"kind": "threshold_walk|salon_setpiece|memory_spiral|embedded_artifact|mirror_tale|reverberation", "label": "Short title", "afterBeatIdx": 1, "brief": "Concrete 1-2 sentence literary brief"}}
      ]
    }}
  ],
  "addSatellites": [
    {{"name": "Fresh Original Name", "role": "specific role", "physicalTell": "concrete gesture", "speechCadence": "how they speak", "appearances": [1, 4], "boomerangPayoff": "optional payoff when they reappear"}}
  ],
  "addMotifs": [
    {{"symbol": "concrete sensory image/smell/sound", "channel": "smell|sound|touch|sight|object", "sensoryAnchor": "where/how it surfaces", "meanings": ["early meaning", "mid meaning", "climax meaning", "aftermath meaning"]}}
  ],
  "weatherUpdates": [
    {{"chapterIndex": 2, "label": "Weather label", "seasonCue": "concrete weather detail", "lightCue": "light quality", "temperature": "air feel"}}
  ],
  "metaLayerUpdates": {{
    "archivistFootnotes": true,
    "mirrorTale": true,
    "memoryArchiveDrift": true
  }},
  "pacingUpdates": {{
    "pacingProfile": "optional: ai_auto|slow_burn|dostoevsky_fever|chamber_intimacy|propulsive",
    "maxOpeningCast": 1,
    "delayAgentName": "optional character name to hold back until a later chapter",
    "delayUntilChapter": 1
  }}
}}"""
        try:
            if provider == "gemini":
                txt = call_gemini_text(
                    llm_prompt,
                    model=model or DEFAULT_GEMINI_MODEL,
                    api_key=api_key,
                    max_output_tokens=1400,
                    temperature=0.65,
                    response_mime_type="application/json",
                )
                patch = _extract_json_block(txt)
            elif provider == "anthropic":
                txt = call_anthropic_text(
                    llm_prompt,
                    model=model or "claude-sonnet-4-5",
                    api_key=api_key,
                    max_tokens=1400,
                    temperature=0.65,
                )
                patch = _extract_json_block(txt)
            elif provider == "openai":
                key = api_key or os.environ.get("OPENAI_API_KEY") or ""
                resp = https_json_request(
                    "https://api.openai.com/v1/chat/completions",
                    method="POST",
                    headers={"Authorization": f"Bearer {key}"},
                    payload={"model": model or "gpt-4.1-mini", "messages": [{"role": "user", "content": llm_prompt}], "response_format": {"type": "json_object"}, "max_tokens": 1400},
                    timeout=50,
                    track_provider="openai",
                    track_model=model or "gpt-4.1-mini",
                )
                patch = _extract_json_block(resp["choices"][0]["message"]["content"])
            else:
                from world_architect import _call_ollama_json
                patch = _call_ollama_json(llm_prompt, model or "qwen2.5-coder:7b")
        except Exception:
            patch = {}

    if not isinstance(patch, dict):
        patch = {}

    # Smart deterministic parser fallback (always guarantees concrete, faithful graph changes even in instant mode!)
    low = clean_prompt.lower()
    if not any(patch.get(k) for k in ("chapterUpdates", "addSatellites", "addMotifs", "weatherUpdates", "metaLayerUpdates", "pacingUpdates")):
        patch = {"chapterUpdates": [], "addSatellites": [], "addMotifs": [], "weatherUpdates": [], "metaLayerUpdates": {}, "pacingUpdates": {}}
        # Page count extraction e.g. "26 pages" or "30p"
        m_pages = re.search(r"\b(\d{2})\s*(?:pages?|pp|p)\b", low)
        req_pages = max(8, min(36, int(m_pages.group(1)))) if m_pages else None
        if req_pages is None and any(w in low for w in ("stretch", "longer", "deeper", "slower", "expand", "more pages")):
            req_pages = 26

        # Expansion requests
        exps_to_add: List[Dict[str, Any]] = []
        if any(w in low for w in ("walk", "approach", "threshold", "rainy street", "promenade")):
            exps_to_add.append({"kind": "threshold_walk", "label": "Atmospheric Approach", "afterBeatIdx": -1, "brief": f"Showrunner direction: {clean_prompt}"})
        if any(w in low for w in ("salon", "dinner", "table", "party", "parlor", "crowded", "set-piece", "setpiece")):
            exps_to_add.append({"kind": "salon_setpiece", "label": "Crowded Salon Set-Piece", "afterBeatIdx": 1, "brief": f"Showrunner direction: {clean_prompt}"})
        if any(w in low for w in ("memory", "proust", "flashback", "childhood", "remember", "nostalg")):
            exps_to_add.append({"kind": "memory_spiral", "label": "Involuntary Memory Spiral", "afterBeatIdx": 2, "brief": f"Showrunner direction: {clean_prompt}"})
        if any(w in low for w in ("letter", "ledger", "artifact", "document", "receipt", "diary", "folio", "archive")):
            exps_to_add.append({"kind": "embedded_artifact", "label": "Archival Artifact Excerpt", "afterBeatIdx": 2, "brief": f"Showrunner direction (include '> ' block-quoted document text): {clean_prompt}"})
        if any(w in low for w in ("mirror tale", "story within", "parable", "fable", "mise en abyme", "anecdote")):
            exps_to_add.append({"kind": "mirror_tale", "label": "Embedded Mirror Tale", "afterBeatIdx": 2, "brief": f"Showrunner direction: {clean_prompt}"})
        if any(w in low for w in ("aftermath", "linger", "reverberat", "quiet ending", "cool down")):
            exps_to_add.append({"kind": "reverberation", "label": "Quiet Aftermath", "afterBeatIdx": 4, "brief": f"Showrunner direction: {clean_prompt}"})

        # Orbiting cameo request
        if any(w in low for w in ("cameo", "pop in", "pop-in", "minor character", "boomerang", "inspector", "violinist", "notary", "clerk", "stranger", "landlady", "porter")):
            existing_names = {s["name"].lower() for s in novel.get("orbitingCast", [])} | {a["name"].lower() for a in (novel.get("macroWorld", {}).get("initialState", {}).get("agents") or [])}
            cand = next((p for p in _SATELLITE_POOL if p["name"].lower() not in existing_names), {"name": "Kasimira Novakova", "role": "observant visiting clerk", "tell": "adjusts her spectacles slowly before speaking", "cadence": "quiet, inquisitive, catches every contradiction"})
            first_t = targets[0]
            second_t = targets[-1] if len(targets) > 1 else min(ch_count - 1, first_t + 2)
            apps = sorted({first_t, second_t})
            patch["addSatellites"].append(
                {
                    "name": cand["name"],
                    "role": cand["role"],
                    "physicalTell": cand["tell"],
                    "speechCadence": cand["cadence"],
                    "appearances": apps,
                    "boomerangPayoff": f"Boomerangs back in Chapter {apps[-1] + 1} bearing a mundane detail shaped by: {clean_prompt}" if len(apps) > 1 else "",
                }
            )

        # Living motif / smell / symbolism request
        if any(w in low for w in ("smell", "scent", "motif", "symbol", "smoke", "frost", "wool", "almond", "rain", "fog", "snow", "music", "piano", "clock", "bell")):
            patch["addMotifs"].append(
                {
                    "symbol": clean_prompt[:72] if len(clean_prompt) <= 72 else f"recurring sensory motif ({clean_prompt[:52]}…)",
                    "channel": "smell" if any(w in low for w in ("smell", "scent", "smoke", "almond", "perfume")) else ("sound" if any(w in low for w in ("sound", "piano", "music", "bell", "clock")) else "sight"),
                    "sensoryAnchor": f"woven naturally through place and gesture per direction: {clean_prompt[:110]}",
                    "meanings": ["quiet early atmosphere", "growing unease and unspoken strain", "acute moral pressure", "altered resonance in the aftermath"],
                }
            )

        # Meta layers request
        if any(w in low for w in ("footnote", "archivist", "editor note", "marginalia", "nabokov", "borges")):
            patch["metaLayerUpdates"]["archivistFootnotes"] = True
        if any(w in low for w in ("mirror tale", "mise en abyme", "story within")):
            patch["metaLayerUpdates"]["mirrorTale"] = True
        if any(w in low for w in ("drift", "contradict", "ledger vs", "memory vs")):
            patch["metaLayerUpdates"]["memoryArchiveDrift"] = True

        # Pacing & Entrance Stagger request
        if any(w in low for w in ("slow", "pacing", "1 character", "one character", "alone", "drip", "iceberg", "hold back", "stagger", "don't introduce", "do not introduce", "chamber", "propulsive", "faster")):
            pu = patch.setdefault("pacingUpdates", {})
            if any(w in low for w in ("propulsive", "faster", "brisk", "thriller", "crisp")):
                pu["pacingProfile"] = "propulsive"
            elif any(w in low for w in ("chamber", "two people", "2 people", "intimate")):
                pu["pacingProfile"] = "chamber_intimacy"
            elif any(w in low for w in ("dostoev", "fever", "detonat")):
                pu["pacingProfile"] = "dostoevsky_fever"
            else:
                pu["pacingProfile"] = "slow_burn"
            if any(w in low for w in ("1 character", "one character", "alone", "solo")):
                pu["maxOpeningCast"] = 1
            # Detect named character to hold back (e.g. "don't introduce Otto until Chapter 2")
            for ent in (novel.get("pacingPlan", {}).get("entranceSchedule") or []):
                ag_nm = ent.get("agentName", "")
                first_nm = ag_nm.split()[0].lower() if ag_nm else ""
                if first_nm and len(first_nm) >= 3 and first_nm in low and any(w in low for w in ("hold", "delay", "wait", "until", "don't introduce", "later")):
                    pu["delayAgentName"] = ag_nm
                    pu["delayUntilChapter"] = min(ch_count - 1, max(1, targets[-1]))
                    break

        # Apply chapter-level updates across targets
        for t_idx in targets:
            cu: Dict[str, Any] = {"chapterIndex": t_idx, "nudgeAppend": clean_prompt}
            if req_pages is not None:
                cu["targetPages"] = req_pages
            if exps_to_add and t_idx == targets[0]:
                cu["addExpansions"] = exps_to_add
            patch["chapterUpdates"].append(cu)

    # Apply the structured patch safely to the novel!
    diff_items: List[str] = []
    valid_lenses = {"balanced", "tragedy", "farce", "heist", "paranoia", "redemption", "absurdist", "ensemble"}
    valid_exp_kinds = {k["id"] for k in EXPANSION_KINDS}

    # 1. Meta layers
    ml_up = patch.get("metaLayerUpdates") or {}
    if isinstance(ml_up, dict) and ml_up:
        cur_meta = dict(novel.get("metaLayers") or {})
        for k, v in ml_up.items():
            if k in cur_meta and cur_meta[k] != v:
                cur_meta[k] = v
                diff_items.append(f"Meta layer `{k}` → {v}")
        novel["metaLayers"] = cur_meta

    # 1b. Pacing & Entrance Stagger updates
    p_up = patch.get("pacingUpdates") or {}
    if isinstance(p_up, dict) and p_up:
        mw = novel.get("macroWorld") or {}
        agents = (mw.get("initialState") or {}).get("agents") or mw.get("agents") or []
        if p_up.get("pacingProfile"):
            new_pp = _build_pacing_plan(
                blurb=novel.get("blurb", ""),
                agents=agents,
                chapter_count=ch_count,
                pacing_profile=str(p_up["pacingProfile"]),
                waveform=str(novel.get("waveform") or "breather"),
                macro_topo=str(novel.get("macroTopology") or "symphonic"),
            )
            novel["pacingProfile"] = new_pp["requestedProfile"]
            novel["pacingPlan"] = new_pp
            diff_items.append(f"Pacing profile → {new_pp['resolvedProfile']}")
        pp = novel.setdefault("pacingPlan", {})
        if p_up.get("maxOpeningCast") is not None:
            pp["maxOpeningCast"] = max(1, min(3, int(p_up["maxOpeningCast"])))
            diff_items.append(f"Page 1 opening cast cap → max {pp['maxOpeningCast']} character(s)")
        if p_up.get("delayAgentName"):
            d_name = str(p_up["delayAgentName"]).strip().lower()
            d_ch = max(1, min(ch_count - 1, int(p_up.get("delayUntilChapter") or 1)))
            for ent in pp.get("entranceSchedule") or []:
                if d_name in str(ent.get("agentName", "")).lower():
                    ent["enterChapter"] = d_ch
                    ent["enterPassage"] = 0
                    ent["entranceNote"] = f"Held back until Chapter {chs[d_ch]['roman']} per Showrunner direction."
                    diff_items.append(f"Delayed «{ent['agentName']}» entrance until Ch. {chs[d_ch]['roman']}")
                    break

    # 2. Orbiting satellites
    for sat in (patch.get("addSatellites") or [])[:3]:
        if not isinstance(sat, dict) or not sat.get("name"):
            continue
        apps = sorted({max(0, min(ch_count - 1, int(a))) for a in (sat.get("appearances") or [targets[0]])})
        new_sat = {
            "id": f"sat_{len(novel.get('orbitingCast', [])) + 1}_{int(time.time() * 1000) % 1000}",
            "name": str(sat["name"]).strip(),
            "role": str(sat.get("role") or "visiting observer").strip(),
            "physicalTell": str(sat.get("physicalTell") or "glances quietly toward the doorway").strip(),
            "speechCadence": str(sat.get("speechCadence") or "measured, observant").strip(),
            "appearances": apps,
            "boomerangPayoff": str(sat.get("boomerangPayoff") or "").strip(),
        }
        novel.setdefault("orbitingCast", []).append(new_sat)
        app_lbl = ", ".join(f"Ch. {chs[a]['roman']}" for a in apps)
        diff_items.append(f"Added orbiting character «{new_sat['name']}» ({new_sat['role']}) in {app_lbl}")

    # 3. Living motifs
    for mot in (patch.get("addMotifs") or [])[:2]:
        if not isinstance(mot, dict) or not mot.get("symbol"):
            continue
        meanings = list(mot.get("meanings") or ["quiet resonance", "growing tension", "turning point", "lingering echo"])
        arc = [
            {"chapterIndex": i, "meaning": meanings[min(len(meanings) - 1, int(round(i * (len(meanings) - 1) / max(1, ch_count - 1))))]}
            for i in range(ch_count)
        ]
        new_mot = {
            "id": f"motif_{len(novel.get('livingMotifs', [])) + 1}_{int(time.time() * 1000) % 1000}",
            "symbol": str(mot["symbol"]).strip(),
            "channel": str(mot.get("channel") or "sight").strip().lower(),
            "sensoryAnchor": str(mot.get("sensoryAnchor") or "surfaces through quiet physical detail").strip(),
            "meaningArc": arc,
        }
        novel.setdefault("livingMotifs", []).insert(0, new_mot)
        diff_items.append(f"Added living motif «{new_mot['symbol']}» ({new_mot['channel']})")

    # 4. Weather updates
    atlas = novel.setdefault("sensoryAtlas", {"locations": [], "weatherArc": []})
    w_arc = atlas.setdefault("weatherArc", [])
    for wu in (patch.get("weatherUpdates") or []):
        if not isinstance(wu, dict):
            continue
        ci = max(0, min(ch_count - 1, int(wu.get("chapterIndex", targets[0]))))
        while len(w_arc) <= ci:
            w_arc.append({"chapterIndex": len(w_arc), "label": "Overcast", "seasonCue": "", "lightCue": "", "temperature": ""})
        w_arc[ci].update({k: v for k, v in wu.items() if k in ("label", "seasonCue", "lightCue", "temperature") and v})
        diff_items.append(f"Updated Ch. {chs[ci]['roman']} weather → {w_arc[ci].get('label', '')}")

    # 5. Chapter updates (guarding locked & already-woven chapters!)
    rng = random.Random(int(novel.get("seed") or 42) + int(time.time()) % 997)
    for cu in (patch.get("chapterUpdates") or []):
        if not isinstance(cu, dict):
            continue
        ci = max(0, min(ch_count - 1, int(cu.get("chapterIndex", targets[0]))))
        ch = chs[ci]
        is_woven = bool(ch.get("wovenStory") and ch["wovenStory"].get("chapters"))
        if ch.get("locked"):
            diff_items.append(f"Ch. {ch['roman']} is locked — kept untouched")
            continue

        changed_this = False
        if cu.get("targetPages") is not None:
            new_tp = max(8, min(36, int(cu["targetPages"])))
            if new_tp != int(ch.get("targetPages") or 20):
                old_tp = int(ch.get("targetPages") or 20)
                ch["targetPages"] = new_tp
                diff_items.append(f"Ch. {ch['roman']} budget {old_tp}p → {new_tp}p")
                changed_this = True
                # Auto-fill extra expansions if stretching significantly without explicit addExpansions
                if new_tp > old_tp + 3 and not cu.get("addExpansions") and len(ch.get("expansionPassages") or []) < 4:
                    ch["expansionPassages"] = _plan_chapter_expansions(
                        ch_idx=ci,
                        chapter_count=ch_count,
                        target_pages=new_tp,
                        medium=ch.get("medium", "short_story"),
                        beats_count=len((ch.get("plot") or {}).get("beats") or []) or 5,
                        orbiting_cast=novel.get("orbitingCast") or [],
                        living_motifs=novel.get("livingMotifs") or [],
                        sensory_atlas=novel.get("sensoryAtlas") or {},
                        meta_layers=novel.get("metaLayers") or {},
                        rng=rng,
                    )

        if cu.get("nudgeAppend"):
            note = str(cu["nudgeAppend"]).strip()
            prev = (ch.get("nudgeBlurb") or "").strip()
            if note and note not in prev:
                ch["nudgeBlurb"] = (prev + ("\n" if prev else "") + f"[Graph] {note}").strip()
                diff_items.append(f"Ch. {ch['roman']} Showrunner note updated")
                changed_this = True

        for ae in (cu.get("addExpansions") or [])[:3]:
            if not isinstance(ae, dict):
                continue
            ek = str(ae.get("kind") or "salon_setpiece").strip().lower()
            if ek not in valid_exp_kinds:
                ek = "salon_setpiece"
            kmeta = next((k for k in EXPANSION_KINDS if k["id"] == ek), EXPANSION_KINDS[1])
            exp_obj = {
                "id": f"exp_ch{ci + 1}_{ek}_{int(time.time() * 1000) % 100000}_{len(ch.get('expansionPassages') or [])}",
                "kind": ek,
                "label": str(ae.get("label") or kmeta["name"]).strip(),
                "afterBeatIdx": int(ae.get("afterBeatIdx") if ae.get("afterBeatIdx") is not None else 1),
                "targetWords": max(450, min(1050, int(ae.get("targetWords") or 700))),
                "brief": str(ae.get("brief") or kmeta["desc"]).strip(),
                "motifId": (novel.get("livingMotifs") or [{}])[0].get("id", ""),
                "cameoIds": [s["id"] for s in (novel.get("orbitingCast") or []) if ci in (s.get("appearances") or [])][:2],
            }
            ch.setdefault("expansionPassages", []).append(exp_obj)
            diff_items.append(f"Ch. {ch['roman']} + {kmeta['short']} «{exp_obj['label']}»")
            changed_this = True

        # Optional Lean lens change (ONLY on unwoven unlocked chapters so existing prose stays intact!)
        new_lens = str(cu.get("lens") or "").strip().lower()
        if new_lens in valid_lenses and new_lens != ch.get("lens") and not is_woven:
            ch["lens"] = new_lens
            try:
                target_wid = ch.get("chapterWorldId") or novel["macroWorld"]["id"]
                solved = solve_world(
                    world_id=target_wid,
                    depth=int(ch.get("depth", 5)),
                    beam=18,
                    top_k=3,
                    allow_supplements=True,
                    seed=random.randint(101, 999999),
                    chaos=max(40, int(ch.get("chaos", 50))),
                    lens=new_lens,
                    waveform=ch.get("waveform", novel.get("waveform", "breather")),
                )
                if solved.get("plots"):
                    ch["plot"] = solved["plots"][0]
                    diff_items.append(f"Ch. {ch['roman']} re-verified in Lean 4 under `{new_lens}` lens")
            except Exception:
                pass
            changed_this = True

        if changed_this and not is_woven:
            ch["blueprint"] = None

    # Invalidate blueprints on unwoven chapters if global sensory/motif/meta/pacing layers changed
    if any(patch.get(k) for k in ("addSatellites", "addMotifs", "weatherUpdates", "metaLayerUpdates", "pacingUpdates")):
        for ch in chs:
            if not ch.get("locked") and not (ch.get("wovenStory") and ch["wovenStory"].get("chapters")):
                ch["blueprint"] = None

    if not diff_items:
        diff_items.append("Applied Showrunner direction across target chapters.")

    save_novel(novel)
    return {
        "ok": True,
        "novel": novel,
        "graphDiff": diff_items,
        "summary": " · ".join(diff_items[:5]),
    }


def _replace_whole_word_in_obj(obj: Any, old_name: str, new_name: str, skip_keys: Optional[set] = None) -> Any:
    """Recursively replaces `old_name` (and its distinct first/last name if exact full name matched) with `new_name`."""
    if not old_name or old_name == new_name:
        return obj
    pat = re.compile(rf"(?<!\w){re.escape(old_name)}(?!\w)")
    sk = skip_keys or set()

    def _walk(val: Any) -> Any:
        if isinstance(val, str):
            return pat.sub(new_name, val)
        if isinstance(val, list):
            return [_walk(v) for v in val]
        if isinstance(val, dict):
            return {k: (v if k in sk else _walk(v)) for k, v in val.items()}
        return val

    return _walk(obj)


def rename_novel_entity(
    novel_id: str,
    kind: str,
    target_id: str,
    new_name: str = "",
    *,
    replace_in_prose: bool = True,
    speech_cadence: Optional[str] = None,
    physical_tell: Optional[str] = None,
    sentence_length: Optional[str] = None,
    formality: Optional[str] = None,
    deflection_habit: Optional[str] = None,
) -> Dict[str, Any]:
    """Renames any Core Character, Orbiting Satellite, Location, or Conserved Item across the entire novel
    (world, Lean state labels, threads, entrance schedule, motifs, and optionally woven prose) and updates
    optional Dialogue Voice Fingerprint fields (#1 & #3E)."""
    novel = get_novel(novel_id)
    if not novel:
        raise ValueError(f"Novel '{novel_id}' not found.")
    clean_new = (new_name or "").strip()
    old_name = ""
    mw = novel.get("macroWorld") or {}
    init_st = mw.get("initialState") or {}

    if kind == "agent":
        for ag in init_st.get("agents") or []:
            if ag.get("id") == target_id:
                old_name = ag.get("name", "")
                if clean_new:
                    ag["name"] = clean_new
        for ag in mw.get("agents") or []:
            if ag.get("id") == target_id:
                old_name = old_name or ag.get("name", "")
                if clean_new:
                    ag["name"] = clean_new
        voices = mw.setdefault("characterVoices", {})
        cv = dict(voices.get(target_id) or {"name": clean_new or old_name})
        if clean_new:
            cv["name"] = clean_new
        if speech_cadence is not None:
            cv["speechCadence"] = speech_cadence.strip()
        if physical_tell is not None:
            cv["physicalTell"] = physical_tell.strip()
        if sentence_length is not None:
            cv["sentenceLength"] = sentence_length.strip()
        if formality is not None:
            cv["formality"] = formality.strip()
        if deflection_habit is not None:
            cv["deflectionHabit"] = deflection_habit.strip()
        voices[target_id] = cv
    elif kind == "satellite":
        for sat in novel.get("orbitingCast") or []:
            if sat.get("id") == target_id:
                old_name = sat.get("name", "")
                if clean_new:
                    sat["name"] = clean_new
                if speech_cadence is not None:
                    sat["speechCadence"] = speech_cadence.strip()
                if physical_tell is not None:
                    sat["physicalTell"] = physical_tell.strip()
    elif kind == "location":
        for loc in (init_st.get("env") or {}).get("locations") or []:
            if loc.get("id") == target_id:
                old_name = loc.get("name", "")
                if clean_new:
                    loc["name"] = clean_new
        for loc in mw.get("locations") or []:
            if loc.get("id") == target_id:
                old_name = old_name or loc.get("name", "")
                if clean_new:
                    loc["name"] = clean_new
        for loc in (novel.get("sensoryAtlas") or {}).get("locations") or []:
            if loc.get("id") == target_id:
                old_name = old_name or loc.get("name", "")
                if clean_new:
                    loc["name"] = clean_new
    elif kind == "item":
        for it in (init_st.get("env") or {}).get("items") or []:
            if it.get("id") == target_id:
                old_name = it.get("name", "")
                if clean_new:
                    it["name"] = clean_new
        for it in mw.get("items") or []:
            if it.get("id") == target_id:
                old_name = old_name or it.get("name", "")
                if clean_new:
                    it["name"] = clean_new
    else:
        raise ValueError(f"Unsupported entity kind: {kind}")

    if clean_new and old_name and clean_new != old_name:
        _push_graph_snapshot(novel, f"Rename {old_name} → {clean_new}")
        skip = set() if replace_in_prose else {"wovenStory"}
        for key in ("plotThreads", "sensoryAtlas", "livingMotifs", "orbitingCast", "echoLedger", "rhymePlan", "pacingPlan", "metaLayers", "retroSeeds", "chapters", "macroSpine"):
            if key in novel and novel[key] is not None:
                novel[key] = _replace_whole_word_in_obj(novel[key], old_name, clean_new, skip_keys=skip)
        # Also handle first-name references safely if full two-word person name changed
        old_parts = old_name.split()
        new_parts = clean_new.split()
        if kind in ("agent", "satellite") and len(old_parts) >= 2 and len(new_parts) >= 2:
            old_first = old_parts[0]
            new_first = new_parts[0]
            if len(old_first) >= 4 and old_first not in ("Lord", "Lady", "Father", "Sister", "Doctor", "Count"):
                for key in ("plotThreads", "pacingPlan", "chapters"):
                    if key in novel and novel[key] is not None:
                        novel[key] = _replace_whole_word_in_obj(novel[key], old_first, new_first, skip_keys=skip)

    # Invalidate unwoven blueprints so updated names & dialogue fingerprints take effect immediately!
    for ch in novel.get("chapters", []):
        if not (ch.get("wovenStory") and ch["wovenStory"].get("chapters")):
            ch["blueprint"] = None

    save_novel(novel)
    return {"ok": True, "novel": novel, "oldName": old_name, "newName": clean_new or old_name}


def reroll_entity_name(novel_id: str, kind: str = "agent", era_hint: str = "") -> Dict[str, Any]:
    """Generates 4 fresh, era/region-appropriate, non-cliché candidate names unused in the novel."""
    novel = get_novel(novel_id)
    if not novel:
        raise ValueError(f"Novel '{novel_id}' not found.")
    blurb_low = (novel.get("blurb", "") + " " + era_hint).lower()
    if any(k in blurb_low for k in ("lisbon", "portug", "valpara", "chile", "spain", "madrid", "buenos", "sintra", "tagus")):
        pool = list(_REROLL_NAME_POOLS["iberian"]) + list(_REROLL_NAME_POOLS["general"])
    elif any(k in blurb_low for k in ("vienna", "prague", "altenbrunn", "poland", "russia", "germany", "austria", "baltic", "189", "190")):
        pool = list(_REROLL_NAME_POOLS["european"]) + list(_REROLL_NAME_POOLS["general"])
    else:
        pool = list(_REROLL_NAME_POOLS["general"]) + list(_REROLL_NAME_POOLS["european"]) + list(_REROLL_NAME_POOLS["iberian"])

    used = set()
    for a in (novel.get("macroWorld", {}).get("initialState", {}).get("agents") or []):
        used.add(str(a.get("name", "")).lower())
    for s in (novel.get("orbitingCast") or []):
        used.add(str(s.get("name", "")).lower())

    avail = [n for n in pool if n.lower() not in used]
    rng = random.Random(int(time.time() * 1000) % 999983)
    rng.shuffle(avail)
    return {"ok": True, "candidates": avail[:4]}


def set_novel_voice(novel_id: str, style_id: str, apply_to_all_chapters: bool = True) -> Dict[str, Any]:
    """Locks a chosen Voice (built-in or prompted/sampled custom Voice DNA) onto the novel."""
    novel = get_novel(novel_id)
    if not novel:
        raise ValueError(f"Novel '{novel_id}' not found.")
    profile = resolve_style_profile(style_id)
    resolved_id = profile.get("id", style_id)
    novel["styleId"] = resolved_id
    novel["unifiedVoice"] = True
    if apply_to_all_chapters:
        for ch in novel.get("chapters", []):
            if ch.get("medium", "short_story") != "screenplay" and not ch.get("locked"):
                ch["styleId"] = resolved_id
                if not (ch.get("wovenStory") and ch["wovenStory"].get("chapters")):
                    ch["blueprint"] = None
    save_novel(novel)
    return {"ok": True, "novel": novel, "voiceName": profile.get("name", resolved_id)}


_STOPWORDS = {
    "the", "and", "that", "with", "from", "this", "into", "their", "there", "were", "have", "been",
    "would", "could", "about", "which", "when", "what", "they", "them", "then", "than", "just",
    "like", "only", "over", "back", "down", "upon", "through", "before", "after", "again", "where",
    "while", "still", "never", "even", "much", "more", "some", "such", "very", "your", "hers", "his",
    "she", "her", "him", "its", "not", "but", "for", "was", "are", "had", "has", "all", "one", "two",
    "out", "off", "who", "did", "does", "you", "our", "said", "asked", "replied",
}


def audit_novel_manuscript(
    novel_id: str,
    provider: str = "instant",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """#3A Whole-Novel Repetition & Continuity Radar + #3E Character Dialogue Separation ('The Blindfold Test').
    Deterministic zero-token scan across every woven chapter with pinpoint paragraph coordinates for 1-click Surgical Polish!"""
    novel = get_novel(novel_id)
    if not novel:
        raise ValueError(f"Novel '{novel_id}' not found.")

    chs = novel.get("chapters") or []
    agents = (novel.get("macroWorld", {}).get("initialState", {}).get("agents") or [])
    agent_names = [a["name"] for a in agents if a.get("name")]

    # Collect all woven paragraphs with coordinates
    all_paras: List[Dict[str, Any]] = []
    for c_idx, ch in enumerate(chs):
        ws = ch.get("wovenStory")
        if not ws or not ws.get("chapters"):
            continue
        for s_idx, seg in enumerate(ws["chapters"]):
            for p_idx, text in enumerate(seg.get("paragraphs") or []):
                clean = str(text or "").strip()
                if clean:
                    all_paras.append(
                        {
                            "chapterIndex": c_idx,
                            "chapterRoman": ch.get("roman", str(c_idx + 1)),
                            "segmentIndex": s_idx,
                            "paragraphIndex": p_idx,
                            "text": clean,
                        }
                    )

    total_words = sum(len(p["text"].split()) for p in all_paras)

    # 1. Overused Physical Tics & Repeated 3-4 Word Phrases (#3A)
    ngram_locs: Dict[str, List[Dict[str, Any]]] = {}
    for p in all_paras:
        toks = re.findall(r"[a-z']+", p["text"].lower())
        seen_in_para = set()
        for n_len in (3, 4):
            for i in range(0, max(0, len(toks) - n_len + 1)):
                gram = toks[i : i + n_len]
                # Require at least 2 meaningful non-stopword tokens so we catch real tics, not "at the door"
                content_w = [w for w in gram if len(w) >= 4 and w not in _STOPWORDS]
                if len(content_w) < 2:
                    continue
                phrase = " ".join(gram)
                if phrase not in seen_in_para:
                    seen_in_para.add(phrase)
                    ngram_locs.setdefault(phrase, []).append(p)

    # Filter out substrings of longer repeated phrases and keep top repeated tics (count >= 3, or >= 2 for small drafts)
    min_rep = 3 if len(all_paras) >= 12 else 2
    raw_tics = sorted(
        [(ph, locs) for ph, locs in ngram_locs.items() if len(locs) >= min_rep],
        key=lambda x: (-len(x[1]), -len(x[0])),
    )
    repeated_tics: List[Dict[str, Any]] = []
    kept_phrases: List[str] = []
    for ph, locs in raw_tics:
        if any(ph in kp or kp in ph for kp in kept_phrases):
            continue
        kept_phrases.append(ph)
        first_loc = locs[-1]  # Suggest polishing a later repetition first!
        repeated_tics.append(
            {
                "phrase": ph,
                "count": len(locs),
                "chapters": sorted({l["chapterRoman"] for l in locs}),
                "sampleLocation": {
                    "chapterIndex": first_loc["chapterIndex"],
                    "chapterRoman": first_loc["chapterRoman"],
                    "segmentIndex": first_loc["segmentIndex"],
                    "paragraphIndex": first_loc["paragraphIndex"],
                    "excerpt": first_loc["text"][:220],
                },
                "suggestion": f"Phrase «{ph}» repeats {len(locs)}× across Ch. {', '.join(sorted({l['chapterRoman'] for l in locs}))}. Vary this physical gesture or sensory cue.",
            }
        )
        if len(repeated_tics) >= 8:
            break

    # 2. AI Slop / Cliché Radar
    slop_flags: List[Dict[str, Any]] = []
    for p in all_paras:
        low = p["text"].lower()
        for cl in SLOP_CLICHES:
            if cl in low:
                slop_flags.append(
                    {
                        "cliche": cl,
                        "chapterIndex": p["chapterIndex"],
                        "chapterRoman": p["chapterRoman"],
                        "segmentIndex": p["segmentIndex"],
                        "paragraphIndex": p["paragraphIndex"],
                        "excerpt": p["text"][:220],
                        "suggestion": f"Replace AI cliché «{cl}» with a concrete, era-authentic physical detail.",
                    }
                )
                break
        if len(slop_flags) >= 8:
            break

    # 3. Unintended Exposition Recap Detector (Ch. II+ echoing Ch. I setup vocabulary heavily)
    recap_flags: List[Dict[str, Any]] = []
    ch1_words = set()
    for p in all_paras:
        if p["chapterIndex"] == 0:
            ch1_words.update(w for w in re.findall(r"[a-z]{5,}", p["text"].lower()) if w not in _STOPWORDS)
    if ch1_words:
        for p in all_paras:
            if p["chapterIndex"] >= 1 and p["segmentIndex"] == 0 and p["paragraphIndex"] <= 1:
                p_words = {w for w in re.findall(r"[a-z]{5,}", p["text"].lower()) if w not in _STOPWORDS}
                if len(p_words) >= 12:
                    overlap = len(p_words & ch1_words) / float(len(p_words))
                    if overlap >= 0.62:
                        recap_flags.append(
                            {
                                "chapterIndex": p["chapterIndex"],
                                "chapterRoman": p["chapterRoman"],
                                "segmentIndex": p["segmentIndex"],
                                "paragraphIndex": p["paragraphIndex"],
                                "overlapPct": round(overlap * 100),
                                "excerpt": p["text"][:220],
                                "suggestion": f"Ch. {p['chapterRoman']} opening shares {round(overlap * 100)}% vocabulary with Ch. I — check for unnecessary premise recap and drop straight into the new moment.",
                            }
                        )

    # 4. Echo Ledger Coverage Check
    echo_checks: List[Dict[str, Any]] = []
    for entry in novel.get("echoLedger") or []:
        if entry.get("kind") != "linear_object":
            continue
        nm = str(entry.get("name", "")).strip()
        key_word = max(re.findall(r"[a-zA-Z]{4,}", nm), key=len, default=nm).lower()
        pay_ch = int(entry.get("payoffChapter", len(chs) - 1))
        hits_chs = sorted({p["chapterRoman"] for p in all_paras if key_word and key_word in p["text"].lower()})
        pay_woven = any(p["chapterIndex"] == pay_ch for p in all_paras)
        status = "confirmed" if (pay_woven and chs[pay_ch]["roman"] in hits_chs) else ("missing_payoff" if pay_woven else "pending")
        echo_checks.append(
            {
                "name": nm,
                "plantedChapter": int(entry.get("plantedChapter", 0)) + 1,
                "payoffChapter": pay_ch + 1,
                "seenInChapters": hits_chs,
                "status": status,
            }
        )

    # 5. #3E Character Dialogue Separation ('The Blindfold Test')
    lines_by_speaker: Dict[str, List[str]] = {nm: [] for nm in agent_names}
    unattributed_lines: List[str] = []
    quote_re = re.compile(r'[“"]([^“”"]{6,260})[”"]')
    for p in all_paras:
        quotes = quote_re.findall(p["text"])
        if not quotes:
            continue
        # Attribute to the first mentioned core character in this paragraph (fallback: first name match)
        matched_speaker = None
        for nm in agent_names:
            first = nm.split()[0]
            if nm in p["text"] or (len(first) >= 4 and re.search(rf"\b{re.escape(first)}\b", p["text"])):
                matched_speaker = nm
                break
        for q in quotes:
            if matched_speaker:
                lines_by_speaker[matched_speaker].append(q.strip())
            else:
                unattributed_lines.append(q.strip())

    speaker_profiles: List[Dict[str, Any]] = []
    for nm, qlines in lines_by_speaker.items():
        if not qlines:
            continue
        lens = [len(re.findall(r"[A-Za-z0-9']+", q)) for q in qlines]
        avg_w = round(sum(lens) / len(lens), 1)
        q_pct = round(100.0 * sum(1 for q in qlines if "?" in q) / len(qlines), 1)
        contr_pct = round(100.0 * sum(1 for q in qlines if re.search(r"\b\w+'(?:t|re|ve|ll|d|m|s)\b", q)) / len(qlines), 1)
        speaker_profiles.append(
            {
                "name": nm,
                "lineCount": len(qlines),
                "avgWordsPerLine": avg_w,
                "questionPct": q_pct,
                "contractionPct": contr_pct,
                "blindfoldSamples": qlines[:3],
            }
        )

    # Compute Dialogue Separation Score (0–10) & detect converging speaker pairs
    convergence_warnings: List[str] = []
    if len(speaker_profiles) >= 2:
        diffs = []
        for i in range(len(speaker_profiles)):
            for j in range(i + 1, len(speaker_profiles)):
                a, b = speaker_profiles[i], speaker_profiles[j]
                w_diff = abs(a["avgWordsPerLine"] - b["avgWordsPerLine"])
                q_diff = abs(a["questionPct"] - b["questionPct"])
                c_diff = abs(a["contractionPct"] - b["contractionPct"])
                pair_sep = min(10.0, w_diff * 0.7 + q_diff * 0.06 + c_diff * 0.05)
                diffs.append(pair_sep)
                if w_diff < 2.2 and q_diff < 15.0 and a["lineCount"] >= 2 and b["lineCount"] >= 2:
                    convergence_warnings.append(
                        f"{a['name']} ({a['avgWordsPerLine']} w/line) and {b['name']} ({b['avgWordsPerLine']} w/line) are converging in spoken cadence — sharpen one character's Dialogue Fingerprint in Cast & Names."
                    )
        sep_score = round(min(10.0, max(4.5, 5.0 + (sum(diffs) / len(diffs)) * 0.55)), 1)
    else:
        sep_score = 8.0 if speaker_profiles else 0.0

    # Overall manuscript health score
    penalty = len(repeated_tics) * 0.35 + len(slop_flags) * 0.6 + len(recap_flags) * 0.5 + len(convergence_warnings) * 0.4
    health_score = round(max(4.0, min(9.8, 9.5 - penalty)), 1) if all_paras else 0.0

    report = {
        "scannedAt": int(time.time()),
        "paragraphsScanned": len(all_paras),
        "wordsScanned": total_words,
        "healthScore": health_score,
        "repeatedTics": repeated_tics,
        "slopFlags": slop_flags,
        "recapFlags": recap_flags,
        "echoChecks": echo_checks,
        "blindfoldTest": {
            "separationScore": sep_score,
            "speakers": speaker_profiles,
            "unattributedLineCount": len(unattributed_lines),
            "convergenceWarnings": convergence_warnings,
        },
    }
    novel["lastAudit"] = report
    save_novel(novel)
    return {"ok": True, "novel": novel, "audit": report}


def polish_novel_flag(
    novel_id: str,
    chapter_index: int,
    segment_index: int,
    paragraph_index: int,
    issue_desc: str,
    *,
    provider: str = "instant",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Surgically polishes ONE flagged paragraph inside a woven novel chapter (eliminating a repeated tic,
    cliché, or recap loop) while keeping surrounding prose and Lean facts 100% intact."""
    novel = get_novel(novel_id)
    if not novel:
        raise ValueError(f"Novel '{novel_id}' not found.")
    chs = novel.get("chapters") or []
    if chapter_index < 0 or chapter_index >= len(chs):
        raise ValueError("Invalid chapterIndex")
    ch = chs[chapter_index]
    ws = ch.get("wovenStory")
    if not ws or segment_index < 0 or segment_index >= len(ws.get("chapters") or []):
        raise ValueError("Target passage is not woven yet.")
    seg = ws["chapters"][segment_index]
    paras = list(seg.get("paragraphs") or [])
    if paragraph_index < 0 or paragraph_index >= len(paras):
        raise ValueError("Invalid paragraphIndex")

    original = paras[paragraph_index]
    prev_ctx = paras[paragraph_index - 1] if paragraph_index > 0 else ""
    next_ctx = paras[paragraph_index + 1] if paragraph_index + 1 < len(paras) else ""
    profile = resolve_style_profile(ch.get("styleId") or novel.get("styleId"))
    rewritten = ""

    if provider != "instant":
        prompt = f"""You are a surgical literary line editor polishing ONE flagged paragraph inside a novel without disturbing plot continuity or voice.

VOICE: {profile.get('name', '')} — {profile.get('voice_guidance', '')}
ISSUE TO FIX: {issue_desc}

PRECEDING PARAGRAPH (for seamless flow — DO NOT rewrite this):
\"\"\"{prev_ctx[-500:]}\"\"\"

TARGET PARAGRAPH TO POLISH:
\"\"\"{original}\"\"\"

FOLLOWING PARAGRAPH (for seamless flow — DO NOT rewrite this):
\"\"\"{next_ctx[:500]}\"\"\"

OUTPUT RULES:
- Return ONLY the polished replacement paragraph (no quotes, no commentary, no markdown).
- Keep all Lean facts, props, character locations, and dialogue logic intact.
- Replace any repeated tic, cliché, or redundant recap with fresh, concrete, era-authentic sensory detail."""
        try:
            if provider == "gemini":
                rewritten = call_gemini_text(prompt, model=model or DEFAULT_GEMINI_MODEL, api_key=api_key, max_tokens=500, temperature=0.68).strip()
            elif provider == "anthropic":
                rewritten = call_anthropic_text(prompt, model=model or "claude-sonnet-4-20250514", api_key=api_key, max_tokens=500, system="Return only the polished paragraph.").strip()
            elif provider == "openai":
                key = api_key or os.environ.get("OPENAI_API_KEY") or ""
                resp = https_json_request(
                    "https://api.openai.com/v1/chat/completions",
                    method="POST",
                    headers={"Authorization": f"Bearer {key}"},
                    payload={"model": model or "gpt-4.1-mini", "messages": [{"role": "user", "content": prompt}], "max_tokens": 500, "temperature": 0.68},
                    timeout=45,
                    track_provider="openai",
                    track_model=model or "gpt-4.1-mini",
                )
                rewritten = resp["choices"][0]["message"]["content"].strip()
            else:
                from story_weaver import _call_ollama
                rewritten = _call_ollama(prompt, model or "qwen2.5-coder:7b", max_tokens=500).strip()
        except Exception:
            rewritten = ""

    if not rewritten:
        # Clean deterministic local polish for instant mode / offline fallback
        rewritten = original
        for cl in SLOP_CLICHES:
            rewritten = re.sub(re.escape(cl), "quiet detail", rewritten, flags=re.IGNORECASE)
        if rewritten == original:
            rewritten = original.rstrip() + " The room seemed briefly stiller for it."

    paras[paragraph_index] = rewritten
    seg["paragraphs"] = paras
    seg.setdefault("audit", {})["wordCount"] = len(" ".join(paras).split())
    total_w = sum(len(" ".join(s.get("paragraphs") or []).split()) for s in ws["chapters"] if s)
    wpp = 190.0 if ch.get("medium") == "screenplay" else 275.0
    ws["wordCount"] = total_w
    ws["bookPages"] = round(total_w / wpp, 1)
    save_novel(novel)
    return {"ok": True, "novel": novel, "original": original, "rewritten": rewritten}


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
