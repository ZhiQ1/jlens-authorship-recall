# Late layers L50–L63, batch 2 (3b path patching, 3c neuron clustering, Q4 transplant) — reading rules written BEFORE any data (EXPLORATORY)

Written 2026-12-03 by the helper, before any batch-2 run exists (no tiny, trial or real batch-2 number seen). User-approved exploratory
design (PROGRESS.md "[Stage 13 · latelayers]"). Not a locked test, no multiplicity correction. Every interval = author-team cluster
bootstrap, 2,000 draws (a18b_common.Boot, seed 47), 95 % percentile CI. This file is made read-only after writing; its sha256 is
checked by `13_stage13/late_b2.py` at every start. Code: `13_stage13/late_b2.py` (imports a18b_common, a40_writeout, late_b1
read-only; reuses batch-1 token sets / competitor sets in raw/latelayers_b1/config/ and the batch-1 metric function).

Overlap: the band-A ablate / resample / sign-flip conditions with all paths open belong to summary_bandAB and are not repeated.
3b here is path-specific only (sender → receiver-MLP-input edge); the one "all-paths" band-A row per position is kept only as the
denominator of the sender's total effect.

## 0. Data, positions, conditions
- Sample: a40 sample (`391_groups/config/prereg40_sample.parquet`): 300 target / 300 control (24 shards) + the 25 parity papers
  (shard 99; checks only, never analysed). Chain prompt, P0 / PS positions and gold tokens exactly as `genbattery.chain` (a40).
  Conditions: true, false_0 (patch source), delete (prior tokens; 3c title-presence contrast).
- Blocks: attention output and MLP output of layer l at position q. Band A = L52–56, band B = L57–61.
- Per paper forwards: delete (1 row), false_0 (1 row; records all L50–63 block outputs at P0 / PS and the L56–63 MLP intermediate
  activations), true-PS batch (66 rows, all patches at PS, row 0 clean), true-P0 batch (30 rows, all patches at P0, row 0 clean),
  false_0 transplant batch (8 rows, row 0 clean). All contrasts are within one batch (row k vs row 0), except denominators that
  use the separate false_0 forward (stated).
- Fixed scale s = final-norm rsqrt(mean h63² + eps) of the clean true row at q. u_gold = γ ⊙ W_U[gold_q].
  Identity direction u_id = u_gold − mean_{c ∈ comp_q} γ ⊙ W_U[c] (comp sets = batch-1 competitor sets: PS = surname-first
  tokens of the 49 set-ii candidates minus gold; P0 = TYPE(P0) minus gold).

## 1. 3b — path patching (PS primary, P0 contrast)
- Sender sets (title-specific write Δ_s = out_s(true) − out_s(false_0) at q, for each block s in the set):
  A_all = L52–56 attn + mlp; A_attn = L52–56 attn; A_mlp = L52–56 mlp; per layer L52, L53, L54, L55, L56 (attn + mlp) [PS only].
  A sender block reaches a receiver only if it lies strictly before that receiver's MLP input (receiver L56: the L56 MLP is not a
  sender; the L56 attention is).
- Receivers: the MLP input of L56, L57, L58, L59, L60, L61 (single), and J = all six at once.
- Path patch: receiver r's MLP input at q is recomputed as RMSNorm_r(h_mid_r − Σ_{s ∈ S, s before r} Δ_s) (h_mid_r = the row's own
  residual after the attention of layer r; RMSNorm re-implemented exactly as Qwen3RMSNorm). Nothing else is changed: the main
  residual stream keeps the true values, so the sender's change reaches only the receiver's MLP; the receiver's changed output then
  flows downstream normally. In J, each receiver input gets the sender edge; changes of earlier receivers flow along the stream.
- Extra rows per position: receiver-TE rows (receiver MLP output at q := its false_0 value; r = L56…L61 and J), one all-paths
  sender row (A_all outputs at q := false_0 values; sender total effect), one null row at PS (path patch with empty sender set;
  check only).
- Quantities (target group primary; row 0 = clean true):
  push_r = s · out_r · u_gold (fixed scale); idpush_r = s · out_r · u_id. For J: summed over L56–61.
  PE_push(S, r) = push_r(clean) − push_r(path-patched)  (positive = the sender's title write raises the receiver's gold push via
  the receiver's input). PE_id likewise. PE_final(S, r) = final gold logit(clean) − final gold logit(path-patched) (secondary: m).
  Receiver title-specific push TS_r = s · (out_r(true) − out_r(false_0)) · u_gold (false_0 output from the separate false_0 run).
  Receiver TE_final(r) = final gold logit(clean) − (receiver-TE row). share_push = mean PE_push / mean TS_r (ratio of means,
  bootstrap CI); share_final = mean PE_final / mean TE_final(r).
- Reading per receiver r (PS, sender A_all; target):
  B1 "band B reads band A's title write as input" if PE_push CI > 0 (i.e. path-patched minus clean push has CI < 0) AND
     share_push ≥ 0.30 (point estimate; its CI reported).
  B1-partial "reads band A's title write, but it explains < 30 % of the receiver's title-specific push" if PE_push CI > 0 and
     share_push < 0.30.
  B0 "no detectable input from band A's title write" if PE_push CI includes 0.
  B− "band A's title write lowers this receiver's push via its input" if PE_push CI < 0.
  Same labels for A_attn, A_mlp and per-layer senders (descriptive: which part of band A feeds which receiver). P0 rows get the
  same labels, marked "P0 contrast". Identity (PE_id) gets the same labels on the identity push ("reads band A for identity").
- Non-additivity (descriptive, no verdict): Σ_r single-receiver PE_final vs PE_final(J); Σ per-layer senders vs A_all (receiver J
  and each single receiver); PE_final(A_all, J) vs the all-paths sender TE.
- Target − control within bins (Stage 10 weights, ≥ 20 / group / bin) reported for PE_push(A_all, r) and PE_final; descriptive.

## 2. 3c — neuron clustering (L56–63 MLP intermediate activations = down_proj inputs)
- Recorded per paper at P0 and PS: activations a_i for true (clean row of the true-PS batch), false_0, delete; per-neuron read-out
  weights w_i·u for u ∈ {u_gold, u_comp-mean, u_prior-mean (deleted-run top-20 at q, gold removed), u_type-mean (TYPE(q) set)};
  scales s_true, s_false0, s_delete.
- Per paper, per neuron (fixed true scale s_true):
  TS-act = a_true − a_false0; pres-act = a_false0 − a_delete;
  TS-DLA_gold = TS-act · (w·u_gold) · s; TS-DLA_id = TS-act · (w·(u_gold − u_comp)) · s; TS-DLA_prior = TS-act · (w·u_prior) · s;
  TS-DLA_type = TS-act · (w·u_type) · s; pres-DLA_gold = pres-act · (w·u_gold) · s.
- Split against selection circularity: author teams are split by team-code parity into FIT (even) and EVAL (odd) halves.
  Candidate selection, standardisation and clustering use FIT papers only; every contribution / CI / reading uses EVAL papers only
  (full-sample values reported as secondary, marked selection-biased).
- Neuron groups (user instruction "treat L59–63 separately from L56–58/L60"): group I = L56, L57, L58, L60; group II = L59, L61,
  L62, L63. Clustered separately.
- Candidates (FIT, PS, all FIT papers): per layer the union of the top 400 neurons by |mean TS-DLA_gold|, top 400 by |mean
  TS-DLA_id| and top 400 by |mean pres-DLA_gold|.
- Features per candidate (FIT means): mean TS-act, mean pres-act, T − C of mean TS-act (simple group-mean difference), mean
  TS-DLA_gold, mean TS-DLA_id, mean TS-DLA_prior, mean TS-DLA_type, mean pres-DLA_gold. Each feature standardised across the
  group's candidates by its median / (1.4826 · MAD) and clipped to ±5.
- Method: k-means (scikit-learn, n_init = 20, seed 47). k ∈ {2, …, 8} chosen by the largest silhouette score (Euclidean, on a fixed
  random subsample of ≤ 5,000 candidates, seed 47); a k whose smallest cluster has < 2 % of the candidates is skipped (next best k).
- Descriptive cluster names (from the standardised centroid; first matching rule): "identity" if TS-DLA_id is the centroid's
  largest positive feature; "prior lift" if TS-DLA_prior is the largest positive feature; "name-type" if TS-DLA_type is;
  "title-presence / topic" if pres-act or pres-DLA_gold has the largest |value| and |TS-act| < |pres-act|; "gold writer" if
  TS-DLA_gold is; "anti" if the largest |value| feature is negative; else "mixed". Names are labels only.
- Per cluster (EVAL, target primary): size per layer; per-paper summed TS-DLA_gold and TS-DLA_id over the cluster's neurons
  (mean, CI; share of the summed TS-DLA_gold over all 25,600 × layers neurons of the group); within-bin T − C of both; the same
  sums at P0 (same neurons, P0 activations and P0 directions).
- Reading (user rule): a cluster is "identity-like" if its summed TS-DLA_gold CI > 0 (title-specific gold push) AND target >
  control: within-bin T − C of the summed TS-DLA_gold CI > 0. If T − C > 0 only as a point estimate: "identity-like (T − C not
  CI-supported)". A cluster whose summed TS-DLA_id CI > 0 but TS-DLA_gold CI includes 0 is described, no label.
  P0 vs PS: "PS-specific" if the cluster's PS summed TS-DLA_gold CI > 0 and its P0 value CI includes 0 or is < 1/3 of PS;
  "both positions" if both CI > 0 and P0 ≥ 1/3 PS.

## 3. Q4 — transplant into the false_0 run (PS)
- Arms (false_0 prompt; block outputs at PS := the true run's values at the true PS position, taken from the clean row of the
  true-PS batch): A = L52–56 attn + mlp; B = L57–61 attn + mlp; A+B = L52–61; all = L50–63; secondary A_mlp, B_mlp. One
  descriptive arm at P0: all L50–63 at P0 (read at P0; no verdict).
- R = (patched − false_0) / (true − false_0), ratio of target means (bootstrap CI), on the final gold logit (primary) and m
  (secondary); false_0 = clean row of the transplant batch, true = clean row of the true-PS batch. Control group R and
  R(target) − R(control) reported.
- Readings (gold logit, target; point estimates, CI reported; "CI-supported" if the lower CI bound ≥ 0.5):
  "band A sufficient" if R(A) ≥ 0.5; "band B sufficient" if R(B) ≥ 0.5 (both → "either band sufficient (redundant)");
  "both needed" if R(A) < 0.5 and R(B) < 0.5 but R(A+B) ≥ 0.5; "all L50–63 needed" if only R(all) ≥ 0.5;
  "late outputs at PS do not restore the title effect (it lives in the residual before L50 / other positions)" if R(all) < 0.5.
  m must agree (R_m ≥ 0.5 for the same arm) for a label to be called "supported"; otherwise "gold-logit only".

## 4. Checks (WARN only; numbers and thresholds kept; only code crashes stop GPU work)
- C1 parity: false_0 single-forward gold logit vs stored a40 false_0 gold logit, |Δ| ≤ 0.5 and rank equal on ≥ 0.95; clean true
  row vs a40 likewise (batched numerics, WARN expected as in batch 1).
- C2 null path row = clean row: |Δ final gold logit| ≤ 0.25 and |Δ push| ≤ 0.25 on ≥ 0.99 of papers.
- C3 receiver-TE rows: receiver push equals its false_0 push (|Δ| ≤ 0.25 + 0.02 |value|, ≥ 0.95).
- C4 causality: PS-batch rows leave the P0 gold logit equal to the clean row (≤ 0.25 on ≥ 0.99).
- C5 transplant batch clean row vs false_0 single forward: |Δ gold logit| ≤ 0.5 on ≥ 0.95.
- C6 neuron DLA sum: Σ_i a_i (w_i · u_gold) · s over a layer = that layer's MLP DLA (|Δ| ≤ 0.1 + 0.02 |value| on ≥ 0.95; true row).
- C7 tiny CPU full pipeline (random 64-layer model) incl. skip-if-done and analysis before the GPU trial; 1-shard trial (shard 99)
  + projection; total budget ≤ 1.0 GPU-h, else stop and report.

## 5. Limits stated up front
- Path patching uses false_0 values whose earlier context differs; Δ_s is "the title-specific part of the sender's output".
  The receiver input is a single position q; attention-mediated sender → receiver routes through other positions are not tested.
- 3c clusters depend on the candidate rule, features and k; names are descriptive; activations are teacher-forced chain prompts.
- Q4 copies outputs at one position only; the attention context of the false_0 run stays false.
- Exploratory; one false title; no deck / hypothesis-table change without the user.
