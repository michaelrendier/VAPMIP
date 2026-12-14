# calm_down_test: RESULTS (PREREG.md committed bfb406d before this ran)

comments 58011; group sizes: user 50, resp 29, feel 71, noun 2; S meter lemmas 27, comments with any S match 10.

Lexicons used: **G_user** calm down, chill out, cool it, cool off, hush up, simmer down; **G_resp** appease, conciliate, console, gruntle, lenify, lull, mollify, pacify, placate, reassure, solace, soothe, tranquilize, tranquillise, tranquillize; **G_feel** aplomb, assuredness, calm, calmness, collected, composed, composure, discomposure, disposition, equanimity, equanimous, placidity, sang-froid, self-collected, self-possessed, serene, serenity, temperament; **G_noun** appeasement, calming, mollification, pacification, placation, propitiation, social control; **S** (27) agitating, agitation, agitative, arousal, discomfit, discompose, disconcert, excitant, excitative, excitatory, fidgetiness, hype up, mental condition, mental state, perturbation, pother, provoking, psych up, psychological condition, psychological state, stewing, swither, tailspin, tizzy, turn-on, unease, untune

## T1: what the action looks like in language (lift = share of the label set among comments with the group / its share overall)

| group | n | anger or annoyance lift [95 %] | caring, gratitude or approval lift [95 %] | verdict |
|---|---|---|---|---|
| user | 50 | 1.23 [0.25, 2.23] | 1.69 [0.98, 2.53] | P1 fails |
| resp | 29 | 0.85 [0.00, 2.13] | 1.46 [0.49, 2.43] | P2 fails |
| feel | 71 | 1.04 [0.35, 1.91] | 1.39 [0.69, 2.08] |  |
| noun | 2 | not evaluable (n < 20) | | |

**P3** (anger-or-annoyance share, user action minus feeling): +0.015 [-0.081, +0.115] → **fails**

### Label lifts per group (labels with at least 5 comments in the group; top 6)

* **user** (n=50): caring ×7.6 (9), neutral ×1.5 (23)
* **resp** (n=29): admiration ×2.0 (5), neutral ×0.9 (8)
* **feel** (n=71): caring ×7.1 (12), neutral ×1.7 (37)

### Mean signed axis z (the pole, not the distance)

| group | n | CORT | NE | DA | 5HT | ACh | CB | GABA | GLU | OXT | ORX |
|---|---|---|---|---|---|---|---|---|---|---|---|
| user | 50 | -0.20 | -0.15 | -0.25 | -0.06 | +0.27 | -0.00 | +0.06 | +0.16 | -0.29 | +0.23 |
| resp | 29 | -0.08 | -0.17 | -0.34 | +0.26 | +0.04 | +0.24 | +0.18 | -0.22 | +0.48 | +0.17 |
| feel | 71 | -0.03 | -0.18 | -0.22 | -0.08 | +0.26 | +0.02 | +0.10 | +0.01 | -0.15 | +0.04 |
| rest | 57895 | +0.00 | +0.00 | +0.00 | -0.00 | -0.00 | -0.00 | -0.00 | +0.00 | -0.00 | -0.00 |

## T2: the WordNet-seeded agitation meter S against the signed axes (AUC; positive set against the negative set; 95 % bootstrap over comments)

| positive set | against | n pos | S | best signed axis (AUC) | S minus best [95 % paired] |
|---|---|---|---|---|---|
| NC | rest | 6448 | 0.500 | 5HT low 0.712 | -0.212 [-0.217, -0.207] |
| NC | PLAY | 6448 | 0.500 | CORT high 0.732 | -0.232 [-0.240, -0.225] |
| NC | NEU | 6448 | 0.500 | CORT high 0.707 | -0.207 [-0.213, -0.201] |
| AR | rest | 7494 | 0.500 | 5HT low 0.677 | -0.177 [-0.182, -0.172] |
| AR | PLAY | 7494 | 0.500 | CORT high 0.705 | -0.205 [-0.212, -0.197] |
| AR | NEU | 7494 | 0.500 | CORT high 0.679 | -0.179 [-0.184, -0.173] |

### Every registered signed axis on every set (AUC; positive set against the negative set)

| positive set | against | CORT high | 5HT low | NE high | S |
|---|---|---|---|---|---|
| NC | rest | 0.701 | 0.712 | 0.484 | 0.500 |
| NC | PLAY | 0.732 | 0.708 | 0.482 | 0.500 |
| NC | NEU | 0.707 | 0.698 | 0.500 | 0.500 |
| AR | rest | 0.674 | 0.677 | 0.510 | 0.500 |
| AR | PLAY | 0.705 | 0.673 | 0.506 | 0.500 |
| AR | NEU | 0.679 | 0.662 | 0.522 | 0.500 |

**P4** Spearman ρ(S, CORT high) = -0.001 → **holds** (registered: |ρ| < 0.5)
**P5** NC against PLAY: AUC of S = 0.500 [0.500, 0.500] → **fails** (registered: range excluding 0.5; the unsigned distance of 12-12 was 0.488)
