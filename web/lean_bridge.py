"""Zero-dependency bridge invoking the compiled Lean 4 `wonder-engine` binary."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_BIN = ROOT_DIR / ".lake" / "build" / "bin" / "wonder-engine"
CUSTOM_WORLDS_DIR = ROOT_DIR / "worlds_custom"


def _world_file_args(world_id: str) -> List[str]:
    if world_id and "/" not in world_id and ".." not in world_id:
        wspec = CUSTOM_WORLDS_DIR / f"{world_id}.wspec"
        if wspec.exists():
            return ["--world-file", str(wspec)]
    return ["--world", world_id]


class LeanEngineError(RuntimeError):
    pass


def get_binary_path() -> Path:
    env_bin = os.environ.get("WONDER_ENGINE_BIN")
    path = Path(env_bin) if env_bin else DEFAULT_BIN
    if not path.exists():
        raise LeanEngineError(
            f"Compiled Lean binary not found at {path}. Run `lake build` first."
        )
    return path


def _run_lean(args: List[str], timeout: float = 15.0) -> Dict[str, Any]:
    cmd = [str(get_binary_path()), *args]
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(ROOT_DIR),
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise LeanEngineError(f"Lean engine timed out after {timeout}s") from exc

    stdout = proc.stdout.strip()
    if not stdout:
        raise LeanEngineError(
            f"Empty output from wonder-engine (exit={proc.returncode}): {proc.stderr.strip()}"
        )
    try:
        data = json.loads(stdout)
    except json.JSONDecodeError as exc:
        raise LeanEngineError(
            f"Invalid JSON from wonder-engine: {exc} | raw={stdout[:300]}"
        ) from exc

    if proc.returncode != 0 and data.get("ok") is False:
        raise LeanEngineError(data.get("error", "Lean engine returned error"))
    return data


def list_worlds() -> Dict[str, Any]:
    res = _run_lean(["--worlds"])
    worlds = list(res.get("worlds", []))
    # Also attach any user-conjured custom worlds stored in worlds_custom/
    if CUSTOM_WORLDS_DIR.exists():
        for jp in sorted(CUSTOM_WORLDS_DIR.glob("*.json")):
            wid = jp.stem
            wspec = CUSTOM_WORLDS_DIR / f"{wid}.wspec"
            if not wspec.exists():
                continue
            try:
                meta = json.loads(jp.read_text(encoding="utf-8"))
                step0 = _run_lean(["--step", "--world-file", str(wspec)], timeout=10.0)
                worlds.append(
                    {
                        "id": meta["id"],
                        "name": meta["name"],
                        "subtitle": meta.get("subtitle", "Custom Prompt-Synthesized World"),
                        "philosophicalFrame": meta.get("philosophicalFrame", ""),
                        "recommendedStyle": meta.get("recommendedStyle", "calvino_modernist"),
                        "topology": meta.get("topology", "split"),
                        "imageryPalette": meta.get("imageryPalette", {}),
                        "characterVoices": meta.get("characterVoices", {}),
                        "directorSpec": meta.get("directorSpec", {}),
                        "userPrompt": meta.get("userPrompt", ""),
                        "suggestedPropositions": meta.get("suggestedPropositions", []),
                        "isDraftContinuation": bool(meta.get("isDraftContinuation", False)),
                        "draftGoalMode": meta.get("draftGoalMode", ""),
                        "sourceDraft": meta.get("sourceDraft", ""),
                        "sourceDraftParagraphs": meta.get("sourceDraftParagraphs", []),
                        "custom": True,
                        "canonicalTitle": "",
                        "canonicalWires": [],
                        "initialState": step0["initialState"],
                    }
                )
            except Exception:
                continue
    return {"ok": True, "worlds": worlds}


def list_theorems() -> Dict[str, Any]:
    return _run_lean(["--theorems"])


def _encode_mutations(mutations: Optional[List[str]]) -> List[str]:
    flags: List[str] = []
    if not mutations:
        return flags
    for m in mutations:
        if isinstance(m, str) and m.strip():
            flags.extend(["--mutate", m.strip()])
    return flags


def solve_world(
    world_id: str,
    depth: int = 5,
    beam: int = 18,
    top_k: int = 5,
    allow_supplements: Optional[bool] = None,
    mutations: Optional[List[str]] = None,
    seed: int = 0,
    chaos: int = 0,
    lens: str = "balanced",
    require_kinds: Optional[List[str]] = None,
    waveform: str = "flat",
) -> Dict[str, Any]:
    depth = max(1, min(10, int(depth)))
    beam = max(4, min(40, int(beam)))
    top_k = max(1, min(8, int(top_k)))
    seed = max(0, int(seed or 0))
    chaos = max(0, min(100, int(chaos or 0)))
    lens = str(lens or "balanced").strip().lower()
    waveform = str(waveform or "flat").strip().lower()
    args = [
        "--solve",
        *_world_file_args(world_id),
        "--depth",
        str(depth),
        "--beam",
        str(beam),
        "--topk",
        str(top_k),
        "--seed",
        str(seed),
        "--chaos",
        str(chaos),
        "--lens",
        lens,
        "--waveform",
        waveform,
    ]
    for rk in require_kinds or []:
        if isinstance(rk, str) and rk.strip():
            args.extend(["--require", rk.strip()])
    if allow_supplements is True:
        args.append("--allow-supplements")
    elif allow_supplements is False:
        args.append("--no-supplements")
    args.extend(_encode_mutations(mutations))
    return _run_lean(args, timeout=25.0)


def run_offscreen_ticks(
    world_id: str,
    ticks: int = 2,
    exclude_agents: Optional[List[str]] = None,
    seed: int = 17,
    chaos: int = 55,
    allow_supplements: Optional[bool] = None,
    mutations: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Runs silent Lean-legal transitions by offstage characters so the world evolves behind the POV's back."""
    args = [
        "--offscreen",
        *_world_file_args(world_id),
        "--ticks",
        str(max(1, min(6, int(ticks)))),
        "--seed",
        str(max(1, int(seed or 17))),
        "--chaos",
        str(max(0, min(100, int(chaos or 55)))),
    ]
    for ex in exclude_agents or []:
        if isinstance(ex, str) and ex.strip():
            args.extend(["--exclude", ex.strip()])
    if allow_supplements is True:
        args.append("--allow-supplements")
    elif allow_supplements is False:
        args.append("--no-supplements")
    args.extend(_encode_mutations(mutations))
    return _run_lean(args, timeout=15.0)


def step_world(
    world_id: str,
    actions: Optional[List[str]] = None,
    allow_supplements: Optional[bool] = None,
    mutations: Optional[List[str]] = None,
) -> Dict[str, Any]:
    args = ["--step", *_world_file_args(world_id)]
    if allow_supplements is True:
        args.append("--allow-supplements")
    elif allow_supplements is False:
        args.append("--no-supplements")
    args.extend(_encode_mutations(mutations))
    for act in actions or []:
        if isinstance(act, str) and act.strip():
            args.extend(["--action", act.strip()])
    return _run_lean(args, timeout=15.0)
