# Band A → band B: transform or cancel? — EXPLORATORY

Run 2026-12-03T03:43:17; rules `rules_written_before_data.md` sha256 23cc040c6a7c3574… (verified before computing); script sha256 d70a82cbfb485fa0…; shards 24, papers 600 (300 target / 300 control); author-team bootstrap 2000 (seed 45); 95% percentile CIs, no multiplicity correction. Band A = L52–56, band B = L57–61 (MLP outputs only). Push = MLP output · γ⊙W_U[gold] × clean-true final-norm scale at q (fixed scale). A-mean uses the cross-paper mean of each band-A layer's MLP output at that position type over the clean true runs of the 600 analysis papers (incl. the paper itself). A-resample-all: title span mapped by relative index, post-title aligned from the end.

## Readings (rules R1–R4, target group)

| pos | removal | ΔB [CI] | ΔW_act set PS [CI] | Δcomp [CI] | flip ΔB [CI] | flip − rpos ΔB [CI] | clean TS_B (±10% bound) | reading |
|---|---|---|---|---|---|---|---|---|
| P0 | rpos@P0 | -0.041 [-0.174, +0.085] | -0.185 [-0.244, -0.138] | +71.855 [+63.549, +80.136] | -0.479 [-0.659, -0.313] | -0.438 [-0.528, -0.356] | +0.253 (±0.025) | R2 partial: B's anti-A component depends on A (partial cancellation of A's direction), not a cancellation of gold push |
| P0 | rall | -0.051 [-0.185, +0.081] | -0.192 [-0.252, -0.144] | +71.234 [+62.641, +79.843] | -0.479 [-0.659, -0.313] | -0.438 [-0.528, -0.356] | +0.253 (±0.025) | R2 partial: B's anti-A component depends on A (partial cancellation of A's direction), not a cancellation of gold push |
| PS | rpos@PS | -1.402 [-1.692, -1.120] | -5.648 [-5.826, -5.472] | +98.206 [+92.679, +104.015] | -1.946 [-2.283, -1.622] | -0.544 [-0.665, -0.427] | +1.632 (±0.163) | R1 transform (B depends on A; flip goes further); R2 partial: B's anti-A component depends on A (partial cancellation of A's direction), not a cancellation of gold push |
| PS | rall | -1.434 [-1.734, -1.140] | -5.877 [-6.058, -5.697] | +99.335 [+93.617, +105.258] | -1.946 [-2.283, -1.622] | -0.544 [-0.665, -0.427] | +1.632 (±0.163) | R1 transform (B depends on A; flip goes further); R2 partial: B's anti-A component depends on A (partial cancellation of A's direction), not a cancellation of gold push |

## Total vs direct (target): Δ final gold logit vs band A's own direct change

| pos | removal | total [CI] | direct-only ΔAp [CI] | mediated [CI] | reading |
|---|---|---|---|---|---|
| P0 | rpos@P0 | -0.527 [-0.697, -0.359] | -0.115 [-0.188, -0.042] | -0.412 [-0.587, -0.238] | band A acts mostly through later layers |
| P0 | rall | -0.748 [-0.925, -0.573] | -0.115 [-0.188, -0.042] | -0.633 [-0.811, -0.457] | band A acts mostly through later layers |
| PS | rpos@PS | -2.266 [-2.687, -1.860] | -0.500 [-0.646, -0.356] | -1.766 [-2.135, -1.403] | band A acts mostly through later layers |
| PS | rall | -2.541 [-2.971, -2.135] | -0.500 [-0.646, -0.356] | -2.042 [-2.419, -1.678] | band A acts mostly through later layers |

## Per condition (target; Δ vs clean true copy; 95% CI)

### P0

| cond | band-B push Bp − Bp(true) | band-A push ΔAp (direct-only prediction) | late L62–63 push ΔLp | Δcomp | writer act ΔW_act (set PS) | writer push ΔW_dla (set PS) | Δ final gold logit (total) | Δm = Δlog10(1/rank) |
|---|---|---|---|---|---|---|---|---|
| false_0 | -0.253 [-0.418, -0.090] | -0.115 [-0.188, -0.042] | +0.226 [-0.026, +0.488] | +52.956 [+42.223, +64.032] | -0.257 [-0.330, -0.196] | -0.595 [-0.790, -0.449] | -0.791 [-1.040, -0.542] | -0.212 [-0.280, -0.146] |
| rall | -0.051 [-0.185, +0.081] | -0.115 [-0.188, -0.042] | +0.347 [+0.155, +0.547] | +71.234 [+62.641, +79.843] | -0.192 [-0.252, -0.144] | -0.444 [-0.604, -0.321] | -0.748 [-0.925, -0.573] | -0.057 [-0.107, -0.010] |
| rpos@P0 | -0.041 [-0.174, +0.085] | -0.115 [-0.188, -0.042] | +0.023 [-0.163, +0.212] | +71.855 [+63.549, +80.136] | -0.185 [-0.244, -0.138] | -0.428 [-0.586, -0.309] | -0.527 [-0.697, -0.359] | -0.055 [-0.103, -0.009] |
| mean@P0 | +0.373 [+0.255, +0.502] | -0.084 [-0.148, -0.020] | +0.356 [+0.210, +0.516] | +39.468 [+33.156, +45.753] | -0.126 [-0.164, -0.096] | -0.256 [-0.353, -0.182] | -0.971 [-1.118, -0.822] | +0.077 [+0.033, +0.121] |
| r52@P0 | +0.033 [-0.012, +0.079] | -0.012 [-0.031, +0.006] | +0.074 [+0.010, +0.147] | +4.608 [+2.943, +6.304] | -0.015 [-0.022, -0.009] | -0.032 [-0.046, -0.019] | -0.112 [-0.170, -0.051] | +0.016 [-0.002, +0.035] |
| r53@P0 | +0.011 [-0.037, +0.063] | -0.008 [-0.029, +0.014] | +0.070 [+0.002, +0.137] | +9.911 [+7.940, +12.019] | -0.027 [-0.035, -0.019] | -0.057 [-0.077, -0.041] | -0.175 [-0.235, -0.110] | +0.009 [-0.009, +0.027] |
| r54@P0 | +0.023 [-0.052, +0.103] | -0.026 [-0.066, +0.015] | +0.020 [-0.082, +0.122] | +28.954 [+25.497, +32.385] | -0.063 [-0.082, -0.047] | -0.137 [-0.189, -0.098] | -0.288 [-0.387, -0.190] | +0.031 [+0.001, +0.061] |
| r55@P0 | +0.057 [-0.037, +0.148] | -0.023 [-0.067, +0.023] | -0.025 [-0.132, +0.082] | +32.958 [+29.656, +36.487] | -0.066 [-0.089, -0.048] | -0.145 [-0.199, -0.101] | -0.232 [-0.334, -0.123] | +0.002 [-0.027, +0.032] |
| r56@P0 | +0.054 [-0.029, +0.141] | -0.062 [-0.105, -0.018] | +0.032 [-0.062, +0.134] | +33.801 [+30.095, +37.500] | -0.052 [-0.071, -0.036] | -0.116 [-0.164, -0.079] | -0.102 [-0.199, -0.003] | +0.023 [-0.007, +0.054] |
| flip@P0 | -0.479 [-0.659, -0.313] | -0.072 [-0.175, +0.033] | +0.240 [-0.006, +0.489] | +91.720 [+81.423, +103.062] | -0.247 [-0.319, -0.189] | -0.588 [-0.778, -0.444] | -0.615 [-0.852, -0.391] | -0.205 [-0.269, -0.140] |
| fflip@P0 | -2.132 [-2.298, -1.962] | -1.276 [-1.384, -1.173] | -1.707 [-1.971, -1.419] | +48.841 [+38.614, +59.425] | -0.216 [-0.262, -0.179] | -0.573 [-0.695, -0.478] | -3.075 [-3.425, -2.705] | -0.510 [-0.601, -0.422] |

Clean: clean TS_B = Bp(true) − Bp(false_0) +0.253 [+0.090, +0.418]; clean TS_A +0.115 [+0.042, +0.188]; clean comp(true) (B on A) -52.956 [-64.032, -42.223]; |d_A| +758.604 [+733.078, +784.959]; clean cos(v_B, d_A) -0.032 [-0.041, -0.022]

Per band-B / late layer, Δ push (target): false_0: L57 -0.031, L58 -0.055, L59 -0.069, L60 -0.067, L61 -0.030, L62 +0.195, L63 +0.031; rpos@P0: L57 -0.011, L58 -0.021, L59 -0.006, L60 +0.011, L61 -0.014, L62 +0.160, L63 -0.137; rall: L57 -0.014, L58 -0.023, L59 -0.014, L60 +0.003, L61 -0.003, L62 +0.350, L63 -0.003; flip@P0: L57 -0.060, L58 -0.126, L59 -0.120, L60 -0.097, L61 -0.076, L62 +0.047, L63 +0.194

### PS

| cond | band-B push Bp − Bp(true) | band-A push ΔAp (direct-only prediction) | late L62–63 push ΔLp | Δcomp | writer act ΔW_act (set PS) | writer push ΔW_dla (set PS) | Δ final gold logit (total) | Δm = Δlog10(1/rank) |
|---|---|---|---|---|---|---|---|---|
| false_0 | -1.632 [-1.983, -1.324] | -0.500 [-0.646, -0.356] | -0.387 [-0.667, -0.098] | +95.423 [+88.431, +102.556] | -7.359 [-7.564, -7.157] | -31.019 [-32.436, -29.728] | -3.279 [-3.785, -2.802] | -0.701 [-0.818, -0.586] |
| rall | -1.434 [-1.734, -1.140] | -0.500 [-0.646, -0.356] | -0.195 [-0.425, +0.033] | +99.335 [+93.617, +105.258] | -5.877 [-6.058, -5.697] | -24.938 [-26.132, -23.843] | -2.541 [-2.971, -2.135] | -0.577 [-0.679, -0.470] |
| rpos@PS | -1.402 [-1.692, -1.120] | -0.500 [-0.646, -0.356] | -0.502 [-0.720, -0.287] | +98.206 [+92.679, +104.015] | -5.648 [-5.826, -5.472] | -23.968 [-25.110, -22.899] | -2.266 [-2.687, -1.860] | -0.552 [-0.650, -0.447] |
| mean@PS | -1.489 [-1.793, -1.195] | -0.814 [-0.982, -0.648] | -0.465 [-0.704, -0.209] | +51.241 [+46.579, +56.289] | -3.386 [-3.518, -3.257] | -14.646 [-15.395, -13.907] | -1.821 [-2.167, -1.461] | -0.431 [-0.522, -0.338] |
| r52@PS | -0.214 [-0.305, -0.129] | -0.082 [-0.119, -0.043] | -0.084 [-0.161, -0.004] | +12.170 [+10.918, +13.395] | -0.746 [-0.778, -0.712] | -3.129 [-3.293, -2.964] | -0.329 [-0.447, -0.204] | -0.069 [-0.099, -0.037] |
| r53@PS | -0.229 [-0.307, -0.156] | -0.086 [-0.122, -0.049] | -0.072 [-0.157, +0.010] | +12.831 [+11.560, +14.192] | -0.767 [-0.808, -0.730] | -3.203 [-3.388, -3.030] | -0.316 [-0.416, -0.214] | -0.069 [-0.097, -0.043] |
| r54@PS | -0.583 [-0.738, -0.433] | -0.184 [-0.255, -0.110] | -0.232 [-0.349, -0.115] | +35.754 [+33.461, +38.098] | -1.829 [-1.905, -1.756] | -7.843 [-8.258, -7.434] | -0.798 [-0.990, -0.607] | -0.197 [-0.248, -0.146] |
| r55@PS | -0.625 [-0.793, -0.468] | -0.212 [-0.285, -0.131] | -0.252 [-0.384, -0.123] | +40.080 [+37.393, +42.840] | -2.001 [-2.080, -1.920] | -8.645 [-9.128, -8.207] | -0.885 [-1.113, -0.665] | -0.231 [-0.289, -0.176] |
| r56@PS | -0.530 [-0.691, -0.373] | -0.229 [-0.306, -0.155] | -0.318 [-0.455, -0.180] | +38.713 [+36.263, +41.127] | -1.767 [-1.841, -1.695] | -7.655 [-8.100, -7.241] | -0.957 [-1.180, -0.737] | -0.239 [-0.297, -0.186] |
| flip@PS | -1.946 [-2.283, -1.622] | -0.512 [-0.702, -0.323] | -0.617 [-0.884, -0.352] | +123.360 [+116.162, +130.880] | -6.745 [-6.935, -6.555] | -28.427 [-29.711, -27.243] | -3.466 [-3.979, -2.970] | -0.745 [-0.867, -0.623] |
| fflip@PS | -2.823 [-3.182, -2.490] | -1.820 [-2.041, -1.603] | -2.888 [-3.175, -2.590] | +49.326 [+41.008, +58.116] | -3.907 [-4.045, -3.775] | -16.785 [-17.602, -15.988] | -6.375 [-6.908, -5.828] | -0.995 [-1.131, -0.857] |

Clean: clean TS_B = Bp(true) − Bp(false_0) +1.632 [+1.324, +1.983]; clean TS_A +0.500 [+0.356, +0.646]; clean comp(true) (B on A) -95.423 [-102.556, -88.431]; |d_A| +727.982 [+704.387, +752.393]; clean cos(v_B, d_A) -0.076 [-0.081, -0.071]

Per band-B / late layer, Δ push (target): false_0: L57 -0.198, L58 -0.228, L59 -0.275, L60 -0.505, L61 -0.428, L62 -0.148, L63 -0.239; rpos@PS: L57 -0.174, L58 -0.182, L59 -0.259, L60 -0.390, L61 -0.398, L62 -0.194, L63 -0.308; rall: L57 -0.180, L58 -0.185, L59 -0.264, L60 -0.410, L61 -0.394, L62 -0.038, L63 -0.157; flip@PS: L57 -0.224, L58 -0.288, L59 -0.321, L60 -0.545, L61 -0.569, L62 -0.456, L63 -0.161

## Target − control (within citation bins) and control: see `bandAB_stats.csv` (group column). Key rows:

- P0 rall band-B push Bp − Bp(true) [control]: -0.071 [-0.169, +0.033]
- P0 rall band-B push Bp − Bp(true) [target−control (bins)]: -0.022 [-0.217, +0.167]
- P0 rall Δ final gold logit (total) [control]: -0.224 [-0.406, -0.034]
- P0 rall Δ final gold logit (total) [target−control (bins)]: -0.400 [-0.705, -0.100]
- P0 rpos@P0 band-B push Bp − Bp(true) [control]: -0.061 [-0.154, +0.042]
- P0 rpos@P0 band-B push Bp − Bp(true) [target−control (bins)]: -0.015 [-0.204, +0.172]
- P0 rpos@P0 Δ final gold logit (total) [control]: -0.200 [-0.379, -0.015]
- P0 rpos@P0 Δ final gold logit (total) [target−control (bins)]: -0.307 [-0.600, -0.015]
- P0 flip@P0 band-B push Bp − Bp(true) [control]: -0.393 [-0.522, -0.254]
- P0 flip@P0 band-B push Bp − Bp(true) [target−control (bins)]: -0.071 [-0.310, +0.157]
- P0 flip@P0 Δ final gold logit (total) [control]: -0.063 [-0.311, +0.181]
- P0 flip@P0 Δ final gold logit (total) [target−control (bins)]: -0.539 [-0.927, -0.148]
- PS rall band-B push Bp − Bp(true) [control]: -0.568 [-0.773, -0.379]
- PS rall band-B push Bp − Bp(true) [target−control (bins)]: -0.333 [-0.723, +0.050]
- PS rall Δ final gold logit (total) [control]: -0.846 [-1.166, -0.543]
- PS rall Δ final gold logit (total) [target−control (bins)]: -0.790 [-1.358, -0.222]
- PS rpos@PS band-B push Bp − Bp(true) [control]: -0.544 [-0.742, -0.360]
- PS rpos@PS band-B push Bp − Bp(true) [target−control (bins)]: -0.331 [-0.716, +0.050]
- PS rpos@PS Δ final gold logit (total) [control]: -0.758 [-1.053, -0.466]
- PS rpos@PS Δ final gold logit (total) [target−control (bins)]: -0.669 [-1.209, -0.118]
- PS flip@PS band-B push Bp − Bp(true) [control]: -0.890 [-1.128, -0.668]
- PS flip@PS band-B push Bp − Bp(true) [target−control (bins)]: -0.500 [-0.936, -0.056]
- PS flip@PS Δ final gold logit (total) [control]: -1.378 [-1.758, -1.006]
- PS flip@PS Δ final gold logit (total) [target−control (bins)]: -1.016 [-1.713, -0.315]

## Checks (WARN only; numbers kept)

- {"c1_logit_share_le_0p5": 1.0, "c1_push_share_within": 1.0, "c2_rpos_share_le_0p25": 1.0, "c2_flip52_share_le_0p25": 1.0, "c3_share_le_0p25": 1.0, "c4_share_within": 1.0, "align_prefix_same": 0.96, "align_suffix_same": 0.48, "align_suffix_tail_same": 1.0, "align_q_map": 1.0, "c1_logit_max": 0.375, "c2_rpos_max": 3.816874425410788e-07, "c3_max": 0.0, "c2_flip_band_info_max": 5.119180439320621, "skipped": 0, "means_n": 600}
- thresholds: C1 |Δ gold logit| ≤ 0.5 and |Δ push_l| ≤ 0.25 + 0.02|v| on ≥ 0.95 (vs raw/a40, batch-1); C2 rpos band-A push at q = false_0 value (≤ 0.25 on ≥ 0.99), flip exact for L52 (later band-A layers react to upstream edits; band-level difference is info only); C3 PS-only edits leave P0 unchanged (≤ 0.25 on ≥ 0.99); C4 DLA sum ≈ gold logit (≤ 0.5 + 0.02|logit| on ≥ 0.99).

Figure: `bandAB_bandB_push.png` (band-B push relative to the false_0 run per condition; PS and P0; dashed = clean true).

## Caveats

- Exploratory, not preregistered as a locked test; one prompt format, teacher forcing; MLP outputs only (attention in bands A/B not edited); DLA counts direct effects on the gold logit only; fixed scale = clean-true final norm (own-scale final logit reported as the real output); resampling uses one false title (false_0); title-span alignment for A-resample-all is approximate; writer neurons are selected on the same clean runs they are measured on (selection bias favours a clean-run TS signal, not the intervention contrasts).
