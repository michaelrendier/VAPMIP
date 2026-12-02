# NewSynsets CHANGELOG

## 2026-12-01
- Directory created. `synset_store.py`: `WordNet.bin` (117,659 synsets, 13 MB), journal, replay. Tests T1–T8 (T1: every synset's 19-vector and gamma_radial equals `wordnet_boxkite`).
- `textkit.py`, `sample_prose.py` (8 MB narrative, 8 MB dissertation; 25 and 102 files).
- `register_contrast.py`, `edge_reader.py` (P1–P7), `edge_pilot.py`, `edge_audit.py`.
- `typo_variants.py` + tests. Found and fixed in the pilot: WordNet has no closed-class words (every "the" looked like a typo); contractions mapped wrongly (don't -> don); archaic/foreign tokens "corrected" (thee -> the) -> document-spread rule.
- `ingest_pilot.py`: full cycle with replay check (byte-identical). `granularity.py`: reading-level scale.
- README, NOTEPAD, TODO, CHANGELOG, `.gitignore`.
- (later) `exposure_usage_stats.py`, `astro_exposure.py`: exposure/usage statistics; NOTEPAD, TODO updated. Fixed: domain-owned rule echoed domain size.
- 2026-12-02 `frame_lab.py`: fixed vs dynamic frames, pathway-word domain test, seven-strut independence (Brown corpus). Failed measure kept in NOTEPAD (exact-pattern precision).
