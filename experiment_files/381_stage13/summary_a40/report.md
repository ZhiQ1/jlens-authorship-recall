# Addendum 40 (LOCKED) — readable but not written at the initial position

Run 2026-12-03T00:09:02; prereg sha256 729ffee25cc9738d1cbef78413a6136073da7a08de0ae5c7d13a708a9d345a06 (verified); sample sha256 01f9b22ca16cb374…; script sha256 c2aaf33101ff9e22…; shards 24 (parity shard 99 excluded); papers 600 (target 300, control 300); group labels = group_tight: True. Intervals: author-team cluster bootstrap, one shared draw (a18b_common.Boot), 2000 draws, seed 40; percentile intervals.

## 1. Primary family (Holm over 3, α = 0.05; target papers)

| test | quantity | δ | estimate | 95% CI | Holm level | Holm-adj. CI | p | rejected | verdict |
|---|---|---|---|---|---|---|---|---|---|
| T1 | W_PS − W_P0 (Σ L56–63 MLP, fixed true-run final-norm scale), target | 0.5 | **+2.163** | [+1.674, +2.666] | 0.0167 | [+1.574, +2.760] | 0.0005 (two-sided bootstrap) | True | **supported** |
| T2 | W_P0 inside (−δ1, +δ1), target | 0.5 | **+0.072** | [-0.247, +0.387] | 0.0250 | [-0.300, +0.444] | 0.0040 (TOST (max of one-sided bootstrap p vs ±δ1)) | True | **no title-specific push at P0 (bounded)** |
| T3 | P_P0 = mean TS-MRR L56–62 (set ii), target | 0.01 | **+0.031** | [+0.009, +0.055] | 0.0500 | [+0.009, +0.055] | 0.0040 (two-sided bootstrap) | True | **supported** |

## 2. Readings (fixed at the lock, applied literally)

- T1 supported AND T2 bounded AND T3 supported → headline "readable but not written: at the initial position the first-author information is readable, yet the late MLPs write no title-specific push toward the initial, while at the surname position they do".
- Any story / hypothesis-table / deck change from this needs user approval.

## 3. Secondary / descriptive (no adjustment; 95% CI)

| quantity | estimate | 95% CI | n |
|---|---|---|---|
| W_P0 fixed [target] | +0.072 | [-0.247, +0.387] | 300 |
| W_PS fixed [target] | +2.234 | [+1.777, +2.713] | 300 |
| W_PS − W_P0 fixed [target] | +2.163 | [+1.674, +2.666] | 300 |
| P_P0 [target] | +0.031 | [+0.009, +0.055] | 300 |
| P_PS [target] | -0.005 | [-0.017, +0.006] | 300 |
| P_PS − P_P0 [target] | -0.036 | [-0.061, -0.013] | 300 |
| W_P0 fixed [control] | +0.158 | [-0.129, +0.438] | 300 |
| W_PS fixed [control] | +0.789 | [+0.343, +1.217] | 300 |
| W_PS − W_P0 fixed [control] | +0.632 | [+0.182, +1.056] | 300 |
| P_P0 [control] | +0.004 | [-0.019, +0.027] | 300 |
| P_PS [control] | +0.006 | [-0.005, +0.018] | 300 |
| P_PS − P_P0 [control] | +0.002 | [-0.023, +0.027] | 300 |
| ratio W_P0 / W_PS fixed [target] | +0.032 | [-0.121, +0.168] | 300 |
| W_PS − W_P0 fixed: target − control (within bins, Stage 10 weights, ≥ 20/group/bin) | +0.634 | [-0.094, +1.378] | 600 |
| P_P0: target − control (within bins, Stage 10 weights, ≥ 20/group/bin) | +0.033 | [-0.004, +0.073] | 600 |
| W_P0 fixed: target − control (within bins, Stage 10 weights, ≥ 20/group/bin) | +0.103 | [-0.423, +0.592] | 600 |
| P_PS: target − control (within bins, Stage 10 weights, ≥ 20/group/bin) | -0.004 | [-0.022, +0.014] | 600 |
| W_P0 own-norm (each run its own final-norm scale) [target] | +0.567 | [+0.317, +0.798] | 300 |
| W_P0 own − fixed [target] | +0.495 | [+0.301, +0.689] | 300 |
| W_PS own-norm (each run its own final-norm scale) [target] | +2.678 | [+2.261, +3.090] | 300 |
| W_PS own − fixed [target] | +0.444 | [+0.214, +0.670] | 300 |
| W_PS − W_P0 own-norm [target] | +2.111 | [+1.679, +2.556] | 300 |
| attention only Σ L50–63 fixed, P0 [target] | -0.026 | [-0.082, +0.027] | 300 |
| attention only Σ L50–63 fixed, PS [target] | +0.143 | [+0.053, +0.236] | 300 |
| MLP + attention Σ L50–63 fixed, P0 [target] | +0.100 | [-0.246, +0.452] | 300 |
| MLP + attention Σ L50–63 fixed, PS [target] | +2.664 | [+2.139, +3.220] | 300 |
| MLP only Σ L50–63 fixed, P0 [target] | +0.125 | [-0.208, +0.452] | 300 |
| MLP only Σ L50–63 fixed, PS [target] | +2.521 | [+2.035, +3.037] | 300 |
| attention only Σ L50–63 own-norm, P0 [target] | +0.096 | [+0.017, +0.174] | 300 |
| attention only Σ L50–63 own-norm, PS [target] | +0.248 | [+0.152, +0.346] | 300 |
| MLP + attention Σ L50–63 own-norm, P0 [target] | +0.756 | [+0.495, +1.008] | 300 |
| MLP + attention Σ L50–63 own-norm, PS [target] | +3.249 | [+2.769, +3.730] | 300 |
| W_P0 fixed, true − delete [target] | -0.824 | [-1.119, -0.522] | 300 |
| W_PS fixed, true − delete [target] | +1.813 | [+1.393, +2.222] | 300 |
| W_PS − W_P0 fixed, true − delete [target] | +2.637 | [+2.175, +3.085] | 300 |
| P_P0, true − delete [target] | +0.020 | [-0.005, +0.046] | 300 |
| P_PS, true − delete [target] | -0.008 | [-0.019, +0.004] | 300 |
| W_P0 fixed, true − false_mean [target] | +0.011 | [-0.256, +0.286] | 300 |
| W_PS fixed, true − false_mean [target] | +2.165 | [+1.758, +2.570] | 300 |
| W_PS − W_P0 fixed, true − false_mean [target] | +2.154 | [+1.704, +2.600] | 300 |
| P_P0, true − false_mean [target] | +0.038 | [+0.019, +0.058] | 300 |
| P_PS, true − false_mean [target] | -0.002 | [-0.010, +0.007] | 300 |
| P_P0 set i (random) top-1 [target] | +0.014 | [-0.011, +0.040] | 300 |
| P_PS set i (random) top-1 [target] | +0.018 | [-0.018, +0.053] | 300 |
| P_P0 set i (random) MRR [target] | +0.036 | [+0.014, +0.060] | 300 |
| P_PS set i (random) MRR [target] | +0.015 | [-0.007, +0.037] | 300 |
| P_P0 set ii top-1 [target] | +0.020 | [-0.003, +0.044] | 300 |
| P_PS set ii top-1 [target] | -0.013 | [-0.029, +0.001] | 300 |
| W_P0 fixed [target, initial_first] | -0.143 | [-0.501, +0.228] | 226 |
| W_PS fixed [target, initial_first] | +2.337 | [+1.777, +2.916] | 226 |
| W_PS − W_P0 fixed [target, initial_first] | +2.480 | [+1.947, +3.036] | 226 |
| P_P0 [target, initial_first] | +0.010 | [-0.015, +0.035] | 226 |
| P_PS [target, initial_first] | -0.002 | [-0.015, +0.010] | 226 |
| W_P0 fixed [target, given_first] | +0.727 | [-0.041, +1.398] | 74 |
| W_PS fixed [target, given_first] | +1.921 | [+1.094, +2.737] | 74 |
| W_PS − W_P0 fixed [target, given_first] | +1.195 | [+0.130, +2.365] | 74 |
| P_P0 [target, given_first] | +0.096 | [+0.048, +0.152] | 74 |
| P_PS [target, given_first] | -0.013 | [-0.041, +0.016] | 74 |

### Probe timing (descriptive only; target, TS-MRR set ii, 95% CI > 0)

- P0: {"first_layer_TS_CI_above_0": 44, "layers_TS_CI_above_0": [44, 46, 50, 52, 53, 55, 56, 57, 58, 59, 60, 61, 62], "peak_layer": 60, "peak": 0.037359042993807386}
- PS: {"first_layer_TS_CI_above_0": null, "layers_TS_CI_above_0": [], "peak_layer": 48, "peak": 0.007021210502082658}
- PS−P0: {"layers_CI_above_0": [], "layers_CI_below_0": [50, 51, 52, 53, 55, 56, 57, 58, 59, 60, 61, 62]}

## 4. Checks (WARN only; numbers and thresholds kept)

- Check 1 (parity shard 99 vs stored g1; threshold: |Δ gold logit| ≤ 0.5 and rank equal on ≥ 0.95 of rows) + DLA sum = gold logit: {"n_papers": 25, "skipped": 0, "dla_sum_within_tol_share": 1.0, "parity_rows": 150, "parity_dlogit_max": 0.0, "parity_dlogit_share_le_0p5": 1.0, "parity_rank_equal_share": 1.0, "parity_mean_abs_dlog10rank": 0.0, "parity_both_share": 1.0, "W_fixed_parity_n": 50, "W_fixed_absdiff_max": 9.932246953781032e-07, "W_fixed_absdiff_mean": 1.580527691924516e-07, "W_fixed_share_le_0p5": 1.0, "W_own_absdiff_max": 1.601874828338623e-06}; analysed shards: min share of rows with DLA sum within tolerance (0.5 + 0.02|logit|) 1.0; papers skipped by the chain rule 0.
- Check 2 (recomputed fixed-scale W vs exploratory g1 value, same papers): see W_fixed_* in the parity entry above (threshold used: |Δ| ≤ 0.5 on ≥ 0.95).
- Check 3 (probe alpha not at the grid edge; 49 distractors per paper): {"alpha_edge_share": 0.0, "alpha_median": 20811.3883008419, "alpha_range": [3162.277660168379, 316227.7660168379], "set_ii_min_n": 49, "set_i_min_n": 49, "set_ii_share_same_given": 0.6398979591836734, "set_ii_full_same_given": 0.6283333333333333, "fold_sizes": {"0": 149, "1": 105, "2": 96, "3": 131, "4": 119}}.
- Check 4 (tiny CPU full-pipeline test): see PROGRESS.md / logs (run before the GPU trial).

Figure: `a40_W_probe.png` (left: D_q,l per layer, P0 vs PS, with the W window; right: probe TS-MRR per layer, P0 vs PS).

## 5. Exploratory (post hoc, not part of the locked tests)

Post-hoc observations made after reading the results above (helper, 2026-12-03). Not tested and not pre-registered; they do not change any verdict.
- E1 (T3 depends on the first-token type): P_P0 is +0.096 [+0.048, +0.152] for given-name-first authors (n 74) but +0.010 [−0.015, +0.035] for initial-first authors (n 226). The confirmed "readable at P0" signal comes mostly from the minority whose first token is a given-name piece.
- E2 (no PS probe signal this time): P_PS is −0.005 [−0.017, +0.006]; no layer has a PS TS CI above 0, while P0 does at L44–L62 (13 of 19 layers). PS − P0 is below 0 at L50–L62. This differs from the exploratory sample (PS significant at L54–57, PS − P0 never separated). The "earlier at PS / later at P0" timing pattern does not replicate.
- E3 (deleted-title baseline): W_P0 (true − deleted) = −0.82 [−1.12, −0.52]. With no title at all, the late MLPs at P0 push the gold initial more than with the true title. Against the mean of false_0…4, W_P0 = +0.01. Only the false-title contrast is title-specific; the deleted contrast mixes in the effect of having any title.
- E4 (scale artefact replicated): with each run's own final-norm scale, W_P0 is +0.57 [+0.32, +0.80] instead of +0.07; the own − fixed difference is +0.50 at P0 and +0.44 at PS.
- E5 (target − control): W_PS − W_P0 within bins +0.63 [−0.09, +1.38]; P_P0 +0.033 [−0.004, +0.073]. Neither CI excludes 0. Only 6 bins are usable (control papers are concentrated in low-citation bins, because higher-bin controls were used up by earlier samples). The control group also shows a PS push (+0.79 [+0.34, +1.22]).

## 6. Limits (stated in the prereg, sec. 9)

- One prompt format (chain prompt, true first author teacher-forced); teacher forcing, not generation; the gold token differs between positions (initial vs surname), so W compares "push toward the right next token"; DLA counts direct effects only; the probe target is a crude whole-name embedding and the probe is weak; fresh with respect to the exploratory P0/PS data and addenda 16/39, not to Stage 10 aggregates; citation bins above 1,024 not sampled.
