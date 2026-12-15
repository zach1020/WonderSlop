"""Zero-dependency EPUB 3 (.epub) and Trade-Paperback PDF (.pdf) book exporters for WonderSlop.

Both exporters honor the user's exact section-break layout:
  - `continuous` (0 chapter breaks — seamless literary short story)
  - `auto` / `manual` with `ornament` (`* * *`), `roman` (`I · II · III`), or `titled` breaks.
"""

from __future__ import annotations

import html
import io
import json
import re
import time
import uuid
import zipfile
from xml.sax.saxutils import escape as xml_escape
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
blockquote.artifact {
  margin: 1em 1.4em;
  padding: 0.6em 1em;
  border-left: 2px solid #8a6d3b;
  font-style: italic;
  font-size: 0.94em;
  color: #3a332b;
  background: #f5efe2;
}
aside.archivist-note {
  margin: 0.9em 0 1.2em;
  padding: 0.55em 0.9em;
  border-top: 1px solid #c9beaa;
  font-size: 0.84em;
  font-style: italic;
  color: #57534e;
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
            p_str = str(para).strip()
            if p_str.startswith(">"):
                body_parts.append(f'<blockquote class="artifact">{html.escape(p_str.lstrip(">").strip())}</blockquote>')
            elif p_str.startswith("[Archivist's Note:") or p_str.startswith("[Editor's Note:"):
                body_parts.append(f'<aside class="archivist-note">{html.escape(p_str)}</aside>')
            else:
                cls = ' class="no-indent"' if (starts_section and p_idx == 0) else ""
                body_parts.append(f"<p{cls}>{html.escape(p_str)}</p>")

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
    """Generates a real, multi-page PDF 1.4 file (Courier 12pt US Letter for screenplays; 6×9" trade paperback for fiction)."""
    if str(story.get("medium") or "").lower() == "screenplay":
        return build_screenplay_pdf_bytes(story)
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
            p_str = str(para).strip()
            if p_str.startswith(">"):
                art_txt = p_str.lstrip(">").strip()
                wrapped = _wrap_text(art_txt, TEXT_W - 36.0, BODY_SIZE - 0.6, first_indent=0.0)
                y -= 4.0
                for l_text, l_indent in wrapped:
                    ensure_space(BODY_LEAD - 1.2)
                    emit_line("F3", BODY_SIZE - 0.6, MARGIN_X + 22.0 + l_indent, y, l_text)
                    y -= (BODY_LEAD - 1.2)
                y -= 6.0
            elif p_str.startswith("[Archivist's Note:") or p_str.startswith("[Editor's Note:"):
                y -= 6.0
                ensure_space(BODY_LEAD + 6.0)
                cur_cmds.append(f"0.4 w {MARGIN_X:.1f} {y + 6.0:.1f} m {MARGIN_X + 90.0:.1f} {y + 6.0:.1f} l S\n".encode())
                wrapped = _wrap_text(p_str, TEXT_W - 12.0, BODY_SIZE - 1.6, first_indent=0.0)
                for l_text, l_indent in wrapped:
                    ensure_space(BODY_LEAD - 2.6)
                    emit_line("F3", BODY_SIZE - 1.6, MARGIN_X + 6.0 + l_indent, y, l_text)
                    y -= (BODY_LEAD - 2.6)
                y -= 8.0
            else:
                first_indent = 0.0 if (starts_section and p_idx == 0) else 16.0
                wrapped = _wrap_text(p_str, TEXT_W, BODY_SIZE, first_indent=first_indent)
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


# ============================================================================
# 4. FOUNTAIN SCREENPLAY PARSER, .FOUNTAIN EXPORTER & COURIER 12pt SCRIPT PDF
# ============================================================================

_SLUG_RE = re.compile(r"^(INT\.|EXT\.|INT\./EXT\.|EXT\./INT\.|I/E\.|EST\.)", re.IGNORECASE)
_TRANS_RE = re.compile(r"^(CUT TO:|SMASH CUT TO:|MATCH CUT TO:|DISSOLVE TO:|FADE IN:|FADE OUT\.?|CUT TO BLACK\.?|[A-Z0-9\s]+TO:)$")
_CHAR_RE = re.compile(r"^[A-Z][A-Z0-9\s\.\-']{1,38}(\s*\([A-Z\.'\s]+\))?$")


def parse_fountain_elements(story: Dict[str, Any]) -> List[Tuple[str, str]]:
    """Parses chapters/paragraphs of a screenplay story into typed Fountain elements:
    (kind, text) where kind ∈ {'slugline', 'character', 'parenthetical', 'dialogue', 'transition', 'action'}.
    """
    elements: List[Tuple[str, str]] = []
    for ch in story.get("chapters", []):
        for block in ch.get("paragraphs", []):
            raw_lines = [ln.strip() for ln in str(block).splitlines() if ln.strip()]
            if not raw_lines:
                continue
            in_dialogue = False
            for idx, ln in enumerate(raw_lines):
                if _SLUG_RE.match(ln):
                    elements.append(("slugline", ln.upper()))
                    in_dialogue = False
                elif _TRANS_RE.match(ln):
                    elements.append(("transition", ln.upper()))
                    in_dialogue = False
                elif in_dialogue and ln.startswith("(") and ln.endswith(")"):
                    elements.append(("parenthetical", ln))
                elif (
                    not in_dialogue
                    and idx + 1 < len(raw_lines)
                    and _CHAR_RE.match(ln)
                    and not ln.endswith(".")
                    and not ln.startswith("SFX:")
                    and not ln.startswith("INSERT")
                ):
                    elements.append(("character", ln))
                    in_dialogue = True
                elif in_dialogue:
                    elements.append(("dialogue", ln))
                else:
                    elements.append(("action", ln))
    return elements


def build_fountain_bytes(story: Dict[str, Any]) -> bytes:
    """Exports a clean, industry-standard `.fountain` screenplay file (Highland / Final Draft / Fade In ready)."""
    title = str(story.get("title") or "UNTITLED SCREENPLAY")
    subtitle = str(story.get("subtitle") or "")
    badges = ", ".join(story.get("badges", ["LEAN VERIFIED"]))
    draft_date = time.strftime("%Y-%m-%d")

    header = [
        f"Title: {title}",
        "Credit: Written with WonderSlop",
        f"Notes: {subtitle} | {badges}".strip(" |"),
        f"Draft date: {draft_date}",
        "",
        "===",
        "",
    ]
    body_blocks: List[str] = []
    for ch in story.get("chapters", []):
        for p in ch.get("paragraphs", []):
            txt = str(p).strip()
            if txt:
                body_blocks.append(txt)
    return ("\n".join(header) + "\n\n".join(body_blocks) + "\n").encode("utf-8")


def _wrap_mono(text: str, max_chars: int) -> List[str]:
    words = text.split()
    if not words:
        return [""]
    lines: List[str] = []
    cur: List[str] = []
    cur_len = 0
    for w in words:
        add = len(w) + (1 if cur else 0)
        if cur and cur_len + add > max_chars:
            lines.append(" ".join(cur))
            cur = [w]
            cur_len = len(w)
        else:
            cur.append(w)
            cur_len += add
    if cur:
        lines.append(" ".join(cur))
    return lines


def build_screenplay_pdf_bytes(story: Dict[str, Any]) -> bytes:
    """Generates an industry-standard US Letter (8.5×11") Courier 12pt screenplay PDF 1.4."""
    title = str(story.get("title") or "UNTITLED SCREENPLAY").upper()
    subtitle = str(story.get("subtitle") or "")
    badges = " · ".join(story.get("badges", ["LEAN VERIFIED"]))
    word_count = int(story.get("wordCount") or 0)

    PAGE_W = 612.0   # 8.5 in
    PAGE_H = 792.0   # 11.0 in
    MARGIN_TOP = 72.0
    MARGIN_BOT = 72.0
    FONT_SIZE = 12.0
    LEAD = 13.5
    CHAR_W = 7.2     # Courier 12pt = 10 CPI = 7.2 pt/char

    X_ACTION = 108.0     # 1.5 in
    X_DIALOGUE = 180.0   # 2.5 in
    X_PAREN = 223.0      # 3.1 in
    X_CHAR = 266.0       # 3.7 in
    X_RIGHT = 540.0      # 7.5 in (1.0 in right margin)

    pages: List[List[bytes]] = []
    cur_cmds: List[bytes] = []

    def emit(font: str, size: float, x: float, y_pos: float, text: str) -> None:
        cmd = b"BT /" + font.encode() + f" {size:.1f} Tf {x:.2f} {y_pos:.2f} Td (".encode() + _pdf_escape(text) + b") Tj ET\n"
        cur_cmds.append(cmd)

    # Page 1: Clean Hollywood Title Page
    ty = 470.0
    for ln in _wrap_mono(title, 44):
        x = max(72.0, (PAGE_W - len(ln) * CHAR_W) / 2.0)
        emit("F2", 14.0, x, ty, ln)
        ty -= 20.0
    ty -= 18.0
    for ln in ["Written with WonderSlop", subtitle, f"Lean 4 Verified ({badges}) | {word_count:,} words"]:
        if not ln:
            continue
        for sub in _wrap_mono(ln, 52):
            x = max(72.0, (PAGE_W - len(sub) * 6.0) / 2.0)
            emit("F1", 10.0, x, ty, sub)
            ty -= 15.0
    pages.append(cur_cmds)
    cur_cmds = []

    y = PAGE_H - MARGIN_TOP
    script_page_num = 1

    def flush_script_page() -> None:
        nonlocal cur_cmds, y, script_page_num
        if script_page_num >= 2:
            p_str = f"{script_page_num}."
            emit("F1", 12.0, X_RIGHT - len(p_str) * CHAR_W, PAGE_H - 36.0, p_str)
        pages.append(cur_cmds)
        cur_cmds = []
        y = PAGE_H - MARGIN_TOP
        script_page_num += 1

    def need(pts: float) -> None:
        if y - pts < MARGIN_BOT:
            flush_script_page()

    elements = parse_fountain_elements(story)
    prev_kind = ""
    for kind, text in elements:
        if kind == "slugline":
            if prev_kind:
                y -= LEAD
            need(LEAD * 3)
            for ln in _wrap_mono(text, 60):
                emit("F2", FONT_SIZE, X_ACTION, y, ln)
                y -= LEAD
            y -= LEAD * 0.5
        elif kind == "character":
            if prev_kind:
                y -= LEAD * 0.65
            need(LEAD * 3)
            emit("F1", FONT_SIZE, X_CHAR, y, text)
            y -= LEAD
        elif kind == "parenthetical":
            for ln in _wrap_mono(text, 28):
                need(LEAD)
                emit("F1", FONT_SIZE, X_PAREN, y, ln)
                y -= LEAD
        elif kind == "dialogue":
            for ln in _wrap_mono(text, 35):
                need(LEAD)
                emit("F1", FONT_SIZE, X_DIALOGUE, y, ln)
                y -= LEAD
        elif kind == "transition":
            y -= LEAD * 0.4
            need(LEAD * 2)
            x = max(X_CHAR, X_RIGHT - len(text) * CHAR_W)
            emit("F1", FONT_SIZE, x, y, text)
            y -= LEAD * 1.4
        else:
            if prev_kind in ("dialogue", "parenthetical", "action"):
                y -= LEAD * 0.6
            for ln in _wrap_mono(text, 60):
                need(LEAD)
                emit("F1", FONT_SIZE, X_ACTION, y, ln)
                y -= LEAD
        prev_kind = kind

    if cur_cmds:
        flush_script_page()

    # Assemble PDF 1.4 with Courier (F1) & Courier-Bold (F2)
    objects: List[bytes] = []
    page_obj_ids = [6 + 2 * i for i in range(len(pages))]
    kids_str = " ".join(f"{pid} 0 R" for pid in page_obj_ids)
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(f"<< /Type /Pages /Kids [{kids_str}] /Count {len(pages)} >>".encode())
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier-Bold /Encoding /WinAnsiEncoding >>")

    for i, cmds in enumerate(pages):
        stream = b"".join(cmds)
        content_id = 5 + 2 * i
        objects.append(f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"endstream")
        objects.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_W:.0f} {PAGE_H:.0f}] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {content_id} 0 R >>".encode()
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
    out.write(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode())
    for off in offsets[1:]:
        out.write(f"{off:010d} 00000 n \n".encode())
    out.write(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode())
    return out.getvalue()


# ============================================================================
# 5. ZERO-DEPENDENCY MICROSOFT WORD (.docx) EXPORTER (Fiction & Screenplay!)
# ============================================================================

def _w_p(
    text: str,
    *,
    font: str = "Georgia",
    size_half_pt: int = 23,
    bold: bool = False,
    italic: bool = False,
    align: str = "left",
    indent_left: int = 0,
    indent_right: int = 0,
    first_line: int = 0,
    space_before: int = 0,
    space_after: int = 120,
    line_spacing: int = 310,
    page_break_before: bool = False,
    color: str = "1C1917",
) -> str:
    ppr_parts = [f'<w:jc w:val="{align}"/>', f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="{line_spacing}" w:lineRule="auto"/>']
    if indent_left or indent_right or first_line:
        ind_attrs = []
        if indent_left:
            ind_attrs.append(f'w:left="{indent_left}"')
        if indent_right:
            ind_attrs.append(f'w:right="{indent_right}"')
        if first_line:
            ind_attrs.append(f'w:firstLine="{first_line}"')
        ppr_parts.append(f"<w:ind {' '.join(ind_attrs)}/>")
    if page_break_before:
        ppr_parts.append("<w:pageBreakBefore/>")

    rpr_parts = [
        f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>',
        f'<w:sz w:val="{size_half_pt}"/>',
        f'<w:szCs w:val="{size_half_pt}"/>',
        f'<w:color w:val="{color}"/>',
    ]
    if bold:
        rpr_parts.append("<w:b/>")
    if italic:
        rpr_parts.append("<w:i/>")

    safe = xml_escape(str(text))
    return (
        "<w:p>"
        f"<w:pPr>{''.join(ppr_parts)}</w:pPr>"
        f"<w:r><w:rPr>{''.join(rpr_parts)}</w:rPr><w:t xml:space=\"preserve\">{safe}</w:t></w:r>"
        "</w:p>"
    )


def build_docx_bytes(
    story: Dict[str, Any],
    section_mode: Optional[str] = None,
    break_style: Optional[str] = None,
    section_breaks: Optional[List[int]] = None,
) -> bytes:
    """Generates a valid, editable Microsoft Word `.docx` (OOXML) file for both prose stories and screenplays."""
    is_screenplay = str(story.get("medium") or "").lower() == "screenplay"
    mode, bstyle, breaks = _resolve_layout(story, section_mode, break_style, section_breaks)
    title = str(story.get("title") or "Untitled WonderSlop Manuscript")
    subtitle = str(story.get("subtitle") or "")
    badges = " · ".join(story.get("badges", ["LEAN VERIFIED"]))
    word_count = int(story.get("wordCount") or 0)
    book_pages = story.get("bookPages") or round(word_count / (190.0 if is_screenplay else 275.0), 1)

    paras_xml: List[str] = []

    if is_screenplay:
        # Authentic editable Courier New 12pt Hollywood Screenplay layout in Word!
        paras_xml.append(_w_p(title.upper(), font="Courier New", size_half_pt=28, bold=True, align="center", space_before=2400, space_after=180))
        if subtitle:
            paras_xml.append(_w_p(subtitle, font="Courier New", size_half_pt=22, align="center", space_after=160, color="57534E"))
        paras_xml.append(_w_p(f"WonderSlop · Lean 4 Verified ({badges}) · {word_count:,} words (~{book_pages} script pp)", font="Courier New", size_half_pt=18, align="center", space_after=240, color="78716C"))

        elements = parse_fountain_elements(story)
        first_elem = True
        for kind, text in elements:
            pb = first_elem
            first_elem = False
            if kind == "slugline":
                paras_xml.append(_w_p(text, font="Courier New", size_half_pt=24, bold=True, space_before=240, space_after=120, line_spacing=240, page_break_before=pb))
            elif kind == "character":
                paras_xml.append(_w_p(text, font="Courier New", size_half_pt=24, indent_left=3168, space_before=180, space_after=0, line_spacing=240, page_break_before=pb))
            elif kind == "parenthetical":
                paras_xml.append(_w_p(text, font="Courier New", size_half_pt=24, indent_left=2304, indent_right=2160, space_before=0, space_after=0, line_spacing=240, page_break_before=pb))
            elif kind == "dialogue":
                paras_xml.append(_w_p(text, font="Courier New", size_half_pt=24, indent_left=1440, indent_right=1800, space_before=0, space_after=60, line_spacing=240, page_break_before=pb))
            elif kind == "transition":
                paras_xml.append(_w_p(text, font="Courier New", size_half_pt=24, align="right", space_before=120, space_after=180, line_spacing=240, page_break_before=pb))
            else:
                paras_xml.append(_w_p(text, font="Courier New", size_half_pt=24, space_before=120, space_after=120, line_spacing=240, page_break_before=pb))
        sect_pr = '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="2160"/></w:sectPr>'
    else:
        # Clean editable Georgia serif literary manuscript in Word!
        paras_xml.append(_w_p(title, font="Georgia", size_half_pt=40, bold=True, align="center", space_before=1200, space_after=120))
        if subtitle:
            paras_xml.append(_w_p(subtitle, font="Georgia", size_half_pt=22, italic=True, align="center", space_after=140, color="57534E"))
        paras_xml.append(_w_p(f"WonderSlop · Lean 4 Verified ({badges}) · {word_count:,} words (~{book_pages} book pp)", font="Courier New", size_half_pt=17, align="center", space_after=480, color="78716C"))

        chapters = story.get("chapters", [])
        sec_num = 1
        for idx, ch in enumerate(chapters):
            is_break = idx > 0 and idx in breaks
            starts_section = idx == 0 or is_break

            if idx == 0 and mode != "continuous" and len(breaks) > 0:
                if bstyle == "roman":
                    paras_xml.append(_w_p("I", font="Georgia", size_half_pt=24, bold=True, align="center", space_before=240, space_after=200))
                elif bstyle == "titled":
                    paras_xml.append(_w_p(str(ch.get("title", "")), font="Georgia", size_half_pt=28, bold=True, space_before=260, space_after=180))
            elif is_break:
                sec_num += 1
                if bstyle == "roman":
                    paras_xml.append(_w_p(_roman(sec_num), font="Georgia", size_half_pt=24, bold=True, align="center", space_before=360, space_after=220))
                elif bstyle == "titled":
                    paras_xml.append(_w_p(str(ch.get("title", "")), font="Georgia", size_half_pt=28, bold=True, space_before=360, space_after=180))
                else:
                    paras_xml.append(_w_p("*   *   *", font="Georgia", size_half_pt=24, align="center", space_before=320, space_after=240, color="57534E"))

            for p_idx, para in enumerate(ch.get("paragraphs", [])):
                p_str = str(para).strip()
                if p_str.startswith(">"):
                    paras_xml.append(
                        _w_p(
                            p_str.lstrip(">").strip(),
                            font="Georgia",
                            size_half_pt=21,
                            italic=True,
                            indent_left=720,
                            indent_right=540,
                            space_before=100,
                            space_after=140,
                            line_spacing=300,
                            color="3A332B",
                        )
                    )
                elif p_str.startswith("[Archivist's Note:") or p_str.startswith("[Editor's Note:"):
                    paras_xml.append(
                        _w_p(
                            p_str,
                            font="Georgia",
                            size_half_pt=19,
                            italic=True,
                            indent_left=360,
                            space_before=120,
                            space_after=180,
                            line_spacing=270,
                            color="57534E",
                        )
                    )
                else:
                    fl = 0 if (starts_section and p_idx == 0) else 420
                    paras_xml.append(_w_p(p_str, font="Georgia", size_half_pt=23, first_line=fl, space_after=140, line_spacing=320))
        sect_pr = '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/></w:sectPr>'

    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{''.join(paras_xml)}{sect_pr}</w:body>"
        "</w:document>"
    )

    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        "</Types>"
    )
    rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        "</Relationships>"
    )

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types.encode("utf-8"))
        zf.writestr("_rels/.rels", rels_xml.encode("utf-8"))
        zf.writestr("word/document.xml", document_xml.encode("utf-8"))
    return buf.getvalue()
