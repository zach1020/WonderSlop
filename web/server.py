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
from urllib.parse import parse_qs, urlparse

WEB_DIR = Path(__file__).resolve().parent
STATIC_DIR = WEB_DIR / "static"

if str(WEB_DIR) not in sys.path:
    sys.path.insert(0, str(WEB_DIR))

from ai_providers import fetch_provider_models, get_usage_stats, set_budget_usd
from book_eater import eat_classic_book, list_classic_seeds, transplant_world_skeleton
from book_export import (
    build_anthology_export,
    build_docx_bytes,
    build_epub_bytes,
    build_fountain_bytes,
    build_pdf_bytes,
)
from lean_bridge import LeanEngineError, list_theorems, list_worlds, run_offscreen_ticks, solve_world, step_world
from narrator import narrate_plot
from novel_engine import (
    EXPANSION_KINDS,
    MACRO_TOPOLOGIES,
    PACING_PROFILES,
    TENSION_WAVEFORMS,
    audit_novel_manuscript,
    delete_novel,
    direct_novel_graph,
    export_novel_bytes,
    generate_random_novel_pitch,
    get_novel,
    list_novels,
    polish_novel_flag,
    rename_novel_entity,
    reroll_entity_name,
    reroll_novel_chapter,
    run_retro_seeding_pass,
    save_novel,
    set_novel_voice,
    spin_up_novel,
    toggle_lock_chapter,
    undo_novel_graph,
    update_chapter_plan,
    weave_novel_chapter,
    weave_novel_segment,
)
from story_director import (
    CAMERA_MODES,
    DRAMATIC_LENSES,
    ENDING_MODES,
    OPENING_MODES,
    STAGE_TOPOLOGIES,
    generate_random_scenario_blurb,
    generate_title_candidates,
    spin_up_from_blurb,
)
from story_library import (
    delete_library_story,
    get_library_story,
    list_library_stories,
    restore_library_snapshot,
    save_library_story,
)
from story_weaver import (
    build_prompt_pack_markdown,
    build_subtext_sheet,
    check_manual_edit,
    compile_story_blueprint,
    edit_story_paragraph,
    export_story_markdown,
    list_providers,
    list_showcase_stories,
    redteam_whole_story,
    resolve_style_profile,
    rewrite_story_selection,
    weave_single_segment,
    weave_single_segment_redteamed,
    weave_story,
)
from voice_sampler import (
    analyze_and_save_voice,
    audition_voices,
    create_voice_from_prompt,
    delete_custom_voice,
    list_custom_voices,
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
            elif path == "/api/voice/list":
                self._send_json({"ok": True, "voices": list_custom_voices()})
            elif path == "/api/world/classics":
                self._send_json({"ok": True, "classics": list_classic_seeds()})
            elif path == "/api/director/options":
                self._send_json(
                    {
                        "ok": True,
                        "lenses": DRAMATIC_LENSES,
                        "topologies": STAGE_TOPOLOGIES,
                        "openings": OPENING_MODES,
                        "endings": ENDING_MODES,
                        "cameras": CAMERA_MODES,
                        "macroTopologies": MACRO_TOPOLOGIES,
                        "waveforms": TENSION_WAVEFORMS,
                        "maxBookPages": 36,
                    }
                )
            elif path == "/api/novel/options":
                self._send_json(
                    {
                        "ok": True,
                        "macroTopologies": MACRO_TOPOLOGIES,
                        "waveforms": TENSION_WAVEFORMS,
                        "lenses": DRAMATIC_LENSES,
                        "expansionKinds": EXPANSION_KINDS,
                        "pacingProfiles": PACING_PROFILES,
                    }
                )
            elif path == "/api/novel/list":
                self._send_json({"ok": True, "novels": list_novels()})
            elif path == "/api/novel/get":
                qs = parse_qs(parsed.query)
                nid = (qs.get("id") or [""])[0]
                nov = get_novel(nid)
                if not nov:
                    self._send_json({"ok": False, "error": f"Novel '{nid}' not found."}, status=HTTPStatus.NOT_FOUND)
                else:
                    self._send_json({"ok": True, "novel": nov})
            elif path == "/api/library/list":
                self._send_json({"ok": True, "stories": list_library_stories()})
            elif path == "/api/library/get":
                qs = parse_qs(parsed.query)
                sid = (qs.get("id") or [""])[0]
                rec = get_library_story(sid)
                if not rec:
                    self._send_json({"ok": False, "error": f"Story '{sid}' not found."}, status=HTTPStatus.NOT_FOUND)
                else:
                    self._send_json({"ok": True, "record": rec})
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
                    seed=int(body.get("seed", 0) or 0),
                    chaos=int(body.get("chaos", 0) or 0),
                    lens=str(body.get("lens", "balanced") or "balanced"),
                    require_kinds=body.get("requireKinds"),
                    waveform=str(body.get("waveform", "flat") or "flat"),
                )
                self._send_json(res)
            elif path == "/api/offscreen":
                res = run_offscreen_ticks(
                    world_id=str(body.get("worldId", "glass-alibi")),
                    ticks=int(body.get("ticks", 2)),
                    exclude_agents=body.get("excludeAgents"),
                    seed=int(body.get("seed", 17) or 17),
                    chaos=int(body.get("chaos", 55) or 55),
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
                    focalizer=str(body.get("focalizer", "omniscient")),
                    include_subtext=bool(body.get("includeSubtext", True)),
                    opening_mode=body.get("openingMode"),
                    ending_mode=body.get("endingMode"),
                    camera_mode=body.get("cameraMode"),
                    director_notes=str(body.get("directorNotes", "")),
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
                    focalizer=str(body.get("focalizer", "omniscient")),
                    include_subtext=bool(body.get("includeSubtext", True)),
                    opening_mode=body.get("openingMode"),
                    ending_mode=body.get("endingMode"),
                    camera_mode=body.get("cameraMode"),
                    director_notes=str(body.get("directorNotes", "")),
                )
                story = weave_story(
                    blueprint=bp,
                    provider=str(body.get("provider", "showcase")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                    only_scene_index=body.get("onlySceneIndex"),
                    existing_chapters=body.get("existingChapters"),
                )
                self._send_json({"ok": True, "blueprint": bp, "story": story, "usage": get_usage_stats()})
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
                        focalizer=str(body.get("focalizer", "omniscient")),
                        include_subtext=bool(body.get("includeSubtext", True)),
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
            elif path == "/api/story/subtext":
                sheet = build_subtext_sheet(
                    state=body.get("state", {}),
                    active_actor=str(body.get("activeActor", "")),
                )
                self._send_json({"ok": True, "subtextSheet": sheet})
            elif path == "/api/story/edit-paragraph":
                updated_story = edit_story_paragraph(
                    story=body.get("story", {}),
                    chapter_index=int(body.get("chapterIndex", 0)),
                    paragraph_index=int(body.get("paragraphIndex", 0)),
                    new_text=str(body.get("newText", "")),
                )
                self._send_json({"ok": True, "story": updated_story})
            elif path == "/api/story/rewrite-selection":
                res = rewrite_story_selection(
                    story=body.get("story", {}),
                    blueprint=body.get("blueprint"),
                    chapter_index=int(body.get("chapterIndex", 0)),
                    selected_text=str(body.get("selectedText", "")),
                    mode=str(body.get("mode", "tighten")),
                    custom_instruction=str(body.get("customInstruction", "")),
                    provider=str(body.get("provider", "ollama")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                )
                self._send_json({"ok": True, **res, "usage": get_usage_stats()})
            elif path == "/api/story/check-edit":
                rep = check_manual_edit(
                    story=body.get("story", {}),
                    blueprint=body.get("blueprint"),
                    chapter_index=int(body.get("chapterIndex", 0)),
                    edited_text=str(body.get("editedText", "")),
                    provider=str(body.get("provider", "static")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                )
                self._send_json({"ok": True, "report": rep, "usage": get_usage_stats()})
            elif path == "/api/story/export-anthology":
                data_bytes, ctype, fname = build_anthology_export(
                    world_name=str(body.get("worldName", "WonderSlop Anthology")),
                    premise=str(body.get("premise", "")),
                    branches=list(body.get("branches", [])),
                    fmt=str(body.get("format", "html")),
                )
                self._send_binary(data_bytes, ctype, fname)
            elif path == "/api/voice/analyze":
                profile = analyze_and_save_voice(
                    name=str(body.get("name", "My Author Voice")),
                    sample_text=str(body.get("sampleText", "")),
                    provider=str(body.get("provider", "instant")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                )
                self._send_json({"ok": True, "voice": profile, "usage": get_usage_stats()})
            elif path == "/api/voice/from-prompt":
                profile = create_voice_from_prompt(
                    name=str(body.get("name", "Custom Style")),
                    style_prompt=str(body.get("stylePrompt", "")),
                    provider=str(body.get("provider", "instant")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                )
                self._send_json({"ok": True, "voice": profile, "usage": get_usage_stats()})
            elif path == "/api/voice/audition":
                res = audition_voices(
                    voice_ids=list(body.get("voiceIds") or []),
                    scene_prompt=str(body.get("scenePrompt", "")),
                    tweak_note=str(body.get("tweakNote", "")),
                    resolve_fn=resolve_style_profile,
                    provider=str(body.get("provider", "instant")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                )
                self._send_json({**res, "usage": get_usage_stats()})
            elif path == "/api/voice/delete":
                deleted = delete_custom_voice(str(body.get("voiceId", "")))
                self._send_json({"ok": True, "deleted": deleted})
            elif path == "/api/world/eat-book":
                world_meta = eat_classic_book(
                    classic_id=body.get("classicId"),
                    title=str(body.get("title", "")),
                    raw_text=str(body.get("rawText", "")),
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
                        "world": {**world_meta, "initialState": solved["initialState"]},
                        "solved": solved,
                        "usage": get_usage_stats(),
                    }
                )
            elif path == "/api/world/transplant":
                world_meta = transplant_world_skeleton(
                    source_world_id=str(body.get("sourceWorldId", "")),
                    target_setting=str(body.get("targetSetting", "")),
                    source_initial_state=body.get("sourceInitialState"),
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
                        "world": {**world_meta, "initialState": solved["initialState"]},
                        "solved": solved,
                        "usage": get_usage_stats(),
                    }
                )
            elif path == "/api/library/save":
                rec = save_library_story(
                    story=body.get("story", {}),
                    blueprint=body.get("blueprint"),
                    snapshot_label=str(body.get("snapshotLabel", "")),
                    create_snapshot=bool(body.get("createSnapshot", True)),
                )
                self._send_json({"ok": True, "record": rec})
            elif path == "/api/library/delete":
                deleted = delete_library_story(str(body.get("storyId", "")))
                self._send_json({"ok": True, "deleted": deleted})
            elif path == "/api/library/restore":
                rec = restore_library_snapshot(
                    story_id=str(body.get("storyId", "")),
                    snapshot_id=str(body.get("snapshotId", "")),
                )
                self._send_json({"ok": True, "record": rec})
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
            elif path == "/api/story/export-docx":
                story = body.get("story", {})
                slug = "".join(c if c.isalnum() or c in "-_" else "-" for c in str(story.get("title", "wonderslop")).lower()).strip("-") or "wonderslop"
                docx_bytes = build_docx_bytes(
                    story,
                    section_mode=body.get("sectionMode"),
                    break_style=body.get("breakStyle"),
                    section_breaks=body.get("sectionBreaks"),
                )
                self._send_binary(
                    docx_bytes,
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    f"{slug}.docx",
                )
            elif path == "/api/story/export-fountain":
                story = body.get("story", {})
                slug = "".join(c if c.isalnum() or c in "-_" else "-" for c in str(story.get("title", "wonderslop")).lower()).strip("-") or "wonderslop"
                fountain_bytes = build_fountain_bytes(story)
                self._send_binary(fountain_bytes, "text/plain; charset=utf-8", f"{slug}.fountain")
            elif path == "/api/story/titles":
                res = generate_title_candidates(
                    ctx=body,
                    provider=str(body.get("provider", "instant")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                )
                self._send_json({**res, "usage": get_usage_stats()})
            elif path == "/api/director/random-blurb":
                rolled = generate_random_scenario_blurb(
                    medium=str(body.get("medium", "short_story")),
                    seed=body.get("seed"),
                )
                self._send_json({"ok": True, **rolled})
            elif path == "/api/director/spin-up":
                res = spin_up_from_blurb(
                    blurb=str(body.get("blurb", "")),
                    overrides=body.get("overrides") or body,
                    provider=str(body.get("provider", "ollama")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                )
                self._send_json({**res, "usage": get_usage_stats()})
            elif path == "/api/novel/random-pitch":
                rolled = generate_random_novel_pitch(seed=body.get("seed"))
                self._send_json({"ok": True, **rolled})
            elif path == "/api/novel/spin-up":
                nov = spin_up_novel(
                    blurb=str(body.get("blurb", "")),
                    options=body.get("options") or body,
                    provider=str(body.get("provider", "instant")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                )
                self._send_json({"ok": True, "novel": nov, "usage": get_usage_stats()})
            elif path == "/api/novel/reroll-chapter":
                nov = reroll_novel_chapter(
                    novel_id=str(body.get("novelId", "")),
                    chapter_index=int(body.get("chapterIndex", 0)),
                    lens=body.get("lens"),
                    medium=body.get("medium"),
                    style_id=body.get("styleId"),
                    waveform=body.get("waveform"),
                    chaos=body.get("chaos"),
                    nudge_blurb=body.get("nudgeBlurb"),
                )
                self._send_json({"ok": True, "novel": nov})
            elif path == "/api/novel/lock-chapter":
                nov = toggle_lock_chapter(
                    novel_id=str(body.get("novelId", "")),
                    chapter_index=int(body.get("chapterIndex", 0)),
                )
                self._send_json({"ok": True, "novel": nov})
            elif path == "/api/novel/weave-chapter":
                res = weave_novel_chapter(
                    novel_id=str(body.get("novelId", "")),
                    chapter_index=int(body.get("chapterIndex", 0)),
                    provider=str(body.get("provider", "gemini")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                    redteam_mode=str(body.get("redteamMode", "fast")),
                    max_segments=body.get("maxSegments"),
                )
                self._send_json({**res, "usage": get_usage_stats()})
            elif path == "/api/novel/weave-segment":
                res = weave_novel_segment(
                    novel_id=str(body.get("novelId", "")),
                    chapter_index=int(body.get("chapterIndex", 0)),
                    segment_index=int(body.get("segmentIndex", 0)),
                    provider=str(body.get("provider", "gemini")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                    redteam_mode=str(body.get("redteamMode", "fast")),
                    reset_chapter=bool(body.get("resetChapter", False)),
                )
                self._send_json({**res, "usage": get_usage_stats()})
            elif path == "/api/novel/retro-seed":
                res = run_retro_seeding_pass(
                    novel_id=str(body.get("novelId", "")),
                    apply_suggestions=bool(body.get("apply", False)),
                    provider=str(body.get("provider", "instant")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                )
                self._send_json({**res, "usage": get_usage_stats()})
            elif path == "/api/novel/direct-graph":
                res = direct_novel_graph(
                    novel_id=str(body.get("novelId", "")),
                    prompt=str(body.get("prompt", "")),
                    scope=str(body.get("scope", "whole")),
                    chapter_indices=body.get("chapterIndices"),
                    thread_id=body.get("threadId"),
                    provider=str(body.get("provider", "instant")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                )
                self._send_json({**res, "usage": get_usage_stats()})
            elif path == "/api/novel/graph-undo":
                res = undo_novel_graph(novel_id=str(body.get("novelId", "")))
                self._send_json(res)
            elif path == "/api/novel/update-chapter-plan":
                res = update_chapter_plan(
                    novel_id=str(body.get("novelId", "")),
                    chapter_index=body.get("chapterIndex"),
                    target_pages=body.get("targetPages"),
                    add_expansion=body.get("addExpansion"),
                    remove_expansion_id=body.get("removeExpansionId"),
                    meta_layers=body.get("metaLayers"),
                    pacing_profile=body.get("pacingProfile"),
                )
                self._send_json(res)
            elif path == "/api/novel/rename":
                res = rename_novel_entity(
                    novel_id=str(body.get("novelId", "")),
                    kind=str(body.get("kind", "agent")),
                    target_id=str(body.get("targetId", "")),
                    new_name=str(body.get("newName", "")),
                    replace_in_prose=bool(body.get("replaceInProse", True)),
                    speech_cadence=body.get("speechCadence"),
                    physical_tell=body.get("physicalTell"),
                    sentence_length=body.get("sentenceLength"),
                    formality=body.get("formality"),
                    deflection_habit=body.get("deflectionHabit"),
                )
                self._send_json(res)
            elif path == "/api/novel/reroll-name":
                res = reroll_entity_name(
                    novel_id=str(body.get("novelId", "")),
                    kind=str(body.get("kind", "agent")),
                    era_hint=str(body.get("eraHint", "")),
                )
                self._send_json(res)
            elif path == "/api/novel/set-voice":
                res = set_novel_voice(
                    novel_id=str(body.get("novelId", "")),
                    style_id=str(body.get("styleId", "")),
                    apply_to_all_chapters=bool(body.get("applyToAllChapters", True)),
                )
                self._send_json(res)
            elif path == "/api/novel/audit":
                res = audit_novel_manuscript(
                    novel_id=str(body.get("novelId", "")),
                    provider=str(body.get("provider", "instant")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                )
                self._send_json({**res, "usage": get_usage_stats()})
            elif path == "/api/novel/polish-flag":
                res = polish_novel_flag(
                    novel_id=str(body.get("novelId", "")),
                    chapter_index=int(body.get("chapterIndex", 0)),
                    segment_index=int(body.get("segmentIndex", 0)),
                    paragraph_index=int(body.get("paragraphIndex", 0)),
                    issue_desc=str(body.get("issueDesc", "")),
                    provider=str(body.get("provider", "instant")),
                    model=body.get("model"),
                    api_key=body.get("apiKey"),
                )
                self._send_json({**res, "usage": get_usage_stats()})
            elif path == "/api/novel/title":
                nid = str(body.get("novelId", ""))
                nov = get_novel(nid)
                if not nov:
                    self._send_json({"ok": False, "error": "Novel not found"}, status=HTTPStatus.NOT_FOUND)
                    return
                new_t = str(body.get("title", "")).strip()
                if new_t:
                    nov["title"] = new_t
                    save_novel(nov)
                    self._send_json({"ok": True, "novel": nov})
                else:
                    res = generate_title_candidates(
                        ctx={
                            "medium": "short_story",
                            "worldName": nov["title"],
                            "premise": nov.get("blurb", ""),
                            "archetype": nov.get("macroTopologyMeta", {}).get("name", ""),
                            "items": [e["name"] for e in nov.get("echoLedger", []) if e["kind"] == "linear_object"],
                        },
                        provider=str(body.get("provider", "instant")),
                        model=body.get("model"),
                        api_key=body.get("apiKey"),
                    )
                    self._send_json({**res, "usage": get_usage_stats()})
            elif path == "/api/novel/export":
                raw_b, ctype, fname = export_novel_bytes(
                    novel_id=str(body.get("novelId", "")),
                    fmt=str(body.get("format", "docx")),
                )
                self._send_binary(raw_b, ctype, fname)
            elif path == "/api/novel/delete":
                ok = delete_novel(str(body.get("novelId", "")))
                self._send_json({"ok": ok})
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
                    topology=str(body.get("topology", "auto")),
                    medium=str(body.get("medium", "short_story")),
                    lens=str(body.get("lens", "balanced")),
                )
                solved = solve_world(
                    world_id=world_meta["id"],
                    depth=int(body.get("depth", 5)),
                    beam=18,
                    top_k=5,
                    allow_supplements=True,
                    seed=int(body.get("seed", 0) or 0),
                    chaos=int(body.get("chaos", 0) or 0),
                    lens=str(body.get("lens", "balanced") or "balanced"),
                    require_kinds=body.get("requireKinds"),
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
