"""Zero-dependency EPUB 3 (.epub) and Trade-Paperback PDF (.pdf) book exporters for WonderSlop.

Both exporters honor the user's exact section-break layout:
  - `continuous` (0 chapter breaks — seamless literary short story)
  - `auto` / `manual` with `ornament` (`* * *`), `roman` (`I · II · III`), or `titled` breaks.
"""

from __future__ import annotations

import html
import io
import json
import uuid
import zipfile
from typing import Any, Dict, List, Optional, Tuple


def _roman(num: int) -> str:
    vals = [(10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = []
    n = max(1, num)
    for v, sym in vals:
        while n >= v:
            out.append(sym)
            n -= v
    return "".join(out)


def _resolve_layout(
    story: Dict[str, Any],
    section_mode: Optional[str] = None,
    break_style: Optional[str] = None,
    section_breaks: Optional[List[int]] = None,
) -> Tuple[str, str, set]:
    mode = section_mode or story.get("sectionMode", "continuous")
    bstyle = break_style or story.get("breakStyle", "ornament")
    breaks = set(section_breaks if section_breaks is not None else story.get("sectionBreaks", []))
    if mode == "continuous":
        breaks = set()
    return mode, bstyle, breaks


# ============================================================================
# 1. EPUB 3 EXPORTER (Valid Apple Books / Kindle / Calibre .epub via zipfile)
# ============================================================================

EPUB_CSS = """\
body {
  font-family: Georgia, "Iowan Old Style", "Palatino Linotype", serif;
  line-height: 1.65;
  margin: 1.2em 1.4em;
  color: #1c1917;
}
header.title-page {
  text-align: center;
  margin: 2.5em 0 3em;
  padding-bottom: 1.5em;
  border-bottom: 1px solid #d6cdc0;
}
h1.book-title {
  font-size: 1.9em;
  margin: 0 0 0.35em;
  letter-spacing: 0.02em;
}
p.book-subtitle {
  font-style: italic;
  font-size: 0.95em;
  color: #57534e;
  text-indent: 0;
  margin: 0 0 0.8em;
}
p.colophon {
  font-family: monospace;
  font-size: 0.72em;
  color: #78716c;
  text-indent: 0;
}
p {
  margin: 0 0 0.7em;
  text-indent: 1.4em;
}
p.no-indent {
  text-indent: 0;
}
div.dinkus {
  text-align: center;
  letter-spacing: 0.5em;
  margin: 1.8em 0 1.4em;
  color: #57534e;
}
h2.roman-head {
  text-align: center;
  font-size: 1.05em;
  letter-spacing: 0.25em;
  margin: 2em 0 1em;
}
h2.titled-head {
  font-size: 1.25em;
  margin: 1.8em 0 0.8em;
}
"""


def build_epub_bytes(
    story: Dict[str, Any],
    section_mode: Optional[str] = None,
    break_style: Optional[str] = None,
    section_breaks: Optional[List[int]] = None,
) -> bytes:
    mode, bstyle, breaks = _resolve_layout(story, section_mode, break_style, section_breaks)
    title = str(story.get("title") or "Untitled WonderSlop Story")
    subtitle = str(story.get("subtitle") or "")
    badges = " · ".join(story.get("badges", ["LEAN VERIFIED"]))
    word_count = int(story.get("wordCount") or 0)
    book_pages = story.get("bookPages") or round(word_count / 275.0, 1)
    book_uid = f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_DNS, title + str(word_count))}"

    body_parts: List[str] = [
        '<header class="title-page">',
        f'  <h1 class="book-title">{html.escape(title)}</h1>',
    ]
    if subtitle:
        body_parts.append(f'  <p class="book-subtitle">{html.escape(subtitle)}</p>')
    body_parts.append(
        f'  <p class="colophon">WonderSlop · Lean 4 Verified ({html.escape(badges)}) · {word_count:,} words (~{book_pages} pp)</p>'
    )
    body_parts.append("</header>")

    chapters = story.get("chapters", [])
    sec_num = 1
    for idx, ch in enumerate(chapters):
        is_break = idx > 0 and idx in breaks
        starts_section = idx == 0 or is_break

        if idx == 0 and mode != "continuous" and len(breaks) > 0:
            if bstyle == "roman":
                body_parts.append('<h2 class="roman-head">I</h2>')
            elif bstyle == "titled":
                body_parts.append(f'<h2 class="titled-head">{html.escape(str(ch.get("title", "")))}</h2>')
        elif is_break:
            sec_num += 1
            if bstyle == "roman":
                body_parts.append(f'<h2 class="roman-head">{_roman(sec_num)}</h2>')
            elif bstyle == "titled":
                body_parts.append(f'<h2 class="titled-head">{html.escape(str(ch.get("title", "")))}</h2>')
            else:
                body_parts.append('<div class="dinkus">* * *</div>')

        for p_idx, para in enumerate(ch.get("paragraphs", [])):
            cls = ' class="no-indent"' if (starts_section and p_idx == 0) else ""
            body_parts.append(f"<p{cls}>{html.escape(str(para))}</p>")

    story_xhtml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en" lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>{html.escape(title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
{chr(10).join(body_parts)}
</body>
</html>
"""

    nav_xhtml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>Contents</title>
</head>
<body>
  <nav epub:type="toc" id="toc">
    <h1>Contents</h1>
    <ol>
      <li><a href="story.xhtml">{html.escape(title)}</a></li>
    </ol>
  </nav>
</body>
</html>
"""

    toc_ncx = f"""<?xml version="1.0" encoding="UTF-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
  <head>
    <meta name="dtb:uid" content="{book_uid}"/>
    <meta name="dtb:depth" content="1"/>
  </head>
  <docTitle><text>{html.escape(title)}</text></docTitle>
  <navMap>
    <navPoint id="navPoint-1" playOrder="1">
      <navLabel><text>{html.escape(title)}</text></navLabel>
      <content src="story.xhtml"/>
    </navPoint>
  </navMap>
</ncx>
"""

    content_opf = f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="BookId">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="BookId">{book_uid}</dc:identifier>
    <dc:title>{html.escape(title)}</dc:title>
    <dc:creator>WonderSlop (Lean 4 Formal Narrative Engine)</dc:creator>
    <dc:language>en</dc:language>
    <meta property="dcterms:modified">2026-12-15T00:00:00Z</meta>
  </metadata>
  <manifest>
    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
    <item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>
    <item id="css" href="style.css" media-type="text/css"/>
    <item id="story" href="story.xhtml" media-type="application/xhtml+xml"/>
  </manifest>
  <spine toc="ncx">
    <itemref idref="story"/>
  </spine>
</package>
"""

    container_xml = """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
"""

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        # EPUB spec: mimetype MUST be first and stored uncompressed
        zf.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr("META-INF/container.xml", container_xml, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/content.opf", content_opf, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/nav.xhtml", nav_xhtml, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/toc.ncx", toc_ncx, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/style.css", EPUB_CSS, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/story.xhtml", story_xhtml, compress_type=zipfile.ZIP_DEFLATED)
    return buf.getvalue()


# ============================================================================
# 2. ZERO-DEPENDENCY TRADE-PAPERBACK (6×9 in) PDF 1.4 BOOK GENERATOR
# ============================================================================

# WinAnsi character-safe conversion so em-dashes, curly quotes, accented letters render crisply in PDF
_PDF_CHAR_FALLBACKS = {
    "\u2014": "\x97",  # em-dash —
    "\u2013": "\x96",  # en-dash –
    "\u2018": "\x91",  # ‘
    "\u2019": "\x92",  # ’
    "\u201c": "\x93",  # “
    "\u201d": "\x94",  # ”
    "\u2026": "\x85",  # …
    "\u00ab": "\xab",  # «
    "\u00bb": "\xbb",  # »
    "\u2022": "\x95",  # •
    "\u00b7": "\xb7",  # ·
    "\u22a2": "|-",    # ⊢
    "\u2766": "*",     # ❦
    "\u2726": "*",     # ✦
}


def _to_winansi_bytes(text: str) -> bytes:
    out = bytearray()
    for ch in text:
        if ch in _PDF_CHAR_FALLBACKS:
            val = _PDF_CHAR_FALLBACKS[ch]
            for c2 in val:
                out.append(ord(c2) & 0xFF)
        else:
            try:
                out.extend(ch.encode("cp1252"))
            except UnicodeEncodeError:
                out.extend(b"?")
    return bytes(out)


def _pdf_escape(text: str) -> bytes:
    raw = _to_winansi_bytes(text)
    escaped = bytearray()
    for b in raw:
        if b in (ord("\\"), ord("("), ord(")")):
            escaped.append(ord("\\"))
        escaped.append(b)
    return bytes(escaped)


def _approx_width(text: str, font_size: float) -> float:
    """Accurate proportional width approximation for PDF Times-Roman."""
    total = 0.0
    for ch in text:
        if ch in "ilIj.,;:'|!()[] ":
            total += 0.28
        elif ch in "ftJr-":
            total += 0.34
        elif ch in "mwMW\u2014":
            total += 0.78
        elif ch.isupper():
            total += 0.66
        else:
            total += 0.48
    return total * font_size


def _wrap_text(text: str, max_width: float, font_size: float, first_indent: float = 0.0) -> List[Tuple[str, float]]:
    words = text.split()
    if not words:
        return []
    lines: List[Tuple[str, float]] = []
    cur: List[str] = []
    indent = first_indent
    cur_w = 0.0
    space_w = 0.27 * font_size

    for w in words:
        ww = _approx_width(w, font_size)
        limit = max_width - indent
        if cur and (cur_w + space_w + ww) > limit:
            lines.append((" ".join(cur), indent))
            cur = [w]
            indent = 0.0
            cur_w = ww
        else:
            cur.append(w)
            cur_w = ww if len(cur) == 1 else (cur_w + space_w + ww)
    if cur:
        lines.append((" ".join(cur), indent))
    return lines


def build_pdf_bytes(
    story: Dict[str, Any],
    section_mode: Optional[str] = None,
    break_style: Optional[str] = None,
    section_breaks: Optional[List[int]] = None,
) -> bytes:
    """Generates a real, multi-page 6×9" trade-paperback PDF 1.4 file using native Times-Roman fonts."""
    mode, bstyle, breaks = _resolve_layout(story, section_mode, break_style, section_breaks)
    title = str(story.get("title") or "Untitled WonderSlop Story")
    subtitle = str(story.get("subtitle") or "")
    badges = " · ".join(story.get("badges", ["LEAN VERIFIED"]))
    word_count = int(story.get("wordCount") or 0)
    book_pages = story.get("bookPages") or round(word_count / 275.0, 1)

    # 6 × 9 inch trade paperback trim size (432 × 648 pt)
    PAGE_W = 432.0
    PAGE_H = 648.0
    MARGIN_X = 56.0
    MARGIN_TOP = 64.0
    MARGIN_BOT = 58.0
    TEXT_W = PAGE_W - 2 * MARGIN_X

    BODY_SIZE = 10.8
    BODY_LEAD = 15.8

    pages: List[List[bytes]] = []
    cur_cmds: List[bytes] = []
    y = PAGE_H - MARGIN_TOP

    def emit_line(font: str, size: float, x: float, y_pos: float, text: str) -> None:
        cmd = b"BT /" + font.encode() + f" {size:.1f} Tf {x:.2f} {y_pos:.2f} Td (".encode() + _pdf_escape(text) + b") Tj ET\n"
        cur_cmds.append(cmd)

    def emit_centered(font: str, size: float, y_pos: float, text: str) -> None:
        w = _approx_width(text, size)
        x = max(MARGIN_X, (PAGE_W - w) / 2.0)
        emit_line(font, size, x, y_pos, text)

    def flush_page() -> None:
        nonlocal cur_cmds, y
        page_num = len(pages) + 1
        # Running header on pages >= 2 and centered page number at bottom
        if page_num >= 2:
            emit_centered("F3", 8.2, PAGE_H - 36.0, title)
        emit_centered("F1", 8.8, 30.0, str(page_num))
        pages.append(cur_cmds)
        cur_cmds = []
        y = PAGE_H - MARGIN_TOP

    def ensure_space(needed: float) -> None:
        if y - needed < MARGIN_BOT:
            flush_page()

    # Title Header on Page 1
    y -= 18.0
    for line, _ in _wrap_text(title, TEXT_W, 20.0):
        emit_centered("F2", 20.0, y, line)
        y -= 25.0
    if subtitle:
        y -= 2.0
        for line, _ in _wrap_text(subtitle, TEXT_W, 10.0):
            emit_centered("F3", 10.0, y, line)
            y -= 14.0
    y -= 6.0
    emit_centered("F4", 7.6, y, f"WonderSlop | Lean 4 Verified ({badges}) | {word_count:,} words (~{book_pages} pp)")
    y -= 14.0
    # Thin horizontal rule
    cur_cmds.append(f"0.6 w {MARGIN_X + 40:.1f} {y:.1f} m {PAGE_W - MARGIN_X - 40:.1f} {y:.1f} l S\n".encode())
    y -= 28.0

    chapters = story.get("chapters", [])
    sec_num = 1
    for idx, ch in enumerate(chapters):
        is_break = idx > 0 and idx in breaks
        starts_section = idx == 0 or is_break

        if idx == 0 and mode != "continuous" and len(breaks) > 0:
            if bstyle == "roman":
                ensure_space(32.0)
                emit_centered("F2", 12.0, y, "I")
                y -= 22.0
            elif bstyle == "titled":
                ensure_space(34.0)
                emit_line("F2", 13.0, MARGIN_X, y, str(ch.get("title", "")))
                y -= 22.0
        elif is_break:
            sec_num += 1
            ensure_space(42.0)
            y -= 10.0
            if bstyle == "roman":
                emit_centered("F2", 12.0, y, _roman(sec_num))
                y -= 22.0
            elif bstyle == "titled":
                emit_line("F2", 13.0, MARGIN_X, y, str(ch.get("title", "")))
                y -= 22.0
            else:
                emit_centered("F1", 12.0, y, "*   *   *")
                y -= 22.0

        for p_idx, para in enumerate(ch.get("paragraphs", [])):
            first_indent = 0.0 if (starts_section and p_idx == 0) else 16.0
            wrapped = _wrap_text(str(para), TEXT_W, BODY_SIZE, first_indent=first_indent)
            for l_text, l_indent in wrapped:
                ensure_space(BODY_LEAD)
                emit_line("F1", BODY_SIZE, MARGIN_X + l_indent, y, l_text)
                y -= BODY_LEAD
            y -= 5.0  # slight paragraph breath

    if cur_cmds or not pages:
        flush_page()

    # Assemble clean PDF 1.4 binary with cross-reference table
    # Objects:
    # 1: Catalog, 2: Pages, 3: F1 Times-Roman, 4: F2 Times-Bold, 5: F3 Times-Italic, 6: F4 Courier
    # Then for each page i: content stream obj (7 + 2*i), page obj (8 + 2*i)
    objects: List[bytes] = []
    page_obj_ids = [8 + 2 * i for i in range(len(pages))]
    kids_str = " ".join(f"{pid} 0 R" for pid in page_obj_ids)

    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(f"<< /Type /Pages /Kids [{kids_str}] /Count {len(pages)} >>".encode())
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Times-Roman /Encoding /WinAnsiEncoding >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Times-Bold /Encoding /WinAnsiEncoding >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Times-Italic /Encoding /WinAnsiEncoding >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>")

    for i, cmds in enumerate(pages):
        stream = b"".join(cmds)
        content_id = 7 + 2 * i
        objects.append(
            f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"endstream"
        )
        objects.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_W:.0f} {PAGE_H:.0f}] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R /F3 5 0 R /F4 6 0 R >> >> "
            f"/Contents {content_id} 0 R >>".encode()
        )

    out = io.BytesIO()
    out.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: List[int] = [0]
    for obj_num, body in enumerate(objects, start=1):
        offsets.append(out.tell())
        out.write(f"{obj_num} 0 obj\n".encode())
        out.write(body)
        out.write(b"\nendobj\n")

    xref_pos = out.tell()
    out.write(f"xref\n0 {len(objects) + 1}\n".encode())
    out.write(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        out.write(f"{off:010d} 00000 n \n".encode())
    out.write(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode()
    )
    return out.getvalue()


# ============================================================================
# 3. SPLIT-TIMELINE / PARALLEL-ENDING ANTHOLOGY EXPORTERS (PDF / EPUB / HTML)
# ============================================================================

def build_anthology_html(
    world_name: str,
    premise: str,
    branches: List[Dict[str, Any]],
) -> bytes:
    """Generates a self-contained, zero-dependency interactive 'Choose-Your-Twist' HTML reader
    allowing readers to explore multiple Lean-verified alternate endings of the same premise."""
    safe_world = html.escape(world_name or "WonderSlop Parallel Anthology")
    safe_premise = html.escape(premise or "")
    branches_json = json.dumps(branches, ensure_ascii=False).replace("</", "<\\/")

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{safe_world} — Parallel-Ending Anthology</title>
  <style>
    body {{
      background: #f8f3e8; color: #1e1b18;
      font-family: "Iowan Old Style", Georgia, serif;
      margin: 0; padding: 36px 20px 64px;
      line-height: 1.75;
    }}
    .wrap {{ max-width: 720px; margin: 0 auto; }}
    header {{ text-align: center; padding-bottom: 24px; border-bottom: 1px solid #d5c7b0; margin-bottom: 28px; }}
    h1 {{ font-size: 32px; margin: 0 0 8px; }}
    .premise {{ font-style: italic; color: #57534e; font-size: 15px; }}
    .fork-bar {{ display: flex; flex-wrap: wrap; gap: 10px; justify-content: center; margin: 22px 0 28px; }}
    .fork-btn {{
      font-family: -apple-system, BlinkMacSystemFont, sans-serif;
      font-size: 13px; font-weight: 600;
      padding: 10px 16px; border-radius: 999px;
      border: 1px solid #b79662; background: #fffdf7; color: #3f3121;
      cursor: pointer; transition: all 0.15s ease;
    }}
    .fork-btn.active {{ background: #3f3121; color: #fdf8ee; border-color: #3f3121; }}
    .meta {{ font-family: monospace; font-size: 11px; color: #78716c; text-align: center; margin-bottom: 18px; }}
    p {{ font-size: 17px; margin: 0 0 14px; text-indent: 1.5em; }}
    p.first {{ text-indent: 0; }}
    p.first::first-letter {{ font-size: 3em; float: left; line-height: 0.82; padding-right: 8px; color: #7c2d12; font-weight: 700; }}
    .dinkus {{ text-align: center; letter-spacing: 0.55em; margin: 22px 0; color: #78716c; }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div style="font-family:monospace;font-size:11px;letter-spacing:0.12em;color:#78716c">WONDERSLOP · PARALLEL-TIMELINE EDITION</div>
      <h1>{safe_world}</h1>
      <div class="premise">{safe_premise}</div>
      <div id="forkBar" class="fork-bar"></div>
    </header>
    <div id="branchMeta" class="meta"></div>
    <article id="reader"></article>
  </div>
  <script>
    const BRANCHES = {branches_json};
    let activeIdx = 0;
    function render() {{
      const bar = document.getElementById("forkBar");
      bar.innerHTML = BRANCHES.map((b, i) =>
        `<button class="fork-btn ${{i === activeIdx ? 'active' : ''}}" onclick="pick(${{i}})">Timeline ${{i + 1}}: ${{b.title || 'Alternate Path'}}</button>`
      ).join("");
      const cur = BRANCHES[activeIdx] || {{}};
      document.getElementById("branchMeta").textContent =
        `${{cur.archetype || ''}} · ${{(cur.badges || ['LEAN VERIFIED']).join(' · ')}} · ${{cur.wordCount || 0}} words`;
      const parts = [];
      (cur.chapters || []).forEach((ch, idx) => {{
        if (idx > 0 && cur.sectionMode !== "continuous" && (cur.sectionBreaks || []).includes(idx)) {{
          parts.push('<div class="dinkus">* * *</div>');
        }}
        (ch.paragraphs || []).forEach((p, pi) => {{
          const cls = (idx === 0 && pi === 0) ? ' class="first"' : '';
          parts.push(`<p${{cls}}>${{p.replace(/&/g,'&amp;').replace(/</g,'&lt;')}}</p>`);
        }});
      }});
      document.getElementById("reader").innerHTML = parts.join("");
    }}
    window.pick = (i) => {{ activeIdx = i; render(); window.scrollTo({{ top: 0, behavior: 'smooth' }}); }};
    render();
  </script>
</body>
</html>
"""
    return doc.encode("utf-8")


def _merge_branches_into_combined_story(world_name: str, branches: List[Dict[str, Any]]) -> Tuple[Dict[str, Any], List[int]]:
    """Combines multiple parallel branches into a single structured story object with titled section breaks
    between each Timeline for unified PDF / EPUB chapbook export."""
    combined_chapters: List[Dict[str, Any]] = []
    breaks: List[int] = []
    total_words = 0
    for b_idx, b in enumerate(branches):
        if b_idx > 0:
            breaks.append(len(combined_chapters))
        t_label = f"Timeline {_roman(b_idx + 1)}: {b.get('title', 'Alternate Ending')}"
        b_paras: List[str] = []
        for ch in b.get("chapters", []):
            b_paras.extend(ch.get("paragraphs", []))
        wc = len(" ".join(b_paras).split())
        total_words += wc
        combined_chapters.append(
            {
                "index": b_idx,
                "beatStep": 0,
                "title": t_label,
                "paragraphs": b_paras or ["(Timeline not yet woven — weave this plot branch first to include its full prose.)"],
            }
        )
    merged = {
        "title": f"{world_name} — Split-Timeline Anthology",
        "subtitle": f"{len(branches)} Lean 4 Verified Alternate Endings",
        "badges": ["LEAN VERIFIED", f"{len(branches)} PARALLEL TIMELINES"],
        "wordCount": total_words,
        "bookPages": round(total_words / 275.0, 1),
        "chapters": combined_chapters,
    }
    return merged, breaks


def build_anthology_export(
    world_name: str,
    premise: str,
    branches: List[Dict[str, Any]],
    fmt: str = "html",
) -> Tuple[bytes, str, str]:
    """Exports 2+ parallel Lean branches as interactive `html`, `pdf` chapbook, or `epub` anthology."""
    if not branches:
        raise ValueError("Provide at least 1 timeline branch to export an anthology.")
    slug = "".join(c if c.isalnum() or c in "-_" else "-" for c in world_name.lower()).strip("-") or "anthology"
    fmt_l = fmt.lower().strip()
    if fmt_l == "html":
        return build_anthology_html(world_name, premise, branches), "text/html; charset=utf-8", f"{slug}-anthology.html"
    merged, breaks = _merge_branches_into_combined_story(world_name, branches)
    if fmt_l == "pdf":
        return build_pdf_bytes(merged, section_mode="manual", break_style="titled", section_breaks=breaks), "application/pdf", f"{slug}-anthology.pdf"
    if fmt_l == "epub":
        return build_epub_bytes(merged, section_mode="manual", break_style="titled", section_breaks=breaks), "application/epub+zip", f"{slug}-anthology.epub"
    raise ValueError(f"Unsupported anthology format: {fmt}")
