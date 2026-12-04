# Late layers L50–L63, batch 1 (Q1, Q2, 3a) — reading rules written BEFORE any data (EXPLORATORY)

Written 2026-12-03 by the helper, before any patching run or any 3a alignment number exists. User-approved exploratory design
(PROGRESS.md 2026-12-03 "[Stage 13 · latelayers]"). Not a locked test, no Holm; every interval = author-team cluster bootstrap,
2,000 draws (a18b_common.Boot, seed 47), 95 % percentile CI. This file is made read-only after writing; its sha256 is checked by
`13_stage13/late_b1.py` at every start.

## 0. Data, positions, conditions
- Sample: addendum-40 sample (`391_groups/config/prereg40_sample.parquet`, sha-checked): 300 target / 300 control (24 shards) + the
  25 parity papers (shard 99 = sample600 shard 0; checks only, never analysed). Chain prompt, P0 / PS positions and gold tokens
  exactly as `genbattery.chain` (a40). Conditions used: true, false_0 (patch source), delete (only for the "prior" token list).
- Per paper three forwards: false_0 (batch 1; records attention / MLP block outputs L50–63 at its P0, PS), delete (batch 1; final
  logits at P0, PS), and one batched true-title forward of 59 identical rows: row 0 unpatched; rows 1–56 = one patch each
  (q ∈ {P0, PS} × l ∈ L50–63 × c ∈ {attn, mlp}: output of block (l, c) at position q replaced by its value in the same paper's
  false_0 run); rows 57 / 58 = all 28 L50–63 blocks patched at P0 / PS jointly (check only). All contrasts are within the batch
  (row 0 vs row k), so batch-size numerics cancel.

## 1. Readouts (at the patched position q, final logits = Stage 10/11 'final' readout)
- gold logit; m = log10(1/rank) of the true next token (primary pair).
- type (Q2-i): probability mass on name-type tokens. Token sets defined once, from `midband_writeout.classify`:
  TYPE(P0) = cohort first-author first tokens (NP0, 874) ∪ initial tokens (single capital letter or capital + '.', category
  "initial"); TYPE(PS) = cohort first-author surname-first tokens (NPS, 2,392).
- identity (Q2-ii): margin = gold logit − max logit over the same-type competitor set; plus m_id = log10(1/rank of gold within the
  type set). Competitor sets: PS = surname-first tokens of the 49 set-ii candidates of a40 (`a40_writeout.candidate_sets`, same
  given-name tokens), minus gold; P0 = TYPE(P0) minus gold (set-ii candidates share the first token, so set ii is not usable at P0).
- competitor suppression (Q2-iii): (a) logit of the model's own top wrong token (top-1 non-gold token of the unpatched true row,
  fixed per paper × q); (b) mean logit of the top-20 tokens of the deleted-title run at q ("prior" list; gold removed if present).
- confidence (Q2-iv): final-norm scale rms = rsqrt(mean h63² + eps) and output entropy (nats).

## 2. Effects
- TE(l,c,q) = readout(row 0) − readout(patched row) ("what the title-specific part of this block's output contributes").
- DE(l,c,q) = readout(row 0) − readout(logits with only the direct change), direct change = Δ = out_true − out_false_0 of block
  (l,c) at q removed from the final residual, scored at the FIXED true-run final-norm scale (= DLA difference for the gold
  logit). Secondary DE_renorm: same but the final norm recomputed (norm part = DE_renorm − DE, reported).
- IE = TE − DE (downstream-mediated + final-norm part). The deleted condition is never used in a fixed-scale contrast.
- Groups: target mean, control mean, and within-bin target − control (Stage 10 weights, ≥ 20 papers / group / bin, as a40).

## 3. Q1 readings (gold logit primary; m must agree in sign for a "supported" label, otherwise "gold-logit only")
- R1 TE-carrier: block (l,c,q) "carries TE" if target TE 95 % CI > 0 and TE ≥ 0.10 logit. Its "share" = TE / Σ positive TEs of
  that position (descriptive).
- R2 relay layer (user rule): block is a "relay" if TE CI > 0 AND IE > 50 % of TE, CI-supported = bootstrap CI of (IE − 0.5·TE)
  lies above 0. "Direct writer" if TE CI > 0 and CI of (DE − 0.5·TE) above 0. Otherwise "mixed". A layer (both components) is a
  relay layer if its summed attn + mlp block passes R2 on the summed quantities.
- R3 recognition-specific: a carrier is recognition-specific only if the within-bin target − control TE CI > 0; else "title-generic".
- R4 additivity (descriptive): Σ_l,c TE vs joint-patch TE (rows 57/58); ratio reported, no verdict.
- R5 if no block at a position carries TE, report "no single late block carries the title effect at q" (no relay reading there).

## 4. Q2 readings (layer × job matrix; effect of removing the title-specific write = TE on each job)
- Job effects signed so that positive = "the title-specific write helps the right answer": type = Δ mass; identity = Δ margin;
  suppression = −Δ prior-20 mean logit (primary) [secondary: −Δ own-top-wrong logit]; confidence = −Δ entropy [secondary rms].
- For comparing jobs, each job effect is divided by the across-paper SD (target, unpatched true row) of that job's readout at that
  position (z units). Main-job rule (user rule): a job is block (l,c,q)'s "main job" if its |z-effect| > 50 % of the sum of
  |z-effects| over the 4 jobs (point estimates) AND its CI excludes 0; else "no main job (shared)". Only blocks that carry TE (R1)
  or have any job CI excluding 0 get a label; others "none".
- P0 vs PS (rules for the summed L50–63 effects per job, z units, target):
  - "P0 does type / confidence but not identity": at P0 the identity effect CI includes 0 or is < 1/3 of the PS identity effect,
    while the type or confidence effect at P0 has CI > 0.
  - "P0 does nothing title-specific": no job at P0 with CI excluding 0.
  - "PS does identity": PS identity effect CI > 0 and identity is the main job of the summed L50–63 PS effect.
  - "both positions do identity": identity CI > 0 at both and P0 ≥ 1/3 of PS.
  - "suppression rather than boosting": suppression is the main job where gold-logit DE is small (< 1/3 of TE).
  - Any other pattern: described, no label.

## 5. 3a key alignment (CPU)
- Writers: per sample600 paper (genbattery g1, 600 papers, 300 target / 300 control), top-200 neurons by TS-DLA at PS over
  L57–L61 (5 × 25,600), TS-DLA = neu_dla_true − neu_dla_false_0 · rms_true / rms_false_0 (fixed true-run scale).
- Read vectors: gate_proj and up_proj rows ⊙ post_attention_layernorm weight of the neuron's layer (the RMSNorm feeding the MLP),
  bf16 → fp32 from the safetensors snapshot.
- Key directions (same papers, raw/p0ps_resid, PS): title-specific block write TSW_l = (r_l − r_{l−1})_true − (r_l − r_{l−1})_false_0,
  l = 52..56, and the band-A sum TSW_A = (r_56 − r_51)_true − (r_56 − r_51)_false_0 (primary).
- Alignment per paper = mean over the 200 neurons of |cos(read vector, TSW)|; gate primary, up secondary.
  Baselines: random paper (TSW of a deranged other paper, same neurons; 1 fixed derangement, seed 47) and random neurons (200
  neurons drawn uniformly from L57–61 with the same per-layer counts, seed 47, same paper's TSW).
- Reading (user rule): "late writers read the mid-band topic key" if same-paper alignment > random-paper AND > random-neuron, both
  differences with CI > 0 (all papers; target and control also shown). If only > random-neuron: "writers are aligned with a generic
  title-present direction, not paper-specific". If neither: "no key alignment detected at the input-weight level".
  Effect sizes in units of the random-neuron SD of cos (≈ 1/√5120) are reported; a difference < 0.002 in mean |cos| is called
  "tiny" regardless of CI.

## 6. Checks (WARN only; numbers and thresholds kept; only code crashes stop GPU work)
- C1 parity: row-0 gold logit vs stored a40 true gold logit (same paper) |Δ| ≤ 0.5 and rank equal on ≥ 0.95 of rows; false_0
  run likewise.
- C2 DE recomputation: gold-logit DE per block vs a40 stored DLA difference at fixed scale, |Δ| ≤ 0.05 + 0.02|value| on ≥ 0.95.
- C3 mlp63 at q: TE ≈ DE_renorm (no downstream block), |Δ| ≤ 0.25 + 0.02|TE| on ≥ 0.95.
- C4 tiny CPU full-pipeline test before the GPU trial; 1-shard trial (shard 99) + projection; total budget ≤ 0.9 GPU-h, else stop
  and report.

## 7. Limits stated up front
- Patching replaces one block's output at one position with a value from a different prompt (false_0) whose earlier context
  differs: TE measures "title-specific part of this block's output", not the block's whole function. IE includes final-norm
  rescaling unless DE_renorm is used. Teacher-forced chain prompt; one false title; exploratory; batch 2 decides mechanisms.
