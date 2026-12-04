# How is the author answer generated, and at which gate does it fail? Generation battery G1–G6

EXPLORATORY: post hoc, not pre-registered. 2026-12-02.
- Reading rules were written before any data: `decision_rules_written_before_data.md`.
- Tables: `tables.md`; full numbers in `g*_*.csv` and `results.json`.
- Code: `~/jlens_work/13_stage13/genbattery.py` and `genbattery_analyze.py`.

**Data and positions.**
- Sample: the a18b 600-paper sample (300 target, 300 control; 30 + 30 per citation bin).
- Teacher-forced chain: Stage 10 prompt + A1 name tokens + ','.
- Positions:
  - **P0** = last prompt token. It predicts the A1 first token (74% of first tokens are initials).
  - **PS** = the position predicting the A1 surname-first token, after the true given name or initials.
  - **P2** = the ',' that predicts the A2 first token.
- Conditions: true, delete, false_0.

**Metric.**
- m = log10(1/rank) of the gold token (Stage 10 rank rule).
- TS (title-specific) = true − false_0.
- Statistics are for target papers unless stated otherwise.
- 95% team-bootstrap CIs (2,000 draws).
- T−C = target − control within citation bins.

**Jobs.**

| Job | What | Outcome |
|---|---|---|
| 12328492 | first trial | FAILED after 53 s (code error: the public J-lens has no L63; L63 now = identity, which equals the logit lens) |
| 12337545 | trial, shard 0 | COMPLETED |
| 12337656 | run 1: g1, g2, g4b | COMPLETED, 18 min |
| 12337657 | run 2: g3b, g5, g6x | COMPLETED, 12.5 min |
| 12338938 | analysis (CPU) | COMPLETED |

**GPU total ≈ 0.57 GPU-h** (budget 3).

## G1: trajectory (logit lens and Jacobian lens, all 64 layers)

**Output (L63).**

| Position | TS (m) | True − delete (m) | Rank-1, true vs false_0 | T−C of TS |
|---|---|---|---|---|
| P0 | +0.201 [0.139, 0.266] | only +0.076 [0.018, 0.135] | 8.4% vs 5.4% | +0.075 [−0.010, 0.162] (n.s.) |
| PS | +0.788 [0.663, 0.913] | +0.693 | 18.7% vs 2.3% | +0.487 [0.342, 0.627] |

**When the signal appears (l\*, logit lens).**
- PS: l\* = L48, but the values are tiny until L52 (+0.092). The signal grows at L56 (+0.345), L60 (+0.733) and L62 (+0.955).
- P0: l\* = L60 (L60 +0.177, L62 +0.279).
- The Jacobian lens gives l\*(PS) = L54 and l\*(P0) = L59.

**Reading (pre-written rule).**
- The signal reaches PS but does not reach P0 in usable size: the L63 ratio P0/PS = 0.25, below 1/3.
- l\*(PS) = 48 is "consistent with arrival" for the logit lens. For the J-lens (54) it falls between arrival and the late layers.

**Notes.**
- The visible rise is late (L54–L62) at both positions.
- What P0 has is mostly a penalty from the false title, not a boost from the true title: true − delete is small.

## G2: per-position put-back (true → false_0 at one layer)

R = Σ gain / Σ gap at each read position. The gap (true − false_0, m) is P0 0.203, PS 0.789, P2 0.083.

| Variant | L40 | L44 | L48 | L52 | L56 |
|---|---|---|---|---|---|
| tail, R_PS | 0.198 | 0.310 | 0.737 [0.680, 0.799] | 0.968 [0.949, 0.987] | 1.00 |
| tail, R_P0 | 0.277 | 0.441 | 0.681 | 0.982 [0.882, 1.096] | — |
| names only (after P0), R_PS | 0.092 | — | 0.539 | 0.917 [0.884, 0.948] | 1.00 |
| prompt tail only, R_PS | ≤ 0.07 at every layer | | | | ≈0 |

**Reading (pre-written rules).**
- The information is delivered to the name region and used at PS (R_PS ≥ 0.8 from L52).
- At the late layers, PS takes it from the name positions' own states. It does not re-read the prompt.
- P0 receives the same state on time (R_P0 0.98 at L52). But P0's gap is small, so P0 does not turn this state into a different first token.

## G3: routing

### (a) Attention mass, L44–L55, mean over heads

| Query position | Mass on title | Mass on position 0 (sink) |
|---|---|---|
| P0 | 0.076 | 0.70 |
| PS | 0.053 | 0.80 |

- PS − P0 = −0.023 [−0.025, −0.021]. Ratio 0.70 [0.67, 0.72].
- The strongest title heads (L48H37, L49H1, L50H20, L45H48) attend to the title from P0 about as much as, or more than, from PS.
- Reading: no difference in direct title reading. P0 is not starved of the title; if anything it looks more.

### (b) Edge blocking from layer l (loss fraction of TS at the read position)

| Block | From L40 | From L48 | From L52 / L56 |
|---|---|---|---|
| PS ← title | 0.059 [0.018, 0.098] | 0.044 | ≈0 |
| All name positions ← title (read at PS) | 0.122 [0.064, 0.177] | 0.089 | ≈0 |
| PS ← earlier name tokens | 0.049 [0.001, 0.102] | 0.021 | ≈0 |
| P0 ← title (read at P0) | 0.152 [−0.047, 0.336] (n.s.) | | |
| P2 ← title (read at P2) | 0.363 [0.146, 0.746] | | |

- Reading: PS gets the title information through earlier positions, not by reading the title directly late (< 10%).
- The rule for "via the given-name tokens" (≥ 50%) is not met.
- After L48–L52 no attention edge matters any more.

## G4: components

### (a) Direct logit attribution (DLA), TS, logit units

| Components | At PS | At P0 |
|---|---|---|
| Σ L50–L63 | +3.50 [2.97, 4.04] | +0.70 [0.46, 0.94] |
| MLPs L50–L63 | 0.95 of the PS sum | — |
| MLPs L57–L61 | +1.84 [1.51, 2.18] (share 0.53) | +0.50 [0.33, 0.66] (0.27 × PS) |
| MLPs L60, L61 (largest) | +0.49, +0.62 | — |
| Attention L50–L63 | +0.19 (5%) | — |

- Top heads: L62H39 (PS +0.086, P0 +0.042) and L63H22.
- Writers at PS (pre-written rule): MLP55–MLP63.
- "Silent at P0" holds for MLP55–59 and MLP61–63 (P0 value < 1/3 of PS); MLP60 is not silent.
- Reading (rule): the late MLPs write the paper-specific part at the surname position only.
- Note: "silent" is relative. P0 still receives about 1/4 of the PS write, the same ratio as the TS gap.

### (b) Single-position mean ablation, ΔTS in m

| Component | ΔTS at PS | ΔTS at P0 |
|---|---|---|
| MLP56 | +0.173 | +0.026 (n.s.) |
| MLP57 | +0.097 | +0.073 |
| MLP58 | +0.082 | +0.042 |
| MLP59 | +0.106 | +0.054 |
| MLP60 | +0.113 | +0.059 |
| MLP61 | +0.148 | +0.014 (n.s.) |
| MLP62 | +0.105 | +0.030 |
| MLP63 | +0.062 | −0.018 (n.s.) |
| Attention L56–L63 | \|ΔTS\| ≤ 0.012, none counts as a writer | at most +0.016 |

- At PS, each MLP removes 8–22% of TS (0.79). All of MLP56–MLP63 count as writers.
- Silent at P0: MLP56, 61, 62, 63.
- MLP57–60 also act at P0: relative to P0's own small gap (0.20) they are not small.
- Check: an ablation at PS leaves P0 exactly unchanged (1.0).

## G5: commitment (force the first token, then greedy)

Rate at which the first written name has the true A1 surname:

| Forced first token, title | Target | Control |
|---|---|---|
| True first token, true title | **0.171** | 0.030 |
| Model's top wrong first token, true title | **0.017** | 0.003 |
| True first token, false_0 title | 0.003 | — |
| True first token, deleted title | 0.003 | — |

- The model's own argmax at P0 is the true first token in only 6.7% of cases. 98% of the forced wrong tokens are cohort name first tokens.
- Wrong/true ratio 0.10 [0.02, 0.20]. T−C after the true first token +0.141 [0.093, 0.191]; after the wrong one +0.013 (n.s.).
- What follows a wrong first token:

| Written surname | Share |
|---|---|
| Cohort author consistent with the forced initial | 0.237 |
| Other cohort surname | 0.254 |
| Not in the data | 0.492 |

- Reading: the surname knowledge is conditional on the initial (≤ 0.2×).
- "Person-level completion" falls just under its 25% threshold (0.237).
- The surname also needs the true title: with the true initial but a false or deleted title it drops to 0.3%.

## G6: late-MLP neurons (L57–L61, 128,000 neurons, TS neuron DLA)

**Literal pre-written rule: "sparse".** The median number of top neurons reaching 50 / 80 / 90% of the net TS sum is 8 / 16.5 / 20 at PS (P0: 3 / 6 / 7).

**This rule is broken by cancellation.** The net sum is only 0.6% of the absolute mass (P0 0.4%), so a handful of positive neurons already "exceed" 50% of a tiny net value. Post hoc checks (not part of the rule):

| Measure | Neurons for 50% / 90% |
|---|---|
| Positive mass only | 3,870 / 23,578 |
| Absolute mass | 7,790 / 47,195 |

→ in substance **distributed**. The rule's verdict should not be quoted.

**Overlap of the top-200 neurons at PS (Jaccard).**

| Pairs | Jaccard |
|---|---|
| Same first author, same full name (169 pairs) | 0.057 |
| Same surname, different person (194 pairs) | 0.012 |
| Random | 0.003 |

- Same person − same surname (96 matched names): +0.036 [0.022, 0.054]. It is above 0 but below the pre-set 0.05.
- So by the rule this is not "author units". The script's label for this case reads "no shared units beyond chance"; the plain description is a small person-level overlap of about 11% of the top neurons (Jaccard 0.057).
- In the 600 sample, same surname vs random: 0.012 vs 0.003 (+0.009 [0.008, 0.010]).
- Caveat: two papers by the same person may also share topic.

## Gate by gate: where the signal is, where it is lost

| Gate | Where the signal is | Lost here? |
|---|---|---|
| A. Title read into the name region (L40–L52) | Title attention from P0 and PS is similar. The put-back state arrives at both on time: R_P0 / R_PS 0.68 / 0.74 at L48, 0.98 / 0.97 at L52. Direct title reads after L40 matter little (≤ 12%). | No |
| B. Paper-specific push at P0 (first token) | Late MLPs (L57–L62) write only about 1/4 of the PS amount: DLA 0.70 vs 3.50; MLP57–61 0.50 vs 1.84. TS at the output 0.20 (vs delete only +0.08), rank-1 8.4% vs 5.4% false; T−C n.s. | **Yes: weak.** The state is present but is converted into only a small first-token preference |
| C. Commitment of the first token | The argmax is the true first token in 6.7%. After a wrong initial the true surname follows in 1.7% (vs 17.1% after the true initial). | **Yes: decisive.** A wrong initial ends the retrieval; the surname is keyed to the initial |
| D. Paper-specific push at PS (surname) | TS 0.79 m, T−C +0.49, rank-1 18.7% vs 2.3%. Written by MLP54–63 (95% of TS-DLA; each single-position ablation costs 8–22%), from the name positions' own L48–L52 states, not from late title reads. | No (strong) |
| E. Surname written in generation | True initial + true title → true surname 17.1% (control 3.0%). False or deleted title → 0.3%. | Partly: still only 17% even when the initial is right |

**Overall reading (exploratory).**
- The paper information reaches the first-token position at the same time and through the same routes as the surname position.
- At the first token, however, the late MLPs turn it into only a small preference among initials.
- The model's surname retrieval is conditional on the initial already written.
- So the failure is decided at gate B → C: a weak paper-specific push at P0, followed by commitment to a wrong initial that cannot be recovered.
- Once the right initial is present, the same late-MLP machinery writes the surname strongly.

## Caveats
- **Status:** exploratory and post hoc. 600-paper sample, one prompt format, teacher forcing. PS assumes the true given name has been written.
- **Contrast:** false_0 is the only false title used, so TS here = true − false_0 (not the 5-title mean).
- **Tolerance warnings (WARN only, kept):**
  - P0 rank parity vs the stored first-token forward: exact 0.36–0.60, mean |Δlog10 rank| 0.011–0.024.
  - g3b explicit-mask baseline vs default causal run: equal ranks 0.30–0.73 (bf16 kernel). Losses are computed against the explicit-mask copy.
  - Attention recompute: relative error up to 0.028.
- **Metrics:** DLA freezes the final-norm scale and works on logits (not log-probs). Mean ablation uses the pooled mean over 600 papers × 3 conditions.
- **Rule pass at G1:** l\*(PS) passes on small early values. The substantive rise is L54–L62.
- **G5 parsing:** the a16 parser on greedy text. Apostrophes split surnames (e.g. "Terent'ev" → "ev"). A "consistent cohort author" can arise by chance with common surnames.
- **G6:** the pre-written k-rule gives a misleading "sparse" under cancellation (see G6). The same-person overlap may partly reflect shared topic.
