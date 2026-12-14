# typical_steps round 3: RESULTS (the constructor test with the connecting words kept)

PREREG_3_connectors_kept.md committed 6ae776c before any round-3 model ran; its AMENDMENT (null-context control) committed 6fa63d0 after the first connector results were seen (kept as results_connectors_first.json). Rules applied mechanically by analyze3.py.

## 0. What the first connector results taught (the selection effect), shown

A model is scored only on steps whose exact (context, target) pair was read in training, so a sparser context always looks better on its own covered steps. The null contexts (the base context plus a label that cannot know the target) measure it: pure-noise Δ against the reference, by coverage.

| corpus | task / reference | noise coverage → Δ (bits) at m = 2, 8, 32, 128, 512, 2048, 8192 |
|---|---|---|
| horror | A / A1 | 100 % → +0.00, 100 % → +0.00, 100 % → +0.01, 99 % → +0.01, 96 % → +0.03, 82 % → +0.15, 56 % → +0.57 |
| horror | A / U | 100 % → +0.00, 100 % → +0.02, 100 % → +0.04, 100 % → +0.06, 100 % → +0.08, 99 % → +0.08, 95 % → +0.09 |
| horror | A / A4 | 98 % → -0.00, 96 % → +0.00, 93 % → +0.01, 88 % → +0.03, 78 % → +0.07, 61 % → +0.21, 36 % → +0.73 |
| horror | B / B0 | 91 % → +0.01, 81 % → +0.05, 65 % → +0.18, 44 % → +0.47, 23 % → +1.24, 9 % → +2.62, 4 % → +4.41 |
| horror | B / B1 | 18 % → +0.27, 9 % → +0.96, 5 % → +1.67, 3 % → +2.36, 2 % → +2.50, 2 % → +2.46, 2 % → +2.46 |
| fantasy | A / A1 | 100 % → +0.00, 100 % → +0.00, 100 % → +0.00, 99 % → +0.01, 96 % → +0.02, 84 % → +0.14, 57 % → +0.55 |
| fantasy | A / U | 100 % → +0.00, 100 % → +0.02, 100 % → +0.03, 100 % → +0.05, 100 % → +0.06, 99 % → +0.07, 96 % → +0.06 |
| fantasy | A / A4 | 98 % → +0.00, 96 % → +0.00, 94 % → +0.01, 88 % → +0.02, 79 % → +0.06, 63 % → +0.21, 37 % → +0.71 |
| fantasy | B / B0 | 92 % → +0.00, 82 % → +0.04, 67 % → +0.18, 45 % → +0.55, 23 % → +1.43, 10 % → +2.95, 4 % → +5.13 |
| fantasy | B / B1 | 19 % → +0.30, 11 % → +0.97, 6 % → +1.81, 4 % → +2.54, 3 % → +3.09, 2 % → +3.29, 2 % → +3.30 |
| kids | A / A1 | 100 % → -0.00, 100 % → +0.00, 100 % → +0.01, 99 % → +0.01, 93 % → +0.04, 77 % → +0.23, 48 % → +0.75 |
| kids | A / U | 100 % → +0.00, 100 % → +0.02, 100 % → +0.04, 100 % → +0.05, 100 % → +0.07, 99 % → +0.08, 92 % → +0.14 |
| kids | A / A4 | 98 % → +0.00, 96 % → +0.01, 93 % → +0.02, 86 % → +0.04, 75 % → +0.09, 56 % → +0.30, 30 % → +0.95 |
| kids | B / B0 | 94 % → -0.00, 85 % → +0.05, 68 % → +0.19, 47 % → +0.52, 23 % → +1.33, 10 % → +2.83, 4 % → +4.77 |
| kids | B / B1 | 23 % → +0.28, 14 % → +0.74, 7 % → +1.25, 4 % → +1.69, 3 % → +2.00, 2 % → +2.10, 2 % → +2.07 |
| non-fiction (SEP) | A / A1 | 100 % → -0.00, 100 % → -0.00, 100 % → -0.00, 98 % → -0.01, 93 % → -0.00, 78 % → +0.15, 50 % → +0.51 |
| non-fiction (SEP) | A / U | 100 % → +0.00, 100 % → +0.00, 100 % → +0.01, 100 % → +0.02, 100 % → +0.02, 99 % → -0.01, 91 % → +0.03 |
| non-fiction (SEP) | A / A4 | 98 % → +0.00, 97 % → +0.00, 94 % → +0.01, 89 % → +0.02, 80 % → +0.03, 62 % → +0.19, 37 % → +0.58 |
| non-fiction (SEP) | B / B0 | 91 % → +0.00, 81 % → +0.05, 62 % → +0.23, 37 % → +0.70, 17 % → +1.64, 6 % → +3.01, 2 % → +5.05 |
| non-fiction (SEP) | B / B1 | 17 % → +0.29, 9 % → +0.79, 4 % → +1.19, 2 % → +1.43, 1 % → +1.84, 1 % → +2.07, 1 % → +2.09 |

Reading: at 24 % coverage pure noise earns about +1.3 bits over the unigram, and at 4 % about +4 to +5. Any raw Δ at low coverage must be compared with this curve, not with 0.

## 1. How much does knowing the previous constructors tell you about the next one (every connecting word kept)

F = (CE_class-unigram − CE_model) / CE_class-unigram over held-out steps whose transition was read; same baseline for every order. Unread = held-out transitions never read in training (never given a made-up probability).

| corpus | chain | states | covered steps | unread share | CE_uni | CE_model | **F** | top-1 |
|---|---|---|---|---|---|---|---|---|
| horror | C (order 1) | 18 | 46192 | 0.00 % | 3.42 | 2.85 | **16.4 %** | 34.2 % |
| horror | order 2 | 294 | 42468 | 0.11 % | 3.41 | 2.76 | **18.9 %** | 36.8 % |
| horror | order 3 | 3045 | 38663 | 1.29 % | 3.38 | 2.69 | **20.3 %** | 38.2 % |
| fantasy | C (order 1) | 18 | 49247 | 0.00 % | 3.43 | 2.89 | **15.6 %** | 34.4 % |
| fantasy | order 2 | 294 | 45829 | 0.11 % | 3.42 | 2.79 | **18.3 %** | 36.1 % |
| fantasy | order 3 | 3015 | 42222 | 1.40 % | 3.40 | 2.72 | **20.1 %** | 37.5 % |
| kids | C (order 1) | 18 | 33115 | 0.00 % | 3.47 | 2.87 | **17.2 %** | 34.7 % |
| kids | order 2 | 285 | 30469 | 0.21 % | 3.46 | 2.75 | **20.5 %** | 37.7 % |
| kids | order 3 | 2863 | 27488 | 1.94 % | 3.43 | 2.64 | **22.9 %** | 39.6 % |
| non-fiction (SEP) | C (order 1) | 18 | 32754 | 0.00 % | 3.28 | 2.71 | **17.4 %** | 38.8 % |
| non-fiction (SEP) | order 2 | 261 | 31595 | 0.13 % | 3.26 | 2.58 | **20.9 %** | 41.0 % |
| non-fiction (SEP) | order 3 | 2522 | 29981 | 1.69 % | 3.24 | 2.50 | **22.8 %** | 42.1 % |

(CE_model for order 2 and 3 is measured on a shrinking set of covered steps; the matched comparison in section 2 is the fair one.)

## 2. Task A: what CLASS comes next (matched steps, bits; Δ = CE_reference − CE_model)

### Information over the class unigram: the previous class, the connectors alone, the anchor class + connectors

| corpus | pair | matched n | X coverage | Δ raw [95 %] | null Δ at that coverage | **excess over null** | verdict |
|---|---|---|---|---|---|---|---|
| horror | A1 vs U | 46192 | 100 % | +0.562 [+0.551, +0.572] | +0.035 | **+0.527** | holds |
| horror | A0 vs U | 42407 | 99 % | +0.397 [+0.388, +0.407] | +0.083 | **+0.314** | holds |
| horror | A4 vs U | 42147 | 99 % | +0.599 [+0.588, +0.609] | +0.083 | **+0.516** | holds |
| fantasy | A1 vs U | 49247 | 100 % | +0.534 [+0.524, +0.545] | +0.019 | **+0.515** | holds |
| fantasy | A0 vs U | 45589 | 99 % | +0.374 [+0.365, +0.384] | +0.068 | **+0.306** | holds |
| fantasy | A4 vs U | 45314 | 99 % | +0.576 [+0.565, +0.586] | +0.067 | **+0.510** | holds |
| kids | A1 vs U | 33115 | 100 % | +0.595 [+0.581, +0.610] | +0.039 | **+0.556** | holds |
| kids | A0 vs U | 30204 | 99 % | +0.417 [+0.405, +0.427] | +0.075 | **+0.342** | holds |
| kids | A4 vs U | 29975 | 98 % | +0.645 [+0.630, +0.661] | +0.081 | **+0.564** | holds |
| non-fiction (SEP) | A1 vs U | 32754 | 100 % | +0.570 [+0.557, +0.582] | +0.003 | **+0.566** | holds |
| non-fiction (SEP) | A0 vs U | 31485 | 99 % | +0.351 [+0.340, +0.362] | +0.006 | **+0.345** | holds |
| non-fiction (SEP) | A4 vs U | 31295 | 99 % | +0.627 [+0.611, +0.641] | -0.008 | **+0.634** | holds |

### History (H3′)

| corpus | pair | matched n | X coverage | Δ raw [95 %] | null Δ at that coverage | **excess over null** | verdict |
|---|---|---|---|---|---|---|---|
| horror | A2 vs A1 | 42773 | 100 % | +0.091 [+0.087, +0.095] | +0.006 | **+0.085** | holds |
| horror | A3 vs A1 | 38935 | 98 % | +0.124 [+0.117, +0.131] | +0.012 | **+0.111** | holds |
| horror | A3 vs A2 | 38935 | 98 % | +0.030 [+0.026, +0.034] |  |  | holds |
| fantasy | A2 vs A1 | 45963 | 100 % | +0.098 [+0.093, +0.103] | +0.002 | **+0.096** | holds |
| fantasy | A3 vs A1 | 42160 | 98 % | +0.133 [+0.127, +0.139] | +0.010 | **+0.123** | holds |
| fantasy | A3 vs A2 | 42160 | 98 % | +0.032 [+0.028, +0.037] |  |  | holds |
| kids | A2 vs A1 | 30608 | 100 % | +0.118 [+0.112, +0.125] | +0.005 | **+0.114** | holds |
| kids | A3 vs A1 | 27639 | 98 % | +0.173 [+0.165, +0.184] | +0.012 | **+0.161** | holds |
| kids | A3 vs A2 | 27639 | 98 % | +0.051 [+0.044, +0.058] |  |  | holds |
| non-fiction (SEP) | A2 vs A1 | 31515 | 100 % | +0.113 [+0.105, +0.119] | -0.003 | **+0.116** | holds |
| non-fiction (SEP) | A3 vs A1 | 29791 | 98 % | +0.155 [+0.147, +0.163] | -0.011 | **+0.166** | holds |
| non-fiction (SEP) | A3 vs A2 | 29791 | 98 % | +0.034 [+0.029, +0.039] |  |  | holds |

### His sentence at class level (H1′ = A4 vs A0, H2′ = A4 vs A1)

| corpus | pair | matched n | X coverage | Δ raw [95 %] | null Δ at that coverage | **excess over null** | verdict |
|---|---|---|---|---|---|---|---|
| horror | A4 vs A1 | 42147 | 99 % | +0.057 [+0.052, +0.060] | +0.012 | **+0.045** | holds |
| horror | A4 vs A0 | 42147 | 99 % | +0.200 [+0.193, +0.206] |  |  | holds |
| fantasy | A4 vs A1 | 45314 | 99 % | +0.059 [+0.055, +0.062] | +0.009 | **+0.049** | holds |
| fantasy | A4 vs A0 | 45314 | 99 % | +0.201 [+0.194, +0.207] |  |  | holds |
| kids | A4 vs A1 | 29975 | 98 % | +0.068 [+0.062, +0.074] | +0.008 | **+0.060** | holds |
| kids | A4 vs A0 | 29975 | 98 % | +0.229 [+0.219, +0.240] |  |  | holds |
| non-fiction (SEP) | A4 vs A1 | 31295 | 99 % | +0.062 [+0.056, +0.067] | -0.010 | **+0.071** | holds |
| non-fiction (SEP) | A4 vs A0 | 31295 | 99 % | +0.275 [+0.265, +0.288] |  |  | holds |

### The anchor WORD beyond the anchor class (H5′; coverage < 90 %, so the excess-over-null rule)

| corpus | pair | matched n | X coverage | Δ raw [95 %] | null Δ at that coverage | **excess over null** | verdict |
|---|---|---|---|---|---|---|---|
| horror | A5 vs A4 | 29025 | 68 % | +0.550 [+0.534, +0.566] | +0.157 | **+0.394** | holds |
| horror | A5 vs A1 | 29028 | 68 % | +0.598 [+0.581, +0.614] | +0.381 | **+0.217** | holds |
| fantasy | A5 vs A4 | 32013 | 70 % | +0.608 [+0.594, +0.619] | +0.147 | **+0.460** | holds |
| fantasy | A5 vs A1 | 32016 | 70 % | +0.657 [+0.645, +0.670] | +0.355 | **+0.302** | holds |
| kids | A5 vs A4 | 21510 | 71 % | +0.593 [+0.576, +0.609] | +0.137 | **+0.456** | holds |
| kids | A5 vs A1 | 21515 | 71 % | +0.645 [+0.628, +0.662] | +0.341 | **+0.304** | holds |
| non-fiction (SEP) | A5 vs A4 | 22118 | 70 % | +0.565 [+0.545, +0.584] | +0.119 | **+0.445** | holds |
| non-fiction (SEP) | A5 vs A1 | 22121 | 70 % | +0.610 [+0.592, +0.629] | +0.255 | **+0.355** | holds |

## 3. Task B: what CONTENT WORD comes next (matched steps; coverage is low: the excess-over-null rule applies)

### Information over the content-word unigram (H4′, first part = B1 vs B0)

| corpus | pair | matched n | X coverage | Δ raw [95 %] | null Δ at that coverage | **excess over null** | verdict |
|---|---|---|---|---|---|---|---|
| horror | B1 vs B0 | 5285 | 24 % | +4.160 [+4.069, +4.263] | +1.216 | **+2.943** | holds |
| horror | B2 vs B0 | 4109 | 18 % | +5.784 [+5.685, +5.892] | +1.708 | **+4.076** | holds |
| horror | B3 vs B0 | 14725 | 66 % | +1.303 [+1.275, +1.333] | +0.175 | **+1.128** | holds |
| fantasy | B1 vs B0 | 6109 | 25 % | +4.528 [+4.433, +4.637] | +1.357 | **+3.171** | holds |
| fantasy | B2 vs B0 | 4882 | 20 % | +6.062 [+5.954, +6.170] | +1.801 | **+4.261** | holds |
| fantasy | B3 vs B0 | 16622 | 68 % | +1.339 [+1.319, +1.364] | +0.169 | **+1.169** | holds |
| kids | B1 vs B0 | 4892 | 30 % | +4.258 [+4.168, +4.347] | +1.092 | **+3.166** | holds |
| kids | B2 vs B0 | 3884 | 24 % | +5.716 [+5.610, +5.814] | +1.310 | **+4.406** | holds |
| kids | B3 vs B0 | 11314 | 70 % | +1.459 [+1.430, +1.495] | +0.179 | **+1.280** | holds |
| non-fiction (SEP) | B1 vs B0 | 4139 | 23 % | +5.819 [+5.696, +5.949] | +1.348 | **+4.471** | holds |
| non-fiction (SEP) | B2 vs B0 | 3564 | 20 % | +7.021 [+6.887, +7.154] | +1.495 | **+5.526** | holds |
| non-fiction (SEP) | B3 vs B0 | 12289 | 68 % | +1.272 [+1.245, +1.300] | +0.171 | **+1.100** | holds |

### Do the connectors add to the anchor word? (H4′, second part = B2 vs B1; the null reference is B1 + noise)

| corpus | pair | matched n | X coverage | Δ raw [95 %] | null Δ at that coverage | **excess over null** | verdict |
|---|---|---|---|---|---|---|---|
| horror | B2 vs B1 | 4109 | 18 % | +1.152 [+1.112, +1.190] |  |  | outside the null grid: not judged |
| fantasy | B2 vs B1 | 4882 | 20 % | +1.102 [+1.065, +1.142] |  |  | outside the null grid: not judged |
| kids | B2 vs B1 | 3884 | 24 % | +1.052 [+1.003, +1.088] |  |  | outside the null grid: not judged |
| non-fiction (SEP) | B2 vs B1 | 3564 | 20 % | +0.858 [+0.817, +0.899] |  |  | outside the null grid: not judged |

### B3 vs B1 (reference SPARSER than the model: the matched steps are selected by B1, so a negative Δ is expected and is not read as 'the class anchor is worse'; descriptive only)

| corpus | pair | matched n | X coverage | Δ raw [95 %] | null Δ at that coverage | **excess over null** | verdict |
|---|---|---|---|---|---|---|---|
| horror | B3 vs B1 | 4877 | 66 % | -2.747 [-2.837, -2.668] |  |  | outside the null grid: not judged |
| fantasy | B3 vs B1 | 5679 | 68 % | -3.036 [-3.121, -2.933] |  |  | outside the null grid: not judged |
| kids | B3 vs B1 | 4548 | 70 % | -2.698 [-2.801, -2.604] |  |  | outside the null grid: not judged |
| non-fiction (SEP) | B3 vs B1 | 3903 | 68 % | -4.362 [-4.485, -4.252] |  |  | outside the null grid: not judged |

## 4. Verdicts on H1′-H5′ (each: holds in ≥ 3 of 4 corpora by the rules above)

- Sanity (matched n never exceeds either model's coverage): **pass**
- **H1′ (his sentence: the anchor's class adds beyond the connectors alone, A4 vs A0):** holds in 4/4 → **HOLDS**
- **H2′ (anchor + connectors beat the previous class alone, A4 vs A1):** 4/4 → **HOLDS**
- **H3′ (history, monotone: A2 > A1, A3 > A2, A3 gains more than A2):** 4/4 → **HOLDS** (A2 vs A1 4/4, A3 vs A2 4/4, A3 vs A1 4/4)
- **H4′ (words), first part, B1 vs B0 (the content word before predicts the next content word beyond the unigram):** excess > 0 in 4/4 → **HOLDS**
- **H4′, second part, B2 vs B1 (the connectors add to the anchor word):** as registered, the amendment's grid does not reach the coverage of B2 in 4/4 corpora → **NOT JUDGED**. With the identity endpoint added (post-hoc rule 2: a null at the reference's own coverage has Δ = 0 by definition): holds in 4/4 (horror: Δ +1.15, null +0.25, excess +0.91; fantasy: Δ +1.10, null +0.26, excess +0.84; kids: Δ +1.05, null +0.26, excess +0.79; non-fiction (SEP): Δ +0.86, null +0.16, excess +0.69)
- **H5′ (the anchor word beyond the anchor class, A5 vs A4):** 4/4 → **HOLDS**

## 4b. Exploratory (NOT registered; added after the first results): does the anchor help where a connector intervenes?

With no connector between the anchor and the position, A4's context equals A1's, so the overall A4 vs A1 is diluted by those steps. Matched Δ (bits) split by the stratum:

| corpus | pair | stratum | matched n | Δ [95 %] |
|---|---|---|---|---|
| horror | A4 vs A1 | connectors since anchor | 19154 | +0.125 [+0.116, +0.132] |
| horror | A4 vs A1 | none since anchor (anchor is the previous token) | 22993 | +0.000 [+0.000, +0.000] |
| horror | A4 vs A0 | connectors since anchor | 19154 | +0.067 [+0.061, +0.073] |
| horror | A4 vs A0 | none since anchor (anchor is the previous token) | 22993 | +0.311 [+0.298, +0.322] |
| horror | A2 vs A1 | connectors since anchor | 21029 | +0.104 [+0.096, +0.111] |
| horror | A2 vs A1 | none since anchor (anchor is the previous token) | 21744 | +0.079 [+0.072, +0.085] |
| horror | A3 vs A1 | connectors since anchor | 19325 | +0.128 [+0.119, +0.137] |
| horror | A3 vs A1 | none since anchor (anchor is the previous token) | 19610 | +0.120 [+0.109, +0.128] |
| fantasy | A4 vs A1 | connectors since anchor | 20288 | +0.131 [+0.122, +0.139] |
| fantasy | A4 vs A1 | none since anchor (anchor is the previous token) | 25026 | +0.000 [+0.000, +0.000] |
| fantasy | A4 vs A0 | connectors since anchor | 20288 | +0.073 [+0.066, +0.079] |
| fantasy | A4 vs A0 | none since anchor (anchor is the previous token) | 25026 | +0.305 [+0.293, +0.317] |
| fantasy | A2 vs A1 | connectors since anchor | 22192 | +0.112 [+0.104, +0.121] |
| fantasy | A2 vs A1 | none since anchor (anchor is the previous token) | 23771 | +0.085 [+0.078, +0.091] |
| fantasy | A3 vs A1 | connectors since anchor | 20457 | +0.142 [+0.133, +0.152] |
| fantasy | A3 vs A1 | none since anchor (anchor is the previous token) | 21703 | +0.124 [+0.116, +0.133] |
| kids | A4 vs A1 | connectors since anchor | 13380 | +0.152 [+0.141, +0.162] |
| kids | A4 vs A1 | none since anchor (anchor is the previous token) | 16595 | +0.000 [+0.000, +0.000] |
| kids | A4 vs A0 | connectors since anchor | 13380 | +0.087 [+0.078, +0.096] |
| kids | A4 vs A0 | none since anchor (anchor is the previous token) | 16595 | +0.344 [+0.327, +0.363] |
| kids | A2 vs A1 | connectors since anchor | 14953 | +0.131 [+0.121, +0.141] |
| kids | A2 vs A1 | none since anchor (anchor is the previous token) | 15655 | +0.107 [+0.097, +0.117] |
| kids | A3 vs A1 | connectors since anchor | 13524 | +0.169 [+0.156, +0.180] |
| kids | A3 vs A1 | none since anchor (anchor is the previous token) | 14115 | +0.177 [+0.161, +0.192] |
| non-fiction (SEP) | A4 vs A1 | connectors since anchor | 13194 | +0.146 [+0.133, +0.158] |
| non-fiction (SEP) | A4 vs A1 | none since anchor (anchor is the previous token) | 18101 | +0.000 [+0.000, +0.000] |
| non-fiction (SEP) | A4 vs A0 | connectors since anchor | 13194 | +0.089 [+0.080, +0.099] |
| non-fiction (SEP) | A4 vs A0 | none since anchor (anchor is the previous token) | 18101 | +0.411 [+0.394, +0.427] |
| non-fiction (SEP) | A2 vs A1 | connectors since anchor | 13947 | +0.125 [+0.113, +0.137] |
| non-fiction (SEP) | A2 vs A1 | none since anchor (anchor is the previous token) | 17568 | +0.103 [+0.095, +0.112] |
| non-fiction (SEP) | A3 vs A1 | connectors since anchor | 13145 | +0.160 [+0.146, +0.173] |
| non-fiction (SEP) | A3 vs A1 | none since anchor (anchor is the previous token) | 16646 | +0.152 [+0.142, +0.163] |

## 5. H6′: the round-1 battery (rulers, with and without LTS) on the order-2 and order-3 constructor chains

### C (order 1; round 2, connectors kept)

Sanity: **pass**. H1: τ=0.95 wins 0/4 → **FAILS**; τ=0.2 wins 0/4 → **FAILS**. H2: z nearer 68.27 % in 3/4 → **HOLDS**.

| corpus | ancestral KS_δ [CI] | LTS 0.95 | LTS 0.2 | floor | raw ±1σ cover | \|z\|≤1 cover | Fisher-Rao band cover |
|---|---|---|---|---|---|---|---|
| horror | 0.011 [0.008, 0.014] | 0.039 | 0.371 | 0.008 | 40.2 % | 46.7 % | 80.3 % |
| fantasy | 0.010 [0.008, 0.015] | 0.047 | 0.392 | 0.005 | 66.5 % | 66.6 % | 83.8 % |
| kids | 0.011 [0.010, 0.015] | 0.041 | 0.394 | 0.008 | 46.4 % | 42.0 % | 85.4 % |
| non-fiction (SEP) | 0.009 [0.007, 0.013] | 0.040 | 0.395 | 0.006 | 54.7 % | 67.7 % | 83.8 % |

### order 2

Sanity: **pass**. H1: τ=0.95 wins 0/4 → **FAILS**; τ=0.2 wins 0/4 → **FAILS**. H2: z nearer 68.27 % in 1/4 → **FAILS**.

| corpus | ancestral KS_δ [CI] | LTS 0.95 | LTS 0.2 | floor | raw ±1σ cover | \|z\|≤1 cover | Fisher-Rao band cover |
|---|---|---|---|---|---|---|---|
| horror | 0.014 [0.011, 0.017] | 0.040 | 0.292 | 0.007 | 49.4 % | 47.6 % | 93.8 % |
| fantasy | 0.014 [0.010, 0.017] | 0.045 | 0.301 | 0.009 | 56.2 % | 60.0 % | 93.9 % |
| kids | 0.012 [0.009, 0.016] | 0.043 | 0.285 | 0.009 | 46.9 % | 42.6 % | 92.9 % |
| non-fiction (SEP) | 0.008 [0.006, 0.012] | 0.043 | 0.292 | 0.011 | 38.0 % | 37.0 % | 92.6 % |

### order 3

Sanity: **pass**. H1: τ=0.95 wins 0/4 → **FAILS**; τ=0.2 wins 0/4 → **FAILS**. H2: z nearer 68.27 % in 0/4 → **FAILS**.

| corpus | ancestral KS_δ [CI] | LTS 0.95 | LTS 0.2 | floor | raw ±1σ cover | \|z\|≤1 cover | Fisher-Rao band cover |
|---|---|---|---|---|---|---|---|
| horror | 0.007 [0.006, 0.010] | 0.040 | 0.277 | 0.011 | 47.9 % | 46.3 % | 99.4 % |
| fantasy | 0.014 [0.011, 0.017] | 0.045 | 0.275 | 0.010 | 47.0 % | 45.8 % | 99.4 % |
| kids | 0.012 [0.008, 0.016] | 0.039 | 0.309 | 0.011 | 48.3 % | 44.4 % | 98.6 % |
| non-fiction (SEP) | 0.014 [0.011, 0.017] | 0.043 | 0.317 | 0.011 | 36.8 % | 36.3 % | 98.8 % |

