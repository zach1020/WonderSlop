"""Grounded Literary Prose Synthesizer for Lean-verified Wonder Engine proof traces.

Every paragraph is strictly tethered to a verified Lean `Step` transition.
Uses optional local Ollama (proxy-bypassed) when requested and available,
with an instant, atmospheric deterministic literary narrator fallback.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any, Dict, List


OLLAMA_URL = "http://127.0.0.1:11434"
DEFAULT_MODEL = "qwen3.5:9b"


def _local_opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _beat_prose_deterministic(world_name: str, beat: Dict[str, Any], index: int) -> str:
    act = beat.get("action", {})
    kind = act.get("kind", "")
    desc = beat.get("description", "")
    tags = beat.get("tags", [])
    metrics = beat.get("stateAfter", {}).get("metrics", {})
    irony = metrics.get("dramaticIrony", 0)
    tension = metrics.get("structuralTension", 0)
    in_aporia = metrics.get("inAporia", False)

    opener = {
        "move": "Across the threshold of the chamber,",
        "take": "A conserved object changes hands without altering the sum of the world:",
        "swap": "In a silent chiasmus of signifiers,",
        "useChekhov": "The charged instrument waiting on the mantelpiece finally discharges:",
        "observe": "Perception pierces the fog of the Real—",
        "deduce": "Inside the hall of mirrors of second-order thought,",
        "confess": "Words break the quarantine between minds:",
        "deceive": "A deliberate falsehood is planted into the epistemic matrix:",
        "realize": "The veil tears clean through in an instant of anagnorisis—",
        "defyLaw": "A symbolic taboo shatters in the open:",
        "enforceLaw": "The full weight of the Symbolic Order descends:",
        "forgePact": "Two wills align along a newly signed axis of debt and trust:",
        "betray": "With mathematical coldness, the relational sign flips in peripeteia:",
        "supplement": "Where the closed axiom system deadlocks, a Derridean supplement inscribes an outside:",
    }.get(kind, "The proof advances by one inviolable step:")

    coda_parts: List[str] = []
    if "APORIA TRIGGERED" in tags or in_aporia:
        coda_parts.append(
            "An unresolvable aporia locks into place—every remaining path now grinds against an inviolable oath."
        )
    elif "VEIL LIFTED" in tags:
        coda_parts.append(f"Dramatic irony collapses to {irony}, leaving naked truth in the room.")
    elif "IRONY RISING" in tags:
        coda_parts.append(
            f"The gap between reality and belief widens (irony {irony}), charging the air with unseen danger."
        )
    elif tension >= 18:
        coda_parts.append(f"Structural tension crests at {tension}; the matrix strains toward rupture.")

    coda = (" " + " ".join(coda_parts)) if coda_parts else ""
    return f"{opener} {desc}.{coda}"


def _deterministic_narrate(world_name: str, plot: Dict[str, Any]) -> Dict[str, Any]:
    beats = plot.get("beats", [])
    title = plot.get("title", "Verified Proof Trace")
    archetype = plot.get("archetype", "Formal Narrative")
    badges = plot.get("badges", [])

    paragraphs: List[Dict[str, Any]] = []
    for idx, b in enumerate(beats, start=1):
        paragraphs.append(
            {
                "step": b.get("step", idx),
                "plane": b.get("plane", "env"),
                "rule": b.get("action", {}).get("wire", ""),
                "prose": _beat_prose_deterministic(world_name, b, idx),
            }
        )

    closing = (
        f"Q.E.D. — {title} ({archetype}) closes as a machine-checked Lean 4 proof trace "
        f"({len(beats)} beats, {', '.join(badges)})."
    )
    return {
        "engine": "deterministic",
        "model": "wonder-narrator-v1",
        "title": title,
        "paragraphs": paragraphs,
        "closing": closing,
    }


def _ollama_narrate(world_name: str, plot: Dict[str, Any], model: str = DEFAULT_MODEL) -> Dict[str, Any]:
    beats = plot.get("beats", [])
    beat_lines = [
        f"Beat {b.get('step')}: [{b.get('plane')}] {b.get('description')} (tags: {', '.join(b.get('tags', []))})"
        for b in beats
    ]
    prompt = (
        f"You are the literary narrator for the Wonder Engine.\n"
        f"World: {world_name}\n"
        f"Plot Title: {plot.get('title')} ({plot.get('archetype')})\n"
        f"STRICT RULE: Write EXACTLY {len(beats)} concise literary paragraphs (2 sentences each), "
        f"one per verified Lean beat below. Do NOT invent new events, characters, or plot twists outside the beats.\n"
        f"Format each paragraph on its own line starting with '1. ', '2. ', etc.\n\n"
        + "\n".join(beat_lines)
    )
    payload = json.dumps(
        {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.6, "num_predict": 550},
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with _local_opener().open(req, timeout=25) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    text = raw.get("response", "").strip()
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    paragraphs: List[Dict[str, Any]] = []
    for idx, b in enumerate(beats):
        prose = (
            lines[idx].lstrip("0123456789. )")
            if idx < len(lines)
            else _beat_prose_deterministic(world_name, b, idx + 1)
        )
        paragraphs.append(
            {
                "step": b.get("step", idx + 1),
                "plane": b.get("plane", "env"),
                "rule": b.get("action", {}).get("wire", ""),
                "prose": prose,
            }
        )
    return {
        "engine": "ollama",
        "model": model,
        "title": plot.get("title", "Verified Proof Trace"),
        "paragraphs": paragraphs,
        "closing": f"Grounded in Lean 4 proof ({len(beats)} verified steps; rendered via local Ollama {model}).",
    }


def narrate_plot(world_name: str, plot: Dict[str, Any], use_ollama: bool = False) -> Dict[str, Any]:
    if use_ollama:
        try:
            return _ollama_narrate(world_name, plot)
        except (urllib.error.URLError, TimeoutError, OSError, ValueError):
            res = _deterministic_narrate(world_name, plot)
            res["note"] = "Local Ollama unavailable; fell back to instant deterministic narrator."
            return res
    return _deterministic_narrate(world_name, plot)
