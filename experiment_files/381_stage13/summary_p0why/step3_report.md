# p0why step 3 — output-side intervention at P0 (EXPLORATORY; not pre-registered)

Rules written before data: step3_rules_written_before_data.md (sha256 a2df6dd6d1feccb0…, verified). n = 599 papers (299 target / 300 control). Intervention: position P0 only, MLP outputs L56–L63, prefill pass only. Secondary magnitude M = +2.293 logits (PS − P0 mean TS, target, g1). Team bootstrap 2,000.

## Results per arm (target papers; level and arm − none [95% CI]; T−C = within-bin target − control of arm − none)

| arm | m level | Δm vs none | rank-1 | Δrank-1 | first tok (gen) | Δfirst tok | full name | Δfull name | surname given first tok | added gold DLA D | Δ gold logit | T−C of Δm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | -1.161 | +0.000 [+0.000, +0.000] | 0.090 | +0.000 [+0.000, +0.000] | 0.077 | +0.000 [+0.000, +0.000] | 0.017 | +0.000 [+0.000, +0.000] | 0.130 (+0.000) | +0.000 | +0.000 | +0.000 [+0.000, +0.000] |
| own_b2 | -1.722 | -0.561 [-0.638, -0.486] | 0.033 | -0.057 [-0.092, -0.025] | 0.033 | -0.043 [-0.074, -0.015] | 0.010 | -0.007 [-0.017, +0.000] | 0.200 (+0.070) | +0.094 | -2.384 | -0.140 [-0.250, -0.040] |
| own_b3 | -2.718 | -1.557 [-1.697, -1.424] | 0.010 | -0.080 [-0.113, -0.051] | 0.010 | -0.067 [-0.096, -0.041] | 0.003 | -0.013 [-0.028, -0.003] | 0.000 (-0.130) | +0.187 | -4.874 | -0.425 [-0.612, -0.242] |
| own_b5 | -3.764 | -2.603 [-2.743, -2.460] | 0.003 | -0.087 [-0.122, -0.056] | 0.003 | -0.074 [-0.105, -0.046] | 0.000 | -0.017 [-0.034, -0.003] | 0.000 (-0.130) | +0.375 | -7.459 | -0.484 [-0.689, -0.279] |
| wrongdir_b2 | -1.668 | -0.507 [-0.593, -0.420] | 0.047 | -0.043 [-0.081, -0.007] | 0.047 | -0.030 [-0.064, +0.003] | 0.000 | -0.017 [-0.034, -0.003] | 0.000 (-0.130) | -0.187 | -2.269 | -0.185 [-0.297, -0.082] |
| wrongdir_b3 | -2.750 | -1.589 [-1.733, -1.440] | 0.003 | -0.087 [-0.123, -0.056] | 0.003 | -0.074 [-0.106, -0.045] | 0.000 | -0.017 [-0.034, -0.003] | 0.000 (-0.130) | -0.374 | -5.212 | -0.509 [-0.692, -0.334] |
| wrongdir_b5 | -3.919 | -2.758 [-2.906, -2.613] | 0.000 | -0.090 [-0.126, -0.060] | 0.000 | -0.077 [-0.109, -0.048] | 0.000 | -0.017 [-0.034, -0.003] | nan (+nan) | -0.748 | -8.184 | -0.620 [-0.811, -0.423] |
| rand_b2 | -1.506 | -0.346 [-0.419, -0.274] | 0.060 | -0.030 [-0.065, +0.003] | 0.054 | -0.023 [-0.059, +0.010] | 0.007 | -0.010 [-0.028, +0.007] | 0.125 (-0.005) | +0.067 | -1.737 | -0.122 [-0.213, -0.034] |
| rand_b3 | -2.492 | -1.331 [-1.458, -1.208] | 0.017 | -0.074 [-0.113, -0.038] | 0.017 | -0.060 [-0.096, -0.026] | 0.000 | -0.017 [-0.034, -0.003] | 0.000 (-0.130) | +0.134 | -4.372 | -0.349 [-0.510, -0.190] |
| rand_b5 | -3.871 | -2.710 [-2.833, -2.584] | 0.000 | -0.090 [-0.126, -0.060] | 0.000 | -0.077 [-0.109, -0.048] | 0.003 | -0.013 [-0.031, +0.000] | nan (+nan) | +0.268 | -7.519 | -0.316 [-0.494, -0.143] |
| sec_gold | -0.714 | +0.447 [+0.412, +0.483] | 0.271 | +0.181 [+0.140, +0.226] | 0.261 | +0.184 [+0.143, +0.231] | 0.040 | +0.023 [+0.009, +0.042] | 0.141 (+0.011) | +2.293 | +1.005 | -0.079 [-0.131, -0.028] |
| sec_wrongtok | -1.177 | -0.016 [-0.027, -0.006] | 0.017 | -0.074 [-0.105, -0.045] | 0.010 | -0.067 [-0.097, -0.040] | 0.007 | -0.010 [-0.022, +0.000] | 0.000 (-0.130) | +0.630 | +0.095 | -0.004 [-0.019, +0.010] |
| sec_rand | -1.160 | +0.001 [-0.005, +0.005] | 0.084 | -0.007 [-0.017, +0.000] | 0.074 | -0.003 [-0.016, +0.007] | 0.017 | +0.000 [+0.000, +0.000] | 0.136 (+0.006) | +0.001 | +0.006 | +0.003 [-0.004, +0.010] |

## Paired contrasts (target)

| contrast | outcome | est [95% CI] |
|---|---|---|
| own_b2-wrongdir_b2 | m | -0.054 [-0.150, +0.047] |
| own_b2-rand_b2 | m | -0.215 [-0.306, -0.127] |
| own_b3-wrongdir_b3 | m | +0.031 [-0.148, +0.194] |
| own_b3-rand_b3 | m | -0.227 [-0.363, -0.094] |
| own_b5-wrongdir_b5 | m | +0.155 [-0.022, +0.323] |
| own_b5-rand_b5 | m | +0.107 [-0.027, +0.250] |
| sec_gold-sec_wrongtok | m | +0.464 [+0.432, +0.496] |
| sec_gold-sec_rand | m | +0.447 [+0.411, +0.482] |
| own_b2-wrongdir_b2 | rank1 | -0.013 [-0.041, +0.016] |
| own_b2-rand_b2 | rank1 | -0.027 [-0.058, +0.000] |
| own_b3-wrongdir_b3 | rank1 | +0.007 [-0.007, +0.020] |
| own_b3-rand_b3 | rank1 | -0.007 [-0.027, +0.011] |
| own_b5-wrongdir_b5 | rank1 | +0.003 [+0.000, +0.010] |
| own_b5-rand_b5 | rank1 | +0.003 [+0.000, +0.010] |
| sec_gold-sec_wrongtok | rank1 | +0.254 [+0.206, +0.304] |
| sec_gold-sec_rand | rank1 | +0.187 [+0.146, +0.233] |
| own_b2-wrongdir_b2 | first_tok | -0.013 [-0.041, +0.016] |
| own_b2-rand_b2 | first_tok | -0.020 [-0.050, +0.007] |
| own_b3-wrongdir_b3 | first_tok | +0.007 [-0.007, +0.020] |
| own_b3-rand_b3 | first_tok | -0.007 [-0.027, +0.011] |
| own_b5-wrongdir_b5 | first_tok | +0.003 [+0.000, +0.010] |
| own_b5-rand_b5 | first_tok | +0.003 [+0.000, +0.010] |
| sec_gold-sec_wrongtok | first_tok | +0.251 [+0.202, +0.302] |
| sec_gold-sec_rand | first_tok | +0.187 [+0.145, +0.236] |
| own_b2-wrongdir_b2 | full_name | +0.010 [+0.000, +0.023] |
| own_b2-rand_b2 | full_name | +0.003 [-0.011, +0.018] |
| own_b3-wrongdir_b3 | full_name | +0.003 [+0.000, +0.011] |
| own_b3-rand_b3 | full_name | +0.003 [+0.000, +0.011] |
| own_b5-wrongdir_b5 | full_name | +0.000 [+0.000, +0.000] |
| own_b5-rand_b5 | full_name | -0.003 [-0.011, +0.000] |
| sec_gold-sec_wrongtok | full_name | +0.033 [+0.015, +0.055] |
| sec_gold-sec_rand | full_name | +0.023 [+0.009, +0.042] |

## Sanity rows (no intervention, target)

- false_0: first_tok 0.043; full_name 0.000; surname 0.000; m -1.359
- delete: first_tok 0.064; full_name 0.000; surname 0.000; m -1.239

## Rule verdicts

- Primary: **harmful** (works by β {2: False, 3: False, 5: False}; nonspecific {2: False, 3: False, 5: False}; best β 2; practical {'full_name': False, 'first_tok': False})
- Secondary works: **True**; clearly larger than primary: True (gap Δm +1.008 [+0.929, +1.092], ratio inf)

## Label-injection share (user rule; target)

| outcome | primary effect (β*) | secondary effect | D_p(β*) | D_s | primary rescaled to D_s | label-injection share | e_p (per unit D) β2/β3/β5 | e_s |
|---|---|---|---|---|---|---|---|---|
| m | -2.603 [-2.743, -2.460] (β*=5) | +0.447 [+0.412, +0.483] | +0.375 [-0.923, +1.722] | +2.293 [+2.293, +2.293] | -15.936 [-115.590, +159.641] | +36.625 [-366.499, +259.599] | -5.992 / -8.316 / -6.949 | +0.195 |
| rank1 | -0.087 [-0.122, -0.056] (β*=5) | +0.181 [+0.140, +0.226] | +0.375 [-0.923, +1.722] | +2.293 [+2.293, +2.293] | -0.532 [-3.697, +5.761] | +3.948 [-30.269, +22.431] | -0.607 / -0.429 / -0.232 | +0.079 |
| first_tok | -0.074 [-0.105, -0.046] (β*=5) | +0.184 [+0.143, +0.231] | +0.375 [-0.923, +1.722] | +2.293 [+2.293, +2.293] | -0.450 [-3.203, +4.803] | +3.449 [-25.081, +18.240] | -0.464 / -0.357 / -0.196 | +0.080 |
| full_name | -0.017 [-0.034, -0.003] (β*=5) | +0.023 [+0.009, +0.042] | +0.375 [-0.923, +1.722] | +2.293 [+2.293, +2.293] | -0.102 [-0.737, +0.944] | +5.373 [-41.488, +38.665] | -0.071 / -0.071 / -0.045 | +0.010 |

## Reading (pre-written rules)

- R4: primary harmful at every β (generic damage, output-side analogue of addendum 21); secondary works -> direction, not amount
- R5 (T−C of own_b2 − none, Δm): -0.140 [-0.250, -0.040] -> control gains more

## Checks (WARN only)

- shard 0: {"n_papers": 25, "partner_outside_group": [], "parity_clean_vs_g1_dlogit_share_le_0p5": 1.0, "parity_clean_vs_g1_mean_abs_dlog10": 0.009839526535535301, "none_batch13_vs_clean_mean_abs_dlog10": 0.013963719758290942, "prefix_maxdiff_max": 0.0, "firstgen_eq_argmax": 1.0, "hook_prefill_calls": [1], "sec_gold_D_mean": 2.2931721210479736, "M": 2.293172833292398}
- shard 1: {"n_papers": 25, "partner_outside_group": [], "parity_clean_vs_g1_dlogit_share_le_0p5": 1.0, "parity_clean_vs_g1_mean_abs_dlog10": 0.010178700418683038, "none_batch13_vs_clean_mean_abs_dlog10": 0.013688517817721547, "prefix_maxdiff_max": 0.0, "firstgen_eq_argmax": 0.9938461538461538, "hook_prefill_calls": [1], "sec_gold_D_mean": 2.293172597885132, "M": 2.293172833292398}
- shard 2: {"n_papers": 25, "partner_outside_group": [], "parity_clean_vs_g1_dlogit_share_le_0p5": 1.0, "parity_clean_vs_g1_mean_abs_dlog10": 0.0021548226402913874, "none_batch13_vs_clean_mean_abs_dlog10": 0.009544978269560498, "prefix_maxdiff_max": 0.0, "firstgen_eq_argmax": 1.0, "hook_prefill_calls": [1], "sec_gold_D_mean": 2.2931723594665527, "M": 2.293172833292398}
- … 24 shards

![effect vs beta](step3_effect_vs_beta.png)

Limits: exploratory, one sample / prompt format; β grid coarse; linearised DLA ignores the final-norm change; wrong-direction partner from the same shard; greedy only (16 tokens); the secondary arm uses the answer label by design and is a positive control, not a mechanism.
## Notes added after seeing the data (not part of the pre-written rules)
- **The user's label-injection rule does not apply.** That rule covers the case where the primary works and the secondary is clearly larger. Here the primary is harmful. D_p's CI includes 0 (+0.375 [−0.92, +1.72] at β=5), so the rules say the efficiencies e_p are not reported. The label-injection share in the table (+36.6, CI ±hundreds) has no meaning: it divides by a quantity whose CI includes 0. No part of the secondary effect is credited to P0's write-out. The secondary effect is reported on its own and is pure label injection by construction.
- **Why own Δ hurts:** the title-specific MLP difference has a large norm (‖d_l‖ ≈ 420–630 at L56–L62, ≈ 1,130 at L63). It points almost entirely away from the answer. Its projection on the gold direction, with the true run's norm held fixed, has mean +0.12 logits (median +0.40, sd 2.7). Adding (β−1)·d therefore mostly adds a large off-answer vector. own does no better than another paper's Δ at the same norm (CIs include 0) and is worse than random at β 2–3 (−0.22 m).
- **Gap to step 1a:** step 1a gave +0.58 for Σ TS-DLA, using each run's own final RMS. With the true run's RMS fixed it is +0.12. So much of step 1a's "title-specific MLP push at P0" may come from the difference in final-norm scale between the true and false_0 runs, not from MLP direction. Descriptive only.
- **Secondary arm, realised vs linearised:** the linearised added gold DLA is +2.29, but the realised change in gold logit is only +1.0. Final-norm and downstream changes absorb about half.
- **Secondary arm, generation:** the first token goes from 0.077 to 0.261 (target). The full name only goes from 0.017 to 0.040. Surname given a correct first token: 0.141 vs 0.130 (CI includes 0). Even when the label is supplied at P0, the next gate (the surname after the initial) stays closed.
- **WARN:** the first generated token differed from the TF argmax in 0.4 % of rows overall (worst shard 2.2 %: bf16, batch / KV cache). Kept.
