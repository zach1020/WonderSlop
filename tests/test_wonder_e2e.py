"""End-to-end verification for the Wonder Engine (Lean 4 Kernel + Web Lab API)."""

from __future__ import annotations

import json
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "web"))

from server import WonderHandler  # noqa: E402
from http.server import ThreadingHTTPServer  # noqa: E402


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _get_json(base: str, path: str):
    with _opener().open(f"{base}{path}", timeout=15) as r:
        assert r.status == 200, f"Expected 200 on {path}, got {r.status}"
        return json.loads(r.read().decode("utf-8"))


def _post_json(base: str, path: str, payload: dict):
    req = urllib.request.Request(
        f"{base}{path}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with _opener().open(req, timeout=20) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def test_zero_sorrys():
    lean_files = list((ROOT / "Wonder").rglob("*.lean")) + [ROOT / "Wonder.lean", ROOT / "Main.lean"]
    assert len(lean_files) >= 8
    for lf in lean_files:
        txt = lf.read_text(encoding="utf-8")
        # Strip block comments /- ... -/, line comments -- ..., and string literals "..."
        cleaned = re.sub(r"/-.*?-/", "", txt, flags=re.DOTALL)
        cleaned = re.sub(r"--[^\n]*", "", cleaned)
        cleaned = re.sub(r'"(?:\\.|[^"\\])*"', '""', cleaned)
        assert not re.search(r"\bsorry\b", cleaned), f"Found sorry in code of {lf}"
    print("[PASS] Zero sorrys across all Lean 4 source files")


def test_http_e2e():
    port = _free_port()
    httpd = ThreadingHTTPServer(("127.0.0.1", port), WonderHandler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    base = f"http://127.0.0.1:{port}"
    time.sleep(0.15)

    try:
        # 1. Static files
        for p in ("/", "/styles.css", "/app.js"):
            with _opener().open(f"{base}{p}", timeout=5) as r:
                assert r.status == 200
                body = r.read().decode("utf-8")
                assert len(body) > 200
        print("[PASS] Static Web Lab assets served cleanly")

        # 2. Health, worlds, theorems
        health = _get_json(base, "/api/health")
        assert health["ok"] is True

        worlds_res = _get_json(base, "/api/worlds")
        assert worlds_res["ok"] is True
        world_ids = [w["id"] for w in worlds_res["worlds"]]
        builtin_ids = ["purloined-letter", "antigone", "glass-alibi"]
        for bid in builtin_ids:
            assert bid in world_ids

        th_res = _get_json(base, "/api/theorems")
        assert th_res["sorryCount"] == 0
        assert len(th_res["theorems"]) == 9
        print("[PASS] /api/worlds and /api/theorems verified (3 built-in worlds + custom worlds, 9 proved theorems)")

        # 3. Solve all 3 built-in worlds + verify every returned plot is Lean-verified
        for wid in builtin_ids:
            status, solved = _post_json(
                base,
                "/api/solve",
                {"worldId": wid, "depth": 5, "beam": 18, "topK": 4, "allowSupplements": True},
            )
            assert status == 200 and solved["ok"] is True
            assert solved["canonicalStillLegal"] is True
            assert len(solved["plots"]) >= 3
            for p in solved["plots"]:
                assert p["verified"] is True, f"Unverified plot in {wid}: {p['id']}"
                assert len(p["beats"]) >= 1
        print("[PASS] /api/solve verified across all 3 worlds (all traces Lean-checked)")

        # 4. Strict Levi-Strauss mode (no supplements)
        _, strict = _post_json(
            base,
            "/api/solve",
            {"worldId": "antigone", "depth": 5, "topK": 4, "allowSupplements": False},
        )
        for p in strict["plots"]:
            assert not p["finalState"]["extra"]["supplements"], "Supplement leaked in Strict Levi-Strauss Mode!"
        print("[PASS] Strict Levi-Strauss Mode blocks all Derridean Supplements")

        # 5. Counterfactual mutation: Disable Ismene's vow -> Ismene can now defy State Edict!
        # First verify Ismene is blocked by default
        try:
            _post_json(
                base,
                "/api/step",
                {"worldId": "antigone", "actions": ["defyLaw|ismene|state_edict"]},
            )
            raise AssertionError("Ismene should be blocked by her inviolable vow by default!")
        except urllib.error.HTTPError as e:
            assert e.code == 400

        # Now toggle v_ismene_state=false and verify Lean accepts Ismene defying the edict!
        status, mutated_step = _post_json(
            base,
            "/api/step",
            {
                "worldId": "antigone",
                "actions": ["defyLaw|ismene|state_edict"],
                "mutations": ["vow|v_ismene_state|false"],
            },
        )
        assert status == 200 and mutated_step["ok"] is True
        assert mutated_step["trace"]["verified"] is True
        assert mutated_step["currentState"]["extra"]["laws"][0]["defied"] is True
        print("[PASS] Counterfactual vow mutation & Lean plot-hole rejection verified")

        # 6. Grounded Literary Narrator + Story Studio Blueprint / Showcase / Export
        _, solved_pl = _post_json(base, "/api/solve", {"worldId": "purloined-letter", "depth": 5, "topK": 2})
        canonical_plot = solved_pl["plots"][0]
        status, nar = _post_json(
            base,
            "/api/narrate",
            {"worldName": "The Purloined Letter", "plot": canonical_plot, "useOllama": False},
        )
        assert status == 200 and nar["ok"] is True
        assert len(nar["narration"]["paragraphs"]) == len(canonical_plot["beats"])

        prov = _get_json(base, "/api/story/providers")
        assert prov["ok"] is True and len(prov["showcaseStories"]) >= 2

        world_meta = worlds_res["worlds"][0]
        status, bp_res = _post_json(
            base,
            "/api/story/blueprint",
            {
                "worldMeta": world_meta,
                "initialState": solved_pl["initialState"],
                "plot": canonical_plot,
                "targetPages": 10,
                "styleId": "gothic_analytical",
                "medium": "short_story",
            },
        )
        assert status == 200 and bp_res["ok"] is True
        assert len(bp_res["blueprint"]["scenes"]) == len(canonical_plot["beats"]) + 2
        assert "Wonder Engine Literary Prompt Pack" in bp_res["promptPackMarkdown"]

        status, weave_res = _post_json(
            base,
            "/api/story/weave",
            {
                "worldMeta": world_meta,
                "initialState": solved_pl["initialState"],
                "plot": canonical_plot,
                "provider": "showcase",
            },
        )
        assert status == 200 and weave_res["ok"] is True
        assert weave_res["story"]["wordCount"] >= 1500
        assert len(weave_res["story"]["chapters"]) == 7

        status, exp_res = _post_json(
            base,
            "/api/story/export",
            {"story": weave_res["story"], "sectionMode": "continuous"},
        )
        assert status == 200 and exp_res["ok"] is True
        assert "The Inverted Gaze" in exp_res["markdown"]
        assert "## Chapter" not in exp_res["markdown"], "Continuous short story should have zero Chapter headers!"

        # Verify AI-placed breaks respect maxSections cap & manual breaks place exact breaks
        status, bp_auto = _post_json(
            base,
            "/api/story/blueprint",
            {
                "worldMeta": world_meta,
                "initialState": solved_pl["initialState"],
                "plot": canonical_plot,
                "sectionMode": "auto",
                "maxSections": 3,
                "breakStyle": "ornament",
            },
        )
        assert status == 200 and bp_auto["blueprint"]["sectionCount"] <= 3
        assert len(bp_auto["blueprint"]["sectionBreaks"]) == 2

        status, bp_manual = _post_json(
            base,
            "/api/story/blueprint",
            {
                "worldMeta": world_meta,
                "initialState": solved_pl["initialState"],
                "plot": canonical_plot,
                "sectionMode": "manual",
                "manualBreaks": [3],
                "breakStyle": "roman",
            },
        )
        assert status == 200 and bp_manual["blueprint"]["sectionBreaks"] == [3]
        assert bp_manual["blueprint"]["sectionCount"] == 2

        # Verify segment-by-segment endpoint
        status, seg0 = _post_json(
            base,
            "/api/story/weave-segment",
            {"blueprint": bp_auto["blueprint"], "sceneIndex": 0, "provider": "showcase"},
        )
        assert status == 200 and seg0["ok"] is True
        assert seg0["chapter"]["beatStep"] == 0

        # Verify real PDF binary download (6x9 trade paperback PDF 1.4)
        pdf_req = urllib.request.Request(
            f"{base}/api/story/export-pdf",
            data=json.dumps({"story": weave_res["story"], "sectionMode": "continuous"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with _opener().open(pdf_req, timeout=15) as r:
            assert r.status == 200
            assert "application/pdf" in r.headers.get("Content-Type", "")
            pdf_bytes = r.read()
            assert pdf_bytes.startswith(b"%PDF-1.4") and b"%%EOF" in pdf_bytes
            assert len(pdf_bytes) > 4000

        # Verify real EPUB 3 archive (mimetype uncompressed first + OPF + XHTML)
        import io, zipfile
        epub_req = urllib.request.Request(
            f"{base}/api/story/export-epub",
            data=json.dumps({"story": weave_res["story"], "sectionMode": "auto", "sectionBreaks": [3], "breakStyle": "ornament"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with _opener().open(epub_req, timeout=15) as r:
            assert r.status == 200
            assert "application/epub+zip" in r.headers.get("Content-Type", "")
            epub_bytes = r.read()
            with zipfile.ZipFile(io.BytesIO(epub_bytes), "r") as zf:
                names = zf.namelist()
                assert names[0] == "mimetype"
                assert zf.getinfo("mimetype").compress_type == zipfile.ZIP_STORED
                assert "OEBPS/content.opf" in names and "OEBPS/story.xhtml" in names
                xhtml = zf.read("OEBPS/story.xhtml").decode("utf-8")
                assert "The Inverted Gaze" in xhtml and "* * *" in xhtml

        print("[PASS] Story Studio (segment weaving, continuous/AI/manual breaks, PDF & EPUB exports) verified")

        # 7. World Architect: Prompt ("wild sci-fi short story about lizards with a crazy twist") -> Lean 4 World + Kernel Theorem Proof!
        status, conj = _post_json(
            base,
            "/api/world/conjure",
            {
                "prompt": "A wild sci-fi short story about telepathic orbital lizards with a crazy twist at the end",
                "twistMode": "inversion",
                "provider": "instant",
                "depth": 5,
            },
        )
        assert status == 200 and conj["ok"] is True
        cworld = conj["world"]
        assert cworld["custom"] is True
        assert len(cworld["suggestedPropositions"]) >= 3
        cplots = conj["solved"]["plots"]
        assert len(cplots) >= 3
        top_plot = cplots[0]
        assert top_plot["verified"] is True

        # Now emit & actually machine-check the generated .lean theorem file via `lake env lean`!
        wires = [b["action"]["wire"] for b in top_plot["beats"]]
        status, vres = _post_json(
            base,
            "/api/world/verify-lean",
            {"worldId": cworld["id"], "actionWires": wires, "plotTitle": top_plot["title"]},
        )
        assert status == 200 and vres["ok"] is True
        assert vres["proved"] is True, f"Lean kernel failed: {vres.get('compilerOutput')}"
        print(f"[PASS] World Architect + Live Lean 4 Kernel Proof verified ({vres['theoremName']} in {vres['elapsedMs']} ms)")

        # 8. Half-Baked Draft Rescue: Paste unfinished story -> Extract propositions -> Lean ending paths + verbatim Segment 0!
        sample_draft = (
            "The ferry from Ocracoke was already two miles out when Mara realized the envelope inside her coat "
            "pocket held a heavy brass key she did not remember putting there. Across the wet deck, her brother "
            "Julian watched the gulls without turning around.\n\n"
            "Inside the cabin, archivist Evelyn sat with a locked leather ledger across her knees, watching both "
            "siblings in the salt-streaked reflection while uncle Arthur's handwriting burned in Mara's pocket."
        )
        status, draft_res = _post_json(
            base,
            "/api/world/from-draft",
            {
                "draftText": sample_draft,
                "goalMode": "ending",
                "guidance": "Give Mara a sharp, bittersweet ending.",
                "provider": "instant",
                "depth": 4,
            },
        )
        assert status == 200 and draft_res["ok"] is True
        dworld = draft_res["world"]
        assert dworld["isDraftContinuation"] is True
        agent_names = [a["name"] for a in dworld["agents"]]
        assert "Mara" in agent_names and "Julian" in agent_names
        assert len(draft_res["solved"]["plots"]) >= 2

        # Blueprint + Segment 0 preserves author's draft verbatim!
        status, dbp = _post_json(
            base,
            "/api/story/blueprint",
            {
                "worldMeta": dworld,
                "initialState": draft_res["solved"]["initialState"],
                "plot": draft_res["solved"]["plots"][0],
                "targetPages": 8,
                "sectionMode": "continuous",
            },
        )
        assert status == 200 and dbp["blueprint"]["isDraftContinuation"] is True
        assert dbp["blueprint"]["scenes"][0]["isAuthorDraft"] is True

        status, seg_draft = _post_json(
            base,
            "/api/story/weave-segment",
            {"blueprint": dbp["blueprint"], "sceneIndex": 0, "provider": "ollama"},
        )
        assert status == 200 and seg_draft["chapter"]["isAuthorDraft"] is True
        assert "Ocracoke" in seg_draft["chapter"]["paragraphs"][0]
        print("[PASS] Half-Baked Draft Rescue (/api/world/from-draft + verbatim Segment 0 continuation) verified")

        # 9. Unified AI Model Discovery (/api/ai/models) & Whole-Story Red-Team Audit (/api/story/redteam)
        status, ollama_models = _post_json(base, "/api/ai/models", {"provider": "ollama"})
        assert status == 200 and ollama_models["ok"] is True
        assert isinstance(ollama_models["models"], list)

        # Missing API key returns clean 400 guidance
        try:
            _post_json(base, "/api/ai/models", {"provider": "gemini", "apiKey": ""})
            raise AssertionError("Expected 400 when Gemini API key is empty")
        except urllib.error.HTTPError as e:
            assert e.code == 400

        # Whole-story red-team audit (deterministic static audit path when provider="static")
        status, rt_res = _post_json(
            base,
            "/api/story/redteam",
            {"story": weave_res["story"], "provider": "static"},
        )
        assert status == 200 and rt_res["ok"] is True
        rep = rt_res["report"]
        assert rep["overallScore"] >= 7.5
        assert "coherenceAndLogic" in rep["scores"] and "proseAndAntiSlop" in rep["scores"]

        # 10. Token Ledger & Hard Spend Cap Circuit-Breaker
        usage0 = _get_json(base, "/api/ai/usage")
        assert usage0["ok"] is True and usage0["usage"]["budgetUsd"] == 2.0
        status, bud = _post_json(base, "/api/ai/budget", {"budgetUsd": 1.5, "resetSpent": True})
        assert status == 200 and bud["usage"]["budgetUsd"] == 1.5 and bud["usage"]["spentUsd"] == 0.0
        # Reset back to $2.00
        _post_json(base, "/api/ai/budget", {"budgetUsd": 2.0, "resetSpent": True})
        print(f"[PASS] Unified AI Model Discovery, Spend Cap & Whole-Story Red-Team Audit verified (score={rep['overallScore']}/10)")

        # 11. Voice Sampler / Style DNA Cloner
        sample_voice = (
            "Rain ticked against the brass gutter like a clerk counting bad silver. "
            "I kept my coat buttoned to the chin—not for warmth, never for warmth, only to hide the torn pocket. "
            "\"You're late,\" she said, without looking up from the ledger. \"Everyone in this town is late.\""
        )
        status, v_res = _post_json(
            base,
            "/api/voice/analyze",
            {"name": "Test Noir Sample", "sampleText": sample_voice, "provider": "instant"},
        )
        assert status == 200 and v_res["ok"] is True
        vid = v_res["voice"]["id"]
        assert v_res["voice"]["stylometrics"]["dialoguePercent"] > 0
        v_list = _get_json(base, "/api/voice/list")
        assert any(v["id"] == vid for v in v_list["voices"])

        # 12. POV / Focalizer Epistemic Masking + Character Subtext Matrix + Custom Voice Injection
        status, bp_foc = _post_json(
            base,
            "/api/story/blueprint",
            {
                "worldMeta": world_meta,
                "initialState": solved_pl["initialState"],
                "plot": canonical_plot,
                "styleId": vid,
                "focalizer": "king",
                "includeSubtext": True,
            },
        )
        assert status == 200 and bp_foc["blueprint"]["focalizer"] == "king"
        fmask0 = bp_foc["blueprint"]["scenes"][0]["focalizerMask"]
        assert fmask0["agentId"] == "king" and len(fmask0["forbiddenToReveal"]) >= 1
        assert len(bp_foc["blueprint"]["scenes"][0]["subtextSheet"]) == 4

        status, sub_res = _post_json(base, "/api/story/subtext", {"state": solved_pl["initialState"], "activeActor": "queen"})
        assert status == 200 and len(sub_res["subtextSheet"]) == 4

        # Clean up test voice
        _post_json(base, "/api/voice/delete", {"voiceId": vid})
        print("[PASS] Voice Sampler (Style DNA), POV Focalizer Masking & Subtext Matrix verified")

        # 13. Inline Literary Editor + Human-Edit Logic Check
        status, ed_res = _post_json(
            base,
            "/api/story/edit-paragraph",
            {
                "story": weave_res["story"],
                "chapterIndex": 0,
                "paragraphIndex": 0,
                "newText": "In Paris, afternoon light measured every hesitation across the gilded room.",
            },
        )
        assert status == 200 and ed_res["story"]["chapters"][0]["humanEdited"] is True
        status, chk_res = _post_json(
            base,
            "/api/story/check-edit",
            {
                "story": ed_res["story"],
                "blueprint": bp_foc["blueprint"],
                "chapterIndex": 0,
                "editedText": "In Paris, afternoon light measured every hesitation across the gilded room.",
                "provider": "static",
            },
        )
        assert status == 200 and chk_res["report"]["verdict"] == "PASS"
        print("[PASS] Inline Paragraph Editor & Human-Edit Lean Contract Check verified")

        # 14. Split-Timeline / Parallel-Ending Anthology Export (HTML + PDF + EPUB)
        branches = [weave_res["story"], ed_res["story"]]
        for fmt, expected_ct, magic in [
            ("html", "text/html", b"<!DOCTYPE html>"),
            ("pdf", "application/pdf", b"%PDF-1.4"),
            ("epub", "application/epub+zip", b"PK"),
        ]:
            req_a = urllib.request.Request(
                f"{base}/api/story/export-anthology",
                data=json.dumps({"worldName": "The Purloined Letter", "premise": "Three gazes.", "branches": branches, "format": fmt}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with _opener().open(req_a, timeout=15) as r:
                assert r.status == 200 and expected_ct in r.headers.get("Content-Type", "")
                raw_b = r.read()
                assert raw_b.startswith(magic)
        print("[PASS] Split-Timeline Parallel-Ending Anthology Export (Interactive HTML, PDF, EPUB) verified")

        # 15. Eat-a-Book Classic Skeleton Importer & Isomorphic Genre Transplanter
        classics = _get_json(base, "/api/world/classics")
        assert len(classics["classics"]) == 4
        status, eaten = _post_json(base, "/api/world/eat-book", {"classicId": "bartleby", "depth": 4})
        assert status == 200 and eaten["ok"] is True and len(eaten["solved"]["plots"]) >= 2

        status, trans = _post_json(
            base,
            "/api/world/transplant",
            {
                "sourceWorldId": "classic-bartleby",
                "targetSetting": "an orbital lizard space station",
                "provider": "instant",
                "depth": 4,
            },
        )
        assert status == 200 and trans["ok"] is True
        assert trans["world"]["transplantedFrom"] == "Bartleby's Refusal"
        assert len(trans["solved"]["plots"]) >= 2
        print("[PASS] Eat-a-Book Classic Importer & Isomorphic Genre Transplanter verified in Lean 4")

        # 16. Persistent Story Library & Snapshot Restore
        story_to_save = dict(weave_res["story"])
        story_to_save["id"] = "e2e_test_story_lib"
        status, sv1 = _post_json(base, "/api/library/save", {"story": story_to_save, "blueprint": bp_foc["blueprint"], "createSnapshot": True})
        assert status == 200 and sv1["record"]["id"] == "e2e_test_story_lib"

        story_v2 = dict(ed_res["story"])
        story_v2["id"] = "e2e_test_story_lib"
        status, sv2 = _post_json(base, "/api/library/save", {"story": story_v2, "blueprint": bp_foc["blueprint"], "snapshotLabel": "Before inline edit", "createSnapshot": True})
        assert status == 200 and len(sv2["record"]["snapshots"]) >= 1

        lib_list = _get_json(base, "/api/library/list")
        assert any(s["id"] == "e2e_test_story_lib" for s in lib_list["stories"])
        got = _get_json(base, "/api/library/get?id=e2e_test_story_lib")
        assert got["ok"] is True and got["record"]["id"] == "e2e_test_story_lib"

        snap_id = sv2["record"]["snapshots"][0]["snapshotId"]
        status, rest = _post_json(base, "/api/library/restore", {"storyId": "e2e_test_story_lib", "snapshotId": snap_id})
        assert status == 200 and rest["record"]["wordCount"] == weave_res["story"]["wordCount"]

        # Clean up test library item
        _post_json(base, "/api/library/delete", {"storyId": "e2e_test_story_lib"})
        print("[PASS] Persistent Story Library (save, list, get, snapshot, restore, delete) verified")

        # 17. Expanded 26-verb Lean Solver: Dramatic Lenses + Seeded Stochastic Novelty + Depth up to 10
        _, farce_run = _post_json(
            base,
            "/api/solve",
            {"worldId": "glass-alibi", "depth": 6, "topK": 4, "lens": "farce", "seed": 77, "chaos": 65},
        )
        assert farce_run["ok"] is True and farce_run["lens"] == "farce" and farce_run["seed"] == 77
        assert all(p["verified"] is True for p in farce_run["plots"])
        _, redemp_run = _post_json(
            base,
            "/api/solve",
            {"worldId": "glass-alibi", "depth": 6, "topK": 4, "lens": "redemption", "seed": 99, "chaos": 50, "requireKinds": ["forgive"]},
        )
        assert redemp_run["ok"] is True and all(p["verified"] is True for p in redemp_run["plots"])
        print("[PASS] Expanded 26-verb Lean Solver (lenses, chaos, seeds, requireKinds) verified")

        # 18. Blurb-to-Pipes Director + Random Scenario + Dynamic Opening/Ending + 36-Page Support
        opts = _get_json(base, "/api/director/options")
        assert opts["ok"] is True and opts["maxBookPages"] == 36 and len(opts["lenses"]) >= 8
        status, rand_b = _post_json(base, "/api/director/random-blurb", {"medium": "screenplay", "seed": 42})
        assert status == 200 and rand_b["ok"] is True and len(rand_b["blurb"]) > 40

        status, spun = _post_json(
            base,
            "/api/director/spin-up",
            {
                "blurb": "A chaotic 6-character comedy of errors screenplay on a stalled sleeper train, open mid-argument, smash cut ending, 36 pages",
                "provider": "instant",
            },
        )
        assert status == 200 and spun["ok"] is True
        assert spun["directorSpec"]["medium"] == "screenplay"
        assert spun["directorSpec"]["lens"] == "farce"
        assert spun["directorSpec"]["targetPages"] == 36
        assert len(spun["solved"]["plots"]) >= 2 and all(p["verified"] for p in spun["solved"]["plots"])

        # Verify dynamic opening/ending (in_medias_res + smash_cut -> NO prologue/coda wrapper!)
        status, bp_36 = _post_json(
            base,
            "/api/story/blueprint",
            {
                "worldMeta": spun["world"],
                "initialState": spun["solved"]["initialState"],
                "plot": spun["solved"]["plots"][0],
                "targetPages": 36,
                "medium": "screenplay",
                "openingMode": "cold_dialogue",
                "endingMode": "smash_cut",
                "cameraMode": "active_room",
            },
        )
        assert status == 200 and bp_36["ok"] is True
        assert bp_36["blueprint"]["targetPages"] == 36
        assert bp_36["blueprint"]["medium"] == "screenplay"
        assert len(bp_36["blueprint"]["scenes"]) == len(spun["solved"]["plots"][0]["beats"])
        print("[PASS] Blurb-to-Pipes Director, Randomizer, Dynamic Openings/Endings & 36-Page Screenplay IR verified")

        # 19. Title Maker
        status, tm = _post_json(
            base,
            "/api/story/titles",
            {
                "medium": "screenplay",
                "worldName": spun["world"]["name"],
                "items": ["Brass Whistle", "Forged Manifest"],
                "locations": ["Dining Car 4"],
                "agents": ["Elena Voss", "Marco"],
                "provider": "instant",
            },
        )
        assert status == 200 and tm["ok"] is True and len(tm["titles"]) == 6
        print("[PASS] Title Maker (6 candidates) verified")

        # 20. Microsoft Word (.docx) Export (Fiction & Screenplay), Fountain (.fountain), & Courier Screenplay PDF
        script_sample = {
            "title": "THE STALLED SLEEPER",
            "subtitle": "Comedy of Errors · Screenplay",
            "medium": "screenplay",
            "badges": ["LEAN VERIFIED", "COMIC MISREAD"],
            "wordCount": 140,
            "bookPages": 1.0,
            "chapters": [
                {
                    "index": 0,
                    "beatStep": 1,
                    "title": "Scene 1",
                    "paragraphs": [
                        "INT. DINING CAR - NIGHT\n\nRain lashes the brass window frames. Half-empty champagne flutes rattle.",
                        "ELENA\n(without looking up)\nYou told the conductor the dog was yours.\n\nMARCO\nI said it looked like mine. In dim light.",
                        "SMASH CUT TO:",
                    ],
                }
            ],
        }
        for ep, payload_obj, magic_bytes in [
            ("/api/story/export-docx", {"story": weave_res["story"]}, b"PK"),
            ("/api/story/export-docx", {"story": script_sample}, b"PK"),
            ("/api/story/export-fountain", {"story": script_sample}, b"Title: THE STALLED SLEEPER"),
            ("/api/story/export-pdf", {"story": script_sample}, b"%PDF-1.4"),
        ]:
            req_x = urllib.request.Request(
                f"{base}{ep}",
                data=json.dumps(payload_obj).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with _opener().open(req_x, timeout=15) as r:
                assert r.status == 200
                raw_x = r.read()
                assert raw_x.startswith(magic_bytes), f"{ep} bad magic: {raw_x[:40]!r}"
        print("[PASS] Word (.docx) [Book + Screenplay], Fountain (.fountain) & Courier Screenplay PDF exports verified")

        # 21. v3 Tension Waveforms, Negative-Space Beats & Silent Offscreen World Simulator
        _, wf_run = _post_json(
            base,
            "/api/solve",
            {"worldId": "glass-alibi", "depth": 6, "topK": 3, "lens": "ensemble", "waveform": "breather", "seed": 55, "chaos": 45},
        )
        assert wf_run["ok"] is True and wf_run["waveform"] == "breather"
        assert all(p["verified"] is True for p in wf_run["plots"])
        _, off_run = _post_json(
            base,
            "/api/offscreen",
            {"worldId": "glass-alibi", "ticks": 2, "excludeAgents": ["vance"], "seed": 42, "chaos": 55},
        )
        assert off_run["ok"] is True and off_run["verified"] is True and off_run["ticks"] >= 1
        assert all(b["action"]["actor"] != "vance" for b in off_run["beats"])
        print("[PASS] v3 Tension Waveforms (breather) & Silent Offscreen World Ticks verified in Lean 4")

        # 22. v3/v4 Grand Novel Engine (Story-Time Graph, Sensory Atlas, Living Motifs, Orbiting Cast, Expansion Passages, Meta Layers, Showrunner Graph Direct + Undo, Exports)
        n_opts = _get_json(base, "/api/novel/options")
        assert n_opts["ok"] is True and len(n_opts["macroTopologies"]) == 8 and len(n_opts["waveforms"]) >= 4
        assert n_opts["macroTopologies"][0]["id"] == "symphonic"
        assert len(n_opts.get("expansionKinds") or []) == 6
        assert len(n_opts.get("pacingProfiles") or []) == 5
        assert n_opts["pacingProfiles"][0]["id"] == "ai_auto"
        _, n_rand = _post_json(base, "/api/novel/random-pitch", {"seed": 123})
        assert n_rand["ok"] is True and len(n_rand["blurb"]) > 40

        # 22a. Verify v4 Classic Interwoven Novel (symphonic) + Sensory Atlas + Living Motifs + Orbiting Cast + 24p Expansion Passages + Graph Direct + Undo + Footnote/Artifact Exports
        status_sym, n_sym = _post_json(
            base,
            "/api/novel/spin-up",
            {
                "blurb": n_rand["blurb"],
                "options": {
                    "macroTopology": "symphonic",
                    "chapterCount": 3,
                    "targetPagesPerChapter": 24,
                    "unifiedVoice": True,
                    "styleId": "gothic_analytical",
                    "povMode": "continuous_narrator",
                    "metaLayers": {
                        "archivistFootnotes": True,
                        "mirrorTale": True,
                        "memoryArchiveDrift": True,
                    },
                },
                "provider": "instant",
            },
        )
        assert status_sym == 200 and n_sym["ok"] is True
        sym_nov = n_sym["novel"]
        assert sym_nov["macroTopology"] == "symphonic"
        assert sym_nov["unifiedVoice"] is True
        assert sym_nov["povMode"] == "continuous_narrator"
        assert len(sym_nov.get("plotThreads") or []) == 3
        assert len(sym_nov.get("sensoryAtlas", {}).get("locations") or []) >= 1
        assert len(sym_nov.get("sensoryAtlas", {}).get("weatherArc") or []) == 3
        assert len(sym_nov.get("livingMotifs") or []) == 4
        assert len(sym_nov.get("orbitingCast") or []) >= 4
        assert sym_nov.get("metaLayers", {}).get("archivistFootnotes") is True
        assert sym_nov.get("pacingPlan", {}).get("requestedProfile") == "ai_auto"
        assert sym_nov.get("pacingPlan", {}).get("maxOpeningCast", 99) <= 2
        assert len(sym_nov.get("pacingPlan", {}).get("entranceSchedule") or []) >= 2
        assert isinstance(sym_nov.get("illustrations"), list)
        assert all(c["styleId"] == "gothic_analytical" for c in sym_nov["chapters"])
        assert all(len(c.get("activeThreads") or []) >= 1 for c in sym_nov["chapters"])
        assert all(int(c.get("targetPages", 0)) == 24 and len(c.get("expansionPassages") or []) >= 3 for c in sym_nov["chapters"])

        # Prompt the Story-Time Graph & verify structured mutations + Undo
        _, directed = _post_json(
            base,
            "/api/novel/direct-graph",
            {
                "novelId": sym_nov["id"],
                "scope": "chapter",
                "chapterIndices": [1],
                "prompt": "Stretch to 30 pages with a crowded salon dinner set-piece, a nosy visiting notary cameo, and a recurring coal smoke scent motif",
                "provider": "instant",
            },
        )
        assert directed["ok"] is True and len(directed["graphDiff"]) >= 2
        assert directed["novel"]["chapters"][1]["targetPages"] == 30
        assert len(directed["novel"]["orbitingCast"]) > len(sym_nov["orbitingCast"])
        assert len(directed["novel"]["livingMotifs"]) > len(sym_nov["livingMotifs"])

        _, undone = _post_json(base, "/api/novel/graph-undo", {"novelId": sym_nov["id"]})
        assert undone["ok"] is True and undone["novel"]["chapters"][1]["targetPages"] == 24

        # Direct manual chapter plan update + live pacingProfile switch
        _, planned = _post_json(
            base,
            "/api/novel/update-chapter-plan",
            {"novelId": sym_nov["id"], "chapterIndex": 0, "targetPages": 28, "pacingProfile": "slow_burn", "addExpansion": {"kind": "embedded_artifact", "label": "Forged Survey Page"}},
        )
        assert planned["ok"] is True and planned["novel"]["chapters"][0]["targetPages"] == 28
        assert planned["novel"]["pacingPlan"]["resolvedProfile"] == "slow_burn"
        assert planned["novel"]["pacingPlan"]["maxOpeningCast"] == 1

        # Weave streaming segment 0 (verifying interleaved expansion scenes + Curtain-Raise Page 1 cap <= 1 character!)
        _, seg0 = _post_json(
            base,
            "/api/novel/weave-segment",
            {"novelId": sym_nov["id"], "chapterIndex": 0, "segmentIndex": 0, "provider": "instant", "resetChapter": True},
        )
        assert seg0["ok"] is True and seg0["segmentIndex"] == 0 and seg0["segmentsTotal"] >= 7
        p0_brief = seg0["chapter"]["blueprint"]["scenes"][0].get("pacingBrief") or {}
        assert len(p0_brief.get("allowedCast") or []) == 1 and len(p0_brief.get("withheldCast") or []) >= 1
        assert seg0["chapter"]["wovenStory"]["wordCount"] > 0

        # Weave the embedded artifact / footnote chapter and verify DOCX/PDF/EPUB export with artifacts & footnotes
        _, ch_art = _post_json(
            base,
            "/api/novel/weave-chapter",
            {"novelId": sym_nov["id"], "chapterIndex": 1, "provider": "instant"},
        )
        assert ch_art["ok"] is True and ch_art["chapter"]["wovenStory"]["wordCount"] > 0

        # 22b. Verify v4.2: Prompt-a-Style, Voice Audition Booth, Global Cast Rename + Dialogue Fingerprint, Novel Audit Radar + Blindfold Test + Surgical Polish
        _, pv = _post_json(
            base,
            "/api/voice/from-prompt",
            {
                "name": "E2E Lisbon Proust-Noir",
                "stylePrompt": "Proustian sensory memory blended with dry Nabokovian wit and clipped dialogue.",
                "provider": "instant",
            },
        )
        assert pv["ok"] is True and pv["voice"]["custom"] is True and pv["voice"]["prompted"] is True
        pvid = pv["voice"]["id"]

        _, aud_res = _post_json(
            base,
            "/api/voice/audition",
            {
                "voiceIds": [pvid, "rain_noir", "witty_satire"],
                "scenePrompt": "Rain ticks against glazed tiles as a map restorer spots a 1949 watermark.",
                "tweakNote": "20% drier",
                "provider": "instant",
            },
        )
        assert aud_res["ok"] is True and len(aud_res["snippets"]) == 3

        _, locked_v = _post_json(base, "/api/novel/set-voice", {"novelId": sym_nov["id"], "styleId": pvid})
        assert locked_v["ok"] is True and locked_v["novel"]["styleId"] == pvid
        _post_json(base, "/api/voice/delete", {"voiceId": pvid})

        first_ag = sym_nov["macroWorld"]["initialState"]["agents"][0]
        _, rr_names = _post_json(base, "/api/novel/reroll-name", {"novelId": sym_nov["id"], "kind": "agent"})
        assert rr_names["ok"] is True and len(rr_names["candidates"]) >= 3
        _, ren = _post_json(
            base,
            "/api/novel/rename",
            {
                "novelId": sym_nov["id"],
                "kind": "agent",
                "targetId": first_ag["id"],
                "newName": "Mafalda Correia",
                "sentenceLength": "short & clipped",
                "formality": "dry & guarded",
                "replaceInProse": True,
            },
        )
        assert ren["ok"] is True and ren["novel"]["macroWorld"]["initialState"]["agents"][0]["name"] == "Mafalda Correia"
        assert ren["novel"]["macroWorld"]["characterVoices"][first_ag["id"]]["sentenceLength"] == "short & clipped"

        _, n_aud = _post_json(base, "/api/novel/audit", {"novelId": sym_nov["id"], "provider": "instant"})
        assert n_aud["ok"] is True and "blindfoldTest" in n_aud["audit"] and n_aud["audit"]["paragraphsScanned"] >= 2

        _, pol = _post_json(
            base,
            "/api/novel/polish-flag",
            {
                "novelId": sym_nov["id"],
                "chapterIndex": 1,
                "segmentIndex": 0,
                "paragraphIndex": 0,
                "issueDesc": "Vary repeated phrase",
                "provider": "instant",
            },
        )
        assert pol["ok"] is True and len(pol["rewritten"]) > 0

        for fmt, magic_b in [("docx", b"PK"), ("pdf", b"%PDF-1.4"), ("epub", b"PK")]:
            req_v4 = urllib.request.Request(
                f"{base}/api/novel/export",
                data=json.dumps({"novelId": sym_nov["id"], "format": fmt}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with _opener().open(req_v4, timeout=15) as r:
                assert r.status == 200 and r.read().startswith(magic_b)

        _post_json(base, "/api/novel/delete", {"novelId": sym_nov["id"]})

        status, n_spun = _post_json(
            base,
            "/api/novel/spin-up",
            {
                "blurb": n_rand["blurb"],
                "options": {
                    "macroTopology": "scheherazade",
                    "waveform": "breather",
                    "chapterCount": 4,
                    "chaos": 55,
                    "multiMedium": True,
                    "enableUnreliable": True,
                    "enableOffscreen": True,
                },
                "provider": "instant",
            },
        )
        assert status == 200 and n_spun["ok"] is True
        nov = n_spun["novel"]
        nid = nov["id"]
        assert len(nov["chapters"]) == 4
        assert len(nov["echoLedger"]) >= 2
        assert any(c.get("unreliableDiff", {}) and c["unreliableDiff"].get("enabled") for c in nov["chapters"])
        assert any(c.get("medium") == "screenplay" for c in nov["chapters"])

        # Corkboard lock, reroll, weave, retro-seed, title, export & cleanup
        _, locked = _post_json(base, "/api/novel/lock-chapter", {"novelId": nid, "chapterIndex": 0})
        assert locked["novel"]["chapters"][0]["locked"] is True
        _, rerolled = _post_json(
            base,
            "/api/novel/reroll-chapter",
            {"novelId": nid, "chapterIndex": 1, "lens": "farce", "nudgeBlurb": "Force a quiet meal and comic misread"},
        )
        assert rerolled["novel"]["chapters"][1]["lens"] == "farce"

        _, woven_ch = _post_json(
            base,
            "/api/novel/weave-chapter",
            {"novelId": nid, "chapterIndex": 0, "provider": "instant", "maxSegments": 2},
        )
        assert woven_ch["ok"] is True and woven_ch["chapter"]["wovenStory"]["wordCount"] > 0

        _, retro = _post_json(base, "/api/novel/retro-seed", {"novelId": nid, "apply": True, "provider": "instant"})
        assert retro["ok"] is True and len(retro["retroSeeds"]) >= 2

        _, nt = _post_json(base, "/api/novel/title", {"novelId": nid, "title": "The Observatory of Borrowed Tales"})
        assert nt["novel"]["title"] == "The Observatory of Borrowed Tales"

        for fmt, magic_b in [("docx", b"PK"), ("pdf", b"%PDF-1.4"), ("epub", b"PK"), ("md", b"# The Observatory")]:
            req_n = urllib.request.Request(
                f"{base}/api/novel/export",
                data=json.dumps({"novelId": nid, "format": fmt}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with _opener().open(req_n, timeout=15) as r:
                assert r.status == 200
                assert r.read().startswith(magic_b)

        _post_json(base, "/api/novel/delete", {"novelId": nid})
        print("[PASS] v3 Fractal Novel Engine (8 Macro-Topologies incl. Symphonic Threads, Unified Voice, Streaming Segment Weave, Corkboard, Unreliable Diff, Echo Ledger, Retro-Seeding, DOCX/PDF/EPUB/MD) verified")

    finally:
        httpd.shutdown()
        httpd.server_close()


if __name__ == "__main__":
    test_zero_sorrys()
    test_http_e2e()
    print("\nALL WONDER ENGINE E2E TESTS PASSED!")
