"""Persistent Story Library & Version Snapshots for WonderSlop (zero external dependencies).

Saves complete or in-progress woven/edited stories (including Lean blueprints,
segment progress, focalizer, voice DNA, and timestamped snapshots) under `library/<id>.json`
so writers can close the browser and resume days later without losing a word.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
LIBRARY_DIR = ROOT_DIR / "library"


def _safe_id(raw: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9_-]+", "_", (raw or "").strip()).strip("_")
    return (clean[:64] or f"story_{int(time.time())}")


def _item_path(story_id: str) -> Path:
    return LIBRARY_DIR / f"{_safe_id(story_id)}.json"


def save_library_story(
    story: Dict[str, Any],
    blueprint: Optional[Dict[str, Any]] = None,
    snapshot_label: str = "",
    create_snapshot: bool = True,
) -> Dict[str, Any]:
    LIBRARY_DIR.mkdir(parents=True, exist_ok=True)
    sid = _safe_id(str(story.get("id") or f"{story.get('worldId', 'story')}_{int(time.time())}"))
    path = _item_path(sid)
    now = int(time.time())

    existing: Dict[str, Any] = {}
    if path.exists():
        try:
            existing = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            existing = {}

    snapshots: List[Dict[str, Any]] = list(existing.get("snapshots", []))
    if create_snapshot and existing.get("story"):
        snapshots.append(
            {
                "snapshotId": f"snap_{now}_{len(snapshots) + 1}",
                "createdAt": existing.get("updatedAt", now),
                "label": snapshot_label or f"Auto-snapshot ({existing['story'].get('wordCount', 0)} words)",
                "wordCount": existing["story"].get("wordCount", 0),
                "chapterCount": len(existing["story"].get("chapters", [])),
                "story": existing["story"],
            }
        )
        # Keep last 20 snapshots per story to stay nimble on disk
        snapshots = snapshots[-20:]

    clean_story = dict(story)
    clean_story["id"] = sid
    chapters = clean_story.get("chapters", [])
    total_words = sum(len(" ".join(c.get("paragraphs", [])).split()) for c in chapters)
    clean_story["wordCount"] = total_words
    clean_story["bookPages"] = round(total_words / 275.0, 1)

    total_expected = len((blueprint or existing.get("blueprint") or {}).get("scenes", [])) or len(chapters)
    record = {
        "id": sid,
        "title": clean_story.get("title", "Untitled Story"),
        "worldId": clean_story.get("worldId", ""),
        "worldName": clean_story.get("worldName", ""),
        "plotId": clean_story.get("plotId", ""),
        "focalizer": clean_story.get("focalizer", "omniscient"),
        "style": clean_story.get("style", ""),
        "wordCount": total_words,
        "bookPages": clean_story["bookPages"],
        "segmentsWritten": len(chapters),
        "segmentsTotal": total_expected,
        "createdAt": existing.get("createdAt", now),
        "updatedAt": now,
        "story": clean_story,
        "blueprint": blueprint if blueprint is not None else existing.get("blueprint"),
        "snapshots": snapshots,
    }
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return record


def list_library_stories() -> List[Dict[str, Any]]:
    if not LIBRARY_DIR.exists():
        return []
    out: List[Dict[str, Any]] = []
    for p in sorted(LIBRARY_DIR.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            out.append(
                {
                    "id": d["id"],
                    "title": d.get("title", "Untitled"),
                    "worldId": d.get("worldId", ""),
                    "worldName": d.get("worldName", ""),
                    "plotId": d.get("plotId", ""),
                    "focalizer": d.get("focalizer", "omniscient"),
                    "style": d.get("style", ""),
                    "wordCount": d.get("wordCount", 0),
                    "bookPages": d.get("bookPages", 0),
                    "segmentsWritten": d.get("segmentsWritten", 0),
                    "segmentsTotal": d.get("segmentsTotal", 0),
                    "snapshotCount": len(d.get("snapshots", [])),
                    "createdAt": d.get("createdAt", 0),
                    "updatedAt": d.get("updatedAt", 0),
                }
            )
        except Exception:
            continue
    return out


def get_library_story(story_id: str) -> Optional[Dict[str, Any]]:
    path = _item_path(story_id)
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def delete_library_story(story_id: str) -> bool:
    path = _item_path(story_id)
    if path.exists():
        path.unlink()
        return True
    return False


def restore_library_snapshot(story_id: str, snapshot_id: str) -> Dict[str, Any]:
    record = get_library_story(story_id)
    if not record:
        raise ValueError(f"Story '{story_id}' not found in library.")
    target = next((s for s in record.get("snapshots", []) if s.get("snapshotId") == snapshot_id), None)
    if not target:
        raise ValueError(f"Snapshot '{snapshot_id}' not found.")
    return save_library_story(
        story=target["story"],
        blueprint=record.get("blueprint"),
        snapshot_label=f"Before restoring {snapshot_id}",
        create_snapshot=True,
    )
