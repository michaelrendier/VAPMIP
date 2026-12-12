# v3 · the two speakers (2026-10-22)

Files: `clean/TestMonad_english_v3.py`, `clean/TestMonad_chinese_v3.py` (each reads its own `clean/test_{L}_v3.bin`, read-only). Run: `.venv/bin/python clean/TestMonad_{L}_v3.py [--bin P] [--exact-zeros] [prompt…]`. They import the mapping machinery from `mappings/{UNS,Flat}/` and `monad_pyu` from `tools/`.
Both are copies of the engine step `monad_py.Monad.speak` so the two language mechanisms can be compared; each deviation is tagged `# TESTMONAD-Fn` in the code.

| tag | where | what | why |
|---|---|---|---|
| F1 | both | `J_floor = J_max·0.01` (engine: `max(J_max·0.01, GAP)`) | in every v3 bin `J_max` (1e-5…6e-4) is below `GAP` 7.07e-4, so nothing could pass: **all three v3 bins spoke ''** with `tools/v3_speak.py`. A fault of the code against the goal, found, logged, and worked round in the speakers only; `monad_py` untouched |
| F2 | both | `tr['funnel']`: vocab → J above floor → phase gate → accepted | trace only; shows where candidates die |
| C1 | chinese | accept only a single Han character as the label | spelling rules (vowel ratio, hex, digits) mean nothing for a character |
| C2 | chinese | emit the character itself; no `near_canonical` spelling search | same |
| C3 | chinese | no Fermat-space separators between characters | Chinese text has no inter-word spaces; J/J_max stays in the trace |
| S1,S2,F3,W1 | both/english | see 02_speaker_attempts.md | attempts 2–3 |
| (E) | english | unchanged engine behaviour: `token_accept`, `near_canonical` (±50 slots), Fermat-space separators | the baseline mechanism |

## Hearing
Unknown tokens are addressed by the UNS mechanisms (M4 for a single Han character, M3 otherwise), matching `tools/v3_speak.py` (slots agree: what 16194, 水 9366). Note: `monad_pyu` loads its own `monad_py`; a speaker must patch `pyu.mp.word_coords`, not a second import (found while building: the first version heard slot 10031 for "what", the M1 flat address).
