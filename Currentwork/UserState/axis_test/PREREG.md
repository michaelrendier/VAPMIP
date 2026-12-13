# Axis-list test for "calming the conversation": PRE-REGISTRATION (written 2026-12-12 before any run)

Lists (Cody + me, 2026-12-12). All three share DA, 5HT, ACh, CB, CORT, GABA; they differ ONLY in the 7th axis:
 A = shared six + ORX (orexin)    B = shared six + GLU    C = shared six + OXT
Also scored for context: NE (norepinephrine). Nothing is fitted: every axis is a FIXED signed score from independent text meters (NRC Emotion Lexicon counts, Empath category counts,
the arousal features of VAPMIP/user_state.py, small assigned word lists below). GoEmotions human labels are the ANSWER KEY ONLY and never enter an axis.

Axis scores (per comment, counts of surface-or-lemma matches; signed = high pole minus low pole):
 CORT  threat load      = NRC fear + NRC anger + profane + Empath(fear, nervousness, aggression, rage, anger, violence)
 NE    arousal          = exclamation marks + ALL-CAPS words
 DA    drive/salience   = NRC anticipation + NRC joy + Empath(optimism, celebration, fun) - NRC sadness
 5HT   steadiness       = NRC trust + Empath(contentment, politeness, order) - (NRC anger + NRC disgust + profane + Empath(aggression, irritability, exasperation))
 ACh   clarity          = -(Empath confusion + question marks + hedges)
 CB    play/levity      = Empath(cheerfulness, fun, play, celebration, ridicule, childish) + laughter tokens {lol, lmao, lmfao, haha, hahaha, hehe, rofl, 😂, 🤣}
 GABA  brake            = Empath(warmth, sympathy, giving, listen) - (profane + ALL-CAPS words + repeated punctuation)
 GLU   overdrive        = repeated punctuation + letter elongation + capital-letter share (x10)
 OXT   rapport          = NRC trust + Empath(affection, love, friends, sympathy, warmth, giving, politeness) + {thanks, thank, appreciate, sorry, please}
 ORX   wakefulness      = Empath(sleep, night) + {tired, sleepy, exhausted, awake, insomnia, nap, yawn, asleep}
State distance of a list = Euclidean norm of the per-axis z-scores (z over ALL 58,011 comments), i.e. distance from the population norm in SD units ("most work within 1 SD").

Gold sets (>= 2 raters): NC = anger, annoyance, disgust, fear, nervousness (needs calming). PLAY = amusement (not NC). NEU = neutral only. POS = admiration, approval, gratitude, joy, love, optimism, pride, relief, caring (not NC). CONF = confusion (not NC).
Metrics (AUC of the list distance, 1.0 perfect, 0.5 none; 95% bootstrap CI, 200 resamples, paired for list differences):
 M1 NC vs everything else   M2 NC vs PLAY (harmless irrational left alone)   M3 NC vs NEU   M4 NC vs POS   M5 CONF vs NEU
Extras reported: each axis alone (M1), leave-one-out per list, add-one onto the shared six, axis correlation matrix.
A difference counts only if its paired CI excludes 0. Failures and collinearity are reported as data.
