# Late layers L50–L63, batch 1 (Q1, Q2, 3a) — EXPLORATORY

Run 2026-12-03T03:27:19; rules sha256 75ef7b3fed0aeffb… (verified); script sha256 0a979e8f90d4b06b…; papers 600 (target 300, control 300); author-team bootstrap 2000 (seed 47), 95 % percentile CI.

## Q1 — total / direct / indirect effect (gold logit; target; L50–63, one block patched to its false_0 value at q)

### P0

| layer | comp | TE [CI] | DE [CI] | IE [CI] | norm part (DEren−DE) | TE T−C (within bins) [CI] | label | m TE [CI] |
|---|---|---|---|---|---|---|---|---|
| 50 | attn | +0.082 [+0.047, +0.117] | +0.004 [-0.000, +0.008] | +0.079 [+0.044, +0.113] | -0.003 | +0.007 [-0.050, +0.067] |  | -0.005 [-0.018, +0.008] |
| 50 | mlp | +0.040 [-0.011, +0.087] | -0.007 [-0.015, +0.000] | +0.047 [-0.005, +0.095] | -0.000 | -0.056 [-0.128, +0.019] |  | -0.021 [-0.036, -0.005] |
| 51 | attn | +0.047 [+0.022, +0.073] | +0.001 [-0.003, +0.005] | +0.046 [+0.021, +0.073] | -0.003 | -0.017 [-0.054, +0.021] |  | +0.002 [-0.008, +0.012] |
| 51 | mlp | +0.150 [+0.102, +0.198] | +0.007 [-0.001, +0.014] | +0.143 [+0.096, +0.191] | +0.000 | +0.084 [+0.010, +0.161] | relay (T−C>0) (gold-logit only) | -0.011 [-0.027, +0.007] |
| 52 | attn | +0.072 [+0.021, +0.124] | -0.005 [-0.012, +0.001] | +0.077 [+0.026, +0.130] | -0.006 | +0.015 [-0.044, +0.074] |  | -0.016 [-0.033, +0.000] |
| 52 | mlp | +0.114 [+0.056, +0.172] | +0.012 [+0.001, +0.023] | +0.102 [+0.047, +0.160] | -0.007 | +0.036 [-0.040, +0.117] | relay (gold-logit only) | -0.019 [-0.037, -0.001] |
| 53 | attn | +0.101 [+0.066, +0.137] | +0.006 [+0.001, +0.011] | +0.095 [+0.060, +0.131] | -0.004 | +0.023 [-0.038, +0.085] | relay (gold-logit only) | -0.011 [-0.025, +0.003] |
| 53 | mlp | +0.175 [+0.113, +0.239] | +0.007 [-0.006, +0.021] | +0.168 [+0.106, +0.230] | -0.007 | +0.019 [-0.067, +0.104] | relay (gold-logit only) | -0.008 [-0.026, +0.010] |
| 54 | attn | +0.140 [+0.070, +0.210] | -0.006 [-0.015, +0.004] | +0.145 [+0.074, +0.218] | -0.011 | +0.061 [-0.028, +0.147] | relay (gold-logit only) | -0.025 [-0.047, -0.005] |
| 54 | mlp | +0.286 [+0.186, +0.389] | +0.030 [+0.000, +0.059] | +0.256 [+0.155, +0.359] | -0.010 | +0.045 [-0.097, +0.193] | relay (gold-logit only) | -0.030 [-0.059, -0.001] |
| 55 | attn | +0.067 [+0.037, +0.098] | -0.006 [-0.012, +0.000] | +0.073 [+0.043, +0.103] | -0.006 | -0.012 [-0.060, +0.037] |  | -0.009 [-0.020, +0.003] |
| 55 | mlp | +0.233 [+0.129, +0.338] | +0.005 [-0.031, +0.042] | +0.228 [+0.126, +0.340] | -0.007 | +0.021 [-0.120, +0.159] | relay (gold-logit only) | -0.002 [-0.032, +0.027] |
| 56 | attn | +0.095 [+0.054, +0.137] | +0.020 [+0.010, +0.030] | +0.076 [+0.037, +0.115] | -0.005 | +0.019 [-0.053, +0.095] |  | -0.004 [-0.018, +0.010] |
| 56 | mlp | +0.101 [+0.004, +0.199] | +0.061 [+0.017, +0.103] | +0.040 [-0.061, +0.148] | +0.009 | +0.020 [-0.121, +0.158] | mixed (gold-logit only) | -0.023 [-0.053, +0.005] |
| 57 | attn | +0.000 [-0.011, +0.011] | +0.001 [-0.002, +0.004] | -0.001 [-0.011, +0.010] | +0.000 | -0.001 [-0.013, +0.011] |  | -0.001 [-0.008, +0.006] |
| 57 | mlp | +0.183 [+0.082, +0.287] | +0.031 [-0.017, +0.082] | +0.152 [+0.053, +0.255] | +0.009 | +0.134 [-0.011, +0.286] | relay (gold-logit only) | -0.018 [-0.050, +0.016] |
| 58 | attn | +0.001 [-0.014, +0.016] | +0.006 [-0.001, +0.014] | -0.005 [-0.021, +0.010] | +0.007 | -0.006 [-0.029, +0.017] |  | -0.002 [-0.011, +0.006] |
| 58 | mlp | +0.130 [+0.028, +0.239] | +0.055 [-0.008, +0.119] | +0.075 [-0.037, +0.188] | +0.035 | +0.122 [-0.028, +0.277] | mixed | +0.002 [-0.029, +0.037] |
| 59 | attn | +0.004 [-0.006, +0.014] | -0.002 [-0.007, +0.002] | +0.006 [-0.005, +0.016] | +0.003 | -0.000 [-0.018, +0.016] |  | -0.002 [-0.008, +0.004] |
| 59 | mlp | +0.140 [+0.052, +0.232] | +0.070 [-0.001, +0.144] | +0.070 [-0.023, +0.160] | +0.051 | -0.042 [-0.186, +0.097] | mixed | +0.005 [-0.026, +0.037] |
| 60 | attn | +0.035 [+0.007, +0.065] | -0.008 [-0.018, +0.002] | +0.043 [+0.012, +0.075] | +0.006 | +0.040 [-0.010, +0.093] |  | +0.007 [-0.002, +0.015] |
| 60 | mlp | +0.054 [-0.056, +0.160] | +0.068 [-0.031, +0.154] | -0.015 [-0.127, +0.108] | +0.042 | +0.113 [-0.060, +0.298] |  | -0.004 [-0.040, +0.030] |
| 61 | attn | +0.022 [-0.010, +0.059] | +0.001 [-0.006, +0.008] | +0.021 [-0.014, +0.059] | +0.002 | +0.022 [-0.033, +0.079] |  | -0.002 [-0.010, +0.006] |
| 61 | mlp | +0.080 [-0.039, +0.201] | +0.031 [-0.064, +0.123] | +0.048 [-0.087, +0.179] | +0.043 | +0.044 [-0.158, +0.235] |  | -0.003 [-0.028, +0.024] |
| 62 | attn | +0.009 [-0.023, +0.042] | -0.024 [-0.048, -0.001] | +0.033 [-0.003, +0.071] | -0.003 | +0.042 [+0.007, +0.080] |  | +0.005 [-0.005, +0.015] |
| 62 | mlp | +0.114 [-0.051, +0.282] | -0.195 [-0.320, -0.062] | +0.309 [+0.140, +0.476] | +0.105 | +0.128 [-0.133, +0.389] |  | -0.005 [-0.032, +0.022] |
| 63 | attn | +0.048 [+0.011, +0.084] | -0.014 [-0.044, +0.015] | +0.062 [+0.023, +0.102] | -0.006 | +0.041 [-0.005, +0.089] |  | +0.001 [-0.011, +0.013] |
| 63 | mlp | +0.233 [-0.003, +0.473] | -0.041 [-0.235, +0.156] | +0.274 [+0.069, +0.476] | +0.273 | +0.347 [+0.002, +0.692] |  | +0.050 [+0.025, +0.075] |

- Layers (attn+mlp summed) carrying TE at P0: L50 +0.122 (relay), L51 +0.197 (relay), L52 +0.186 (relay), L53 +0.276 (relay), L54 +0.426 (relay), L55 +0.300 (relay), L56 +0.197 (mixed), L57 +0.183 (relay), L58 +0.131 (mixed), L59 +0.144 (mixed), L63 +0.281 (relay)
- gold_logit: Σ single-block TE +2.756 [+1.748, +3.773]; joint patch of all 28 blocks +0.763 [+0.496, +1.012]; Σ DE +0.109; whole-run true − false_0 +0.782 [+0.511, +1.034]
- m: Σ single-block TE -0.147 [-0.403, +0.124]; joint patch of all 28 blocks +0.192 [+0.127, +0.256]; Σ DE +0.679; whole-run true − false_0 +0.214 [+0.148, +0.281]

### PS

| layer | comp | TE [CI] | DE [CI] | IE [CI] | norm part (DEren−DE) | TE T−C (within bins) [CI] | label | m TE [CI] |
|---|---|---|---|---|---|---|---|---|
| 50 | attn | +0.105 [+0.062, +0.152] | +0.007 [+0.000, +0.013] | +0.098 [+0.055, +0.145] | -0.004 | +0.072 [+0.001, +0.145] | relay (T−C>0) | +0.016 [+0.003, +0.030] |
| 50 | mlp | +0.130 [+0.050, +0.214] | -0.001 [-0.013, +0.011] | +0.132 [+0.051, +0.214] | -0.002 | -0.033 [-0.152, +0.096] | relay | +0.017 [-0.001, +0.036] |
| 51 | attn | +0.068 [+0.033, +0.104] | +0.004 [-0.002, +0.011] | +0.063 [+0.028, +0.098] | -0.004 | +0.039 [-0.010, +0.084] |  | +0.015 [+0.004, +0.027] |
| 51 | mlp | +0.182 [+0.115, +0.261] | +0.017 [+0.003, +0.030] | +0.166 [+0.099, +0.240] | -0.005 | +0.075 [-0.037, +0.188] | relay | +0.023 [+0.004, +0.044] |
| 52 | attn | +0.221 [+0.144, +0.300] | +0.001 [-0.009, +0.011] | +0.220 [+0.145, +0.297] | -0.008 | +0.028 [-0.070, +0.127] | relay | +0.050 [+0.028, +0.076] |
| 52 | mlp | +0.329 [+0.210, +0.444] | +0.026 [+0.004, +0.047] | +0.303 [+0.182, +0.417] | -0.013 | +0.099 [-0.061, +0.262] | relay | +0.071 [+0.043, +0.101] |
| 53 | attn | +0.082 [+0.043, +0.122] | +0.009 [+0.002, +0.015] | +0.074 [+0.035, +0.113] | -0.006 | +0.023 [-0.034, +0.085] |  | +0.014 [+0.000, +0.029] |
| 53 | mlp | +0.319 [+0.221, +0.425] | +0.016 [-0.006, +0.039] | +0.304 [+0.207, +0.406] | -0.014 | +0.096 [-0.057, +0.259] | relay | +0.071 [+0.045, +0.098] |
| 54 | attn | +0.268 [+0.174, +0.364] | +0.011 [-0.003, +0.027] | +0.257 [+0.165, +0.353] | -0.018 | +0.020 [-0.112, +0.148] | relay | +0.072 [+0.044, +0.100] |
| 54 | mlp | +0.800 [+0.613, +0.986] | +0.098 [+0.047, +0.149] | +0.703 [+0.516, +0.884] | -0.019 | +0.140 [-0.097, +0.371] | relay | +0.200 [+0.150, +0.249] |
| 55 | attn | +0.162 [+0.105, +0.223] | +0.010 [-0.002, +0.022] | +0.152 [+0.098, +0.211] | -0.012 | +0.074 [-0.017, +0.166] | relay | +0.050 [+0.032, +0.068] |
| 55 | mlp | +0.888 [+0.671, +1.116] | +0.131 [+0.067, +0.195] | +0.757 [+0.558, +0.972] | -0.006 | +0.338 [+0.007, +0.680] | relay (T−C>0) | +0.232 [+0.178, +0.290] |
| 56 | attn | +0.034 [+0.016, +0.052] | +0.011 [+0.006, +0.017] | +0.023 [+0.006, +0.040] | -0.002 | +0.032 [+0.003, +0.063] |  | +0.008 [+0.001, +0.016] |
| 56 | mlp | +0.961 [+0.742, +1.194] | +0.228 [+0.153, +0.303] | +0.733 [+0.535, +0.963] | +0.029 | +0.301 [+0.024, +0.607] | relay (T−C>0) | +0.242 [+0.189, +0.301] |
| 57 | attn | +0.005 [-0.004, +0.014] | +0.000 [-0.002, +0.002] | +0.005 [-0.004, +0.014] | +0.000 | +0.011 [-0.004, +0.030] |  | +0.001 [-0.003, +0.006] |
| 57 | mlp | +0.784 [+0.583, +0.993] | +0.198 [+0.118, +0.280] | +0.587 [+0.416, +0.769] | +0.048 | +0.149 [-0.131, +0.450] | relay | +0.196 [+0.147, +0.247] |
| 58 | attn | +0.044 [+0.024, +0.065] | -0.000 [-0.010, +0.010] | +0.044 [+0.025, +0.065] | +0.009 | +0.006 [-0.023, +0.036] |  | +0.007 [-0.001, +0.017] |
| 58 | mlp | +0.692 [+0.488, +0.897] | +0.228 [+0.134, +0.329] | +0.464 [+0.292, +0.652] | +0.081 | +0.016 [-0.246, +0.269] | relay | +0.153 [+0.101, +0.209] |
| 59 | attn | +0.019 [+0.007, +0.031] | -0.001 [-0.005, +0.004] | +0.020 [+0.009, +0.031] | +0.004 | -0.006 [-0.025, +0.012] |  | +0.003 [-0.001, +0.008] |
| 59 | mlp | +0.742 [+0.569, +0.933] | +0.273 [+0.159, +0.398] | +0.468 [+0.305, +0.635] | +0.115 | +0.214 [-0.081, +0.504] | mixed | +0.155 [+0.114, +0.201] |
| 60 | attn | +0.020 [-0.003, +0.042] | -0.010 [-0.022, +0.001] | +0.030 [+0.007, +0.053] | +0.014 | -0.012 [-0.045, +0.021] |  | +0.000 [-0.006, +0.006] |
| 60 | mlp | +0.948 [+0.757, +1.160] | +0.505 [+0.373, +0.637] | +0.443 [+0.291, +0.606] | +0.146 | +0.366 [+0.072, +0.693] | mixed (T−C>0) | +0.195 [+0.152, +0.240] |
| 61 | attn | +0.030 [+0.001, +0.059] | +0.005 [-0.004, +0.014] | +0.025 [-0.004, +0.053] | +0.000 | +0.013 [-0.036, +0.062] |  | +0.008 [+0.002, +0.015] |
| 61 | mlp | +0.970 [+0.716, +1.230] | +0.428 [+0.266, +0.589] | +0.542 [+0.363, +0.741] | +0.220 | +0.353 [+0.011, +0.701] | mixed (T−C>0) | +0.170 [+0.112, +0.228] |
| 62 | attn | +0.086 [+0.030, +0.146] | +0.057 [+0.011, +0.108] | +0.030 [-0.025, +0.084] | -0.000 | +0.037 [-0.038, +0.111] |  | +0.006 [-0.005, +0.018] |
| 62 | mlp | +0.722 [+0.494, +0.954] | +0.149 [-0.039, +0.350] | +0.573 [+0.367, +0.766] | +0.259 | +0.206 [-0.140, +0.587] | relay | +0.110 [+0.069, +0.152] |
| 63 | attn | +0.053 [-0.016, +0.117] | +0.038 [-0.009, +0.088] | +0.015 [-0.054, +0.078] | +0.014 | +0.017 [-0.077, +0.115] |  | +0.011 [-0.002, +0.024] |
| 63 | mlp | +0.639 [+0.371, +0.901] | +0.238 [+0.054, +0.425] | +0.401 [+0.122, +0.680] | +0.400 | +0.346 [-0.090, +0.799] | mixed | +0.070 [+0.042, +0.100] |

- Layers (attn+mlp summed) carrying TE at PS: L50 +0.235 (relay), L51 +0.250 (relay), L52 +0.550 (relay), L53 +0.402 (relay), L54 +1.069 (relay), L55 +1.050 (relay), L56 +0.996 (relay), L57 +0.789 (relay), L58 +0.736 (relay), L59 +0.761 (relay), L60 +0.968 (mixed), L61 +1.001 (mixed), L62 +0.809 (relay), L63 +0.692 (mixed)
- gold_logit: Σ single-block TE +10.306 [+8.546, +12.138]; joint patch of all 28 blocks +3.257 [+2.793, +3.736]; Σ DE +2.676; whole-run true − false_0 +3.279 [+2.809, +3.762]
- m: Σ single-block TE +2.168 [+1.732, +2.630]; joint patch of all 28 blocks +0.695 [+0.588, +0.817]; Σ DE +1.093; whole-run true − false_0 +0.703 [+0.595, +0.825]

## Q2 — layer × job matrix (z units; positive = the title-specific write helps that job; target)

Token sets / jobs: see rules §1, §4. SD used for z (target, unpatched true row): {"P0": {"gold_logit": 2.4967, "m": 0.7935, "type_mass": 0.0772, "id_margin": 1.9259, "m_id": 0.7018, "top_wrong": 1.9629, "prior20": 1.4162, "entropy": 0.8176, "rms": 0.0056}, "PS": {"gold_logit": 4.7946, "m": 1.0554, "type_mass": 0.1438, "id_margin": 4.4155, "m_id": 0.9844, "top_wrong": 2.4677, "prior20": 1.708, "entropy": 1.5425, "rms": 0.0093}}

### P0

| layer | comp | type | identity | suppression | confidence | main job | (sec.) m_id | own-top-wrong | Δrms |
|---|---|---|---|---|---|---|---|---|---|
| 50 | attn | -0.001 | -0.033* | -0.034* | +0.090* | confidence | -0.004 | -0.095 | +0.000 |
| 50 | mlp | -0.020 | -0.027* | -0.022 | +0.040* | shared (no main job) | -0.026 | -0.076 | +0.000 |
| 50 | attn+mlp | -0.022 | -0.059* | -0.056* | +0.130* | shared (no main job) | -0.030 | -0.170 | +0.000 |
| 51 | attn | -0.002 | -0.018* | -0.026* | +0.037* | shared (no main job) | +0.002 | -0.051 | +0.000 |
| 51 | mlp | +0.021 | -0.022 | -0.078* | +0.086* | shared (no main job) | -0.011 | -0.129 | +0.000 |
| 51 | attn+mlp | +0.018 | -0.040* | -0.104* | +0.123* | shared (no main job) | -0.009 | -0.179 | +0.001 |
| 52 | attn | -0.007 | -0.045* | -0.043* | +0.106* | confidence | -0.016 | -0.129 | +0.000 |
| 52 | mlp | -0.012 | -0.036* | -0.066* | +0.122* | confidence | -0.018 | -0.152 | +0.000 |
| 52 | attn+mlp | -0.019 | -0.081* | -0.108* | +0.228* | confidence | -0.033 | -0.282 | +0.001 |
| 53 | attn | -0.023* | -0.019* | -0.040* | +0.071* | shared (no main job) | -0.009 | -0.101 | +0.000 |
| 53 | mlp | -0.011 | -0.040* | -0.086* | +0.134* | shared (no main job) | -0.001 | -0.198 | +0.001 |
| 53 | attn+mlp | -0.034 | -0.059* | -0.126* | +0.205* | shared (no main job) | -0.010 | -0.299 | +0.001 |
| 54 | attn | -0.021 | -0.057* | -0.092* | +0.145* | shared (no main job) | -0.024 | -0.242 | +0.000 |
| 54 | mlp | -0.011 | -0.050* | -0.140* | +0.207* | confidence | -0.028 | -0.415 | +0.001 |
| 54 | attn+mlp | -0.032 | -0.106* | -0.232* | +0.352* | shared (no main job) | -0.052 | -0.657 | +0.001 |
| 55 | attn | -0.001 | -0.022* | -0.043* | +0.074* | confidence | -0.007 | -0.084 | +0.000 |
| 55 | mlp | -0.026 | -0.017 | -0.112* | +0.144* | shared (no main job) | +0.001 | -0.375 | +0.000 |
| 55 | attn+mlp | -0.027 | -0.039 | -0.155* | +0.218* | shared (no main job) | -0.006 | -0.458 | +0.001 |
| 56 | attn | -0.014 | -0.015 | -0.031* | +0.084* | confidence | -0.003 | -0.083 | +0.000 |
| 56 | mlp | -0.049 | -0.028 | -0.029 | +0.134* | confidence | -0.022 | -0.340 | +0.000 |
| 56 | attn+mlp | -0.063 | -0.043 | -0.060 | +0.218* | confidence | -0.026 | -0.423 | +0.000 |
| 57 | attn | +0.004 | -0.006 | -0.001 | +0.004 | none | -0.004 | -0.006 | -0.000 |
| 57 | mlp | -0.052 | +0.000 | -0.064* | +0.116* | shared (no main job) | -0.017 | -0.343 | +0.000 |
| 57 | attn+mlp | -0.049 | -0.005 | -0.065* | +0.121* | confidence | -0.021 | -0.349 | +0.000 |
| 58 | attn | +0.007 | +0.005 | +0.003 | -0.003 | none | -0.001 | +0.000 | -0.000 |
| 58 | mlp | -0.009 | +0.000 | -0.009 | +0.101* | confidence | +0.011 | -0.285 | -0.000 |
| 58 | attn+mlp | -0.002 | +0.005 | -0.006 | +0.099* | confidence | +0.009 | -0.285 | -0.000 |
| 59 | attn | -0.002 | -0.002 | -0.004 | -0.001 | none | -0.002 | -0.003 | +0.000 |
| 59 | mlp | -0.056 | +0.037 | -0.040 | +0.062* | shared (no main job) | +0.013 | -0.307 | +0.000 |
| 59 | attn+mlp | -0.058 | +0.035 | -0.043 | +0.061* | shared (no main job) | +0.011 | -0.310 | +0.000 |
| 60 | attn | +0.002 | +0.007 | -0.015 | +0.003 | none | +0.009 | -0.021 | +0.000 |
| 60 | mlp | -0.032 | +0.022 | -0.001 | +0.031 | none | -0.000 | -0.235 | +0.000 |
| 60 | attn+mlp | -0.031 | +0.029 | -0.016 | +0.035 | none | +0.009 | -0.256 | +0.000 |
| 61 | attn | +0.003 | -0.006 | -0.009 | +0.023* | confidence | -0.001 | -0.020 | +0.000 |
| 61 | mlp | -0.029 | -0.016 | -0.025 | +0.085* | confidence | +0.002 | -0.239 | +0.001 |
| 61 | attn+mlp | -0.026 | -0.022 | -0.034 | +0.108* | confidence | +0.000 | -0.260 | +0.001 |
| 62 | attn | -0.016 | +0.023* | -0.003 | -0.024* | shared (no main job) | +0.006 | +0.006 | -0.000 |
| 62 | mlp | -0.093* | +0.024 | -0.050 | +0.010 | type | -0.005 | -0.140 | +0.000 |
| 62 | attn+mlp | -0.109* | +0.048* | -0.053 | -0.014 | shared (no main job) | +0.000 | -0.134 | +0.000 |
| 63 | attn | -0.031* | -0.005 | -0.035* | +0.012 | shared (no main job) | +0.002 | -0.042 | +0.000 |
| 63 | mlp | -0.118 | +0.156* | -0.184* | -0.151* | shared (no main job) | +0.063 | -0.099 | +0.001 |
| 63 | attn+mlp | -0.149* | +0.151* | -0.219* | -0.139* | shared (no main job) | +0.065 | -0.141 | +0.001 |
| L50-63 | attn | -0.103 | -0.191* | -0.372* | +0.622* | shared (no main job) | -0.051 | -0.869 | +0.002 |
| L50-63 | mlp | -0.499 | +0.007 | -0.905* | +1.122* | shared (no main job) | -0.040 | -3.334 | +0.005 |
| L50-63 | attn+mlp | -0.602 | -0.185 | -1.277* | +1.744* | shared (no main job) | -0.091 | -4.202 | +0.007 |

### PS

| layer | comp | type | identity | suppression | confidence | main job | (sec.) m_id | own-top-wrong | Δrms |
|---|---|---|---|---|---|---|---|---|---|
| 50 | attn | -0.005 | +0.002 | -0.011 | +0.052* | confidence | +0.017 | -0.068 | +0.000 |
| 50 | mlp | -0.002 | +0.008 | -0.002 | +0.054* | confidence | +0.020 | -0.103 | +0.000 |
| 50 | attn+mlp | -0.007 | +0.010 | -0.013 | +0.106* | confidence | +0.037 | -0.171 | +0.000 |
| 51 | attn | +0.002 | +0.007 | -0.011 | +0.022* | confidence | +0.016 | -0.038 | +0.000 |
| 51 | mlp | -0.004 | +0.017 | +0.001 | +0.046* | confidence | +0.023 | -0.109 | +0.000 |
| 51 | attn+mlp | -0.003 | +0.024* | -0.010 | +0.068* | confidence | +0.039 | -0.147 | +0.000 |
| 52 | attn | +0.023 | +0.031* | -0.012 | +0.082* | confidence | +0.051 | -0.119 | -0.000 |
| 52 | mlp | +0.003 | +0.051* | -0.003 | +0.092* | confidence | +0.075 | -0.194 | -0.000 |
| 52 | attn+mlp | +0.026 | +0.082* | -0.016 | +0.174* | confidence | +0.125 | -0.313 | -0.000 |
| 53 | attn | -0.015 | +0.011* | +0.010 | +0.024* | shared (no main job) | +0.015 | -0.039 | -0.000 |
| 53 | mlp | +0.000 | +0.066* | +0.023 | +0.081* | shared (no main job) | +0.073 | -0.173 | -0.000 |
| 53 | attn+mlp | -0.014 | +0.077* | +0.034 | +0.105* | shared (no main job) | +0.088 | -0.212 | -0.000 |
| 54 | attn | -0.007 | +0.047* | +0.025 | +0.089* | confidence | +0.077 | -0.170 | -0.000 |
| 54 | mlp | -0.031 | +0.155* | +0.049* | +0.167* | shared (no main job) | +0.201 | -0.450 | -0.001 |
| 54 | attn+mlp | -0.039 | +0.202* | +0.074* | +0.256* | shared (no main job) | +0.278 | -0.621 | -0.001 |
| 55 | attn | -0.010 | +0.043* | +0.029* | +0.043* | shared (no main job) | +0.050 | -0.051 | -0.000 |
| 55 | mlp | -0.061* | +0.212* | +0.075* | +0.146* | shared (no main job) | +0.229 | -0.429 | -0.001 |
| 55 | attn+mlp | -0.071* | +0.254* | +0.104* | +0.189* | shared (no main job) | +0.279 | -0.480 | -0.001 |
| 56 | attn | +0.001 | +0.004 | -0.000 | +0.010* | confidence | +0.009 | -0.013 | -0.000 |
| 56 | mlp | -0.037 | +0.224* | +0.043 | +0.132* | identity | +0.231 | -0.440 | -0.000 |
| 56 | attn+mlp | -0.036 | +0.229* | +0.043 | +0.142* | identity | +0.240 | -0.453 | -0.001 |
| 57 | attn | -0.004* | +0.002 | +0.001 | -0.001 | shared (no main job) | +0.001 | -0.001 | -0.000 |
| 57 | mlp | -0.029 | +0.193* | +0.014 | +0.106* | identity | +0.190 | -0.410 | -0.000 |
| 57 | attn+mlp | -0.033 | +0.195* | +0.016 | +0.104* | identity | +0.191 | -0.410 | -0.000 |
| 58 | attn | +0.003 | +0.009* | -0.013* | +0.003 | shared (no main job) | +0.007 | -0.015 | +0.000 |
| 58 | mlp | -0.018 | +0.155* | -0.023 | +0.088* | identity | +0.153 | -0.432 | -0.000 |
| 58 | attn+mlp | -0.016 | +0.163* | -0.036 | +0.091* | identity | +0.161 | -0.447 | -0.000 |
| 59 | attn | +0.001 | +0.003 | -0.005* | +0.000 | suppression | +0.002 | -0.007 | +0.000 |
| 59 | mlp | +0.024 | +0.140* | -0.072* | +0.090* | shared (no main job) | +0.153 | -0.445 | +0.000 |
| 59 | attn+mlp | +0.025 | +0.143* | -0.077* | +0.091* | shared (no main job) | +0.155 | -0.452 | +0.000 |
| 60 | attn | +0.002 | +0.004 | -0.008* | -0.014* | shared (no main job) | +0.001 | -0.011 | +0.000 |
| 60 | mlp | -0.013 | +0.226* | -0.026 | +0.040 | identity | +0.187 | -0.439 | +0.000 |
| 60 | attn+mlp | -0.010 | +0.230* | -0.034 | +0.026 | identity | +0.187 | -0.449 | +0.000 |
| 61 | attn | +0.004 | +0.005 | -0.001 | +0.014* | confidence | +0.010 | -0.014 | +0.000 |
| 61 | mlp | +0.105* | +0.143* | -0.147* | +0.177* | shared (no main job) | +0.158 | -0.493 | +0.001 |
| 61 | attn+mlp | +0.109* | +0.148* | -0.148* | +0.191* | shared (no main job) | +0.168 | -0.506 | +0.001 |
| 62 | attn | -0.018* | +0.024* | -0.015 | -0.022* | shared (no main job) | +0.008 | -0.016 | +0.000 |
| 62 | mlp | -0.006 | +0.118* | -0.163* | +0.071* | shared (no main job) | +0.106 | -0.361 | +0.001 |
| 62 | attn+mlp | -0.024 | +0.142* | -0.177* | +0.049 | shared (no main job) | +0.113 | -0.377 | +0.001 |
| 63 | attn | -0.031* | +0.015* | +0.007 | +0.012 | shared (no main job) | +0.012 | -0.026 | +0.000 |
| 63 | mlp | +0.000 | +0.132* | -0.262* | -0.019 | suppression | +0.068 | -0.225 | +0.001 |
| 63 | attn+mlp | -0.031 | +0.147* | -0.255* | -0.007 | suppression | +0.080 | -0.251 | +0.002 |
| L50-63 | attn | -0.056 | +0.206* | -0.005 | +0.314* | confidence | +0.276 | -0.589 | -0.001 |
| L50-63 | mlp | -0.068 | +1.842* | -0.491* | +1.269* | identity | +1.868 | -4.703 | +0.002 |
| L50-63 | attn+mlp | -0.124 | +2.048* | -0.496 | +1.583* | shared (no main job) | +2.143 | -5.291 | +0.001 |

Secondary columns (identity m_id in z, own-top-wrong in z, Δrms raw), control and T−C for every job: `q2_jobs.csv`.

### P0 vs PS readings (rules §4, applied literally to the summed L50–63 attn+mlp row)

- "P0 does type / confidence but not identity"

## 3a — key alignment of L57–61 writer neurons with the mid-band title-specific writes

- Primary (band-A key, gate rows, all 599 papers): mean |cos| same paper 0.0197, random paper 0.0122, random neurons 0.0117; same − random paper +0.007 [+0.007, +0.008], same − random neurons +0.008 [+0.008, +0.008] → **reads the paper-specific key**. SD of cos over all neurons (gate, band-A key): 0.0150 (1/√5120 = 0.0140).

| key | weight | group | same paper | − random paper [CI] | − random neurons [CI] | reading |
|---|---|---|---|---|---|---|
| L52 | gate | all | 0.0162 | +0.004 [+0.003, +0.004] | +0.004 [+0.004, +0.004] | reads the paper-specific key |
| L52 | gate | target | 0.0164 | +0.004 [+0.004, +0.004] | +0.004 [+0.004, +0.004] | reads the paper-specific key |
| L52 | gate | control | 0.0159 | +0.003 [+0.003, +0.004] | +0.004 [+0.003, +0.004] | reads the paper-specific key |
| L53 | gate | all | 0.0156 | +0.003 [+0.003, +0.003] | +0.004 [+0.003, +0.004] | reads the paper-specific key |
| L53 | gate | target | 0.0157 | +0.003 [+0.003, +0.004] | +0.004 [+0.003, +0.004] | reads the paper-specific key |
| L53 | gate | control | 0.0155 | +0.003 [+0.003, +0.003] | +0.004 [+0.003, +0.004] | reads the paper-specific key |
| L54 | gate | all | 0.0163 | +0.004 [+0.004, +0.004] | +0.004 [+0.004, +0.005] | reads the paper-specific key |
| L54 | gate | target | 0.0165 | +0.004 [+0.004, +0.005] | +0.005 [+0.004, +0.005] | reads the paper-specific key |
| L54 | gate | control | 0.0160 | +0.004 [+0.004, +0.004] | +0.004 [+0.004, +0.005] | reads the paper-specific key |
| L55 | gate | all | 0.0147 | +0.003 [+0.003, +0.003] | +0.003 [+0.003, +0.004] | reads the paper-specific key |
| L55 | gate | target | 0.0149 | +0.003 [+0.003, +0.004] | +0.004 [+0.003, +0.004] | reads the paper-specific key |
| L55 | gate | control | 0.0146 | +0.003 [+0.003, +0.003] | +0.003 [+0.003, +0.003] | reads the paper-specific key |
| L56 | gate | all | 0.0132 | +0.002 [+0.002, +0.002] | +0.002 [+0.002, +0.002] | reads the paper-specific key (tiny) |
| L56 | gate | target | 0.0134 | +0.002 [+0.002, +0.002] | +0.002 [+0.002, +0.002] | reads the paper-specific key |
| L56 | gate | control | 0.0131 | +0.002 [+0.002, +0.002] | +0.002 [+0.002, +0.002] | reads the paper-specific key (tiny) |
| band A (L52–56 sum) | gate | all | 0.0197 | +0.007 [+0.007, +0.008] | +0.008 [+0.008, +0.008] | reads the paper-specific key |
| band A (L52–56 sum) | gate | target | 0.0200 | +0.008 [+0.007, +0.008] | +0.008 [+0.008, +0.009] | reads the paper-specific key |
| band A (L52–56 sum) | gate | control | 0.0193 | +0.007 [+0.007, +0.007] | +0.008 [+0.007, +0.008] | reads the paper-specific key |
| L52 | up | all | 0.0128 | +0.001 [+0.001, +0.001] | +0.001 [+0.001, +0.001] | reads the paper-specific key (tiny) |
| L52 | up | target | 0.0129 | +0.001 [+0.001, +0.001] | +0.001 [+0.001, +0.001] | reads the paper-specific key (tiny) |
| L52 | up | control | 0.0128 | +0.001 [+0.001, +0.001] | +0.001 [+0.001, +0.001] | reads the paper-specific key (tiny) |
| L53 | up | all | 0.0125 | +0.001 [+0.001, +0.001] | +0.001 [+0.001, +0.001] | reads the paper-specific key (tiny) |
| L53 | up | target | 0.0125 | +0.001 [+0.001, +0.001] | +0.001 [+0.001, +0.001] | reads the paper-specific key (tiny) |
| L53 | up | control | 0.0124 | +0.001 [+0.001, +0.001] | +0.001 [+0.001, +0.001] | reads the paper-specific key (tiny) |
| L54 | up | all | 0.0137 | +0.002 [+0.002, +0.002] | +0.002 [+0.002, +0.002] | reads the paper-specific key |
| L54 | up | target | 0.0137 | +0.002 [+0.002, +0.002] | +0.002 [+0.002, +0.002] | reads the paper-specific key |
| L54 | up | control | 0.0136 | +0.002 [+0.002, +0.002] | +0.002 [+0.002, +0.002] | reads the paper-specific key (tiny) |
| L55 | up | all | 0.0136 | +0.002 [+0.002, +0.002] | +0.002 [+0.002, +0.002] | reads the paper-specific key |
| L55 | up | target | 0.0137 | +0.002 [+0.002, +0.002] | +0.002 [+0.002, +0.003] | reads the paper-specific key |
| L55 | up | control | 0.0136 | +0.002 [+0.002, +0.002] | +0.002 [+0.002, +0.002] | reads the paper-specific key |
| L56 | up | all | 0.0132 | +0.002 [+0.002, +0.002] | +0.002 [+0.002, +0.002] | reads the paper-specific key (tiny) |
| L56 | up | target | 0.0133 | +0.002 [+0.002, +0.002] | +0.002 [+0.002, +0.002] | reads the paper-specific key (tiny) |
| L56 | up | control | 0.0131 | +0.002 [+0.002, +0.002] | +0.002 [+0.002, +0.002] | reads the paper-specific key (tiny) |
| band A (L52–56 sum) | up | all | 0.0168 | +0.005 [+0.005, +0.005] | +0.005 [+0.005, +0.006] | reads the paper-specific key |
| band A (L52–56 sum) | up | target | 0.0170 | +0.005 [+0.005, +0.006] | +0.006 [+0.005, +0.006] | reads the paper-specific key |
| band A (L52–56 sum) | up | control | 0.0166 | +0.005 [+0.005, +0.005] | +0.005 [+0.005, +0.005] | reads the paper-specific key |

## Checks (WARN only)

- {"group_eq_tight": true, "gpu": [{"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 1.6450881958007812e-05}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 1.239776611328125e-05}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 8.106231689453125e-06}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 1.0967254638671875e-05}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 8.58306884765625e-06}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 8.821487426757812e-06}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 2.09808349609375e-05}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 1.0251998901367188e-05}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 6.67572021484375e-06}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 9.417533874511719e-06}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 7.152557373046875e-06}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 5.9604644775390625e-06}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 9.775161743164062e-06}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 1.0251998901367188e-05}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 1.049041748046875e-05}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 8.58306884765625e-06}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 1.1444091796875e-05}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 1.33514404296875e-05}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 1.0371208190917969e-05}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share": 1.0, "DE_gold_vs_dla_maxabs": 8.344650268554688e-06}, {"n_papers": 25, "skipped": 0, "C3_mlp63_TE_eq_DEren_share": 1.0, "DE_gold_vs_dla_share"

Figures: `q1_te_de_ie.png`, `q2_jobs_heatmap.png`

## Limits

- Patching swaps one block output at one position for its false_0 value (different earlier context): TE = effect of the title-specific part of that output, not the block's whole function. IE includes final-norm rescaling (separated as "norm part"). Teacher-forced chain prompt; one false title; exploratory, not a locked test.

## Helper notes (post hoc, written after seeing the data; not part of the pre-written readings)

- **Non-additivity.** At PS, the single-block TEs add up to +10.3 logits, but patching all 28 blocks together gives only +3.26. That joint value equals the whole-run true − false_0 difference (+3.28). Taking any one block's title-specific output out costs about 0.3–1 logit, so the blocks overlap or saturate instead of adding up. Read the "relay" labels (IE > 50 % TE) as: a block's title-specific write mainly works by changing what later blocks write. The labels do not split the total into parts. At P0 the same holds (Σ +2.76 vs joint +0.76).
- **P0 gold logit vs rank.** At P0 almost every block's TE is positive on the gold logit, but m (rank) TEs are ≈ 0 or negative. The title-specific write at P0 also raises the model's own top wrong token (own-top-wrong z ≈ −4.2 summed) and the prior tokens. It lifts logits broadly and lowers entropy. It does not single out the right initial.
- **Sign of the "suppression" label.** At PS the suppression z is negative for L59–L63 MLPs (L63 is the main job by |z|): their title-specific write *raises* the deleted-title top-20 tokens. It does not suppress them. The PS identity job is positive and CI > 0 at every MLP from L52 to L63; identity is the main job of the L56, L57, L58 and L60 MLPs.
- **Final-norm part.** The norm part (DE_renorm − DE) is small up to L59 and large for L62/L63 MLPs (+0.26/+0.40 at PS). For those blocks the fixed-scale DE understates the direct effect: TE ≈ DE_renorm for the L63 MLP, as it must be.
- **3a control keys (same code, LB1_KEYL=45..49; `align_controlkeys_L45_49/`).** Same-paper excess alignment is ≈ 0 for the L45–47 writes (+0.0001). It is +0.003 for L48 and +0.001 for L49, against +0.003–0.004 for each of L52–56 and +0.007 for the band-A sum. So the alignment is not with any title-specific residual difference. It is concentrated in the writes of L48 and L52–56. Caveat: the writer neurons were selected by their true − false_0 activation change, which the input difference drives, so some alignment with that same-paper difference is expected by construction. Effect size: +0.0074 mean |cos| ≈ 0.5 SD of a single neuron's cos.
- The empty folder `align_controlkeys_L58_62/` was created by mistake and holds nothing. It is left in place under the no-deletion rule.
