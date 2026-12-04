# Late layers L50–L63, batch 2 (3b path patching, 3c neuron clusters, Q4 transplant) — EXPLORATORY

Run 2026-12-03T05:24:37; rules sha256 fcbc03b879da54f0… (verified); script sha256 1965bd4c89a0d0bc…; papers 600 (target 300, control 300); author-team bootstrap 2000 (seed 47), 95 % percentile CI.

## 3b — path patching: band-A title write → receiver MLP input only (target)

PE_push = receiver gold push lost when only its MLP input sees the sender's false_0 write (fixed scale); share = PE_push / receiver title-specific push; PE_final = final gold logit lost; TE_final_r = final gold logit lost when the receiver's own output is set to false_0.

### P0

| sender | receiver | PE_push [CI] | TS_r | share_push [CI] | PE_id [CI] | share_id | PE_final [CI] | TE_final_r | share_final | PE_push T−C [CI] | label (push) | label (identity) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A_all | R56 | +0.045 [+0.004, +0.082] | +0.061 | +0.730 [+0.258, +0.898] | +0.054 [+0.012, +0.093] | +0.751 | +0.132 [+0.042, +0.219] | +0.101 | +1.309 | +0.025 [-0.027, +0.074] | reads band A's title write — B1 (P0 contrast) | reads band A's title write (identity) — B1 (P0 contrast) |
| A_attn | R56 | +0.018 [-0.002, +0.038] | +0.061 | +0.301 [-0.044, +0.664] | +0.025 [+0.004, +0.045] | +0.346 | +0.087 [+0.038, +0.134] | +0.101 | +0.860 | +0.039 [+0.011, +0.066] | B0 no detectable input (P0 contrast) | reads band A's title write (identity) — B1 (P0 contrast) |
| A_mlp | R56 | +0.022 [-0.010, +0.053] | +0.061 | +0.363 [-0.401, +0.668] | +0.028 [-0.004, +0.060] | +0.396 | +0.105 [+0.032, +0.176] | +0.101 | +1.036 | +0.003 [-0.039, +0.042] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_all | R57 | +0.017 [-0.027, +0.063] | +0.030 | +0.572 [-2.609, +3.621] | +0.021 [-0.024, +0.069] | +0.659 | +0.176 [+0.085, +0.273] | +0.184 | +0.954 | +0.000 [-0.060, +0.064] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_attn | R57 | +0.004 [-0.013, +0.021] | +0.030 | +0.132 [-1.903, +1.910] | +0.006 [-0.012, +0.023] | +0.178 | +0.068 [+0.028, +0.107] | +0.184 | +0.371 | +0.001 [-0.023, +0.026] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_mlp | R57 | +0.011 [-0.027, +0.049] | +0.030 | +0.368 [-4.052, +3.621] | +0.016 [-0.022, +0.055] | +0.517 | +0.162 [+0.078, +0.248] | +0.184 | +0.881 | +0.002 [-0.050, +0.055] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_all | R58 | +0.043 [-0.006, +0.096] | +0.055 | +0.791 [-0.183, +2.292] | +0.044 [-0.008, +0.097] | +0.796 | +0.150 [+0.072, +0.237] | +0.132 | +1.139 | +0.000 [-0.080, +0.080] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_attn | R58 | +0.020 [+0.001, +0.039] | +0.055 | +0.368 [-0.631, +1.945] | +0.020 [+0.001, +0.039] | +0.359 | +0.068 [+0.035, +0.102] | +0.132 | +0.516 | +0.013 [-0.016, +0.041] | reads band A's title write — B1 (P0 contrast) | reads band A's title write (identity) — B1 (P0 contrast) |
| A_mlp | R58 | +0.016 [-0.028, +0.060] | +0.055 | +0.291 [-1.659, +1.539] | +0.017 [-0.028, +0.062] | +0.301 | +0.106 [+0.037, +0.176] | +0.132 | +0.806 | -0.006 [-0.072, +0.061] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_all | R59 | +0.014 [-0.043, +0.073] | +0.070 | +0.199 [-2.372, +2.058] | +0.015 [-0.043, +0.077] | +0.221 | +0.034 [-0.057, +0.119] | +0.141 | +0.242 | -0.021 [-0.103, +0.061] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_attn | R59 | +0.009 [-0.012, +0.031] | +0.070 | +0.126 [-0.497, +0.836] | +0.009 [-0.013, +0.032] | +0.136 | -0.008 [-0.039, +0.024] | +0.141 | -0.055 | +0.008 [-0.018, +0.035] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_mlp | R59 | -0.003 [-0.050, +0.048] | +0.070 | -0.046 [-3.183, +1.790] | -0.003 [-0.052, +0.050] | -0.048 | +0.034 [-0.044, +0.107] | +0.141 | +0.238 | -0.025 [-0.092, +0.041] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_all | R60 | +0.070 [-0.005, +0.142] | +0.068 | +1.025 [-2.573, +5.692] | +0.069 [-0.006, +0.141] | +0.927 | -0.015 [-0.098, +0.070] | +0.051 | -0.294 | +0.044 [-0.048, +0.130] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_attn | R60 | +0.019 [-0.006, +0.044] | +0.068 | +0.281 [-1.073, +2.134] | +0.020 [-0.005, +0.047] | +0.273 | +0.003 [-0.027, +0.031] | +0.051 | +0.050 | +0.007 [-0.024, +0.038] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_mlp | R60 | +0.051 [-0.011, +0.111] | +0.068 | +0.740 [-1.819, +3.985] | +0.048 [-0.016, +0.108] | +0.637 | -0.020 [-0.090, +0.058] | +0.051 | -0.387 | +0.047 [-0.029, +0.119] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_all | R61 | +0.015 [-0.043, +0.073] | +0.029 | +0.516 [-5.114, +5.427] | +0.010 [-0.050, +0.071] | +0.317 | +0.164 [+0.080, +0.249] | +0.081 | +2.025 | +0.007 [-0.062, +0.082] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_attn | R61 | -0.003 [-0.020, +0.014] | +0.029 | -0.118 [-2.292, +2.538] | -0.003 [-0.021, +0.015] | -0.103 | +0.012 [-0.010, +0.034] | +0.081 | +0.149 | +0.003 [-0.020, +0.026] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_mlp | R61 | +0.007 [-0.049, +0.063] | +0.029 | +0.224 [-4.862, +6.191] | +0.005 [-0.051, +0.063] | +0.146 | +0.160 [+0.087, +0.236] | +0.081 | +1.972 | +0.006 [-0.059, +0.075] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_all | J | +0.504 [+0.341, +0.660] | +0.313 | +1.609 [+1.271, +2.612] | +0.458 [+0.288, +0.621] | +1.376 | +0.385 [+0.175, +0.589] | +0.516 | +0.746 | +0.042 [-0.198, +0.262] | reads band A's title write — B1 (P0 contrast) | reads band A's title write (identity) — B1 (P0 contrast) |
| A_attn | J | +0.011 [-0.074, +0.092] | +0.313 | +0.034 [-0.420, +0.243] | +0.056 [-0.032, +0.140] | +0.169 | +0.272 [+0.183, +0.359] | +0.516 | +0.527 | +0.098 [-0.006, +0.201] | B0 no detectable input (P0 contrast) | B0 no detectable input (P0 contrast) |
| A_mlp | J | +0.277 [+0.132, +0.415] | +0.313 | +0.883 [+0.584, +1.418] | +0.267 [+0.122, +0.407] | +0.802 | +0.396 [+0.217, +0.572] | +0.516 | +0.767 | -0.046 [-0.255, +0.140] | reads band A's title write — B1 (P0 contrast) | reads band A's title write (identity) — B1 (P0 contrast) |

- all-paths band-A (A_all) total effect on final gold logit at P0: +0.606 [+0.385, +0.815]

### PS

| sender | receiver | PE_push [CI] | TS_r | share_push [CI] | PE_id [CI] | share_id | PE_final [CI] | TE_final_r | share_final | PE_push T−C [CI] | label (push) | label (identity) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A_all | R56 | +0.211 [+0.145, +0.277] | +0.227 | +0.926 [+0.850, +1.018] | +0.219 [+0.151, +0.287] | +0.929 | +0.739 [+0.554, +0.939] | +0.958 | +0.771 | +0.075 [-0.011, +0.165] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| A_attn | R56 | +0.080 [+0.055, +0.109] | +0.227 | +0.353 [+0.269, +0.470] | +0.083 [+0.057, +0.111] | +0.351 | +0.174 [+0.107, +0.243] | +0.958 | +0.181 | +0.034 [+0.001, +0.069] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| A_mlp | R56 | +0.163 [+0.108, +0.220] | +0.227 | +0.719 [+0.591, +0.864] | +0.172 [+0.115, +0.228] | +0.728 | +0.500 [+0.352, +0.655] | +0.958 | +0.522 | +0.049 [-0.024, +0.123] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| L52 | R56 | +0.036 [+0.020, +0.053] | +0.227 | +0.159 [+0.098, +0.226] | +0.037 [+0.021, +0.054] | +0.156 | +0.094 [+0.051, +0.139] | +0.958 | +0.099 | +0.005 [-0.015, +0.025] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| L53 | R56 | +0.035 [+0.021, +0.050] | +0.227 | +0.155 [+0.099, +0.223] | +0.033 [+0.018, +0.048] | +0.139 | +0.060 [+0.019, +0.104] | +0.958 | +0.063 | +0.021 [+0.003, +0.040] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| L54 | R56 | +0.081 [+0.046, +0.116] | +0.227 | +0.354 [+0.244, +0.470] | +0.086 [+0.050, +0.124] | +0.364 | +0.238 [+0.148, +0.329] | +0.958 | +0.249 | +0.020 [-0.022, +0.065] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| L55 | R56 | +0.095 [+0.058, +0.134] | +0.227 | +0.416 [+0.281, +0.592] | +0.101 [+0.064, +0.141] | +0.427 | +0.235 [+0.132, +0.335] | +0.958 | +0.245 | +0.031 [-0.023, +0.087] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| L56 | R56 | +0.005 [+0.002, +0.008] | +0.227 | +0.023 [+0.011, +0.039] | +0.005 [+0.002, +0.008] | +0.022 | +0.000 [-0.010, +0.010] | +0.958 | +0.000 | +0.005 [+0.000, +0.009] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| A_all | R57 | +0.193 [+0.121, +0.272] | +0.198 | +0.975 [+0.891, +1.092] | +0.195 [+0.121, +0.272] | +0.995 | +0.699 [+0.516, +0.894] | +0.781 | +0.894 | +0.107 [+0.005, +0.210] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| A_attn | R57 | +0.042 [+0.021, +0.066] | +0.198 | +0.213 [+0.118, +0.327] | +0.044 [+0.022, +0.067] | +0.224 | +0.116 [+0.064, +0.169] | +0.781 | +0.148 | -0.024 [-0.055, +0.008] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| A_mlp | R57 | +0.176 [+0.108, +0.244] | +0.198 | +0.886 [+0.739, +1.101] | +0.177 [+0.111, +0.244] | +0.903 | +0.587 [+0.424, +0.758] | +0.781 | +0.752 | +0.114 [+0.020, +0.209] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| L52 | R57 | +0.020 [+0.005, +0.035] | +0.198 | +0.099 [+0.026, +0.189] | +0.023 [+0.009, +0.039] | +0.118 | +0.066 [+0.031, +0.104] | +0.781 | +0.085 | +0.004 [-0.017, +0.025] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| L53 | R57 | +0.030 [+0.015, +0.045] | +0.198 | +0.153 [+0.084, +0.254] | +0.029 [+0.014, +0.044] | +0.148 | +0.058 [+0.023, +0.096] | +0.781 | +0.074 | +0.006 [-0.016, +0.027] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| L54 | R57 | +0.057 [+0.025, +0.090] | +0.198 | +0.286 [+0.150, +0.444] | +0.061 [+0.029, +0.094] | +0.312 | +0.166 [+0.088, +0.240] | +0.781 | +0.213 | +0.022 [-0.023, +0.067] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1 |
| L55 | R57 | +0.076 [+0.038, +0.114] | +0.198 | +0.384 [+0.213, +0.584] | +0.077 [+0.038, +0.116] | +0.394 | +0.240 [+0.148, +0.340] | +0.781 | +0.308 | +0.005 [-0.050, +0.059] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| L56 | R57 | +0.050 [+0.008, +0.092] | +0.198 | +0.255 [+0.057, +0.469] | +0.049 [+0.009, +0.089] | +0.250 | +0.181 [+0.088, +0.274] | +0.781 | +0.232 | +0.019 [-0.039, +0.073] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| A_all | R58 | +0.153 [+0.070, +0.236] | +0.228 | +0.671 [+0.453, +0.837] | +0.150 [+0.070, +0.231] | +0.687 | +0.484 [+0.315, +0.659] | +0.686 | +0.705 | -0.076 [-0.189, +0.037] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| A_attn | R58 | +0.035 [+0.010, +0.059] | +0.228 | +0.152 [+0.052, +0.262] | +0.033 [+0.008, +0.057] | +0.150 | +0.043 [-0.002, +0.086] | +0.686 | +0.062 | -0.009 [-0.038, +0.021] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| A_mlp | R58 | +0.142 [+0.068, +0.221] | +0.228 | +0.625 [+0.403, +0.821] | +0.139 [+0.065, +0.214] | +0.635 | +0.387 [+0.241, +0.538] | +0.686 | +0.565 | -0.065 [-0.170, +0.041] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| L52 | R58 | +0.018 [+0.002, +0.034] | +0.228 | +0.079 [+0.008, +0.150] | +0.021 [+0.004, +0.037] | +0.094 | +0.002 [-0.029, +0.033] | +0.686 | +0.002 | -0.017 [-0.038, +0.006] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| L53 | R58 | +0.025 [+0.008, +0.042] | +0.228 | +0.110 [+0.037, +0.203] | +0.025 [+0.008, +0.041] | +0.112 | +0.025 [-0.007, +0.057] | +0.686 | +0.036 | +0.000 [-0.024, +0.024] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| L54 | R58 | +0.023 [-0.016, +0.063] | +0.228 | +0.100 [-0.095, +0.243] | +0.022 [-0.019, +0.062] | +0.101 | +0.010 [-0.056, +0.073] | +0.686 | +0.014 | -0.036 [-0.086, +0.015] | B0 no detectable input | B0 no detectable input |
| L55 | R58 | +0.040 [-0.005, +0.085] | +0.228 | +0.177 [-0.028, +0.330] | +0.041 [-0.004, +0.084] | +0.186 | +0.136 [+0.056, +0.214] | +0.686 | +0.198 | -0.024 [-0.087, +0.040] | B0 no detectable input | B0 no detectable input |
| L56 | R58 | +0.065 [+0.021, +0.110] | +0.228 | +0.286 [+0.103, +0.539] | +0.062 [+0.019, +0.109] | +0.286 | +0.205 [+0.117, +0.293] | +0.686 | +0.299 | -0.016 [-0.078, +0.046] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| A_all | R59 | +0.232 [+0.142, +0.323] | +0.272 | +0.852 [+0.637, +1.157] | +0.231 [+0.144, +0.323] | +0.834 | +0.442 [+0.294, +0.606] | +0.739 | +0.598 | +0.040 [-0.069, +0.157] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| A_attn | R59 | +0.047 [+0.024, +0.072] | +0.272 | +0.173 [+0.089, +0.295] | +0.043 [+0.020, +0.067] | +0.155 | +0.038 [-0.002, +0.079] | +0.739 | +0.051 | +0.030 [-0.007, +0.069] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| A_mlp | R59 | +0.208 [+0.127, +0.294] | +0.272 | +0.763 [+0.562, +1.067] | +0.210 [+0.129, +0.296] | +0.758 | +0.352 [+0.211, +0.501] | +0.739 | +0.476 | +0.037 [-0.062, +0.137] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| L52 | R59 | +0.017 [-0.001, +0.035] | +0.272 | +0.063 [-0.003, +0.135] | +0.019 [+0.001, +0.037] | +0.069 | +0.024 [-0.005, +0.053] | +0.739 | +0.032 | +0.011 [-0.014, +0.035] | B0 no detectable input | reads band A's title write (identity) — B1-partial (< 30 %) |
| L53 | R59 | +0.008 [-0.009, +0.024] | +0.272 | +0.028 [-0.041, +0.098] | +0.005 [-0.011, +0.022] | +0.020 | -0.001 [-0.032, +0.032] | +0.739 | -0.001 | -0.015 [-0.041, +0.011] | B0 no detectable input | B0 no detectable input |
| L54 | R59 | +0.083 [+0.044, +0.124] | +0.272 | +0.305 [+0.170, +0.507] | +0.080 [+0.042, +0.122] | +0.290 | +0.093 [+0.029, +0.159] | +0.739 | +0.125 | +0.048 [-0.004, +0.101] | reads band A's title write — B1 | reads band A's title write (identity) — B1-partial (< 30 %) |
| L55 | R59 | +0.059 [+0.014, +0.102] | +0.272 | +0.216 [+0.064, +0.383] | +0.057 [+0.012, +0.101] | +0.206 | +0.086 [+0.012, +0.161] | +0.739 | +0.117 | +0.010 [-0.049, +0.070] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| L56 | R59 | +0.088 [+0.039, +0.137] | +0.272 | +0.322 [+0.170, +0.532] | +0.089 [+0.039, +0.141] | +0.322 | +0.186 [+0.104, +0.272] | +0.739 | +0.251 | +0.053 [-0.006, +0.110] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| A_all | R60 | +0.329 [+0.220, +0.437] | +0.506 | +0.651 [+0.491, +0.812] | +0.319 [+0.208, +0.427] | +0.626 | +0.622 [+0.470, +0.794] | +0.948 | +0.656 | +0.113 [-0.019, +0.258] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| A_attn | R60 | +0.052 [+0.028, +0.077] | +0.506 | +0.104 [+0.058, +0.152] | +0.047 [+0.023, +0.072] | +0.092 | +0.074 [+0.042, +0.108] | +0.948 | +0.078 | +0.018 [-0.015, +0.050] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| A_mlp | R60 | +0.299 [+0.196, +0.403] | +0.506 | +0.592 [+0.434, +0.752] | +0.295 [+0.191, +0.396] | +0.578 | +0.544 [+0.400, +0.701] | +0.948 | +0.574 | +0.120 [+0.002, +0.255] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| L52 | R60 | +0.040 [+0.022, +0.058] | +0.506 | +0.079 [+0.047, +0.117] | +0.040 [+0.022, +0.058] | +0.078 | +0.052 [+0.027, +0.078] | +0.948 | +0.055 | +0.016 [-0.009, +0.043] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| L53 | R60 | +0.022 [+0.005, +0.040] | +0.506 | +0.044 [+0.010, +0.080] | +0.021 [+0.004, +0.039] | +0.042 | +0.025 [-0.001, +0.053] | +0.948 | +0.027 | -0.001 [-0.028, +0.026] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| L54 | R60 | +0.092 [+0.051, +0.137] | +0.506 | +0.182 [+0.109, +0.265] | +0.091 [+0.048, +0.136] | +0.179 | +0.120 [+0.053, +0.186] | +0.948 | +0.127 | +0.014 [-0.036, +0.067] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| L55 | R60 | +0.101 [+0.055, +0.147] | +0.506 | +0.200 [+0.118, +0.292] | +0.104 [+0.057, +0.152] | +0.205 | +0.180 [+0.102, +0.268] | +0.948 | +0.190 | +0.089 [+0.022, +0.157] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| L56 | R60 | +0.082 [+0.019, +0.141] | +0.506 | +0.163 [+0.041, +0.272] | +0.080 [+0.018, +0.141] | +0.157 | +0.140 [+0.046, +0.233] | +0.948 | +0.148 | -0.006 [-0.087, +0.072] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| A_all | R61 | +0.256 [+0.155, +0.364] | +0.428 | +0.597 [+0.405, +0.860] | +0.233 [+0.130, +0.338] | +0.520 | +0.510 [+0.365, +0.661] | +0.965 | +0.529 | +0.091 [-0.052, +0.230] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| A_attn | R61 | +0.031 [+0.007, +0.054] | +0.428 | +0.072 [+0.018, +0.138] | +0.031 [+0.007, +0.054] | +0.069 | +0.043 [+0.011, +0.074] | +0.965 | +0.045 | +0.004 [-0.031, +0.038] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| A_mlp | R61 | +0.234 [+0.139, +0.334] | +0.428 | +0.546 [+0.360, +0.798] | +0.212 [+0.118, +0.310] | +0.473 | +0.452 [+0.317, +0.592] | +0.965 | +0.468 | +0.103 [-0.033, +0.234] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| L52 | R61 | +0.003 [-0.014, +0.019] | +0.428 | +0.007 [-0.036, +0.044] | +0.007 [-0.011, +0.023] | +0.015 | +0.003 [-0.019, +0.024] | +0.965 | +0.003 | -0.004 [-0.027, +0.018] | B0 no detectable input | B0 no detectable input |
| L53 | R61 | +0.021 [+0.000, +0.043] | +0.428 | +0.048 [+0.001, +0.105] | +0.018 [-0.002, +0.040] | +0.041 | +0.032 [+0.004, +0.060] | +0.965 | +0.033 | +0.000 [-0.030, +0.028] | reads band A's title write — B1-partial (< 30 %) | B0 no detectable input |
| L54 | R61 | +0.048 [+0.006, +0.090] | +0.428 | +0.112 [+0.015, +0.219] | +0.050 [+0.008, +0.091] | +0.111 | +0.080 [+0.027, +0.138] | +0.965 | +0.083 | -0.013 [-0.067, +0.045] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| L55 | R61 | +0.087 [+0.033, +0.141] | +0.428 | +0.202 [+0.086, +0.351] | +0.077 [+0.025, +0.129] | +0.172 | +0.120 [+0.049, +0.192] | +0.965 | +0.124 | +0.070 [-0.002, +0.141] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| L56 | R61 | +0.097 [+0.037, +0.159] | +0.428 | +0.226 [+0.094, +0.396] | +0.092 [+0.035, +0.154] | +0.206 | +0.189 [+0.113, +0.269] | +0.965 | +0.196 | +0.060 [-0.019, +0.143] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| A_all | J | +1.994 [+1.655, +2.341] | +1.860 | +1.072 [+1.003, +1.157] | +1.873 [+1.542, +2.209] | +0.993 | +2.525 [+2.101, +2.955] | +2.614 | +0.966 | +0.276 [-0.170, +0.718] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| A_attn | J | +0.482 [+0.374, +0.594] | +1.860 | +0.259 [+0.215, +0.304] | +0.514 [+0.403, +0.627] | +0.272 | +0.423 [+0.299, +0.555] | +2.614 | +0.162 | +0.103 [-0.032, +0.240] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| A_mlp | J | +1.806 [+1.483, +2.135] | +1.860 | +0.971 [+0.894, +1.061] | +1.737 [+1.425, +2.055] | +0.921 | +2.271 [+1.864, +2.690] | +2.614 | +0.869 | +0.259 [-0.182, +0.678] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| L52 | J | +0.264 [+0.195, +0.339] | +1.860 | +0.142 [+0.110, +0.176] | +0.294 [+0.223, +0.370] | +0.156 | +0.226 [+0.150, +0.306] | +2.614 | +0.086 | +0.078 [-0.012, +0.172] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| L53 | J | +0.213 [+0.146, +0.284] | +1.860 | +0.115 [+0.084, +0.148] | +0.233 [+0.166, +0.304] | +0.124 | +0.179 [+0.098, +0.263] | +2.614 | +0.068 | -0.033 [-0.124, +0.059] | reads band A's title write — B1-partial (< 30 %) | reads band A's title write (identity) — B1-partial (< 30 %) |
| L54 | J | +0.719 [+0.552, +0.890] | +1.860 | +0.387 [+0.321, +0.451] | +0.763 [+0.596, +0.934] | +0.405 | +0.701 [+0.513, +0.890] | +2.614 | +0.268 | +0.086 [-0.114, +0.279] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| L55 | J | +0.814 [+0.638, +1.003] | +1.860 | +0.438 [+0.368, +0.511] | +0.847 [+0.671, +1.038] | +0.449 | +0.893 [+0.678, +1.113] | +2.614 | +0.341 | +0.366 [+0.124, +0.631] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |
| L56 | J | +0.561 [+0.403, +0.728] | +1.860 | +0.302 [+0.234, +0.376] | +0.578 [+0.421, +0.746] | +0.306 | +0.823 [+0.635, +1.033] | +2.614 | +0.315 | +0.091 [-0.124, +0.309] | reads band A's title write — B1 | reads band A's title write (identity) — B1 |

- all-paths band-A (A_all) total effect on final gold logit at PS: +2.586 [+2.165, +3.028]

### Non-additivity (final gold logit, target)

- P0|A_all|receivers: sum_single +0.642 [+0.352, +0.936]; joint +0.385 [+0.175, +0.589]
- P0|A_attn|receivers: sum_single +0.230 [+0.136, +0.325]; joint +0.272 [+0.183, +0.359]
- P0|A_mlp|receivers: sum_single +0.547 [+0.308, +0.795]; joint +0.396 [+0.217, +0.572]
- PS|A_all|receivers: sum_single +3.496 [+2.884, +4.210]; joint +2.525 [+2.101, +2.955]
- PS|A_attn|receivers: sum_single +0.486 [+0.364, +0.617]; joint +0.423 [+0.299, +0.555]
- PS|A_mlp|receivers: sum_single +2.822 [+2.305, +3.434]; joint +2.271 [+1.864, +2.690]
- PS|L52|receivers: sum_single +0.240 [+0.160, +0.324]; joint +0.226 [+0.150, +0.306]
- PS|L53|receivers: sum_single +0.199 [+0.113, +0.290]; joint +0.179 [+0.098, +0.263]
- PS|L54|receivers: sum_single +0.707 [+0.510, +0.911]; joint +0.701 [+0.513, +0.890]
- PS|L55|receivers: sum_single +0.997 [+0.759, +1.257]; joint +0.893 [+0.678, +1.113]
- PS|L56|receivers: sum_single +0.901 [+0.678, +1.149]; joint +0.823 [+0.635, +1.033]
- PS|R56|senders: sum_layers +0.628 [+0.419, +0.836]; A_all +0.739 [+0.554, +0.939]; attn_plus_mlp +0.673 [+0.478, +0.877]
- PS|R57|senders: sum_layers +0.712 [+0.484, +0.948]; A_all +0.699 [+0.516, +0.894]; attn_plus_mlp +0.703 [+0.513, +0.909]
- PS|R58|senders: sum_layers +0.377 [+0.204, +0.550]; A_all +0.484 [+0.315, +0.659]; attn_plus_mlp +0.430 [+0.263, +0.593]
- PS|R59|senders: sum_layers +0.387 [+0.205, +0.581]; A_all +0.442 [+0.294, +0.606]; attn_plus_mlp +0.389 [+0.227, +0.558]
- PS|R60|senders: sum_layers +0.518 [+0.353, +0.695]; A_all +0.622 [+0.470, +0.794]; attn_plus_mlp +0.618 [+0.463, +0.789]
- PS|R61|senders: sum_layers +0.423 [+0.269, +0.575]; A_all +0.510 [+0.365, +0.661]; attn_plus_mlp +0.495 [+0.349, +0.649]
- PS|J|senders: sum_layers +2.821 [+2.239, +3.446]; A_all +2.525 [+2.101, +2.955]; attn_plus_mlp +2.694 [+2.199, +3.209]

## 3c — neuron clusters (L56–63 MLP neurons; FIT half = even author teams for selection + clustering, EVAL half = odd teams for all numbers)

FIT papers 310, EVAL papers 290. k-means, k by silhouette (k = 2…8, smallest cluster ≥ 2 %).

- group I (L56-58, L60): candidates 2941, chosen k = 2, silhouette k2=0.192, k3=0.139, k4=0.140, k5=0.142, k6=0.151, k7=0.152, k8=0.157; group total TS-DLA_gold (EVAL target) PS +1.152 [+0.841, +1.469], P0 +0.290 [+0.133, +0.447]
- group II (L59, L61-63): candidates 2912, chosen k = 2, silhouette k2=0.406, k3=0.390, k4=0.400, k5=0.152, k6=0.160, k7=0.169, k8=0.178; group total TS-DLA_gold (EVAL target) PS +0.780 [+0.258, +1.325], P0 -0.296 [-0.705, +0.117]

### group I (L56-58, L60)

| cluster | name | n | per layer | centroid (TS_act, pres_act, TC_act, TS_gold, TS_id, TS_prior, TS_type, pres_gold) | PS gold [CI] | PS gold T−C [CI] | PS id [CI] | PS share of group gold [CI] | P0 gold [CI] | P0 id | reading | P0 vs PS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c0 | anti | 720 | L56:180.0, L57:172.0, L58:178.0, L60:190.0 | -0.1, +0.1, -0.0, -0.1, -0.1, -0.3, -2.2, +0.0 | +0.015 [-0.044, +0.077] | nan [nan, nan] | +0.039 [-0.012, +0.094] | +0.013 [-0.041, +0.066] | -0.023 [-0.070, +0.028] | -0.015 |  |  |
| c1 | name-type | 2221 | L56:528.0, L57:551.0, L58:572.0, L60:570.0 | -0.0, -0.0, -0.0, -0.0, -0.0, +0.1, +0.7, +0.0 | +0.134 [+0.064, +0.198] | nan [nan, nan] | +0.118 [+0.051, +0.181] | +0.116 [+0.060, +0.178] | +0.033 [-0.028, +0.096] | +0.032 | identity push CI > 0 but gold push not (described) | PS-specific |

### group II (L59, L61-63)

| cluster | name | n | per layer | centroid (TS_act, pres_act, TC_act, TS_gold, TS_id, TS_prior, TS_type, pres_gold) | PS gold [CI] | PS gold T−C [CI] | PS id [CI] | PS share of group gold [CI] | P0 gold [CI] | P0 id | reading | P0 vs PS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c0 | name-type | 2476 | L59:732.0, L61:691.0, L62:585.0, L63:468.0 | +0.0, -0.0, -0.0, +0.1, +0.0, +0.4, +0.5, +0.0 | +0.673 [+0.295, +1.059] | nan [nan, nan] | +0.122 [-0.018, +0.273] | +0.863 [+0.318, +2.814] | +0.053 [-0.289, +0.390] | -0.065 |  | PS-specific |
| c1 | anti | 436 | L59:17.0, L61:65.0, L62:131.0, L63:223.0 | -0.0, +0.3, +0.1, -1.0, -0.2, -3.1, -4.2, +0.2 | -0.664 [-1.146, -0.186] | nan [nan, nan] | -0.079 [-0.202, +0.048] | -0.851 [-3.640, -0.173] | -0.330 [-0.579, -0.075] | -0.236 |  |  |

Full-sample (selection-biased) cluster sums, control means and T−C bin counts: `b2_3c_clusters.csv`.

## Q4 — transplant of true-run block outputs into the false_0 run

| arm | pos | R gold [CI] (target) | R gold control [CI] | R gold T−C [CI] | R m [CI] (target) | R m control | mean true − false_0 (gold) |
|---|---|---|---|---|---|---|---|
| A | PS | +0.844 [+0.799, +0.888] | +0.892 [+0.794, +1.019] | -0.049 [-0.179, +0.059] | +0.898 [+0.857, +0.941] | +0.885 | +3.266 |
| B | PS | +0.573 [+0.510, +0.633] | +0.663 [+0.525, +0.799] | -0.089 [-0.238, +0.057] | +0.633 [+0.560, +0.707] | +0.688 | +3.266 |
| A+B | PS | +0.956 [+0.930, +0.981] | +0.997 [+0.932, +1.084] | -0.041 [-0.131, +0.028] | +0.985 [+0.961, +1.010] | +0.986 | +3.266 |
| all | PS | +0.997 [+0.991, +1.004] | +0.983 [+0.967, +0.998] | +0.014 [-0.003, +0.031] | +0.993 [+0.982, +1.003] | +0.988 | +3.266 |
| A_mlp | PS | +0.694 [+0.640, +0.749] | +0.787 [+0.677, +0.933] | -0.093 [-0.241, +0.035] | +0.716 [+0.665, +0.771] | +0.766 | +3.266 |
| B_mlp | PS | +0.559 [+0.493, +0.620] | +0.664 [+0.526, +0.807] | -0.106 [-0.259, +0.042] | +0.629 [+0.557, +0.702] | +0.686 | +3.266 |
| all@P0 | P0 | +0.999 [+0.982, +1.019] | +1.021 [+0.655, +1.355] | -0.021 [-0.377, +0.352] | +0.991 [+0.953, +1.032] | +1.012 | +0.763 |

### Q4 readings (rules §3)

- "either band sufficient (redundant)" [A: supported, CI-supported; B: supported, CI-supported]

## Checks (WARN only)

- {"n_a40": 600, "C1_true_dlogit_max": 0.375, "C1_true_both_share": 0.4766666666666667, "C1_false_0_dlogit_max": 0.0, "C1_false_0_both_share": 1.0, "C2_null_final_share": 1.0, "C2_null_push_share": 1.0, "C3_rte_share": 1.0, "C4_P0_unchanged_share": 1.0, "C5_share": 1.0, "C6_share": 1.0, "WARN": ["C1_true_both_share 0.477 < 0.95"], "group_eq_tight": true, "parity_shard": {"n_a40": 25, "C1_true_dlogit_max": 0.15625, "C1_true_both_share": 0.42, "C1_false_0_dlogit_max": 0.0, "C1_false_0_both_share": 1.0, "C2_null_final_share": 1.0, "C2_null_push_share": 1.0, "C3_rte_share": 1.0, "C4_P0_unchanged_share": 1.0, "C5_share": 1.0, "C6_share": 1.0, "WARN": ["C1_true_both_share 0.420 < 0.95"]}}
- per-shard in-run: [{"n_papers": 25, "skipped": 0, "C2_null_maxabs": 0.0, "C4_P0_unchanged_share": 1.0, "C6_share": 1.0, "C6_maxabs": 0.02107524871826172, "C5_q4clean_vs_f0_maxabs": 0.1875}, {"n_papers": 25, "skipped": 0, "C2_null_maxabs": 0.0, "C4_P0_unchanged_share": 1.0, "C6_share": 1.0, "C6_maxabs": 0.009450674057006836, "C5_q4clean_vs_f0_maxabs": 0.125}, {"n_papers": 25, "skipped": 0, "C2_null_maxabs": 0.0, "C4_P0_unchanged_share": 1.0, "C6_share": 1.0, "C6_maxabs": 0.013881206512451172, "C5_q4clean_vs_f0_maxabs": 0.125}, {"n_papers": 25, "skipped": 0, "C2_null_maxabs": 0.0, "C4_P0_unchanged_share": 1.0, "C6_share": 1.0, "C6_maxabs": 0.01571822166442871, "C5_q4clean_vs_f0_maxabs": 0.1875}, {"n_papers": 25, "skipped": 0, "C2_null_maxabs": 0.0, "C4_P0_unchanged_share": 1.0, "C6_share": 1.0, "C6_maxabs": 0.013727188110351562, "C5_q4clean_vs_f0_maxabs": 0.15625}, {"n_papers": 25, "skipped": 0, "C2_null_maxabs": 0.0, "C4_P0_unchanged_share": 1.0, "C6_share": 1.0, "C6_maxabs": 0.02422119304537773, "C5_q4clean_vs_f0_maxabs": 0.1875}, {"n_papers": 25, "skipped": 0, "C2_null_maxabs": 0.0, "C4_P0_unchanged_share": 1.0, "C6_share": 1.0, "C6_maxabs": 0.01925039291381836, "C5_q4clean_vs_f0_maxabs": 0.25}, {"n_papers": 25, "skipped": 0, "C2_null_maxabs": 0.0, "C4_P0_unchanged_share": 1.0, "C6_share": 1.0, "C6_maxabs": 0.012735366821289062, "C5_q4clean_vs_f0_maxabs": 0.125}, {"n_papers": 25, "skipped": 0, "C2_null_maxabs": 0.0, "C4_P0_unchanged_share": 1.0, "C6_share": 1.0, "C6_maxabs": 0.029975891113281

Figures: `b2_3b_path.png`, `b2_q4_transplant.png`, `b2_3c_clusters.png`

## Limits

- Path patching swaps in false_0 values (different earlier context) at one position; sender → receiver routes via other positions (attention) are not tested. 3c clusters depend on the candidate rule, features and k; names are labels. Q4 copies outputs at one position, attention context stays false. Teacher-forced chain prompt; one false title; exploratory, not a locked test.

## Helper notes (post hoc, written after seeing the data; not part of the pre-written readings)

- **3c reading-logic error (corrected here, the table above is left unchanged).** The pre-written T − C test (within-bin, ≥ 20 papers / group / bin) cannot be evaluated in the EVAL half: no citation bin has 20 papers per group (targets are about 12–19 per bin). Every T − C came out NaN, and the code then fell through to the wrong labels. Group I c1 has PS gold CI > 0, yet it got the label "identity push CI > 0 but gold push not". Group II c0 also has PS gold CI > 0 and got no label. Correct reading under the rules: both clusters carry a title-specific gold push (CI > 0), and T − C is **not evaluable as pre-written**. Post-hoc supplement in `b2_3c_posthoc.md` (`13_stage13/late_b2_posthoc.py`; same clusters rebuilt, sizes match). T − C is positive as a point estimate in both clusters and its CI includes 0 in both variants (EVAL half min_n 10; full sample min_n 20). So both are "identity-like (T − C not CI-supported)", post hoc. Group II c0 identity push T − C (full sample) +0.218 [+0.021, +0.417] is the only CI-supported T − C, and it is post hoc.
- **3c clusters are weak.** k = 2 in both groups (silhouette 0.19 in group I, 0.41 in group II). The split is driven mainly by TS_type: a large "name-type" cluster and a small "anti" cluster that is negative on type, prior and gold. The candidate neurons (≈ 2,900 of 102,400 per group) carry only part of the group's title-specific gold push. In group I, c1 + c0 ≈ +0.15 of the group total +1.15. In group II, c0 (+0.67) and c1 (−0.66) almost cancel against a total of +0.78. The title-specific push is therefore spread over many neurons, and these clusters are not clean functional groups. No identity/topic/prior-lift split came out of the data.
- **3b in plain words.** At PS, sending band A's title-specific write (attn + mlp L52–56) only into a receiver MLP's input accounts for 60–97 % of that receiver's title-specific gold push, for every receiver L56–61 (CI > 0 everywhere). Into all six inputs at once (J) it accounts for 107 % [100, 116 %]. This J path alone costs +2.53 final gold logit, about the same as the all-paths band-A effect (+2.59) and the whole-run true − false_0 difference (≈ 3.27). Band A's MLPs carry most of it (J share 0.97). Attention carries less (0.26). The single layers L54 and L55 are the largest per-layer senders. At P0 only the joint path is CI-supported (push +0.50; final gold +0.39), and single receivers mostly show none. Receiver-level non-additivity is mild at PS (Σ single receivers +3.50 vs joint +2.53). Per-layer senders add up (Σ +2.82 vs A_all +2.53 into J). T − C of the path effect is mostly ≈ 0, with CI > 0 only for R57 and R60 via A_mlp.
- **Q4 in plain words.** Copying the true run's L50–63 outputs at PS alone restores the false_0 run fully (R = 1.00; m 0.99). So the title-specific difference in the residual before L50 at PS has ≈ no direct effect on the output. It acts only through what L50–63 write at PS. Band A alone restores 0.84, band B alone 0.57, A + B 0.96. Band A sufficing fits 3b: copying A also lets B recompute on A's true write. The B arm reaches 0.57 even though B's inputs stay false (B copies its own true outputs). Target ≈ control in every arm (T − C CI includes 0), so the transplant is title-generic, not recognition-specific. The all@P0 arm (descriptive) restores 1.00 at P0.
- **C1 WARN:** the clean true row in batched forwards matches a40 in gold logit within 0.375, but the rank matches on only 0.48 of rows (batch numerics, as in batch 1). The false_0 single forward matches a40 exactly. All construction checks are 1.0: null path row, receiver-TE rows, P0 causality, transplant clean row, neuron-sum.
