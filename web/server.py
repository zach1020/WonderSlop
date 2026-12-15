"""Zero-dependency HTTP server for the Wonder Engine Lab."""

from __future__ import annotations

import argparse
import json
import mimetypes
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict
from urllib.parse import urlparse

WEB_DIR = Path(__file__).resolve().parent
STATIC_DIR = WEB_DIR / "static"

if str(WEB_DIR) not in sys.path:
    sys.path.insert(0, str(WEB_DIR))

from ai_providers import fetch_provider_models, get_usage_stats, set_budget_usd
from book_export import build_epub_bytes, build_pdf_bytes
from lean_bridge import LeanEngineError, list_theorems, list_worlds, solve_world, step_world
from narrator import narrate_plot
from story_weaver import (
    build_prompt_pack_markdown,
    compile_story_blueprint,
    export_story_markdown,
    list_providers,
    list_showcase_stories,
    redteam_whole_story,
    weave_single_segment,
    weave_single_segment_redteamed,
    weave_story,
)
from world_architect import conjure_world, emit_and_verify_lean_world, extract_world_from_draft


class WonderHandler(BaseHTTPRequestHandler):
    server_version = "WonderEngineLab/1.0"

    def log_message(self, fmt: str, *args: Any) -> None:
        sys.stderr.write(f"[wonder-lab] {self.address_string()} - {fmt % args}\n")

    def _send_json(self, payload: Dict[str, Any], status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_binary(self, data: bytes, content_type: str, filename: str) -> None:
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _read_json_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw) if raw.strip() else {}

    def _serve_static(self, rel_path: str) -> None:
        clean = "index.html" if rel_path in ("", "/") else rel_path.lstrip("/")
        target = (STATIC_DIR / clean).resolve()
        if not str(target).startswith(str(STATIC_DIR.resolve())) or not target.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")
            return
        ctype, _ = mimetypes.guess_type(str(target))
        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{ctype or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if path == "/api/health":
                self._send_json({"ok": True, "service": "wonder-engine-lab"})
            elif path == "/api/worlds":
                self._send_json(list_worlds())
            elif path == "/api/theorems":
                self._send_json(list_theorems())
            elif path == "/api/story/providers":
                self._send_json(
                    {
                        "ok": True,
                        **list_providers(),
                        "showcaseStories": list_showcase_stories(),
                        "usage": get_usage_stats(),
                    }
                )
            elif path == "/api/ai/usage":
                self._send_json({"ok": True, "usage": get_usage_stats()})
            else:
                self._serve_static(path)
        except LeanEngineError as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=HTTPStatus.INTERNAL_SERVER_ERROR)
        except Exception as exc:  # pragma: no cover
            self._send_json({"ok": False, "error": str(exc)}, status=HTTPStatus.INTERNAL_SERVER_ERROR)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            body = self._read_json_body()
            if path == "/api/solve":
                res = solve_world(
                    world_id=str(body.get("worldId", "purloined-letter")),
                    depth=int(body.get("depth", 5)),
                    beam=int(body.get("beam", 18)),
                    top_k=int(body.get("topK", 5)),
                    allow_supplements=body.get("allowSupplements"),
                    mutations=body.get("mutations"),
                )
                self._send_json(res)
            elif path == "/api/step":
                res = step_world(
                    world_id=str(body.get("worldId", "purloined-letter")),
                    actions=body.get("actions", []),
                    allow_supplements=body.get("allowSupplements"),
                    mutations=body.get("mutations"),
                )
                self._send_json(res)
            elif path == "/api/narrate":
                res = narrate_plot(
                    world_name=str(body.get("worldName", "Wonder Engine World")),
                    plot=body.get("plot", {}),
                    use_ollama=bool(body.get("useOllama", False)),
                )
                self._send_json({"ok": True, "narration": res})
            elif path == "/api/ai/models":
                res = fetch_provider_models(
                    provider=str(body.get("provider", "ollama")),
                    api_key=body.get("apiKey"),
                )
                status = HTTPStatus.OK if res.get("ok") else HTTPStatus.BAD_REQUEST
                self._send_json(res, status=status)
            elif path == "/api/ai/budget":
                stats = set_budget_usd(
                    budget_usd=float(body.get("budgetUsd", 2.0)),
                    reset_spent=bool(body.get("resetSpent", False)),
                )
                self._send_json({"ok": True, "usage": stats})
            elif path == "/api/story/blueprint":
                bp = compile_story_blueprint(
                    world_meta=body.get("worldMeta", {}),
                    initial_state=body.get("initialState", {}),
                    plot=body.get("plot", {}),
                    target_pages=int(body.get("targetPages", 8)),
                    style_id=body.get("styleId"),
                    medium=str(body.get("medium", "short_story")),
                    section_mode=str(body.get("sectionMode", "continuous")),
                    max_sections=int(body.get("maxSections", 3)),
                    break_style=str(body.get("breakStyle", "ornament")),
                    manual_breaks=body.get("manualBreaks"),
                )
                self._send_json(
                    {
                        "ok": True,
                        "blueprint": bp,
                        "promptPackMarkdown": build_prompt_pack_markdown(bp),
                    }
                )
            elif path == "/api/story/weave":
                bp = body.get("blueprint") or compile_story_blueprint(
                    world_meta=body.get("worldMeta", {}),
                    initial_state=body.get("initialState", {}),
                    plot=body.get("plot", {}),
                    target_pages=int(body.get("targetPages", 8)),
                    style_id=body.get("styleId"),
                    medium=str(body.get("medium", "short_story")),
                    section_mode=str(body.get("sectionMode", "continuous")),
                    max_sections=int(body.get("maxSections", 3)),
                    break_style=str(body.get("breakStyle", "ornament")),
                    manual_breaks=body.get("manualBreaks"),
                )
                story = weave_story(
                    blueprint=bp,
                    provider=str(body.get("provider", "showcase")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                    only_scene_index=body.get("onlySceneIndex"),
                    existing_chapters=body.get("existingChapters"),
                )
                self._send_json({"ok": True, "blueprint": bp, "story": story})
            elif path == "/api/story/weave-segment":
                bp = body.get("blueprint")
                if not bp:
                    bp = compile_story_blueprint(
                        world_meta=body.get("worldMeta", {}),
                        initial_state=body.get("initialState", {}),
                        plot=body.get("plot", {}),
                        target_pages=int(body.get("targetPages", 8)),
                        style_id=body.get("styleId"),
                        medium=str(body.get("medium", "short_story")),
                        section_mode=str(body.get("sectionMode", "continuous")),
                        max_sections=int(body.get("maxSections", 3)),
                        break_style=str(body.get("breakStyle", "ornament")),
                        manual_breaks=body.get("manualBreaks"),
                    )
                res = weave_single_segment_redteamed(
                    blueprint=bp,
                    scene_index=int(body.get("sceneIndex", 0)),
                    provider=str(body.get("provider", "ollama")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                    continuity_tail=str(body.get("continuityTail", "")),
                    redteam_mode=str(body.get("redteamMode", "fast")),
                )
                self._send_json({"ok": True, "blueprint": bp, **res, "usage": get_usage_stats()})
            elif path == "/api/story/redteam":
                rep = redteam_whole_story(
                    story=body.get("story", {}),
                    blueprint=body.get("blueprint"),
                    provider=str(body.get("provider", "ollama")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                )
                self._send_json({"ok": True, "report": rep, "usage": get_usage_stats()})
            elif path == "/api/story/export":
                md = export_story_markdown(
                    body.get("story", {}),
                    section_mode=body.get("sectionMode"),
                    break_style=body.get("breakStyle"),
                    section_breaks=body.get("sectionBreaks"),
                    include_proof_notes=bool(body.get("includeProofNotes", False)),
                )
                self._send_json({"ok": True, "markdown": md})
            elif path == "/api/story/export-epub":
                story = body.get("story", {})
                slug = "".join(c if c.isalnum() or c in "-_" else "-" for c in str(story.get("title", "wonderslop")).lower()).strip("-") or "wonderslop"
                epub_bytes = build_epub_bytes(
                    story,
                    section_mode=body.get("sectionMode"),
                    break_style=body.get("breakStyle"),
                    section_breaks=body.get("sectionBreaks"),
                )
                self._send_binary(epub_bytes, "application/epub+zip", f"{slug}.epub")
            elif path == "/api/story/export-pdf":
                story = body.get("story", {})
                slug = "".join(c if c.isalnum() or c in "-_" else "-" for c in str(story.get("title", "wonderslop")).lower()).strip("-") or "wonderslop"
                pdf_bytes = build_pdf_bytes(
                    story,
                    section_mode=body.get("sectionMode"),
                    break_style=body.get("breakStyle"),
                    section_breaks=body.get("sectionBreaks"),
                )
                self._send_binary(pdf_bytes, "application/pdf", f"{slug}.pdf")
            elif path == "/api/world/conjure":
                user_prompt = str(body.get("prompt", "")).strip()
                if not user_prompt:
                    self._send_json({"ok": False, "error": "Please enter a story idea prompt."}, status=HTTPStatus.BAD_REQUEST)
                    return
                world_meta = conjure_world(
                    user_prompt=user_prompt,
                    twist_mode=str(body.get("twistMode", "surprise")),
                    provider=str(body.get("provider", "ollama")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                )
                solved = solve_world(
                    world_id=world_meta["id"],
                    depth=int(body.get("depth", 5)),
                    beam=18,
                    top_k=5,
                    allow_supplements=True,
                )
                self._send_json(
                    {
                        "ok": True,
                        "world": {
                            **world_meta,
                            "initialState": solved["initialState"],
                        },
                        "solved": solved,
                        "usage": get_usage_stats(),
                    }
                )
            elif path == "/api/world/from-draft":
                draft_text = str(body.get("draftText", "")).strip()
                if len(draft_text) < 30:
                    self._send_json(
                        {"ok": False, "error": "Please paste at least a couple sentences of your story draft."},
                        status=HTTPStatus.BAD_REQUEST,
                    )
                    return
                world_meta = extract_world_from_draft(
                    draft_text=draft_text,
                    goal_mode=str(body.get("goalMode", "ending")),
                    guidance=str(body.get("guidance", "")),
                    provider=str(body.get("provider", "ollama")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                )
                solved = solve_world(
                    world_id=world_meta["id"],
                    depth=int(body.get("depth", 5)),
                    beam=18,
                    top_k=5,
                    allow_supplements=True,
                )
                self._send_json(
                    {
                        "ok": True,
                        "world": {
                            **world_meta,
                            "initialState": solved["initialState"],
                        },
                        "solved": solved,
                        "usage": get_usage_stats(),
                    }
                )
            elif path == "/api/world/verify-lean":
                res = emit_and_verify_lean_world(
                    world_id=str(body.get("worldId", "")),
                    action_wires=list(body.get("actionWires", [])),
                    plot_title=str(body.get("plotTitle", "Emergent Twist")),
                )
                self._send_json({"ok": True, **res})
            else:
                self._send_json({"ok": False, "error": f"Unknown endpoint: {path}"}, status=HTTPStatus.NOT_FOUND)
        except LeanEngineError as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
        except (ValueError, KeyError, json.JSONDecodeError) as exc:
            self._send_json({"ok": False, "error": f"Bad request: {exc}"}, status=HTTPStatus.BAD_REQUEST)
        except Exception as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=HTTPStatus.BAD_GATEWAY)


def main() -> None:
    parser = argparse.ArgumentParser(description="Wonder Engine Lab Web Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8788)
    args = parser.parse_args()

    httpd = ThreadingHTTPServer((args.host, args.port), WonderHandler)
    print(f"Wonder Engine Lab running at http://{args.host}:{args.port}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Wonder Engine Lab.")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
