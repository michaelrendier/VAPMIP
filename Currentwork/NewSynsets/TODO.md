# NewSynsets TODO (2026-12-01)

## Decisions made by Cody, 2026-12-01
- Input to the 19-vector = DEFINED edges only; distributional neighbours may appear in the output (English field), labelled inferred.
- Names: both an instance synset and an English-field entry.
- Typos: keyboard-dependent test first; then variants; a thesaurus (largest obtainable) comes later; "worthy of a new synset" = non-standard-usage query (later), unless marked [sic].
- Everything works from `monad3_c.bin`; this directory prepares the synset side only.
- Every word gets a narrative weight and a dissertation weight (Prime Directives I and II).
- Sliding scale of granularity (k-12, college, masters, PhD).

## Open
- [ ] Defined-edge precision is about half (hand audit, N=30 per register). Tighten list-boundary and head rules; re-audit with 100 edges each.
- [ ] Words of polysemous Y (1,088 of 1,222 edges in the pilot): needs a sense choice. Options: gloss overlap, `UsageStore.disambiguate`, SemCor first sense. Not before Cody decides.
- [ ] More defined-edge frames: "called/known as" (aliases), "X, or Y" (synonyms), morphology (non-X), "consists of/has", titles for names. Each with a pattern id and a test.
- [ ] Typo model for scraped text is a different problem (hyphenation truncations: nym, tion, publica; OCR). Keep the keyboard model for hand-typed text only.
- [ ] Archaic/dialect/foreign tokens (thee, hath, aye, von, del): a register or language tag instead of a synset.
- [ ] Phonetic row for new words (cannot be spoken without one).
- [ ] Thesaurus ingest (synonym sets) -> `alias` / shared-synset events.
- [ ] Non-standard-usage query for new coinages (needs outbound requests with a Mozilla UA; public sources only).
- [ ] Per-register bins in `monad3_c.bin` format (granular bins = weight layers).
- [ ] Journal size: usage batches are 13 MB for 2.7 M tokens; plan for 0.5 GB at 100 M tokens (compress / roll over).
- [ ] Write learned rows to a COPY of `monad3_c.bin` (`live_vocabulary.repack_monad3c`), reload in `ptol`, check `ptol -M word` shows the new gamma.
- [ ] Reading level confounds register with difficulty (use = 8.5 narrative, 12.8 dissertation). Decide whether the scale is per register.
