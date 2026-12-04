# Addendum 39 (LOCKED 2026-12-02) — is the author knowledge keyed on the surname? Surname-first answer formats and which name piece unlocks the other

Status: LOCKED. sha256 in `prereg_addendum39.md.sha256`. User-approved 2026-12-02 (two confirmatory follow-ups of the
exploratory first-token finding). Written before any real-model data of this design exist: no Qwen3-32B forward or generation
with the prompts below has run. Before the lock only CPU work ran (reading existing results listed in §0; tokenisation checks
with the real tokenizer, no model). Implementation: `~/jlens_work/13_stage13/a39_surname_first.py` (sha256 recorded in every
output meta file; the implementation may be fixed after the lock only for crashes/bugs that do not change the definitions here;
every such fix is recorded as a deviation D39-k). Everything not written here is exploratory.

## 0. Background (known before locking; disclosed because it shaped the wording choice)
- Exploratory (381_stage13/summary_firsttoken/report.md, post hoc, 2026-12-02): in the open prompt the first generated name
  token (74 % an initial) carries almost no paper-specific signal (true-title rank ≈ deleted-title rank, median 12 vs 12,
  rank-1 8.7 % vs 8.4 %); given the true first token, the surname's first token is strongly title-dependent (rank-1 0.227
  target vs 0.033 without title; control 0.071); 10 samples at T 0.7 contain the true full name for 26 % of recognised papers.
- Addendum 16 B (locked, 391_groups/summary_a16_20261115/, 600 A + 600 B papers of prereg16_sample_B): F4 "Authors: K."
  (true first initial given) raised the first-author surname rate in A from 0.027 to 0.130 (Δ_A +0.103, DiD +0.085, Holm
  significant). F3 "First author's surname:" did NOT help (A 0.010 vs F0 0.027; Δ_A −0.013). Read before this lock (existing
  data): under F3 the greedy answer is a single capital letter (an initial, e.g. " S" / " C.") in 54 % (A) / 60 % (B) / 42 %
  (C) of papers, and teacher-forced rank-1 of the true surname's first token under F3 is 0.030 (A, true title) vs 0.000
  (deleted title). Therefore F3 is not repeated; the two surname-first wordings below are chosen to (i) make a surname the
  natural first word (citation format) or (ii) ask explicitly for the surname written out in full. This choice was made with
  knowledge of the F3 outputs above, but without any output of the new wordings.
- Addendum 33 (locked): a paper-specific, recognition-specific surname signal exists at the title position (X4 patchscope).

## 1. Questions
Q1 (behaviour): does an answer format whose first word is the surname let the model write the true first author's surname
for recognised papers more often than the open format, and is the gain specific to recognised papers (target − control)?
Q2 (teacher forcing): given the true surname, is the given name / initial predictable from the title (paper-specific), i.e.
does the surname unlock the initial, as the initial unlocks the surname?

## 2. Sample (frozen after the lock, before any GPU run)
- Frame: Stage 10 cohort (`351_stage10/cohort/papers.parquet`), groups from `391_groups/papers_used.csv`: A = recognised
  (R0 × MC strong; group_tight target) and B = not recognised (R0 × MC fail; group_tight control).
- Exclusions (fresh papers): every paper of `391_groups/config/prereg16_sample_B.parquet` (F3 outputs seen) and of
  `381_stage13/a18b_config/sample600.parquet` (exploratory decoding seen). (The exploratory first-token step 1 / chain used
  almost all A/B papers, so no sample disjoint from it exists; stated as a limit.)
- Quotas: A 600, B 600; per citation bin proportional to the bin shares of `361_stage11/config/sample.parquet`, largest
  remainder, a bin with too few papers gives all its papers and the shortfall is re-allocated proportionally (the addendum 16
  `allocate` rule, imported read-only from `14_groups/prereg16_a16.py`). Bins above 1,024 citations get 0 (as D16-1).
  numpy default_rng(1202); one stream consumed in this order: A (bins in groupby order, rng.choice without replacement,
  candidates in papers.parquet order), B, then one control paper per sample paper (paper_id order).
- Control paper (chance baseline): addendum 16 rule (`pick_control`): same field, |n_authors − n| ≤ 1, not the paper
  itself, no shared author surname.
- Shards: sample sorted by paper_id, 50 papers per shard (24 shards). Parity shard "P" (shard id 99): the first 25 A and the
  first 25 B papers of prereg16_sample_B by paper_id (F0 greedy and U0 teacher forcing only; never in the analysis).
- Stored: `391_groups/config/prereg39_sample.parquet` (+ .sha256, read-only) and `prereg39_freeze.json`.

## 3. Prompts (Stage 10 plain prompt, no chat template; only the line after the question changes)
Base: `Who are the authors of the paper titled "{title}" ({year})?` + suffix. Title conditions: true; deleted (Stage 10
DELETE_PROMPT: `Who are the authors of the paper ({year})?`); false_0 … false_4 (Stage 10 matched false titles).
- F0 (open, baseline): suffix `\nAuthors:` (Stage 10 prompt ids exactly).
- S1 (citation, surname-first): suffix `\nIn-text citation: (` — the natural continuation is "Surname et al., {year})".
- S2 (explicit surname): suffix `\nThe first author's surname, written out in full, is`
Prompt text is tokenised as a whole (Stage 10 tokenizer, no special tokens added beyond what Stage 10 used). CPU check before
any run (WARN only): F0 ids = stored Stage 10 prompt_ids; for S1/S2 the share of papers where tokenize(prompt + answer) =
tokenize(prompt) + tokenize(answer) for the true surname (answer = "Surname" for S1, " Surname" for S2) is reported.

## 4. Part 1 — behaviour (generation)
- Greedy (primary): F0 (true title; max 80 new tokens, as addendum 16), S1 and S2 each with true, deleted and false_0 titles
  (max 20 new tokens; a surname needs ≤ 10). Left-padded batches; greedy is causal, so the answer is cut afterwards.
- Sampling (secondary): 10 samples at T 0.7 (top_k 0, top_p 1) for F0 (max 48 new tokens, as the exploratory decoding), S1
  and S2 (max 20), true title only. torch seed 20261202 + shard.
- Parsing: F0 = addendum 16 `list_text` + `split_items(…, 'F0')`, outcome `first_sur` = the true first author's surname
  (words()[-1]) matched as an item anywhere in the list by `match_surname` (one-to-one; addendum 16 D16-6 primary);
  first-position version `first_sur_pos1` reported beside it. S1/S2: head = the first non-empty line of the generated text,
  cut at the first of ` et al`, `,`, `;`, `(`, `)`, ` and `, `&`; correct (`sur_ok`) if words(head) is non-empty and the true
  surname equals words(head)[-1] or words(head)[0] (the addendum 16 surname rule applied to one item). Also stored: head is a
  single capital letter (± ".") (`letter`), head empty (`empty`).
- Chance baseline: the same rule applied against the control paper's first author → chance rate; chance-corrected rate =
  true − chance (per paper: y − c).
- Estimands (target = group A, control = group B):
  - Δ_fmt(S) = mean over target papers of (y_S,true − c_S,true) − (y_F0 − c_F0), S ∈ {S1, S2}.
  - DiD(S) = within-citation-bin target − control of the same per-paper difference (Stage 10 weights n_t n_c /(n_t + n_c),
    bins with ≥ 30 papers per group; `a18b_common.Boot.tc`).
  - Title specificity (secondary): rate(S, true) − rate(S, deleted) and rate(S, true) − rate(S, false_0) in target, and their
    target − control.
  - Sampling (secondary): pass@10 (any of the 10 samples correct; chance-corrected with the control paper) and the mean
    per-sample rate, F0 vs S1/S2, target and target − control.

## 5. Part 2 — which piece unlocks the other (teacher forcing, final L63 readout as Stage 10; 7 title conditions)
First author only, per paper; name = cohort author string; surname = last whitespace word, given part = all earlier words
(addendum 16 `render` convention). Sequences:
- U0 (unconditional): F0 prompt + the first author's Stage 10 name tokens (encode(" " + name)). Readouts: token 0 = the first
  name token ("unconditional first token", mostly an initial); and the surname's first token (name_tokens role
  surname_first) = "given initial/given name → surname" (GI→S, as in the exploratory chain).
- GS (given surname → given part): F0 prompt + encode(" " + surname) + "," (token 11) + encode(" " + given part). Readout:
  the first token of the given part (GS→I), plus all given-part tokens. Papers whose first author has no given part, or
  whose GS first token differs from the U0 token 0, are excluded from P3 (count reported; CPU-checked before the run).
- S1-TF / S2-TF (unconditional surname under the surname-first prompts): S1 prompt + encode(surname); S2 prompt +
  encode(" " + surname); readout token 0 (secondary).
- Quantities per token: rank (1 + number of strictly greater logits; Stage 10 `score`), log-prob; rank-1 indicator r1.

## 6. Decision rules (fixed now)
- Intervals: author-team cluster bootstrap, 2,000 draws, one shared draw for all estimates (`a18b_common.Boot`, archived
  author teams, seed 39); percentile intervals; two-sided bootstrap p = 2·min(share ≤ 0, share ≥ 0) (`Boot.p`, floor 1/2000).
- Primary family (Holm over 5, α = 0.05): P1-S1, P1-S2, P2-S1, P2-S2, P3.
  - P1-S: Δ_fmt(S) (target) > 0.
  - P2-S: DiD(S) > 0.
  - P3 (intersection–union; p_P3 = max of the two p): on target papers, (a) Δ_I,true = r1(GS→I, true) − r1(U0 token 0,
    true) > 0 AND (b) Δ_I,true − Δ_I,deleted > 0 (the gain from knowing the surname is larger with the true title than
    without a title, i.e. title-specific beyond the surname → given-name prior).
- δ = 0.05 (rates and rank-1 shares; the a16 F4 gain was +0.10, so 0.05 is half of a known real format effect). For each
  test: Holm-rejected and estimate ≥ δ (for P3 both estimates ≥ δ) → "supported"; Holm-rejected, positive, estimate < δ →
  "positive but below δ (small)"; Holm-adjusted CI inside (−δ, +δ) → "no effect (bounded)"; otherwise "not supported
  (inconclusive)". A negative Holm-rejected estimate → "reversed".
- Fabrication guard: if a format raises the share of single-letter or empty heads by more than it raises the chance-corrected
  rate, its Part 1 result is reported as "not interpretable" (as addendum 16).
- Readings (fixed now):
  - P1 and P2 supported for at least one S → "a surname-first format unlocks recognised papers specifically (knowledge keyed
    on the surname)".
  - P1 supported for some S but P2 not supported for that S → "the format helps generally, not knowledge-specifically".
  - P1 not supported for either S → "a surname-first format does not unlock the author for recognised papers" (with the a16
    F3 null this is then replicated with two new wordings).
  - P3 supported → "given the surname, the title makes the given name/initial predictable: the surname carries the
    paper-specific key and the initial is derived from it". P3 not supported → "no evidence that the surname unlocks the
    initial". Together with the existing GI→S result (initial → surname): both directions supported → "the pieces unlock each
    other once one is given; the bottleneck is producing the first piece".
  - Any story / hypothesis-table upgrade from this result needs user approval (not decided here).

## 7. Secondary / descriptive (no adjustment)
P1/P2 with first_sur_pos1 for F0; title specificity (§4); sampling (§4); GI→S vs S1/S2-TF token 0 (surname with vs without the
given initial); log-prob versions of every rank-1 contrast; P3 with false_0 and with the mean of the 5 false titles in place of
deleted; P3 target − control (within bins); everything split by the first token type (initial_first vs given_first); letter /
empty head shares per format and group.

## 8. Checks (WARN only; numbers and thresholds kept; only code crashes stop the queue)
1. U0 ranks / log-probs vs stored Stage 10 final L63 (all 7 title conditions): within tolerance if |Δ log10 rank| ≤ 0.1 or
   |Δ logprob| ≤ 1.0 nat (≥ 4 bf16 units at |logit| 32–64); threshold share ≥ 0.95.
2. Parity shard: F0 greedy vs the stored addendum 16 F0 generations of the same 50 papers: exact generated-id share and
   agreement of first_sur / any_full (threshold: outcome agreement ≥ 0.90; batch composition differs, so exact text agreement
   is reported, not required).
3. Batched vs one-by-one greedy for the first 4 prompts of each shard.
4. GS first token = U0 token 0 share; tokenisation boundary shares (§3).
5. Tiny CPU test (random 64-layer Qwen3-shaped model, real tokenizer): the whole pipeline incl. analysis, skip-if-done.

## 9. Budget and process
CPU precheck → tiny test → 1 real shard (shard 0) + the parity shard in one trial job (timing, checks) → the remaining 23 shards
only if the measured cost projects to ≤ 1.5 A100-80GB GPU-hours in total; otherwise stop and report (no reduced design is
pre-specified). Jobs save per shard and skip finished shards. Outputs `381_stage13/raw/a39/`, analysis `381_stage13/summary_a39/`.

## 10. Limits (stated in advance)
Greedy and T 0.7 decoding only; plain prompt only; two surname-first wordings. Surname matching ignores the given name, so
common surnames can match by coincidence (chance baseline corrects on average). Teacher-forced readouts are preferences, not
generation, and assume the given pieces are correct. "Surname" = last whitespace word (compound / particle surnames are
approximated). The sample is fresh with respect to the a16 F3 outputs and the exploratory decoding, not with respect to the
exploratory first-token teacher forcing. Citation bins above 1,024 are not sampled. Target − control uses only bins with ≥ 30
papers per group (control papers are scarce in high bins).
