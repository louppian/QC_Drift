## Table 1. Study Cohorts and Analysis Populations

| analysis | year | images | patients | presentations | pairs | role | original_reading |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Phase 1 | 2024 | 718 | 68 | — | — | Cohort comparison and target selection | Without AI |
| Phase 2 primary | 2024 | 500 | 61 | — | — | First presentation of originally selected images | — |
| Phase 1 | 2026 | 587 | 46 | — | — | Cohort comparison and target selection | AI-assisted |
| Phase 2 primary | 2026 | 300 | 33 | — | — | First presentation of originally selected images | — |
| Unique-image analysis | Both | 831 | 94 | 831 | — | First readings including additional images | — |
| All presentations | Both | 831 | 94 | 1155 | — | Includes repeated presentations | — |
| Historical AI comparison | 2026 | 300 | 33 | 300 | — | Same images and fixed AI predictions | — |
| Repeat reading | Both | 287 | 57 | — | 324 | First versus repeat reading | — |

Images, presentations, and first–repeat pairs are distinct counting units. No identifiers are exported.

## Table 2. Direction-Reversal Analysis and Target Selection

| ROI | Boundary | fwd | rev | delta_obs | delta_corr [95% CI] | Delta AUC [95% CI] | Selection |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RT | 0-1 | -0.149 | +0.098 | +0.124 | +0.113 [-0.020, 0.239] | +0.057 [-0.063, 0.148] |  |
| RT | 1-2 | -0.149 | +0.098 | +0.124 | +0.113 [-0.020, 0.239] | -0.086 [-0.166, 0.046] |  |
| RT | 2-3 | -0.149 | +0.098 | +0.124 | +0.113 [-0.020, 0.239] | +0.066 [-0.056, 0.168] |  |
| RT | 3-4 | -0.149 | +0.098 | +0.124 | +0.113 [-0.020, 0.239] | +0.241 [0.014, 0.379] |  |
| LT | 0-1 | -0.237 | +0.195 | +0.216 | +0.194 [0.069, 0.316] | -0.047 [-0.170, 0.073] |  |
| LT | 1-2 | -0.237 | +0.195 | +0.216 | +0.194 [0.069, 0.316] | +0.033 [-0.088, 0.145] |  |
| LT | 2-3 | -0.237 | +0.195 | +0.216 | +0.194 [0.069, 0.316] | -0.118 [-0.224, 0.057] |  |
| LT | 3-4 | -0.237 | +0.195 | +0.216 | +0.194 [0.069, 0.316] | +0.064 [-0.163, 0.206] |  |
| RB | 0-1 | -0.308 | +0.173 | +0.240 | +0.198 [0.066, 0.324] | +0.027 [-0.134, 0.112] |  |
| RB | 1-2 | -0.308 | +0.173 | +0.240 | +0.198 [0.066, 0.324] | +0.084 [-0.015, 0.181] |  |
| RB | 2-3 | -0.308 | +0.173 | +0.240 | +0.198 [0.066, 0.324] | -0.014 [-0.135, 0.123] |  |
| RB | 3-4 | -0.308 | +0.173 | +0.240 | +0.198 [0.066, 0.324] | +0.215 [0.056, 0.292] | Selected |
| LB | 0-1 | -0.201 | +0.016 | +0.108 | +0.109 [-0.022, 0.235] | -0.005 [-0.194, 0.066] |  |
| LB | 1-2 | -0.201 | +0.016 | +0.108 | +0.109 [-0.022, 0.235] | +0.046 [-0.059, 0.141] |  |
| LB | 2-3 | -0.201 | +0.016 | +0.108 | +0.109 [-0.022, 0.235] | +0.079 [-0.059, 0.181] |  |
| LB | 3-4 | -0.201 | +0.016 | +0.108 | +0.109 [-0.022, 0.235] | +0.036 [-0.117, 0.171] |  |

fwd: 2024 to 2026; rev: 2026 to 2024. Delta AUC = 2026 minus 2024. Selection requires both ROI and boundary CIs to exclude zero. Saved estimates and CIs are reproduced unchanged.

## Table 3. Targeted Rereading Results and Directional Contrasts

| Parameter | Estimate (% or percentage points) | 95% CI | Numerator / denominator | Directional condition | One-sided 95% bound |
| --- | --- | --- | --- | --- | --- |
| 2024: grade 3 to 4 | 15.6 | [6.0, 27.6] | 21/135 | — | — |
| 2024: grade 4 to ≤3 | 38.2 | [20.7, 58.0] | 26/68 | — | — |
| 2026: grade 3 to 4 | 0.8 | [0.0, 2.7] | 1/122 | — | — |
| 2026: grade 4 to ≤3 | 50.9 | [32.4, 69.6] | 28/55 | — | — |
| T | -22.7 | [-45.3, -1.3] | — | >0 | Lower -41.5 |
| U | -50.1 | [-69.4, -30.8] | — | <0 | Upper -34.0 |
| T−U | 27.4 | [-2.0, 56.6] | — | >0 | Lower 2.4 |
| 2024 boundary selectivity | -54.7 | [-80.4, -30.1] | — | >0 | Lower -76.6 |
| 2026 boundary selectivity | -49.7 | [-78.8, -19.5] | — | <0 | Upper -24.2 |

Primary 800 images. Inverse inclusion-probability weighting. T and U: up minus down at 3–4 in 2024 and 2026. delta_year = T−U; delta_cutpoint = (3–4) minus (2–3) within year. Hypothesis 1a requires all three positive conditions jointly; hypothesis 1b requires U<0, T−U>0, and negative 2026 boundary selectivity.

## Table 4. Historical AI Predictions and Rereading Changes

| Panel | Parameter | Estimate (% or percentage points) | 95% CI | Numerator / denominator |
| --- | --- | --- | --- | --- |
| A | B | 9.1 | [0.0, 27.0] | 5/55 |
| A | C | 41.8 | [24.5, 59.0] | 23/55 |
| A | C−B | 32.7 | [3.7, 55.8] | — |
| B | 0-1 | 0.0 | [0.0, 0.0] | 0/3 |
| B | 1-2 | 11.7 | [0.0, 26.9] | 7/60 |
| B | 2-3 | 31.3 | [14.3, 51.0] | 31/99 |
| B | 3-4 | 69.7 | [50.0, 87.5] | 23/33 |

Panel A: B and C use the same 55 original grade-4 images. B: AI=4 and reread≤3; C: AI≤3 and reread≤3. C−B is the single contrast for hypotheses 2a and 2b. Panel B: numerator is reread≤k among AI≤k and original>k; images may enter multiple boundaries.

## Table 5. Evaluation of Fixed AI Predictions Using Original and Reread Labels

| Metric | Images | Original | Reread | Change | Change 95% CI |
| --- | --- | --- | --- | --- | --- |
| ACC | 300 | 37.3 | 46.7 | +9.3 | [0.7, 18.9] |
| below | 300 | 55.7 | 49.3 | -6.3 | — |
| above | 300 | 7.0 | 4.0 | -3.0 | — |
| MAE | 300 | 0.720 | 0.600 | -0.120 | [-0.240, -0.007] |

ACC, below, above are percentages; their changes are percentage points. MAE is in grades. Below/above are relative to the indicated reference labels; no CI was calculated for these rate changes.
