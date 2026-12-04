# Step 2 tables (EXPLORATORY)

## Prior subtraction (ranks within C)

| score | group | n | median_rankC | median_ci | share_le1 | le1_ci | share_le2 | le2_ci | share_le3 | le3_ci | share_le10 | le10_ci | median_margin | margin_ci |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| raw (true title) | target | 4621 | 12.000 | [11, 12] | 0.087 | [0.080, 0.096] | 0.156 | [0.146, 0.167] | 0.210 | [0.198, 0.222] | 0.471 | [0.457, 0.485] | -1.500 | [-1.56, -1.44] |
| raw (true title) | control | 2220 | 15.000 | [13, 16] | 0.073 | [0.063, 0.084] | 0.125 | [0.112, 0.139] | 0.173 | [0.158, 0.188] | 0.411 | [0.390, 0.434] | -1.375 | [-1.44, -1.31] |
| raw (true title) | T-C within bin share<=2 | 10 |  | nan |  | nan | 0.033 | [0.013, 0.052] |  | nan |  | nan |  | nan |
| true - per-paper deleted-title prior | target | 4621 | 201 | [193, 208] | 0.006 | [0.004, 0.009] | 0.012 | [0.009, 0.015] | 0.015 | [0.012, 0.019] | 0.042 | [0.036, 0.047] | -3.781 | [-3.84, -3.73] |
| true - per-paper deleted-title prior | control | 2220 | 293 | [274, 308] | 0.001 | [0.000, 0.002] | 0.001 | [0.000, 0.003] | 0.002 | [0.000, 0.004] | 0.009 | [0.005, 0.013] | -3.297 | [-3.37, -3.23] |
| true - per-paper deleted-title prior | T-C within bin share<=2 | 10 |  | nan |  | nan | 0.006 | [0.003, 0.009] |  | nan |  | nan |  | nan |
| true - cohort-mean deleted-title prior | target | 4621 | 204 | [196, 211] | 0.008 | [0.005, 0.010] | 0.013 | [0.010, 0.016] | 0.017 | [0.014, 0.021] | 0.047 | [0.041, 0.053] | -3.868 | [-3.93, -3.81] |
| true - cohort-mean deleted-title prior | control | 2220 | 272 | [251, 288] | 0.000 | [0.000, 0.001] | 0.002 | [0.000, 0.004] | 0.003 | [0.001, 0.005] | 0.015 | [0.010, 0.020] | -3.315 | [-3.39, -3.24] |
| true - cohort-mean deleted-title prior | T-C within bin share<=2 | 10 |  | nan |  | nan | 0.007 | [0.003, 0.011] |  | nan |  | nan |  | nan |
| true - log frequency prior | target | 4621 | 605 | [587, 624] | 0.005 | [0.003, 0.007] | 0.006 | [0.004, 0.009] | 0.009 | [0.006, 0.012] | 0.022 | [0.017, 0.026] | -5.897 | [-5.95, -5.85] |
| true - log frequency prior | control | 2220 | 801 | [778, 823] | 0.000 | [0.000, 0.001] | 0.001 | [0.000, 0.002] | 0.001 | [0.000, 0.002] | 0.004 | [0.001, 0.006] | -5.570 | [-5.63, -5.50] |
| true - log frequency prior | T-C within bin share<=2 | 10 |  | nan |  | nan | 0.003 | [0.000, 0.005] |  | nan |  | nan |  | nan |
| true - 0.5 x per-paper deleted prior | target | 4621 | 26.000 | [25, 28] | 0.037 | [0.031, 0.042] | 0.074 | [0.066, 0.082] | 0.105 | [0.096, 0.115] | 0.269 | [0.256, 0.281] | -1.953 | [-2.02, -1.91] |
| true - 0.5 x per-paper deleted prior | control | 2220 | 30.000 | [27, 34] | 0.032 | [0.026, 0.040] | 0.064 | [0.053, 0.073] | 0.096 | [0.084, 0.109] | 0.248 | [0.232, 0.267] | -1.531 | [-1.59, -1.45] |
| true - 0.5 x per-paper deleted prior | T-C within bin share<=2 | 10 |  | nan |  | nan | 0.012 | [-0.003, 0.027] |  | nan |  | nan |  | nan |
| reference: true - false_0 | target | 4621 | 621 | [601.975, 639] | 0.003 | [0.001, 0.004] | 0.005 | [0.003, 0.007] | 0.006 | [0.004, 0.009] | 0.016 | [0.013, 0.020] | -6.156 | [-6.25, -6.05] |
| reference: true - false_0 | control | 2220 | 741 | [713.95, 769] | 0.001 | [0.000, 0.002] | 0.003 | [0.001, 0.005] | 0.003 | [0.001, 0.005] | 0.008 | [0.004, 0.012] | -4.725 | [-4.84, -4.59] |
| reference: true - false_0 | T-C within bin share<=2 | 10 |  | nan |  | nan | 0.001 | [-0.002, 0.004] |  | nan |  | nan |  | nan |
| reference: deleted prior alone | target | 4621 | 12.000 | [11, 13] | 0.084 | [0.075, 0.092] | 0.135 | [0.126, 0.146] | 0.179 | [0.168, 0.191] | 0.465 | [0.450, 0.479] | -0.750 | [-0.81, -0.75] |
| reference: deleted prior alone | control | 2220 | 15.000 | [13, 16] | 0.072 | [0.061, 0.083] | 0.120 | [0.106, 0.134] | 0.155 | [0.140, 0.170] | 0.419 | [0.396, 0.442] | -0.938 | [-1.00, -0.88] |
| reference: deleted prior alone | T-C within bin share<=2 | 10 |  | nan |  | nan | 0.021 | [0.002, 0.041] |  | nan |  | nan |  | nan |
| reference: frequency prior alone | target | 4621 | 10.000 | [9, 10] | 0.078 | [0.070, 0.086] | 0.155 | [0.144, 0.165] | 0.225 | [0.214, 0.237] | 0.524 | [0.510, 0.540] | -0.855 | [-0.85, -0.81] |
| reference: frequency prior alone | control | 2220 | 11.000 | [10, 12] | 0.076 | [0.064, 0.088] | 0.154 | [0.139, 0.170] | 0.216 | [0.198, 0.234] | 0.477 | [0.454, 0.501] | -0.886 | [-0.97, -0.85] |
| reference: frequency prior alone | T-C within bin share<=2 | 10 |  | nan |  | nan | -0.005 | [-0.028, 0.016] |  | nan |  | nan |  | nan |

## Decoding-time correction (greedy first token within C; alpha by 2-fold team CV)

| prior | group | n | alpha_fold_values | base_full | base_full_ci | base_inC | base_inC_ci | corr_inC | corr_inC_ci | corr-base_inC | diff_ci |
|---|---|---|---|---|---|---|---|---|---|---|---|
| per-paper deleted prior | target | 4621 | [0.0] | 0.084 | [0.076, 0.092] | 0.083 | [0.075, 0.091] | 0.083 | [0.075, 0.091] | 0.000 | [0.000, 0.000] |
| per-paper deleted prior | control | 2220 | [0.0] | 0.073 | [0.062, 0.084] | 0.068 | [0.059, 0.079] | 0.068 | [0.059, 0.079] | 0.000 | [0.000, 0.000] |
| per-paper deleted prior | T-C within bin (corr-base) | 10 | nan |  | nan |  | nan |  | nan | 0.000 | [0.000, 0.000] |
| frequency prior | target | 4621 | [0.0] | 0.084 | [0.076, 0.092] | 0.083 | [0.075, 0.091] | 0.083 | [0.075, 0.091] | 0.000 | [0.000, 0.000] |
| frequency prior | control | 2220 | [0.0] | 0.073 | [0.062, 0.084] | 0.068 | [0.059, 0.079] | 0.068 | [0.059, 0.079] | 0.000 | [0.000, 0.000] |
| frequency prior | T-C within bin (corr-base) | 10 | nan |  | nan |  | nan |  | nan | 0.000 | [0.000, 0.000] |
