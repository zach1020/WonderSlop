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
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"

# ============================================================================
# LIVE TOKEN USAGE LEDGER & HARD SESSION SPEND CIRCUIT-BREAKER
# ============================================================================

# Conservative per-1M-token USD pricing table (input, output) so estimates never under-report!
# Order matters: most-specific prefixes MUST appear before broader prefixes.
_PRICING_PER_M: List[Tuple[str, float, float]] = [
    ("gemini-3.5-flash-lite", 0.30, 2.50),
    ("gemini-3.1-flash-lite", 0.25, 1.50),
    ("gemini-3.5-flash", 1.50, 9.00),
    ("gemini-3-flash", 0.50, 3.00),
    ("gemini-3", 2.00, 12.00),
    ("gemini-4", 2.50, 15.00),
    ("gemini-2.5-flash-lite", 0.10, 0.40),
    ("gemini-2.0-flash", 0.10, 0.40),
    ("gemini-2.5-flash", 0.30, 2.50),
    ("gemini-2.5-pro", 1.25, 10.00),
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


def _parse_gemini_version(mid: str) -> Tuple[int, int]:
    m = re.search(r"gemini-(\d+)(?:\.(\d+))?", mid.lower())
    if not m:
        return (0, 0)
    return (int(m.group(1)), int(m.group(2) or 0))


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
        major, _minor = _parse_gemini_version(mid)
        is_legacy = major > 0 and major < 3
        label = f"{display} ({mid})" if display != mid else mid
        if is_legacy:
            label = f"{label} [legacy]"
        models.append({"id": mid, "label": label})

    def _rank(item: Dict[str, str]) -> tuple:
        mid = item["id"].lower()
        major, minor = _parse_gemini_version(mid)
        # Gemini 1.x / 2.x models (including 2.5-flash) are retired for new API keys;
        # always sink them below Gemini 3+ so fresh keys auto-select a live model.
        is_preview = 1 if ("exp" in mid or "preview" in mid or "latest" in mid) else 0
        if major > 0 and major < 3:
            tier = 90
            return (tier, -major, -minor, is_preview, mid)
        if mid == DEFAULT_GEMINI_MODEL:
            tier = 1
        elif "flash-lite" in mid and is_preview == 0:
            tier = 2
        elif "flash" in mid and is_preview == 0:
            tier = 3
        elif "flash-lite" in mid:
            tier = 4
        elif "flash" in mid:
            tier = 5
        elif major >= 4 or "pro" in mid:
            tier = 8
        else:
            tier = 15
        return (tier, is_preview, -major, -minor, mid)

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


def _extract_gemini_text(data: Dict[str, Any]) -> str:
    candidates = data.get("candidates") or []
    if not candidates:
        return ""
    parts = (candidates[0].get("content") or {}).get("parts") or []
    visible = [str(p.get("text", "")) for p in parts if p.get("text") and not p.get("thought")]
    if visible:
        return "".join(visible).strip()
    return "".join(str(p.get("text", "")) for p in parts if p.get("text")).strip()


def _gemini_finish_reason(data: Dict[str, Any]) -> str:
    candidates = data.get("candidates") or []
    if candidates and isinstance(candidates[0], dict):
        return str(candidates[0].get("finishReason") or "")
    pf = data.get("promptFeedback") or {}
    if isinstance(pf, dict) and pf.get("blockReason"):
        return f"BLOCKED:{pf.get('blockReason')}"
    return ""


def _build_gemini_gen_config(
    target_model: str,
    max_tokens: int,
    temperature: float,
    response_mime_type: Optional[str],
    include_thinking_cfg: bool = True,
    thinking_level: str = "low",
) -> Dict[str, Any]:
    # Thinking models share maxOutputTokens between internal thoughts and visible output,
    # so always leave generous headroom (>= 8192) so thinking never starves the reply.
    out_cap = max(int(max_tokens), 8192)
    gen_cfg: Dict[str, Any] = {"temperature": temperature, "maxOutputTokens": out_cap}
    if response_mime_type:
        gen_cfg["responseMimeType"] = response_mime_type
    if include_thinking_cfg:
        major, minor = _parse_gemini_version(target_model)
        if major >= 3:
            gen_cfg["thinkingConfig"] = {"thinkingLevel": thinking_level}
        elif major == 2 and minor >= 5:
            gen_cfg["thinkingConfig"] = {"thinkingBudget": 1024}
    return gen_cfg


def call_gemini_text(
    prompt: str,
    api_key: str,
    model: str = DEFAULT_GEMINI_MODEL,
    max_tokens: int = 1200,
    temperature: float = 0.82,
    response_mime_type: Optional[str] = None,
    timeout: int = 120,
) -> str:
    chosen = (model or DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL
    if chosen.startswith("models/"):
        chosen = chosen[len("models/"):]

    def _invoke(
        target_model: str,
        *,
        out_tokens: int = max_tokens,
        include_thinking_cfg: bool = True,
        thinking_level: str = "low",
    ) -> Dict[str, Any]:
        gen_cfg = _build_gemini_gen_config(
            target_model,
            max_tokens=out_tokens,
            temperature=temperature,
            response_mime_type=response_mime_type,
            include_thinking_cfg=include_thinking_cfg,
            thinking_level=thinking_level,
        )
        payload: Dict[str, Any] = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": gen_cfg,
        }
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{target_model}:generateContent?key={api_key}"
        return https_json_request(
            url,
            method="POST",
            payload=payload,
            timeout=timeout,
            track_provider="gemini",
            track_model=target_model,
        )

    active_model = chosen
    try:
        data = _invoke(active_model)
    except RuntimeError as exc:
        msg = str(exc)
        low = msg.lower()
        if "(404)" in msg and "no longer available to new users" in low:
            suggested = re.search(r"models/([a-zA-Z0-9._-]+)", msg.split("Please update", 1)[-1])
            fallback = suggested.group(1) if suggested else DEFAULT_GEMINI_MODEL
            if fallback != active_model:
                active_model = fallback
                data = _invoke(active_model)
            else:
                raise
        elif "(400)" in msg and ("thinking" in low or "thinkingconfig" in low or "thinkinglevel" in low or "thinkingbudget" in low):
            data = _invoke(active_model, out_tokens=max(int(max_tokens), 16384), include_thinking_cfg=False)
        else:
            raise

    text = _extract_gemini_text(data)
    if not text:
        reason = _gemini_finish_reason(data)
        if reason == "MAX_TOKENS":
            # Retry once with higher output ceiling & minimal thinking if thinking starved the response
            try:
                data = _invoke(active_model, out_tokens=max(int(max_tokens), 16384), thinking_level="minimal")
            except RuntimeError:
                data = _invoke(active_model, out_tokens=max(int(max_tokens), 16384), include_thinking_cfg=False)
            text = _extract_gemini_text(data)
            reason = _gemini_finish_reason(data)
        if not text:
            usage = data.get("usageMetadata") or {}
            t_tok = usage.get("thoughtsTokenCount", 0)
            raise RuntimeError(
                f"Gemini ({active_model}) returned empty output "
                f"(finishReason={reason or 'unknown'}, thinkingTokens={t_tok}). "
                f"Try a faster Flash model or retry."
            )
    return text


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
