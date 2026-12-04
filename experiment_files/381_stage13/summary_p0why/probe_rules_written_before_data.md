# p0why-probe: P0 vs PS layer-wise linear probe — reading rules (written BEFORE any real-model data)

Status: EXPLORATORY, post hoc, NOT pre-registered. Written 2026-12-02, before the residual dump job ran on the real model
and before any probe result existed (only the random tiny-model pipeline test had run). sha256 of this file is recorded in
`probe_rules_written_before_data.sha256` and in ~/jlens_work/PROGRESS.md.

## Question
Not "is the author information there" (per-position put-back already says it reaches both P0 and PS by L52, recovery 0.98/0.97),
but: **from which layer does P0 fall behind PS** in linearly decodable, title-dependent first-author information?

## Data
- a18b 600-paper sample (300 target, 300 control; 24 shards × 25), generation-battery teacher-forced chain
  (prompt + first author A1 tokens + ','), positions from `genbattery.chain` (imported unchanged):
  P0 = last prompt token (predicts A1 first token); PS = position predicting A1's surname-first token.
- Residual = block-l output (put-back convention), fp16, layers L44–L63 (L63 = final block, reported only as an anchor; all rules
  use L44–L62). Conditions: true title, false_0, delete (delete = descriptive only).
- Code: ~/jlens_work/13_stage13/p0ps_resid.py (dump), p0ps_probe.py (analysis).

## Probe
- Target representation (identical for P0 and PS): mean input embedding (model.embed_tokens rows, bf16 → fp32, read on CPU from
  the Qwen3-32B safetensors) over ALL tokens of the true first author's full name as tokenised in the chain (A1 tokens, incl.
  punctuation tokens of initials).
- Linear ridge regression residual → target vector, one probe per layer × position, **fitted on true-title rows only** and
  applied unchanged to the held-out rows of every condition (true / false_0 / delete). Features z-scored with training-fold
  mean/sd (sd floor 1e-3); targets centred on the training-fold mean. No PCA: exact ridge via SVD of the (≈480 × 5120) training
  matrix. Alpha from the grid 10^{1, 1.5, …, 7} chosen per (layer, position, outer fold) by inner leave-one-fold-out CV over the
  4 training folds (minimum held-out mean squared error).
- Cross-fitting: 5 outer folds = the archived team folds returned by `stage13_cpu.group_folds` on the cohort ids — the same call
  that defines the team ids of `a18b_common.Boot` (papers sharing any full author name are in one team, one fold).
- Scoring: cosine between (prediction − training target mean) and (candidate − training target mean); rank of the true author among
  50 candidates = 1 + number of distractors with a strictly higher score. Metrics per paper: top-1 (rank = 1) and reciprocal rank
  (RR; MRR = mean). Chance: top-1 0.02, MRR ≈ 0.090.
- Candidate sets (drawn once per paper, seed 20261202, identical across layers, positions and conditions):
  - (i) random: 49 distinct first authors of the other held-out-fold papers of the 600 sample.
  - (ii) **headline**, same given name: 49 distinct first authors drawn from the held-out pool = test-fold papers of the 600 ∪
    the 8,508 cohort papers outside the 600 (none of them seen in training), first preferring authors with exactly the same
    given-name token sequence (A1 tokens before the surname-first token; these are already in context at PS), then authors with the
    same first token, then random from the pool. Fill shares are reported. Pool restricted to cohort first authors that have a
    surname-first token at index ≥ 1 (same structure as the chain requirement).
  - In both sets, a candidate whose full token sequence equals the true author's or any training-fold first author's is excluded.
- Metric of interest TS = metric(true) − metric(false_0), per paper.

## Statistics
- Team bootstrap, 2,000 draws, `a18b_common.Boot(nb=2000, seed=18)`; one draw matrix shared by all estimates (paired contrasts).
- Reported per layer L44–L62 (+ L63 anchor), both positions, both candidate sets, both metrics: true, false_0, delete, TS;
  for target (mean), control (mean), and within-bin target − control (Boot.tc, min 20 per group and bin); PS − P0 paired.

## Definitions fixed in advance
- **L\*** ("P0 falls behind from layer L\*") = the first layer l in L44–L62 at which D(l) = TS_PS − TS_P0 (MRR, candidate set ii,
  target papers) > 0 with the 95% CI excluding 0, and the CI excludes 0 (lower bound > 0) at **every** later layer up to L62.
  If no such layer exists: "never apart".
- Secondary (descriptive, same rule): L\* for top-1; for set (i); for control; for target − control; for the true-condition metric
  instead of TS.
- **L90** per curve = first layer in L44–L62 at which the estimate reaches ≥ 90% of that curve's own maximum over L44–L62
  (curves: TS-MRR set ii target, P0 and PS; true-condition chance-corrected MRR (MRR − 0.090) set ii target, P0 and PS).
  n/a if the curve's maximum is ≤ 0.

## Reading rules (applied in this order)
- **R0 inconclusive (probe insensitive)**: if TS (MRR, set ii, target) has CI including 0 at every layer L44–L62 at BOTH
  positions, the probe cannot see the title-dependent signal → no reading about P0 vs PS (do not use R4).
- **R1 late divergence**: L\* ≥ 54 → curves together through ~L53 and PS pulls ahead only in the late layers → consistent with the
  late MLPs writing paper-specific signal at PS (G4a DLA ≈ 4× at PS).
- **R2 early divergence**: L\* ≤ 48 → apart already at L44–L48 → the P0/PS difference predates the late MLPs; the late-MLP DLA
  asymmetry is not where it starts.
- **R3 intermediate**: 49 ≤ L\* ≤ 53 → divergence coincides with the arrival band (put-back L50–L52) → the information arrives
  at PS in more readable form than at P0, before the late MLPs.
- **R4 never apart**: no L\* and R0 not triggered → title-dependent author info is about as linearly readable at P0 as at PS
  through L62 → present at P0 but not written out to the logits (a write-out, not a read-in, difference).
- **R5 P0 ahead (unexpected)**: if −D(l) > 0 with CI excluding 0 at ≥ 3 consecutive layers, report it prominently.
- Supporting checks (reported, do not change the verdict): control TS should be ≈ 0 (CI includes 0) at most layers; target − control
  of TS should have the same sign as target TS; set (i) is expected to favour PS at every layer (given name in context).
- Predicted reading before data: R1 or R3 (we expected PS to pull ahead between ~L50 and ~L56); R4 would be the surprise.

## Caveats fixed in advance
- Exploratory; one sample (600 papers, 5 folds ≈ 480 training rows per fit, high-dimensional ridge); linear decodability ≠ use
  by the model; true-trained probe applied to false_0 rows is off-distribution (common to both positions, so D partly cancels it);
  the target vector is a mean of input embeddings (a fixed, crude name code); multiple layers × sets × metrics are descriptive,
  only L\* (MRR, set ii, target) is the headline.
