## 1. concentration C = G - U (bits) at nodes with k >= 1 hyponyms, by node mass T (nodes counted once per basin)

| basin | mass T | nodes | median G = log2(k+1) | median U | median C | median C of the uniform-truth null at the same T and k | median C / G |
|---|---|---|---|---|---|---|---|
| horror | 10-100 | 2257 | 2.58 | 1.16 | 1.45 | 0.14 | 0.55 |
| horror | 100-1000 | 491 | 3.70 | 1.79 | 1.85 | 0.04 | 0.51 |
| horror | 1000-10000 | 46 | 4.78 | 2.32 | 2.50 | 0.01 | 0.51 |
| horror | 10000-1000000000000 | 9 | 3.00 | 1.23 | 1.77 | 0.00 | 0.49 |
| fantasy | 10-100 | 2229 | 2.58 | 1.13 | 1.44 | 0.13 | 0.55 |
| fantasy | 100-1000 | 506 | 3.70 | 1.73 | 1.87 | 0.04 | 0.54 |
| fantasy | 1000-10000 | 47 | 4.75 | 2.34 | 2.50 | 0.01 | 0.51 |
| fantasy | 10000-1000000000000 | 11 | 3.17 | 1.04 | 2.15 | 0.00 | 0.50 |
| kids | 10-100 | 1843 | 2.81 | 1.11 | 1.63 | 0.16 | 0.58 |
| kids | 100-1000 | 330 | 4.04 | 1.92 | 2.00 | 0.05 | 0.52 |
| kids | 1000-10000 | 37 | 4.75 | 2.29 | 2.49 | 0.01 | 0.51 |
| kids | 10000-1000000000000 | 6 | 2.90 | 1.13 | 1.13 | 0.00 | 0.49 |
| non-fiction (SEP) | 10-100 | 1577 | 2.81 | 1.00 | 1.59 | 0.13 | 0.60 |
| non-fiction (SEP) | 100-1000 | 420 | 3.32 | 1.52 | 1.76 | 0.03 | 0.53 |
| non-fiction (SEP) | 1000-10000 | 51 | 4.52 | 2.22 | 2.18 | 0.01 | 0.50 |
| non-fiction (SEP) | 10000-1000000000000 | 8 | 3.31 | 1.47 | 1.72 | 0.00 | 0.52 |

## 2. basin gradient at a node: Fisher-Rao angle between basins vs the split-half noise floor (both from HALF-basin counts, binned by the smaller node mass)

| pair | mass bin | nodes | median cross-basin FR | median split-half FR (basin 1) | median split-half FR (basin 2) | share of nodes with cross > both floors |
|---|---|---|---|---|---|---|
| horror vs fantasy | 10-100 | 1214 | 0.486 | 0.448 | 0.443 | 38 % |
| horror vs fantasy | 100-1000 | 180 | 0.350 | 0.317 | 0.343 | 42 % |
| horror vs fantasy | 1000-10000 | 29 | 0.167 | 0.139 | 0.176 | 31 % |
| horror vs fantasy | 10000-1000000000000 | 5 | 0.046 | 0.049 | 0.134 | 0 % |
| horror vs kids | 10-100 | 1033 | 0.529 | 0.437 | 0.446 | 48 % |
| horror vs kids | 100-1000 | 137 | 0.403 | 0.301 | 0.338 | 55 % |
| horror vs kids | 1000-10000 | 20 | 0.157 | 0.131 | 0.136 | 60 % |
| horror vs kids | 10000-1000000000000 | 4 | 0.095 | 0.060 | 0.050 | 100 % |
| horror vs non-fiction (SEP) | 10-100 | 714 | 1.058 | 0.418 | 0.558 | 79 % |
| horror vs non-fiction (SEP) | 100-1000 | 102 | 0.877 | 0.290 | 0.426 | 90 % |
| horror vs non-fiction (SEP) | 1000-10000 | 21 | 0.569 | 0.132 | 0.259 | 90 % |
| horror vs non-fiction (SEP) | 10000-1000000000000 | 3 | 0.226 | 0.040 | 0.108 | 100 % |
| fantasy vs kids | 10-100 | 1011 | 0.529 | 0.430 | 0.452 | 45 % |
| fantasy vs kids | 100-1000 | 139 | 0.406 | 0.312 | 0.341 | 57 % |
| fantasy vs kids | 1000-10000 | 20 | 0.163 | 0.169 | 0.136 | 60 % |
| fantasy vs kids | 10000-1000000000000 | 4 | 0.090 | 0.094 | 0.050 | 50 % |
| fantasy vs non-fiction (SEP) | 10-100 | 729 | 0.996 | 0.413 | 0.560 | 74 % |
| fantasy vs non-fiction (SEP) | 100-1000 | 103 | 0.786 | 0.293 | 0.426 | 85 % |
| fantasy vs non-fiction (SEP) | 1000-10000 | 21 | 0.472 | 0.176 | 0.259 | 86 % |
| fantasy vs non-fiction (SEP) | 10000-1000000000000 | 3 | 0.210 | 0.053 | 0.108 | 100 % |
| kids vs non-fiction (SEP) | 10-100 | 625 | 1.074 | 0.416 | 0.552 | 81 % |
| kids vs non-fiction (SEP) | 100-1000 | 82 | 0.857 | 0.309 | 0.424 | 89 % |
| kids vs non-fiction (SEP) | 1000-10000 | 19 | 0.526 | 0.115 | 0.259 | 89 % |
| kids vs non-fiction (SEP) | 10000-1000000000000 | 3 | 0.298 | 0.025 | 0.108 | 100 % |

## 3. examples: the five heaviest nodes with the largest cross-basin angle (full basins), shares of the top children

**tract.n.01** (an extended area of land…) max cross-basin angle 2.00
   horror             T=    342  field 16%  plot 13%  site 11%  public_square 9%
   fantasy            T=    313  plot 15%  field 12%  public_square 10%  right_field 8%
   kids               T=    223  plot 20%  field 11%  site 10%  right_field 9%
   non-fiction (SEP)  T=    296  desert 69%  right_field 8%  site 4%  field 3%

**skilled_worker.n.01** (a worker who has acquired special skills…) max cross-basin angle 1.83
   horror             T=    315  serviceman 36%  sailor 24%  official 21%  technician 4%
   fantasy            T=    550  serviceman 53%  sailor 18%  official 9%  craftsman 6%
   kids               T=    455  serviceman 33%  sailor 17%  official 16%  crewman 10%
   non-fiction (SEP)  T=    291  official 82%  serviceman 5%  sailor 3%  craftsman 3%

**appearance.n.01** (outward or visible aspect of a person or thing…) max cross-basin angle 1.66
   horror             T=    386  countenance 35%  look 15%  face 12%  blemish 11%
   fantasy            T=    358  countenance 35%  look 13%  face 11%  blemish 8%
   kids               T=    214  countenance 38%  look 17%  blemish 11%  face 10%
   non-fiction (SEP)  T=    396  perspective 20%  semblance 14%  view 13%  color 13%

**collection.n.01** (several things grouped together or considered as a whole…) max cross-basin angle 1.62
   horror             T=    516  class 18%  hand 16%  vegetation 14%  set 10%
   fantasy            T=    552  vegetation 17%  class 17%  hand 14%  set 10%
   kids               T=    371  vegetation 17%  class 14%  hand 13%  set 13%
   non-fiction (SEP)  T=    815  class 62%  set 6%  law 4%  data 4%

**unit_of_measurement.n.01** (any division of quantity accepted as a standard of measurement or exch…) max cross-basin angle 1.58
   horror             T=    706  linear_unit 54%  area_unit 10%  monetary_unit 7%  angular_unit 5%
   fantasy            T=    605  linear_unit 44%  electromagnetic_unit 9%  computer_memory_unit 8%  area_unit 8%
   kids               T=    524  linear_unit 43%  electromagnetic_unit 16%  mass_unit 9%  area_unit 7%
   non-fiction (SEP)  T=    817  electromagnetic_unit 31%  metric_unit 13%  mass_unit 9%  computer_memory_unit 8%

