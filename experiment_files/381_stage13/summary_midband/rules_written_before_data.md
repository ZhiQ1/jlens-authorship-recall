# Mid-band (L50–L62) write-out — reading rules written BEFORE any result (EXPLORATORY)

Written 2026-12-03 by a helper, before computing any midband quantity. Only the a40 file keys/shapes were inspected (no values).
Everything here is exploratory (post hoc on the addendum 40 data); nothing is a locked test. sha256 of this file is recorded in
`rules_written_before_data.md.sha256`; the file is made read-only.

## Data and definitions
- Data: addendum 40 fresh sample, `381_stage13/raw/a40/shard_000..023.npz` (parity shard 99 excluded); 300 target / 300 control.
  Conditions used: true, false_0 (primary contrast), delete (secondary). Positions P0 (predicts the first author's first token)
  and PS (predicts the surname's first token).
- Block write of layer l (l = 50..62): w_l = resid_l − resid_{l−1} (block outputs; resid stored fp16 at L44–L62).
  **This is attention + MLP combined** (only residuals are stored). L63 is not stored → not available.
- Vocabulary projection: logit_l = rms_true(q) · (γ ⊙ w_l) · W_Uᵀ, γ = final-norm weight, rms_true = the true run's final-norm
  scale at that position (same scale for every condition; it does not change any top-k ranking).
- Title-specific write: Δ_l = w_l(true) − w_l(false_0) (and true − delete, secondary).
- Bands: A = L52–L56 ("between title read and name written"), B = L57–L61 ("name written"). Band value = sum over its layers.
- Gold projection of Δ (fixed true-run scale): taken from the stored per-layer attention+MLP DLA (exact), i.e.
  Σ_l (attn+mlp)_true − (attn+mlp)_false0, times rms_true. Check: residual-difference version vs stored DLA (WARN only).
- Name direction (choice fixed now): position-matched mean direction in the γ-weighted unembedding, centred:
  n_q = mean_{t∈N_q} γ⊙W_U[t] − mean_{all v} γ⊙W_U[v]; N_P0 = unique first-author first tokens (token_index 0) of all cohort
  papers; N_PS = unique first-author surname_first tokens of all cohort papers. Score = rms_true · Δ·n_q = average logit change
  of name tokens relative to the average vocabulary token. Also reported for the raw true write w_l.
- Token categories (fixed, applied to the decoded token with surrounding whitespace stripped, in this order):
  1. format: empty after stripping (space/newline), or all characters are punctuation (Unicode category P* or S*), or
     lower-case text in {and, et, al, al., &}.
  2. initial: a single upper-case letter, optionally followed by ".".
  3. name-like: token id in the set of cohort name tokens with role given_first / surname_first / particle_first (any author),
     OR a capitalised alphabetic piece (first char upper-case letter, all letters, length ≥ 2).
  4. other: everything else.
  Baselines: (a) category shares over the whole vocabulary; (b) top-50 of 200 random Gaussian directions pushed through the same
  γ⊙W_U (the realistic "no structure" baseline). Enrichment = share / random-direction share.
- Intervals: author-team cluster bootstrap 2,000 draws (a18b_common.Boot, seed 43); target − control = within citation bins,
  Stage 10 weights, ≥ 20 papers per group and bin (Boot.tc(min_n=20)), as in the a40 analysis.

## Quantities
T1 (categories): per paper, layer 50..62, position, condition ∈ {true, false_0, delete} and Δ = true − false_0: shares of the
   four categories among the top-50 tokens of logit_l (and of the band sums A, B). Means by group.
T2 (band A vs B, target vs control): ‖Δ_band‖ (residual norm), ‖Δ_band‖/‖w_band(true)‖, gold projection of Δ_band
   (fixed scale), name-direction projection of Δ_band; per group mean and target − control (within bins).
T3 (overlap): cos(Δ_A, Δ_B) per paper vs cross-paper baseline (paper i's Δ_A with paper π(i)'s Δ_B, π a fixed random
   derangement within the same group, seed 43); per-paper difference same − cross bootstrapped. Layer × layer cosine matrix of
   Δ_l (L50–62), same paper averaged, and the cross-paper version.

## Reading rules (applied literally; "CI" = 95% team-bootstrap CI)
Primary position for the question is PS (where L57–61 write the surname); P0 reported alongside.

R-format (supports H-format) — all of:
  F1 band-A true write: (name-like + initial) share among top-50 ≥ 2× its random-direction share, OR format share ≥ 2× its
     random-direction share;
  F2 these band-A true-write shares are similar across conditions (|true − false_0| and |true − delete| < 0.05 absolute, mean
     over target papers) and across groups (|target − control| < 0.05, or its CI includes 0);
  F3 band-A title-specific gold push (target, PS) is small: CI includes 0, or |estimate| < 0.5 logit.

R-lookup (supports H-lookup) — all of:
  L1 band-A title-specific gold push (fixed scale) at PS (or P0) for target: CI > 0 and estimate ≥ 0.5 logit;
  L2 recognised vs not: target − control of that push CI > 0 (if L1 holds but L2 does not: "title-specific but not
     recognition-specific" → reported as "lookup-like, weak");
  L3 Δ_A's top-50 contain more name-like/initial tokens than the random baseline (≥ 1.5×), OR the name-direction projection of
     Δ_A for target has CI > 0.

R-other (supports H-other): neither F1 nor L1 holds (band-A writes are not enriched in name/initial/format tokens and carry no
  title-specific gold push).

Mixed: if both R-format (F1, F2) and L1 hold, report "both: format-type write plus a title-specific component"; give the
  shares and the push separately. Any other combination is reported as "not determined by these rules" with the numbers.

Overlap (T3):
  O+ same-paper cos(Δ_A, Δ_B) − cross-paper cos: CI > 0 → band A and band B carry a shared paper-specific direction
     (consistent with A preparing what B writes). O0 CI includes 0 → no paper-specific overlap detectable.
  The layer × layer matrix is descriptive (block structure noted, no test).

GPU neuron dump (task 3, optional): run only if L1 holds AND O+ holds (then "same neurons?" is a live question); otherwise not
  run and the report says so. Budget ≤ 0.3 GPU-h by projection from a 1-shard trial; above that stop and report.

## Checks (WARN only; numbers and thresholds kept)
C1 residual-difference gold projection vs stored attn+mlp DLA (unscaled): share of rows with |diff| ≤ 0.05 + 0.02·|value|
   ≥ 0.95 (fp16 residual rounding). C2 no inf/nan in the residuals used. C3 group labels = group_tight. C4 N_P0 / N_PS sizes.

## Caveats known in advance
Attention + MLP combined (no MLP-only block write); direct (logit-lens) reading only, ignores what later layers do with a
write; teacher forcing; top-50 categories depend on a heuristic token classifier; single prompt format; L63 not stored.
