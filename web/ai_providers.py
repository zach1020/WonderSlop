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
import ssl
import subprocess
import tempfile
import threading
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

OLLAMA_URL = "http://127.0.0.1:11434"

# ============================================================================
# LIVE TOKEN USAGE LEDGER & HARD SESSION SPEND CIRCUIT-BREAKER
# ============================================================================

# Conservative per-1M-token USD pricing table (input, output) so estimates never under-report!
_PRICING_PER_M: List[Tuple[str, float, float]] = [
    ("gemini-2.5-flash-lite", 0.10, 0.40),
    ("gemini-2.0-flash", 0.10, 0.40),
    ("gemini-2.5-flash", 0.30, 2.50),
    ("gemini-2.5-pro", 1.25, 10.00),
    ("gemini-3", 2.00, 12.00),
    ("gemini-4", 2.50, 15.00),
    ("claude-haiku", 0.80, 4.00),
    ("claude-sonnet", 3.00, 15.00),
    ("claude-opus", 15.00, 75.00),
    ("gpt-4.1-nano", 0.10, 0.40),
    ("gpt-4.1-mini", 0.40, 1.60),
    ("gpt-4.1", 2.00, 8.00),
    ("gpt-4o-mini", 0.15, 0.60),
    ("gpt-4o", 2.50, 10.00),
    ("gpt-5-mini", 0.40, 2.00),
    ("gpt-5", 2.50, 12.00),
    ("o3", 2.00, 8.00),
    ("o4-mini", 1.10, 4.40),
]

_USAGE_LOCK = threading.Lock()
_USAGE_STATE: Dict[str, Any] = {
    "budgetUsd": 2.00,          # Hard session spend ceiling (default $2.00 — editable in UI!)
    "spentUsd": 0.0,
    "calls": 0,
    "inputTokens": 0,
    "outputTokens": 0,
    "thinkingTokens": 0,
}


def _estimate_cost_usd(model: str, in_tok: int, out_tok: int, think_tok: int = 0) -> float:
    low = (model or "").lower()
    in_rate, out_rate = 2.00, 10.00  # conservative default for unknown paid models
    for prefix, ir, orate in _PRICING_PER_M:
        if prefix in low:
            in_rate, out_rate = ir, orate
            break
    # Thinking tokens are billed at output token rate on Gemini/Claude/OpenAI
    return (in_tok * in_rate + (out_tok + think_tok) * out_rate) / 1_000_000.0


def get_usage_stats() -> Dict[str, Any]:
    with _USAGE_LOCK:
        return {
            "budgetUsd": round(float(_USAGE_STATE["budgetUsd"]), 2),
            "spentUsd": round(float(_USAGE_STATE["spentUsd"]), 4),
            "remainingUsd": round(max(0.0, float(_USAGE_STATE["budgetUsd"]) - float(_USAGE_STATE["spentUsd"])), 4),
            "calls": int(_USAGE_STATE["calls"]),
            "inputTokens": int(_USAGE_STATE["inputTokens"]),
            "outputTokens": int(_USAGE_STATE["outputTokens"]),
            "thinkingTokens": int(_USAGE_STATE["thinkingTokens"]),
        }


def set_budget_usd(budget_usd: float, reset_spent: bool = False) -> Dict[str, Any]:
    with _USAGE_LOCK:
        _USAGE_STATE["budgetUsd"] = max(0.10, min(100.0, float(budget_usd)))
        if reset_spent:
            _USAGE_STATE["spentUsd"] = 0.0
            _USAGE_STATE["calls"] = 0
            _USAGE_STATE["inputTokens"] = 0
            _USAGE_STATE["outputTokens"] = 0
            _USAGE_STATE["thinkingTokens"] = 0
    return get_usage_stats()


def check_spend_budget() -> None:
    with _USAGE_LOCK:
        if _USAGE_STATE["spentUsd"] >= _USAGE_STATE["budgetUsd"]:
            raise RuntimeError(
                f"Safety Spend Cap Reached (${_USAGE_STATE['spentUsd']:.3f} / ${_USAGE_STATE['budgetUsd']:.2f}). "
                f"Raise or reset your session cap in the AI Model modal (or switch to free Local Ollama) to continue."
            )


def record_api_usage(provider: str, model: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """Extracts exact token counts from Gemini / OpenAI / Anthropic responses and updates the spend ledger."""
    in_tok = 0
    out_tok = 0
    think_tok = 0
    if isinstance(data, dict):
        if "usageMetadata" in data and isinstance(data["usageMetadata"], dict):
            u = data["usageMetadata"]
            in_tok = int(u.get("promptTokenCount") or 0)
            out_tok = int(u.get("candidatesTokenCount") or 0)
            think_tok = int(u.get("thoughtsTokenCount") or 0)
        elif "usage" in data and isinstance(data["usage"], dict):
            u = data["usage"]
            in_tok = int(u.get("prompt_tokens") or u.get("input_tokens") or 0)
            out_tok = int(u.get("completion_tokens") or u.get("output_tokens") or 0)
            details = u.get("completion_tokens_details") or {}
            if isinstance(details, dict):
                think_tok = int(details.get("reasoning_tokens") or 0)

    cost = 0.0 if provider == "ollama" else _estimate_cost_usd(model, in_tok, out_tok, think_tok)
    with _USAGE_LOCK:
        _USAGE_STATE["calls"] += 1
        _USAGE_STATE["inputTokens"] += in_tok
        _USAGE_STATE["outputTokens"] += out_tok
        _USAGE_STATE["thinkingTokens"] += think_tok
        _USAGE_STATE["spentUsd"] += cost
    return {"inputTokens": in_tok, "outputTokens": out_tok, "thinkingTokens": think_tok, "costUsd": round(cost, 5)}


def _local_opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _extract_api_error_text(raw: str, status: int) -> str:
    try:
        data = json.loads(raw)
        if isinstance(data, dict):
            err = data.get("error")
            if isinstance(err, dict):
                return f"API error ({status}): {err.get('message') or err}"
            if err:
                return f"API error ({status}): {err}"
    except Exception:
        pass
    return f"API error ({status}): {raw.strip()[:240]}"


def _curl_escape(val: str) -> str:
    return val.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "").replace("\r", "")


def _curl_json_request(
    url: str,
    method: str = "GET",
    headers: Optional[Dict[str, str]] = None,
    payload: Optional[Dict[str, Any]] = None,
    timeout: int = 120,
) -> Dict[str, Any]:
    """Full-TLS-verified HTTPS JSON request via OS native curl (uses macOS Keychain / SecureTransport).
    Passes URL & headers via stdin `-K -` so API keys never appear in process argv."""
    cfg_lines = [
        f'url = "{_curl_escape(url)}"',
        f'request = "{_curl_escape(method)}"',
        f"max-time = {int(timeout)}",
        "silent",
        "show-error",
    ]
    for k, v in (headers or {}).items():
        cfg_lines.append(f'header = "{_curl_escape(k)}: {_curl_escape(v)}"')

    body_path: Optional[str] = None
    try:
        if payload is not None:
            fd, body_path = tempfile.mkstemp(prefix="wonderslop_req_", suffix=".json")
            os.chmod(body_path, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(payload, fh)
            cfg_lines.append(f'data-binary = "@{_curl_escape(body_path)}"')

        proc = subprocess.run(
            ["curl", "-K", "-", "-w", "\n%{http_code}"],
            input="\n".join(cfg_lines) + "\n",
            capture_output=True,
            text=True,
            timeout=timeout + 10,
            check=False,
        )
    finally:
        if body_path and os.path.exists(body_path):
            try:
                os.remove(body_path)
            except OSError:
                pass

    if proc.returncode != 0:
        raise RuntimeError(f"HTTPS request failed: {proc.stderr.strip() or f'curl exit {proc.returncode}'}")

    out = proc.stdout
    if "\n" not in out:
        raise RuntimeError(f"Unexpected response from API: {out[:200]}")
    body_str, code_str = out.rsplit("\n", 1)
    try:
        status = int(code_str.strip())
    except ValueError:
        raise RuntimeError(f"Invalid HTTP status from API: {code_str[:60]}")

    if status >= 400:
        raise RuntimeError(_extract_api_error_text(body_str, status))
    return json.loads(body_str)


def https_json_request(
    url: str,
    method: str = "GET",
    headers: Optional[Dict[str, str]] = None,
    payload: Optional[Dict[str, Any]] = None,
    timeout: int = 120,
    track_provider: Optional[str] = None,
    track_model: str = "",
) -> Dict[str, Any]:
    """Performs a verified HTTPS JSON request, enforcing the hard session spend cap on billed
    generation calls and recording exact token usage from the provider response."""
    if track_provider and method.upper() == "POST":
        check_spend_budget()

    hdrs = dict(headers or {})
    data_bytes = None
    if payload is not None:
        data_bytes = json.dumps(payload).encode("utf-8")
        hdrs.setdefault("Content-Type", "application/json")

    req = urllib.request.Request(url, data=data_bytes, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(_extract_api_error_text(raw, exc.code)) from exc
    except (ssl.SSLError, urllib.error.URLError) as exc:
        reason = str(exc)
        if "CERTIFICATE_VERIFY_FAILED" in reason or "SSL" in reason or isinstance(getattr(exc, "reason", None), ssl.SSLError):
            data = _curl_json_request(url, method=method, headers=hdrs, payload=payload, timeout=timeout)
        else:
            raise RuntimeError(reason) from exc

    if track_provider and method.upper() == "POST":
        record_api_usage(track_provider, track_model, data)
    return data


def _fetch_gemini_models(api_key: str) -> List[Dict[str, str]]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}&pageSize=100"
    data = https_json_request(url, method="GET", timeout=20)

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
        # Default to fast, free-tier-friendly Flash models first so new keys work immediately,
        # while keeping Pro and newer preview models right below in the dropdown.
        is_preview = 1 if ("exp" in mid or "preview" in mid or "latest" in mid) else 0
        tier = 50
        if mid == "gemini-2.5-flash":
            tier = 1
        elif mid == "gemini-2.5-flash-lite":
            tier = 2
        elif mid == "gemini-2.0-flash":
            tier = 3
        elif "gemini-2.5-flash" in mid:
            tier = 4
        elif mid == "gemini-2.5-pro":
            tier = 5
        elif "gemini-2.5-pro" in mid:
            tier = 6
        elif "gemini-3" in mid and "flash" in mid:
            tier = 8
        elif "gemini-3" in mid or "gemini-4" in mid:
            tier = 10
        elif "flash" in mid:
            tier = 12
        elif "pro" in mid:
            tier = 16
        return (tier, is_preview, mid)

    models.sort(key=_rank)
    return models


def _fetch_openai_models(api_key: str) -> List[Dict[str, str]]:
    data = https_json_request(
        "https://api.openai.com/v1/models",
        method="GET",
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=20,
    )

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
    data = https_json_request(
        "https://api.anthropic.com/v1/models?limit=100",
        method="GET",
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        timeout=20,
    )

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
    data = https_json_request(
        "https://api.anthropic.com/v1/messages",
        method="POST",
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        payload=body,
        timeout=120,
        track_provider="anthropic",
        track_model=model,
    )
    blocks = data.get("content", [])
    return "".join(b.get("text", "") for b in blocks if b.get("type") == "text").strip()
