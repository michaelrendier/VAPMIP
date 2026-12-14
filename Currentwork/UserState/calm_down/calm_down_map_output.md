# calm down vs calming: the WordNet map (Stage A; WordNet only, no GoEmotions data read)

## The seeds and their radius-1 context (19 relations + antonyms + derivationally related forms)

### RESP: calm.v.01
* **calm.v.01**: make calm or still
  neighbours: agitate.v.02, comfort.v.01, compose.v.05, hush.n.01, letup.n.01, lull.v.01, pacify.v.01, reassure.v.01, repose.n.03, tranquilizer.n.01
  lemmas in the radius-1 map: 47

### USER: calm.v.03, lull.v.02
* **calm.v.03**: become quiet or calm, especially after a state of agitation
  neighbours: change_state.v.01, composure.n.01
* **lull.v.02**: become quiet or less intensive
  neighbours: hush.v.02, letup.n.01
  lemmas in the radius-1 map: 20

### FEEL: composure.n.01, calm.s.01
* **composure.n.01**: steadiness of mind under stress
  neighbours: aplomb.n.01, calm.s.01, calm.v.03, collected.s.01, compose.v.05, discomposure.n.02, disposition.n.01, repose.n.03, sedate.v.01
* **calm.s.01**: not agitated; without losing self-possession
  neighbours: calmness.n.03, composed.a.01, composure.n.01
  lemmas in the radius-1 map: 39

### NOUN: appeasement.n.01
* **appeasement.n.01**: the act of appeasing (as by acceding to the demands of)
  neighbours: pacification.n.01, placation.n.01, social_control.n.01
  lemmas in the radius-1 map: 8

### SRC: agitate.v.02, discomposure.n.02, agitation.n.01, agitation.n.03
* **agitate.v.02**: cause to be agitated, excited, or roused
  neighbours: agitative.s.01, arousal.n.01, bang.n.04, bother.v.05, calm.v.01, disturb.v.01, electrify.v.01, excitant.s.01, excitation.n.03, hype_up.v.01, pother.v.01, turn-on.n.01
* **discomposure.n.02**: a temperament that is perturbed and lacking in composure
  neighbours: composure.n.01, disposition.n.01, disquiet.n.02, perturbation.n.04, upset.v.02
* **agitation.n.01**: a mental state of extreme emotional disturbance
  neighbours: disturbance.n.02, dither.n.01, fret.n.01, psychological_state.n.01, tailspin.n.01
* **agitation.n.03**: the feeling of being agitated; not calm
  neighbours: calmness.n.03, feeling.n.01, fidget.n.01, stewing.n.01, stir.n.02, tumult.n.02, unrest.n.02
  lemmas in the radius-1 map: 81

## Overlap of the radius-1 lemma sets (Jaccard)

| | RESP | USER | FEEL | NOUN | SRC |
|---|---|---|---|---|---|
| RESP | 1.00 | 0.12 | 0.16 | 0.00 | 0.14 |
| USER | 0.12 | 1.00 | 0.20 | 0.00 | 0.09 |
| FEEL | 0.16 | 0.20 | 1.00 | 0.00 | 0.11 |
| NOUN | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 |
| SRC | 0.14 | 0.09 | 0.11 | 0.00 | 1.00 |

## Each GoEmotions label's distance (unweighted path length, minimum over its noun senses) to the seed sets

| label | to SRC (agitation) | to FEEL (composure, calm) | to RESP (make calm) | to USER (become calm) | nearer to | sense nearest SRC / FEEL |
|---|---|---|---|---|---|---|
| admiration | 3 | 4 | 5 | 6 | SRC | admiration.n.01 / admiration.n.01 |
| amusement | 4 | 5 | 6 | 6 | SRC | amusement.n.01 / amusement.n.01 |
| anger | 3 | 4 | 5 | 6 | SRC | anger.n.01 / anger.n.01 |
| annoyance | 2 | 4 | 3 | 5 | SRC | annoyance.n.04 / annoyance.n.04 |
| approval | 3 | 4 | 4 | 6 | SRC | approval.n.02 / approval.n.02 |
| caring | 4 | 5 | 6 | 7 | SRC | lovingness.n.01 / lovingness.n.01 |
| confusion | 3 | 4 | 5 | 5 | SRC | confusion.n.02 / confusion.n.03 |
| curiosity | 3 | 6 | 6 | 6 | SRC | curiosity.n.01 / curio.n.01 |
| desire | 2 | 3 | 6 | 5 | SRC | desire.n.01 / desire.n.01 |
| disappointment | 5 | 6 | 6 | 7 | SRC | disappointment.n.01 / disappointment.n.01 |
| disapproval | 3 | 4 | 5 | 6 | SRC | disapproval.n.01 / disapproval.n.01 |
| disgust | 3 | 4 | 5 | 6 | SRC | disgust.n.01 / disgust.n.01 |
| embarrassment | 3 | 4 | 4 | 5 | SRC | embarrassment.n.01 / embarrassment.n.01 |
| excitement | 1 | 4 | 2 | 4 | SRC | excitation.n.03 / excitation.n.03 |
| fear | 3 | 4 | 5 | 6 | SRC | fear.n.01 / fear.n.01 |
| gratitude | 2 | 3 | 6 | 5 | SRC | gratitude.n.01 / gratitude.n.01 |
| grief | 4 | 5 | 4 | 5 | SRC | grief.n.01 / grief.n.01 |
| joy | 3 | 4 | 4 | 6 | SRC | joy.n.01 / joy.n.01 |
| love | 3 | 4 | 5 | 5 | SRC | love.n.01 / love.n.01 |
| nervousness | 2 | 2 | 4 | 3 | tie | nervousness.n.02 / nervousness.n.03 |
| optimism | 2 | 2 | 4 | 3 | tie | optimism.n.02 / optimism.n.02 |
| pride | 2 | 3 | 6 | 5 | SRC | pride.n.01 / pride.n.01 |
| realization | 5 | 6 | 6 | 6 | SRC | realization.n.02 / realization.n.02 |
| relief | 4 | 5 | 3 | 3 | SRC | easing.n.02 / easing.n.01 |
| remorse | 4 | 5 | 7 | 7 | SRC | compunction.n.01 / compunction.n.01 |
| sadness | 2 | 3 | 5 | 4 | SRC | sadness.n.01 / gloominess.n.03 |
| surprise | 3 | 4 | 5 | 4 | SRC | surprise.n.01 / surprise.n.01 |

**Nearer to the agitation seeds (SRC):** admiration, amusement, anger, annoyance, approval, caring, confusion, curiosity, desire, disappointment, disapproval, disgust, embarrassment, excitement, fear, gratitude, grief, joy, love, pride, realization, relief, remorse, sadness, surprise
**Nearer to the feeling seeds (FEEL):** 
**Tied:** nervousness, optimism

The earlier assigned set (axis_test/PREREG.md) was NC = anger, annoyance, disgust, fear, nervousness; PLAY = amusement; POS = admiration, approval, gratitude, joy, love, optimism, pride, relief, caring.
