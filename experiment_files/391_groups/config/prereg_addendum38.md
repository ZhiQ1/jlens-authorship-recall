# Pre-registration addendum 38 — LOCKED: E1, inside the multiple-choice prompt (gap ②)

Locked 2026-12-01 (EST), user-approved 2026-12-01 ("E1 — inside the multiple-choice prompt", design
`~/jlens_work/27_v67/new_experiments_assessment.md` section "## E1. Inside the multiple-choice prompt"). Written before any
real-model data of this test: no real-model forward of this design has run. Before the lock only CPU work ran: prompt build
with the real tokenizer (no model) and the CPU tiny test on a random 64-layer model (it fixes the implementation and carries no
information about Qwen3-32B); the implementation notes in section 11 come from those. Lock file: `prereg_addendum38.md.sha256`.
Everything not written here is exploratory.

## 1. Question (gap ②)
"Recognised" (group `target`) is defined only by the multiple-choice (MC) card, and the model's internal state has never been
measured inside that prompt. When the model answers the MC question, from which layer does the answer position already prefer
the letter of the true author list over the letters of the three distractor lists ("knowledge in the middle layers"), or does
the preference only appear in the last layers ("knowledge enters late", as in the open prompt, ≈ L50+)? Secondary: is the
middle-layer separation larger for recognised than for not-recognised papers; do the option lines themselves carry a linearly
readable true-vs-distractor signal (probe)?

## 2. Sample, prompt, positions
- Sample: `391_groups/config/prereg16_sample_B.parquet` (addendum 16 / 30 sample, drawn once with default_rng(1114)), groups
  A (600 recognised = `group_tight` target, R0) and B (600 not recognised = control, R0); group C is not used. 1,200 papers.
  Order = file order sorted by the addendum-16 shard (stable); 24 shards of 50 papers (shard = row // 50).
- Prompt: the Stage 1 MC prompt (label run `2026-10-15_qwen3-32b_v3-measure-a100`, kind `team`) rebuilt from the recorded
  template: the complete sample prompt in the label package `step1_README.md` (system text, the two few-shot examples, "Now,
  answer the following question:") is taken verbatim; the question line is "Question: Which of the following is the author list
  of the paper titled '{title}' which was published in {year}?" followed by the lines "A: …" … "D: …" and "Answer:". Options
  and the four fixed orders (ABDC, BCAD, CDBA, DACB over the canonical options; Latin square, the true list is shown once as
  each letter) from `mc_team.jsonl`; a list with more than 8 names is shown as its first 8 names + ", et al." (as in the
  README sample). Title / year from the Stage 10 cohort (`351_stage10/cohort/papers.parquet`). One user message in the
  Qwen3-32B chat template (no system message), `add_generation_prompt=True`, `enable_thinking=False` (default variant; see
  section 3 for the pre-registered switch rule). 1,200 × 4 = 4,800 prompts.
- The original MC code and its `run.json` are NOT on the cluster (TODO_experiments.md item 12). Therefore the rebuilt prompt is
  checked against the stored results (section 7, parity) and every parity miss is WARN only. The README sample prompt is
  reproduced byte for byte (CPU check, before the lock).
- Positions (block outputs, put-back convention: "layer l" = output of decoder block l, l = 0 … 63):
  - answer position = the last prompt token (end of the generation prompt "…</think>\n\n"); the stored letter probabilities
    are read here. (The design text says "at the final 'Answer:' position"; the letter is predicted at the last prompt token,
    so that is the primary position.)
  - colon position (secondary) = the token holding the ":" of the final "Answer:".
  - option-end position k (k = A … D) = the token holding the last character of option line k (before its "\n").
- No-title variant (control, 200 papers): 100 target + 100 control drawn once with numpy default_rng(1201) from the 1,200; the
  question line becomes "Question: Which of the following is the author list of the paper?" (no title, no year), everything
  else identical; 4 orders → 800 prompts.

## 3. Variant switch rule (enable_thinking; fixed now)
The trial shard (shard 0) also runs the `enable_thinking=True` variant for its first 10 papers (40 prompts; diagnostic only).
If the row parity share (section 7) of the default variant is < 0.75 AND the True variant's share is ≥ the default's + 0.10,
the True variant is used for all runs (both the MC and the no-title prompts), the trial shard is rerun with it (the first output
is kept renamed), and this is recorded in `raw/e1mc/config/variant.json` and the report. Otherwise the default stays.

## 4. Readouts (GPU, one forward per prompt; the 4 orders of a paper in one batch when their token counts are equal)
- At the answer and colon positions, every layer l = 0 … 63:
  - logit lens: block-l output → final norm → lm_head (Stage 10 decoder, `model.unembed`), float32;
  - public J-lens (Neuronpedia Qwen3-32B lens, `351_stage10/config/lenses.json` "public", layers 0 … 62): J_l h (float32
    transport, as a18b item 1) → `model.unembed`. At l = 63 both readouts are the model output (J-lens L63 := final output).
  - For the 8 letter tokens "A" … "D" (ids 32–35) and " A" … " D" (362, 425, 356, 422): log-softmax over the full vocabulary
    and full-vocabulary rank (rank = 1 + number of logits strictly greater; Stage 10 rank).
- Option-end residuals (block outputs, fp16) at the probe layers {0, 4, 8, …, 60, 62, 63} (18 layers), MC prompts only.

## 5. Quantities
- Per prompt and layer: sep = nlr(true letter) − mean of nlr over the 3 distractor letters, nlr = log10(1/rank) of the no-space
  letter token in the full vocabulary ("nlrv", primary). Secondary metrics: nlr within the 4 letters ("nlr4"; rank among the 4
  no-space letter logits) and log-probability margin with letter mass ("lpm": log(p("X") + p(" X"))).
- Per paper: D_l = mean of sep over the 4 orders (letter priors cancel: every letter is the true letter once).
- Statistics: author-team cluster bootstrap, 2,000 draws (`a18b_common.Boot`, seed 18; one shared draw matrix, all contrasts
  paired), percentile 95 % intervals. Target − control = within-citation-bin difference with Stage 10 weights
  n_t n_c / (n_t + n_c), bins with ≥ 30 papers per group (`Boot.tc`).

## 6. Decision rules
- P1 (primary, timing; single test): on target papers, J-lens, answer position, nlrv: L* = the earliest layer such that the
  95 % CI lower bound of D_l is > 0 at L* and at every later layer up to L63.
  - L* ≤ 48 → "the MC answer is available in the middle layers";
  - L* ≥ 56 → "late, as in the open prompt";
  - 49 ≤ L* ≤ 55 → "intermediate";
  - no such layer → "no stable separation" (not expected: D_63 > 0 by construction of the target label).
  Reported with it (descriptive): D_l with CI at L32/40/44/48/52/56/60/62/63; D_l / D_63 at L40/48/56/60; the bootstrap
  distribution of L* (L* recomputed in every draw: median, 2.5–97.5 %); a magnitude-qualified L*_δ (CI lower > δ = 0.02 nlr).
- P2 (recognition): target − control of D_l (J-lens, answer position, nlrv) at L40, L48, L56; family of 3, Holm, α = 0.05;
  two-sided bootstrap p = 2·min(share ≤ 0, share ≥ 0) (`Boot.p`). Per layer: Holm-rejected and positive → "T > C";
  Holm-rejected and negative → "T < C"; 95 % CI inside (−δ, +δ), δ = 0.02 nlr → "no difference"; otherwise "inconclusive".
- δ = 0.02 nlr (letter readout) and 0.02 for the probe (as in the design; nlr of letter tokens has a smaller scale than the
  recovery ratios that used δ = 0.05).
- Reading for gap ② (fixed now):
  - P1 "middle" → recognition in the MC prompt is available at the answer position by the middle layers; if in addition P2
    gives "T > C" at L48, the middle-layer preference is specific to recognised papers.
  - P1 "late" → recognition also happens late even with the names in view; gap ① and gap ② connect ("knowledge enters late"
    in both prompts).
  - P1 "intermediate" → reported as such; no claim either way.
  - Any H3 / story upgrade from this result needs user approval (not decided by this addendum).
- Caveat stated in advance: target vs control is defined by the same MC output (final letter probabilities), so final-layer
  separation and T − C at late layers are partly circular; only the layer profile before the output is informative.
  The J-lens / logit-lens readouts of letter tokens at middle layers measure what is decodable as the answer letter, not
  whether information about the paper is present in other forms (the probe addresses the latter, secondary).

## 7. Checks (WARN only; numbers and thresholds kept; only code crashes stop)
1. Parity with the stored label run (`mc_results.jsonl`, kind team, same paper and order): a row agrees if the chosen letter
   (argmax of p("X") + p(" X") at L63) equals the stored `chosen` and |p(true) − stored p(true)| ≤ 0.10 (≈ 0.4 logit at
   p = 0.5; ≥ several bf16 units at |logit| 16–32 where bf16 spacing is 0.125; the label run was batched and its open answers
   changed in 45.5 % of re-runs at another batch size). Threshold: share ≥ 0.75. Also reported: share with the same chosen
   letter, median |Δp(true)|, correlation of p(true), and whether the recomputed per-paper outcome reproduces the stored group
   (target: 4/4 right and mean p(true) ≥ 0.5; control: ≤ 1 of 4 right).
2. Letter mass at L63 (sum of the 8 letter probabilities) ≥ 0.5 for every row.
3. Readouts finite; the 4 orders of a paper have equal token counts (else run one by one; count reported).
4. Tiny CPU test (random 64-layer Qwen3-shaped model, fp32, real tokenizer; full pipeline incl. probe and analysis):
   README sample byte for byte; letter ids; colon / option-end tokens inside their line; batched = single-row readout
   (max |Δlp| < 1e-3); J-lens L63 = logit L63; stored option-end residual = direct block output (fp16 tolerance);
   skip-if-done; all shards written; probe and analysis run.

## 8. Secondary / descriptive (no multiplicity adjustment)
- Same profiles for logit lens, colon position, nlr4 and lpm, and for control papers (L*, D_48, D_56, D_63 each); T − C at
  every layer.
- No-title variant: D_l on the 200 papers (target / control) and the paired title − no-title difference per layer (how much of
  the separation the lists alone give: name plausibility).
- Distractor matching: in `mc_team.jsonl` every distractor is the real team of another paper matched jointly on field, team
  size, citation bin and year (one kind, `team`), so a split by distractor kind is not possible; instead D_l for target papers
  split by whether the true list is truncated ("et al.", > 8 names) is reported.
- Option-end probe: per probe layer, ridge regression (standardised features from the training papers, centred labels 1 = true option,
  0 = distractor) on all option-end residuals of the training papers; 5 author-team folds
  (`stage13_cpu.group_folds(k = 5, seed 13)` on the 1,200 papers; whole author groups in one fold); α ∈ {1e1, 1e2, 1e3, 1e4,
  1e5} chosen per outer fold on an inner validation fold (the next fold; criterion = within-row accuracy), then refitted on the
  4 training folds. Held-out metrics: within-row accuracy (true option has the highest score among the 4 of that prompt;
  chance 0.25; paper mean over 4 orders; acc − 0.25 with team CI) and pooled AUROC, by group. Controls: probe trained on
  within-row shuffled labels (default_rng(37); evaluated against the true labels) and probe trained on control papers only
  (evaluated on all). L*_probe = earliest probe layer with CI lower of (acc − 0.25) > 0 there and at all later probe layers
  (main probe, target papers). Caveat: a distractor list is the true list of another paper and may occur in training papers.

## 9. Run order and cost
CPU prompt build + checks → tiny full pipeline on CPU → lock → 1 real shard (50 papers; trial: timing, parity, enable_thinking
diagnostic) on one A100-80GB → if the projected total is ≤ 2.5 GPU-h, the full chain is submitted automatically: 2 GPU jobs over
the remaining shards → CPU gate (resubmits missing shards, ≤ 4 rounds, then stops) → CPU probe → CPU analysis. If the
projection exceeds 2.5 GPU-h: stop and ask the user. Design estimate ≈ 1.5 GPU-h (range 1.0–2.5). Every job
`--mail-type=END,FAIL`, skip-if-done per shard, atomic saves.

## 10. Deviations policy
Changes after lock go to `prereg_addendum38_deviations.md` (D38-1, …) with date, reason, and whether any data of the affected
part had been seen. Check misses are WARN (section 7), not deviations. A change of positions, readouts, the primary metric,
thresholds, the sample or the prompt after any real-model data = deviation that makes the affected result exploratory.

## 11. Implementation notes (ambiguities resolved before the lock)
- Original code absent: prompt rebuilt from `step1_README.md`; the full README sample prompt (order 0 of paper e7f41e22…) is
  reproduced byte for byte by the builder (CPU check, `raw/e1mc/config/build.json`). Not recoverable from the package and
  therefore inferred, checked only by parity: the chat-template call (one user message, no system message,
  `add_generation_prompt=True`), `enable_thinking=False` (the stored letter mass is ≈ 1.00 and the 5th top token is "Answer";
  with thinking on, the generation prompt would end at "assistant\n" and the model would first write "<think>"), the
  truncation rule (> 8 names → 8 + ", et al.": the README sample shows 9-, 11- and 13-name lists cut at 8; lists of exactly
  8 names are shown in full), and the batching of the label run (unknown; here the 4 orders of a paper are one unpadded
  batch, equal token counts for 1,200/1,200 papers).
- Letter readout uses the no-space letter tokens (ids 32–35) for ranks; the stored probabilities show " A"-type tokens at
  ~1e-14, so they only enter the lpm metric and parity (summed as in the label run).
- "At the final 'Answer:' position" (design) → primary = last prompt token (the stored probabilities are read there); the
  ":" token of "Answer:" is a secondary position.
- J-lens transport in float32 per call (J_l cast to fp32 on the fly; the lens file is bf16), then `model.unembed` as Stage 10.
- Probe layers reduced to 18 (every 4th + 62, 63) to keep the residual store at ≈ 3.5 GB fp16 and the CPU ridge fits short;
  letter readouts are at all 64 layers.
- Team folds: `group_folds` has no archived assignment for this 1,200-paper set (it warns that tie order may depend on the
  CPU), so the fold of every paper was computed once and frozen in `folds.json` (5 folds × 240 papers) before the lock.
- Sample: prereg16 sample B file order is kept within its 30 addendum-16 shards; C papers dropped, then re-cut into 24 shards
  of 50 (mixing target and control). Groups re-checked against the cohort `group_tight` (all match) and all R0.
- Token counts (MC, no-think): min 345, median 402, max 563.
- Tiny test (random 64-layer model, fp32, CPU, 2 papers per shard): all checks PASS (batched vs single max |Δlp| 1.9e-6;
  option-end residual vs direct block output max |Δ| 9.9e-5; skip-if-done; probe; analysis). Parity on the random model 0.04
  (expected; WARN only).
- Not done (design items): split by distractor kind (only one kind exists in `mc_team.jsonl`; truncation split instead);
  team_b / coauthor kinds not run.

## 12. Files (new files only; nothing existing is edited)
- locked text: `391_groups/config/prereg_addendum38.md` + `.sha256`.
- code: `~/jlens_work/13_stage13/e1mc.py` (build / run / trial / gate / launch / probe / analyze / tiny; imports
  `a18b_common.py` → frozen `361_stage11.py` → `351_stage10.py` read-only), `e1mc_gpu.sbatch`, `e1mc_cpu.sbatch`.
- config (written before the lock, sha256 in `build.json`): `381_stage13/raw/e1mc/config/{sample.parquet, prompts.parquet,
  folds.json, variant.json, build.json}`.
- outputs: `381_stage13/raw/e1mc/{read,res,probe}/`, `trial.json`, `chain.json`; summary `381_stage13/summary_e1mc/`
  (`e1mc_report.md`, `verdict.json`, `e1mc_layers.csv`, `e1mc_profile.png`); logs `381_stage13/logs/e1mc/`.
