#!/usr/bin/env python3
"""Render the tailored CV (WSO layout, exactly one page) or the tailoring notes to PDF.

Usage:
  build_pdf.py cv    CV.json    OUT.pdf [--md OUT.md] [--sources DIR] [--replace]   (default sources: skill assets/past-cvs/ and project output/)
  build_pdf.py notes NOTES.json OUT.pdf [--replace]

cv:    tries body sizes 11 -> 10pt and keeps the largest that fits on one page.
       Exits with code 2 (and writes nothing to OUT) if it still overflows at 10pt.
       Warns about weak or -ing bullet openers, and lists (as NOTE lines) numbers
       that appear in no source CV or in only one, so invented or single-source
       figures can be listed under "Invented" in the notes. Writes a PNG preview next to CV.json.
notes: explanation + alignment summary, minimal.
Both refuse to overwrite an existing OUT unless --replace is given.
"""
import argparse, json, os, re, shutil, sys
from xml.sax.saxutils import escape

import fitz  # PyMuPDF
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, HRFlowable, PageTemplate, Paragraph, Spacer, Table,
                                TableStyle)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sources import DEFAULT_DIRS, cv_files, num_tokens, number_index

ARIAL = ("/System/Library/Fonts/Supplemental",
         ("Arial.ttf", "Arial Bold.ttf", "Arial Italic.ttf", "Arial Bold Italic.ttf"))
FACES = ("Pal", "Pal-B", "Pal-I", "Pal-BI")
SIZES = (11, 10.75, 10.5, 10.25, 10)  # the guide allows 10-11pt body text
MARGIN_X, MARGIN_Y = 0.6 * inch, 0.5 * inch
LINK, MUTE = "#0563C1", "#555555"
WEAK = {"responsible", "helped", "assisted", "worked", "tasked", "involved", "participated", "supported"}


def register_fonts():
    d, names = ARIAL
    files = [os.path.join(d, f) for f in names]
    if not all(os.path.exists(f) for f in files):
        # shortcut: built-in Helvetica lacks non-Latin-1 glyphs (e.g. Turkish ğ, ş, İ); install Arial if needed
        for n, base in zip(FACES, ("Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Helvetica-BoldOblique")):
            pdfmetrics.registerFont(pdfmetrics.Font(n, base, "WinAnsiEncoding"))
        pdfmetrics.registerFontFamily("Pal", normal="Pal", bold="Pal-B", italic="Pal-I", boldItalic="Pal-BI")
        return "Helvetica (fallback: Arial not found)"
    for n, f in zip(FACES, files):
        pdfmetrics.registerFont(TTFont(n, f))
    pdfmetrics.registerFontFamily("Pal", normal="Pal", bold="Pal-B", italic="Pal-I", boldItalic="Pal-BI")
    return "Arial"


def esc(s):
    return escape(str(s))


def upper(s, lang):
    if lang == "tr":  # Turkish dotted/dotless i: "Eğitim" -> "EĞİTİM", not "EĞITIM"
        s = s.replace("i", "İ").replace("ı", "I")
    return s.upper()


# ---------------------------------------------------------------- CV

def cv_story(cv, size, width):
    body = ParagraphStyle("body", fontName="Pal", fontSize=size, leading=size * 1.2)
    right = ParagraphStyle("right", parent=body, alignment=TA_RIGHT)
    center = ParagraphStyle("center", parent=body, alignment=TA_CENTER)
    name = ParagraphStyle("name", parent=center, fontName="Pal-B", fontSize=size + 6, leading=(size + 6) * 1.2)
    bullet = ParagraphStyle("bullet", parent=body, leftIndent=size * 1.9, bulletIndent=size * 0.8,
                            bulletFontName="Pal", bulletFontSize=size)

    def contact(c):
        if isinstance(c, dict):
            return f'<a href="{esc(c["url"])}" color="{LINK}"><u>{esc(c["text"])}</u></a>'
        return esc(c)

    story = [Paragraph(esc(cv["name"]), name),
             Paragraph("  |  ".join(contact(c) for c in cv["contact"]), center)]

    for sec in cv["sections"]:
        story += [Spacer(0, size * 0.55), Paragraph(f"<b>{esc(upper(sec['title'], cv.get('lang')))}</b>", body),
                  HRFlowable(width="100%", thickness=0.6, color=HexColor("#000000"), spaceBefore=1, spaceAfter=2)]
        for i, e in enumerate(sec.get("entries", [])):
            if i:
                story.append(Spacer(0, size * 0.3))
            rw = max(pdfmetrics.stringWidth(e.get("location", ""), "Pal", size),
                     pdfmetrics.stringWidth(e.get("dates", ""), "Pal-I", size)) + 4
            rows = [[Paragraph(f"<b>{esc(e['org'])}</b>", body), Paragraph(esc(e.get("location", "")), right)]]
            if e.get("role") or e.get("dates"):
                rows.append([Paragraph(f"<i>{esc(e.get('role', ''))}</i>", body),
                             Paragraph(f"<i>{esc(e.get('dates', ''))}</i>", right)])
            t = Table(rows, colWidths=[width - rw, rw])
            t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")] +
                                  [(p, (0, 0), (-1, -1), 0) for p in
                                   ("LEFTPADDING", "RIGHTPADDING", "TOPPADDING", "BOTTOMPADDING")]))
            story.append(t)
            story += [Paragraph(f"<b>{esc(l['label'])}:</b> {esc(l['text'])}", body) for l in e.get("lines", [])]
            story += [Paragraph(esc(b), bullet, bulletText="•") for b in e.get("bullets", [])]
        story += [Paragraph(f"<b>{esc(l['label'])}:</b> {esc(l['text'])}", body) for l in sec.get("lines", [])]
    return story


def page_doc(path, mx, my, **meta):
    """A4 document whose margins are the real text edges (no hidden frame padding)."""
    doc = BaseDocTemplate(path, pagesize=A4, leftMargin=mx, rightMargin=mx, topMargin=my, bottomMargin=my, **meta)
    frame = Frame(mx, my, doc.width, doc.height, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(frames=[frame])])
    return doc


def render_cv(cv, path, size):
    doc = page_doc(path, MARGIN_X, MARGIN_Y, title=f"CV {cv['name']}", author=cv["name"])
    doc.build(cv_story(cv, size, doc.width))
    return fitz.open(path)


def cv_md(cv):
    """The CV as Markdown, in the shape sources.parse_md reads back."""
    def labels(x):
        return [f"**{l['label']}:** {l['text']}\n" for l in x.get("lines", [])]

    out = [f"# {cv['name']}", " | ".join(c["url"] if isinstance(c, dict) else c for c in cv["contact"])]
    for sec in cv["sections"]:
        out += ["", f"## {upper(sec['title'], cv.get('lang'))}"]
        for e in sec.get("entries", []):
            role = " ".join(x for x in (e.get("role"), e.get("dates")) if x)
            out.append(" ".join(x for x in (f"**{e['org']}**", e.get("location"), role and f"*{role}*") if x))
            out += [""] + labels(e) + [f"- {b}" for b in e.get("bullets", [])]
        out += labels(sec)
    return "\n".join(out).rstrip() + "\n"


def strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)


def lint(cv, sources_dir):
    warns = []
    for sec in cv["sections"]:
        if re.search(r"summary|profile|objective|about me", sec["title"], re.I):
            warns.append(f"section '{sec['title']}' looks like a summary/profile; the CV must not have one")
        for e in sec.get("entries", []):
            for b in e.get("bullets", []):
                first = b.split()[0].strip(",.;:").lower()
                if first in WEAK:
                    warns.append(f"weak opener '{b.split()[0]}' ({e['org']}): start with a strong action verb")
                elif first.endswith("ing"):
                    warns.append(f"-ing opener '{b.split()[0]}' ({e['org']}): use present tense for the current "
                                 "role, past tense for earlier ones")
    dirs = [sources_dir] if sources_dir else DEFAULT_DIRS
    if any(os.path.isdir(d) for d in dirs):
        known = number_index(cv_files(dirs))
        for s in strings(cv):
            for key, raw in num_tokens(s):
                if key not in known:
                    warns.append(f"NOTE: number '{raw}' is in no source CV (invented); list it under Invented: \"{s[:90]}\"")
                elif len(known[key]) == 1 and known[key] != ["MAIN"]:
                    warns.append(f"NOTE: number '{raw}' is single-source (only in {known[key][0]}); if it now describes "
                                 f"a different fact, list it under Invented: \"{s[:90]}\"")
    else:
        warns.append(f"sources folder not found ({', '.join(dirs)}); numbers were not checked")
    return warns


def build_cv(args):
    cv = json.load(open(args.json))
    font = register_fonts()
    tmp = os.path.splitext(args.json)[0] + ".build.pdf"
    for size in SIZES:
        doc = render_cv(cv, tmp, size)
        if doc.page_count == 1:
            break
    else:
        spill = sum(len(b.get("lines", [])) for p in list(doc)[1:] for b in p.get_text("dict")["blocks"])
        print(f"OVERFLOW: about {spill} line(s) spill onto page 2 even at 10pt. Cut the lowest-value content "
              "(weakest bullet, extra coursework, activity detail) and rebuild. Do not shrink the font further.")
        sys.exit(2)
    page = doc[0]
    bottom = max(b[3] for b in page.get_text("blocks"))
    fill = (bottom - MARGIN_Y) / (page.rect.height - 2 * MARGIN_Y)
    preview = os.path.splitext(args.json)[0] + ".png"
    page.get_pixmap(dpi=110).save(preview)
    doc.close()
    shutil.move(tmp, args.out)
    print(f"font: {font}\npages: 1\nbody size: {size}pt\nfill: {fill:.0%} of the usable page\n"
          f"pdf: {args.out}\npreview: {preview}")
    for w in lint(cv, args.sources):
        print(w if w.startswith("NOTE:") else "WARNING: " + w)
    if args.md:  # written after lint, so this CV never counts as a source for its own numbers
        with open(args.md, "w", encoding="utf8") as f:
            f.write(cv_md(cv))
        print(f"md: {args.md}")


# ---------------------------------------------------------------- notes

def build_notes(args):
    n = json.load(open(args.json))
    font = register_fonts()
    body = ParagraphStyle("body", fontName="Pal", fontSize=11, leading=15)
    title = ParagraphStyle("title", parent=body, fontName="Pal-B", fontSize=18, leading=22)
    sub = ParagraphStyle("sub", parent=body, textColor=HexColor(MUTE))
    head = ParagraphStyle("head", parent=body, fontName="Pal-B", fontSize=12.5, leading=16, spaceBefore=14)
    bullet = ParagraphStyle("bullet", parent=body, leftIndent=14, bulletIndent=2, spaceAfter=3)

    line = " · ".join(esc(x) for x in (n.get("role"), n.get("company"), n.get("date")) if x)
    story = [Paragraph("CV Tailoring Notes", title), Spacer(0, 3), Paragraph(line, sub)]
    if n.get("sources"):
        story.append(Paragraph(esc(n["sources"]), sub))
    for key, heading in (("decisions", "Tailoring decisions"), ("alignment", "Alignment with the role"),
                         ("keywords", "Keywords worked in"), ("invented", "Invented (not in any source CV)"),
                         ("to_confirm", "To confirm")):
        items = n.get(key) or []
        if not items:
            continue
        story += [Paragraph(heading, head),
                  HRFlowable(width="100%", thickness=0.5, color=HexColor("#999999"), spaceBefore=2, spaceAfter=5)]
        if key == "keywords":
            story.append(Paragraph(esc(", ".join(items)), body))
        else:
            story += [Paragraph(esc(i), bullet, bulletText="•") for i in items]
    page_doc(args.out, inch, 0.9 * inch, title="CV Tailoring Notes").build(story)
    print(f"font: {font}\npages: {fitz.open(args.out).page_count}\npdf: {args.out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["cv", "notes"])
    ap.add_argument("json")
    ap.add_argument("out")
    ap.add_argument("--md")
    ap.add_argument("--sources")
    ap.add_argument("--replace", action="store_true")
    args = ap.parse_args()
    for path in filter(None, (args.out, args.md)):
        if os.path.exists(path) and not args.replace:
            sys.exit(f"{path} already exists. Pick another name, or pass --replace only if this run created it.")
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    (build_cv if args.kind == "cv" else build_notes)(args)


if __name__ == "__main__":
    main()
