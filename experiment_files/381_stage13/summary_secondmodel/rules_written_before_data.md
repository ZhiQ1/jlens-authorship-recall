# X3 — second-model replication on Qwen3-14B (EXPLORATORY; rules written before any 14B data)

Written 2026-12-04, before any forward pass of Qwen3-14B on project prompts (only the download and file-hash checks have run).
This file is read-only (chmod 444); its sha256 is stored next to it (`rules_written_before_data.md.sha256`) and is checked by the
code at every start and recorded in every output. Not a locked addendum: everything here is exploratory robustness evidence.
Changes after data only for code crashes / bugs that do not change a definition here, each listed in report.md as a deviation.

## 1. Model
- Qwen/Qwen3-14B, revision 40c069824f4251a91eefaf281ebe4c544efd3e18 (bf16 safetensors), 40 decoder layers, d = 5120.
- Tokenizer files byte-identical to Qwen3-32B revision 9216db57… (tokenizer.json, vocab.json, merges.txt, tokenizer_config.json),
  so the frozen Stage 10 prompt ids, title positions, gold tokens and chain prompts are reused unchanged (re-checked on CPU in the
  precheck: the 14B tokenizer re-encodes the stored prompt texts to the stored ids).
- One A100-80GB, bf16, batch 1, no offload.

## 2. Question
Do the two locked Qwen3-32B results replicate on a second model of the same family?
(a) a40 T1/T2: the first-token silence — the late-layer MLPs write no title-specific push toward the first author's first token
    at P0 (bounded within ±0.5 logit), while they do at PS (surname first token).
(b) a41 U1: the recognition-specific surname push — the push gap W_PS − W_P0 is larger for recognised (target) than for
    citation-matched unrecognised (control) papers.

## 3. Sample and groups
- The a41 frozen sample `391_groups/config/prereg41_sample.parquet` (sha256 verified against its .sha256), all non-parity rows:
  921 target + 921 control, exact citation-bin matching over 11 bins, 74 shards of 25. The parity shard 99 (a40 papers) is not run.
- Fallback only if the 1-shard trial projects the full run above the 0.8 GPU-h budget: 300 pair_ids drawn with
  numpy default_rng(3103) from the sorted pair_id list (both members of each pair kept; exact bin matching preserved).
- Groups = the Qwen3-32B `group_tight` labels (target / control) of those papers. Re-deriving recognition for the 14B model is
  out of budget; this is a stated limit (the TC contrast asks "do papers that the 32B model recognises also get a larger surname
  push in the 14B model?", not "papers the 14B model recognises").

## 4. Runs (teacher forcing, chain prompt exactly as genbattery g1 / a40 §3)
- Stage 10 plain prompt + true first author teacher-forced; P0 = last prompt token (predicts the first author's first token),
  PS = position predicting the surname's first token; gold = those tokens (genbattery.chain, read-only).
- Title conditions: true, false_0 (primary); false_1 … false_4 (secondary: mean of false_0…4). `delete` not run.
- Recorded per paper, condition, position: per-layer MLP and attention outputs and the embedding projected on the gold token's
  final-norm-weighted unembedding (unscaled), final-norm scale rms (from the layer-39 block output), final gold logit and rank.

## 5. Quantities
- D_q,l = (mlp_true,l − mlp_false0,l) · w_gold(q) × rms_true(q) (both MLP outputs at the true run's final-norm scale; = a40 §4).
- Primary window = the last 8 layers: W_q = Σ_{l=32..39} D_q,l (same number of layers as the 32B window L56–63).
- Secondary window = the last 1/8 of depth: 40 / 8 = 5 layers, W8_q = Σ_{l=35..39} D_q,l (for the 32B, 64 / 8 = 8, so both
  choices coincide there; for 14B they differ and both are reported; only the primary window decides the readings).
- TC[x] = within-citation-bin target − control mean with equal bin weights over the 11 bins (a41 `tc_eq`, read-only).
- Intervals: author-team cluster bootstrap, 2,000 draws, one shared draw (`a18b_common.Boot`, seed 3103); 95 % percentile
  intervals; no multiplicity adjustment (exploratory). δ = 0.5 logit as in a40/a41 (absolute logit units, not rescaled).

## 6. Readings (fixed now; target papers for (a))
(a) First-token silence:
  - W_P0 95 % CI inside (−0.5, +0.5) AND W_PS 95 % CI > 0 → "the first-token silence replicates".
  - W_P0 95 % CI entirely ≥ +0.5 or ≤ −0.5, OR W_PS 95 % CI upper < 0, OR (W_PS − W_P0) 95 % CI upper < 0 →
    "not replicated" (state which: P0 push present / reversed; no PS push; no PS > P0 asymmetry).
  - otherwise → "inconclusive" (state which part fails: W_P0 CI crosses ±0.5, or W_PS CI includes 0).
(b) Recognition-specific surname push:
  - TC[W_PS − W_P0] 95 % CI > 0 → "the recognition-specific surname push replicates".
  - TC[W_PS − W_P0] 95 % CI inside (−0.5, +0.5) and not > 0 → "not replicated (bounded: no recognition difference ≥ 0.5)".
  - TC[W_PS − W_P0] 95 % CI < 0 → "not replicated (reversed)".
  - otherwise → "inconclusive (CI includes 0 and crosses ±0.5)".
No story / hypothesis-table / deck change follows from this file; any use needs user approval.

## 7. Secondary / descriptive (no reading attached)
- Per group (target, control): W_P0, W_PS, W_PS − W_P0; TC[W_P0], TC[W_PS]; same for the last-1/8 window (L35–39) and for
  mean(false_0…4) in place of false_0; per-layer D curves (all 40 layers) by group and position.
- The 14B model's own gold ranks under the true title: P0 rank of the first author's first token and PS rank of the surname
  token (median, share rank 1, share rank ≤ 10, mean log10 rank) by group, and TC of log10 rank; title effect on log10 rank
  (false_0 − true) by group. These describe whether the 14B model "knows" the 32B-recognised papers better; descriptive only.
- 32B comparison on the same papers: W (L56–63) recomputed from the stored a41 raw shards with the same bootstrap draw, and the
  paired 14B − 32B differences; plus the published summary_a40 / summary_a41 values.
- Name-type strata (first author token 0 initial_first / given_first): W_P0, W_PS by group (the 32B given-first P0 push).

## 8. Checks (WARN only; numbers and thresholds kept; only code crashes stop)
1. DLA sum = gold logit: |Σ(mlp + attn + emb) × rms − gold logit| ≤ 0.5 + 0.02 |logit| on ≥ 0.99 of rows.
2. Chain rule: 0 papers return no chain (all a41 papers passed it).
3. Tokenizer: the 14B tokenizer re-encodes the stored prompts to the stored ids (CPU precheck, all papers).
4. Tiny CPU full-pipeline test on a random 40-layer Qwen3-14B-shaped model (real tokenizer), incl. skip-if-done and analysis.
5. Model sanity: share of true-title rows with P0 gold rank ≤ 10 and PS gold rank ≤ 10 reported (no threshold).

## 9. Budget and process
CPU precheck → tiny test → 1-shard GPU trial (shard 0) → projection → remaining shards only if the projected total ≤ 0.8
A100-80GB GPU-h (else the §3 fallback) → CPU analysis → report.md. Outputs `381_stage13/raw/secondmodel/`,
`381_stage13/summary_secondmodel/`, logs `381_stage13/logs/secondmodel/`.

## 10. Limits (stated in advance)
Groups come from the 32B model, not the 14B; one model family (same tokenizer and training lineage), so "second model" is a
weak independence test; δ = 0.5 logit is not rescaled to the 14B logit scale; the window "last 8 layers" covers 20 % of the 14B
depth vs 12.5 % of the 32B depth (hence the secondary last-1/8 window); teacher forcing, one prompt format, direct effects only;
the probe (a40 T3 / a41 U2) is not repeated.
