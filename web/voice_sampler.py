"""Voice Sampler / Style DNA Cloner for WonderSlop (zero external dependencies).

Analyzes 1-3 pages of an author's own prose (or public-domain text) into a reusable
Style DNA Card combining exact stylometric measurements + LLM stylistic fingerprinting.
Saved to `voices/<id>.json` and injected into StoryWeaver prompts & Red-Team rubrics.
"""

from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from ai_providers import call_anthropic_text, https_json_request

ROOT_DIR = Path(__file__).resolve().parent.parent
VOICES_DIR = ROOT_DIR / "voices"
OLLAMA_URL = "http://127.0.0.1:11434"


def _slugify(text: str) -> str:
    clean = re.sub(r"[^a-z0-9]+", "_", (text or "").lower()).strip("_")
    return (clean[:36].rstrip("_") or f"voice_{int(time.time())}")


def compute_stylometrics(sample_text: str) -> Dict[str, Any]:
    """Deterministic zero-token stylometric fingerprint of a prose sample."""
    text = sample_text.strip()
    words = re.findall(r"[A-Za-z0-9']+", text)
    word_count = max(1, len(words))
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 1]
    sent_count = max(1, len(sentences))
    sent_lengths = [len(re.findall(r"[A-Za-z0-9']+", s)) for s in sentences] or [15]

    avg_sent = round(sum(sent_lengths) / len(sent_lengths), 1)
    short_ratio = round(sum(1 for n in sent_lengths if n <= 10) / len(sent_lengths), 2)
    long_ratio = round(sum(1 for n in sent_lengths if n >= 26) / len(sent_lengths), 2)

    # Dialogue density (text inside double or smart quotes)
    quoted_chunks = re.findall(r'["“]([^"”]{2,400})["”]', text)
    quoted_words = sum(len(re.findall(r"[A-Za-z0-9']+", q)) for q in quoted_chunks)
    dialogue_pct = round(min(100.0, (quoted_words / word_count) * 100.0), 1)

    em_dashes = text.count("—") + text.count("--")
    semicolons = text.count(";")
    unique_ratio = round(len({w.lower() for w in words}) / word_count, 2)

    # Simple POV & tense heuristics
    low_words = [w.lower() for w in words]
    first_person_hits = sum(1 for w in low_words if w in ("i", "me", "my", "myself", "we", "our"))
    third_person_hits = sum(1 for w in low_words if w in ("he", "she", "his", "her", "they", "their"))
    pov_guess = "First Person (I/we)" if first_person_hits > third_person_hits * 1.15 else "Third Person"

    past_hits = sum(1 for w in low_words if w in ("was", "were", "had", "said", "walked", "looked", "knew", "felt"))
    pres_hits = sum(1 for w in low_words if w in ("is", "are", "has", "says", "walks", "looks", "knows", "feels"))
    tense_guess = "Present Tense" if pres_hits > past_hits * 1.25 else "Past Tense"

    cadence = (
        "Staccato / punchy"
        if avg_sent < 13
        else "Long, sinuous, subordinate-rich"
        if avg_sent > 22
        else "Balanced classical literary cadence"
    )

    return {
        "sampleWordCount": len(words),
        "sentenceCount": len(sentences),
        "avgSentenceLength": avg_sent,
        "shortSentenceRatio": short_ratio,
        "longSentenceRatio": long_ratio,
        "dialoguePercent": dialogue_pct,
        "emDashPer500w": round((em_dashes / word_count) * 500.0, 1),
        "semicolonPer500w": round((semicolons / word_count) * 500.0, 1),
        "lexicalDiversity": unique_ratio,
        "povGuess": pov_guess,
        "tenseGuess": tense_guess,
        "cadenceSummary": cadence,
    }


def _extract_json(raw: str) -> Dict[str, Any]:
    s = raw.strip()
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", s, flags=re.DOTALL)
    if m:
        s = m.group(1)
    else:
        a, b = s.find("{"), s.rfind("}")
        if a != -1 and b > a:
            s = s[a : b + 1]
    return json.loads(s)


def _llm_style_fingerprint(
    sample_text: str,
    metrics: Dict[str, Any],
    provider: str,
    model: Optional[str],
    api_key: Optional[str],
) -> Optional[Dict[str, Any]]:
    prompt = f"""Analyze the literary prose sample below and extract a razor-sharp, reusable Style DNA profile so another writer can faithfully match this exact voice without caricature.

STYLOMETRICS ALREADY MEASURED:
- Avg sentence length: {metrics['avgSentenceLength']} words ({metrics['cadenceSummary']})
- Dialogue density: {metrics['dialoguePercent']}%
- POV / Tense: {metrics['povGuess']} / {metrics['tenseGuess']}
- Em-dashes per 500w: {metrics['emDashPer500w']} | Semicolons per 500w: {metrics['semicolonPer500w']}

PROSE SAMPLE:
\"\"\"{sample_text[:7000]}\"\"\"

Return ONLY valid JSON:
{{
  "summary": "2 sentences describing the unmistakable voice, temperature, and literary DNA",
  "povAndTense": "e.g. Close third-person past, dry interiority",
  "rhythmRules": ["2-3 concrete syntactic rules (sentence pacing, clause structure, punctuation habits)"],
  "sensoryPalette": ["3-5 recurring sensory textures or image families"],
  "dialogueStyle": "How characters speak, interrupt, withhold, and use dialogue tags",
  "metaphorRegister": "Literal/spare vs. architectural vs. lyrical vs. ironic",
  "antiPatterns": ["3 things this author would NEVER write"],
  "voiceGuidance": "A crisp 4-5 sentence style directive ready to inject into a literary writing prompt."
}}
"""
    try:
        if provider == "gemini":
            key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
            if not key:
                return None
            m = model or "gemini-2.5-flash"
            data = https_json_request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}",
                method="POST",
                payload={
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"temperature": 0.4, "maxOutputTokens": 900, "responseMimeType": "application/json"},
                },
                timeout=60,
                track_provider="gemini",
                track_model=m,
            )
            txt = "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])
            return _extract_json(txt)
        if provider == "anthropic":
            key = api_key or os.environ.get("ANTHROPIC_API_KEY") or ""
            if not key:
                return None
            txt = call_anthropic_text(
                prompt,
                api_key=key,
                model=model or "claude-sonnet-4-20250514",
                max_tokens=900,
                system="Return strictly valid JSON only.",
            )
            return _extract_json(txt)
        if provider == "openai":
            key = api_key or os.environ.get("OPENAI_API_KEY") or ""
            if not key:
                return None
            m = model or "gpt-4.1-mini"
            data = https_json_request(
                "https://api.openai.com/v1/chat/completions",
                method="POST",
                headers={"Authorization": f"Bearer {key}"},
                payload={
                    "model": m,
                    "messages": [{"role": "user", "content": prompt}],
                    "response_format": {"type": "json_object"},
                    "temperature": 0.4,
                    "max_tokens": 900,
                },
                timeout=60,
                track_provider="openai",
                track_model=m,
            )
            return _extract_json(data["choices"][0]["message"]["content"])
        if provider == "ollama":
            import urllib.request
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            req = urllib.request.Request(
                f"{OLLAMA_URL}/api/generate",
                data=json.dumps({
                    "model": model or "qwen2.5-coder:7b",
                    "prompt": prompt,
                    "format": "json",
                    "stream": False,
                    "options": {"temperature": 0.4, "num_predict": 850},
                }).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with opener.open(req, timeout=60) as resp:
                return _extract_json(json.loads(resp.read().decode("utf-8")).get("response", ""))
    except Exception:
        return None
    return None


def analyze_and_save_voice(
    name: str,
    sample_text: str,
    provider: str = "instant",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    clean = sample_text.strip()
    if len(clean.split()) < 25:
        raise ValueError("Please provide at least ~25 words (ideally 1-3 paragraphs) to sample a voice accurately.")

    metrics = compute_stylometrics(clean)
    llm_dna = None if provider == "instant" else _llm_style_fingerprint(clean, metrics, provider, model, api_key)

    if llm_dna and isinstance(llm_dna, dict):
        dna = llm_dna
        analyzed_by = f"{provider}:{model or 'default'}"
    else:
        analyzed_by = "stylometric-analyzer-v1"
        dna = {
            "summary": f"{metrics['cadenceSummary']} in {metrics['povGuess']} ({metrics['tenseGuess']}), averaging {metrics['avgSentenceLength']} words per sentence with {metrics['dialoguePercent']}% dialogue.",
            "povAndTense": f"{metrics['povGuess']} · {metrics['tenseGuess']}",
            "rhythmRules": [
                f"Target ~{metrics['avgSentenceLength']} words per sentence ({metrics['cadenceSummary']}).",
                f"Maintain ~{metrics['dialoguePercent']}% dialogue-to-narration balance.",
                f"Use em-dashes at ~{metrics['emDashPer500w']}/500w and semicolons at ~{metrics['semicolonPer500w']}/500w.",
            ],
            "sensoryPalette": ["Grounded physical detail", "Restrained interior observation", "Natural dialogue rhythm"],
            "dialogueStyle": "Lean, naturalistic exchanges mirroring the sample's rhythm and subtext.",
            "metaphorRegister": "Measured and concrete, avoiding generic purple prose.",
            "antiPatterns": ["Generic AI clichés ('tapestry', 'palpable tension')", "Heavy-handed exposition", "Breaking the sample's POV/tense"],
            "voiceGuidance": (
                f"Write faithfully in the exact voice of the author's sample: {metrics['povGuess']}, {metrics['tenseGuess']}, "
                f"{metrics['cadenceSummary']} (~{metrics['avgSentenceLength']} words/sentence, ~{metrics['dialoguePercent']}% dialogue). "
                f"Echo the rhythm, diction, and restraint of the sample excerpt without copying its plot."
            ),
        }

    vid = f"voice_{_slugify(name)}"
    excerpt = clean[:900]
    profile = {
        "id": vid,
        "name": name.strip() or "Custom Author Voice",
        "description": dna.get("summary", ""),
        "voice_guidance": dna.get("voiceGuidance", ""),
        "sampleExcerpt": excerpt,
        "stylometrics": metrics,
        "dna": dna,
        "analyzedBy": analyzed_by,
        "createdAt": int(time.time()),
        "custom": True,
    }

    VOICES_DIR.mkdir(parents=True, exist_ok=True)
    (VOICES_DIR / f"{vid}.json").write_text(json.dumps(profile, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return profile


def list_custom_voices() -> List[Dict[str, Any]]:
    if not VOICES_DIR.exists():
        return []
    out: List[Dict[str, Any]] = []
    for p in sorted(VOICES_DIR.glob("*.json")):
        try:
            out.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception:
            continue
    return out


def get_custom_voice(voice_id: str) -> Optional[Dict[str, Any]]:
    if not voice_id or "/" in voice_id or ".." in voice_id:
        return None
    p = VOICES_DIR / f"{voice_id}.json"
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def delete_custom_voice(voice_id: str) -> bool:
    if not voice_id or "/" in voice_id or ".." in voice_id:
        return False
    p = VOICES_DIR / f"{voice_id}.json"
    if p.exists():
        p.unlink()
        return True
    return False
