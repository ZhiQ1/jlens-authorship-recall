# Addendum 41 (LOCKED) — is "readable but not written" specific to recognised papers? (citation-matched target vs control)

Run 2026-12-03T03:39:12; prereg sha256 fad09f98231d8e396941d5a1649a82b091fccb81a893df6061042ea45f6e0ea7 (verified); deviations file sha256 16bbff1e64313107…; sample sha256 71eec66df974cc29…; script sha256 ab6a13429840e322…; shards 74 (parity shard 99 excluded); papers analysed 1842 of 1842 (target 921, control 921); group labels = group_tight: True. Intervals: author-team cluster bootstrap, one shared draw (a18b_common.Boot), 2000 draws, seed 41; percentile.

Bin counts (target = control by design): {"control": {"0-2": 100, "1025-2048": 29, "129-256": 95, "17-32": 100, "257-512": 75, "3-4": 100, "33-64": 100, "5-8": 100, "513-1024": 22, "65-128": 100, "9-16": 100}, "target": {"0-2": 100, "1025-2048": 29, "129-256": 95, "17-32": 100, "257-512": 75, "3-4": 100, "33-64": 100, "5-8": 100, "513-1024": 22, "65-128": 100, "9-16": 100}}

## 1. Primary family (Holm over 3, α = 0.05; TC = within-citation-bin target − control, equal bin weights)

| test | quantity | δ | estimate | 95% CI | Holm level | Holm-adj. CI | p | rejected | verdict |
|---|---|---|---|---|---|---|---|---|---|
| U1 | TC[W_PS − W_P0] (Σ L56–63 MLP push, fixed true-run scale; within-bin target − control, equal bin weights) | 0.5 | **+1.558** | [+1.082, +2.033] | 0.0167 | [+0.977, +2.126] | 0.0005 (two-sided bootstrap) | True | **supported** |
| U2 | TC[P_P0] (probe mean TS-MRR L56–62, set ii) | 0.01 | **+0.008** | [-0.014, +0.031] | 0.0500 | [-0.014, +0.031] | 0.4690 (two-sided bootstrap) | False | **not supported (inconclusive)** |
| U3 | TC[W_P0] inside (−0.5, +0.5) | 0.5 | **-0.067** | [-0.408, +0.262] | 0.0250 | [-0.440, +0.321] | 0.0060 (TOST (max of one-sided bootstrap p vs ±0.5)) | True | **the P0 push does not differ by recognition (bounded)** |

## 2. Readings (fixed at the lock, applied literally)

- U3 bounded → "absence of a P0 push holds equally in both groups".
- Any story / table / deck change needs user approval.

## 3. Secondary (pre-specified, no adjustment; 95% CI)

### Per-group values

| quantity | estimate | 95% CI | p | n |
|---|---|---|---|---|
| W_P0 [target] | +0.246 | [+0.068, +0.442] | 0.0140 | 921 |
| W_PS [target] | +2.460 | [+2.200, +2.736] | 0.0005 | 921 |
| W_PS − W_P0 [target] | +2.214 | [+1.915, +2.509] | 0.0005 | 921 |
| P_P0 [target] | +0.036 | [+0.022, +0.049] | 0.0005 | 921 |
| P_PS [target] | +0.012 | [+0.004, +0.019] | 0.0040 | 921 |
| W_P0 [control] | +0.169 | [+0.005, +0.332] | 0.0390 | 921 |
| W_PS [control] | +0.973 | [+0.753, +1.189] | 0.0005 | 921 |
| W_PS − W_P0 [control] | +0.804 | [+0.556, +1.051] | 0.0005 | 921 |
| P_P0 [control] | +0.022 | [+0.010, +0.034] | 0.0005 | 921 |
| P_PS [control] | +0.011 | [+0.004, +0.018] | 0.0030 | 921 |
| TC[W_PS] (equal bin weights) | +1.491 | [+1.092, +1.913] | 0.0005 | 1842 |
| TC[P_PS] (equal bin weights) | -0.001 | [-0.013, +0.010] | 0.7810 | 1842 |

### Paired nearest-log-citation analysis

| quantity | estimate | 95% CI | p | n |
|---|---|---|---|---|
| paired T − C [W_PS − W_P0] (U1) | +1.411 | [+0.758, +2.056] | 0.0005 | 921 |
| paired T − C [P_P0] (U2) | +0.013 | [-0.019, +0.045] | 0.3870 | 921 |
| paired T − C [W_P0] (U3) | +0.077 | [-0.367, +0.551] | 0.7190 (TOST p 0.0405) | 921 |
| pairs: mean |Δ log(1+citations)| | +0.030 | [nan, nan] |  | 921 |

### Mean of false_0…4 in place of false_0

| quantity | estimate | 95% CI | p | n |
|---|---|---|---|---|
| TC[W_PS − W_P0], true − mean(false_0…4) | +1.566 | [+1.170, +1.972] | 0.0005 | 1842 |
| W_PS − W_P0, true − mean(false_0…4) [target] | +2.156 | [+1.899, +2.411] | 0.0005 | 921 |
| W_PS − W_P0, true − mean(false_0…4) [control] | +0.772 | [+0.588, +0.959] | 0.0005 | 921 |
| TC[P_P0], true − mean(false_0…4) | +0.011 | [-0.006, +0.029] | 0.1830 | 1842 |
| P_P0, true − mean(false_0…4) [target] | +0.032 | [+0.021, +0.044] | 0.0005 | 921 |
| P_P0, true − mean(false_0…4) [control] | +0.017 | [+0.008, +0.026] | 0.0005 | 921 |
| TC[W_P0], true − mean(false_0…4) | -0.061 | [-0.292, +0.176] | 0.6320 | 1842 |
| W_P0, true − mean(false_0…4) [target] | +0.262 | [+0.111, +0.423] | 0.0020 | 921 |
| W_P0, true − mean(false_0…4) [control] | +0.193 | [+0.064, +0.315] | 0.0040 | 921 |
| TC[W_PS], true − mean(false_0…4) | +1.505 | [+1.168, +1.857] | 0.0005 | 1842 |
| W_PS, true − mean(false_0…4) [target] | +2.418 | [+2.190, +2.662] | 0.0005 | 921 |
| W_PS, true − mean(false_0…4) [control] | +0.965 | [+0.792, +1.134] | 0.0005 | 921 |
| TC[P_PS], true − mean(false_0…4) | +0.001 | [-0.007, +0.009] | 0.7520 | 1842 |
| P_PS, true − mean(false_0…4) [target] | +0.010 | [+0.005, +0.016] | 0.0005 | 921 |
| P_PS, true − mean(false_0…4) [control] | +0.008 | [+0.003, +0.014] | 0.0040 | 921 |

### Citation as a continuous moderator (target)

| quantity | estimate | 95% CI | p | n |
|---|---|---|---|---|
| slope of W_PS − W_P0 on log2(1+citations) [target] | +0.333 | [+0.215, +0.451] | 0.0005 | 921 |
| slope of P_P0 on log2(1+citations) [target] | -0.004 | [-0.010, +0.001] | 0.1350 | 921 |
| slope of W_P0 on log2(1+citations) [target] | -0.115 | [-0.200, -0.033] | 0.0040 | 921 |

### Per-bin target − control (descriptive, point estimates)

| quantity | estimate | 95% CI | p | n |
|---|---|---|---|---|
| per-bin 0-2: W_PS − W_P0 target − control | +0.649 | [nan, nan] |  | 200 |
| per-bin 0-2: P_P0 target − control | +0.018 | [nan, nan] |  | 200 |
| per-bin 0-2: W_P0 target − control | +0.736 | [nan, nan] |  | 200 |
| per-bin 3-4: W_PS − W_P0 target − control | +1.314 | [nan, nan] |  | 200 |
| per-bin 3-4: P_P0 target − control | +0.027 | [nan, nan] |  | 200 |
| per-bin 3-4: W_P0 target − control | +0.295 | [nan, nan] |  | 200 |
| per-bin 5-8: W_PS − W_P0 target − control | +0.511 | [nan, nan] |  | 200 |
| per-bin 5-8: P_P0 target − control | +0.054 | [nan, nan] |  | 200 |
| per-bin 5-8: W_P0 target − control | +0.770 | [nan, nan] |  | 200 |
| per-bin 9-16: W_PS − W_P0 target − control | +1.326 | [nan, nan] |  | 200 |
| per-bin 9-16: P_P0 target − control | +0.025 | [nan, nan] |  | 200 |
| per-bin 9-16: W_P0 target − control | +0.551 | [nan, nan] |  | 200 |
| per-bin 17-32: W_PS − W_P0 target − control | +1.525 | [nan, nan] |  | 200 |
| per-bin 17-32: P_P0 target − control | -0.000 | [nan, nan] |  | 200 |
| per-bin 17-32: W_P0 target − control | -0.538 | [nan, nan] |  | 200 |
| per-bin 33-64: W_PS − W_P0 target − control | +1.130 | [nan, nan] |  | 200 |
| per-bin 33-64: P_P0 target − control | +0.012 | [nan, nan] |  | 200 |
| per-bin 33-64: W_P0 target − control | +0.100 | [nan, nan] |  | 200 |
| per-bin 65-128: W_PS − W_P0 target − control | +1.397 | [nan, nan] |  | 200 |
| per-bin 65-128: P_P0 target − control | -0.003 | [nan, nan] |  | 200 |
| per-bin 65-128: W_P0 target − control | +0.164 | [nan, nan] |  | 200 |
| per-bin 129-256: W_PS − W_P0 target − control | +2.719 | [nan, nan] |  | 190 |
| per-bin 129-256: P_P0 target − control | +0.010 | [nan, nan] |  | 190 |
| per-bin 129-256: W_P0 target − control | -0.586 | [nan, nan] |  | 190 |
| per-bin 257-512: W_PS − W_P0 target − control | +1.634 | [nan, nan] |  | 150 |
| per-bin 257-512: P_P0 target − control | -0.010 | [nan, nan] |  | 150 |
| per-bin 257-512: W_P0 target − control | -0.433 | [nan, nan] |  | 150 |
| per-bin 513-1024: W_PS − W_P0 target − control | +1.404 | [nan, nan] |  | 44 |
| per-bin 513-1024: P_P0 target − control | -0.034 | [nan, nan] |  | 44 |
| per-bin 513-1024: W_P0 target − control | -0.444 | [nan, nan] |  | 44 |
| per-bin 1025-2048: W_PS − W_P0 target − control | +3.530 | [nan, nan] |  | 58 |
| per-bin 1025-2048: P_P0 target − control | -0.008 | [nan, nan] |  | 58 |
| per-bin 1025-2048: W_P0 target − control | -1.352 | [nan, nan] |  | 58 |

### Name-type strata (first author token 0: initial_first / given_first)

| type | group | quantity | estimate | 95% CI | n |
|---|---|---|---|---|---|
| initial_first | target | W_P0 [target, initial_first] | -0.140 | [-0.353, +0.077] | 688 |
| initial_first | target | W_PS [target, initial_first] | +2.456 | [+2.153, +2.761] | 688 |
| initial_first | target | W_PS − W_P0 [target, initial_first] | +2.596 | [+2.245, +2.944] | 688 |
| initial_first | target | P_P0 [target, initial_first] | +0.022 | [+0.009, +0.035] | 688 |
| initial_first | target | P_PS [target, initial_first] | +0.012 | [+0.005, +0.018] | 688 |
| initial_first | control | W_P0 [control, initial_first] | +0.014 | [-0.186, +0.217] | 622 |
| initial_first | control | W_PS [control, initial_first] | +0.897 | [+0.652, +1.152] | 622 |
| initial_first | control | W_PS − W_P0 [control, initial_first] | +0.882 | [+0.603, +1.181] | 622 |
| initial_first | control | P_P0 [control, initial_first] | +0.015 | [+0.001, +0.028] | 622 |
| initial_first | control | P_PS [control, initial_first] | +0.008 | [+0.000, +0.016] | 622 |
| initial_first | TC | TC[W_PS − W_P0] within initial_first (bins with ≥1 per group) | +1.800 | [+1.240, +2.340] | 1310 |
| initial_first | TC | TC[P_P0] within initial_first (bins with ≥1 per group) | +0.005 | [-0.020, +0.030] | 1310 |
| initial_first | TC | TC[W_P0] within initial_first (bins with ≥1 per group) | -0.292 | [-0.654, +0.068] | 1310 |
| given_first | target | W_P0 [target, given_first] | +1.385 | [+1.000, +1.785] | 233 |
| given_first | target | W_PS [target, given_first] | +2.472 | [+1.933, +3.046] | 233 |
| given_first | target | W_PS − W_P0 [target, given_first] | +1.088 | [+0.510, +1.692] | 233 |
| given_first | target | P_P0 [target, given_first] | +0.077 | [+0.041, +0.112] | 233 |
| given_first | target | P_PS [target, given_first] | +0.012 | [-0.009, +0.033] | 233 |
| given_first | control | W_P0 [control, given_first] | +0.470 | [+0.159, +0.764] | 294 |
| given_first | control | W_PS [control, given_first] | +1.134 | [+0.701, +1.580] | 294 |
| given_first | control | W_PS − W_P0 [control, given_first] | +0.664 | [+0.209, +1.151] | 294 |
| given_first | control | P_P0 [control, given_first] | +0.037 | [+0.012, +0.064] | 294 |
| given_first | control | P_PS [control, given_first] | +0.017 | [+0.003, +0.033] | 294 |
| given_first | TC | TC[W_PS − W_P0] within given_first (bins with ≥1 per group) | +0.701 | [-0.275, +1.806] | 527 |
| given_first | TC | TC[P_P0] within given_first (bins with ≥1 per group) | +0.026 | [-0.022, +0.069] | 527 |
| given_first | TC | TC[W_P0] within given_first (bins with ≥1 per group) | +0.901 | [+0.166, +1.601] | 527 |

| target: type difference (given_first − initial_first) | estimate | 95% CI | n |
|---|---|---|---|
| W_P0 given_first − initial_first [target] | +1.524 | [+1.092, +1.989] | 921 |
| P_P0 given_first − initial_first [target] | +0.056 | [+0.017, +0.094] | 921 |

"Two mechanisms" rule (a40 follow-up B; both W_P0 and P_P0 must differ by type in target in sign or significance): W_P0 differs True, P_P0 differs False → two mechanisms suggested: **False**. Other first-token roles excluded from the strata: {"particle_first": 4, "punct": 1}.

## 4. Checks (WARN only; numbers and thresholds kept)

- Parity shard 99 vs stored a40 shard 0 (thresholds: |Δ gold logit| ≤ 0.5 and rank equal on ≥ 0.95 of rows; |Δ W| ≤ 0.5 on ≥ 0.95): {"n_papers": 25, "skipped": 0, "dla_sum_within_tol_share": 1.0, "parity_rows": 350, "parity_dlogit_max": 0.0, "parity_dlogit_exact_share": 1.0, "parity_rank_equal_share": 1.0, "parity_both_share": 1.0, "parity_W_n": 50, "parity_W_absdiff_max": 5.41437572110226e-07, "parity_W_exact_share": 0.0, "parity_W_share_le_0p5": 1.0}.
- DLA sum = gold logit (tolerance 0.5 + 0.02|logit|): min share within tolerance over analysed shards 1.0; papers skipped by the chain rule 0.
- Probe alpha not at grid edge; 49 distractors per paper: {"alpha_edge_share": 0.0, "alpha_median": 55000.0, "alpha_range": [10000.0, 316227.7660168379], "set_ii_min_n": 49, "set_i_min_n": 49, "set_ii_share_same_given": 0.6332956635422899, "set_ii_full_same_given": 0.6248642779587406, "fold_sizes": {"0": 328, "1": 386, "2": 376, "3": 362, "4": 390}}.
- Bootstrap draws dropped (a bin/group with zero weight): {"U1": 0, "U2": 0, "U3": 0}.
- Tiny CPU full-pipeline test: see PROGRESS.md / logs (run before the GPU trial).

Figure: `a41_W_probe_by_group.png` (left: D_q,l per layer by group and position; right: probe TS-MRR per layer by group and position).

## 5. Exploratory (post hoc, not part of the locked tests)

- (none added by the analysis script; see below if any)

## 6. Limits (stated in the prereg, sec. 8)

- "Recognised" is defined by Stage 10/11 outputs (group_tight), not independently; controls are scarce above 512 citations, so the high-citation range rests on few bins (513-1024: 22 pairs, 1025-2048: 29 pairs); teacher forcing, one prompt format, direct effects only, weak probe (±0.03 MRR in a40); papers from addenda 16/39 are reused (different prompts).
