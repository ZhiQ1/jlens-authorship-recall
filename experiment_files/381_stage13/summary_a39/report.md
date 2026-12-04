# Addendum 39 (LOCKED) — surname-first formats and which name piece unlocks the other

Run 2026-12-02T16:14:20; prereg sha256 ebbde14317bb… (verified); sample sha256 d67741c76e8c…; shards done 25 (parity shard in); papers analysed 1200 (A 600, B 600); group labels = group_tight: True. Intervals: author-team cluster bootstrap 2000 draws (a18b_common.Boot, seed 39).

## 1. Confirmatory tests (Holm over 5, alpha 0.05, delta 0.05)

| test | quantity | estimate | 95% CI | Holm level | Holm-adj. CI | p | rejected | verdict |
|---|---|---|---|---|---|---|---|---|
| P1-S1 | Delta_fmt (target) | -0.022 | [-0.043, -0.002] | 0.0167 | [-0.047, +0.003] | 0.0430 | False | no effect (bounded) |
| P2-S1 | DiD target-control (9 bins) | -0.014 | [-0.041, +0.011] | 0.0500 | [-0.041, +0.011] | 0.2850 | False | no effect (bounded) |
| P1-S2 | Delta_fmt (target) | -0.027 | [-0.046, -0.008] | 0.0125 | [-0.052, -0.002] | 0.0110 | True | reversed |
| P2-S2 | DiD target-control (9 bins) | -0.019 | [-0.041, +0.003] | 0.0250 | [-0.046, +0.007] | 0.0940 | False | no effect (bounded) |
| P3 | a: r1(GS->I,true) - r1(U0 tok0,true) | b: a - same with deleted title (target) | a +0.356 / b +0.247 | [+0.313, +0.398] / [+0.195, +0.299] | 0.0100 | [+0.297, +0.412] / [+0.176, +0.316] | 0.0005 | True | supported |

## 2. Fabrication guard (target, greedy true title)

- S1: letter/empty head share 0.033 vs F0 first item 0.005 (change +0.028); Delta_fmt -0.022 -> not interpretable
- S2: letter/empty head share 0.322 vs F0 first item 0.005 (change +0.317); Delta_fmt -0.027 -> not interpretable

## 3. Readings (rules fixed in the addendum)

- Part 1: P1 not supported for either wording -> "a surname-first format does not unlock the author for recognised papers" (with the a16 F3 null: replicated with two new wordings).
- Part 2: P3 supported -> "given the surname, the title makes the given name/initial predictable: the surname carries the paper-specific key and the initial is derived from it".

## 4. Part 1 rates (greedy): true, chance, true - chance [95% CI], by group

| fmt | title | group | n | true | chance | true - chance | letter/empty |
|---|---|---|---|---|---|---|---|
| F0 | true | A | 600 | 0.042 | 0.000 | +0.042 [+0.026, +0.059] | 0.005 |
| F0 | true | B | 600 | 0.017 | 0.005 | +0.012 [+0.000, +0.024] | 0.002 |
| S1 | true | A | 600 | 0.025 | 0.005 | +0.020 [+0.007, +0.034] | 0.033 |
| S1 | true | B | 600 | 0.012 | 0.003 | +0.008 [+0.000, +0.019] | 0.023 |
| S1 | delete | A | 600 | 0.002 | 0.003 | -0.002 [-0.007, +0.003] | 0.000 |
| S1 | delete | B | 600 | 0.000 | 0.002 | -0.002 [-0.005, +0.000] | 0.000 |
| S1 | false_0 | A | 600 | 0.007 | 0.000 | +0.007 [+0.002, +0.014] | 0.018 |
| S1 | false_0 | B | 600 | 0.007 | 0.005 | +0.002 [-0.007, +0.010] | 0.033 |
| S2 | true | A | 600 | 0.018 | 0.003 | +0.015 [+0.003, +0.028] | 0.322 |
| S2 | true | B | 600 | 0.008 | 0.000 | +0.008 [+0.002, +0.016] | 0.330 |
| S2 | delete | A | 600 | 0.000 | 0.000 | +0.000 [+0.000, +0.000] | 0.415 |
| S2 | delete | B | 600 | 0.000 | 0.000 | +0.000 [+0.000, +0.000] | 0.442 |
| S2 | false_0 | A | 600 | 0.005 | 0.000 | +0.005 [+0.000, +0.012] | 0.323 |
| S2 | false_0 | B | 600 | 0.003 | 0.002 | +0.002 [-0.004, +0.007] | 0.328 |

## 5. Secondary (descriptive, no adjustment)

- S1 Delta_fmt vs F0 first position (target): -0.010 [-0.028, +0.009]
- S1 DiD vs F0 first position: -0.007 [-0.029, +0.015]
- S1 title specificity true - delete (target): +0.023 [+0.010, +0.037]
- S1 title specificity true - delete, T-C: +0.006 [-0.010, +0.021]
- S1 title specificity true - false_0 (target): +0.018 [+0.006, +0.031]
- S1 title specificity true - false_0, T-C: +0.007 [-0.008, +0.021]
- S2 Delta_fmt vs F0 first position (target): -0.015 [-0.033, +0.003]
- S2 DiD vs F0 first position: -0.012 [-0.031, +0.006]
- S2 title specificity true - delete (target): +0.018 [+0.008, +0.031]
- S2 title specificity true - delete, T-C: +0.004 [-0.007, +0.016]
- S2 title specificity true - false_0 (target): +0.013 [+0.002, +0.028]
- S2 title specificity true - false_0, T-C: +0.002 [-0.011, +0.016]
- sampling T0.7 pass@10 chance-corrected F0 group A (raw 0.130): +0.117 [+0.087, +0.150]
- sampling T0.7 mean per-sample rate F0 group A: +0.030 [+0.022, +0.039]
- sampling T0.7 pass@10 chance-corrected F0 group B (raw 0.075): +0.042 [+0.019, +0.068]
- sampling T0.7 mean per-sample rate F0 group B: +0.013 [+0.009, +0.017]
- sampling T0.7 pass@10 chance-corrected S1 group A (raw 0.075): +0.070 [+0.048, +0.093]
- sampling T0.7 mean per-sample rate S1 group A: +0.018 [+0.011, +0.024]
- sampling T0.7 pass@10 chance-corrected S1 group B (raw 0.032): +0.017 [+0.002, +0.033]
- sampling T0.7 mean per-sample rate S1 group B: +0.004 [+0.002, +0.006]
- sampling T0.7 pass@10 chance-corrected S2 group A (raw 0.043): +0.038 [+0.022, +0.057]
- sampling T0.7 mean per-sample rate S2 group A: +0.008 [+0.005, +0.013]
- sampling T0.7 pass@10 chance-corrected S2 group B (raw 0.013): +0.007 [-0.004, +0.018]
- sampling T0.7 mean per-sample rate S2 group B: +0.002 [+0.001, +0.003]
- sampling F0 full name anywhere pass@10 (target): +0.183 [+0.151, +0.222]
- sampling pass@10 S1 - F0 (target): -0.047 [-0.078, -0.017]
- sampling pass@10 S1 - F0, T-C: -0.017 [-0.055, +0.020]
- sampling pass@10 S2 - F0 (target): -0.078 [-0.109, -0.049]
- sampling pass@10 S2 - F0, T-C: -0.033 [-0.071, +0.002]
- r1 U0 first token | true | group A: +0.096 [+0.071, +0.120]
- r1 GS->I first given token | true | group A: +0.451 [+0.411, +0.492]
- r1 GI->S surname first token | true | group A: +0.185 [+0.154, +0.217]
- r1 S1-TF surname tok0 | true | group A: +0.078 [+0.057, +0.100]
- r1 S2-TF surname tok0 | true | group A: +0.012 [+0.003, +0.021]
- r1 U0 first token | true | group B: +0.068 [+0.048, +0.090]
- r1 GS->I first given token | true | group B: +0.219 [+0.184, +0.253]
- r1 GI->S surname first token | true | group B: +0.078 [+0.057, +0.101]
- r1 S1-TF surname tok0 | true | group B: +0.052 [+0.035, +0.070]
- r1 S2-TF surname tok0 | true | group B: +0.002 [+0.000, +0.005]
- r1 U0 first token | false_0 | group A: +0.045 [+0.030, +0.062]
- r1 GS->I first given token | false_0 | group A: +0.228 [+0.195, +0.263]
- r1 GI->S surname first token | false_0 | group A: +0.032 [+0.018, +0.047]
- r1 S1-TF surname tok0 | false_0 | group A: +0.030 [+0.017, +0.045]
- r1 S2-TF surname tok0 | false_0 | group A: +0.002 [+0.000, +0.005]
- r1 U0 first token | false_0 | group B: +0.065 [+0.046, +0.086]
- r1 GS->I first given token | false_0 | group B: +0.132 [+0.104, +0.159]
- r1 GI->S surname first token | false_0 | group B: +0.028 [+0.016, +0.042]
- r1 S1-TF surname tok0 | false_0 | group B: +0.037 [+0.022, +0.053]
- r1 S2-TF surname tok0 | false_0 | group B: +0.002 [+0.000, +0.005]
- r1 U0 first token | delete | group A: +0.114 [+0.088, +0.140]
- r1 GS->I first given token | delete | group A: +0.223 [+0.192, +0.257]
- r1 GI->S surname first token | delete | group A: +0.030 [+0.018, +0.045]
- r1 S1-TF surname tok0 | delete | group A: +0.003 [+0.000, +0.008]
- r1 S2-TF surname tok0 | delete | group A: +0.000 [+0.000, +0.000]
- r1 U0 first token | delete | group B: +0.073 [+0.053, +0.095]
- r1 GS->I first given token | delete | group B: +0.114 [+0.088, +0.140]
- r1 GI->S surname first token | delete | group B: +0.030 [+0.018, +0.044]
- r1 S1-TF surname tok0 | delete | group B: +0.000 [+0.000, +0.000]
- r1 S2-TF surname tok0 | delete | group B: +0.000 [+0.000, +0.000]
- P3b with false_0 instead of deleted (target): +0.173 [+0.124, +0.222]
- P3b with false_mean instead of deleted (target): +0.198 [+0.160, +0.239]
- P3a target - control (within bins): +0.165 [+0.109, +0.223]
- P3b target - control (within bins): +0.111 [+0.040, +0.180]
- P3a in control group: +0.150 [+0.115, +0.185]
- logprob P3a analogue (nats, target): +1.966 [+1.780, +2.147]
- logprob P3b analogue (nats, target): +0.477 [+0.298, +0.645]
- r1 GI->S minus S1-TF surname tok0, true (target): +0.107 [+0.073, +0.142]
- r1 GI->S minus S2-TF surname tok0, true (target): +0.173 [+0.142, +0.206]
- split initial_first: Delta_fmt S1 (target, n=430): -0.030 [-0.053, -0.010]
- split initial_first: Delta_fmt S2 (target, n=430): -0.030 [-0.052, -0.009]
- split initial_first: P3a (target): +0.474 [+0.423, +0.529]
- split initial_first: P3b (target): +0.330 [+0.261, +0.398]
- split given_first: Delta_fmt S1 (target, n=166): +0.000 [-0.047, +0.046]
- split given_first: Delta_fmt S2 (target, n=166): -0.018 [-0.057, +0.019]
- split given_first: P3a (target): +0.048 [+0.000, +0.096]
- split given_first: P3b (target): +0.030 [-0.017, +0.079]

## 6. Checks (WARN only)

- P3 eligible target papers: 596 of 600; GS first token = U0 first token share 1.0000
- shard 0: 159s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['0/2', '2/2', '2/2']
- shard 1: 159s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['1/2', '1/2', '1/2']
- shard 2: 162s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['1/2', '2/2', '0/2']
- shard 3: 161s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['1/2', '1/2', '1/2']
- shard 4: 163s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['2/2', '2/2', '0/2']
- shard 5: 161s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['2/2', '0/2', '1/2']
- shard 6: 158s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['1/2', '1/2', '0/2']
- shard 7: 158s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['1/2', '2/2', '1/2']
- shard 8: 158s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['0/2', '2/2', '1/2']
- shard 9: 160s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['0/2', '1/2', '2/2']
- shard 10: 159s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['1/2', '1/2', '1/2']
- shard 11: 159s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['1/2', '2/2', '0/2']
- shard 12: 158s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['0/2', '1/2', '1/2']
- shard 13: 159s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['1/2', '1/2', '2/2']
- shard 14: 160s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['1/2', '2/2', '1/2']
- shard 15: 156s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['1/2', '1/2', '1/2']
- shard 16: 157s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['0/2', '1/2', '1/2']
- shard 17: 159s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['1/2', '2/2', '1/2']
- shard 18: 160s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['2/2', '2/2', '2/2']
- shard 19: 159s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['1/2', '2/2', '1/2']
- shard 20: 156s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['0/2', '2/2', '0/2']
- shard 21: 156s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['1/2', '1/2', '2/2']
- shard 22: 156s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['1/2', '1/2', '1/2']
- shard 23: 159s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['1/2', '2/2', '1/2']
- shard 99: 35s; warns 0; U0 parity {"true": [1.0, "OK"], "false_0": [1.0, "OK"], "false_1": [1.0, "OK"], "false_2": [1.0, "OK"], "false_3": [1.0, "OK"], "false_4": [1.0, "OK"], "delete": [1.0, "OK"]}; batch-vs-single ['0/2', None, None]; F0 vs a16 {"n": 50, "exact_ids": 0.44, "first_sur_agree": 1.0, "any_full_agree": 1.0, "first_sur_rate_new": 0.02, "first_sur_rate_a16": 0.02, "status": "OK"}
