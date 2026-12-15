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
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional

OLLAMA_URL = "http://127.0.0.1:11434"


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
) -> Dict[str, Any]:
    """Performs a verified HTTPS JSON request, falling back seamlessly to OS native `curl`
    when macOS Xcode Python's bundled LibreSSL lacks system/proxy root CAs."""
    hdrs = dict(headers or {})
    data_bytes = None
    if payload is not None:
        data_bytes = json.dumps(payload).encode("utf-8")
        hdrs.setdefault("Content-Type", "application/json")

    req = urllib.request.Request(url, data=data_bytes, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(_extract_api_error_text(raw, exc.code)) from exc
    except (ssl.SSLError, urllib.error.URLError) as exc:
        reason = str(exc)
        if "CERTIFICATE_VERIFY_FAILED" in reason or "SSL" in reason or isinstance(getattr(exc, "reason", None), ssl.SSLError):
            return _curl_json_request(url, method=method, headers=hdrs, payload=payload, timeout=timeout)
        raise RuntimeError(reason) from exc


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
    )
    blocks = data.get("content", [])
    return "".join(b.get("text", "") for b in blocks if b.get("type") == "text").strip()
