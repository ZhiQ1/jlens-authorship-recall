# Pre-registration addendum 37 — LOCKED: E2-ext group B (same-first-author donor, made-up-title donor, deeper freezing)

Locked 2026-12-01 (EST), user-approved 2026-12-01 (via coordinator). Written after the addendum 35/36 results (R̄_M 0.674,
R̄_S⊘M@56 / R̄_S@56 = 0.285, R̄_G 0.041, nonlinear check uninformative) and after the exploratory CPU analyses of
`summary_e2ext/explore_cpu_20261201.md`; BEFORE any real-model forward of this design (only a CPU tiny test on a random model
may run before the lock). Lock file `prereg_addendum37.md.sha256`. Supplements addenda 35/36; changes none of their results.
Same machinery, positions, readout, bootstrap and WARN policy as addendum 35 unless stated.

## 1. Questions
- 1b (per author or per paper?): if the late-MLP outputs (or the state entering L57) come from a run on ANOTHER paper by the
  SAME first author, do they still write this paper's first author, beyond what a topic-matched paper by a different author
  gives?
- 1c (meaning-only key): if they come from the run on a made-up title with the same meaning (addendum 20 fictitious title),
  do the late MLPs supply the authors?
- 1d (read-out path of the ≈ 28 %): with L57–L61 MLPs frozen, the swapped L56 state still recovers R̄_S⊘M@56 ≈ 0.29 of the gap.
  Which path carries it: the L62–L63 MLPs, the late attention (L57–L63), or the direct residual path?

## 2. Samples
- **Run "b600"** (1c, 1d): the addendum 35 600-paper sample (`a18b_config/sample600.parquet`), 24 shards of 25, all author
  contexts, five false titles. 1c uses the 574 papers that have an addendum 20 fictitious title
  (`391_groups/raw/a20v2_freeze/fict_titles.parquet`; prompt = Stage 10 prompt with the fictitious title and this paper's year).
- **Run "bsa"** (1b): eligible recipients from the full cohort (the 600 sample has no pair of papers with the same first author):
  every cohort paper p whose normalised first-author string (NFKD, ascii, lower case, letters only; ≥ 2 words) is shared by at
  least one other cohort paper q (p ≠ q). n = 355 recipients (target 180, control 71, excluded 81, guard 23; all 13 citation
  bins, 8–48 per bin). Donor q: among p's same-first-author papers, those in the same field or sharing another author surname
  ("homonym guard") first, ties broken by numpy default_rng(37); a recipient is "guarded" if its donor passes the guard.
  **Primary set = guarded recipients (n = 150: target 81, control 26, excluded 29, guard 14)**; the full 355 = sensitivity.
  Most cohort first-author strings are initial + surname, so homonyms remain possible (stated limitation). No citation-bin
  matching beyond using every eligible paper (all bins are represented; counts reported).
- Topic-matched different-author donor t (1b control): same field, highest all-mpnet-base-v2 title cosine (cached embeddings
  `summary_explore_x4_source_20261121/emb.npz`, addendum 33 rule), different author team, no shared author surname.
- Different-author real-title donor dp: the addendum 35 donor (first aligned false_j of the same paper).
- Donor runs for q and t: Stage 10 prompt with the donor's title and the RECIPIENT's year (`PROMPT.format(title_q, year_p)`,
  the same frame as the false titles), teacher-forced with the recipient's names; positions end-aligned; alignment rule and
  hard check as addendum 35 (n ≤ common suffix and ≤ donor post-title length; otherwise that arm is dropped for that
  (context, k) and counted).

## 3. Arms (one batch per author context and false title k, on the false_k sequence; name positions = addendum 35)
Run b600 (12 rows): none; beta0 (strength-0 hooks at block 56, MLP 57–61); S@56; S⊘M@56 (MLP 57–61 ← row 0, = addendum 35
reference); S⊘M+@56 (MLP 57–63 ← row 0); S⊘A@56 (attention outputs L57–L63 ← row 0, all MLPs free); S⊘AM@56 (attention
L57–L63 and MLP L57–L63 ← row 0: only the direct residual path); M (MLP 57–61 ← true run); fict:M (MLP 57–61 ← fictitious-title
run); fict:S@56 (block 56 ← fictitious-title run); dp:M; dp:S@56.
Run bsa (10 rows): none; beta0; M (self, true run); S@56 (self); sa:M and sa:S@56 (same-first-author donor q); tp:M and tp:S@56
(topic donor t); dp:M and dp:S@56.
Attention output = first element of `model.layers[l].self_attn` output; "← row 0" = the unpatched false_k value of the same
batch at hook time (exact in bf16).

## 4. Readouts and estimands
Primary: lp of the first author's surname-first token (addendum 35); R_a,k = Σ_p (lp_a − lp_F)/Σ_p (lp_T − lp_F); R̄_a = five-
title mean; author-team bootstrap 2,000 draws (`a18b_common.Boot`, seed 18; paired across arms).
1b secondary (per-paper discriminator, descriptive): the same recovery on the recipient's co-author tokens (authors ≠ first
whose surname does not occur in the donor q's author list): under a per-paper lookup keyed by q's title, q's run supplies q's
author list, i.e. the shared first author but not p's other co-authors.
Groups: b600 = target papers (as addendum 35); bsa = all guarded recipients (primary), target-only and all-355 secondary.

## 5. Decision rules (δ = 0.05; Holm over T1, T2, T3, α = 0.05, two-sided bootstrap p as `Boot.p`)
- **T1 (1b, primary set):** D_auth = R̄_sa:M − R̄_tp:M.
  - D_auth ≥ δ AND Holm-significant > 0 → "the late MLPs write this paper's first author from another paper of the same
    author, beyond topic" (author-level transfer). Joint reading with the co-author readout: if the co-author D (same
    contrast) has 95 % CI upper < δ → "consistent with a lookup that returns the donor paper's author list (shared first
    author only)"; if co-author D ≥ δ with CI lower > 0 → "author-level knowledge beyond the donor paper's list".
  - 95 % CI of D_auth inside (−δ, +δ) → "no author-level transfer beyond topic: knowledge keyed per paper".
  - otherwise → "not decided".
  - Precondition: R̄_M(self) 95 % CI lower ≥ 0.2 in the primary set, else "not interpretable".
- **T2 (1c, target):** D_fict = R̄_fict:M − R̄_dp:M.
  - D_fict ≥ δ AND Holm-significant > 0 → "a meaning-only key makes the late MLPs supply part of the authors"; share
    F = R̄_fict:M / R̄_M reported; F ≥ 0.6 with CI lower ≥ 0.4 → "…most of what the true run supplies".
  - 95 % CI of D_fict inside (−δ, +δ) → "a meaning-only key does not make the late MLPs supply the authors (no more than a
    different real title)".
  - otherwise → "not decided".
- **T3 (1d, target):** D_62 = R̄_S⊘M@56 − R̄_S⊘M+@56 (what the L62–L63 MLPs read out of the swapped state).
  - Decomposition of C = R̄_S⊘M@56 into: L62–L63 MLPs = R̄_S⊘M@56 − R̄_S⊘M+@56; late attention (all MLPs frozen) =
    R̄_S⊘M+@56 − R̄_S⊘AM@56; direct residual path = R̄_S⊘AM@56 (non-additive in general; reported as such).
  - "Main path" = a part that is ≥ 0.5 × C with 95 % CI lower > 0 (for the L62–63 part this also needs T3 Holm-significant);
    if no part qualifies → "mixed paths". Also reported: R̄_S@56 − R̄_S⊘A@56 (attention removed, MLPs free).
- Everything else descriptive (fict:S@56, sa/tp/dp:S@56, dp arms, control groups, all-355 and target-only bsa sets).
- Any story change goes to the user first.

## 6. Hard checks (WARN only; only code crashes stop)
beta0 = none (equal ranks ≥ 0.99, max |Δlp| ≤ 1.0); S⊘M@56 (b600) vs addendum 35 pass 1 (target R̄): |Δ| ≤ 0.02; S@56 and M
(b600) vs addendum 35: |Δ| ≤ 0.02; donor alignment (hard code check); dropped (context, k) per arm counted.
Tiny CPU test (random 64-layer model): beta0 = none; clamp-all-with-no-swap (S⊘AM with block value = own false value)
reproduces none; M via a donor equal to the recipient's own true run reproduces M(self); attention-clamp row with no swap =
none; donors align; analysis runs.

## 7. Cost and order
Tiny → lock → 1 real shard of each run (timing; WARN checks) → if the projected total ≤ 2.5 GPU-h, the rest automatically
(skip-if-done shards; one resubmission round for missing shards) → CPU analysis. Estimate: b600 ≈ 0.9 GPU-h (12 rows; addendum
35 pass 2 took 33.6 min for 5 rows, pass 1 80 min for 24), bsa ≈ 0.6 GPU-h (355 recipients, 10 rows, 2 extra donor forwards).
Over 2.5 GPU-h projected: stop and report.

## 8. Files
Code `~/jlens_work/13_stage13/e2ext_b.py` (new; imports e2ext.py read-only), `e2ext_b_gpu.sbatch`, `e2ext_b_cpu.sbatch`.
Data `381_stage13/raw/e2ext_b/{config,b600,bsa}/`; summary `summary_e2ext/e2ext_b_report.md`, `verdict_b.json`.

## 9. Limitations
Post hoc (written after the addendum 35/36 results); bsa recipients are few (150 primary) and first-author identity rests on
name strings (homonyms possible); a same-author donor paper is also topically close (hence the topic donor) and may itself be
recognised, so a high sa recovery can come from recalling the donor paper's own author list; fictitious titles carry meaning
but may also share rare words; freezing paths are not additive.
