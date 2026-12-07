# Two-stage decoding ("X4", folder `twostage`) — reading rules written BEFORE any data (2026-12-03)

EXPLORATORY, post hoc, not pre-registered. Written before any twostage output exists (raw/twostage/ empty at writing time).
Code: ~/jlens_work/13_stage13/twostage_run.py (GPU + tiny), twostage_analyze.py (CPU). Raw: 381_stage13/raw/twostage/.

## Question
Once the first-token gate is bypassed by search, how much of the true first author is retrievable?
Known (other samples): greedy full first-author name anywhere 6.0% / 10 samples at T 0.7 26.0% (summary_firsttoken/decode_tables.md,
a18b 600 sample, target); forced true first token → true surname 17.1% (control 3.0%) (summary_genbattery G5).

## Design
- Sample: addendum-41 frozen sample (391_groups/config/prereg41_sample.parquet; 921 target / 921 control, equal counts per
  citation bin, 74 shards; parity shard 99 not analysed). Model Qwen3-32B bf16, Stage 10 plain prompt ('...\nAuthors:', the
  a18b Ctx prompts, no chat template).
- Title conditions: true, false_0 (same procedure).
- Stage 1: one forward on the prompt; the top-10 next tokens by model probability = candidate first tokens c_1..c_10 (c_1 = argmax).
  Also stored: rank (1 + #logits strictly greater) and log-prob of the true first token (first token of the first author in
  the cohort tokenisation, = genbattery chain gold P0).
- Stage 2: for each candidate, force it and greedy-complete (KV cache, max 16 tokens incl. the forced one). Name = the text from
  the forced token up to the first stop: ',' / ';' / newline / the word 'and' / '&' / EOS (leading whitespace/newlines before
  the first letter do not stop). Score = total log-prob = Σ log p of the tokens wholly before the stop token (forced token
  included, stop token excluded); if no stop within 16 tokens, all 16 tokens.
- Ranking: the 10 names by score, descending (ties: first-token order).
- Name match (existing rule, a16 / Stage 10 matcher `same`, as `first_full_pos1` in firsttoken_decode / genbattery):
  HIT_full = same(words(true A1), words(name), swap=False) or swap=True (surname + first initial). Secondary HIT_sur = true A1
  surname equals the last or first word of the name (as `first_sur_pos1`).
- Metrics per paper × condition (0/1):
  greedy = HIT(c_1 name) (= greedy decoding's first author);
  top1 = HIT(best-scored of the 10); top5 = any HIT among the 5 best-scored of the 10; any10 = any HIT among all 10;
  any5 = any HIT among c_1..c_5 (k = 5 pool), top1_k5 = HIT(best-scored of c_1..c_5);
  in_top5 / in_top10 = true first token ∈ c_1..c_5 / c_1..c_10.
- Statistics: per-group means with 2,000-draw author-team cluster bootstrap (a18b_common.Boot, seed 41, one shared draw);
  target − control = a41 equal-bin-weight within-citation-bin difference (a41_tc.tc_eq, min_n 1); paired within-paper
  differences (top5 − greedy; true − false_0) via Boot.mean of per-paper differences; percentile 95% CIs.

## Readings (fixed now; primary metric = HIT_full, target papers, true title)
R1. Δ = top5 − greedy (target, true title) with CI lower > 0 AND T−C of top5 (true title) with CI lower > 0
    → "the knowledge is retrievable when the initial gate is searched".
R2. Δ CI upper < +0.03 (top5 within 3 points of greedy) → "searching the first token does not unlock the name".
R3. Δ CI > 0 but T−C(top5) CI includes 0 → "search raises recovery but not recognition-specifically" (says nothing about
    paper knowledge beyond name priors).
R4. Anything else (Δ CI includes 0 but upper ≥ 0.03) → "inconclusive".
Also reported (descriptive, no rule): how much the title-specific part grows from greedy to top5:
G = [top5(true) − top5(false_0)] − [greedy(true) − greedy(false_0)] for target papers, with CI; same for top1 and any10;
the share of hits whose true first token is in top-k; top1 vs greedy (does the full-name score pick the right branch?).
"≫" is read only as "CI > 0"; the size is reported as a ratio top5 / greedy without a threshold.

## Checks (WARN only; never stop the queue)
- batched cached greedy vs a16 plain greedy (batch 1, hf.generate) for 2 papers per shard: first-author text equal share
  (WARN if < 1; bf16 batch numerics);
- top-1 candidate equals the argmax of a batch-1 forward for those papers (WARN if not);
- every paper has 10 distinct candidates; papers skipped (chain None) counted.

## Limits stated in advance
Exploratory; one prompt format; greedy completion after the forced token (no search inside the name); the total log-prob favours
short names; name match = surname + first initial (common surnames can match by chance; full-name match is stricter than
surname-only); greedy / T 0.7 reference numbers come from the a18b 600 sample, not this sample — this run's own greedy column is
the comparator for the readings.
