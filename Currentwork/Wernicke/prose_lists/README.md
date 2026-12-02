# Prose lists for the monad: dissertation prose and narrative prose

*2026-12-01. Generated from `~/Documents` by `build_prose_lists.py` (re-run it after the library changes). Locations only; nothing is copied or moved.*

The monad speaks English through a maths-and-philosophy model, so the usage it learns from should come in two registers, and the weights should be composed of a **dissertation weight** and a **narrative weight** (Prime Directive I, the analytical mind; Prime Directive II, the thinking mind). These lists identify the sources. **They are not weights.** Any number built on them is ASSIGNED, not computed, and must be labelled so.

## What is in each list

| file | what | entries |
|---|---|---|
| `granular_dissertation_prose.txt` | prose that **explains, argues, proves or specifies**: papers, textbooks, patents, manuals, encyclopedia entries, reference works | 3,392 |
| `narrative_prose.txt` | prose that **tells, imagines, recounts or speaks in a voice**: fiction, memoir, poetry, essayistic philosophy, scripture as story | 1,034 |
| `not_placed.txt` | what is in neither: no text layer (OCR), unreadable formats, non-English, earlier versions, and the Sacred Texts mirror listed by book | see file |
| `not_placed_private.txt` | files whose mode is not clear, and non-prose (catalogues, charts, logs, notes). **Git-ignored**: it has personal-looking file names and this repository is public | local only |
| `duplicates_skipped.tsv` | a file whose bytes equal an already-listed file is not listed again (it would count twice): skipped path, kept path | 195 |

A line is `~/Documents/...`, or `~/Documents/.../X.zip :: member` for a file inside a zip (zips are not extracted).

## Where the entries come from

Dissertation (3,392): Stanford Encyclopedia of Philosophy entries 1,962 (`Collections/StanfordEncyclopedia/text/`); the DIY and survival zip 767; the blockchain, whitepaper, cryptography and RSA reading in the mirrored Desktop 499; your FourthAge and other papers 42; herbal, medical and psychedelic reference 130; the rest are manuals, textbooks and papers from the other shelves.
Narrative (1,034): about 986 novels and stories (the eBooks folders and their zips: fantasy, science fiction, horror, parody, military, general, children's), your own writing 15 (poetry, journeys, essays), the *Master Key of Reality* chapters 14, plus Enoch, the Book of Eris, Kafka, Milton, Gibran, Hesse, Huxley's *Doors of Perception*, Hofmann's memoir, the Whiskytown newspapers and a few others.

## What to know before using them

* **Judged, not fully read.** The mode was decided from title, author, shelf and short samples. About 4,400 files were not read.
* **Narrative is mostly genre fiction.** For a maths-and-philosophy voice the narrative-philosophy sources are a small part of it: *Master Key of Reality*, Gibran, Hesse, Kafka, Milton, Huxley, Hofmann, the author's essays. A weight that simply followed file counts would make the narrative register fantasy and science fiction.
* **Dissertation is mostly encyclopedia, survival manuals and crypto papers.** Stanford alone is 58% of it.
* **60 files are classified but have no text layer** (scans): all 25 patents, and scanned papers and whitepapers. They are in `not_placed.txt` under NEEDS OCR with their class. PDFs inside the DIY zip were not checked.
* **Whiskytown 1800's** is 1850s newspaper dialect with deliberate misspellings ("yeou", "corncluded"): it is narrative, but it teaches spellings English does not use.
* **Master Key of Reality** is listed once per chapter (the `New/` versions); the `.DOC` and `.rtf` originals are under EARLIER VERSIONS. Your papers likewise list the newest version.
* **The Sacred Texts mirror** (20,866 pages) is mixed (primary texts, myths, scholarly studies) and is listed by book with its page title in `not_placed.txt`; it needs a book-by-book split. `bib/poly` (10,362 pages) is a polyglot Bible, not English.
* **Zero-byte files** were moved to `~/Documents/empty/` earlier and are not in any list.
* The two lists include some personal file names (for example in the author's Journeys folder). Review before pushing this folder.
