# Sanitizer / harness misses (append-only; newest first)

Every row is something the harness feed-out or the sanitizer let through, found by the miss detectors or by eye. A miss is logged here BEFORE it is fixed, and stays when fixed. For use in PTorrent later (the detectors in `harness.MISSES` ship with the code).

## 2026-12-11 — first sample, 12 SEP entries (every 160th of 1,962 sorted), html through the harness vs the site's own text/ copy
Finding that is NOT a miss: the harness output has 0 tokens the text/ copy lacks (checked on 2 entries); the text/ copy is 6-30% longer because it keeps bibliography, academic tools and related entries (dropped here on purpose).

| id | what got through | where | count (12 entries) | status |
|---|---|---|---|---|
| M1 | in-text footnote markers `word.[3]` | most entries | 84 | FIXED in feed-out (`_FOOTNOTE`), counted as `fixed:footnote_marker_stripped`; markers after a space (`and [1]`) are still only counted |
| M2 | LaTeX math `\(A\)` ... | propositional-function (412), science-mechanisms (49) | 461 | OPEN: belongs to the math handler (patterns.py `latex`); the harness only reports |
| M3 | blank-line placeholders `'__ is bought by __'` | propositional-function | 8 | OPEN: real content (blank slots); decide if kept |
| M4 | pipe-table rows `a | b | c` | fideism (a decision table) | 3 | OPEN: tables come out as pipes; flatten to cells? |
| M5 | editorial angle brackets `<other>` read as a tag | olivi | 3 | OPEN: detector FALSE POSITIVE (it is content); html2text kept them correctly |
| M6 | a bare URL inside prose | ayn-rand | 1 | OPEN: patterns.py `urls` removes it downstream |
| M7 | pages where `preamble`/`main-text` is absent (supplements, non-entry pages) | not in sample | - | untested: harness falls back to the whole page, so navigation chrome WOULD survive; add a chrome list when a supplement is sampled |
| M8 | LaTeX macro names as words (`mathsf`, ...) after html2text | SEP, seen as 'she called mathsf dark' in a shortest-path demo (word_paths/dijkstra_word_path.py) | not counted | OPEN: found by USING the output, not by the detectors; add a latex-macro detector (`latex_residue` only matches a backslash) |
