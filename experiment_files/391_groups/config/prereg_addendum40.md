# Addendum 40 (LOCKED 2026-12-02) — readable but not written: is the first-author information present at the initial position while the late MLPs write no title-specific push toward the initial?

Status: LOCKED (user-approved 2026-12-02 as drafted, T3 kept as primary, δ1 0.5 logit, δ3 0.01 MRR). sha256 in `prereg_addendum40.md.sha256`, file
read-only. Written before any real-model data of this design (fresh sample, below) exist. Implementation to be written as new
files (`~/jlens_work/13_stage13/a40_writeout.py`), reusing read-only: genbattery.py (chain prompt, positions, DLA recording),
p0ps_resid.py / p0ps_probe.py (residual dump, probe), a18b_common (Boot, folds). Fixes after the lock only for crashes/bugs that
do not change the definitions here, each recorded as a deviation D40-k. Everything not written here is exploratory.

## 0. Background (exploratory, known before locking; this addendum confirms it on fresh papers)
Source 381_stage13/summary_p0why/ and summary_genbattery/ (600-paper a18b sample, teacher-forced chain prompt; P0 = position
predicting the first author's first token, PS = position predicting the surname's first token; TS = true title − false_0):
- Put-back: the title information reaches both P0 and PS by L52 (recovery 0.98 / 0.97).
- Late-MLP title-specific push on the gold token, Σ L56–63, final-norm scale fixed at the true run: P0 +0.10 [−0.23, +0.44],
  PS +2.27 [+1.71, +2.81]; ratio 0.04. (With each run's own norm the numbers were +0.58 / +2.87; the difference is a final-norm
  scale artefact — this is why §5 fixes the scale.) G4a L50–63 all components, fixed scale: P0 +0.09, PS +2.75.
- MLPs at P0 are as active as at PS (activation norm ratio 0.98 [0.95, 1.00]); no layer pushes the initial down.
- Linear probe (name-embedding target, same-given-name distractors): title-specific MRR significant at P0 L59–61 (peak +0.032)
  and PS L54–57 (peak +0.022); PS − P0 never separates (CI half-width ≈ ±0.03).
- Amplifying P0's own title-specific MLP output harms; pushing along the gold direction raises the first token (exploratory step 3).

## 1. Questions
Q1: at PS the late MLPs write a title-specific push toward the gold token; at P0 they do not — is PS − P0 > 0 on fresh papers?
Q2: is the P0 push bounded near zero (not merely smaller)?
Q3: is the title-specific first-author information nonetheless readable at P0 (linear probe)?

## 2. Sample (frozen after the lock, before any GPU run)
- Frame and group definitions identical to the a18b sample600 (`a18b_common`: target = recognised, control = not recognised).
- Exclusions (fresh papers): every paper of `381_stage13/a18b_config/sample600.parquet` (all exploratory P0/PS work),
  `391_groups/config/prereg39_sample.parquet`, `391_groups/config/prereg16_sample_B.parquet`.
- Quotas: target 300, control 300 (as sample600); citation-bin allocation by the addendum 16 `allocate` rule (read-only import),
  bins above 1,024 get 0; numpy default_rng(1240); stream order target then control; papers that fail the genbattery chain rule
  are replaced by the next draw in the same bin (count reported).
- Shards: paper_id order, 25 papers per shard. Parity shard 99 = the first 25 papers of sample600 (checks only, never analysed).
- Stored: `391_groups/config/prereg40_sample.parquet` (+ .sha256, read-only), `prereg40_freeze.json`.

## 3. Runs (teacher forcing only; chain prompt exactly as genbattery g1: Stage 10 plain prompt + true first author, P0/PS as there)
Title conditions: true, false_0 (primary); deleted, false_1 … false_4 (secondary). Recorded per paper, condition, position
P0/PS: per-layer MLP and attention outputs projected on the gold token's final-norm-weighted unembedding (unscaled), the
true-run and condition final-norm scale rms, final gold logit and rank; residual stream (fp16) at L44–L62.

## 4. Quantities
- Fixed-scale push: for position q and layer l, D_q,l = (mlp_true,l − mlp_false0,l) · w_gold(q) × rms_true(q) (both MLP
  outputs scored with the true run's final-norm scale). Primary summary W_q = Σ_{l=56..63} D_q,l.
- Probe: per layer L44–L62 and position, ridge (alpha by inner CV, exact SVD on z-scored features, as p0ps_probe.py) from the
  residual to the mean input embedding of the full first-author name, cross-fitted over the archived author-team folds; fitted
  on true-title rows, applied to true and false_0 rows. Score: MRR of the true first author among 50 candidates = true + 49
  first authors sharing the true author's first given-name token where possible (set ii; pool incl. cohort papers outside the
  sample, never training-fold authors). TS-MRR = MRR_true − MRR_false0. Primary probe summary P_q = mean TS-MRR over L56–L62.

## 5. Decision rules (fixed at the lock)
- Intervals: author-team cluster bootstrap, 2,000 draws, one shared draw (`a18b_common.Boot`, seed 40); percentile intervals;
  two-sided bootstrap p (`Boot.p`, floor 1/2000).
- Primary family (Holm over 3, α = 0.05), target papers:
  - T1: W_PS − W_P0 > 0.  δ1 = 0.5 logit (≈ 1/5 of the exploratory PS push).
  - T2 (bounded P0 push): Holm-adjusted CI of W_P0 inside (−δ1, +δ1) → "no title-specific push at P0 (bounded)"; p_T2 = the
    TOST p (max of the two one-sided bootstrap p against ±δ1).
  - T3: P_P0 > 0.  δ3 = 0.01 MRR (≈ 1/3 of the exploratory P0 peak).
- Verdicts per test: Holm-rejected and estimate ≥ δ → "supported"; Holm-rejected, positive, < δ → "positive but below δ
  (small)"; Holm-adjusted CI inside (−δ, +δ) → "no effect (bounded)"; otherwise "not supported (inconclusive)"; negative
  Holm-rejected → "reversed".
- Readings (fixed now):
  - T1 supported AND T2 bounded AND T3 supported → headline "readable but not written: at the initial position the
    first-author information is readable, yet the late MLPs write no title-specific push toward the initial, while at the
    surname position they do".
  - T1 supported, T2 not bounded (P0 push > 0 but smaller) → "written much less at the initial position" (not "not written").
  - T3 not supported → the "readable" part is not confirmed; report T1/T2 alone ("not written at the initial position").
  - T1 not supported → the exploratory write-out asymmetry does not replicate.
  - Any story / hypothesis-table / deck change from this needs user approval.

## 6. Secondary / descriptive (no adjustment)
W_q per layer; own-norm version (to show the scale artefact); attention-only and MLP+attention (L50–63); target − control of
W_PS − W_P0 and of P_P0 (within bins, Stage 10 weights, ≥ 20 papers per group and bin); deleted and mean of false_0…4 in place of
false_0; probe P_PS, P_PS − P_P0 per layer (the earlier-at-PS / later-at-P0 timing: first layer with TS CI > 0 per position —
descriptive only, for the open puzzle); probe set i (random distractors) and top-1; split by first token type
(initial-first vs given-name-first).

## 7. Checks (WARN only; numbers and thresholds kept; only crashes stop the queue)
1. Parity shard vs stored g1: gold logit within 0.5 and rank equal for ≥ 0.95 of rows; DLA sum = gold logit within tolerance.
2. Recomputed fixed-scale W on the parity shard vs the exploratory value for the same papers (same code path).
3. Probe alpha not at the grid edge; every paper has 49 distractors.
4. Tiny CPU test (random 64-layer Qwen3-shaped model, real tokenizer): full pipeline incl. analysis, skip-if-done.

## 8. Budget and process
CPU precheck → tiny test → 1 real shard + parity shard (trial) → remaining shards only if projected ≤ 0.4 A100-80GB GPU-h total;
otherwise stop and report. Outputs `381_stage13/raw/a40/`, analysis `381_stage13/summary_a40/`.

## 9. Limits (stated in advance)
One prompt format (chain prompt with the true first author teacher-forced); teacher forcing, not generation; the gold token
differs between positions (initial vs surname), so W compares "push toward the right next token"; DLA is a linear readout of
direct effects only (indirect effects through later layers not counted); probe target is a crude whole-name embedding and the
probe is weak (resolution ≈ ±0.03 MRR in the exploratory run); fresh with respect to all exploratory P0/PS data and addenda
16/39, not with respect to Stage 10 aggregates; citation bins above 1,024 not sampled.
