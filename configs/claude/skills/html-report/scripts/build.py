#!/usr/bin/env python3
"""Build a finished report page from a body file.

Usage:
  python3 build.py BODY.html ~/reports/<topic>/OUT.html --title "Page title"

BODY.html holds what goes inside <main>: the hero, the TL;DR and the sections
(see assets/example-body.html). This script puts it into assets/shell.html
(styles, icons, motion, behaviour), fills {{TITLE}}, drops HTML
comments from the body, and warns about common mistakes. Run it again after
each change.
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SHELL = SKILL_DIR / "assets" / "shell.html"
MARKER = "<!-- CONTENT -->"
REPORTS = Path.home() / "reports"

# A section shows something when it holds one of these. Icon SVGs (<svg><use …>) do not count.
VISUAL = re.compile(
    r"data-(?:chart|diagram|whatif)\b"
    r'|class="(?:[^"]*\s)?(?:stats|flow|timeline|compare|decision|meter|checklist|grid-2|mock)(?:\s[^"]*)?"'
    r"|<table\b"
    r"|<svg\b(?![^>]*>\s*<use\b)"
)
JS_NAME = re.compile(r"[A-Za-z_$][\w$]*")
JS_GLOBALS = {
    "Math", "Number", "String", "Boolean", "true", "false", "null", "undefined",
    "NaN", "Infinity", "isNaN", "isFinite", "parseInt", "parseFloat", "typeof",
}


def check_diagram(c: dict, name: str, icons: set[str]) -> list[str]:
    w = []
    nodes = c.get("nodes") or []
    if not nodes:
        return [f"{name}: has no nodes"]
    edges = c.get("edges") or []
    states = c.get("states") or []
    lanes = c.get("lanes") or []
    ids = [n.get("id") for n in nodes]

    for n in nodes:
        nid = n.get("id", "?")
        missing = [k for k in ("id", "label", "col", "row") if k not in n]
        if missing:
            w.append(f"{name}: box '{nid}' has no {', '.join(missing)}")
        if n.get("icon") and n["icon"] not in icons:
            w.append(f"{name}: box '{nid}' uses unknown icon '{n['icon']}'")
        if lanes and isinstance(n.get("row"), int) and n["row"] >= len(lanes):
            w.append(f"{name}: box '{nid}' is in row {n['row']}, but there are only {len(lanes)} lanes")

    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        w.append(f"{name}: duplicate box ids: {', '.join(map(str, dupes))}")

    # Two boxes may share a spot only when no state shows both.
    def shown(item: dict) -> set[str]:
        return set(item.get("in") or states or ["*"])

    spots: dict[tuple, list[dict]] = {}
    for n in nodes:
        spots.setdefault((n.get("col"), n.get("row")), []).append(n)
    for (col, row), group in spots.items():
        for i, a in enumerate(group):
            for b in group[i + 1:]:
                if shown(a) & shown(b):
                    w.append(f"{name}: boxes '{a.get('id')}' and '{b.get('id')}' sit on the same spot (col {col}, row {row})")

    for e in edges:
        for end in ("from", "to"):
            if e.get(end) not in ids:
                w.append(f"{name}: arrow {e.get('from')} → {e.get('to')} names unknown box '{e.get(end)}'")
    for t in c.get("tour") or []:
        if t not in ids:
            w.append(f"{name}: tour names unknown box '{t}'")
    for item in nodes + edges:
        for s in item.get("in") or []:
            if s not in states:
                w.append(f"{name}: '{s}' is not one of the states {states}")

    cols = max((n["col"] for n in nodes if isinstance(n.get("col"), int)), default=0) + 1
    if len(nodes) > 12:
        w.append(f"{name}: {len(nodes)} boxes; keep it to 12 or fewer, or split it in two")
    if cols > 6:
        w.append(f"{name}: {cols} columns; 6 or fewer stay readable")
    if len(lanes) > 4:
        w.append(f"{name}: {len(lanes)} lanes; 4 or fewer fit a phone")
    return w


def check_whatif(c: dict, name: str) -> list[str]:
    w = []
    inputs = c.get("inputs") or []
    outputs = c.get("outputs") or []
    derive = c.get("derive") or {}
    if not inputs or not outputs:
        w.append(f"{name}: needs both inputs and outputs")

    names = set(derive)
    for i in inputs:
        iid = i.get("id", "")
        names.add(iid)
        if not JS_NAME.fullmatch(iid):
            w.append(f"{name}: input id '{iid}' is not a valid name (letters, digits, _; no dashes)")
        if "label" not in i:
            w.append(f"{name}: input '{iid}' has no label")
        if "options" not in i and i.get("type") != "toggle":
            lo, hi = i.get("min", 0), i.get("max", 100)
            v = i.get("value", lo)
            if not lo <= v <= hi:
                w.append(f"{name}: input '{iid}' starts at {v}, outside {lo} to {hi}")

    formulas = list(derive.items())
    for o in outputs:
        label = o.get("label", "?")
        if not o.get("formula"):
            w.append(f"{name}: output '{label}' has no formula")
            continue
        formulas.append((label, o["formula"]))
        if o.get("state"):
            formulas.append((label + " (state)", o["state"]))

    for label, f in formulas:
        bare = re.sub(r"'[^']*'|\"[^\"]*\"", "", str(f))
        used = {m.group() for m in re.finditer(r"(?<![\w$.])[A-Za-z_$][\w$]*", bare)}
        unknown = sorted(used - names - JS_GLOBALS)
        if unknown:
            w.append(f"{name}: formula for '{label}' uses unknown names: {', '.join(unknown)}")
    return w


def check_sections(body: str) -> list[str]:
    w = []
    for chunk in re.split(r'(?=<section class="section")', body)[1:]:
        if not VISUAL.search(chunk):
            m = re.search(r'<h2\b[^>]*\bid="([^"]+)"', chunk)
            w.append(f"section '#{m.group(1) if m else '?'}' is only text; lead it with a visual (diagram, chart, stats, mock, …)")
    if 'class="flow"' in body and "data-diagram" not in body:
        w.append("flow steps without a flow diagram; add a data-diagram that shows the same process")
    return w


def check_out(out: Path) -> list[str]:
    try:
        rel = out.resolve().relative_to(REPORTS.resolve())
    except ValueError:
        rel = None
    if rel is None or len(rel.parts) != 2:
        return ["saved outside ~/reports/<topic>/; that is fine only if the user asked for another place"]
    return []


def check(body: str, page: str, shell: str, out: Path) -> list[str]:
    warnings = []

    for p in sorted(set(re.findall(r"\{\{[A-Z_]+\}\}", page))):
        warnings.append(f"placeholder {p} is still in the page")

    if 'class="tldr"' not in body:
        warnings.append('no TL;DR block (<section class="tldr">)')

    if re.search(r'class="(?:meta|chip)\b', body):
        warnings.append("hero has a chips row (reader, date, status, reading time); leave it out")

    h2s = re.findall(r"<h2\b[^>]*>", body)
    no_id = [h for h in h2s if not re.search(r"\bid=", h)]
    if no_id:
        warnings.append(f"{len(no_id)} <h2> without an id (the contents menu needs ids)")
    if len(h2s) > 7:
        warnings.append(f"{len(h2s)} sections; aim for 3 to 6, cut or merge some")

    ids = re.findall(r'\bid="([^"]+)"', body)
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        warnings.append(f"duplicate ids: {', '.join(dupes)}")

    icons = set(re.findall(r'<symbol id="i-([\w-]+)"', shell))
    unknown_icons = sorted(set(re.findall(r'href="#i-([\w-]+)"', body)) - icons)
    if unknown_icons:
        warnings.append(f"unknown icons: {', '.join(unknown_icons)}")

    count = {"chart": 0, "diagram": 0, "what-if": 0}
    for m in re.finditer(r'<script type="application/json">(.*?)</script>', body, re.S):
        start = body.rfind("<div", 0, m.start())
        tag = body[start:body.find(">", start) + 1] if start >= 0 else ""
        kind = "diagram" if "data-diagram" in tag else "what-if" if "data-whatif" in tag else "chart"
        count[kind] += 1
        name = f"{kind} #{count[kind]}"
        try:
            cfg = json.loads(m.group(1))
        except json.JSONDecodeError as e:
            warnings.append(f"{name}: invalid JSON: {e}")
            continue
        if kind == "diagram":
            warnings += check_diagram(cfg, name, icons)
        elif kind == "what-if":
            warnings += check_whatif(cfg, name)

    warnings += check_sections(body)

    styles = " ".join(re.findall(r'style="([^"]*)"', body) + re.findall(r"<style>(.*?)</style>", body, re.S))
    hexes = sorted(set(re.findall(r"#[0-9a-fA-F]{3,8}\b", styles)))
    if hexes:
        warnings.append(f"hard-coded colors {', '.join(hexes)}; use var(--…) from the shell")

    if re.search(r"<(img|script)\b[^>]*\bsrc=\"https?://", body):
        warnings.append("loads something from the web; keep the page self-contained")

    warnings += check_out(out)
    return warnings


def main() -> int:
    ap = argparse.ArgumentParser(description="Build a report page from a body file.")
    ap.add_argument("body", help="body HTML file (hero, TL;DR, sections)")
    ap.add_argument("out", help="output .html path, normally ~/reports/<topic>/<YYYY-MM-DD>-<slug>.html")
    ap.add_argument("--title", required=True, help="page title (tab, top bar, footer, and {{TITLE}} in the body)")
    a = ap.parse_args()

    shell = SHELL.read_text(encoding="utf-8")
    if MARKER not in shell:
        print(f"error: {SHELL} has no {MARKER} marker", file=sys.stderr)
        return 1

    body = Path(a.body).expanduser().read_text(encoding="utf-8")
    body = re.sub(r"<!--.*?-->\n?", "", body, flags=re.S).strip("\n")

    page = shell.replace(MARKER, body)
    page = page.replace("{{TITLE}}", html.escape(a.title))

    out = Path(a.out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"wrote {out}")

    warnings = check(body, page, shell, out)
    for w in warnings:
        print(f"WARNING: {w}")
    if not warnings:
        print("checks: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
