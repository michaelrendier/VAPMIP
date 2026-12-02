#!/usr/bin/env python3
"""Build the two prose lists for the monad from ~/Documents (Cody 2026-12-01), and what could not be placed.

  granular_dissertation_prose.txt   prose that EXPLAINS, ARGUES, PROVES or SPECIFIES: papers, textbooks, patents, manuals, encyclopedia entries, reference works
  narrative_prose.txt               prose that TELLS, IMAGINES, RECOUNTS or SPEAKS IN A VOICE: fiction, memoir, poetry, essayistic philosophy, scripture-as-story
  not_placed.txt                    what is in neither (public-safe part): Sacred Texts books (mixed), non-English, no text layer (needs OCR), needs conversion, earlier versions
  not_placed_private.txt            the rest of it: not prose (catalogues, charts, logs, lists, notes) and files whose mode is not clear; has personal-looking names, so it is git-ignored
  duplicates_skipped.tsv            a file whose bytes equal an already-listed file is NOT listed again (it would count twice): skipped path <tab> the path that was kept

Lines are locations only: ``~/Documents/...`` or, for a file inside a zip, ``~/Documents/.../X.zip :: member``.
The mode (dissertation / narrative) is judged from the title, author, shelf and, where unclear, a short sample read: NOT every file was read, and the Sacred Texts mirror
(20 000 pages, mixed) is listed by book for a later split. Nothing here is a weight: any weight built on these lists is ASSIGNED, not computed.
Reads ~/Documents only; writes only into this folder. Run:  python3 -I build_prose_lists.py
"""
import hashlib, os, re, subprocess, sys, time, zipfile
from concurrent.futures import ThreadPoolExecutor

HOME = os.path.expanduser("~"); DOCS = f"{HOME}/Documents"; OUT = os.path.dirname(os.path.abspath(__file__))
TEXT_EXT = {".pdf", ".txt", ".doc", ".docx", ".odt", ".rtf", ".md", ".html", ".htm", ".epub"}
ZIP_TEXT_EXT = {".pdf", ".txt", ".htm", ".html", ".doc", ".docx", ".rtf", ".epub"}
ST = "Collections/SacredTexts/Sacred Texts 7"

def tilde(p): return "~/" + os.path.relpath(p, HOME)

# ── rules: (match function on the path relative to ~/Documents) -> class ─────────────────────────────────────────────────────────────────────────────────────────────
D, N = "D", "N"
NOT_PROSE, NON_ENGLISH, UNPLACED, VERSION, CONVERT = "NOT_PROSE", "NON_ENGLISH", "UNPLACED", "VERSION", "CONVERT"

def decide(rel: str):
    """Class of a path relative to ~/Documents, or None to ignore silently (images, folders' own files, the mirror's HTML pages, etc.)."""
    low, base, ext = rel.lower(), os.path.basename(rel), os.path.splitext(rel)[1].lower()
    if rel.startswith(("empty/", "_duplicates/", "Fritzing/", "lmms/")) or rel in ("_MOVES.tsv", "undo_moves.py"):
        return None
    if ext in (".pub", ".wps"):
        return CONVERT
    if ext == ".lnk" or base == ".directory":
        return None
    # ── Collections ──
    if rel.startswith("Collections/StanfordEncyclopedia/"):
        return D if rel.startswith("Collections/StanfordEncyclopedia/text/") and ext == ".txt" else None
    if rel.startswith("Collections/SacredTexts/"):
        return None                                                           # listed by book in not_placed.txt
    if rel.startswith("Collections/FlippingBook/"):
        if ext not in (".pdf", ".doc"):
            return None
        return N if rel.startswith(("Collections/FlippingBook/enoch/", "Collections/FlippingBook/erisvincent/")) else D
    if rel.startswith("Collections/DIY-ebooks/"):
        return D
    if rel.startswith("Collections/MirrorDirectory/"):
        return decide_mirror(rel, ext, base)
    # ── shelves ──
    if ext not in TEXT_EXT and ext != ".zip" and "." in base:
        return None
    if rel.startswith("Literature-Fiction/"):
        if rel.startswith("Literature-Fiction/eBooks/"):
            return NOT_PROSE if ("list" in base.lower() or ext in (".png", ".docx")) else (N if ext in (".txt", ".zip") else None)
        if base.startswith(("Machiavelli_The_Prince", "Sun_Tzu_The_Art_of_War")) or base.startswith("Aldous Huxley - Brave New World Revisited") or base.startswith("Useful_Wild_Plants"):
            return D
        return N
    if rel.startswith("Philosophy-Religion/"):
        if rel.startswith("Philosophy-Religion/Master Key of Reality/"):
            if "/Submission Guidelines/" in rel or base == "checklist.txt":
                return NOT_PROSE
            if "/New/" in rel or "/Notes/" in rel or base == "The Social Condition.DOC":
                return N
            return VERSION                                                    # the .DOC / .rtf originals of chapters that exist in New/ as .odt
        return N if base == "jeffbible.pdf" else D
    if rel.startswith("History-Local/"):
        return N
    if rel.startswith("Personal/"):
        if rel.startswith("Personal/Brandon Brown Germany/"):
            return N
        return D if base == "basilisk.html" else NOT_PROSE
    if rel.startswith("Herbs-Medicine-Health/"):
        if base.startswith(("[LSD DE]", "[Drugs ES]", "[Psilocybin DE]")):
            return NON_ENGLISH
        if base.startswith(("[ebook]The Doors Of Perception", "[LSD]LSD, my Problem Child", "[LSD]Remembrances of LSD therapy", "[Psilocybin]Experiment in the Home Cultivation")):
            return N
        if re.search(r"catalog|brochure|mail-order|antipyretics_chart|form_fuel|elixform|mausform|cmmailca|\.info\.txt|^(gi|isc|herbrep|plantpharm)", base, re.I) or "/notes" in low:
            return NOT_PROSE
        return D
    if rel.startswith("Crafts-Skills/Ultimate Lock Picking"):
        return NOT_PROSE
    if rel.startswith("Mathematics-Physics/Free Energy/"):
        return NOT_PROSE
    if rel.startswith("Music/"):
        return NOT_PROSE
    if rel.startswith(("Patents/", "Computing-Electronics/", "Crafts-Skills/", "Mathematics-Physics/", "Cooking/", "Vehicles/")):
        return D
    return UNPLACED

def decide_mirror(rel, ext, base):
    m = rel[len("Collections/MirrorDirectory/"):]
    if ext not in TEXT_EXT:
        return None
    if m.startswith("Desktop/Desktop Archive/thesearecool/Blockchain-master/") and ext == ".pdf":
        return D
    if m.startswith("Desktop/Michael Rendier/Michael Rendier Written Work/"):
        if base.lower().startswith("quotes") or base == "Poetry Contents.rtf":
            return NOT_PROSE
        return N
    if m.startswith("Desktop/SpaceClaude/"):
        s = m[len("Desktop/SpaceClaude/"):]
        if "/archive/" in s or "removed_drafts" in s:
            return VERSION
        if re.match(r"19_Dimensional_Scalar_WordNet_Context_Propagation(\.pdf|_v4\.0.*\.pdf)$", s) or s == "Forward_Propagation_of_Information_DRAFT.pdf":
            return VERSION                                                    # earlier versions: v5.0 and the final Forward_Propagation are the ones listed
        if s in ("SemPriCon/SemPriCon_v3.0_word_list_map.pdf", "SemPriCon/SemPriCon_dict_english_v1.0.pdf"):
            return NOT_PROSE                                                  # a word list and a dictionary, not prose
        if ext == ".pdf" and (s.startswith(("FinalPapers/FourthAgePapers/", "downloads/", "RSA_reading/", "SemPriCon/")) or "/" not in s):
            return D
        return UNPLACED if ext == ".pdf" else NOT_PROSE
    if m.startswith("Desktop/Desktop Archive/"):
        s = m[len("Desktop/Desktop Archive/"):]
        if s == "Fault code scanner.pdf" or (s.startswith("thesearecool/") and ext == ".pdf"):
            return D                                                          # the crypto/blockchain whitepapers and papers
        return UNPLACED if ext in (".pdf", ".docx", ".odt") or s in ("coldfusion.wired.txt", "Cody's Shared/murphy.txt") or "bagua" in s.lower() else NOT_PROSE
    if m.startswith("Desktop/Michael Rendier/"):
        return UNPLACED if "guanghua" in m and ext in (".pdf", ".odt") and "manual" in base.lower() else NOT_PROSE
    return UNPLACED if ext == ".pdf" or base in ("stephenphillipscorpus.txt", "stick.ocr.docx") else NOT_PROSE

# ── gathering ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def has_text_layer(p):
    try:
        t = subprocess.run(["pdftotext", "-l", "3", "-q", p, "-"], capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return True                                                           # cannot tell: do not call it unreadable
    return sum(ch.isalnum() for ch in t) >= 150

def main():
    disk = []
    for d, ds, fs in os.walk(DOCS):
        ds[:] = sorted(x for x in ds if x not in ("empty", "_duplicates"))
        for n in sorted(fs):
            p = os.path.join(d, n)
            if os.path.isfile(p) and not os.path.islink(p):
                disk.append(p)
    items = []                                                                # (display, kind, class, sha_or_None, path, member)
    for p in disk:
        rel = os.path.relpath(p, DOCS)
        c = decide(rel)
        if c is None:
            continue
        if p.lower().endswith(".zip"):
            if c in (N, D):
                with zipfile.ZipFile(p) as z:
                    for i in z.infolist():
                        if i.is_dir() or os.path.splitext(i.filename)[1].lower() not in ZIP_TEXT_EXT:
                            continue
                        items.append((f"{tilde(p)} :: {i.filename}", "zip", c, None, p, i.filename))
            continue
        items.append((tilde(p), "file", c, None, p, None))
    # hash everything that is a candidate for D or N, then drop bytes already listed (disk first, then zip members)
    cand = [i for i in items if i[2] in (D, N)]
    def h(i):
        if i[1] == "file":
            return sha_file(i[4])
        with zipfile.ZipFile(i[4]) as z, z.open(i[5]) as f:
            hh = hashlib.sha256()
            for b in iter(lambda: f.read(1 << 20), b""):
                hh.update(b)
            return hh.hexdigest()
    with ThreadPoolExecutor(4) as ex:
        hashes = list(ex.map(h, cand))
    ocr_targets = [i for i in cand if i[1] == "file" and i[4].lower().endswith(".pdf")]
    with ThreadPoolExecutor(4) as ex:
        layers = dict(zip([i[0] for i in ocr_targets], ex.map(lambda i: has_text_layer(i[4]), ocr_targets)))
    kept, dups, lists = {}, [], {D: [], N: []}
    needs_ocr, empties = [], []
    for kind_pass in ("file", "zip"):
        for i, hs in zip(cand, hashes):
            if i[1] != kind_pass:
                continue
            if i[1] == "file" and os.path.getsize(i[4]) == 0:
                empties.append(i[0]); continue
            if hs in kept:
                dups.append((i[0], kept[hs])); continue
            kept[hs] = i[0]
            if i[1] == "file" and i[4].lower().endswith(".pdf") and not layers.get(i[0], True):
                needs_ocr.append((i[0], i[2])); continue
            lists[i[2]].append(i[0])
    for c in lists:
        lists[c].sort()
    stamp = time.strftime("%Y-%m-%d")
    def write(name, head, lines):
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write("\n".join(f"# {x}" for x in head) + "\n" + "\n".join(lines) + "\n")
    common = ["Locations only, one per line. ~ is the home directory; 'X.zip :: member' is a file inside a zip (not extracted).",
              "Judged by mode of discourse from title/author/shelf and short samples; not every file was read. Duplicated bytes are listed once (duplicates_skipped.tsv).",
              "These are lists, not weights: any weight built on them is ASSIGNED, never computed. Generated by build_prose_lists.py"]
    write("granular_dissertation_prose.txt", [f"GRANULAR 'DISSERTATION' PROSE: prose that explains, argues, proves or specifies. {len(lists[D])} entries. {stamp}"] + common, lists[D])
    write("narrative_prose.txt", [f"NARRATIVE PROSE: prose that tells, imagines, recounts or speaks in a voice. {len(lists[N])} entries. {stamp}"] + common, lists[N])
    dups_tsv = [f"{a}\t{b}" for a, b in sorted(dups)]
    with open(os.path.join(OUT, "duplicates_skipped.tsv"), "w", encoding="utf-8") as f:
        f.write("skipped (same bytes as the kept file)\tkept\n" + "\n".join(dups_tsv) + "\n")
    # ── not_placed.txt ──
    sec = {}
    for i in items:
        if i[2] in (NOT_PROSE, NON_ENGLISH, UNPLACED, VERSION, CONVERT):
            sec.setdefault(i[2], []).append(i[0])
    sections, private = [], []                                                 # private: personal-looking file names; written to a git-ignored file (this repo is public)
    def block(title, lines, to=None):
        t = sections if to is None else to
        t.append(f"\n## {title} ({len(lines)})"); t.extend(sorted(lines))
    block("NEEDS OCR: classified, but the PDF has no text layer", [f"{p}    # {'dissertation' if c == D else 'narrative'}" for p, c in needs_ocr])
    block("NEEDS CONVERSION: Publisher/Works files that no text tool here reads", sec.get(CONVERT, []))
    block("NON-ENGLISH (the monad speaks English)", sec.get(NON_ENGLISH, []))
    block("EARLIER VERSIONS of a listed text (the other version is listed)", sec.get(VERSION, []))
    block("NOT CLEAR which mode (read and place later)", sec.get(UNPLACED, []), private)
    block("NOT PROSE (catalogues, charts, forms, logs, lists, phone and card notes, generated pages)", sec.get(NOT_PROSE, []), private)
    block("ZERO-BYTE FILES outside the empty/ folder", empties)
    # Sacred Texts, by book
    sa = f"{DOCS}/{ST}"; rows = []
    title_re = re.compile(rb"<title[^>]*>(.*?)</title>", re.I | re.S)
    for s in sorted(os.listdir(sa)):
        sp = f"{sa}/{s}"
        if not os.path.isdir(sp):
            continue
        for b in sorted(os.listdir(sp)):
            bp = f"{sp}/{b}"
            if os.path.isdir(bp):
                if s == "bib" and b == "poly":
                    rows.append(f"{tilde(bp)}/    # Polyglot Bible chapter pages in several languages, {sum(1 for _ in os.scandir(bp))} files: NOT English prose")
                    continue
                n = sum(1 for _, _, fs in os.walk(bp) for x in fs if x.lower().endswith((".htm", ".html", ".txt")))
                t = ""
                for idx in ("index.htm", "index.html"):
                    if os.path.exists(f"{bp}/{idx}"):
                        m = title_re.search(open(f"{bp}/{idx}", "rb").read(6000))
                        t = re.sub(r"\s+", " ", m.group(1).decode("latin-1")).strip() if m else ""
                        break
                rows.append(f"{tilde(bp)}/    # {t[:90]} [{n} pages]")
            elif b.lower().endswith((".htm", ".html", ".txt")) and b != "index.htm":
                rows.append(tilde(bp))
    block("SACRED TEXTS MIRROR (20 000 pages, MIXED scholarly studies, primary texts, myths): listed by book, to be split book by book; # shows the page title", rows)
    head = ["NOT PLACED IN EITHER LIST, with the reason.", *common[:1], f"Generated {stamp} by build_prose_lists.py"]
    write("not_placed.txt", head, sections)
    write("not_placed_private.txt", ["NOT PLACED, the part with personal-looking file names (letters, medical notes, cards, phone lists). Git-ignored: this repository is public.", f"Generated {stamp} by build_prose_lists.py"], private)
    print(f"dissertation: {len(lists[D])}  narrative: {len(lists[N])}  duplicates skipped: {len(dups)}  needs OCR: {len(needs_ocr)}  "
          f"not clear: {len(sec.get(UNPLACED, []))}  not prose: {len(sec.get(NOT_PROSE, []))}  non-English: {len(sec.get(NON_ENGLISH, []))}  versions: {len(sec.get(VERSION, []))}  convert: {len(sec.get(CONVERT, []))}")

if __name__ == "__main__":
    main()
