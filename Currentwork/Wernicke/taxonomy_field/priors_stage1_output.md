# taxonomy_field test 4, stage 1: subtree-size prior vs uniform (PREREG_4_priors.md, committed 1bb354c before the run)

CE in bits per test token at the scored nodes; Δ = CE(uniform) − CE(subtree size) (positive: the subtree prior predicts the held-out basin's shares better). Range: bootstrap over nodes.

| corpus | counting | noun tokens kept | nodes scored | test tokens | CE uniform | CE subtree | **Δ [95 %]** | verdict (range excludes 0 and Δ>0) |
|---|---|---|---|---|---|---|---|---|
| horror | M | 15 % | 373 | 45832 | 3.788 | 1.917 | **+1.871 [+1.504, +2.385]** | Δ>0, holds |
| horror | E | 100 % | 1830 | 301947 | 3.684 | 2.142 | **+1.542 [+1.203, +1.906]** | Δ>0, holds |
| fantasy | M | 14 % | 342 | 50080 | 3.777 | 1.846 | **+1.931 [+1.530, +2.558]** | Δ>0, holds |
| fantasy | E | 100 % | 1812 | 331901 | 3.699 | 2.106 | **+1.593 [+1.304, +2.036]** | Δ>0, holds |
| kids | M | 12 % | 245 | 25843 | 3.762 | 1.943 | **+1.820 [+1.437, +2.301]** | Δ>0, holds |
| kids | E | 100 % | 1395 | 209972 | 3.703 | 2.128 | **+1.576 [+1.261, +1.961]** | Δ>0, holds |
| non-fiction (SEP) | M | 11 % | 154 | 27138 | 3.662 | 2.084 | **+1.578 [+1.230, +2.089]** | Δ>0, holds |
| non-fiction (SEP) | E | 100 % | 1368 | 276303 | 3.533 | 2.269 | **+1.264 [+1.099, +1.544]** | Δ>0, holds |

**H1 verdict:** the subtree-size prior beats uniform (range excludes 0) in 4/4 corpora under M and 4/4 under E → **HOLDS** (registered: ≥ 3 of 4 under BOTH counting modes).

Sanity (registered): synthetic basin drawn FROM the subtree prior: Δ = +1.482 (must be > 0): pass; synthetic basin drawn FROM uniform: Δ = -1.905 (must be < 0): pass; Σπ = 1 asserted at every node scored; the uniform CE is N·log₂ n by construction.

## Δ by test-mass decade (descriptive, H2)

| corpus | counting | test mass at the node | nodes | Δ [95 %] |
|---|---|---|---|---|
| horror | M | 10-100 | 311 | +1.511 [+1.323, +1.681] |
| horror | M | 100-1000 | 52 | +2.115 [+1.788, +2.472] |
| horror | M | 1000+ | 10 | +1.908 [+1.249, +3.156] |
| horror | E | 10-100 | 1565 | +0.612 [+0.551, +0.673] |
| horror | E | 100-1000 | 230 | +1.622 [+1.475, +1.777] |
| horror | E | 1000+ | 35 | +1.754 [+1.335, +2.457] |
| fantasy | M | 10-100 | 270 | +1.265 [+1.096, +1.430] |
| fantasy | M | 100-1000 | 62 | +2.015 [+1.707, +2.363] |
| fantasy | M | 1000+ | 10 | +2.094 [+1.365, +3.293] |
| fantasy | E | 10-100 | 1525 | +0.609 [+0.533, +0.676] |
| fantasy | E | 100-1000 | 253 | +1.540 [+1.393, +1.701] |
| fantasy | E | 1000+ | 34 | +1.836 [+1.350, +2.568] |
| kids | M | 10-100 | 209 | +1.520 [+1.265, +1.761] |
| kids | M | 100-1000 | 31 | +2.276 [+1.727, +2.806] |
| kids | M | 1000+ | 5 | +1.656 [+1.005, +3.039] |
| kids | E | 10-100 | 1209 | +0.730 [+0.651, +0.799] |
| kids | E | 100-1000 | 161 | +1.683 [+1.529, +1.851] |
| kids | E | 1000+ | 25 | +1.778 [+1.287, +2.494] |
| non-fiction (SEP) | M | 10-100 | 116 | +1.229 [+0.811, +1.674] |
| non-fiction (SEP) | M | 100-1000 | 32 | +2.394 [+1.863, +2.948] |
| non-fiction (SEP) | M | 1000+ | 6 | +1.061 [+0.867, +1.529] |
| non-fiction (SEP) | E | 10-100 | 1124 | +0.367 [+0.290, +0.436] |
| non-fiction (SEP) | E | 100-1000 | 214 | +1.299 [+1.137, +1.471] |
| non-fiction (SEP) | E | 1000+ | 30 | +1.449 [+1.113, +2.015] |
