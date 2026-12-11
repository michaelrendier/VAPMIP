#!/usr/bin/env python3
"""harness.py — the Swartz Harness: a wrapper around Aaron Swartz's html2text that never touches it.

In memory of Aaron Swartz.  html2text is his code and it stays EXACTLY as he (and its maintainers) left it:
the vendored copy in ./vendor/html2text is byte-identical to the released package and is checked against
vendor/MANIFEST.sha256 every time it is loaded.  If one byte differs, this module refuses to run.
ALL new behaviour lives here, in the feed-in (before html2text) and the feed-out (after it).

    from harness import Harness
    h = Harness()
    text, report = h.convert(html_bytes_or_str)         # plain text + what the harness did / noticed

feed-in  : decode bytes, choose the main-content region of a page (generic list of container ids / tags,
           SEP-aware), drop script/style.  html2text is then given only that region.
html2text: called with its own public options only (no links, no images, no emphasis marks, no wrapping).
feed-out : turn the Markdown-structured text into plain prose lines (headings, bullets, escapes, tables),
           and run the MISS DETECTORS: patterns that should not survive; each hit is returned in the
           report so the sanitizer-misses log can be appended (never silently fixed and forgotten).

Licence: GPL-3.0-or-later, as html2text itself (vendor/COPYING).
"""
from __future__ import annotations
import hashlib, importlib.util, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VENDOR = HERE / "vendor"
MANIFEST = VENDOR / "MANIFEST.sha256"


class TamperError(RuntimeError):
    """The vendored html2text differs from its manifest. Never edit it; restore it from the release."""


def verify_pristine() -> int:
    n = 0
    for line in MANIFEST.read_text().splitlines():
        want, rel = line.split(None, 1)
        got = hashlib.sha256((VENDOR / rel.strip()).read_bytes()).hexdigest()
        if got != want:
            raise TamperError(f"vendor/{rel.strip()} differs from the manifest (sha256 {got[:12]} != {want[:12]})")
        n += 1
    return n


def load_html2text():
    """Import the vendored package under its own name, after the integrity check."""
    verify_pristine()
    name = "swartz_html2text"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, VENDOR / "html2text" / "__init__.py",
                                                  submodule_search_locations=[str(VENDOR / "html2text")])
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ── feed-in ────────────────────────────────────────────────────────────────────────────────
# Content containers, tried in order; the first group that exists wins. Each entry is (kind, name).
# For SEP the entry is the preamble + main-text; the bibliography, tools, related entries and TOC are not prose.
CONTENT_GROUPS = [
    [("id", "preamble"), ("id", "main-text")],            # Stanford Encyclopedia of Philosophy
    [("id", "mw-content-text")],                          # MediaWiki
    [("tag", "article")],
    [("tag", "main")],
    [("id", "content")],
]
_DROP = re.compile(r"(?is)<(script|style|noscript|template|svg)\b.*?</\1\s*>|<!--.*?-->")


def decode(data) -> str:
    if isinstance(data, str):
        return data
    for enc in ("utf-8", "cp1252", "latin-1"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", "replace")


def _element_span(html: str, kind: str, name: str):
    """(start, end) of the element with that id (or the first tag), by balanced-depth scan of the same tag."""
    if kind == "id":
        m = re.search(r'<(\w+)\b[^>]*\bid\s*=\s*["\']%s["\'][^>]*>' % re.escape(name), html)
        if not m:
            return None
        tag = m.group(1).lower()
    else:
        tag = name
        m = re.search(r"<%s\b[^>]*>" % tag, html, re.I)
        if not m:
            return None
    depth, pos = 1, m.end()
    rx = re.compile(r"<(/?)%s\b[^>]*>" % tag, re.I)
    for t in rx.finditer(html, pos):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return m.start(), t.end()
    return m.start(), len(html)


def feed_in(data):
    """-> (html_region, info). Never raises on odd pages; falls back to the whole document."""
    html = _DROP.sub(" ", decode(data))
    for grp in CONTENT_GROUPS:
        parts = []
        for kind, name in grp:
            sp = _element_span(html, kind, name)
            if sp:
                parts.append(html[sp[0]:sp[1]])
        if parts:
            return "\n".join(parts), {"region": "+".join(n for _, n in grp), "bytes_in": len(html), "bytes_region": sum(map(len, parts))}
    return html, {"region": "whole-document", "bytes_in": len(html), "bytes_region": len(html)}


# ── feed-out ───────────────────────────────────────────────────────────────────────────────
_MD = [
    (re.compile(r"(?m)^[ \t]*#{1,6}[ \t]+"), ""),                 # headings
    (re.compile(r"(?m)^[ \t]*(?:[*+\-]|\d+[.)])[ \t]+"), ""),     # bullets / numbered lists
    (re.compile(r"(?m)^[ \t]*>[ \t]?"), ""),                      # block quotes
    (re.compile(r"(?m)^[ \t]*[|:\-\s]{3,}$"), ""),                # table rules
    (re.compile(r"\\([\\`*_{}\[\]()#+\-.!|<>~^$&])"), r"\1"),     # markdown escapes
    (re.compile(r"[ \t]+\n"), "\n"),
    (re.compile(r"[ \t]{2,}"), " "),
    (re.compile(r"\n{3,}"), "\n\n"),
]
# MISS DETECTORS: things that should not survive the harness. name -> regex. Hits go in the report.
MISSES = {
    "markdown_link":     re.compile(r"\]\([^)]*\)"),
    "raw_tag":           re.compile(r"</?[A-Za-z][A-Za-z0-9]*\b[^<>]{0,80}>"),
    "html_entity":       re.compile(r"&(?:#\d+|#x[0-9A-Fa-f]+|[A-Za-z]{2,8});"),
    "footnote_marker":   re.compile(r"\[\^?\d{1,3}\]"),
    "underscore_runs":   re.compile(r"_{2,}"),
    "url":               re.compile(r"https?://\S+"),
    "pipe_table_row":    re.compile(r"(?m)^[^\n|]*\|[^\n|]*\|"),
    "nav_word_line":     re.compile(r"(?mi)^(?:menu|back to top|entry contents|bibliography|academic tools|related entries|other internet resources|table of contents)\s*$"),
    "private_use_glyph": re.compile(r"[\ue000-\uf8ff]"),
    "replacement_char":  re.compile(r"\ufffd"),
    "control_char":      re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]"),
    "latex_residue":     re.compile(r"\\(?:[A-Za-z]{2,}|\()"),
}


_FOOTNOTE = re.compile(r"(?<=[\w.,;:!?)\u201d\u2019\"'])\[\d{1,3}\]")


def feed_out(md: str):
    t = md
    t, n_fn = _FOOTNOTE.subn("", t)                      # in-text footnote markers "word.[3]" (found as a miss 2026-12-11, fixed here)
    for rx, rep in _MD:
        t = rx.sub(rep, t)
    t = t.strip() + "\n"
    found = {k: len(rx.findall(t)) for k, rx in MISSES.items()}
    found = {k: v for k, v in found.items() if v}
    if n_fn:
        found["fixed:footnote_marker_stripped"] = n_fn
    return t, found


class Harness:
    def __init__(self):
        self.mod = load_html2text()
        self.conv = self.mod.HTML2Text()                       # html2text's own public options only
        self.conv.ignore_links = True
        self.conv.ignore_images = True
        self.conv.ignore_emphasis = True
        self.conv.body_width = 0
        self.conv.unicode_snob = True
        self.conv.ignore_tables = False
        self.vendor_files_ok = verify_pristine()

    def convert(self, data):
        region, info = feed_in(data)
        md = self.conv.handle(region)
        text, misses = feed_out(md)
        info.update(chars_out=len(text), misses=misses, vendor_files_ok=self.vendor_files_ok)
        return text, info


if __name__ == "__main__":
    h = Harness()
    for p in sys.argv[1:]:
        text, rep = h.convert(Path(p).read_bytes())
        sys.stdout.write(text)
        print(rep, file=sys.stderr)
