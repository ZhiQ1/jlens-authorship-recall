# Two-stage decoding (X4, twostage) - tables (EXPLORATORY)

Rules sha256 a9308a107ddace8bca21fa2af8a8c300c67f865c063a42de5a4e7fc2722a66f0. n target 921, control 921. Team bootstrap 2000 (seed 41); T-C = a41 equal-bin-weight within-bin.

## Recovery, full-name match (surname + first initial)

| metric | target true | control true | T-C true | target false_0 | control false_0 | T-C false_0 |
|---|---|---|---|---|---|---|
| greedy | 0.018 [0.010, 0.027] | 0.001 [0.000, 0.003] | +0.022 [0.010, 0.035] | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | -0.001 [-0.003, 0.000] |
| top1 | 0.030 [0.019, 0.042] | 0.001 [0.000, 0.003] | +0.033 [0.018, 0.047] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | +0.000 [0.000, 0.000] |
| top5 | 0.073 [0.056, 0.089] | 0.005 [0.001, 0.011] | +0.090 [0.063, 0.116] | 0.000 [0.000, 0.000] | 0.002 [0.000, 0.006] | -0.004 [-0.011, 0.000] |
| any10 | 0.087 [0.068, 0.105] | 0.015 [0.008, 0.024] | +0.088 [0.057, 0.118] | 0.000 [0.000, 0.000] | 0.004 [0.001, 0.009] | -0.006 [-0.014, -0.001] |
| top1_k5 | 0.027 [0.017, 0.038] | 0.001 [0.000, 0.003] | +0.026 [0.015, 0.039] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | +0.000 [0.000, 0.000] |
| any5 | 0.059 [0.044, 0.074] | 0.007 [0.002, 0.012] | +0.064 [0.040, 0.089] | 0.000 [0.000, 0.000] | 0.002 [0.000, 0.006] | -0.004 [-0.011, 0.000] |
| in_top5 | 0.311 [0.279, 0.343] | 0.227 [0.201, 0.255] | +0.094 [0.047, 0.139] | 0.212 [0.184, 0.240] | 0.195 [0.170, 0.222] | +0.021 [-0.023, 0.063] |
| in_top10 | 0.468 [0.436, 0.502] | 0.387 [0.356, 0.418] | +0.082 [0.030, 0.137] | 0.365 [0.332, 0.397] | 0.329 [0.300, 0.361] | +0.046 [-0.005, 0.094] |

| difference | group | estimate [95% CI] |
|---|---|---|
| top1 - greedy (true title) | target | +0.012 [+0.003, +0.021] |
| top5 - greedy (true title) | target | +0.054 [+0.040, +0.069] |
| any10 - greedy (true title) | target | +0.068 [+0.052, +0.086] |
| top1_k5 - greedy (true title) | target | +0.009 [+0.002, +0.016] |
| any5 - greedy (true title) | target | +0.040 [+0.028, +0.054] |
| greedy: true - false_0 | target | +0.018 [+0.010, +0.027] |
| top1: true - false_0 | target | +0.030 [+0.019, +0.042] |
| top5: true - false_0 | target | +0.073 [+0.056, +0.089] |
| any10: true - false_0 | target | +0.087 [+0.068, +0.105] |
| top1_k5: true - false_0 | target | +0.027 [+0.017, +0.038] |
| any5: true - false_0 | target | +0.059 [+0.044, +0.074] |
| growth of true - false_0: top1 vs greedy | target | +0.012 [+0.003, +0.021] |
| growth of true - false_0: top5 vs greedy | target | +0.054 [+0.040, +0.069] |
| growth of true - false_0: any10 vs greedy | target | +0.068 [+0.052, +0.086] |
| top1 - greedy (true title) | control | +0.000 [+0.000, +0.000] |
| top5 - greedy (true title) | control | +0.004 [+0.001, +0.009] |
| any10 - greedy (true title) | control | +0.014 [+0.007, +0.022] |
| top1_k5 - greedy (true title) | control | +0.000 [+0.000, +0.000] |
| any5 - greedy (true title) | control | +0.005 [+0.001, +0.011] |
| greedy: true - false_0 | control | +0.000 [-0.003, +0.003] |
| top1: true - false_0 | control | +0.001 [+0.000, +0.003] |
| top5: true - false_0 | control | +0.003 [-0.002, +0.009] |
| any10: true - false_0 | control | +0.011 [+0.003, +0.020] |
| top1_k5: true - false_0 | control | +0.001 [+0.000, +0.003] |
| any5: true - false_0 | control | +0.004 [-0.001, +0.010] |
| growth of true - false_0: top1 vs greedy | control | +0.001 [+0.000, +0.003] |
| growth of true - false_0: top5 vs greedy | control | +0.003 [-0.002, +0.009] |
| growth of true - false_0: any10 vs greedy | control | +0.011 [+0.003, +0.019] |
| top5 - greedy (true title) | T-C | +0.068 [+0.044, +0.093] |

## Recovery, surname-only match

| metric | target true | control true | T-C true | target false_0 | control false_0 | T-C false_0 |
|---|---|---|---|---|---|---|
| greedy | 0.031 [0.020, 0.043] | 0.011 [0.005, 0.018] | +0.027 [0.007, 0.048] | 0.000 [0.000, 0.000] | 0.003 [0.000, 0.007] | -0.003 [-0.007, 0.000] |
| top1 | 0.046 [0.031, 0.060] | 0.015 [0.008, 0.024] | +0.043 [0.018, 0.068] | 0.001 [0.000, 0.003] | 0.007 [0.001, 0.013] | -0.005 [-0.011, 0.000] |
| top5 | 0.103 [0.082, 0.123] | 0.038 [0.026, 0.051] | +0.099 [0.066, 0.130] | 0.002 [0.000, 0.006] | 0.016 [0.008, 0.025] | -0.015 [-0.025, -0.006] |
| any10 | 0.125 [0.102, 0.148] | 0.052 [0.038, 0.067] | +0.103 [0.066, 0.137] | 0.003 [0.000, 0.007] | 0.018 [0.010, 0.028] | -0.016 [-0.026, -0.006] |
| top1_k5 | 0.041 [0.028, 0.054] | 0.013 [0.006, 0.021] | +0.038 [0.015, 0.060] | 0.001 [0.000, 0.003] | 0.008 [0.002, 0.014] | -0.006 [-0.013, -0.001] |
| any5 | 0.089 [0.069, 0.109] | 0.034 [0.022, 0.046] | +0.073 [0.042, 0.103] | 0.003 [0.000, 0.007] | 0.013 [0.006, 0.021] | -0.011 [-0.021, -0.003] |

| difference | group | estimate [95% CI] |
|---|---|---|
| top1 - greedy (true title) | target | +0.014 [+0.003, +0.025] |
| top5 - greedy (true title) | target | +0.072 [+0.055, +0.088] |
| any10 - greedy (true title) | target | +0.093 [+0.075, +0.113] |
| top1_k5 - greedy (true title) | target | +0.010 [+0.000, +0.019] |
| any5 - greedy (true title) | target | +0.058 [+0.042, +0.073] |
| greedy: true - false_0 | target | +0.031 [+0.020, +0.043] |
| top1: true - false_0 | target | +0.045 [+0.029, +0.059] |
| top5: true - false_0 | target | +0.101 [+0.080, +0.121] |
| any10: true - false_0 | target | +0.122 [+0.099, +0.143] |
| top1_k5: true - false_0 | target | +0.040 [+0.027, +0.053] |
| any5: true - false_0 | target | +0.086 [+0.066, +0.104] |
| growth of true - false_0: top1 vs greedy | target | +0.013 [+0.002, +0.024] |
| growth of true - false_0: top5 vs greedy | target | +0.069 [+0.054, +0.086] |
| growth of true - false_0: any10 vs greedy | target | +0.090 [+0.072, +0.109] |
| top1 - greedy (true title) | control | +0.004 [-0.002, +0.012] |
| top5 - greedy (true title) | control | +0.027 [+0.017, +0.039] |
| any10 - greedy (true title) | control | +0.041 [+0.029, +0.055] |
| top1_k5 - greedy (true title) | control | +0.002 [-0.003, +0.008] |
| any5 - greedy (true title) | control | +0.023 [+0.013, +0.033] |
| greedy: true - false_0 | control | +0.008 [+0.001, +0.016] |
| top1: true - false_0 | control | +0.009 [+0.000, +0.019] |
| top5: true - false_0 | control | +0.022 [+0.009, +0.034] |
| any10: true - false_0 | control | +0.034 [+0.020, +0.047] |
| top1_k5: true - false_0 | control | +0.005 [-0.003, +0.015] |
| any5: true - false_0 | control | +0.021 [+0.009, +0.032] |
| growth of true - false_0: top1 vs greedy | control | +0.001 [-0.007, +0.011] |
| growth of true - false_0: top5 vs greedy | control | +0.014 [+0.002, +0.027] |
| growth of true - false_0: any10 vs greedy | control | +0.026 [+0.013, +0.040] |
| top5 - greedy (true title) | T-C | +0.072 [+0.044, +0.100] |

Reading (pre-written rule): **R1: the knowledge is retrievable when the initial gate is searched**

Checks: {"skipped": 0, "single_name_equal_mean": 0.8513513513513513, "single_tok_equal_mean": 0.7297297297297297, "single_argmax_equal_mean": 0.918918918918919, "distinct10_min": 1.0, "empty_candidates_share": 0.0016829533116178067, "group_eq_tight": true}

WARN single_name_equal_mean = 0.851 (threshold 1.0)
WARN single_argmax_equal_mean = 0.919 (threshold 1.0)
