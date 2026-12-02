# Pre-registration addendum 35 — LOCKED: E2-ext, is this paper's author knowledge already in the name-position state, or looked up in the L57–L61 MLP weights? (gap ①)

Locked 2026-12-01 (EST), user-approved 2026-12-01 ("E2-ext", design `~/jlens_work/27_v67/new_experiments_assessment.md`
section "### E2-ext", G primary / S⊘M auxiliary). Written before any real-model data of this test: no real-model forward of
this design has run. Before the lock only the CPU tiny test on a random 64-layer model ran (to fix the implementation; it
carries no information about Qwen3-32B); the implementation notes below come from that test. Lock file: `prereg_addendum35.md.sha256`. Replaces the earlier E2 draft (its arms (a), (b),
(c), (e) are contained here as M, S⊘M@56, S@56 and the different-paper donor); E2's made-up-title donor (d) is NOT included
(user decision). Everything not written here is exploratory.

## 1. Question
- Q-A: does the name-position state (residual stream at the name positions, from the true-title run) already carry the
  paper-specific author knowledge before L57?
- Q-B: or do the L57–L61 MLP outputs add it (knowledge in the MLP weights, looked up from a query that arrives in the state)?
A plain "state swap vs MLP-output swap" cannot separate the two (both predict high recovery for both swaps). Primary test:
a paper-general linear writer G; auxiliary: the frozen-MLP arm S⊘M read as a layer profile; specificity: different-paper and
random donors.

## 2. Sample, titles, positions
- Sample: `381_stage13/a18b_config/sample600.parquet` (600 papers, 300 target + 300 control, 30 + 30 per citation bin, seed
  1817; 24 shards of 25 papers), the same papers as a18b items 3/4/6 (slides 95–97, 104, 122). 2,224 author contexts,
  9,889 name-token rows (counted on the cohort name-token table).
- Title conditions: true and the five matched false titles false_0 … false_4 (Stage 10 frozen condition prompts, Stage 10
  name format, teacher forcing of every author of the paper; contexts = `361_stage11.contexts_of`).
- "Name positions" (= swap positions, all arms): for false title k, the last n positions of the teacher-forced sequence, n =
  `tails_for(paper, false_k) + len(name) − 1` (a18b item 6 / item 3 "whole tail"): the aligned post-title prompt tail
  ('" (year)?\nAuthors:', bounded by the title positions of both prompts and by the common suffix) plus every teacher-forced
  name input. Title positions stay false in every arm. True-run values are taken at the end-aligned positions of an
  unpatched true-title forward of the same paper with the same teacher-forced names.

## 3. Layer convention and hook path (fixed)
- S@l = the residual state AFTER block l (block-l output, forward hook on decoder layer l) = the input of block l+1. This is
  the put-back test's layer label (Stage 11 E1 / Stage 12 P1 / a18b item 3 "whole tail @ l"), so S@48 / S@52 reproduce
  R(L48) / R(L52). S@56 = residual entering L57 = the state s used by G. (Implementation note: the design text says
  "pre-hook on layer l"; that would shift every label by one block and would not reproduce R(l); the put-back convention is
  used, closest to item 3/6.)
- MLP output of layer j = output of `model.layers[j].mlp` (the term added to the residual), j ∈ {57, …, 61}.
- Freezing (S⊘M) = only the L57–L61 MLP outputs at the name positions are set to the unpatched false-run values; L62–L63
  MLPs and ALL attention layers (including L57–L61 attention) stay free; positions outside the name positions are untouched.
- Unpatched false-run values inside a patched batch are taken from element 0 of the same batch ("none", unpatched false_k),
  read at hook time (identical GEMM shapes, so clamping to "none" is exact in bf16).

## 4. Arms
Pass 1, per false title k (one batch of 24 rows on the false_k sequence; rows in this order):
| # | arm | what is set at the name positions |
|---|---|---|
| 0 | none | nothing (unpatched false_k) |
| 1 | beta0 | hooks of S@56 and of all five MLP sites active with strength 0 (value = current + 0·(donor − current)); hard check |
| 2–5 | S@l, l ∈ {40, 48, 52, 56} | block-l output ← true run |
| 6–9 | S⊘M@l, l ∈ {40, 48, 52, 56} | as S@l, plus L57–L61 MLP outputs ← unpatched false (row 0) |
| 10 | M | L57–L61 MLP outputs ← true run (all five; residual entering L57 stays false) |
| 11–15 | M@j, j ∈ {57, …, 61} | MLP output of layer j alone ← true run |
| 16–17 | S+M@l, l ∈ {40, 48} | S@l and M together |
| 18 | dp:S@48 | block-48 output ← false_j run (different-paper donor) |
| 19 | dp:S@56 | block-56 output ← false_j run |
| 20 | dp:M | L57–L61 MLP outputs ← false_j run |
| 21 | dp:S⊘M@56 | block-56 output ← false_j run, MLP L57–L61 ← unpatched false_k (row 0) |
| 22 | rand:S@56 | block-56 output ← s_F + ‖s_T − s_F‖ · r̂ per position |
| 23 | rand:M | MLP output j ← o_F,j + ‖o_T,j − o_F,j‖ · r̂ per position and layer |
- Different-paper donor: false_j of the same paper (the true title of another real paper, same tier, teacher-forced with
  this paper's names), j = the first of (k + 1, k + 2, k + 3, k + 4) mod 5 that aligns: n ≤ common suffix of the two
  teacher-forced sequences and n ≤ the post-title length of the false_j prompt. If no j aligns, the dp rows of that
  (context, k) are not patched, flagged invalid, dropped from analysis and counted. (Implementation note: the tiny test with
  j = (k + 1) mod 5 dropped 111 of 1,025 pairs (real tokenizer); with this rule 1 of 1,025.
  The chosen j is stored per (context, k).) For every used pair the token ids at the n swapped positions must be identical
  (hard code check: violation = code error, the job stops).
- Random direction r̂: standard normal per position (and per MLP layer), normalised; torch CPU generator seeded by
  35 + (int(paper_id[:8], 16) mod 100000) + 1000·k + 100·context index + site (1 = block 56; 10…14 = MLP 57…61); fixed.
- Per (context, k) pass 1 stores the G fit data at ALL name positions (user decision; ≈ 4–13 GB fp16): Δs = s_T,56 − s_F,56
  and Δo_j = o_T,j − o_F,j (j = 57…61), from unpatched batch-1 forwards, plus paper / context / title / relative-position
  indices.
Pass 2 (after the CPU fit), per false title k, one batch of 5 rows: none, G, G-shuffled, M (same-run reference),
beta0_G (G with a zero map; hard check).
- G: MLP output j ← o_F,j (row 0 at hook time) + M̂_j Δs at the name positions, Δs from unpatched batch-1 forwards of this
  paper. M̂_j = reduced-rank ridge map (rank 256) from Δs to Δo_j, cross-fitted over two author-team folds: papers of fold A
  get the map fitted on fold B and vice versa (no author team on both sides).
- G-shuffled: the same fit on mismatched pairs (Δs of paper p with Δo of paper p′, p′ = a fixed derangement of the papers
  within the same fold: papers sorted by id, put in numpy default_rng(35) random order, each paired with the next one in that
  order (cyclic); rows matched by false title, context index and position relative to ':'; unmatched rows dropped).

## 5. G fit (CPU; fixed now)
- Rows: every stored name position of the training fold, all five false titles; prompt-tail positions only from the first
  author context of each (paper, title) (they are identical in every context; avoids duplicate weight), name-input positions
  from every context. No intercept (Δs = 0 must give Δo = 0).
- Ridge: B(λ) = (XᵀX + λI)⁻¹ XᵀY_j (float64 sufficient statistics). Reduced rank: B_r = B V_r V_rᵀ, V_r = top-256
  eigenvectors of B ᵀXᵀX B (rank min(256, d)).
- λ per layer j from the grid c · tr(XᵀX)/d, c ∈ {1e-4, 1e-3, 1e-2, 1e-1, 1, 10}, chosen by inner 2-fold team CV within the
  training fold (minimum summed held-out squared error of the full-rank ridge map, computed exactly from the sufficient
  statistics), then refitted on the whole training fold and reduced to rank 256. Same procedure for G-shuffled.
  (Implementation note: the full-rank CV criterion avoids 240 eigendecompositions; the rank reduction is applied once to the
  final map.)
- Folds: author teams of the archived `stage13_cpu.group_folds` assignment (as `a18b_common.Boot`); the teams of the 600
  papers are split into two folds by a fixed rule (team order = numpy default_rng(35) permutation; largest team first to the
  fold with fewer papers); inner sub-folds the same way within each fold with seed 351. Written to
  `raw/e2ext/config/folds.parquet` before any real-model run, sha256 recorded.
- Reported (descriptive): held-out R² of M̂_j on the application fold, chosen λ, R² of G-shuffled.

## 6. Readouts
- Primary (teacher-forced, continuous): lp = log-probability (final output, Stage 10 readout: block-63 output → final norm →
  lm_head, float32 log-softmax) of the true first author's surname-first token (role `surname_first`, author_index 0), read at
  the position that predicts it.
- Recovery of arm a, false title k (papers of a group): R_a,k = Σ_p (lp_a − lp_F) / Σ_p (lp_T − lp_F), lp_F = row 0 ("none"),
  lp_T = unpatched batch-1 true forward of the same run. R̄_a = mean over the five false titles of R_a,k.
- Same recovery on the P1 estimand (paper mean of log10(1/rank) over all name tokens, paper means first; item 3 / slides 94–97,
  122) — secondary, for comparison.
- Group contrast (secondary): within-citation-bin target − control (Stage 10 weights n_t n_c / (n_t + n_c), bins with ≥ 30
  papers per group as `a18b_common.Boot.tc`) of the paper values (five-title mean) lp_M − lp_F, lp_G − lp_F, lp_S⊘M@56 − lp_F.
- Direct logit attribution (descriptive, as addendum 31): r_F · ⟨Δ, g ⊙ W_U[t]⟩ at the surname-first predicting position,
  for Δ = o_T,j − o_F,j (M) and Δ = M̂_j Δs (G), r_F = rsqrt(mean(h63²) + ε) of the unpatched false run.
- Behaviour (secondary, descriptive; user decision: included): greedy generation (a16 / a21 generator, up to 80 new tokens,
  EOS stop, Stage 10 prompt ending "Authors:") with the patch applied at the aligned prompt tail only during prefill (true-run
  values do not exist for generated positions). false_0 only; arms: true (true prompt), false (false_0 prompt), S@48, S@56,
  M (prompt tail), S⊘M@56, different-paper donor (dp:S@56 from the first false_j, j = 1…4, aligned with false_0 on the prompt
  tail; papers without an aligned donor are dropped from that arm). Outcomes from `prereg16_a16` (list_text,
  split_items 'F0', score_gen): first author's surname at position 1 (`first_sur_pos1`), first author full at position 1,
  any true author full name. Rates with team CIs by group; base ≈ 4 % in recognised papers → little power, descriptive only.
- Group label = `group_tight` (as a18b item 6 / Boot); "recognised" = target.

## 7. Decision rules (recognised = target papers; user-locked thresholds)
- Precondition: R̄_M (pass 2, same run as G) 95 % CI lower bound ≥ 0.2. Otherwise: "the late-MLP outputs alone are not
  sufficient" and R̄_G / R̄_M is not interpreted (reported only).
- Q1 (primary): ratio Q = R̄_G / R̄_M (each a five-title mean of ratio-of-sums recoveries; Q recomputed in every bootstrap draw).
  - point ≥ 0.6 and CI lower ≥ 0.4 → "the author knowledge is already in the name-position state; the late MLPs write it";
  - point ≤ 0.3 and CI upper ≤ 0.45 → "the late MLPs add paper-specific knowledge (lookup)";
  - otherwise → "shared / not decided"; report the shares R̄_G / R̄_M and R̄_S⊘M@56 / R̄_S@56.
- Q2 (auxiliary): R̄_S⊘M@56 − R̄_dp:S⊘M@56 > 0: point ≥ δ and 95 % CI lower > 0 → "the swapped state helps even with the late
  MLPs frozen".
- Q3 (specificity, 2 tests): Q3a R̄_M − R̄_dp:M > 0; Q3b R̄_S@56 − R̄_dp:S@56 > 0 (pass 1). Specific = point ≥ δ and Holm-
  significant (below).
- Q4 (recognition, secondary): within-bin target − control of lp_G − lp_F (paper five-title mean) with 95 % CI > 0.
- δ = 0.05: recovery differences < 0.05 count as no difference.
- Non-specific gate: if Q3a or Q3b is not "specific", or a random-control recovery (rand:S@56 or rand:M) has 95 % CI lower
  > δ, Q1 is reported with the flag "effect not shown to be paper-specific; no reading of Q-A / Q-B".
- Late MLPs not needed: if R̄_M is low (precondition fails) while R̄_S⊘M@l ≈ R̄_S@l at every l (|diff| < δ), report
  "contradicts the mean-ablation result; hooks re-checked before any reading" (no verdict).

## 8. Statistics and multiplicity
- Author-team cluster bootstrap, 2,000 draws (`a18b_common.Boot`, seed 18, one shared draw matrix → all contrasts paired),
  percentile intervals; five-title mean of per-title ratios computed inside each draw.
- Primary family (Holm, α = 0.05, 3 tests): Q1, Q3a, Q3b. p-values: Q3a/Q3b two-sided bootstrap p = 2·min(share ≤ 0,
  share ≥ 0) (as `Boot.p`); Q1 p = min(2·share(Q < 0.4), 2·share(Q > 0.45)) (the bound that the corresponding verdict needs).
  A Q1 verdict ("state" or "lookup") needs its threshold rule at the 95 % interval AND Holm rejection of its p; if the 95 % rule
  holds but Holm does not, the verdict is "shared / not decided (unadjusted rule met, not after Holm)". Holm-adjusted p-values
  are reported.
- Secondary / descriptive (no adjustment): Q2, Q4, layer profiles of S@l and S⊘M@l, single-layer M@j (non-additive, not
  summed), S+M@l, P1-estimand recoveries, all-paper and control-group values, R0-only sensitivity (recall_level R0 only,
  dropping R1), DLA, generation.

## 9. Hard checks (WARN only unless marked; numbers and thresholds kept; only code crashes stop)
1. beta0 row = none row: identical ranks for ≥ 0.99 of tokens and max |Δlp| ≤ 1.0 (|logit| 32–64 → bf16 spacing 0.25: ≥ 4
   units). Same for beta0_G in pass 2.
2. none row (batch 24) vs unpatched batch-1 false forward: share of equal ranks ≥ 0.75 and share of tokens with |Δlp| ≤ 1.0
   ≥ 0.99 (bf16 batch-shape differences).
3. Parity with the put-back test: S@48 / S@52 P1-estimand recovery (all papers, five-title mean) vs a18b item 3 whole_tail@48 /
   @52 on the same papers (600-paper values 0.804 / 0.988; published 1,186-paper values 0.821 / 0.995 shown for reference):
   |Δ| ≤ 0.02 per shard set; row-level equal-rank share vs item 3 reported (no threshold).
4. Pass-2 M vs pass-1 M recovery (target, primary lp): |Δ| ≤ 0.02.
5. Different-paper donor alignment: hard code check (stop) on any used misaligned position; dropped pairs counted.
6. Tiny CPU test (random 64-layer Qwen3-shaped model, fp32, real tokenizer, full pipeline incl. fit and analysis), tolerance
   1e-4 on lp: (i) beta0 reproduces none exactly and none reproduces the plain false forward; (ii) S⊘M with no state swap
   (block value = own false value) reproduces the false run; (iii) M with donor = self reproduces the base; (iv) G with the
   oracle Δo in place of M̂Δs reproduces M; (v) different-paper donor positions align (identical token ids, dropped count);
   plus skip-if-done, all units written, analysis runs.

## 10. Run order and cost
CPU freeze (folds, derangement) → tiny full pipeline on CPU (checks 9.6) → 1 real shard (25 papers, pass 1 + generation) on
one A100-80GB: timing and checks 9.1–9.3 (WARN only) → if the projected total is ≤ 5 GPU-h, the full chain is submitted
automatically: pass 1 (all shards) and generation → CPU gate (resubmits missing shards, ≤ 4 rounds) → CPU fit of M̂ (team-fold
cross-fitting) → pass 2 (G) → CPU gate → analysis. If the projection exceeds 5 GPU-h: stop and ask the user.
Design estimate ≈ 2.2 GPU-h (range 1.6–3.3): pass 1 ≈ 1.2, pass 2 ≈ 0.35, generation ≈ 0.6. Every job
`--mail-type=END,FAIL`, skip-if-done per shard, atomic saves.

## 11. Deviations policy
Changes after lock go to `prereg_addendum35_deviations.md` (D35-1, …) with date, reason, and whether any data of the affected
part had been seen. Check misses are WARN (section 9), not deviations. A change of thresholds, arms used by Q1–Q4, positions,
or the fit procedure after any real-model data = deviation that makes the affected result exploratory.

## 12. Files (new files only; nothing existing is edited)
- locked text: `391_groups/config/prereg_addendum35.md` + `.sha256`.
- code: `~/jlens_work/13_stage13/e2ext.py` (freeze / pass1 / fit / pass2 / gen / gate / analyze / tiny; imports
  `a18b_common.py`, `11_stage11/361_stage11.py`, `14_groups/prereg16_a16.py` read-only; `tails_for` copied verbatim from
  `a18b_item6.py`),
  `e2ext_gpu.sbatch`, `e2ext_cpu.sbatch` (the gate runs as `e2ext.py gate` inside `e2ext_cpu.sbatch`).
- data: `381_stage13/raw/e2ext/{config,pass1,fit,pass2,gen,maps}/`; summaries `381_stage13/summary_e2ext/`; logs
  `381_stage13/logs/e2ext/`.

## 13. Predictions and reading (from the design; for interpretation only)
| hypothesis | R̄_S@56 | R̄_M | S⊘M profile L40→L56 | R̄_G / R̄_M | controls |
|---|---|---|---|---|---|
| knowledge in the state, late MLPs = generic writer | ≈ 1 | high | rises, > control | ≥ 0.6 | ≈ 0 |
| knowledge in the late-MLP weights (lookup) | ≈ 1 | high ≈ R̄_S@56 | flat ≈ 0 (≤ 0.2) | ≤ 0.3 | ≈ 0 |
| both partial | ≈ 1 | mid–high | intermediate | 0.3–0.6 | ≈ 0 |
Asymmetry (stated in advance): a high R̄_G is strong evidence for "in the state" (a map that never saw these authors cannot
supply them); a low R̄_G is weaker evidence for "lookup" (a generic writer may be nonlinear and missed by a rank-256 linear
map); it is read together with the S⊘M profile and item 6's neuron specificity index. Any reading that changes the story
("以什么形式存着", "谁写出名字") goes to the user before entering the documents.

## 14. Limitations stated in advance
Single model; teacher forcing for the primary readout; linear rank-256 map can underfit a nonlinear generic writer; freezing
the MLP outputs changes what later attention reads; ratios unstable if R̄_M is small (precondition); multi-layer effects are
not additive; generation readout has little power; G fit uses the same 600 papers (cross-fitted by author team, never the
paper's own team).
