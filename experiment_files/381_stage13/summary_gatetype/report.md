# X1 — position gate or token-type gate? (EXPLORATORY; rules sha 1f4177f5…)

n = 600 papers (a40 sample); conditions true / false_0 / false_1; W = Σ L56–63 MLP push, true − false_0, fixed true-run scale.

**Primary (SF, surname first): R3 — partial / inconclusive.**
**Replication (CIT): R2 — gate = position: the first answer position is silent even for a surname.** SF vs CIT: partly consistent.

| quantity | stratum | n | est | 95% CI |
|---|---|---|---|---|
| W_SF(F) | all | 600 | +0.502 | [+0.274, +0.731] |
| W_SF(F) | target | 300 | +0.788 | [+0.455, +1.119] |
| W_SF(F) | control | 300 | +0.216 | [-0.073, +0.494] |
| W_SF(F) | initial_first | 429 | +0.431 | [+0.172, +0.700] |
| W_SF(F) | given_first | 171 | +0.679 | [+0.238, +1.072] |
| W_SF(F) | target − control (within bins) | 600 | +0.380 | [-0.094, +0.876] |
| W_SF(F) alt | all | 600 | +0.543 | [+0.323, +0.761] |
| W_SF(F) alt | target | 300 | +0.750 | [+0.436, +1.063] |
| W_SF(F) alt | control | 300 | +0.335 | [+0.070, +0.603] |
| W_SF(F) alt | initial_first | 429 | +0.431 | [+0.186, +0.674] |
| W_SF(F) alt | given_first | 171 | +0.822 | [+0.423, +1.188] |
| W_SF(F) alt | target − control (within bins) | 600 | +0.230 | [-0.192, +0.669] |
| gold_logit_SF(F) true | all | 600 | +7.327 | [+7.035, +7.627] |
| gold_logit_SF(F) true | target | 300 | +7.859 | [+7.487, +8.199] |
| gold_logit_SF(F) true | control | 300 | +6.795 | [+6.384, +7.210] |
| gold_logit_SF(F) true | initial_first | 429 | +7.107 | [+6.784, +7.428] |
| gold_logit_SF(F) true | given_first | 171 | +7.879 | [+7.326, +8.380] |
| log10rank_SF(F) true | all | 600 | +2.243 | [+2.161, +2.324] |
| log10rank_SF(F) true | target | 300 | +2.156 | [+2.055, +2.266] |
| log10rank_SF(F) true | control | 300 | +2.329 | [+2.210, +2.446] |
| log10rank_SF(F) true | initial_first | 429 | +2.275 | [+2.182, +2.370] |
| log10rank_SF(F) true | given_first | 171 | +2.161 | [+2.027, +2.304] |
| W_CIT(F) | all | 600 | +0.274 | [+0.051, +0.487] |
| W_CIT(F) | target | 300 | +0.455 | [+0.107, +0.801] |
| W_CIT(F) | control | 300 | +0.094 | [-0.171, +0.351] |
| W_CIT(F) | initial_first | 429 | +0.207 | [-0.043, +0.454] |
| W_CIT(F) | given_first | 171 | +0.443 | [+0.015, +0.848] |
| W_CIT(F) | target − control (within bins) | 600 | +0.279 | [-0.171, +0.727] |
| W_CIT(F) alt | all | 600 | +0.360 | [+0.166, +0.543] |
| W_CIT(F) alt | target | 300 | +0.525 | [+0.219, +0.818] |
| W_CIT(F) alt | control | 300 | +0.195 | [-0.053, +0.443] |
| W_CIT(F) alt | initial_first | 429 | +0.298 | [+0.072, +0.520] |
| W_CIT(F) alt | given_first | 171 | +0.517 | [+0.134, +0.877] |
| W_CIT(F) alt | target − control (within bins) | 600 | +0.176 | [-0.236, +0.586] |
| gold_logit_CIT(F) true | all | 600 | +13.546 | [+13.344, +13.758] |
| gold_logit_CIT(F) true | target | 300 | +13.987 | [+13.721, +14.249] |
| gold_logit_CIT(F) true | control | 300 | +13.106 | [+12.822, +13.392] |
| gold_logit_CIT(F) true | initial_first | 429 | +13.418 | [+13.200, +13.646] |
| gold_logit_CIT(F) true | given_first | 171 | +13.870 | [+13.468, +14.221] |
| log10rank_CIT(F) true | all | 600 | +1.437 | [+1.364, +1.504] |
| log10rank_CIT(F) true | target | 300 | +1.318 | [+1.233, +1.408] |
| log10rank_CIT(F) true | control | 300 | +1.555 | [+1.458, +1.652] |
| log10rank_CIT(F) true | initial_first | 429 | +1.465 | [+1.387, +1.541] |
| log10rank_CIT(F) true | given_first | 171 | +1.364 | [+1.248, +1.493] |
| W_SF(G) | all | 600 | -1.054 | [-1.386, -0.739] |
| W_SF(G) | target | 300 | -1.783 | [-2.356, -1.236] |
| W_SF(G) | control | 300 | -0.324 | [-0.654, -0.023] |
| W_SF(G) | initial_first | 429 | -1.655 | [-2.046, -1.299] |
| W_SF(G) | given_first | 171 | +0.454 | [-0.051, +0.897] |
| W_SF(G) | target − control (within bins) | 600 | -0.707 | [-1.379, -0.039] |
| W_chain(P0) | all | 600 | +0.115 | [-0.104, +0.320] |
| W_chain(P0) | target | 300 | +0.072 | [-0.247, +0.382] |
| W_chain(P0) | control | 300 | +0.158 | [-0.121, +0.441] |
| W_chain(P0) | initial_first | 429 | -0.138 | [-0.379, +0.097] |
| W_chain(P0) | given_first | 171 | +0.750 | [+0.273, +1.180] |
| W_chain(P0) | target − control (within bins) | 600 | +0.103 | [-0.402, +0.614] |
| W_chain(PS) | all | 600 | +1.512 | [+1.182, +1.828] |
| W_chain(PS) | target | 300 | +2.234 | [+1.761, +2.708] |
| W_chain(PS) | control | 300 | +0.789 | [+0.336, +1.210] |
| W_chain(PS) | initial_first | 429 | +1.669 | [+1.285, +2.044] |
| W_chain(PS) | given_first | 171 | +1.118 | [+0.466, +1.716] |
| W_chain(PS) | target − control (within bins) | 600 | +0.737 | [+0.021, +1.431] |
| W_SF(F) − W_chain(PS) | all | 600 | -1.010 | [-1.303, -0.705] |
| W_SF(F) − W_chain(PS) | target | 300 | -1.447 | [-1.860, -1.051] |
| W_SF(F) − W_chain(PS) | control | 300 | -0.573 | [-0.973, -0.123] |
| W_SF(F) − W_chain(PS) | initial_first | 429 | -1.238 | [-1.556, -0.900] |
| W_SF(F) − W_chain(PS) | given_first | 171 | -0.439 | [-1.101, +0.271] |
| W_SF(F) − W_chain(PS) | target − control (within bins) | 600 | -0.357 | [-0.995, +0.320] |
| W_SF(F) − W_chain(P0) | all | 600 | +0.387 | [+0.231, +0.542] |
| W_SF(F) − W_chain(P0) | target | 300 | +0.716 | [+0.449, +0.979] |
| W_SF(F) − W_chain(P0) | control | 300 | +0.059 | [-0.125, +0.243] |
| W_SF(F) − W_chain(P0) | initial_first | 429 | +0.569 | [+0.372, +0.767] |
| W_SF(F) − W_chain(P0) | given_first | 171 | -0.070 | [-0.344, +0.211] |
| W_SF(F) − W_chain(P0) | target − control (within bins) | 600 | +0.277 | [-0.053, +0.637] |
| W_CIT(F) − W_chain(PS) | all | 600 | -1.238 | [-1.552, -0.909] |
| W_CIT(F) − W_chain(PS) | target | 300 | -1.780 | [-2.226, -1.331] |
| W_CIT(F) − W_chain(PS) | control | 300 | -0.696 | [-1.135, -0.235] |
| W_CIT(F) − W_chain(PS) | initial_first | 429 | -1.462 | [-1.814, -1.099] |
| W_CIT(F) − W_chain(PS) | given_first | 171 | -0.675 | [-1.430, +0.076] |
| W_CIT(F) − W_chain(PS) | target − control (within bins) | 600 | -0.458 | [-1.227, +0.276] |
| W_CIT(F) − W_chain(P0) | all | 600 | +0.159 | [-0.062, +0.390] |
| W_CIT(F) − W_chain(P0) | target | 300 | +0.383 | [+0.047, +0.731] |
| W_CIT(F) − W_chain(P0) | control | 300 | -0.064 | [-0.350, +0.219] |
| W_CIT(F) − W_chain(P0) | initial_first | 429 | +0.345 | [+0.081, +0.606] |
| W_CIT(F) − W_chain(P0) | given_first | 171 | -0.306 | [-0.695, +0.153] |
| W_CIT(F) − W_chain(P0) | target − control (within bins) | 600 | +0.176 | [-0.344, +0.670] |

Checks (WARN only): DLA max ratio 0.126 (> 1 = WARN); skipped 0; tokenisation equal to full-text re-tokenisation: SF 600/600, CIT 600/600.
Name types (token 0 role): {'initial_first': 429, 'given_first': 171}.
Limits: teacher forcing; formats differ from the chain prompt in more than token order; direct effects only; exploratory.