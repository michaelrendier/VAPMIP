# RESULTS (run 2026-12-15 15:14, 6 s to ingest)

Train 27421 sentences, evaluation sample 8000 held-out sentences (0 positions). Split stratified by genre (the corpus is stored genre by genre), PREREG read that way.

- unigram (order 0)                                              top-1 accuracy 0.259   bits per symbol 4.462
- previous symbol (order 1)                                      top-1 accuracy 0.318   bits per symbol 3.707
- two symbols, constructor CLASS only (DET/PREP/CONJ/AUX/PRON)   top-1 accuracy 0.320   bits per symbol 3.735
- two symbols, constructor WORD (full model, no topic)           top-1 accuracy 0.338   bits per symbol 3.601
- full model WITH topic                                          top-1 accuracy 0.335   bits per symbol 3.753

**H1** full model minus best baseline (two symbols, constructor CLASS only (DET/PREP/CONJ/AUX/PRON)): accuracy difference 0.018 (95% CI 0.017 to 0.019): **PASS**
    vs unigram (order 0)                                              0.079 (0.077 to 0.081)
    vs previous symbol (order 1)                                      0.020 (0.019 to 0.022)
    vs two symbols, constructor CLASS only (DET/PREP/CONJ/AUX/PRON)   0.018 (0.017 to 0.019)
**H2** topic frame: bits per symbol saved -0.1524 (95% CI -0.1581 to -0.1474): **FAIL**
    top-1 accuracy change with topic -0.0031 (-0.0046 to -0.0018)
**H3** learning curve (bits per symbol on 2,500 held-out sentences): 10% ingested: 3.762 (no topic), 4.099 (topic); 25% ingested: 3.681 (no topic), 3.935 (topic); 50% ingested: 3.631 (no topic), 3.829 (topic); 100% ingested: 3.602 (no topic), 3.752 (topic) : **PASS**
    the same 6,000 sentences ingested in two different orders give identical counts: **PASS**
**H4** next word in an open slot, top-10 hit rate: with topic 0.111, without 0.146; difference -0.034 (95% CI -0.036 to -0.032): **FAIL**
**H5** history from the word's own most frequent POS instead of gold tags: top-1 accuracy 0.328 (gold history 0.338; drop 0.010)
**C1** model trained on word-order-shuffled sentences: accuracy 0.265, real-order model beats it by 0.073 (95% CI 0.071 to 0.075): **PASS** (must lose)
**C2** topic labels shuffled in training: bits saved by topic -0.1842 (95% CI -0.1889 to -0.1799): **PASS** (must give no gain)

## The tree of next symbols (demonstration; counts from the first half of Brown, 27,421 sentences)

Evaluation positions in the 8,000 held-out sentences: 157256 (the line above printed 0: a placeholder in the script).

```
prefix the  topic None
NOUN    p=0.677  words af, time, man, state
  of      p=0.215  [of]
  NOUN    p=0.170  words af, time, man, state
  </S>    p=0.100
ADJ     p=0.262  words other, new, such, first
  NOUN    p=0.794  words af, time, man, state
  ADJ     p=0.081  words other, new, such, first
  and     p=0.022  [and]
VERB    p=0.034  words said, made, must, make
  NOUN    p=0.875  words af, time, man, state
  ADJ     p=0.057  words other, new, such, first
  VERB    p=0.012  words said, made, must, make
```
```
prefix he  topic None
VERB    p=0.600  words said, made, must, make
  ADV     p=0.095  words not, when, then, only
  the     p=0.088  [the]
  to      p=0.075  [to]
was     p=0.114  [was]
  VERB    p=0.371  words made, going, found, used
  ADV     p=0.177  words not, still, only, too
  ADJ     p=0.158  words able, dead, sure, ready
had     p=0.080  [had]
  VERB    p=0.482  words come, gone, made, seen
  ADV     p=0.105  words not, never, ever, always
  been    p=0.096  [been]
```
```
prefix the NOUN  topic None
of      p=0.215  [of]
  NOUN    p=0.387  words course, af, god, life
  the     p=0.258  [the]
  ADJ     p=0.114  words such, new, american, other
NOUN    p=0.170  words af, time, man, state
  NOUN    p=0.240  words af, time, man, state
  </S>    p=0.137
  VERB    p=0.104  words said, made, must, make
</S>    p=0.100
```
```
prefix the NOUN VERB  topic None
NOUN    p=0.097  words af, time, man, state
  NOUN    p=0.160  words af, time, man, state
  </S>    p=0.143
  of      p=0.086  [of]
the     p=0.082  [the]
  NOUN    p=0.725  words state, world, way, house
  ADJ     p=0.222  words first, same, other, new
  VERB    p=0.033  words united, following, planning, armed
ADV     p=0.081  words not, when, then, only
  ADV     p=0.118  words not, when, then, only
  </S>    p=0.113
  ADJ     p=0.085  words other, new, such, first
```
```
prefix the NOUN VERB  topic religion
the     p=0.091  [the]
  NOUN    p=0.663  words church, world, lo, lord
  ADJ     p=0.298  words same, first, other, only
  VERB    p=0.017  words opening, cultured, following, increasing
NOUN    p=0.091  words god, church, world, man
  of      p=0.141  [of]
  </S>    p=0.116
  to      p=0.082  [to]
to      p=0.087  [to]
  VERB    p=0.403  words say, become, give, ask
  the     p=0.104  [the]
  NOUN    p=0.084  words god, earth, death, life
```
```
prefix the NOUN VERB  topic news
NOUN    p=0.155  words mrs., mr., state, home
  NOUN    p=0.249  words mrs., mr., state, home
  </S>    p=0.112
  VERB    p=0.072  words said, made, united, get
the     p=0.107  [the]
  NOUN    p=0.777  words state, city, administration, house
  ADJ     p=0.147  words first, new, last, other
  VERB    p=0.050  words united, housing, winning, aged
</S>    p=0.067
```
