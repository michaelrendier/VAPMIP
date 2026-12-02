# NewSynsets: creating and updating synsets as the monad learns

*Entry page, written 2026-12-01. Same page layout as `Broca/` and `Wernicke/`. Work in progress: pilot results below are from 8 MB samples, not the full ingest.*

**What is here.** WordNet 3.0 has 117,659 synsets, and every word the monad meets that WordNet lacks (names, post-2006 coinages such as *blockchain*, technical words) has no relation counts, so no 19-vector and no `gamma_radial`. This directory holds the machinery to **add** synsets and **update** the 19 relation counts of existing ones from text, and the experiments that say whether text alone carries enough to do so reliably. Everything runs with `VAPMIP/.venv/bin/python`, from this directory.

**The idea in four lines.**
1. `WordNet.bin` holds every synset: the 19 WordNet counts (frozen), a separate learned delta per relation, and per-word narrative/dissertation usage. Effective count = base + delta; the vector is `compress_count` of that, the same function as `wordnet_boxkite.py`.
2. Only **defined** edges (a sentence states the relation in a fixed frame) change the counts. Distributional neighbours stay in the English field.
3. The journal (`WordNet.journal.jsonl`, append-only) is the truth. The `.bin` is a snapshot that `replay()` rebuilds byte for byte. A wrong edge is retracted by a later event; both stay.
4. Words carry two usage tallies, `narrative` and `dissertation`, plus the reading level (Flesch-Kincaid grade, cited formula) of the sentences they were used in. A sliding scale (k-12 … PhD) answers "what is the best way to say this word".

**Read first, in this order**
1. `NOTEPAD.md`: what was measured, the failures, the open questions (newest first).
2. `TODO.md`, `CHANGELOG.md`.
3. `synset_store.py`: the store (docstring is the file format and the rules).

| file | what |
|---|---|
| `synset_store.py` | `WordNet.bin` build / load / save; `new_synset`, `add_edge` (reciprocals, no double count of WordNet's own edges), `retract`, `seen`, `observe_words`, `alias`, `replay` |
| `textkit.py` | sentences, tokens, syllables, Flesch-Kincaid grade |
| `sample_prose.py` | draws the 8 MB samples from `../Wernicke/prose_lists/` (locations only; samples stay local) |
| `register_contrast.py` | narrative vs dissertation: sentence length, grade, WordNet coverage, relation profile, per-word register share |
| `edge_reader.py`, `edge_pilot.py`, `edge_pilot_lib.py`, `edge_audit.py` | defined-edge patterns P1–P7; agreement with WordNet; hand-audit printer |
| `typo_variants.py`, `typo_pilot.py` | keyboard-neighbour typo model (US QWERTY), variants (inflection, UK/US, hyphen, contraction), unplaced |
| `ingest_pilot.py` | the whole cycle on the samples into `WordNet.pilot.bin`, with the replay check |
| `frame_lab.py` | fixed vs dynamic sentence frames, pathway-word domain test, seven-strut independence (Brown) |
| `granularity.py` | reading-level scale and `best_way_to_say` |
| `exposure_usage_stats.py`, `astro_exposure.py` | exposure (dissertation: times seen) and usage (narrative: rate per million) statistics |
| `tests/` | pytest: store (T1–T8), typo/variants (K, V, F) |

**Not committed** (`.gitignore`): `*.bin`, `*.journal.jsonl`, `samples/` (copyrighted text from `~/Documents`), `out/`. The scripts that make them are committed.
**Not touched:** `PtolC/monad3_c.bin`. Writing learned rows into a copy of it is `live_vocabulary.bin_rows` / `repack_monad3c`, a later step.

Licence: Proprietary, all rights reserved (`../../LICENSE`).
