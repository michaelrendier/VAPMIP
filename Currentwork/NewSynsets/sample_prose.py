#!/usr/bin/env python3
"""sample_prose.py — draw plain-text samples from the two prose lists (Wernicke/prose_lists).

Locations come from the lists; nothing is read that is not listed.  Only text that needs no OCR
and no converter is drawn: .txt/.htm/.html files and zip members of those types.  Selection is
deterministic: the sorted eligible entries, every k-th one, until the byte budget is reached.
The draw is a DEFINITION (every k-th), not a tuned choice; k is printed.  Output: samples/<register>/NNNN.txt
plus samples/<register>.tsv (index -> location -> bytes).   Run: VAPMIP/.venv/bin/python sample_prose.py
"""
import html, os, re, sys, zipfile, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
LISTS = HERE.parent / "Wernicke" / "prose_lists"
HOME = Path.home()
BUDGET = {"dissertation": 8_000_000, "narrative": 8_000_000}      # ASSIGNED: pilot size (bytes)
FILES = {"dissertation": "granular_dissertation_prose.txt", "narrative": "narrative_prose.txt"}
OK = (".txt", ".htm", ".html")

def entries(name):
    out = []
    for ln in (LISTS / name).read_text(encoding="utf-8", errors="replace").splitlines():
        if not ln.strip() or ln.startswith("#"): continue
        ln = ln.strip()
        low = ln.lower()
        if low.endswith(OK):
            out.append(ln)
    return sorted(out)

def read(loc):
    if " :: " in loc:
        z, m = loc.split(" :: ", 1)
        with zipfile.ZipFile(os.path.expanduser(z)) as zf:
            raw = zf.read(m)
    else:
        raw = Path(os.path.expanduser(loc)).read_bytes()
    txt = raw.decode("utf-8", errors="replace") if raw[:3] != b"\xff\xfe" else raw.decode("utf-16", errors="replace")
    if loc.lower().endswith((".htm", ".html")):
        txt = re.sub(r"(?is)<(script|style).*?</\1>", " ", txt)
        txt = re.sub(r"(?s)<[^>]+>", " ", txt)
        txt = html.unescape(txt)
    return txt

def main():
    for reg, name in FILES.items():
        es = entries(name)
        total = 0
        # estimate k from file count: aim for ~budget with unknown sizes -> walk with step k, k printed
        k = max(1, len(es) // 200)
        d = HERE / "samples" / reg; d.mkdir(parents=True, exist_ok=True)
        rows = []
        for i, loc in enumerate(es[::k]):
            if total >= BUDGET[reg]: break
            try: t = read(loc)
            except Exception as e: rows.append((i, loc, "ERR " + type(e).__name__)); continue
            t = t[:400_000]                                   # per-file cap so no one book dominates
            if len(t) < 2000: continue
            (d / f"{i:04d}.txt").write_text(t, encoding="utf-8"); total += len(t); rows.append((i, loc, len(t)))
        (HERE / "samples" / f"{reg}.tsv").write_text("\n".join("\t".join(map(str, r)) for r in rows), encoding="utf-8")
        print(reg, "eligible", len(es), "k", k, "files", len([r for r in rows if isinstance(r[2], int)]), "bytes", total)
main()
