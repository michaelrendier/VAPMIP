# v3 · state of the bench (2026-10-22)
- Bins (read-only, `clean/`): test_english_v3, test_chinese_v3, test_chinese_english_v3 (sha256 in `clean/MANIFEST.tsv`, unchanged by the rename from `_v3.0`).
- Speakers built: TestMonad_english_v3, TestMonad_chinese_v3 — at attempt 2 both select words and speak a sentence (log: 02_speaker_attempts.md). NOT built: TestMonad_chinese_english_v3 (assignment speaker, the translator indicator), TestMonad_english_chinese_v3 (needs test_english_chinese_v3.bin, not built).
- Assessments: `clean/assessment/*_v3*` (run before the rename; discussed assessment runs still pending).
- Mappings: mirrored to `mappings/UNS`, `mappings/Flat`; `uns_mech --selftest` passes from there.
- To do (Cody): the 70 % matching definition (G1a); VLA/telescope side is separate (BulletCluster).
