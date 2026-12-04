# Step 1 tables (EXPLORATORY)

{"n_shards": 6, "K": 1619, "K_N": 403, "N_MIN": 5, "n_rows": 27324, "nb": 2000}

## Ranks

| set | metric | group | n | median | median_ci | q25 | q25_ci | q75 | q75_ci | top1 | top1_ci | top3 | top3_ci | top10 | top10_ci |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| true / all target vs control | rank_full | target | 4621 | 12.000 | [12, 13] | 4.000 | [4, 5] | 34.000 | [31, 36] | 0.084 | [0.076, 0.092] | 0.205 | [0.193, 0.218] | 0.455 | [0.441, 0.470] |
| true / all target vs control | rank_full | control | 2220 | 15.000 | [14, 16] | 5.000 | [5, 6] | 51.000 | [44, 62] | 0.073 | [0.062, 0.084] | 0.170 | [0.155, 0.186] | 0.407 | [0.386, 0.430] |
| true / all target vs control | rank_full | T-C within bin top1 | 10 | 0.016 | [0.001, 0.031] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control | rank_full | T-C within bin top3 | 10 | 0.043 | [0.021, 0.066] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control | rank_full | T-C within bin top10 | 10 | 0.062 | [0.032, 0.092] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control | rank_full | T-C within bin mean log10 rank | 10 | -0.155 | [-0.203, -0.109] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control | rankC | target | 4621 | 12.000 | [11, 12] | 4.000 | [4, 4] | 30.000 | [28, 32] | 0.087 | [0.080, 0.096] | 0.210 | [0.198, 0.222] | 0.471 | [0.457, 0.485] |
| true / all target vs control | rankC | control | 2220 | 15.000 | [13, 16] | 5.000 | [5, 6] | 46.000 | [39, 56] | 0.073 | [0.063, 0.084] | 0.173 | [0.158, 0.188] | 0.411 | [0.390, 0.434] |
| true / all target vs control | rankC | T-C within bin top1 | 10 | 0.017 | [0.001, 0.032] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control | rankC | T-C within bin top3 | 10 | 0.044 | [0.022, 0.066] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control | rankC | T-C within bin top10 | 10 | 0.072 | [0.042, 0.102] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control | rankC | T-C within bin mean log10 rank | 10 | -0.151 | [-0.197, -0.108] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control | rankCN | target | 4337 | 10.000 | [9, 10] | 4.000 | [3, 4] | 21.000 | [21, 23] | 0.101 | [0.092, 0.110] | 0.237 | [0.224, 0.250] | 0.524 | [0.509, 0.538] |
| true / all target vs control | rankCN | control | 2051 | 12.000 | [11, 13] | 5.000 | [4, 5] | 28.000 | [25, 31] | 0.080 | [0.069, 0.092] | 0.190 | [0.174, 0.207] | 0.458 | [0.437, 0.482] |
| true / all target vs control | rankCN | T-C within bin top1 | 10 | 0.021 | [0.004, 0.037] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control | rankCN | T-C within bin top3 | 10 | 0.051 | [0.027, 0.075] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control | rankCN | T-C within bin top10 | 10 | 0.077 | [0.047, 0.108] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control | rankCN | T-C within bin mean log10 rank | 10 | -0.129 | [-0.166, -0.091] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control / gold = initial | rankC | target | 3693 | 8.000 | [8, 9] | 4.000 | [3, 4] | 18.000 | [17, 19] | 0.102 | [0.093, 0.112] | 0.249 | [0.236, 0.264] | 0.564 | [0.549, 0.580] |
| true / all target vs control / gold = initial | rankC | control | 1633 | 9.000 | [9, 10] | 4.000 | [3, 4] | 19.000 | [18, 20] | 0.099 | [0.085, 0.114] | 0.231 | [0.212, 0.251] | 0.545 | [0.520, 0.570] |
| true / all target vs control / gold = initial | rankC | T-C within bin top1 | 10 | 0.009 | [-0.012, 0.029] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control / gold = initial | rankC | T-C within bin top3 | 10 | 0.032 | [0.004, 0.061] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control / gold = initial | rankC | T-C within bin top10 | 10 | 0.040 | [0.007, 0.076] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control / gold = initial | rankC | T-C within bin mean log10 rank | 10 | -0.046 | [-0.079, -0.013] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control / gold = given-name token | rankC | target | 928 | 110 | [94, 128.05] | 36.000 | [30, 42] | 328 | [278, 390] | 0.029 | [0.019, 0.040] | 0.054 | [0.040, 0.069] | 0.100 | [0.081, 0.120] |
| true / all target vs control / gold = given-name token | rankC | control | 587 | 159 | [134, 192] | 61.000 | [50, 70] | 449 | [377, 514] | 0.002 | [0.000, 0.006] | 0.009 | [0.002, 0.017] | 0.039 | [0.024, 0.055] |
| true / all target vs control / gold = given-name token | rankC | T-C within bin top1 | 9 | 0.017 | [0.006, 0.030] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control / gold = given-name token | rankC | T-C within bin top3 | 9 | 0.029 | [0.010, 0.046] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control / gold = given-name token | rankC | T-C within bin top10 | 9 | 0.043 | [0.016, 0.070] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / all target vs control / gold = given-name token | rankC | T-C within bin mean log10 rank | 9 | -0.161 | [-0.235, -0.083] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) | rank_full | target | 4104 | 13.000 | [12, 13] | 5.000 | [4, 5] | 34.000 | [31, 37] | 0.080 | [0.072, 0.088] | 0.195 | [0.184, 0.208] | 0.446 | [0.432, 0.461] |
| true / R0 groups A vs B (first author unwritten) | rank_full | control | 2183 | 15.000 | [14, 16] | 5.000 | [5, 6] | 52.000 | [44, 63] | 0.072 | [0.062, 0.083] | 0.170 | [0.156, 0.186] | 0.408 | [0.386, 0.430] |
| true / R0 groups A vs B (first author unwritten) | rank_full | T-C within bin top1 | 10 | 0.016 | [0.000, 0.031] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) | rank_full | T-C within bin top3 | 10 | 0.039 | [0.017, 0.061] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) | rank_full | T-C within bin top10 | 10 | 0.057 | [0.028, 0.087] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) | rank_full | T-C within bin mean log10 rank | 10 | -0.149 | [-0.197, -0.102] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) | rankC | target | 4104 | 12.000 | [11, 12] | 4.000 | [4, 5] | 30.000 | [28, 33] | 0.083 | [0.075, 0.091] | 0.199 | [0.188, 0.212] | 0.461 | [0.446, 0.476] |
| true / R0 groups A vs B (first author unwritten) | rankC | control | 2183 | 14.000 | [13, 16] | 5.000 | [5, 6] | 46.000 | [39, 56] | 0.073 | [0.063, 0.084] | 0.173 | [0.157, 0.189] | 0.411 | [0.389, 0.434] |
| true / R0 groups A vs B (first author unwritten) | rankC | T-C within bin top1 | 10 | 0.016 | [0.000, 0.031] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) | rankC | T-C within bin top3 | 10 | 0.039 | [0.016, 0.061] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) | rankC | T-C within bin top10 | 10 | 0.066 | [0.036, 0.097] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) | rankC | T-C within bin mean log10 rank | 10 | -0.145 | [-0.191, -0.101] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) | rankCN | target | 3837 | 10.000 | [9, 11] | 4.000 | [4, 4] | 22.000 | [21, 23] | 0.095 | [0.086, 0.104] | 0.225 | [0.212, 0.239] | 0.514 | [0.499, 0.530] |
| true / R0 groups A vs B (first author unwritten) | rankCN | control | 2014 | 12.000 | [11, 13] | 5.000 | [4, 5] | 28.000 | [25, 31] | 0.080 | [0.069, 0.092] | 0.191 | [0.174, 0.207] | 0.459 | [0.437, 0.483] |
| true / R0 groups A vs B (first author unwritten) | rankCN | T-C within bin top1 | 10 | 0.020 | [0.003, 0.036] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) | rankCN | T-C within bin top3 | 10 | 0.046 | [0.021, 0.070] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) | rankCN | T-C within bin top10 | 10 | 0.071 | [0.041, 0.102] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) | rankCN | T-C within bin mean log10 rank | 10 | -0.123 | [-0.160, -0.085] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) / gold = initial | rankC | target | 3275 | 9.000 | [8, 9] | 4.000 | [3, 4] | 18.000 | [17, 19] | 0.097 | [0.088, 0.107] | 0.238 | [0.224, 0.253] | 0.555 | [0.539, 0.572] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | rankC | control | 1613 | 9.000 | [9, 10] | 4.000 | [3, 4] | 19.000 | [18, 20] | 0.099 | [0.085, 0.113] | 0.231 | [0.212, 0.251] | 0.542 | [0.517, 0.568] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | rankC | T-C within bin top1 | 10 | 0.008 | [-0.012, 0.029] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) / gold = initial | rankC | T-C within bin top3 | 10 | 0.027 | [-0.002, 0.056] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) / gold = initial | rankC | T-C within bin top10 | 10 | 0.036 | [0.002, 0.072] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) / gold = initial | rankC | T-C within bin mean log10 rank | 10 | -0.043 | [-0.076, -0.010] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | rankC | target | 829 | 120 | [104, 139] | 39.000 | [34, 48] | 345 | [286, 402] | 0.024 | [0.014, 0.035] | 0.045 | [0.031, 0.059] | 0.086 | [0.068, 0.104] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | rankC | control | 570 | 164 | [140, 203] | 64.000 | [51, 72] | 459 | [392, 539] | 0.002 | [0.000, 0.006] | 0.009 | [0.002, 0.017] | 0.040 | [0.025, 0.056] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | rankC | T-C within bin top1 | 9 | 0.018 | [0.006, 0.030] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | rankC | T-C within bin top3 | 9 | 0.025 | [0.006, 0.042] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | rankC | T-C within bin top10 | 9 | 0.034 | [0.006, 0.060] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | rankC | T-C within bin mean log10 rank | 9 | -0.151 | [-0.224, -0.074] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample | rank_full | target | 300 | 11.000 | [8, 13] | 4.000 | [3, 5] | 35.000 | [25, 47] | 0.090 | [0.057, 0.123] | 0.207 | [0.161, 0.253] | 0.487 | [0.431, 0.541] |
| true / 600 sample | rank_full | control | 300 | 16.000 | [13, 20] | 7.000 | [5, 8.025] | 63.000 | [38, 92] | 0.060 | [0.033, 0.088] | 0.147 | [0.108, 0.186] | 0.377 | [0.324, 0.431] |
| true / 600 sample | rank_full | T-C within bin top1 | 10 | 0.030 | [-0.017, 0.070] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample | rank_full | T-C within bin top3 | 10 | 0.060 | [-0.000, 0.122] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample | rank_full | T-C within bin top10 | 10 | 0.110 | [0.034, 0.191] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample | rank_full | T-C within bin mean log10 rank | 10 | -0.161 | [-0.292, -0.028] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample | rankC | target | 300 | 10.000 | [8, 12] | 4.000 | [3, 5] | 31.000 | [23, 46] | 0.090 | [0.057, 0.123] | 0.207 | [0.161, 0.253] | 0.500 | [0.443, 0.555] |
| true / 600 sample | rankC | control | 300 | 16.000 | [13, 19] | 7.000 | [5, 8] | 59.000 | [36, 86] | 0.060 | [0.033, 0.088] | 0.150 | [0.110, 0.189] | 0.380 | [0.326, 0.435] |
| true / 600 sample | rankC | T-C within bin top1 | 10 | 0.030 | [-0.017, 0.070] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample | rankC | T-C within bin top3 | 10 | 0.057 | [-0.004, 0.118] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample | rankC | T-C within bin top10 | 10 | 0.120 | [0.043, 0.199] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample | rankC | T-C within bin mean log10 rank | 10 | -0.170 | [-0.291, -0.049] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample | rankCN | target | 279 | 9.000 | [8, 10] | 4.000 | [3, 5] | 21.000 | [18, 27] | 0.097 | [0.060, 0.133] | 0.222 | [0.174, 0.271] | 0.559 | [0.500, 0.616] |
| true / 600 sample | rankCN | control | 281 | 14.000 | [11, 15] | 6.000 | [4, 8] | 32.000 | [24, 43] | 0.064 | [0.035, 0.094] | 0.167 | [0.124, 0.210] | 0.420 | [0.359, 0.481] |
| true / 600 sample | rankCN | T-C within bin top1 | 0 |  | [nan, nan] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample | rankCN | T-C within bin top3 | 0 |  | [nan, nan] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample | rankCN | T-C within bin top10 | 0 |  | [nan, nan] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample | rankCN | T-C within bin mean log10 rank | 0 |  | [nan, nan] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample / gold = initial | rankC | target | 236 | 7.000 | [6, 8.025] | 3.000 | [3, 4] | 15.000 | [13, 18] | 0.106 | [0.066, 0.145] | 0.250 | [0.193, 0.305] | 0.619 | [0.558, 0.679] |
| true / 600 sample / gold = initial | rankC | control | 219 | 10.000 | [9, 12] | 4.000 | [3, 6] | 20.000 | [17, 23] | 0.082 | [0.046, 0.121] | 0.205 | [0.153, 0.259] | 0.507 | [0.441, 0.574] |
| true / 600 sample / gold = initial | rankC | T-C within bin top1 | 0 |  | [nan, nan] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample / gold = initial | rankC | T-C within bin top3 | 0 |  | [nan, nan] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample / gold = initial | rankC | T-C within bin top10 | 0 |  | [nan, nan] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample / gold = initial | rankC | T-C within bin mean log10 rank | 0 |  | [nan, nan] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample / gold = given-name token | rankC | target | 64 | 148 | [103, 191] | 53.000 | [29, 103] | 327 | [191, 672] | 0.031 | [0.000, 0.080] | 0.047 | [0.000, 0.107] | 0.062 | [0.014, 0.131] |
| true / 600 sample / gold = given-name token | rankC | control | 81 | 203 | [109, 251] | 71.000 | [44, 100] | 426 | [301, 499] | 0.000 | [0.000, 0.000] | 0.000 | [0.000, 0.000] | 0.037 | [0.000, 0.083] |
| true / 600 sample / gold = given-name token | rankC | T-C within bin top1 | 0 |  | [nan, nan] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample / gold = given-name token | rankC | T-C within bin top3 | 0 |  | [nan, nan] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample / gold = given-name token | rankC | T-C within bin top10 | 0 |  | [nan, nan] |  | nan |  | nan |  | nan |  | nan |  | nan |
| true / 600 sample / gold = given-name token | rankC | T-C within bin mean log10 rank | 0 |  | [nan, nan] |  | nan |  | nan |  | nan |  | nan |  | nan |
| delete / all target vs control | rank_full | target | 4621 | 12.000 | [11, 13] | 5.000 | [5, 5] | 29.000 | [27, 31] | 0.084 | [0.075, 0.092] | 0.179 | [0.168, 0.191] | 0.464 | [0.449, 0.478] |
| delete / all target vs control | rank_full | control | 2220 | 15.000 | [13, 16] | 6.000 | [5, 6] | 49.000 | [35, 64] | 0.072 | [0.061, 0.083] | 0.155 | [0.140, 0.170] | 0.418 | [0.396, 0.442] |
| delete / all target vs control | rank_full | T-C within bin top1 | 10 | 0.017 | [0.002, 0.033] |  | nan |  | nan |  | nan |  | nan |  | nan |
| delete / all target vs control | rank_full | T-C within bin top3 | 10 | 0.030 | [0.008, 0.052] |  | nan |  | nan |  | nan |  | nan |  | nan |
| delete / all target vs control | rank_full | T-C within bin top10 | 10 | 0.033 | [0.004, 0.064] |  | nan |  | nan |  | nan |  | nan |  | nan |
| delete / all target vs control | rank_full | T-C within bin mean log10 rank | 10 | -0.108 | [-0.164, -0.053] |  | nan |  | nan |  | nan |  | nan |  | nan |
| delete / all target vs control | rankC | target | 4621 | 12.000 | [11, 13] | 5.000 | [5, 5] | 29.000 | [27, 31] | 0.084 | [0.075, 0.092] | 0.179 | [0.168, 0.191] | 0.465 | [0.450, 0.479] |
| delete / all target vs control | rankC | control | 2220 | 15.000 | [13, 16] | 6.000 | [5, 6] | 46.000 | [35, 63] | 0.072 | [0.061, 0.083] | 0.155 | [0.140, 0.170] | 0.419 | [0.396, 0.442] |
| delete / all target vs control | rankC | T-C within bin top1 | 10 | 0.017 | [0.002, 0.033] |  | nan |  | nan |  | nan |  | nan |  | nan |
| delete / all target vs control | rankC | T-C within bin top3 | 10 | 0.030 | [0.008, 0.052] |  | nan |  | nan |  | nan |  | nan |  | nan |
| delete / all target vs control | rankC | T-C within bin top10 | 10 | 0.033 | [0.004, 0.064] |  | nan |  | nan |  | nan |  | nan |  | nan |
| delete / all target vs control | rankC | T-C within bin mean log10 rank | 10 | -0.103 | [-0.157, -0.051] |  | nan |  | nan |  | nan |  | nan |  | nan |
| delete / all target vs control | rankCN | target | 4337 | 11.000 | [10, 11] | 5.000 | [5, 5] | 24.000 | [22, 25] | 0.089 | [0.080, 0.098] | 0.191 | [0.179, 0.204] | 0.496 | [0.480, 0.512] |
| delete / all target vs control | rankCN | control | 2051 | 13.000 | [11, 13] | 5.000 | [5, 6] | 29.000 | [26, 32] | 0.078 | [0.066, 0.090] | 0.168 | [0.152, 0.185] | 0.455 | [0.431, 0.479] |
| delete / all target vs control | rankCN | T-C within bin top1 | 10 | 0.018 | [0.002, 0.035] |  | nan |  | nan |  | nan |  | nan |  | nan |
| delete / all target vs control | rankCN | T-C within bin top3 | 10 | 0.030 | [0.007, 0.054] |  | nan |  | nan |  | nan |  | nan |  | nan |
| delete / all target vs control | rankCN | T-C within bin top10 | 10 | 0.032 | [0.001, 0.064] |  | nan |  | nan |  | nan |  | nan |  | nan |
| delete / all target vs control | rankCN | T-C within bin mean log10 rank | 10 | -0.086 | [-0.128, -0.044] |  | nan |  | nan |  | nan |  | nan |  | nan |
| false_0 / all target vs control | rank_full | target | 4621 | 18.000 | [17, 19] | 7.000 | [6, 7] | 59.000 | [52, 65] | 0.042 | [0.036, 0.048] | 0.131 | [0.122, 0.141] | 0.352 | [0.339, 0.366] |
| false_0 / all target vs control | rank_full | control | 2220 | 17.000 | [16, 19] | 6.000 | [6, 7] | 71.000 | [59, 89] | 0.054 | [0.045, 0.063] | 0.146 | [0.132, 0.161] | 0.351 | [0.331, 0.371] |
| false_0 / all target vs control | rank_full | T-C within bin top1 | 10 | -0.006 | [-0.018, 0.007] |  | nan |  | nan |  | nan |  | nan |  | nan |
| false_0 / all target vs control | rank_full | T-C within bin top3 | 10 | 0.002 | [-0.019, 0.022] |  | nan |  | nan |  | nan |  | nan |  | nan |
| false_0 / all target vs control | rank_full | T-C within bin top10 | 10 | 0.031 | [0.003, 0.059] |  | nan |  | nan |  | nan |  | nan |  | nan |
| false_0 / all target vs control | rank_full | T-C within bin mean log10 rank | 10 | -0.052 | [-0.107, 0.002] |  | nan |  | nan |  | nan |  | nan |  | nan |
| false_0 / all target vs control | rankC | target | 4621 | 17.000 | [16, 17] | 7.000 | [6, 7] | 51.000 | [46, 56] | 0.043 | [0.037, 0.049] | 0.135 | [0.126, 0.145] | 0.366 | [0.352, 0.380] |
| false_0 / all target vs control | rankC | control | 2220 | 17.000 | [16, 18] | 6.000 | [6, 7] | 64.000 | [54, 78] | 0.054 | [0.045, 0.063] | 0.150 | [0.136, 0.165] | 0.359 | [0.339, 0.379] |
| false_0 / all target vs control | rankC | T-C within bin top1 | 10 | -0.005 | [-0.017, 0.008] |  | nan |  | nan |  | nan |  | nan |  | nan |
| false_0 / all target vs control | rankC | T-C within bin top3 | 10 | 0.000 | [-0.020, 0.020] |  | nan |  | nan |  | nan |  | nan |  | nan |
| false_0 / all target vs control | rankC | T-C within bin top10 | 10 | 0.031 | [0.003, 0.059] |  | nan |  | nan |  | nan |  | nan |  | nan |
| false_0 / all target vs control | rankC | T-C within bin mean log10 rank | 10 | -0.050 | [-0.100, -0.002] |  | nan |  | nan |  | nan |  | nan |  | nan |
| false_0 / all target vs control | rankCN | target | 4337 | 14.000 | [13, 14] | 6.000 | [5, 6] | 32.000 | [29, 34] | 0.048 | [0.042, 0.055] | 0.152 | [0.142, 0.163] | 0.415 | [0.401, 0.430] |
| false_0 / all target vs control | rankCN | control | 2051 | 14.000 | [13, 15] | 6.000 | [5, 6] | 34.000 | [30, 39] | 0.062 | [0.052, 0.072] | 0.164 | [0.149, 0.180] | 0.403 | [0.381, 0.424] |
| false_0 / all target vs control | rankCN | T-C within bin top1 | 10 | -0.006 | [-0.020, 0.008] |  | nan |  | nan |  | nan |  | nan |  | nan |
| false_0 / all target vs control | rankCN | T-C within bin top3 | 10 | 0.004 | [-0.019, 0.025] |  | nan |  | nan |  | nan |  | nan |  | nan |
| false_0 / all target vs control | rankCN | T-C within bin top10 | 10 | 0.036 | [0.008, 0.066] |  | nan |  | nan |  | nan |  | nan |  | nan |
| false_0 / all target vs control | rankCN | T-C within bin mean log10 rank | 10 | -0.038 | [-0.076, 0.000] |  | nan |  | nan |  | nan |  | nan |  | nan |

## Margin / flatness

| set | metric | group | n | mean | mean_ci | median | median_ci |
|---|---|---|---|---|---|---|---|
| true / all target vs control | margin | target | 4621 | -1.974 | [-2.030, -1.916] | -1.500 | [-1.562, -1.438] |
| true / all target vs control | margin | control | 2220 | -1.960 | [-2.048, -1.872] | -1.375 | [-1.438, -1.312] |
| true / all target vs control | margin | T-C within bin (mean) | 10 | 0.226 | [0.108, 0.343] |  | nan |
| true / all target vs control | Hn | target | 4621 | 0.626 | [0.622, 0.630] | 0.649 | [0.646, 0.653] |
| true / all target vs control | Hn | control | 2220 | 0.693 | [0.689, 0.697] | 0.703 | [0.698, 0.707] |
| true / all target vs control | Hn | T-C within bin (mean) | 10 | -0.030 | [-0.035, -0.025] |  | nan |
| true / all target vs control | effN | target | 4621 | 145 | [141.726, 147.617] | 121 | [118.142, 124.456] |
| true / all target vs control | effN | control | 2220 | 199 | [194.129, 202.727] | 181 | [173.708, 185.774] |
| true / all target vs control | effN | T-C within bin (mean) | 10 | -29.529 | [-35.509, -23.305] |  | nan |
| true / all target vs control | pgold_C | target | 4621 | 0.035 | [0.033, 0.038] | 0.016 | [0.015, 0.017] |
| true / all target vs control | pgold_C | control | 2220 | 0.020 | [0.019, 0.021] | 0.013 | [0.013, 0.014] |
| true / all target vs control | pgold_C | T-C within bin (mean) | 10 | 0.008 | [0.006, 0.010] |  | nan |
| true / all target vs control | p_top1_C | target | 4621 | 0.125 | [0.121, 0.129] | 0.074 | [0.072, 0.076] |
| true / all target vs control | p_top1_C | control | 2220 | 0.068 | [0.065, 0.070] | 0.056 | [0.054, 0.057] |
| true / all target vs control | p_top1_C | T-C within bin (mean) | 10 | 0.021 | [0.017, 0.025] |  | nan |
| true / all target vs control | massC | target | 4621 | 0.812 | [0.809, 0.814] | 0.816 | [0.813, 0.819] |
| true / all target vs control | massC | control | 2220 | 0.805 | [0.802, 0.808] | 0.808 | [0.805, 0.810] |
| true / all target vs control | massC | T-C within bin (mean) | 10 | 0.003 | [-0.000, 0.006] |  | nan |
| true / all target vs control / gold = initial | margin | target | 3693 | -1.430 | [-1.476, -1.383] | -1.188 | [-1.250, -1.188] |
| true / all target vs control / gold = initial | margin | control | 1633 | -1.153 | [-1.206, -1.101] | -1.000 | [-1.062, -0.938] |
| true / all target vs control / gold = initial | margin | T-C within bin (mean) | 10 | -0.050 | [-0.117, 0.017] |  | nan |
| true / all target vs control / gold = initial | Hn | target | 3693 | 0.619 | [0.615, 0.623] | 0.642 | [0.638, 0.646] |
| true / all target vs control / gold = initial | Hn | control | 1633 | 0.686 | [0.681, 0.690] | 0.692 | [0.686, 0.698] |
| true / all target vs control / gold = initial | Hn | T-C within bin (mean) | 10 | -0.029 | [-0.035, -0.023] |  | nan |
| true / all target vs control / gold = given-name token | margin | target | 928 | -4.138 | [-4.311, -3.955] | -3.875 | [-4.125, -3.688] |
| true / all target vs control / gold = given-name token | margin | control | 587 | -4.204 | [-4.388, -4.030] | -3.875 | [-4.219, -3.719] |
| true / all target vs control / gold = given-name token | margin | T-C within bin (mean) | 9 | 0.297 | [0.030, 0.543] |  | nan |
| true / all target vs control / gold = given-name token | Hn | target | 928 | 0.653 | [0.644, 0.662] | 0.678 | [0.671, 0.686] |
| true / all target vs control / gold = given-name token | Hn | control | 587 | 0.714 | [0.707, 0.721] | 0.728 | [0.720, 0.734] |
| true / all target vs control / gold = given-name token | Hn | T-C within bin (mean) | 9 | -0.026 | [-0.036, -0.016] |  | nan |
| true / R0 groups A vs B (first author unwritten) | margin | target | 4104 | -1.949 | [-2.007, -1.889] | -1.438 | [-1.500, -1.438] |
| true / R0 groups A vs B (first author unwritten) | margin | control | 2183 | -1.964 | [-2.050, -1.874] | -1.375 | [-1.438, -1.312] |
| true / R0 groups A vs B (first author unwritten) | margin | T-C within bin (mean) | 10 | 0.227 | [0.110, 0.346] |  | nan |
| true / R0 groups A vs B (first author unwritten) | Hn | target | 4104 | 0.640 | [0.636, 0.643] | 0.657 | [0.654, 0.661] |
| true / R0 groups A vs B (first author unwritten) | Hn | control | 2183 | 0.693 | [0.689, 0.697] | 0.704 | [0.698, 0.707] |
| true / R0 groups A vs B (first author unwritten) | Hn | T-C within bin (mean) | 10 | -0.027 | [-0.031, -0.021] |  | nan |
| true / R0 groups A vs B (first author unwritten) | effN | target | 4104 | 152 | [149.267, 155.410] | 129 | [125.361, 132.562] |
| true / R0 groups A vs B (first author unwritten) | effN | control | 2183 | 199 | [194.314, 203.073] | 181 | [173.708, 186.060] |
| true / R0 groups A vs B (first author unwritten) | effN | T-C within bin (mean) | 10 | -26.922 | [-32.879, -20.692] |  | nan |
| true / R0 groups A vs B (first author unwritten) | pgold_C | target | 4104 | 0.031 | [0.029, 0.033] | 0.016 | [0.015, 0.016] |
| true / R0 groups A vs B (first author unwritten) | pgold_C | control | 2183 | 0.020 | [0.019, 0.021] | 0.013 | [0.013, 0.014] |
| true / R0 groups A vs B (first author unwritten) | pgold_C | T-C within bin (mean) | 10 | 0.007 | [0.005, 0.009] |  | nan |
| true / R0 groups A vs B (first author unwritten) | p_top1_C | target | 4104 | 0.111 | [0.107, 0.115] | 0.071 | [0.069, 0.073] |
| true / R0 groups A vs B (first author unwritten) | p_top1_C | control | 2183 | 0.068 | [0.065, 0.070] | 0.056 | [0.054, 0.058] |
| true / R0 groups A vs B (first author unwritten) | p_top1_C | T-C within bin (mean) | 10 | 0.017 | [0.014, 0.021] |  | nan |
| true / R0 groups A vs B (first author unwritten) | massC | target | 4104 | 0.810 | [0.808, 0.813] | 0.813 | [0.811, 0.816] |
| true / R0 groups A vs B (first author unwritten) | massC | control | 2183 | 0.804 | [0.801, 0.807] | 0.807 | [0.804, 0.809] |
| true / R0 groups A vs B (first author unwritten) | massC | T-C within bin (mean) | 10 | 0.002 | [-0.001, 0.006] |  | nan |
| true / R0 groups A vs B (first author unwritten) / gold = initial | margin | target | 3275 | -1.384 | [-1.430, -1.337] | -1.188 | [-1.250, -1.125] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | margin | control | 1613 | -1.156 | [-1.208, -1.103] | -1.000 | [-1.062, -0.938] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | margin | T-C within bin (mean) | 10 | -0.043 | [-0.111, 0.024] |  | nan |
| true / R0 groups A vs B (first author unwritten) / gold = initial | Hn | target | 3275 | 0.634 | [0.630, 0.638] | 0.651 | [0.647, 0.655] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | Hn | control | 1613 | 0.686 | [0.681, 0.690] | 0.692 | [0.686, 0.699] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | Hn | T-C within bin (mean) | 10 | -0.025 | [-0.031, -0.019] |  | nan |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | margin | target | 829 | -4.181 | [-4.354, -3.998] | -3.938 | [-4.125, -3.750] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | margin | control | 570 | -4.250 | [-4.439, -4.076] | -4.000 | [-4.250, -3.781] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | margin | T-C within bin (mean) | 9 | 0.291 | [0.017, 0.541] |  | nan |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | Hn | target | 829 | 0.664 | [0.656, 0.672] | 0.685 | [0.677, 0.694] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | Hn | control | 570 | 0.714 | [0.707, 0.721] | 0.728 | [0.720, 0.734] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | Hn | T-C within bin (mean) | 9 | -0.024 | [-0.034, -0.014] |  | nan |
| true / 600 sample | margin | target | 300 | -1.887 | [-2.142, -1.651] | -1.250 | [-1.438, -1.062] |
| true / 600 sample | margin | control | 300 | -2.049 | [-2.280, -1.844] | -1.438 | [-1.688, -1.250] |
| true / 600 sample | margin | T-C within bin (mean) | 10 | 0.163 | [-0.155, 0.482] |  | nan |
| true / 600 sample | Hn | target | 300 | 0.658 | [0.646, 0.670] | 0.666 | [0.654, 0.677] |
| true / 600 sample | Hn | control | 300 | 0.693 | [0.682, 0.704] | 0.700 | [0.690, 0.713] |
| true / 600 sample | Hn | T-C within bin (mean) | 10 | -0.036 | [-0.051, -0.019] |  | nan |
| true / 600 sample | effN | target | 300 | 164 | [153.139, 176.538] | 137 | [126.017, 148.937] |
| true / 600 sample | effN | control | 300 | 205 | [192.051, 218.113] | 176 | [163.614, 194.696] |
| true / 600 sample | effN | T-C within bin (mean) | 10 | -40.318 | [-57.906, -22.690] |  | nan |
| true / 600 sample | pgold_C | target | 300 | 0.030 | [0.025, 0.035] | 0.018 | [0.015, 0.021] |
| true / 600 sample | pgold_C | control | 300 | 0.018 | [0.016, 0.021] | 0.013 | [0.010, 0.015] |
| true / 600 sample | pgold_C | T-C within bin (mean) | 10 | 0.011 | [0.006, 0.017] |  | nan |
| true / 600 sample | p_top1_C | target | 300 | 0.092 | [0.082, 0.103] | 0.068 | [0.064, 0.073] |
| true / 600 sample | p_top1_C | control | 300 | 0.071 | [0.064, 0.081] | 0.056 | [0.052, 0.058] |
| true / 600 sample | p_top1_C | T-C within bin (mean) | 10 | 0.021 | [0.007, 0.034] |  | nan |
| true / 600 sample | massC | target | 300 | 0.813 | [0.807, 0.820] | 0.812 | [0.802, 0.822] |
| true / 600 sample | massC | control | 300 | 0.808 | [0.801, 0.814] | 0.809 | [0.800, 0.816] |
| true / 600 sample | massC | T-C within bin (mean) | 10 | 0.006 | [-0.003, 0.015] |  | nan |
| true / 600 sample / gold = initial | margin | target | 236 | -1.175 | [-1.322, -1.034] | -1.000 | [-1.125, -0.875] |
| true / 600 sample / gold = initial | margin | control | 219 | -1.230 | [-1.371, -1.091] | -1.125 | [-1.250, -0.875] |
| true / 600 sample / gold = initial | margin | T-C within bin (mean) | 0 |  | [nan, nan] |  | nan |
| true / 600 sample / gold = initial | Hn | target | 236 | 0.652 | [0.637, 0.665] | 0.662 | [0.649, 0.674] |
| true / 600 sample / gold = initial | Hn | control | 219 | 0.689 | [0.676, 0.702] | 0.691 | [0.678, 0.711] |
| true / 600 sample / gold = initial | Hn | T-C within bin (mean) | 0 |  | [nan, nan] |  | nan |
| true / 600 sample / gold = given-name token | margin | target | 64 | -4.510 | [-5.269, -3.815] | -4.438 | [-4.938, -3.250] |
| true / 600 sample / gold = given-name token | margin | control | 81 | -4.263 | [-4.722, -3.840] | -4.000 | [-4.906, -3.406] |
| true / 600 sample / gold = given-name token | margin | T-C within bin (mean) | 0 |  | [nan, nan] |  | nan |
| true / 600 sample / gold = given-name token | Hn | target | 64 | 0.680 | [0.657, 0.703] | 0.681 | [0.659, 0.708] |
| true / 600 sample / gold = given-name token | Hn | control | 81 | 0.705 | [0.683, 0.725] | 0.726 | [0.698, 0.739] |
| true / 600 sample / gold = given-name token | Hn | T-C within bin (mean) | 0 |  | [nan, nan] |  | nan |
| delete / all target vs control | margin | target | 4621 | -1.291 | [-1.335, -1.247] | -0.750 | [-0.812, -0.750] |
| delete / all target vs control | margin | control | 2220 | -1.533 | [-1.610, -1.457] | -0.938 | [-1.000, -0.875] |
| delete / all target vs control | margin | T-C within bin (mean) | 10 | 0.226 | [0.125, 0.329] |  | nan |
| delete / all target vs control | Hn | target | 4621 | 0.804 | [0.803, 0.806] | 0.818 | [0.818, 0.821] |
| delete / all target vs control | Hn | control | 2220 | 0.796 | [0.793, 0.799] | 0.821 | [0.811, 0.824] |
| delete / all target vs control | Hn | T-C within bin (mean) | 10 | 0.009 | [0.006, 0.012] |  | nan |
| delete / all target vs control | effN | target | 4621 | 396 | [392.642, 399.246] | 422 | [421.733, 429.739] |
| delete / all target vs control | effN | control | 2220 | 384 | [378.572, 390.359] | 430 | [399.381, 440.996] |
| delete / all target vs control | effN | T-C within bin (mean) | 10 | 17.910 | [11.948, 24.552] |  | nan |
| delete / all target vs control | pgold_C | target | 4621 | 0.013 | [0.013, 0.013] | 0.012 | [0.012, 0.013] |
| delete / all target vs control | pgold_C | control | 2220 | 0.012 | [0.012, 0.013] | 0.012 | [0.011, 0.012] |
| delete / all target vs control | pgold_C | T-C within bin (mean) | 10 | 0.000 | [-0.000, 0.001] |  | nan |
| delete / all target vs control | p_top1_C | target | 4621 | 0.029 | [0.028, 0.030] | 0.026 | [0.025, 0.026] |
| delete / all target vs control | p_top1_C | control | 2220 | 0.033 | [0.031, 0.035] | 0.025 | [0.024, 0.027] |
| delete / all target vs control | p_top1_C | T-C within bin (mean) | 10 | -0.004 | [-0.006, -0.002] |  | nan |
| delete / all target vs control | massC | target | 4621 | 0.792 | [0.792, 0.792] | 0.794 | [0.794, 0.795] |
| delete / all target vs control | massC | control | 2220 | 0.791 | [0.790, 0.791] | 0.795 | [0.794, 0.795] |
| delete / all target vs control | massC | T-C within bin (mean) | 10 | 0.001 | [0.001, 0.002] |  | nan |
| false_0 / all target vs control | margin | target | 4621 | -2.635 | [-2.706, -2.563] | -1.812 | [-1.875, -1.750] |
| false_0 / all target vs control | margin | control | 2220 | -2.364 | [-2.474, -2.265] | -1.562 | [-1.625, -1.500] |
| false_0 / all target vs control | margin | T-C within bin (mean) | 10 | 0.090 | [-0.057, 0.235] |  | nan |
| false_0 / all target vs control | Hn | target | 4621 | 0.640 | [0.636, 0.644] | 0.665 | [0.661, 0.668] |
| false_0 / all target vs control | Hn | control | 2220 | 0.681 | [0.678, 0.685] | 0.689 | [0.684, 0.693] |
| false_0 / all target vs control | Hn | T-C within bin (mean) | 10 | -0.003 | [-0.008, 0.002] |  | nan |
| false_0 / all target vs control | effN | target | 4621 | 157 | [153.695, 159.966] | 136 | [132.013, 139.459] |
| false_0 / all target vs control | effN | control | 2220 | 185 | [181.110, 189.388] | 162 | [157.099, 167.935] |
| false_0 / all target vs control | effN | T-C within bin (mean) | 10 | -0.656 | [-6.312, 5.315] |  | nan |
| false_0 / all target vs control | pgold_C | target | 4621 | 0.019 | [0.018, 0.020] | 0.011 | [0.011, 0.012] |
| false_0 / all target vs control | pgold_C | control | 2220 | 0.018 | [0.017, 0.019] | 0.012 | [0.011, 0.012] |
| false_0 / all target vs control | pgold_C | T-C within bin (mean) | 10 | 0.001 | [-0.000, 0.002] |  | nan |
| false_0 / all target vs control | p_top1_C | target | 4621 | 0.115 | [0.111, 0.120] | 0.069 | [0.068, 0.071] |
| false_0 / all target vs control | p_top1_C | control | 2220 | 0.075 | [0.072, 0.078] | 0.058 | [0.057, 0.059] |
| false_0 / all target vs control | p_top1_C | T-C within bin (mean) | 10 | 0.004 | [-0.000, 0.007] |  | nan |
| false_0 / all target vs control | massC | target | 4621 | 0.812 | [0.810, 0.814] | 0.816 | [0.814, 0.818] |
| false_0 / all target vs control | massC | control | 2220 | 0.805 | [0.802, 0.807] | 0.806 | [0.802, 0.809] |
| false_0 / all target vs control | massC | T-C within bin (mean) | 10 | 0.004 | [0.001, 0.008] |  | nan |

## Competitor categories

| set | variable | group | n | category | share | ci |
|---|---|---|---|---|---|---|
| true / all target vs control | comp_cat | target | 4621 | another initial | 0.485 | [0.471, 0.500] |
| true / all target vs control | comp_cat | target | 4621 | co-author first token | 0.154 | [0.143, 0.165] |
| true / all target vs control | comp_cat | target | 4621 | common given-name token (>=20 cohort authors) | 0.114 | [0.105, 0.124] |
| true / all target vs control | comp_cat | target | 4621 | initial of the gold given name | 0.011 | [0.009, 0.014] |
| true / all target vs control | comp_cat | target | 4621 | name token with the gold first letter | 0.052 | [0.045, 0.058] |
| true / all target vs control | comp_cat | target | 4621 | own first author surname token | 0.022 | [0.018, 0.026] |
| true / all target vs control | comp_cat | target | 4621 | rarer cohort name token, other field | 0.067 | [0.060, 0.074] |
| true / all target vs control | comp_cat | target | 4621 | rarer cohort name token, same field | 0.095 | [0.086, 0.104] |
| true / all target vs control | comp_cat | control | 2220 | another initial | 0.650 | [0.628, 0.671] |
| true / all target vs control | comp_cat | control | 2220 | co-author first token | 0.095 | [0.083, 0.108] |
| true / all target vs control | comp_cat | control | 2220 | common given-name token (>=20 cohort authors) | 0.109 | [0.096, 0.123] |
| true / all target vs control | comp_cat | control | 2220 | initial of the gold given name | 0.014 | [0.009, 0.018] |
| true / all target vs control | comp_cat | control | 2220 | name token with the gold first letter | 0.016 | [0.011, 0.022] |
| true / all target vs control | comp_cat | control | 2220 | own first author surname token | 0.009 | [0.005, 0.013] |
| true / all target vs control | comp_cat | control | 2220 | rarer cohort name token, other field | 0.041 | [0.032, 0.049] |
| true / all target vs control | comp_cat | control | 2220 | rarer cohort name token, same field | 0.066 | [0.055, 0.076] |
| true / all target vs control | top1full_cat | target | 4234 | another initial | 0.465 | [0.450, 0.480] |
| true / all target vs control | top1full_cat | target | 4234 | co-author first token | 0.146 | [0.134, 0.157] |
| true / all target vs control | top1full_cat | target | 4234 | common given-name token (>=20 cohort authors) | 0.112 | [0.103, 0.121] |
| true / all target vs control | top1full_cat | target | 4234 | initial of the gold given name | 0.011 | [0.008, 0.014] |
| true / all target vs control | top1full_cat | target | 4234 | name token with the gold first letter | 0.045 | [0.039, 0.052] |
| true / all target vs control | top1full_cat | target | 4234 | non-name: other word | 0.040 | [0.034, 0.046] |
| true / all target vs control | top1full_cat | target | 4234 | non-name: punctuation/space | 0.007 | [0.005, 0.009] |
| true / all target vs control | top1full_cat | target | 4234 | own first author surname token | 0.021 | [0.016, 0.025] |
| true / all target vs control | top1full_cat | target | 4234 | rarer cohort name token, other field | 0.060 | [0.053, 0.068] |
| true / all target vs control | top1full_cat | target | 4234 | rarer cohort name token, same field | 0.093 | [0.084, 0.102] |
| true / all target vs control | top1full_cat | control | 2059 | another initial | 0.631 | [0.607, 0.652] |
| true / all target vs control | top1full_cat | control | 2059 | co-author first token | 0.095 | [0.083, 0.107] |
| true / all target vs control | top1full_cat | control | 2059 | common given-name token (>=20 cohort authors) | 0.114 | [0.100, 0.129] |
| true / all target vs control | top1full_cat | control | 2059 | initial of the gold given name | 0.015 | [0.010, 0.020] |
| true / all target vs control | top1full_cat | control | 2059 | name token with the gold first letter | 0.017 | [0.011, 0.022] |
| true / all target vs control | top1full_cat | control | 2059 | non-name: other word | 0.013 | [0.008, 0.018] |
| true / all target vs control | top1full_cat | control | 2059 | non-name: punctuation/space | 0.006 | [0.003, 0.009] |
| true / all target vs control | top1full_cat | control | 2059 | own first author surname token | 0.009 | [0.005, 0.013] |
| true / all target vs control | top1full_cat | control | 2059 | rarer cohort name token, other field | 0.038 | [0.030, 0.047] |
| true / all target vs control | top1full_cat | control | 2059 | rarer cohort name token, same field | 0.064 | [0.054, 0.075] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 1027 | another initial | 0.502 | [0.472, 0.535] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 1027 | co-author first token | 0.172 | [0.149, 0.196] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 1027 | common given-name token (>=20 cohort authors) | 0.069 | [0.054, 0.086] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 1027 | initial of the gold given name | 0.004 | [0.001, 0.008] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 1027 | name token with the gold first letter | 0.092 | [0.073, 0.111] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 1027 | non-name: other word | 0.042 | [0.030, 0.054] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 1027 | non-name: punctuation/space | 0.004 | [0.001, 0.008] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 1027 | own first author surname token | 0.022 | [0.014, 0.032] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 1027 | rarer cohort name token, other field | 0.045 | [0.033, 0.058] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 1027 | rarer cohort name token, same field | 0.048 | [0.035, 0.061] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 396 | another initial | 0.727 | [0.678, 0.772] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 396 | co-author first token | 0.109 | [0.078, 0.143] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 396 | common given-name token (>=20 cohort authors) | 0.045 | [0.026, 0.067] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 396 | initial of the gold given name | 0.003 | [0.000, 0.008] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 396 | name token with the gold first letter | 0.028 | [0.013, 0.045] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 396 | non-name: other word | 0.008 | [0.000, 0.017] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 396 | non-name: punctuation/space | 0.010 | [0.002, 0.020] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 396 | own first author surname token | 0.010 | [0.002, 0.022] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 396 | rarer cohort name token, other field | 0.015 | [0.005, 0.029] |
| true / all target vs control / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 396 | rarer cohort name token, same field | 0.045 | [0.026, 0.067] |
| true / all target vs control / gold = initial | comp_cat | target | 3693 | another initial | 0.495 | [0.479, 0.511] |
| true / all target vs control / gold = initial | comp_cat | target | 3693 | co-author first token | 0.159 | [0.146, 0.172] |
| true / all target vs control / gold = initial | comp_cat | target | 3693 | common given-name token (>=20 cohort authors) | 0.109 | [0.099, 0.120] |
| true / all target vs control / gold = initial | comp_cat | target | 3693 | name token with the gold first letter | 0.060 | [0.052, 0.067] |
| true / all target vs control / gold = initial | comp_cat | target | 3693 | own first author surname token | 0.023 | [0.018, 0.028] |
| true / all target vs control / gold = initial | comp_cat | target | 3693 | rarer cohort name token, other field | 0.066 | [0.058, 0.075] |
| true / all target vs control / gold = initial | comp_cat | target | 3693 | rarer cohort name token, same field | 0.089 | [0.079, 0.098] |
| true / all target vs control / gold = initial | comp_cat | control | 1633 | another initial | 0.666 | [0.640, 0.689] |
| true / all target vs control / gold = initial | comp_cat | control | 1633 | co-author first token | 0.099 | [0.085, 0.115] |
| true / all target vs control / gold = initial | comp_cat | control | 1633 | common given-name token (>=20 cohort authors) | 0.106 | [0.091, 0.122] |
| true / all target vs control / gold = initial | comp_cat | control | 1633 | name token with the gold first letter | 0.017 | [0.011, 0.024] |
| true / all target vs control / gold = initial | comp_cat | control | 1633 | own first author surname token | 0.009 | [0.005, 0.014] |
| true / all target vs control / gold = initial | comp_cat | control | 1633 | rarer cohort name token, other field | 0.040 | [0.031, 0.051] |
| true / all target vs control / gold = initial | comp_cat | control | 1633 | rarer cohort name token, same field | 0.062 | [0.050, 0.074] |
| true / all target vs control / gold = given-name token | comp_cat | target | 928 | another initial | 0.446 | [0.412, 0.478] |
| true / all target vs control / gold = given-name token | comp_cat | target | 928 | co-author first token | 0.133 | [0.112, 0.156] |
| true / all target vs control / gold = given-name token | comp_cat | target | 928 | common given-name token (>=20 cohort authors) | 0.135 | [0.114, 0.158] |
| true / all target vs control / gold = given-name token | comp_cat | target | 928 | initial of the gold given name | 0.057 | [0.043, 0.072] |
| true / all target vs control / gold = given-name token | comp_cat | target | 928 | name token with the gold first letter | 0.022 | [0.012, 0.031] |
| true / all target vs control / gold = given-name token | comp_cat | target | 928 | own first author surname token | 0.017 | [0.010, 0.026] |
| true / all target vs control / gold = given-name token | comp_cat | target | 928 | rarer cohort name token, other field | 0.070 | [0.055, 0.087] |
| true / all target vs control / gold = given-name token | comp_cat | target | 928 | rarer cohort name token, same field | 0.121 | [0.101, 0.141] |
| true / all target vs control / gold = given-name token | comp_cat | control | 587 | another initial | 0.606 | [0.567, 0.647] |
| true / all target vs control / gold = given-name token | comp_cat | control | 587 | co-author first token | 0.085 | [0.060, 0.109] |
| true / all target vs control / gold = given-name token | comp_cat | control | 587 | common given-name token (>=20 cohort authors) | 0.118 | [0.092, 0.147] |
| true / all target vs control / gold = given-name token | comp_cat | control | 587 | initial of the gold given name | 0.051 | [0.035, 0.070] |
| true / all target vs control / gold = given-name token | comp_cat | control | 587 | name token with the gold first letter | 0.014 | [0.005, 0.024] |
| true / all target vs control / gold = given-name token | comp_cat | control | 587 | own first author surname token | 0.009 | [0.002, 0.017] |
| true / all target vs control / gold = given-name token | comp_cat | control | 587 | rarer cohort name token, other field | 0.041 | [0.026, 0.059] |
| true / all target vs control / gold = given-name token | comp_cat | control | 587 | rarer cohort name token, same field | 0.077 | [0.056, 0.100] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | target | 4104 | another initial | 0.512 | [0.497, 0.528] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | target | 4104 | co-author first token | 0.145 | [0.134, 0.157] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | target | 4104 | common given-name token (>=20 cohort authors) | 0.117 | [0.108, 0.127] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | target | 4104 | initial of the gold given name | 0.011 | [0.008, 0.015] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | target | 4104 | name token with the gold first letter | 0.042 | [0.036, 0.048] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | target | 4104 | own first author surname token | 0.018 | [0.014, 0.022] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | target | 4104 | rarer cohort name token, other field | 0.064 | [0.057, 0.071] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | target | 4104 | rarer cohort name token, same field | 0.091 | [0.082, 0.099] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | control | 2183 | another initial | 0.651 | [0.629, 0.672] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | control | 2183 | co-author first token | 0.094 | [0.082, 0.107] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | control | 2183 | common given-name token (>=20 cohort authors) | 0.109 | [0.096, 0.124] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | control | 2183 | initial of the gold given name | 0.013 | [0.008, 0.018] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | control | 2183 | name token with the gold first letter | 0.016 | [0.011, 0.022] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | control | 2183 | own first author surname token | 0.009 | [0.005, 0.013] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | control | 2183 | rarer cohort name token, other field | 0.041 | [0.033, 0.050] |
| true / R0 groups A vs B (first author unwritten) | comp_cat | control | 2183 | rarer cohort name token, same field | 0.066 | [0.055, 0.077] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | target | 3775 | another initial | 0.492 | [0.477, 0.508] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | target | 3775 | co-author first token | 0.138 | [0.126, 0.149] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | target | 3775 | common given-name token (>=20 cohort authors) | 0.115 | [0.105, 0.125] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | target | 3775 | initial of the gold given name | 0.012 | [0.008, 0.015] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | target | 3775 | name token with the gold first letter | 0.037 | [0.031, 0.043] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | target | 3775 | non-name: other word | 0.033 | [0.027, 0.039] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | target | 3775 | non-name: punctuation/space | 0.007 | [0.004, 0.010] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | target | 3775 | own first author surname token | 0.017 | [0.014, 0.022] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | target | 3775 | rarer cohort name token, other field | 0.059 | [0.051, 0.066] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | target | 3775 | rarer cohort name token, same field | 0.090 | [0.081, 0.099] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | control | 2025 | another initial | 0.633 | [0.608, 0.654] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | control | 2025 | co-author first token | 0.093 | [0.081, 0.106] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | control | 2025 | common given-name token (>=20 cohort authors) | 0.114 | [0.100, 0.130] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | control | 2025 | initial of the gold given name | 0.014 | [0.009, 0.019] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | control | 2025 | name token with the gold first letter | 0.016 | [0.011, 0.022] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | control | 2025 | non-name: other word | 0.013 | [0.008, 0.018] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | control | 2025 | non-name: punctuation/space | 0.005 | [0.002, 0.008] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | control | 2025 | own first author surname token | 0.009 | [0.005, 0.013] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | control | 2025 | rarer cohort name token, other field | 0.039 | [0.030, 0.048] |
| true / R0 groups A vs B (first author unwritten) | top1full_cat | control | 2025 | rarer cohort name token, same field | 0.065 | [0.054, 0.076] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 890 | another initial | 0.542 | [0.509, 0.578] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 890 | co-author first token | 0.169 | [0.144, 0.193] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 890 | common given-name token (>=20 cohort authors) | 0.074 | [0.057, 0.092] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 890 | initial of the gold given name | 0.002 | [0.000, 0.006] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 890 | name token with the gold first letter | 0.072 | [0.053, 0.090] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 890 | non-name: other word | 0.033 | [0.021, 0.045] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 890 | non-name: punctuation/space | 0.003 | [0.000, 0.008] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 890 | own first author surname token | 0.022 | [0.013, 0.033] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 890 | rarer cohort name token, other field | 0.042 | [0.029, 0.055] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 890 | rarer cohort name token, same field | 0.042 | [0.029, 0.055] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 390 | another initial | 0.731 | [0.681, 0.776] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 390 | co-author first token | 0.108 | [0.077, 0.142] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 390 | common given-name token (>=20 cohort authors) | 0.044 | [0.024, 0.065] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 390 | initial of the gold given name | 0.003 | [0.000, 0.008] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 390 | name token with the gold first letter | 0.026 | [0.012, 0.042] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 390 | non-name: other word | 0.008 | [0.000, 0.018] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 390 | non-name: punctuation/space | 0.010 | [0.002, 0.020] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 390 | own first author surname token | 0.010 | [0.002, 0.022] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 390 | rarer cohort name token, other field | 0.015 | [0.005, 0.029] |
| true / R0 groups A vs B (first author unwritten) / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 390 | rarer cohort name token, same field | 0.046 | [0.027, 0.069] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | comp_cat | target | 3275 | another initial | 0.522 | [0.506, 0.540] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | comp_cat | target | 3275 | co-author first token | 0.151 | [0.138, 0.165] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | comp_cat | target | 3275 | common given-name token (>=20 cohort authors) | 0.113 | [0.102, 0.124] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | comp_cat | target | 3275 | name token with the gold first letter | 0.048 | [0.040, 0.055] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | comp_cat | target | 3275 | own first author surname token | 0.018 | [0.014, 0.023] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | comp_cat | target | 3275 | rarer cohort name token, other field | 0.063 | [0.055, 0.072] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | comp_cat | target | 3275 | rarer cohort name token, same field | 0.085 | [0.075, 0.094] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | comp_cat | control | 1613 | another initial | 0.666 | [0.640, 0.689] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | comp_cat | control | 1613 | co-author first token | 0.099 | [0.084, 0.115] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | comp_cat | control | 1613 | common given-name token (>=20 cohort authors) | 0.105 | [0.090, 0.121] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | comp_cat | control | 1613 | name token with the gold first letter | 0.017 | [0.011, 0.024] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | comp_cat | control | 1613 | own first author surname token | 0.009 | [0.005, 0.014] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | comp_cat | control | 1613 | rarer cohort name token, other field | 0.041 | [0.031, 0.051] |
| true / R0 groups A vs B (first author unwritten) / gold = initial | comp_cat | control | 1613 | rarer cohort name token, same field | 0.062 | [0.050, 0.074] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | target | 829 | another initial | 0.470 | [0.437, 0.504] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | target | 829 | co-author first token | 0.121 | [0.099, 0.143] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | target | 829 | common given-name token (>=20 cohort authors) | 0.134 | [0.112, 0.157] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | target | 829 | initial of the gold given name | 0.057 | [0.042, 0.073] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | target | 829 | name token with the gold first letter | 0.018 | [0.009, 0.028] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | target | 829 | own first author surname token | 0.018 | [0.010, 0.027] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | target | 829 | rarer cohort name token, other field | 0.068 | [0.051, 0.085] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | target | 829 | rarer cohort name token, same field | 0.115 | [0.094, 0.136] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | control | 570 | another initial | 0.609 | [0.568, 0.652] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | control | 570 | co-author first token | 0.081 | [0.057, 0.104] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | control | 570 | common given-name token (>=20 cohort authors) | 0.119 | [0.093, 0.149] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | control | 570 | initial of the gold given name | 0.049 | [0.033, 0.067] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | control | 570 | name token with the gold first letter | 0.014 | [0.005, 0.025] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | control | 570 | own first author surname token | 0.009 | [0.002, 0.017] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | control | 570 | rarer cohort name token, other field | 0.042 | [0.027, 0.060] |
| true / R0 groups A vs B (first author unwritten) / gold = given-name token | comp_cat | control | 570 | rarer cohort name token, same field | 0.077 | [0.056, 0.101] |
| true / 600 sample | comp_cat | target | 300 | another initial | 0.557 | [0.503, 0.613] |
| true / 600 sample | comp_cat | target | 300 | co-author first token | 0.187 | [0.142, 0.233] |
| true / 600 sample | comp_cat | target | 300 | common given-name token (>=20 cohort authors) | 0.083 | [0.054, 0.117] |
| true / 600 sample | comp_cat | target | 300 | initial of the gold given name | 0.007 | [0.000, 0.017] |
| true / 600 sample | comp_cat | target | 300 | name token with the gold first letter | 0.010 | [0.000, 0.022] |
| true / 600 sample | comp_cat | target | 300 | own first author surname token | 0.013 | [0.003, 0.027] |
| true / 600 sample | comp_cat | target | 300 | rarer cohort name token, other field | 0.053 | [0.030, 0.080] |
| true / 600 sample | comp_cat | target | 300 | rarer cohort name token, same field | 0.090 | [0.058, 0.126] |
| true / 600 sample | comp_cat | control | 300 | another initial | 0.683 | [0.632, 0.736] |
| true / 600 sample | comp_cat | control | 300 | co-author first token | 0.097 | [0.064, 0.131] |
| true / 600 sample | comp_cat | control | 300 | common given-name token (>=20 cohort authors) | 0.080 | [0.052, 0.111] |
| true / 600 sample | comp_cat | control | 300 | initial of the gold given name | 0.013 | [0.000, 0.027] |
| true / 600 sample | comp_cat | control | 300 | name token with the gold first letter | 0.007 | [0.000, 0.017] |
| true / 600 sample | comp_cat | control | 300 | own first author surname token | 0.007 | [0.000, 0.017] |
| true / 600 sample | comp_cat | control | 300 | rarer cohort name token, other field | 0.043 | [0.021, 0.067] |
| true / 600 sample | comp_cat | control | 300 | rarer cohort name token, same field | 0.070 | [0.042, 0.101] |
| true / 600 sample | top1full_cat | target | 273 | another initial | 0.542 | [0.483, 0.601] |
| true / 600 sample | top1full_cat | target | 273 | co-author first token | 0.176 | [0.131, 0.222] |
| true / 600 sample | top1full_cat | target | 273 | common given-name token (>=20 cohort authors) | 0.088 | [0.055, 0.124] |
| true / 600 sample | top1full_cat | target | 273 | initial of the gold given name | 0.007 | [0.000, 0.019] |
| true / 600 sample | top1full_cat | target | 273 | name token with the gold first letter | 0.011 | [0.000, 0.024] |
| true / 600 sample | top1full_cat | target | 273 | non-name: other word | 0.029 | [0.011, 0.051] |
| true / 600 sample | top1full_cat | target | 273 | non-name: punctuation/space | 0.000 | [0.000, 0.000] |
| true / 600 sample | top1full_cat | target | 273 | own first author surname token | 0.015 | [0.003, 0.030] |
| true / 600 sample | top1full_cat | target | 273 | rarer cohort name token, other field | 0.048 | [0.024, 0.074] |
| true / 600 sample | top1full_cat | target | 273 | rarer cohort name token, same field | 0.084 | [0.052, 0.120] |
| true / 600 sample | top1full_cat | control | 282 | another initial | 0.663 | [0.609, 0.718] |
| true / 600 sample | top1full_cat | control | 282 | co-author first token | 0.096 | [0.062, 0.131] |
| true / 600 sample | top1full_cat | control | 282 | common given-name token (>=20 cohort authors) | 0.085 | [0.055, 0.118] |
| true / 600 sample | top1full_cat | control | 282 | initial of the gold given name | 0.014 | [0.000, 0.029] |
| true / 600 sample | top1full_cat | control | 282 | name token with the gold first letter | 0.007 | [0.000, 0.018] |
| true / 600 sample | top1full_cat | control | 282 | non-name: other word | 0.004 | [0.000, 0.012] |
| true / 600 sample | top1full_cat | control | 282 | non-name: punctuation/space | 0.011 | [0.000, 0.024] |
| true / 600 sample | top1full_cat | control | 282 | own first author surname token | 0.007 | [0.000, 0.019] |
| true / 600 sample | top1full_cat | control | 282 | rarer cohort name token, other field | 0.043 | [0.020, 0.066] |
| true / 600 sample | top1full_cat | control | 282 | rarer cohort name token, same field | 0.071 | [0.042, 0.103] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 66 | another initial | 0.545 | [0.426, 0.656] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 66 | co-author first token | 0.227 | [0.133, 0.329] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 66 | common given-name token (>=20 cohort authors) | 0.091 | [0.029, 0.169] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 66 | name token with the gold first letter | 0.030 | [0.000, 0.081] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 66 | non-name: other word | 0.015 | [0.000, 0.051] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 66 | own first author surname token | 0.015 | [0.000, 0.050] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 66 | rarer cohort name token, other field | 0.045 | [0.000, 0.100] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | target | 66 | rarer cohort name token, same field | 0.030 | [0.000, 0.078] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 45 | another initial | 0.733 | [0.590, 0.854] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 45 | co-author first token | 0.111 | [0.024, 0.219] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 45 | common given-name token (>=20 cohort authors) | 0.044 | [0.000, 0.114] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 45 | name token with the gold first letter | 0.000 | [0.000, 0.000] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 45 | non-name: other word | 0.000 | [0.000, 0.000] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 45 | own first author surname token | 0.022 | [0.000, 0.071] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 45 | rarer cohort name token, other field | 0.022 | [0.000, 0.077] |
| true / 600 sample / gold rank 2-5 (decode-gap T3 definition) | top1full_cat | control | 45 | rarer cohort name token, same field | 0.067 | [0.000, 0.152] |
| true / 600 sample / gold = initial | comp_cat | target | 236 | another initial | 0.572 | [0.510, 0.635] |
| true / 600 sample / gold = initial | comp_cat | target | 236 | co-author first token | 0.212 | [0.159, 0.267] |
| true / 600 sample / gold = initial | comp_cat | target | 236 | common given-name token (>=20 cohort authors) | 0.068 | [0.037, 0.102] |
| true / 600 sample / gold = initial | comp_cat | target | 236 | name token with the gold first letter | 0.013 | [0.000, 0.028] |
| true / 600 sample / gold = initial | comp_cat | target | 236 | own first author surname token | 0.017 | [0.004, 0.035] |
| true / 600 sample / gold = initial | comp_cat | target | 236 | rarer cohort name token, other field | 0.047 | [0.021, 0.074] |
| true / 600 sample / gold = initial | comp_cat | target | 236 | rarer cohort name token, same field | 0.072 | [0.041, 0.108] |
| true / 600 sample / gold = initial | comp_cat | control | 219 | another initial | 0.685 | [0.624, 0.746] |
| true / 600 sample / gold = initial | comp_cat | control | 219 | co-author first token | 0.100 | [0.063, 0.141] |
| true / 600 sample / gold = initial | comp_cat | control | 219 | common given-name token (>=20 cohort authors) | 0.082 | [0.050, 0.118] |
| true / 600 sample / gold = initial | comp_cat | control | 219 | name token with the gold first letter | 0.009 | [0.000, 0.024] |
| true / 600 sample / gold = initial | comp_cat | control | 219 | own first author surname token | 0.009 | [0.000, 0.024] |
| true / 600 sample / gold = initial | comp_cat | control | 219 | rarer cohort name token, other field | 0.046 | [0.019, 0.075] |
| true / 600 sample / gold = initial | comp_cat | control | 219 | rarer cohort name token, same field | 0.068 | [0.036, 0.104] |
| true / 600 sample / gold = given-name token | comp_cat | target | 64 | another initial | 0.500 | [0.379, 0.625] |
| true / 600 sample / gold = given-name token | comp_cat | target | 64 | co-author first token | 0.094 | [0.031, 0.167] |
| true / 600 sample / gold = given-name token | comp_cat | target | 64 | common given-name token (>=20 cohort authors) | 0.141 | [0.058, 0.231] |
| true / 600 sample / gold = given-name token | comp_cat | target | 64 | initial of the gold given name | 0.031 | [0.000, 0.080] |
| true / 600 sample / gold = given-name token | comp_cat | target | 64 | rarer cohort name token, other field | 0.078 | [0.018, 0.155] |
| true / 600 sample / gold = given-name token | comp_cat | target | 64 | rarer cohort name token, same field | 0.156 | [0.070, 0.250] |
| true / 600 sample / gold = given-name token | comp_cat | control | 81 | another initial | 0.679 | [0.579, 0.779] |
| true / 600 sample / gold = given-name token | comp_cat | control | 81 | co-author first token | 0.086 | [0.029, 0.155] |
| true / 600 sample / gold = given-name token | comp_cat | control | 81 | common given-name token (>=20 cohort authors) | 0.074 | [0.024, 0.141] |
| true / 600 sample / gold = given-name token | comp_cat | control | 81 | initial of the gold given name | 0.049 | [0.000, 0.100] |
| true / 600 sample / gold = given-name token | comp_cat | control | 81 | rarer cohort name token, other field | 0.037 | [0.000, 0.083] |
| true / 600 sample / gold = given-name token | comp_cat | control | 81 | rarer cohort name token, same field | 0.074 | [0.022, 0.136] |

## Top competitor tokens (target, true, gold not rank 1 in C)

| competitor | n_target |
|---|---|
|  M | 942 |
|  A | 284 |
|  S | 278 |
|  R | 230 |
|  J | 186 |
|  David | 160 |
|  Y | 131 |
|  D | 125 |
|  T | 84 |
|  John | 77 |
|  C | 71 |
|  H | 59 |
|  K | 57 |
|  Sarah | 53 |
|  X | 50 |
|  V | 44 |
|  Robert | 43 |
|  James | 38 |
|  Li | 36 |
|  Thomas | 31 |
|  L | 31 |
|  Paul | 30 |
|  Peter | 30 |
|  B | 22 |
|  Jian | 21 |
|  Michael | 21 |
|  The | 21 |
|  I | 20 |
|  F | 19 |
|  Z | 19 |
