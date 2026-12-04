# Mid-band (L50–L62) write-out — EXPLORATORY

Run 2026-12-03T02:45:16; rules `rules_written_before_data.md` sha256 a378b7b0dd88ea08… (verified before computing); script sha256 20b42e2b4daee74f…; addendum 40 raw, 24 shards, 600 papers (300 target / 300 control); author-team bootstrap 2000 (seed 43); runtime 411 s CPU. **Block write = attention + MLP combined** (w_l = resid_l − resid_{l−1}; only residuals are stored); L63 not available. Not a locked test.

## Checks (WARN only)

- {"C3_group_eq_tight": true, "C2_nonfinite": 0, "C4_sizes": {"N_P0": 874, "N_PS": 2392, "name_token_set": 4352, "vocab_rows": 151936, "valid_rows": 151669}, "C1": {"share_ok": 0.9555982905982906, "max_absdiff": 0.9343338012695312, "median_absdiff": 0.04525613784790039, "mean_abs_value": 23.909683231074904, "threshold": "|diff| <= 0.05 + 0.02|value| on >= 0.95 of rows"}}
- Baselines (top-50 category shares): whole vocabulary {"name": 0.1753, "initial": 0.0055, "format": 0.0569, "other": 0.7623}; 200 random directions {"name": 0.1168, "initial": 0.0015, "format": 0.0055, "other": 0.8762} (name+initial 0.118).

## Task 1 — token categories of the writes (target, mean share among top-50, 95% CI)

| pos | unit | cond | name | initial | format | other | name+initial T−C |
|---|---|---|---|---|---|---|---|
| P0 | A | true | 0.427 [0.408, 0.446] | 0.007 [0.005, 0.009] | 0.004 [0.003, 0.005] | 0.562 [0.542, 0.582] | +0.001 [-0.032, +0.036] |
| P0 | A | false_0 | 0.436 [0.416, 0.456] | 0.011 [0.008, 0.014] | 0.002 [0.001, 0.003] | 0.551 [0.530, 0.572] | +0.003 [-0.033, +0.037] |
| P0 | A | delete | 0.627 [0.616, 0.638] | 0.028 [0.025, 0.030] | 0.018 [0.016, 0.019] | 0.328 [0.315, 0.341] | +0.042 [+0.021, +0.065] |
| P0 | A | delta | 0.223 [0.211, 0.235] | 0.001 [0.000, 0.002] | 0.003 [0.002, 0.004] | 0.774 [0.761, 0.786] | +0.029 [+0.010, +0.048] |
| P0 | B | true | 0.602 [0.580, 0.621] | 0.129 [0.114, 0.145] | 0.005 [0.004, 0.006] | 0.264 [0.237, 0.291] | -0.032 [-0.069, +0.005] |
| P0 | B | false_0 | 0.601 [0.581, 0.622] | 0.150 [0.134, 0.164] | 0.007 [0.005, 0.008] | 0.242 [0.216, 0.270] | -0.010 [-0.049, +0.029] |
| P0 | B | delete | 0.622 [0.616, 0.627] | 0.328 [0.320, 0.335] | 0.036 [0.034, 0.038] | 0.015 [0.011, 0.020] | +0.001 [-0.010, +0.011] |
| P0 | B | delta | 0.241 [0.223, 0.261] | 0.003 [0.002, 0.005] | 0.002 [0.001, 0.003] | 0.753 [0.733, 0.772] | +0.025 [-0.008, +0.059] |
| P0 | 52 | true | 0.254 [0.244, 0.264] | 0.001 [0.000, 0.001] | 0.007 [0.006, 0.009] | 0.738 [0.728, 0.748] | +0.012 [-0.005, +0.028] |
| P0 | 52 | delta | 0.142 [0.134, 0.150] | 0.001 [0.000, 0.001] | 0.003 [0.002, 0.004] | 0.855 [0.847, 0.863] | +0.015 [+0.003, +0.028] |
| P0 | 54 | true | 0.294 [0.282, 0.306] | 0.007 [0.005, 0.009] | 0.003 [0.002, 0.004] | 0.696 [0.684, 0.709] | +0.007 [-0.014, +0.028] |
| P0 | 54 | delta | 0.156 [0.148, 0.164] | 0.001 [0.000, 0.002] | 0.003 [0.002, 0.003] | 0.840 [0.832, 0.848] | -0.006 [-0.019, +0.007] |
| P0 | 56 | true | 0.259 [0.244, 0.276] | 0.001 [0.001, 0.002] | 0.004 [0.003, 0.006] | 0.735 [0.718, 0.751] | -0.009 [-0.038, +0.017] |
| P0 | 56 | delta | 0.198 [0.185, 0.211] | 0.001 [0.001, 0.002] | 0.004 [0.003, 0.005] | 0.797 [0.784, 0.810] | +0.015 [-0.007, +0.036] |
| P0 | 57 | true | 0.254 [0.238, 0.272] | 0.000 [0.000, 0.001] | 0.005 [0.004, 0.006] | 0.741 [0.723, 0.756] | -0.017 [-0.047, +0.017] |
| P0 | 57 | delta | 0.172 [0.162, 0.183] | 0.001 [0.000, 0.001] | 0.005 [0.004, 0.006] | 0.822 [0.812, 0.833] | +0.008 [-0.012, +0.027] |
| P0 | 59 | true | 0.287 [0.267, 0.309] | 0.050 [0.040, 0.060] | 0.002 [0.001, 0.003] | 0.661 [0.634, 0.686] | -0.042 [-0.092, +0.005] |
| P0 | 59 | delta | 0.188 [0.177, 0.199] | 0.002 [0.001, 0.003] | 0.003 [0.002, 0.004] | 0.808 [0.796, 0.819] | +0.018 [-0.003, +0.039] |
| P0 | 61 | true | 0.625 [0.603, 0.646] | 0.065 [0.056, 0.074] | 0.012 [0.009, 0.015] | 0.299 [0.273, 0.324] | -0.043 [-0.078, -0.010] |
| P0 | 61 | delta | 0.158 [0.148, 0.169] | 0.001 [0.001, 0.002] | 0.005 [0.004, 0.007] | 0.835 [0.824, 0.845] | -0.004 [-0.022, +0.014] |
| P0 | 62 | true | 0.264 [0.249, 0.280] | 0.393 [0.383, 0.402] | 0.273 [0.264, 0.282] | 0.070 [0.063, 0.077] | -0.010 [-0.030, +0.011] |
| P0 | 62 | delta | 0.279 [0.252, 0.308] | 0.018 [0.013, 0.024] | 0.036 [0.030, 0.043] | 0.666 [0.636, 0.696] | +0.000 [-0.050, +0.054] |
| PS | A | true | 0.236 [0.224, 0.249] | 0.001 [0.000, 0.001] | 0.004 [0.002, 0.006] | 0.759 [0.746, 0.771] | +0.008 [-0.014, +0.032] |
| PS | A | false_0 | 0.219 [0.209, 0.230] | 0.001 [0.000, 0.001] | 0.005 [0.003, 0.007] | 0.776 [0.765, 0.786] | -0.012 [-0.031, +0.007] |
| PS | A | delete | 0.224 [0.213, 0.236] | 0.003 [0.002, 0.004] | 0.005 [0.003, 0.008] | 0.767 [0.755, 0.779] | -0.002 [-0.021, +0.019] |
| PS | A | delta | 0.161 [0.153, 0.169] | 0.001 [0.000, 0.001] | 0.004 [0.003, 0.005] | 0.835 [0.827, 0.843] | +0.010 [-0.003, +0.023] |
| PS | B | true | 0.288 [0.268, 0.308] | 0.027 [0.022, 0.033] | 0.008 [0.006, 0.010] | 0.677 [0.653, 0.700] | -0.008 [-0.049, +0.038] |
| PS | B | false_0 | 0.294 [0.274, 0.315] | 0.032 [0.025, 0.039] | 0.009 [0.007, 0.011] | 0.665 [0.639, 0.690] | -0.012 [-0.055, +0.031] |
| PS | B | delete | 0.473 [0.452, 0.495] | 0.101 [0.088, 0.115] | 0.023 [0.019, 0.027] | 0.403 [0.371, 0.432] | +0.051 [+0.000, +0.103] |
| PS | B | delta | 0.152 [0.143, 0.161] | 0.002 [0.001, 0.003] | 0.005 [0.004, 0.006] | 0.842 [0.832, 0.851] | +0.005 [-0.014, +0.024] |
| PS | 52 | true | 0.155 [0.147, 0.164] | 0.001 [0.001, 0.002] | 0.004 [0.003, 0.006] | 0.839 [0.830, 0.848] | +0.009 [-0.004, +0.023] |
| PS | 52 | delta | 0.140 [0.132, 0.147] | 0.000 [0.000, 0.001] | 0.003 [0.002, 0.004] | 0.857 [0.849, 0.865] | +0.014 [+0.001, +0.026] |
| PS | 54 | true | 0.169 [0.160, 0.179] | 0.001 [0.001, 0.002] | 0.005 [0.004, 0.007] | 0.824 [0.815, 0.833] | -0.010 [-0.024, +0.004] |
| PS | 54 | delta | 0.141 [0.133, 0.148] | 0.001 [0.000, 0.001] | 0.003 [0.002, 0.004] | 0.856 [0.849, 0.863] | -0.006 [-0.018, +0.007] |
| PS | 56 | true | 0.159 [0.150, 0.168] | 0.000 [0.000, 0.001] | 0.004 [0.002, 0.007] | 0.837 [0.827, 0.846] | +0.002 [-0.014, +0.018] |
| PS | 56 | delta | 0.142 [0.135, 0.149] | 0.001 [0.000, 0.001] | 0.003 [0.002, 0.004] | 0.855 [0.848, 0.861] | +0.008 [-0.005, +0.019] |
| PS | 57 | true | 0.130 [0.123, 0.137] | 0.000 [0.000, 0.001] | 0.004 [0.003, 0.005] | 0.865 [0.858, 0.872] | +0.007 [-0.004, +0.019] |
| PS | 57 | delta | 0.129 [0.122, 0.136] | 0.000 [0.000, 0.001] | 0.004 [0.003, 0.005] | 0.867 [0.860, 0.874] | -0.003 [-0.013, +0.007] |
| PS | 59 | true | 0.154 [0.145, 0.164] | 0.002 [0.001, 0.003] | 0.002 [0.001, 0.003] | 0.842 [0.831, 0.851] | +0.016 [+0.000, +0.033] |
| PS | 59 | delta | 0.140 [0.133, 0.147] | 0.001 [0.000, 0.001] | 0.003 [0.002, 0.004] | 0.857 [0.850, 0.864] | +0.001 [-0.011, +0.012] |
| PS | 61 | true | 0.291 [0.272, 0.310] | 0.022 [0.017, 0.027] | 0.012 [0.008, 0.016] | 0.675 [0.653, 0.697] | -0.032 [-0.075, +0.011] |
| PS | 61 | delta | 0.139 [0.131, 0.148] | 0.002 [0.001, 0.003] | 0.004 [0.003, 0.005] | 0.856 [0.846, 0.864] | +0.005 [-0.012, +0.022] |
| PS | 62 | true | 0.526 [0.506, 0.547] | 0.295 [0.278, 0.311] | 0.082 [0.072, 0.092] | 0.097 [0.084, 0.110] | +0.006 [-0.026, +0.038] |
| PS | 62 | delta | 0.178 [0.157, 0.200] | 0.009 [0.006, 0.012] | 0.011 [0.008, 0.014] | 0.803 [0.779, 0.826] | -0.034 [-0.079, +0.010] |

Full per-layer table in `stats.csv`; figure `fig_category_shares.png`. Most frequent top-50 tokens (share of target papers):

- P0 band A true: `未知`(o) 0.14, `Rein`(n) 0.127, `Fil`(n) 0.107, `不明`(o) 0.103, `Bin`(n) 0.1, `Unknown`(n) 0.09, `Beat`(n) 0.087, `Hide`(n) 0.08, `Trace`(n) 0.08, `Patri`(n) 0.08, `Nil`(n) 0.077, `Desire`(n) 0.077, `nghè`(o) 0.07, `J`(i) 0.07, `Prof`(n) 0.063
- P0 band A delta: `肿瘤`(o) 0.03, `Cancer`(n) 0.027, `瘤`(o) 0.027, `在日本`(o) 0.027, `Mrs`(n) 0.023, `荷兰`(o) 0.023, `印度`(o) 0.023, `肺癌`(o) 0.023, `磁`(o) 0.02, `杵`(o) 0.02, `合成`(o) 0.02, `organic`(o) 0.02, `磁场`(o) 0.02, `泪`(o) 0.02, `瑞典`(o) 0.02
- PS band A true: `sẵ`(o) 0.06, `nghè`(o) 0.05, `đẩ`(o) 0.033, `tầ`(o) 0.033, `朝`(o) 0.033, `鞭`(o) 0.03, `毒`(o) 0.027, `ERP`(n) 0.027, `đẹ`(o) 0.027, `coli`(o) 0.027, `委`(o) 0.023, `Taken`(n) 0.023, `Chen`(n) 0.023, `渺`(o) 0.023, `席`(o) 0.023
- PS band A delta: `槛`(o) 0.033, `癌`(o) 0.03, `肺癌`(o) 0.03, `大气`(o) 0.027, `肿瘤`(o) 0.023, `架`(o) 0.023, `声`(o) 0.02, `席`(o) 0.02, `有机`(o) 0.02, `寿`(o) 0.02, `匡`(o) 0.02, `寄`(o) 0.02, `胎`(o) 0.02, `菌`(o) 0.02, `垂`(o) 0.02
- P0 band B true: `R`(i) 0.35, `M`(i) 0.347, `H`(i) 0.32, `Y`(i) 0.317, `C`(i) 0.313, `P`(i) 0.303, `S`(i) 0.303, `B`(i) 0.3, `J`(i) 0.297, `T`(i) 0.293, `D`(i) 0.29, `A`(i) 0.28, `L`(i) 0.273, `G`(i) 0.267, `V`(i) 0.26
- P0 band B delta: `Jun`(n) 0.057, `Jun`(n) 0.04, `Hide`(n) 0.037, `Deep`(n) 0.037, `Deep`(n) 0.033, `Tak`(n) 0.03, `濑`(o) 0.027, `Hide`(n) 0.027, `Lin`(n) 0.023, `jun`(o) 0.023, `寄`(o) 0.023, `在日本`(o) 0.023, `Lin`(n) 0.023, `Hi`(n) 0.023, `Mas`(n) 0.023
- PS band B true: `J`(i) 0.117, `K`(i) 0.1, `D`(i) 0.08, `S`(i) 0.07, `W`(i) 0.07, `T`(i) 0.067, `R`(i) 0.063, `E`(i) 0.063, `V`(i) 0.063, `A`(i) 0.053, `C`(i) 0.05, `L`(i) 0.047, `Pad`(n) 0.043, `N`(i) 0.043, `M`(i) 0.043
- PS band B delta: `保安`(o) 0.02, `士`(o) 0.02, `在日本`(o) 0.017, `息`(o) 0.017, `Fat`(n) 0.017, `足`(o) 0.017, `晖`(o) 0.017, `勉`(o) 0.017, `有权`(o) 0.017, `透`(o) 0.017, `imus`(o) 0.017, `普`(o) 0.017, `优`(o) 0.017, `辛`(o) 0.017, `架`(o) 0.017

## Task 2 — title-specific write (Δ = true − false_0), bands A = L52–56 vs B = L57–61

| pos | band | quantity | target | control | target − control (within bins) |
|---|---|---|---|---|---|
| P0 | A | ‖Δ‖ (resid units) | +841.696 [+814.089, +868.576] | +727.264 [+700.460, +756.451] | +32.293 [-11.757, +76.902] |
| P0 | A | ‖Δ‖ / ‖w_true‖ | +1.043 [+1.017, +1.070] | +0.934 [+0.905, +0.964] | +0.032 [-0.012, +0.078] |
| P0 | A | gold push of Δ (logit, attn+MLP) | +0.124 [+0.044, +0.202] | -0.016 [-0.080, +0.045] | +0.192 [+0.088, +0.297] |
| P0 | A |   … MLP only | +0.115 [+0.042, +0.189] | -0.021 [-0.076, +0.031] | +0.171 [+0.078, +0.267] |
| P0 | A |   … attention only | +0.009 [-0.014, +0.031] | +0.005 [-0.014, +0.024] | +0.021 [-0.013, +0.053] |
| P0 | A | gold push true − deleted | -0.032 [-0.106, +0.044] | -0.015 [-0.066, +0.036] | +0.083 [-0.019, +0.183] |
| P0 | A | name-direction proj. of Δ (logit) | -0.011 [-0.028, +0.005] | -0.006 [-0.019, +0.007] | +0.000 [-0.022, +0.023] |
| P0 | A | name-direction proj. of w_true (logit) | +0.328 [+0.315, +0.341] | +0.291 [+0.281, +0.301] | +0.014 [-0.005, +0.033] |
| P0 | A | log10 rank of gold in Δ projection | +4.626 [+4.559, +4.691] | +4.725 [+4.654, +4.788] | -0.168 [-0.274, -0.065] |
| P0 | A | gold in top-50 of Δ (share) | +0.000 [+0.000, +0.000] | +0.003 [+0.000, +0.011] | -0.003 [-0.010, +0.000] |
| P0 | A | gold push of w_true (logit) | +0.939 [+0.868, +1.008] | +0.809 [+0.753, +0.864] | +0.124 [+0.021, +0.223] |
| P0 | B | ‖Δ‖ (resid units) | +1238.259 [+1197.095, +1278.071] | +1052.635 [+1012.195, +1094.534] | +75.234 [+10.384, +141.909] |
| P0 | B | ‖Δ‖ / ‖w_true‖ | +0.985 [+0.957, +1.011] | +0.862 [+0.833, +0.892] | +0.045 [+0.001, +0.090] |
| P0 | B | gold push of Δ (logit, attn+MLP) | +0.252 [+0.083, +0.418] | +0.210 [+0.068, +0.348] | +0.085 [-0.149, +0.326] |
| P0 | B |   … MLP only | +0.255 [+0.091, +0.419] | +0.217 [+0.078, +0.351] | +0.070 [-0.161, +0.309] |
| P0 | B |   … attention only | -0.003 [-0.018, +0.012] | -0.007 [-0.019, +0.006] | +0.014 [-0.007, +0.035] |
| P0 | B | gold push true − deleted | +0.321 [+0.169, +0.473] | +0.467 [+0.350, +0.576] | +0.007 [-0.207, +0.211] |
| P0 | B | name-direction proj. of Δ (logit) | -0.052 [-0.100, -0.006] | -0.008 [-0.043, +0.025] | -0.008 [-0.069, +0.057] |
| P0 | B | name-direction proj. of w_true (logit) | +1.218 [+1.194, +1.241] | +1.184 [+1.166, +1.202] | +0.019 [-0.012, +0.052] |
| P0 | B | log10 rank of gold in Δ projection | +4.453 [+4.357, +4.547] | +4.390 [+4.280, +4.494] | -0.047 [-0.214, +0.120] |
| P0 | B | gold in top-50 of Δ (share) | +0.013 [+0.003, +0.028] | +0.020 [+0.006, +0.037] | -0.001 [-0.025, +0.027] |
| P0 | B | gold push of w_true (logit) | +2.608 [+2.457, +2.757] | +2.350 [+2.238, +2.462] | +0.138 [-0.090, +0.349] |
| PS | A | ‖Δ‖ (resid units) | +776.152 [+750.647, +801.313] | +664.796 [+638.346, +692.313] | +50.402 [+9.297, +93.389] |
| PS | A | ‖Δ‖ / ‖w_true‖ | +0.948 [+0.923, +0.973] | +0.842 [+0.814, +0.869] | +0.057 [+0.013, +0.104] |
| PS | A | gold push of Δ (logit, attn+MLP) | +0.541 [+0.388, +0.700] | +0.121 [+0.022, +0.220] | +0.193 [+0.000, +0.382] |
| PS | A |   … MLP only | +0.498 [+0.354, +0.645] | +0.109 [+0.016, +0.203] | +0.167 [-0.013, +0.345] |
| PS | A |   … attention only | +0.043 [+0.012, +0.072] | +0.012 [-0.010, +0.035] | +0.027 [-0.016, +0.065] |
| PS | A | gold push true − deleted | +0.365 [+0.220, +0.513] | +0.122 [+0.026, +0.219] | +0.128 [-0.053, +0.307] |
| PS | A | name-direction proj. of Δ (logit) | -0.005 [-0.021, +0.012] | -0.005 [-0.020, +0.010] | +0.001 [-0.024, +0.025] |
| PS | A | name-direction proj. of w_true (logit) | +0.213 [+0.193, +0.232] | +0.178 [+0.161, +0.197] | +0.012 [-0.019, +0.041] |
| PS | A | log10 rank of gold in Δ projection | +4.556 [+4.488, +4.618] | +4.675 [+4.626, +4.728] | -0.038 [-0.134, +0.050] |
| PS | A | gold in top-50 of Δ (share) | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| PS | A | gold push of w_true (logit) | +1.351 [+1.182, +1.531] | +1.064 [+0.923, +1.195] | +0.117 [-0.111, +0.358] |
| PS | B | ‖Δ‖ (resid units) | +1199.967 [+1167.483, +1230.877] | +1061.514 [+1030.607, +1095.351] | +65.329 [+13.643, +119.723] |
| PS | B | ‖Δ‖ / ‖w_true‖ | +1.098 [+1.074, +1.122] | +0.998 [+0.973, +1.024] | +0.057 [+0.017, +0.098] |
| PS | B | gold push of Δ (logit, attn+MLP) | +1.626 [+1.311, +1.944] | +0.666 [+0.441, +0.890] | +0.360 [-0.053, +0.809] |
| PS | B |   … MLP only | +1.631 [+1.315, +1.947] | +0.674 [+0.452, +0.898] | +0.350 [-0.066, +0.793] |
| PS | B |   … attention only | -0.006 [-0.023, +0.012] | -0.008 [-0.023, +0.009] | +0.010 [-0.019, +0.038] |
| PS | B | gold push true − deleted | +1.580 [+1.293, +1.863] | +0.822 [+0.627, +1.020] | +0.232 [-0.140, +0.620] |
| PS | B | name-direction proj. of Δ (logit) | -0.037 [-0.077, +0.003] | -0.021 [-0.056, +0.014] | +0.002 [-0.061, +0.065] |
| PS | B | name-direction proj. of w_true (logit) | +0.567 [+0.537, +0.598] | +0.536 [+0.504, +0.570] | -0.004 [-0.057, +0.050] |
| PS | B | log10 rank of gold in Δ projection | +4.149 [+4.027, +4.259] | +4.447 [+4.356, +4.533] | -0.187 [-0.371, -0.017] |
| PS | B | gold in top-50 of Δ (share) | +0.050 [+0.027, +0.078] | +0.013 [+0.003, +0.028] | +0.000 [-0.023, +0.025] |
| PS | B | gold push of w_true (logit) | +3.165 [+2.874, +3.467] | +2.206 [+1.969, +2.459] | +0.367 [-0.065, +0.793] |

Name direction: centred mean of γ⊙W_U rows of cohort first-author first tokens (P0) / surname-first tokens (PS). Figure `fig_gold_push_by_layer.png`.

## Task 3 — overlap of the two stages

| pos | cos(Δ_A, Δ_B) same paper (all) | cross paper (all) | same − cross: all | target | control | T−C |
|---|---|---|---|---|---|---|
| P0 | -0.025 [-0.033, -0.018] | +0.001 [-0.002, +0.004] | -0.026 [-0.034, -0.018] | -0.037 [-0.047, -0.025] | -0.016 [-0.028, -0.004] | +0.007 [-0.010, +0.027] |
| PS | -0.083 [-0.088, -0.078] | -0.001 [-0.003, +0.002] | -0.083 [-0.088, -0.076] | -0.093 [-0.098, -0.086] | -0.073 [-0.081, -0.062] | -0.011 [-0.023, +0.001] |
- P0: cos(w_A, w_B) true writes same paper +0.298 [+0.278, +0.319], cross +0.301 [+0.287, +0.314]
- PS: cos(w_A, w_B) true writes same paper +0.037 [+0.025, +0.050], cross +0.112 [+0.105, +0.120]

Layer × layer matrix: `cosine_matrix.csv` / `fig_layer_cosine.png` (descriptive).

## Reading by the pre-written rules (applied literally)

- **PS**: F1 True (band-A true write name+initial 0.237 vs 2×random 0.237; format 0.004 vs 2×random 0.011); F2 True (max |condition diff| 0.017; T−C name+initial +0.008 [-0.014, +0.032], format +0.001 [-0.001, +0.003]); F3 False; L1 True (band-A Δ gold push target +0.541 [+0.388, +0.700]); L2 True (T−C +0.193 [+0.000, +0.382]); L3 False (Δ_A name+initial 0.161 vs 1.5×random 0.177; name-dir -0.005 [-0.021, +0.012]) → **both: format-type write plus a title-specific component**.
- **P0**: F1 True (band-A true write name+initial 0.434 vs 2×random 0.237; format 0.004 vs 2×random 0.011); F2 False (max |condition diff| 0.199; T−C name+initial +0.001 [-0.032, +0.036], format +0.000 [-0.002, +0.002]); F3 True; L1 False (band-A Δ gold push target +0.124 [+0.044, +0.202]); L2 True (T−C +0.192 [+0.088, +0.297]); L3 True (Δ_A name+initial 0.223 vs 1.5×random 0.177; name-dir -0.011 [-0.028, +0.005]) → **not determined by these rules**.
- Overlap PS: same − cross -0.083 [-0.088, -0.076] → **same < cross (CI < 0): not covered by the rules (rules define only O+ and O0)**.
- Overlap P0: same − cross -0.026 [-0.034, -0.018] → **same < cross (CI < 0): not covered by the rules (rules define only O+ and O0)**.
- GPU neuron dump: not triggered (rule requires L1 and O+) → not run.

## Caveats

- Attention + MLP combined (block writes from residual differences); the gold-push rows split MLP/attention from the stored DLA.
- Direct (logit-lens) reading only: a write that later layers transform (e.g. a key used by L57–61) need not project onto any token; H-lookup in its "builds an internal key" form is therefore not excluded by a null direct projection.
- Token categories come from a heuristic classifier (capitalised pieces count as name-like); teacher forcing, one prompt format; exploratory, post hoc.

## Helper notes (post hoc, after reading the numbers; not part of the rules)

- The literal PS reading "both" rests on two knife-edge conditions: F1 band-A name+initial share 0.2373 vs threshold 2×random 0.2366,
  and L2 target − control lower CI bound +0.0002. A tiny change would flip it to "lookup-like, weak" (F1 off) or to "not determined"
  (L2 off). Read it as fragile.
- Per layer (fig_category_shares.png): at PS the band-A writes look close to random directions in token space (name+initial ≈ 0.14–0.18
  vs random 0.12; format ≈ 0); name/initial/format tokens take over only at L60–L62 (L62 true write: name 0.53, initial 0.30,
  format 0.08). So the "a person name comes next" type signal is written late (L60–62), not in L52–56. At P0, band A has more
  capitalised pieces (0.25–0.32), but many are not names (`Unknown`, `未知`, `不明`, `Prof`, `Trace` …), which looks like a
  "no answer / unknown" write rather than format. Deleted-title writes at P0 are much more name/initial-heavy than true/false_0.
- The title-specific write Δ_A is large (‖Δ‖/‖w_true‖ ≈ 0.95–1.04): a false title changes these layers' writes almost entirely.
  Its top tokens are topic words of the titles (cancer, tumour, lung cancer, atmosphere, organic, magnetic field, country names),
  i.e. title content, not author names; name-direction projection of Δ ≈ 0 in both bands.
- Band-A title-specific gold push (target) is small but present: PS +0.54 [+0.39, +0.70] logit (MLP +0.50, attention +0.04), one third
  of band B (+1.63); control +0.12; P0 +0.12. Per-layer curve: fig_gold_push_by_layer.png.
- Overlap: Δ_A and Δ_B are not aligned; same-paper cosine is slightly negative (PS −0.083, P0 −0.025) while the cross-paper baseline is
  ≈ 0. The layer × layer matrix shows two blocks: L50–L56 weakly co-aligned (cos 0.05–0.21), L57–L62 nearly orthogonal to each other
  and slightly negative with L54–L56 (down to −0.07). Band B does not write the same direction as band A (it may read band A's
  write through its own weights, or partly cancel it; direct projection cannot tell).
