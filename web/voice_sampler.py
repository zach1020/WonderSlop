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

from ai_providers import DEFAULT_GEMINI_MODEL, call_anthropic_text, call_gemini_text, https_json_request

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
            m = model or DEFAULT_GEMINI_MODEL
            txt = call_gemini_text(
                prompt,
                api_key=key,
                model=m,
                max_tokens=900,
                temperature=0.4,
                response_mime_type="application/json",
                timeout=60,
            )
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


def _call_text_for_voice(
    prompt: str,
    provider: str,
    model: Optional[str],
    api_key: Optional[str],
    *,
    max_tokens: int = 700,
    temperature: float = 0.72,
    json_mode: bool = False,
) -> Optional[str]:
    try:
        if provider == "gemini":
            key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
            if not key:
                return None
            return call_gemini_text(
                prompt,
                api_key=key,
                model=model or DEFAULT_GEMINI_MODEL,
                max_tokens=max_tokens,
                temperature=temperature,
                response_mime_type="application/json" if json_mode else None,
                timeout=60,
            )
        if provider == "anthropic":
            key = api_key or os.environ.get("ANTHROPIC_API_KEY") or ""
            if not key:
                return None
            return call_anthropic_text(
                prompt,
                api_key=key,
                model=model or "claude-sonnet-4-20250514",
                max_tokens=max_tokens,
                system="Return strictly valid JSON only." if json_mode else "You are an acclaimed literary fiction author.",
            )
        if provider == "openai":
            key = api_key or os.environ.get("OPENAI_API_KEY") or ""
            if not key:
                return None
            m = model or "gpt-4.1-mini"
            payload: Dict[str, Any] = {
                "model": m,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            if json_mode:
                payload["response_format"] = {"type": "json_object"}
            data = https_json_request(
                "https://api.openai.com/v1/chat/completions",
                method="POST",
                headers={"Authorization": f"Bearer {key}"},
                payload=payload,
                timeout=60,
                track_provider="openai",
                track_model=m,
            )
            return data["choices"][0]["message"]["content"]
        if provider == "ollama":
            import urllib.request
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            pl: Dict[str, Any] = {
                "model": model or "qwen2.5-coder:7b",
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": temperature, "num_predict": max_tokens},
            }
            if json_mode:
                pl["format"] = "json"
            req = urllib.request.Request(
                f"{OLLAMA_URL}/api/generate",
                data=json.dumps(pl).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with opener.open(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8")).get("response", "")
    except Exception:
        return None
    return None


def create_voice_from_prompt(
    name: str,
    style_prompt: str,
    provider: str = "instant",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Compiles a plain-English style prompt (e.g. 'Proustian sensory memory + dry Nabokovian wit')
    into a saved, reusable custom Voice DNA profile in `voices/`."""
    clean_prompt = (style_prompt or "").strip()
    if len(clean_prompt) < 10:
        raise ValueError("Describe the prose style you want in at least a short sentence.")
    clean_name = (name or "").strip() or f"Prompted Style ({clean_prompt[:24].strip()})"

    llm_dna: Optional[Dict[str, Any]] = None
    if provider != "instant":
        p = f"""You are a literary craft director translating an author's plain-English style brief into a razor-sharp reusable Voice DNA profile.

VOICE NAME: {clean_name}
AUTHOR'S STYLE BRIEF:
\"\"\"{clean_prompt}\"\"\"

Return ONLY valid JSON:
{{
  "summary": "2 crisp sentences capturing the unmistakable tone, cadence, and atmosphere",
  "povAndTense": "e.g. Close third-person past (or First-person past if requested)",
  "rhythmRules": ["3 concrete syntactic rules for sentence length, clause flow, and pacing"],
  "sensoryPalette": ["4 concrete sensory textures this voice prioritizes"],
  "dialogueStyle": "How dialogue is shaped, punctuated, and laced with subtext",
  "metaphorRegister": "How figurative language is used (spare, geometric, atmospheric, ironic, etc.)",
  "antiPatterns": ["3 clichés or habits this voice strictly avoids"],
  "voiceGuidance": "A concrete 4-5 sentence style directive ready to inject into a literary novel prompt.",
  "sampleSnippet": "A 70-100 word illustrative literary paragraph demonstrating this exact voice."
}}"""
        raw = _call_text_for_voice(p, provider, model, api_key, max_tokens=900, temperature=0.55, json_mode=True)
        if raw:
            try:
                llm_dna = _extract_json(raw)
            except Exception:
                llm_dna = None

    if llm_dna and isinstance(llm_dna, dict):
        dna = llm_dna
        analyzed_by = f"prompted:{provider}:{model or 'default'}"
        sample_ex = str(dna.get("sampleSnippet") or clean_prompt)[:900]
    else:
        analyzed_by = "prompted-style-compiler-v1"
        low = clean_prompt.lower()
        is_fp = any(k in low for k in ("first person", "first-person", "memoir", "'i'", "i narrator"))
        pov_str = "First Person (I) · Past Tense" if is_fp else "Close Third Person · Past Tense"
        dna = {
            "summary": f"Custom prompted style: {clean_prompt}",
            "povAndTense": pov_str,
            "rhythmRules": [
                f"Honor the author's primary directive: {clean_prompt}.",
                "Vary sentence length organically to let sensory observations breathe before sharp emotional turns.",
                "Never announce symbolism or psychological themes directly — embed them in physical detail and subtext.",
            ],
            "sensoryPalette": ["Tactile room atmosphere", "Soundscape & weather", "Gesture & physical tells", "Light & shadow"],
            "dialogueStyle": "Restrained, character-distinct speech where what is withheld carries more force than what is declared.",
            "metaphorRegister": "Precision-calibrated to the author's brief; zero generic AI clichés.",
            "antiPatterns": ["Generic AI clichés ('tapestry', 'palpable tension', 'symphony of')", "Expository backstory dumps", "Unnatural RPG Title-Case nouns"],
            "voiceGuidance": (
                f"Write faithfully in this custom literary style ({pov_str}): {clean_prompt}. "
                f"Anchor every passage in concrete sensory texture, audibly distinct character dialogue, and natural English capitalization. "
                f"Avoid purple prose, tidy moralizing, and generic AI clichés."
            ),
        }
        sample_ex = clean_prompt[:900]

    vid = f"voice_{_slugify(clean_name)}"
    profile = {
        "id": vid,
        "name": clean_name,
        "description": dna.get("summary", clean_prompt),
        "voice_guidance": dna.get("voiceGuidance", clean_prompt),
        "stylePrompt": clean_prompt,
        "sampleExcerpt": sample_ex,
        "stylometrics": compute_stylometrics(sample_ex) if len(sample_ex.split()) >= 12 else {},
        "dna": dna,
        "analyzedBy": analyzed_by,
        "createdAt": int(time.time()),
        "custom": True,
        "prompted": True,
    }
    VOICES_DIR.mkdir(parents=True, exist_ok=True)
    (VOICES_DIR / f"{vid}.json").write_text(json.dumps(profile, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return profile


def audition_voices(
    voice_ids: List[str],
    scene_prompt: str,
    *,
    tweak_note: str = "",
    resolve_fn: Any = None,
    provider: str = "instant",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Side-by-Side Voice Audition Booth: renders the exact same ~150-word test scene in 1–3 voices
    so the author can compare prose texture before committing tokens to a full novel."""
    clean_ids = [str(v).strip() for v in (voice_ids or []) if str(v).strip()][:3]
    if not clean_ids:
        raise ValueError("Select at least one voice to audition.")
    clean_scene = (scene_prompt or "").strip() or (
        "Late afternoon rain ticks against a tall window as a solitary figure holds a disputed document up to a brass lamp, noticing a faint watermark that contradicts everything they were told."
    )
    tweak = (tweak_note or "").strip()

    snippets: List[Dict[str, Any]] = []
    for vid in clean_ids:
        profile = resolve_fn(vid) if callable(resolve_fn) else (get_custom_voice(vid) or {"id": vid, "name": vid, "voice_guidance": vid})
        vname = profile.get("name", vid)
        vguide = profile.get("voice_guidance", "")
        text = ""
        if provider != "instant":
            prompt = f"""Write ONE short literary audition snippet (~140-175 words, 2 paragraphs max) dramatizing the exact moment below in the specified voice so the author can compare prose styles side by side.

VOICE: {vname}
STYLE DIRECTIVE: {vguide}
{f'EXTRA TWEAK FROM AUTHOR: {tweak}' if tweak else ''}

TEST SCENE MOMENT:
\"\"\"{clean_scene}\"\"\"

RULES:
- Pure literary prose ONLY (no headings, no commentary, no markdown fences).
- Natural English capitalization (never Title-Case ordinary objects or rooms).
- Make this voice unmistakably distinct in cadence, sensory focus, and diction."""
            res = _call_text_for_voice(prompt, provider, model, api_key, max_tokens=420, temperature=0.78, json_mode=False)
            if res:
                text = res.strip()

        if not text:
            # Crisp deterministic offline preview demonstrating distinct cadence per voice
            low_id = vid.lower()
            if "noir" in low_id or "rain" in low_id:
                text = (
                    f"Rain worked its slow arithmetic down the glass while the lamp threw a thin brass coin of light across the desk. "
                    f"{clean_scene[:110].rstrip('.')}—not dramatic, just crooked enough to ruin a careful week.\n\n"
                    f"Nobody knocked. The corridor held its breath, smelling of wet wool and old coal smoke."
                )
            elif "satire" in low_id or "witty" in low_id:
                text = (
                    f"It was the sort of damp afternoon that persuades otherwise sensible people to inspect old paperwork with unwarranted optimism. "
                    f"Under the lamp, the discrepancy sat with the calm insolence of a bill everyone had agreed to forget.\n\n"
                    f"A sensible person would have folded it neatly and ordered tea; naturally, neither happened."
                )
            elif "minimal" in low_id or "raw" in low_id:
                text = (
                    f"Rain on glass. The lamp clicked on. Paper held up to the bulb showed the mark clearly enough.\n\n"
                    f"Hands stayed steady. The clock in the hall ticked twice and stopped."
                )
            else:
                text = (
                    f"In the pale, damp hush of the late afternoon, the room seemed to narrow around the single pool of lamplight on the table—the scent of old paper, cold plaster, and wet sleeves lingering in the draft. "
                    f"Held against the filament, the faint line along the margin revealed what polite silence had kept buried for years.\n\n"
                    f"Outside, a distant bell sounded once through the mist, unhurried, as if the past had merely waited for someone to look closely enough."
                )
            if tweak:
                text += f" [Audition tweak applied: {tweak}]"

        snippets.append(
            {
                "voiceId": profile.get("id", vid),
                "voiceName": vname,
                "custom": bool(profile.get("custom")),
                "text": text,
                "wordCount": len(text.split()),
                "metrics": compute_stylometrics(text),
            }
        )

    return {
        "ok": True,
        "scenePrompt": clean_scene,
        "tweakNote": tweak,
        "snippets": snippets,
    }
