# p0why step 3 — output-side intervention at P0 (late-MLP write-out): reading rules (written BEFORE any real-model data)

Status: EXPLORATORY, post hoc, NOT pre-registered. Written 2026-12-02 before the intervention job ran on the real model and
before any step-3 result existed (only CPU checks and the random tiny-model pipeline test may have run). The sha256 of this file
is in `step3_rules_written_before_data.sha256` and in ~/jlens_work/PROGRESS.md; the analysis (`p0step3.py analyze`) refuses to
run if the hash differs. Design approved by the user (via coordinator) on 2026-12-02.

## Question
Steps 1–2 found: the title-specific first-author information reaches P0 (put-back R 0.98 at L52; probe readability ≈ PS), P0's
late MLPs are active (norm ratio 0.98), but their title-specific push on the true first token (Σ L56–63 true − false_0 DLA) is
only ≈ 1/5 of PS's (+0.58 vs +2.87). Step 3 asks causally: **if P0's late-MLP write-out is made larger, or pointed at the answer,
does the model then write the true first token / the true first author?**

## How this differs from addendum 21 (failed steering)
Addendum 21 amplified the *arrived* title-specific residual Δ at the *prompt tail* at L48/L52 (= the arrival stage, the whole
residual stream); own and mismatched Δ damaged ranks equally. Here only **P0's own late-MLP write-out (MLP block outputs at L56–L63,
position P0 only)** is changed; the residual that arrives at P0 up to L55, and every other position, are untouched. A null result
here therefore says something about the write-out step, not about arrival.

## Sample, positions, prompt
- a18b 600-paper sample (300 target / 300 control; 24 shards × 25). Papers kept iff `genbattery.chain` returns a chain for
  true, false_0 and delete (same filter as the battery / step 2; expected 599).
- Prompt = the Stage 10 'true' prompt (= genbattery chain prompt, the part before A1). P0 = last prompt token (predicts the first
  author's first token). Gold first token = A1[0]. Readout = Stage 10/11 final (block-63 output → model.unembed), rank = 1 + # strictly
  greater logits.

## Intervention (all arms: position P0 only, MLP block output of layers L56–L63, added on the prefill pass only)
A forward hook on `layers[l].mlp` adds a per-arm vector v_l to the MLP output at P0 (before it is added to the residual). Decode
steps of the generation are not touched (the perturbed P0 keys/values of L56–L63 stay in the KV cache: "intervention at the P0 step
only"). Cached quantities (clean runs, same paper): mlp_T,l and mlp_F,l = MLP output at P0 in the true-title and false_0 runs;
d_l = mlp_T,l − mlp_F,l (the paper's own title-specific MLP output); r = 1/RMS(h63 at P0, clean true run); U_t = γ ⊙ W_U[t]
(final-norm weight × unembedding row), û_t = U_t/‖U_t‖.

PRIMARY (no answer label used), β ∈ {2, 3, 5}:
- own_β: v_l = (β − 1)·d_l. At L56 this makes the MLP output exactly mlp_T + (β − 1)(mlp_T − mlp_F); at L57–63 the cached d_l is
  added to the live output (which already reflects the upstream change).
- wrongdir_β (matched norm per layer): v_l = (β − 1)·‖d_l‖·d^q_l/‖d^q_l‖, where q = another paper of the same group (target/control)
  in the same shard, drawn by a seeded derangement (seed 3, sorted paper ids); its own d^q from its own clean runs.
- rand_β (matched norm per layer): v_l = (β − 1)·‖d_l‖·g_l/‖g_l‖, g_l ~ N(0, I_d), seed per paper (stable hash of paper id).
- none: v = 0 (β = 1).

SECONDARY (upper bound / positive control; USES THE ANSWER LABEL):
- Magnitude M = Σ_{L56–63} mean TS_PS,l − Σ_{L56–63} mean TS_P0,l, TS = true − false_0 MLP DLA, means over **target** papers of the
  stored g1 data (step 1a definition; step 1 reported +2.871 − 0.578 ≈ +2.29 logits; recomputed exactly by the code and stored in
  config). Layer split w_l = mean TS_PS,l / Σ mean TS_PS (all eight were positive in step 1; if any is ≤ 0 it is set to 0 and the
  rest renormalised — WARN).
- sec_gold: v_l = c_l·û_gold with c_l = M·w_l / (‖U_gold‖·r), i.e. the linearised added gold-token DLA at P0 is M·w_l per layer.
- sec_wrongtok: same c_l along û_w, w = the model's own argmax first token ≠ gold in the clean true run at P0.
- sec_rand: same c_l along a random unit vector (seeded per paper).
Same M and w_l for every paper (target and control).

Sanity rows (no intervention): false_0 prompt and deleted-title prompt (teacher-forced at their P0 + greedy).

## Outcomes per arm and paper
1. Teacher-forced at P0: m = log10(1/rank) of the gold first token; rank-1 (gold is argmax); Δ gold logit vs none; the realised
   linearised added gold DLA Σ_l v_l·U_gold·r ("added gold-direction DLA", D).
2. Greedy generation (a16 `generate`, 16 new tokens) from the prompt with the arm's intervention on the prefill pass:
   first_tok = first generated token == gold first token; full_name = a16 `match([true first author], [first parsed item])`
   (surname + initial, parse = a16 `list_text` → `split_items(·, 'F0')`, as in genbattery g5); surname = last word of the first
   parsed item == true surname (genbattery g5 'true_surname'); surname_given_first = P(surname | first_tok).
3. Contrasts (team bootstrap 2,000, `a18b_common.Boot`, seed 18; paired, one draw shared by all estimates):
   arm − none; own_β − wrongdir_β; own_β − rand_β; sec_gold − sec_wrongtok; sec_gold − sec_rand; within-bin target − control of
   (arm − none) (`Boot.tc`, min 20 papers per group and bin, as the battery). Main population for "works" = **target papers**;
   control and all-paper numbers are reported alongside.

## Decision rules (metric for every "works" rule: Δm at P0, target papers)
- **Primary works at β**: own_β − none CI > 0 AND own_β − wrongdir_β CI > 0 AND own_β − rand_β CI > 0. β_best = the β with the largest
  own − none Δm among the β that work (if none work, report the β with the largest own − none).
- **Primary nonspecific**: own_β − none CI > 0 at some β, but at that β own − wrongdir or own − rand CI includes 0 (or is < 0) →
  "amplifying any MLP-like vector of that norm moves the rank; not credited to the paper's own write-out".
- **Primary harmful**: own_β − none CI < 0 at every β (generic damage, as in addendum 21).
- **Primary fails**: none of the above (CIs include 0).
- **Practical size (for a working arm)**: full_name (generation) arm − none ≥ +0.02 with CI > 0 → "changes what is written";
  otherwise "moves the rank but not the written answer". Same for first_tok.
- **Secondary works**: sec_gold − none CI > 0 AND sec_gold − sec_wrongtok CI > 0 AND sec_gold − sec_rand CI > 0. If the secondary does
  NOT work, the intervention itself is suspect (plumbing / scale) → **no reading of the primary is made** beyond describing it.
- **Secondary clearly larger than primary**: (sec_gold − none) − (own_βbest − none) CI > 0 AND the ratio of the two Δm ≥ 2.

## Predicted readings (pattern → reading)
- R1. Primary works (beats both controls) → **P0's own write-out is a limiting step**: amplifying what P0's late MLPs already write
  about this paper is enough to move the first token. If it also changes what is written (practical size), the failure is
  substantially an amount-of-write-out problem at P0.
- R2. Primary fails or is nonspecific, secondary works → **the bottleneck is the direction, not the amount**, of what P0's MLPs write:
  P0's own title-specific MLP output does not point (enough) at the answer token, while the logit can be moved if pushed along the
  answer. (The secondary arm is a positive control, not a mechanism: it supplies the label.)
- R3. Both fail → the late-MLP write-out at P0 is not where the first-token commitment can be changed; the commitment happens
  elsewhere (earlier layers / attention write-out / later positions), or competition at P0 is too strong for a push of this size.
- R4. Primary harmful → amplifying the write-out damages the readout generically (same reading as addendum 21 but at the output side).
- R5. Primary works only for target or only for control: report T − C of (own − none); a positive T − C (CI > 0) says the amplified
  write-out carries paper-specific (memorised) information; T − C ∋ 0 says the gain is not memory-specific.
- R6. First token improves but full name does not (surname_given_first not above none) → the next gate (surname after the
  initial) is not fixed by a P0 intervention; report surname_given_first vs none.

## User-required rule (verbatim in substance)
**"If the primary test (amplifying P0's own MLP output difference) works but the secondary test (along the correct first-token
direction) is clearly larger, report how much of the gap comes from 'directly giving the answer' (the secondary arm injects the gold
label), and never credit the primary effect to the secondary test."**

Operationalisation (computed and reported whenever both arms are run, and used for the wording whenever R1 holds and the secondary is
clearly larger):
- Report the primary effect (own_β − none) and the secondary effect (sec_gold − none) separately, on Δm, rank-1, first_tok and
  full_name. The secondary effect is never described as a property of P0's write-out, and the primary effect is never pooled into it.
- D_p(β) = mean added gold-direction DLA of own_β (projection of the primary's added vectors onto U_gold, × r, Σ L56–63; it is
  (β − 1) × the paper's own MLP TS-DLA); D_s = mean added gold DLA of sec_gold (= M by construction).
- Efficiency per unit added gold-direction DLA: e_p(β) = Δm_p(β)/D_p(β), e_s = Δm_s/D_s (paired bootstrap CIs; reported only if
  D_p CI > 0).
- Matched comparison: β* = the β whose D_p(β) is closest to D_s; Δm_p,matched = Δm_p(β*)·D_s/D_p(β*) (linear rescale to equal gold
  push). **Label-injection share** = 1 − Δm_p,matched/Δm_s (paired bootstrap CI) = the fraction of the secondary effect that the paper's
  own write-out does not reproduce at the same amount of push along the answer, i.e. the part attributable to directly giving the answer
  (the gold-label direction without P0's off-answer components). Same quantity reported for rank-1 and full_name (descriptive).
  Share ≈ 1 → the secondary effect is essentially label injection; share ≈ 0 → P0's own write-out is as efficient as the label at
  equal push.
- The remaining gap at the observed (unmatched) β is decomposed: gap = Δm_s − Δm_p(β*) = [Δm_s − Δm_p,matched] (label injection at equal
  push) + [Δm_p,matched − Δm_p(β*)] (amount: D_s vs D_p).

## Checks (WARN only; never stop the GPU queue — only code crashes do)
- Arm 'none' TF rank vs stored g1 `true__rank_final[:, 0]`: mean |Δlog10 rank| ≤ 0.05 and gold logit |Δ| ≤ 0.5 on ≥ 95 % (bf16; batch 13
  vs batch 1) — WARN otherwise.
- First generated token == TF argmax for every arm: share ≥ 0.98 — WARN otherwise (bf16 batch / KV-cache numerics).
- Hook fires on the prefill pass only and only at P0 (tiny test asserts that positions < P0 and decode steps are unchanged).
- own_β at L56 reproduces mlp_T + (β − 1)d exactly (tiny test).
- Realised D of sec_gold vs M: mean within 10 % (linearisation) — WARN otherwise.
- M and w_l recomputed from g1 equal the step-1a numbers (Σ TS_PS 2.871, Σ TS_P0 0.578 within 0.005) — WARN otherwise.

## Budget / stop rule
CPU precheck → tiny-model full pipeline (CPU) → 1-shard GPU trial → projection. Whole step ≤ 0.5 GPU-h; if the projection of the
remaining shards plus the trial exceeds 0.5 GPU-h, nothing more is submitted and the coordinator is told.

## Limits stated in advance
Exploratory, one sample, one prompt format (F0 chain prompt); β grid coarse; the linearised DLA ignores the change of the final RMS
norm; wrong-direction partner from the same shard; generation greedy only (16 tokens); the secondary arm uses the answer by design.
