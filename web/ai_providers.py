"""Live AI model discovery & provider helpers for WonderSlop (zero external dependencies).

Supports:
  - Google Gemini (`generativelanguage.googleapis.com/v1beta/models`)
  - OpenAI (`api.openai.com/v1/models`)
  - Anthropic Claude (`api.anthropic.com/v1/models`)
  - Local Ollama (`http://127.0.0.1:11434/api/tags`, proxy-bypassed)
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional

OLLAMA_URL = "http://127.0.0.1:11434"


def _local_opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _read_http_error(exc: urllib.error.HTTPError) -> str:
    try:
        raw = exc.read().decode("utf-8", errors="replace")
        data = json.loads(raw)
        if isinstance(data, dict):
            err = data.get("error")
            if isinstance(err, dict):
                return str(err.get("message") or err)
            if err:
                return str(err)
        return raw[:220]
    except Exception:
        return str(exc)


def _fetch_gemini_models(api_key: str) -> List[Dict[str, str]]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}&pageSize=100"
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    models: List[Dict[str, str]] = []
    for m in data.get("models", []):
        methods = m.get("supportedGenerationMethods", [])
        if "generateContent" not in methods:
            continue
        raw_name = str(m.get("name", ""))
        mid = raw_name.replace("models/", "")
        low = mid.lower()
        # Filter out embedding / imagen / veo / tts / audio-only / legacy vision-only models
        if any(skip in low for skip in ("embedding", "imagen", "veo", "aqa", "tts", "audio", "robotics", "computer-use")):
            continue
        display = str(m.get("displayName") or mid)
        models.append({"id": mid, "label": f"{display} ({mid})" if display != mid else mid})

    def _rank(item: Dict[str, str]) -> tuple:
        mid = item["id"].lower()
        # Surface newest / strongest writing & reasoning Gemini models first
        tier = 50
        if "gemini-3" in mid or "gemini-4" in mid:
            tier = 1
        elif "gemini-2.5-pro" in mid:
            tier = 2
        elif "gemini-2.5-flash" in mid and "lite" not in mid:
            tier = 3
        elif "gemini-2.5-flash-lite" in mid:
            tier = 4
        elif "gemini-2.0-flash" in mid:
            tier = 5
        elif "pro" in mid:
            tier = 10
        elif "flash" in mid:
            tier = 15
        is_preview = 1 if ("exp" in mid or "preview" in mid) else 0
        return (tier, is_preview, mid)

    models.sort(key=_rank)
    return models


def _fetch_openai_models(api_key: str) -> List[Dict[str, str]]:
    req = urllib.request.Request(
        "https://api.openai.com/v1/models",
        headers={"Authorization": f"Bearer {api_key}"},
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    models: List[Dict[str, str]] = []
    seen = set()
    for m in data.get("data", []):
        mid = str(m.get("id", ""))
        low = mid.lower()
        if not mid or mid in seen:
            continue
        if not re.match(r"^(gpt-[45]|o[134]|chatgpt-4o)", low):
            continue
        if any(skip in low for skip in ("audio", "realtime", "transcribe", "tts", "search", "image", "whisper", "embedding", "moderation", "instruct")):
            continue
        seen.add(mid)
        models.append({"id": mid, "label": mid})

    def _rank(item: Dict[str, str]) -> tuple:
        mid = item["id"].lower()
        tier = 50
        if mid.startswith("gpt-5") and "mini" not in mid and "nano" not in mid:
            tier = 1
        elif mid.startswith("gpt-5"):
            tier = 2
        elif mid.startswith("gpt-4.1") and "mini" not in mid and "nano" not in mid:
            tier = 3
        elif mid.startswith("gpt-4.1"):
            tier = 4
        elif mid == "gpt-4o" or mid.startswith("chatgpt-4o"):
            tier = 5
        elif mid.startswith("o3") or mid.startswith("o4"):
            tier = 6
        elif mid.startswith("gpt-4o"):
            tier = 8
        has_date = 1 if re.search(r"202\d-\d\d-\d\d", mid) else 0
        return (tier, has_date, mid)

    models.sort(key=_rank)
    return models


def _fetch_anthropic_models(api_key: str) -> List[Dict[str, str]]:
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/models?limit=100",
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    models: List[Dict[str, str]] = []
    for m in data.get("data", []):
        mid = str(m.get("id", ""))
        if not mid:
            continue
        display = str(m.get("display_name") or mid)
        models.append({"id": mid, "label": f"{display} ({mid})" if display != mid else mid})

    def _rank(item: Dict[str, str]) -> tuple:
        mid = item["id"].lower()
        tier = 30
        if "opus-4" in mid or "sonnet-4" in mid:
            tier = 1 if "sonnet" in mid else 2
        elif "3-7-sonnet" in mid or "3-5-sonnet" in mid:
            tier = 4
        elif "haiku" in mid:
            tier = 8
        return (tier, mid)

    models.sort(key=_rank)
    return models


def _fetch_ollama_models() -> List[Dict[str, str]]:
    req = urllib.request.Request(f"{OLLAMA_URL}/api/tags", method="GET")
    with _local_opener().open(req, timeout=3) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    out: List[Dict[str, str]] = []
    for m in data.get("models", []):
        name = str(m.get("name", ""))
        if name:
            psize = m.get("details", {}).get("parameter_size", "")
            lbl = f"{name} ({psize})" if psize else name
            out.append({"id": name, "label": lbl})
    return out


def fetch_provider_models(provider: str, api_key: Optional[str] = None) -> Dict[str, Any]:
    prov = (provider or "").strip().lower()
    try:
        if prov == "ollama":
            models = _fetch_ollama_models()
            return {"ok": True, "provider": "ollama", "models": models, "count": len(models)}
        if prov == "gemini":
            key = (api_key or "").strip() or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
            if not key:
                return {"ok": False, "provider": "gemini", "error": "Paste your Gemini API key to load available models.", "models": []}
            models = _fetch_gemini_models(key)
            return {"ok": True, "provider": "gemini", "models": models, "count": len(models)}
        if prov == "openai":
            key = (api_key or "").strip() or os.environ.get("OPENAI_API_KEY") or ""
            if not key:
                return {"ok": False, "provider": "openai", "error": "Paste your OpenAI API key to load available models.", "models": []}
            models = _fetch_openai_models(key)
            return {"ok": True, "provider": "openai", "models": models, "count": len(models)}
        if prov == "anthropic":
            key = (api_key or "").strip() or os.environ.get("ANTHROPIC_API_KEY") or ""
            if not key:
                return {"ok": False, "provider": "anthropic", "error": "Paste your Anthropic API key to load available models.", "models": []}
            models = _fetch_anthropic_models(key)
            return {"ok": True, "provider": "anthropic", "models": models, "count": len(models)}
        return {"ok": False, "provider": prov, "error": f"Unknown provider: {prov}", "models": []}
    except urllib.error.HTTPError as exc:
        return {"ok": False, "provider": prov, "error": f"API error ({exc.code}): {_read_http_error(exc)}", "models": []}
    except Exception as exc:
        return {"ok": False, "provider": prov, "error": str(exc), "models": []}


def call_anthropic_text(prompt: str, api_key: str, model: str = "claude-sonnet-4-20250514", max_tokens: int = 2000, system: str = "") -> str:
    body: Dict[str, Any] = {
        "model": model,
        "max_tokens": max_tokens,
        "temperature": 0.8,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system:
        body["system"] = system
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    blocks = data.get("content", [])
    return "".join(b.get("text", "") for b in blocks if b.get("type") == "text").strip()
