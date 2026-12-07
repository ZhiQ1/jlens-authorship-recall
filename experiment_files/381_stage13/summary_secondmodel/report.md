# X3 — second-model replication on Qwen3-14B (EXPLORATORY)

Run 2026-12-04T05:18:50; model Qwen/Qwen3-14B @ 40c069824f4251a91eefaf281ebe4c544efd3e18; rules sha256 6f4ee3f1993a122bc4abfe01e81cab8a63be0606011699be698e263ed82330e6 (verified); sample (a41) sha256 71eec66df974cc29…; scripts 8caecbd7cefb… / 431253d9138c…; shards 74; papers 1842 of 1842 (target 921, control 921); summed per-shard compute 598.2 s. Groups = Qwen3-32B group_tight. Intervals: author-team cluster bootstrap, one shared draw (a18b_common.Boot), 2000 draws, seed 3103; 95% percentile, no adjustment.

## 1. Primary quantities (W = Σ L32–39 MLP push on the gold token, true − false_0, fixed true-run final-norm scale)

| quantity | estimate | 95% CI | n |
|---|---|---|---|
| W_P0 [target] (Σ L32–39) | **+0.111** | [-0.056, +0.274] | 921 |
| W_PS [target] (Σ L32–39) | **+1.632** | [+1.350, +1.913] | 921 |
| W_PS − W_P0 [target] (Σ L32–39) | **+1.521** | [+1.230, +1.799] | 921 |
| TC[W_PS − W_P0] (Σ L32–39, equal bin weights) | **+1.220** | [+0.794, +1.616] | 1842 |

## 2. Readings (fixed before data, applied literally)

- (a) first-token silence: **the first-token silence replicates**.
- (b) recognition-specific surname push: **the recognition-specific surname push replicates**.
- No story / table / deck change follows; any use needs user approval.

## 3. Qwen3-32B comparison

- 32B a40 T1: +2.163 [95% +1.674, +2.666; Holm +1.574, +2.760] — supported
- 32B a40 T2: +0.072 [95% -0.247, +0.387; Holm -0.300, +0.444] — no title-specific push at P0 (bounded)
- 32B a40 T3: +0.031 [95% +0.009, +0.055; Holm +0.009, +0.055] — supported
- 32B a41 U1: +1.558 [95% +1.082, +2.033; Holm +0.977, +2.126] — supported
- 32B a41 U2: +0.008 [95% -0.014, +0.031; Holm -0.014, +0.031] — not supported (inconclusive)
- 32B a41 U3: -0.067 [95% -0.408, +0.262; Holm -0.440, +0.321] — the P0 push does not differ by recognition (bounded)
- 32B a41 W_P0 [target]: +0.246 [+0.068, +0.442]
- 32B a41 W_PS [target]: +2.460 [+2.200, +2.736]
- 32B a41 W_PS − W_P0 [target]: +2.214 [+1.915, +2.509]
- 32B a41 W_P0 [control]: +0.169 [+0.005, +0.332]
- 32B a41 W_PS [control]: +0.973 [+0.753, +1.189]
- 32B a41 W_PS − W_P0 [control]: +0.804 [+0.556, +1.051]
- 32B a41 W_P0 [target, initial_first]: -0.140 [-0.353, +0.077]
- 32B a41 W_PS [target, initial_first]: +2.456 [+2.153, +2.761]
- 32B a41 W_PS − W_P0 [target, initial_first]: +2.596 [+2.245, +2.944]
- 32B a41 W_P0 [control, initial_first]: +0.014 [-0.186, +0.217]
- 32B a41 W_PS [control, initial_first]: +0.897 [+0.652, +1.152]
- 32B a41 W_PS − W_P0 [control, initial_first]: +0.882 [+0.603, +1.181]
- 32B a41 W_P0 [target, given_first]: +1.385 [+1.000, +1.785]
- 32B a41 W_PS [target, given_first]: +2.472 [+1.933, +3.046]
- 32B a41 W_PS − W_P0 [target, given_first]: +1.088 [+0.510, +1.692]
- 32B a41 W_P0 [control, given_first]: +0.470 [+0.159, +0.764]
- 32B a41 W_PS [control, given_first]: +1.134 [+0.701, +1.580]
- 32B a41 W_PS − W_P0 [control, given_first]: +0.664 [+0.209, +1.151]

| quantity (same papers, same bootstrap draw) | estimate | 95% CI | n |
|---|---|---|---|
| 32B W_P0 [target] (Σ L56–63) | +0.246 | [+0.064, +0.442] | 921 |
| 32B W_PS [target] (Σ L56–63) | +2.460 | [+2.188, +2.725] | 921 |
| 32B W_PS − W_P0 [target] (Σ L56–63) | +2.214 | [+1.903, +2.517] | 921 |
| 14B − 32B W_P0 [target] (paired) | -0.135 | [-0.279, +0.011] | 921 |
| 14B − 32B W_PS [target] (paired) | -0.829 | [-1.052, -0.623] | 921 |
| 32B W_P0 [control] (Σ L56–63) | +0.169 | [-0.000, +0.336] | 921 |
| 32B W_PS [control] (Σ L56–63) | +0.973 | [+0.757, +1.203] | 921 |
| 32B W_PS − W_P0 [control] (Σ L56–63) | +0.804 | [+0.563, +1.059] | 921 |
| 14B − 32B W_P0 [control] (paired) | -0.039 | [-0.180, +0.105] | 921 |
| 14B − 32B W_PS [control] (paired) | -0.422 | [-0.626, -0.223] | 921 |
| 32B TC[W_PS − W_P0] (Σ L56–63) | +1.558 | [+1.096, +2.014] | 1842 |
| 32B TC[W_P0] (Σ L56–63) | -0.067 | [-0.394, +0.256] | 1842 |
| 14B − 32B TC[W_PS − W_P0] (paired papers) | -0.338 | [-0.755, +0.102] | 1842 |

Other 32B vs 14B: {"n_matched": 1842, "spearman_log10rank_true_P0_14B_vs_32B": 0.8670748716791419, "spearman_W_P0_14B_vs_32B": 0.6046910737722202, "32B_rank_true_P0_target": {"median": 12.0, "share_rank1": 0.08034744842562432, "share_le10": 0.4733984799131379}, "32B_rank_true_P0_control": {"median": 15.0, "share_rank1": 0.06188925081433225, "share_le10": 0.39087947882736157}, "spearman_log10rank_true_PS_14B_vs_32B": 0.891425928097562, "spearman_W_PS_14B_vs_32B": 0.6199378994256229, "32B_rank_true_PS_target": {"median": 26.0, "share_rank1": 0.16503800217155265, "share_le10": 0.36373507057546145}, "32B_rank_true_PS_control": {"median": 96.0, "share_rank1": 0.06948968512486428, "share_le10": 0.21064060803474485}}

## Secondary: per group, other windows (last 1/8 of depth = L35–39), mean of false_0…4

| quantity | estimate | 95% CI | p | n |
|---|---|---|---|---|
| W_P0 [control] (Σ L32–39) | +0.130 | [-0.008, +0.265] | 0.0710 | 921 |
| W_PS [control] (Σ L32–39) | +0.550 | [+0.312, +0.790] | 0.0005 | 921 |
| W_PS − W_P0 [control] (Σ L32–39) | +0.420 | [+0.198, +0.640] | 0.0010 | 921 |
| TC[W_P0] (Σ L32–39) | -0.152 | [-0.440, +0.136] | 0.3210 | 1842 |
| TC[W_PS] (Σ L32–39) | +1.068 | [+0.663, +1.476] | 0.0005 | 1842 |
| W_P0 [target] (last 1/8: Σ L35–39) | -0.007 | [-0.151, +0.136] | 0.9390 | 921 |
| W_PS [target] (last 1/8: Σ L35–39) | +0.863 | [+0.622, +1.115] | 0.0005 | 921 |
| W_PS − W_P0 [target] (last 1/8: Σ L35–39) | +0.870 | [+0.615, +1.118] | 0.0005 | 921 |
| W_P0 [control] (last 1/8: Σ L35–39) | +0.061 | [-0.066, +0.193] | 0.3700 | 921 |
| W_PS [control] (last 1/8: Σ L35–39) | +0.343 | [+0.120, +0.564] | 0.0030 | 921 |
| W_PS − W_P0 [control] (last 1/8: Σ L35–39) | +0.281 | [+0.087, +0.489] | 0.0100 | 921 |
| TC[W_PS − W_P0] (last 1/8: Σ L35–39) | +0.649 | [+0.245, +1.011] | 0.0005 | 1842 |
| TC[W_P0] (last 1/8: Σ L35–39) | -0.185 | [-0.440, +0.069] | 0.1730 | 1842 |
| TC[W_PS] (last 1/8: Σ L35–39) | +0.464 | [+0.074, +0.833] | 0.0180 | 1842 |
| W_P0 [target] (Σ L32–39, true − mean(false_0…4)) | +0.165 | [+0.036, +0.290] | 0.0150 | 921 |
| W_PS [target] (Σ L32–39, true − mean(false_0…4)) | +1.597 | [+1.348, +1.841] | 0.0005 | 921 |
| W_PS − W_P0 [target] (Σ L32–39, true − mean(false_0…4)) | +1.431 | [+1.172, +1.672] | 0.0005 | 921 |
| W_P0 [control] (Σ L32–39, true − mean(false_0…4)) | +0.167 | [+0.051, +0.274] | 0.0050 | 921 |
| W_PS [control] (Σ L32–39, true − mean(false_0…4)) | +0.644 | [+0.455, +0.822] | 0.0005 | 921 |
| W_PS − W_P0 [control] (Σ L32–39, true − mean(false_0…4)) | +0.477 | [+0.302, +0.654] | 0.0005 | 921 |
| TC[W_PS − W_P0] (Σ L32–39, true − mean(false_0…4)) | +1.083 | [+0.737, +1.424] | 0.0005 | 1842 |
| TC[W_P0] (Σ L32–39, true − mean(false_0…4)) | -0.066 | [-0.272, +0.156] | 0.5700 | 1842 |
| TC[W_PS] (Σ L32–39, true − mean(false_0…4)) | +1.017 | [+0.696, +1.331] | 0.0005 | 1842 |

## Descriptive: the 14B model's own gold ranks (true title)

| quantity | estimate | 95% CI | p | n |
|---|---|---|---|---|
| log10 rank, true title, P0 [target] | +1.131 | [+1.084, +1.179] | 0.0005 | 921 |
| title effect on log10 rank (false_0 − true), P0 [target] | +0.216 | [+0.181, +0.251] | 0.0005 | 921 |
| log10 rank, true title, P0 [control] | +1.320 | [+1.266, +1.376] | 0.0005 | 921 |
| title effect on log10 rank (false_0 − true), P0 [control] | +0.102 | [+0.074, +0.132] | 0.0005 | 921 |
| TC[log10 rank true title, P0] (negative = target ranked better) | -0.208 | [-0.293, -0.129] | 0.0005 | 1842 |
| TC[log10 rank false_0 − true, P0] (positive = larger title effect for target) | +0.114 | [+0.058, +0.167] | 0.0005 | 1842 |
| log10 rank, true title, PS [target] | +1.536 | [+1.472, +1.600] | 0.0005 | 921 |
| title effect on log10 rank (false_0 − true), PS [target] | +0.651 | [+0.593, +0.707] | 0.0005 | 921 |
| log10 rank, true title, PS [control] | +1.940 | [+1.866, +2.012] | 0.0005 | 921 |
| title effect on log10 rank (false_0 − true), PS [control] | +0.239 | [+0.200, +0.277] | 0.0005 | 921 |
| TC[log10 rank true title, PS] (negative = target ranked better) | -0.421 | [-0.517, -0.316] | 0.0005 | 1842 |
| TC[log10 rank false_0 − true, PS] (positive = larger title effect for target) | +0.443 | [+0.364, +0.521] | 0.0005 | 1842 |

## Name-type strata

| quantity | estimate | 95% CI | p | n |
|---|---|---|---|---|
| W_P0 [target, initial_first] | -0.276 | [-0.456, -0.093] | 0.0020 | 688 |
| W_PS [target, initial_first] | +1.558 | [+1.238, +1.881] | 0.0005 | 688 |
| W_P0 [control, initial_first] | +0.009 | [-0.148, +0.178] | 0.9180 | 622 |
| W_PS [control, initial_first] | +0.521 | [+0.238, +0.794] | 0.0005 | 622 |
| TC[W_P0] within initial_first | -0.459 | [-0.787, -0.119] | 0.0070 | 1310 |
| W_P0 [target, given_first] | +1.252 | [+0.933, +1.565] | 0.0005 | 233 |
| W_PS [target, given_first] | +1.850 | [+1.313, +2.449] | 0.0005 | 233 |
| W_P0 [control, given_first] | +0.372 | [+0.129, +0.599] | 0.0020 | 294 |
| W_PS [control, given_first] | +0.583 | [+0.124, +1.036] | 0.0120 | 294 |
| TC[W_P0] within given_first | +0.916 | [+0.349, +1.447] | 0.0005 | 527 |

| position | group | n | median rank | share rank 1 | share rank ≤ 10 | mean log10 rank |
|---|---|---|---|---|---|---|
| P0 (first author first token) | target | 921 | 11 | 0.074 | 0.480 | 1.131 |
| P0 (first author first token) | control | 921 | 16 | 0.063 | 0.390 | 1.320 |
| PS (surname first token) | target | 921 | 32 | 0.127 | 0.327 | 1.536 |
| PS (surname first token) | control | 921 | 98 | 0.058 | 0.204 | 1.940 |

## Checks (WARN only; numbers and thresholds kept)

- DLA sum = gold logit (tolerance 0.5 + 0.02|logit|, threshold ≥ 0.99 of rows): min share over shards 1.0, max ratio 0.153.
- Chain rule: papers skipped 0 (threshold 0).
- Model sanity (true title, no threshold): P0 gold rank ≤ 10 share 0.435; PS 0.265.
- Tokenizer equality and tiny 40-layer test: see raw/secondmodel/precheck.json and PROGRESS.md.

Figure: `secondmodel_W.png`.

## Limits (stated before data)

- Groups come from the 32B model (group_tight), not from the 14B; same model family and tokenizer (weak independence); δ = 0.5 logit not rescaled to the 14B logit scale; "last 8 layers" = 20% of 14B depth vs 12.5% of 32B depth (last-1/8 window L35–39 reported as secondary); teacher forcing, one prompt format, direct effects only; the probe (a40 T3 / a41 U2) is not repeated.
