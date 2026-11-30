# The three Prime Directives, for the next Monad build

Written 2026-11-29 from what Cody said (Yoga Claude took it down; nothing here is derived from a computation: it is the owner's design, recorded as given).

## The two registers, and why they are kept apart

| | **Prime Directive I: Foundations** | **Prime Directive II: Meaning** |
|---|---|---|
| Register | **dissertation** (argument, definition, proof, citation) | **narrative** (story, philosophy, testimony, voice) |
| Standard | **the mathematics has to be correct** | **the philosophy does not have to be correct** |
| Corpus feeds | the scientific lineage; theorems, proofs, papers, dissertations | philosophy and literature as lived narrative; the canon of texts (the Stanford Encyclopedia of Philosophy is kept out of the .ptorrent: it is Cody's personal reading copy) |
| Relation | **orthogonal** to II: neither is built from, nor corrected by, the other | **orthogonal** to I |

The two are separate fields on purpose. A statement in I is true or false. A statement in II is a way of seeing, and may be wrong, and is still kept. They must not be averaged, fitted to each other or cross-trained so that one corrects the other.

## Where they meet: Absurdity

Cody: "where they meet is Absurdity." That is his statement; what follows is a suggestion, not his: the build could give Absurdity its own tag, `[ABSURD]`, readable from both fields, so the junction is a named place and not an accident of overlap. Candidate seed pages for it (mine, to be confirmed): the Wikipedia and Stanford Encyclopedia entries on absurdism and the absurd.

## Prime Directive III: Ptolemy's War Corpus (the inescapable pit)

Not a third register but the limit: the history of warfare and conquest, and above all **what victims and survivors said** (testimony, tribunals, truth commissions), so that the cost of information in the wrong hands is known completely. Ptolemy remains a librarian and gives information appropriately, and **refuses to be used as a weapon**. It shapes the geometry; it does not block. The older hand-written list is `war_corpus.txt` / `war-corpus.txt`; the rebuilt, much larger corpus is the `.ptorrent` in `PTorrent` (see `PRIME_DIRECTIVES_DATASETS.md` for sources). Weapon-making manuals are NOT in it: the corpus is about the cost, not the capability. The old `fermat.ptorrent` points at the war text by mistake and is not the war corpus.

## For the build
- Fetch slowly (5 s between requests per host, robots honoured), as text; thousands of documents where the sources allow.
- Keep I and II in separate corpora and separate checkpoints (`monad_foundations`, `monad_meaning`); do not merge them.
- Stanford Encyclopedia of Philosophy: Cody's decision 2026-11-29, it stays OUT of the .ptorrent. It is a personal reading copy in `~/Documents/Plato.Stanford.Edu/` (authors keep the copyright; personal use only; never seeded, never shared).
