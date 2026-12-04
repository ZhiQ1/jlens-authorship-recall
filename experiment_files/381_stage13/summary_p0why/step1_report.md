# Step 1 — why do the late MLPs not write at P0? (EXPLORATORY; target papers; team bootstrap 2,000)

## 1a MLP output projected on the gold-token direction (DLA, logit units), L56–L63

| pos | layer | raw_true | raw_lo | raw_hi | TS | TS_lo | TS_hi | TS_control |
|---|---|---|---|---|---|---|---|---|
| P0 | 56 | 0.110 | 0.076 | 0.142 | 0.020 | -0.026 | 0.063 | 0.017 |
| P0 | 57 | 0.110 | 0.064 | 0.156 | 0.041 | -0.010 | 0.093 | 0.010 |
| P0 | 58 | 0.423 | 0.376 | 0.470 | 0.053 | -0.006 | 0.113 | 0.058 |
| P0 | 59 | 0.481 | 0.422 | 0.540 | 0.064 | -0.002 | 0.133 | 0.013 |
| P0 | 60 | 0.629 | 0.554 | 0.705 | 0.190 | 0.092 | 0.289 | 0.025 |
| P0 | 61 | 0.867 | 0.804 | 0.935 | 0.147 | 0.061 | 0.230 | 0.048 |
| P0 | 62 | 3.337 | 3.224 | 3.453 | 0.131 | 0.028 | 0.240 | -0.008 |
| P0 | 63 | 1.080 | 0.908 | 1.247 | -0.069 | -0.240 | 0.100 | -0.092 |
| PS | 56 | 0.366 | 0.292 | 0.442 | 0.234 | 0.152 | 0.315 | 0.065 |
| PS | 57 | 0.304 | 0.216 | 0.388 | 0.229 | 0.139 | 0.325 | 0.100 |
| PS | 58 | 0.459 | 0.365 | 0.551 | 0.219 | 0.115 | 0.320 | 0.070 |
| PS | 59 | 0.441 | 0.343 | 0.546 | 0.281 | 0.176 | 0.386 | 0.051 |
| PS | 60 | 0.829 | 0.706 | 0.960 | 0.492 | 0.354 | 0.632 | 0.210 |
| PS | 61 | 1.158 | 1.028 | 1.298 | 0.621 | 0.464 | 0.782 | 0.109 |
| PS | 62 | 2.976 | 2.812 | 3.152 | 0.441 | 0.260 | 0.612 | 0.209 |
| PS | 63 | 2.790 | 2.595 | 2.976 | 0.354 | 0.166 | 0.541 | 0.094 |

Σ L56–63 TS: P0 +0.578 [+0.344, +0.814], PS +2.871 [+2.382, +3.352]; ratio P0/PS 0.20 [0.12, 0.29]
Σ L56–63 raw (true title): P0 +7.036, PS +9.322
P0 layers with TS < 0 (CI excl. 0): []; P0 negative/positive TS mass 0.069/0.647
Raw DLA < 0 (CI excl. 0): P0 [], PS []
**Reading (rule): silent at P0**

## 1b Neurons L57–L61 (stored at P0 and PS)

| layer | norm_ratio_P0_PS | nr_lo | nr_hi | jac_act_same | jac_act_rand | jac_dact_same | jac_dact_rand | jac_writer_same | jac_writer_rand | jac_act_diff | jad_lo | jad_hi | writers_act_ratio_P0_PS | war_lo | war_hi | writers_TSDLA_at_P0 | wP0_lo | wP0_hi | writers_TSDLA_at_PS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 57.000 | 0.989 | 0.964 | 1.014 | 0.139 | 0.012 | 0.146 | 0.012 | 0.051 | 0.007 | 0.126 | 0.118 | 0.134 | 0.526 | 0.503 | 0.548 | 0.131 | 0.097 | 0.164 | 4.781 |
| 58.000 | 0.963 | 0.938 | 0.989 | 0.104 | 0.011 | 0.102 | 0.010 | 0.039 | 0.007 | 0.093 | 0.087 | 0.100 | 0.458 | 0.438 | 0.478 | 0.130 | 0.090 | 0.174 | 5.412 |
| 59.000 | 0.974 | 0.948 | 1.001 | 0.083 | 0.012 | 0.076 | 0.009 | 0.032 | 0.007 | 0.071 | 0.066 | 0.077 | 0.418 | 0.398 | 0.439 | 0.121 | 0.089 | 0.155 | 6.145 |
| 60.000 | 0.972 | 0.944 | 0.999 | 0.069 | 0.017 | 0.057 | 0.009 | 0.026 | 0.007 | 0.052 | 0.047 | 0.057 | 0.383 | 0.366 | 0.401 | 0.135 | 0.098 | 0.177 | 7.337 |
| 61.000 | 0.981 | 0.960 | 1.001 | 0.073 | 0.027 | 0.057 | 0.017 | 0.028 | 0.009 | 0.046 | 0.041 | 0.051 | 0.388 | 0.372 | 0.403 | 0.152 | 0.120 | 0.188 | 8.099 |

Pooled ‖a‖ ratio P0/PS 0.98 [0.95, 1.00] → **comparably activated**
PS writers (top-200 by TS-DLA at PS, per layer): |a| at P0 / PS 0.43 [0.41, 0.45]; their TS-DLA at P0 +0.669 [+0.517, +0.830] vs at PS +31.773 [+30.557, +33.008] → **the PS writers are not switched on at P0**
Jaccard columns: same paper P0 vs PS against random-partner baseline (act = |a|; dact = |a_true − a_false0|; writer = top TS-DLA).

Limits: neurons only L57–L61; the gold token differs between positions (initial vs surname).

## 1b symmetric selection control (added after seeing 1b; not in the pre-written rules)
- writers@P0: |a| PS/P0: 0.45 [0.44, 0.47]
- writers@PS: |a| P0/PS: 0.43 [0.41, 0.45]

**Reading of the control:** the ratio is the same in both directions (0.45 vs 0.43). So the 0.43 is not a P0-specific deficit: each position uses its own set of strongly active neurons (top-|a| overlap 0.05–0.14 vs 0.01–0.03 random), and selecting on one position inflates that position's activation. The literal rule label "PS writers are not switched on at P0" should be read as "P0 and PS use largely different neuron sets with the same overall activation"; it is not evidence that P0's MLPs are switched off. The P0 deficit is in what P0's MLP output writes (1a: title-specific push ≈ 1/5 of PS), not in how strongly the MLPs fire.


## 1a re-check with final-norm scale fixed at the true run (added after the step 3 caveat)
- P0 own-norm (step 1a) target: +0.578 [+0.344, +0.814]
- P0 own-norm (step 1a) control: +0.072 [-0.129, +0.281]
- P0 fixed true-run norm target: +0.098 [-0.227, +0.438]
- P0 fixed true-run norm control: +0.153 [-0.111, +0.429]
- PS own-norm (step 1a) target: +2.871 [+2.382, +3.352]
- PS own-norm (step 1a) control: +0.907 [+0.597, +1.206]
- PS fixed true-run norm target: +2.271 [+1.706, +2.809]
- PS fixed true-run norm control: +0.811 [+0.444, +1.167]
- ratio P0/PS fixed norm (target): 0.04 [-0.12, 0.18]
