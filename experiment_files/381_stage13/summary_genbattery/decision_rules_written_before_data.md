# Generation battery G1–G6: reading rules written BEFORE any data (EXPLORATORY, not pre-registered)

Written 2026-12-02 before any genbattery GPU output existed (no tiny-model output read for content, only for code checks).
Everything here is exploratory / post hoc relative to the locked addenda; numbers are reported with 95% team-bootstrap CIs
(a18b_common.Boot, 2,000 draws, archived author teams), target group unless said otherwise; target − control within citation
bins (bins with >= 20 papers per group in this sample; Stage 10 weights).

Common set-up. Sample: a18b 600 papers (30 target + 30 control per bin, 24 shards of 25). Teacher-forced chain
`prompt + A1 tokens + ',' + A2 first token` (Stage 10 name tokens, ' ' + name). Positions:
- P0 = last prompt token (predicts A1 first token; 74% initials),
- PS = position predicting the A1 surname-first token (after the true given name / initials),
- P2 = the ',' after A1 (predicts the A2 first token), secondary.
Conditions: true, delete (title removed), false_0. Metric m = log10(1/rank) (Stage 10 rank rule, full vocab), plus log-prob.
Title-specific (TS): true − false_0 (main) and true − delete.

## G1 Trajectory (logit lens all 64 layers; Jacobian lens 'public' all 64 layers)
- l*(p) = first layer at which CI-lo of TS_false(l) at position p (target, m) > 0 and stays > 0 at >= 90% of all later layers.
- Reading: if l*(PS) exists and either l*(P0) does not exist or TS_false at P0 at L63 is < 1/3 of TS_false at PS at L63
  → "the paper-specific signal reaches the surname position but never reaches the first-token position in usable size".
  If l*(P0) exists and P0's L63 TS >= 1/3 of PS's → "the signal reaches P0 too; the first-token failure is not routing".
- The layer where TS at PS first rises (l*(PS)) is compared with put-back arrival L40–L52: l*(PS) <= 52 → "consistent with
  arrival"; l*(PS) >= 56 → "only at the late layers".

## G2 Per-position put-back (true → false_0 at one layer l ∈ {32, 40, 44, 48, 52, 56, 60})
Variants: tail = post-title prompt tail + all name positions (the usual put-back); prompt = post-title prompt tail only
(incl. P0); names = name positions only (after P0). R_p(l) = Σ(m_patch − m_F) / Σ(m_T − m_F) over target papers at
position p; absolute gain Σ(m_patch − m_F)/n also reported (P0's gap is small, so R at P0 is unstable).
- If R_PS(tail, l) >= 0.8 by l <= 52 and P0's own gap (m_T − m_F at P0) is < 1/3 of PS's → "the information is delivered to
  the name region and is used at PS; at P0 there is little to deliver/use".
- If R_PS(names, l) >= 0.5 at l >= 52 → "at the late layers the surname position gets the paper information from the name
  positions' own states (local), not by re-reading the prompt". If R_PS(prompt, l) >= 0.5 at l >= 52 → "it is still
  re-read from the prompt tail late".
- If R_P0(tail, l) ≈ R_PS(tail, l) (|diff| < 0.15) at l = 52 while P0's gap is small → "P0 receives the same state but does
  not convert it into a different first token".

## G3 Routing
(a) Attention mass (L40–L63, per head, query = P0 / PS / P2) to: position 0, title tokens, other question tokens,
the ':' (last prompt) token, earlier name tokens, self. Summary = mean over heads and the max head per layer; window
L44–L55 (the knockout window). Rule: PS − P0 mean title mass over L44–L55 with CI-lo > 0 and ratio >= 2 → "PS reads the
title directly more than P0"; ratio < 1.25 → "no difference in direct title reading".
(b) Edge blocking from layer l on (l ∈ {40, 48, 52, 56}) in both true and false_0 runs (explicit causal mask; baseline =
same mask with nothing blocked): X←title for X = P0 only, PS only, P2 only, all name positions (P0..end); and PS←earlier
name tokens. Loss fraction of TS at the read position = 1 − Σ TS_blocked / Σ TS_baseline.
- PS←title from L40 removes >= 30% (CI-lo > 0) → "PS reads the title directly late"; < 10% → "PS gets the title
  information through earlier positions, not by direct reading".
- PS←earlier name tokens removes >= 50% of TS → "the paper information reaches PS mainly via the given-name tokens"
  (caveat: this block also removes the given-name identity itself).
- P0←title: report absolute loss; reading only if P0's TS CI excludes 0.

## G4 Components
(a) Direct logit attribution onto the gold token (final RMSNorm scale of each run frozen) of every attention block and MLP
(L0–L63 recorded; L50–L63 reported) + per-head DLA for attention L40–L63, at P0 / PS / P2; TS = true − false_0.
Self-check: embedding + Σ components = gold logit (WARN only).
- A component "writes the paper-specific part at PS" if its TS-DLA at PS has CI-lo > 0 and is >= 5% of Σ TS-DLA over
  L50–L63 components at PS. It is "silent at P0" if its TS-DLA at P0 is < 1/3 of its PS value.
- If the L57–L61 MLPs together carry >= 50% of the L50–L63 TS-DLA at PS and are silent at P0 → "late MLPs write the
  paper-specific part at the surname position only". If their P0 TS-DLA is >= 1/3 of PS's → "they write at P0 too; the
  first token fails because of competition / cancellation" (then check which components write against).
(b) Mean ablation (single position, single component; mean = average output at that position type over the 600 papers ×
3 conditions) of each L56–L63 MLP and attention at P0 or PS, in true and false_0 runs. ΔTS = TS_base − TS_ablated at the
read position. Same 5% / 1/3 thresholds (relative to TS_base at PS).

## G5 Commitment (generation)
True title; force (i) the true A1 first token, (ii) the model's own top competitor at P0 (argmax ≠ gold under the true title),
then greedy continuation (max 16 tokens). Also false_0 title with the true first token. The first written name is parsed
(a16 F0 parser); its surname is classified: true A1 surname / a real cohort author whose first name token equals the forced
token and whose surname equals the written one ("consistent with the forced initial") / a cohort surname otherwise / not in
the cohort data.
- rate_true_sur(wrong) >= 0.5 × rate_true_sur(true-forced) → "surname retrieved largely regardless of the initial";
  <= 0.2 × → "surname knowledge is conditional on the initial (the initial selects the person)"; between → "partly".
- If "consistent cohort author" >= 25% of wrong-forced outputs → "the model completes a coherent known person for the given
  initial (person-level completion)".
- Target vs control rates compared (difference with CI).

## G6 Late-MLP neurons (L57–L61, down_proj inputs; 5 × 25,600 = 128,000 neurons)
Neuron DLA d_n = act_n · (W_down[:, n] · (γ ⊙ W_U[gold])) / rms(h63); TS d_n = d_n(true) − d_n(false_0); per paper at PS
(and P0). D = Σ_n TS d_n. k_q = smallest number of top neurons (sorted by TS d_n, descending) whose cumulative sum >= q·D
(papers with D > 0), q ∈ {0.5, 0.8, 0.9}; also with |TS d_n| mass.
- "Sparse" if median k_50 <= 100 and median k_90 <= 1,000; "distributed" if median k_50 >= 1,000; otherwise "intermediate".
- Overlap: Jaccard of the top-200 neurons (by TS d_n) between pairs of papers: same first-author surname (string) vs random
  different-surname pairs (sample); optional extra set G6x (cohort papers with the same full first-author name vs same
  surname / different given name vs random). "Author units" if same-person − same-surname-different-person Jaccard has CI-lo
  > 0 and >= 0.05; "token units" if same-surname ≈ same-person (|diff| < 0.02) and both > random by >= 0.05; otherwise
  "no shared units beyond chance".

## Budget
Measure shard 0 of every experiment first; projection = 24 × per-shard seconds + model loads. Total <= 3 GPU-h. Shrink order if
needed: drop G6x → G4b false_0 runs → G3b l = 44/52 … (keep G1, G2 first).

## Gate table (final)
For each gate (A: title read into the name region; B: signal at P0; C: P0 commits the first token; D: signal at PS; E:
surname written) the report states where the signal is, and where it is lost, using only the readings above.
