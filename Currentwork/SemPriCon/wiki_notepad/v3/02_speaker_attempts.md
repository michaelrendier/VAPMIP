# v3 · speaker attempts (live log; newest last)

Each attempt = one set of changes to `clean/TestMonad_{english,chinese}_v3.py`, tagged `# TESTMONAD-<tag>` in the code. The historic example is `monad_py.Monad.speak` (eb28ce8); every attempt changes the speakers, never the historic port. Version increases (v4…) start a new file set and a new page.

## Attempt 1 — copy of the engine step (2026-10-22 morning)
F1 floor without GAP · F2 funnel trace · C1–C3 (Chinese: Han-only labels, character surface, no separators).
Result: replies '' for all prompts. Funnel: 0–2 vocabulary slots above the floor, none through the phase gate.

## Attempt 2 — words selected, sentences spoken (2026-10-22)
| tag | change | why |
|---|---|---|
| S1 | spread radius and decay rescaled by mean vocabulary spacing g = N/\|vocab\| (radius max(3, ⌈3g⌉), decay 1/g) | the engine's ±3-slot, e^-dn spread assumed a 25 000-word store (g≈1). English v3 has 732 words (g 34), Chinese 996 (g 25): the spread never reached another word |
| S2 | `say()`: English = Fermat spaces read as spaces, capital, full stop; Chinese = 。 | the reply as a sentence; the raw reply with separators is still printed |
| F3 | `SEP` was `range(0x200B, 0x2004)` (empty) → set of the eight Fermat spaces (U+2003–2009, U+200B) | separators were never recognised, words ran together. Same slip remains in `tools/v3_speak.py` (not touched) |

Result (wick, engine zeros):
| speaker | prompt | reply |
|---|---|---|
| english | what is your name | Bond free zone rake. |
| english | water fire | Sheaf browse subject allege. |
| chinese | 水 火 | 炟氣炬汧灣求沆炭污。 |
| chinese | 人 大 | 奄仂夥外以仙仄仗。 |
Funnel (english, 'what is your name'): vocab 732 → J above floor 11 → phase gate 4 → accepted 4.

## Attempt 3 — WordNet last layer for English (2026-10-22)
| tag | change | why |
|---|---|---|
| W1 | `TestMonad_english_v3.py --wordnet [--order given\|english\|chain\|all]`: the chosen words go through `EnglishSpeaking/english_speaking_wordnet.py` (WordNet senses chosen jointly, edges between them, three word orders) | Cody: English speakers use the original WordNet method as the last layer; the same reply compared in Chinese-walk (`given`) order and in English order. Needs nltk: installed in `SemPriCon/.venv` (all code runs there; `~/nltk_data` was chmod go-w for nltk 3.10.4) |
Result: 'water fire' → given "Sheaf browse subject allege." · english "Sheaf alleges browse subject." · chain "Browse subject sheaf allege." Senses: sheaf=bundle.n.02, browse=browse.n.01, subject=subject.n.01, allege=allege.v.01. Layer alone: dog bark loud cat → dog.n.01, bark.n.01 (tree bark: wrong for the dog), loud.a.01, cat.n.01.
Limits: no determiners or tense; sense choice by relatedness only, weak on short lists; the english order is a plain S V O template.
Not yet: the pair speaker (Chinese-selected slots, assigned English words, both word orders); WordNet edges on the English side of the assignment.

## Findings
- **The v3 bins have no A-edges** (0 edges, β at ground state everywhere): each word was learned alone, one call per list row, so there is no co-occurrence. Selection in v3 is ring proximity only (spread), not association. Any "sentence" is the set of vocabulary words near the heard slots, in golden-walk order.
- **Chinese neighbours are structural, as M4 predicts**: 水 火 returns characters with the water and fire radicals (炬 炭 炟 / 汧 灣 沆 污) and 氣 — the dictionary-order address keeps radical classes together. The English neighbours (bond, free, zone, rake) are spelling neighbours: the slot is a function of spelling (requirement F2), so they are not related in meaning. This is expected; it is the thing under test.
- The phase gate `cos(γ_k/2 + φ_rot) > 0` removes about half of the candidates at random; kept as in the engine.
- Run on the assignment bin, the English speaker returns a mix of English words and Chinese characters (`fen 氣 求 沆 污 cause`): the bin holds both languages, so the pair speaker `TestMonad_chinese_english_v3` is needed to emit only the assigned language. Not built.

## Next candidates (small, mine) / (large, to discuss)
- small: let the walk stop on a sentence-length rule instead of exhausting candidates; report J per word; ask which of the 1 024 list words a reply used.
- large: edges (a learning pass over sentences or the WordNet definitions) so selection can use association, not only distance; the pair speaker; how a Chinese reply should be ordered (walk order is not syntax).
