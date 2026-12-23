#!/usr/bin/env python3
"""Analyse every previous CV of the cv-tailor-agent folder.

Usage: sources.py [DIR]          consolidated source bank (Markdown), all CVs
       sources.py --raw [DIR]    full text of every CV, newest first

Default DIRs: <skill>/assets/past-cvs (Markdown, PDF or DOCX) and <project>/output
(PDFs built by build_pdf.py). Override with $CV_DIR or a DIR argument.
The main CV is $CV_MAIN, or else the CV file with the shortest name (e.g. CV_Jane_Doe.md).

The bank lists every CV read, then per employer every distinct bullet wording
tagged with the CVs it appears in, the titles/dates/GPA used across versions,
and all coursework and skills with counts. Skips the writing guide, *_notes
files, .pdf files that have a same-named .md,
and .docx files that have a same-named PDF or .md; identical files count once.
"""
import datetime as dt, hashlib, os, re, sys, zipfile
from collections import defaultdict
from pathlib import Path

import fitz  # PyMuPDF

SKILL_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = SKILL_DIR.parents[2]  # <project>/.claude/skills/cv-tailor
DEFAULT_DIRS = ([os.path.expanduser(os.environ["CV_DIR"])] if os.environ.get("CV_DIR") else
                [str(SKILL_DIR / "assets" / "past-cvs"), str(PROJECT_DIR / "output")])
MAIN_CV = os.environ.get("CV_MAIN", "")  # basename; set by cv_files() when empty
BULLETS = "•●▪◦·"
FOLD = str.maketrans("ıİşŞğĞüÜöÖçÇ", "iIsSgGuUoOcC")
SECTION = re.compile(r"EDUCATION|EXPERIENCE|ACTIVITIES|LEADERSHIP|SKILLS|PROJECTS|CERTIFICATIONS|LANGUAGES|"
                     r"INTERESTS|EGITIM|DENEYIM|FAALIYETLER|LIDERLIK|BECERILER|PROJELER|SERTIFIKALAR")


def is_section(l):
    return l["bold"] and l["t"].upper() == l["t"] and bool(SECTION.search(l["t"].translate(FOLD)))


def file_date(path):
    """Date of a CV: the `date:` of a Markdown file's frontmatter, else its mtime."""
    if path.lower().endswith(".md"):
        m = re.search(r"\A---\n.*?^date:\s*(\d{4}-\d{2}-\d{2})", open(path, encoding="utf8").read(), re.S | re.M)
        if m:
            return dt.date.fromisoformat(m.group(1))
    return dt.date.fromtimestamp(os.path.getmtime(path))


def cv_files(folders=None):
    global MAIN_CV
    if isinstance(folders, str):
        folders = [folders]
    paths = [os.path.join(d, n) for d in folders or DEFAULT_DIRS if os.path.isdir(d) for n in os.listdir(d)]
    stems = {os.path.splitext(os.path.basename(p))[0] for p in paths if p.lower().endswith((".pdf", ".md"))}
    md_stems = {os.path.splitext(os.path.basename(p))[0] for p in paths if p.lower().endswith(".md")}
    out, seen = [], set()
    for path in sorted(paths, key=lambda p: (file_date(p), os.path.getmtime(p)), reverse=True):
        n = os.path.basename(path)
        stem, ext = os.path.splitext(n)
        ext = ext.lower()
        if ext not in (".pdf", ".docx", ".md") or "guide" in n.lower() or stem.lower().endswith("_notes"):
            continue
        if (ext == ".docx" and stem in stems) or (ext == ".pdf" and stem in md_stems):
            continue
        digest = hashlib.md5(open(path, "rb").read()).hexdigest()
        if digest in seen:
            continue
        seen.add(digest)
        out.append(path)
    if not MAIN_CV and out:
        MAIN_CV = min((os.path.basename(p) for p in out), key=len)
    return out


def md_body(path):
    s = open(path, encoding="utf8").read()
    return re.sub(r"\A---\n.*?\n---\n", "", s, flags=re.S)


def text(path):
    if path.lower().endswith(".md"):
        return md_body(path)
    if path.lower().endswith(".docx"):
        xml = zipfile.ZipFile(path).read("word/document.xml").decode("utf8")
        return re.sub(r"<[^>]+>", "", xml.replace("</w:p>", "\n"))
    return "\n".join(p.get_text() for p in fitz.open(path))


NUM = re.compile(r"%?\d+(?:[.,]\d+)*[+%]?")


def num_tokens(s):
    """Numbers as (value, kind) keys, so "10%" and Turkish "%10" match; yields (key, raw)."""
    for m in NUM.finditer(s):
        t = m.group()
        kind = "%" if "%" in t else "+" if t.endswith("+") else ""
        yield (t.strip("%+").replace(",", "."), kind), t


def number_index(files):
    """-> {number key: [short names of the CVs that contain it]}"""
    idx = defaultdict(list)
    for f in files:
        for k in {k for k, _ in num_tokens(text(f))}:
            idx[k].append(short(f))
    return idx


def tag(fs):
    return f"{len(fs)}: " + ", ".join(fs[:4]) + ("…" if len(fs) > 4 else "")


def short(path):
    n = os.path.basename(path)
    main = os.path.splitext(MAIN_CV)[0]
    return "MAIN" if n == MAIN_CV else re.sub(rf"(?i)^{re.escape(main)}_|\.(pdf|docx|md)$", "", n)


# ---------------------------------------------------------------- parsing

def lines_of(page):
    """Visual lines with x0, y0, y1, bold flag; plus y positions of drawn bullet dots."""
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            spans = [s for s in l["spans"] if s["text"].strip()]
            if not spans:
                continue
            t = re.sub(r"\s+", " ", "".join(s["text"] for s in l["spans"])).strip()
            bold = "bold" in spans[0]["font"].lower() or bool(spans[0]["flags"] & 16)
            out.append(dict(t=t, x=l["bbox"][0], y0=l["bbox"][1], y1=l["bbox"][3], bold=bold))
    out.sort(key=lambda l: (round(l["y0"]), l["x"]))
    dots = [d["rect"] for d in page.get_drawings() if d["rect"].width < 6 and d["rect"].height < 6]
    return out, dots


def parse(path):
    """-> list of entries {section, org, role, right[], bullets[]}, list of (section, label, text)."""
    entries, labels = [], []
    for page in fitz.open(path):
        lines, dots = lines_of(page)
        right_edge = page.rect.width * 0.55
        first = next((i for i, l in enumerate(lines) if is_section(l)), None)
        if first is None:
            continue
        body = [l for l in lines[first:]]
        m = min(l["x"] for l in body if l["x"] < right_edge)
        section, entry, last, pending = "", None, "", False
        for l in body:
            t = l["t"]
            if l["x"] >= right_edge:                        # location / dates
                if entry is not None:
                    entry["right"].append(t)
                continue
            if t and all(c in BULLETS for c in t.replace(" ", "")):
                pending = True
                continue
            has_char = t[0] in BULLETS
            t = t.lstrip(BULLETS + " \t")
            indented = l["x"] >= m + 7
            if not indented and is_section(l):
                section, entry, last = t, None, "section"
                continue
            dot = any(l["y0"] - 2 <= d.y0 <= l["y1"] and d.x0 < l["x"] for d in dots)
            lab = re.match(r"^([^:,]{2,40}):\s*(.*)$", t)
            if lab and re.search(r"GPA|GNO|Ortalama", lab.group(1)):
                lab = None
            if indented or has_char or pending or dot or (last == "bullet" and not l["bold"] and not lab):
                prev = entry["bullets"][-1] if entry and entry["bullets"] else ""
                new = (has_char or pending or dot or last != "bullet" or
                       (prev.endswith((".", "!", "?")) and t[:1].isupper()))
                if entry is None:
                    entry = dict(section=section, org="?", role="", right=[], bullets=[])
                    entries.append(entry)
                if new:
                    entry["bullets"].append(t)
                else:  # wrapped line; re-join words split at a hyphen ("end-\nof-day")
                    prev_b = entry["bullets"][-1]
                    entry["bullets"][-1] = prev_b + ("" if prev_b.endswith("-") else " ") + t
                last, pending = "bullet", False
                continue
            if lab:
                labels.append([section, lab.group(1).strip(), lab.group(2).strip()])
                last = "label"
            elif last == "label" and not l["bold"]:
                labels[-1][2] += " " + t
            elif l["bold"]:
                entry = dict(section=section, org=t, role="", right=[], bullets=[])
                entries.append(entry)
                last = "org"
            elif last == "org" and entry is not None:
                entry["role"] = t
                last = "role"
    return entries, labels


LABEL = re.compile(r"\*\*([^*:]{2,40}):\*\*\s*(.*?)\s*(?=\*\*[^*:]{2,40}:\*\*|$)")
DATES = re.compile(r"((?:\w{3,}\.?\s+)?\d{4}\s*[–-]\s*(?:(?:\w{3,}\.?\s+)?\d{4}|\w+))\s*$|(Ongoing|Present)\s*$")


def parse_md(path):
    """Same output as parse(), for the Markdown conversions in past-cvs (headings, **org**, *role dates*, - bullets).
    shortcut: line-based heuristics tuned to those conversions; a file that breaks them is flagged PARSE PROBLEM."""
    entries, labels = [], []
    section, entry, last = "", None, ""
    for raw in md_body(path).splitlines():
        t = raw.strip()
        if t.startswith("|"):
            if re.fullmatch(r"[|\-: ]+", t):
                continue
            t = " ".join(c.strip() for c in t.strip("|").split("|"))
        if not t or t.startswith("# "):
            continue
        if t.startswith("## "):
            section, entry, last = t[3:].strip(), None, "section"
            continue
        if not section:
            continue  # name and contact line
        for lab, val in LABEL.findall(t):
            if not re.search(r"GPA|GNO|Ortalama", lab):
                labels.append([section, lab.strip(), val.strip()])
        t = LABEL.sub("", t).strip()
        bullet = t[:1] in "-•" + BULLETS
        t = t.lstrip("-•" + BULLETS + " ").strip()
        if not t:
            continue
        m = re.match(r"\*\*([^*]+)\*\*\s*(.*)$", t)
        if m:  # **Org** location *role dates*, or **Org** Ongoing
            entry = dict(section=section, org=m.group(1).strip(), role="", right=[], bullets=[])
            entries.append(entry)
            t, last = m.group(2), "org"
        if m or (not bullet and (last == "org" or re.fullmatch(r"[*_].*[*_]", t))):
            ital = " ".join(re.findall(r"[*_]([^*_]+)[*_]", t))
            d = DATES.search(ital or t)
            if d and entry is not None:
                entry["right"].append(d.group(0).strip())
            if ital and entry is not None:
                entry["role"] = (ital[:d.start()] if d else ital).strip(" |,")
                last = "role"
            continue
        if entry is None:
            entry = dict(section=section, org="?", role="", right=[], bullets=[])
            entries.append(entry)
        entry["bullets"].append(t)
        last = "bullet"
    return entries, labels


def org_key(org):
    base = re.split(r"\s[–-]\s", org.translate(FOLD).lower())[0]
    return " ".join(re.findall(r"[a-z0-9&.]+", base)[:2])


def norm(s):
    return re.sub(r"[^a-z0-9%+]", "", s.translate(FOLD).lower())


# ---------------------------------------------------------------- report

def bank(folder):
    files = cv_files(folder)
    orgs = defaultdict(lambda: dict(names=defaultdict(list), roles=defaultdict(list),
                                    dates=defaultdict(list), bullets={}, files=set()))
    items = defaultdict(lambda: defaultdict(set))  # label -> item -> files
    gpas, summary = defaultdict(list), []

    for f in files:
        s = short(f)
        full = text(f)
        for g in re.findall(r"(?:GPA|GNO|Ortalaması)\s*:?\s*(\d[.,]\d+\s*/\s*\d[.,]\d+)", full):
            gpas[g.replace(" ", "").replace(",", ".")].append(s)
        if f.lower().endswith(".docx"):
            summary.append(f"- {s}: .docx without PDF, not parsed; read it with --raw")
            continue
        entries, labels = (parse_md if f.lower().endswith(".md") else parse)(f)
        nb = sum(len(e["bullets"]) for e in entries)
        lang = "tr" if re.search(r"DENEY[İI]M|E[ĞG][İI]T[İI]M", full) else "en"
        date = file_date(f)
        flag = "  <- PARSE PROBLEM: read this file with --raw" if nb == 0 or len(entries) < 3 else ""
        summary.append(f"- {s} ({date}, {lang}): {len(entries)} entries, {nb} bullets{flag}")
        for e in entries:
            o = orgs[org_key(e["org"])]
            o["files"].add(s)
            o["names"][e["org"]].append(s)
            if e["role"]:
                o["roles"][e["role"]].append(s)
            for r in e["right"]:
                if re.search(r"\d{4}", r):
                    o["dates"][r].append(s)
            for b in e["bullets"]:
                o["bullets"].setdefault(norm(b), [b, []])[1].append(s)
        for sec, lab, txt in labels:
            key = "Relevant Coursework" if re.search(r"(?i)coursework|dersler", lab) else lab
            for it in re.split(r",\s*(?![^()]*\))|\s+\|\s+", txt):
                if it.strip():
                    items[key][it.strip().rstrip(".")].add(s)

    out = [f"# CV source bank: {len(files)} CVs, newest first", "",
           f"MAIN = `{MAIN_CV}` (structural base). [ ] = the CVs that use a wording; ( ) = how many CVs.",
           "Evidence tiers: in MAIN or in 2+ CVs = established; in exactly 1 CV and not MAIN = single-source "
           "(may have been written for one posting; if used, list it under To confirm).", ""]
    out += summary
    out += ["", "## Facts that differ between versions", ""]
    out.append("- GPA: " + "; ".join(f"{g} ({tag(v)})" for g, v in gpas.items()))
    for k, o in sorted(orgs.items(), key=lambda kv: -len(kv[1]["files"])):
        name = max(o["names"], key=lambda n: len(o["names"][n]))
        for what in ("roles", "dates"):
            if len(o[what]) > 1:
                out.append(f"- {name}, {what[:-1]}: " + "; ".join(
                    f"\"{v}\" ({tag(fs)})" for v, fs in sorted(o[what].items(), key=lambda kv: -len(kv[1]))))
    single = sorted((k, fs) for k, fs in number_index(files).items() if len(fs) == 1 and fs != ["MAIN"])
    if single:
        out.append("- Single-source numbers: " + "; ".join(f"{k[0]}{k[1]} [{fs[0]}]" for k, fs in single))
    for k, o in sorted(orgs.items(), key=lambda kv: -len(kv[1]["files"])):
        name = max(o["names"], key=lambda n: len(o["names"][n]))
        out += ["", f"## {name}  (in {len(o['files'])}/{len(files)} CVs)"]
        if len(o["names"]) > 1:
            out.append("Names used: " + " · ".join(o["names"]))
        for b, fs in sorted(o["bullets"].values(), key=lambda v: -len(v[1])):
            out.append(f"- {b}  [{', '.join(fs)}]")
    for lab, its in sorted(items.items(), key=lambda kv: kv[0] != "Relevant Coursework"):
        out += ["", f"## {lab}", ""]
        out.append("; ".join(f"{it} ({len(fs)}{', MAIN' if 'MAIN' in fs else ''})"
                             for it, fs in sorted(its.items(), key=lambda kv: -len(kv[1]))))
    return "\n".join(out)


def main():
    args = sys.argv[1:]
    raw = "--raw" in args
    args = [a for a in args if a != "--raw"]
    folder = args[0] if args else None
    if not raw:
        print(bank(folder))
        return
    for path in cv_files(folder):
        date = file_date(path)
        print(f"\n===== {os.path.basename(path)}  ({date}){'  [MAIN CV]' if short(path) == 'MAIN' else ''} =====\n")
        print(text(path).strip())


if __name__ == "__main__":
    main()
