# Addendum 41 (LOCKED 2026-12-03) — is "readable but not written" specific to recognised papers? Citation-matched target vs control

Status: LOCKED (user-approved 2026-12-03: per-bin cap 100; U1 = TC of the push difference W_PS − W_P0). sha256 in prereg_addendum41.md.sha256; read-only. Written before any data of this design
exist. Implementation: new file `~/jlens_work/13_stage13/a41_tc.py`, reusing a40_writeout.py read-only (same prompts, same
recording, same W and probe definitions). Bug-only fixes after the lock, each a deviation D41-k. Everything not here is exploratory.

## 0. Background
Addendum 40 (locked, 300 target / 300 control): T1 W_PS − W_P0 +2.16, T2 W_P0 +0.07 bounded, T3 P_P0 +0.031 → "readable but not
written". Target − control was secondary and inconclusive: W_PS − W_P0 +0.63 [−0.09, +1.38], P_P0 +0.033 [−0.004, +0.073]; control
papers also show a PS push (+0.79). a40 controls sat mostly in low-citation bins (6 usable bins). Exploratory follow-ups on a40
(summary_a40_followup/): name type matters (given-first: P0 readable +0.096 and a P0 push +0.73 also in control; initial-first:
neither); true vs deleted comparisons are confounded by final-norm scale (ratio 1.29), so deleted is not used for W here.

## 1. Questions
Q1: is the write-out asymmetry (W_PS − W_P0) larger for recognised than for citation-matched not-recognised papers?
Q2: is the P0 readability (P_P0) larger for recognised than for matched control papers?
Q3: is the (absent) P0 push the same in both groups (target − control bounded), i.e. "not written at P0" is not a recognition effect?

## 2. Sample (frozen after the lock)
- Frame: cohort papers with group_tight ∈ {target, control}, excluding every paper already measured at P0/PS (a18b sample600,
  prereg40_sample incl. parity). Papers used in addenda 16/39 (different prompts, no P0/PS readout) are allowed (stated as a limit).
- Citation matching: 11 citation bins 0-2 … 1025-2048 (bins 2049+ excluded: < 10 controls). Per bin k_b = min(100, available
  controls in bin); draw k_b controls and k_b targets in that bin (equal counts per bin = exact bin matching). Expected ≈ 1,020 per
  group (bins 513-1024 and 1025-2048 limited to 23 / 29 by controls). numpy default_rng(1241); stream: bins in order, controls then
  targets, rng.permutation of candidates in paper_id order; papers failing the genbattery chain rule replaced by the next in the
  permutation (count reported).
- Within-bin nearest-log-citation pairing is stored for a paired secondary analysis.
- Shards of 25 papers; parity shard 99 = first 25 papers of prereg40_sample (checks only).
- Stored `prereg41_sample.parquet` (+ .sha256, read-only), `prereg41_freeze.json`.

## 3. Runs and quantities
Exactly as addendum 40 §3–§4 (chain prompt, teacher forcing; title conditions true, false_0 … false_4, deleted; W_q = Σ L56–63
fixed-scale MLP push on the gold token, true − false_0; probe P_q = mean TS-MRR L56–62, set ii, ridge cross-fitted over team folds,
fitted on true-title rows of BOTH groups together).

## 4. Decision rules (fixed at the lock)
- Target − control = within-citation-bin difference with equal bin weights (bins matched by design), team cluster bootstrap 2,000
  (`a18b_common.Boot`, seed 41), percentile intervals, two-sided bootstrap p.
- Primary family (Holm over 3, α = 0.05):
  - U1: TC[W_PS − W_P0] > 0. δ = 0.5 logit.
  - U2: TC[P_P0] > 0. δ = 0.01 MRR.
  - U3: Holm-adjusted CI of TC[W_P0] inside (−0.5, +0.5) → "the P0 push does not differ by recognition (bounded)"; p = TOST p.
- Verdict labels as addendum 40 (supported / small / no effect (bounded) / inconclusive / reversed).
- Readings (fixed now):
  - U1 and U2 supported → "readable but not written is recognition-specific: recognised papers carry more readable first-author
    information at the initial position and a larger write-out gap than citation-matched unrecognised papers".
  - U1 not supported and its Holm CI inside (−δ, +δ) → "the write-out asymmetry is a general name-writing behaviour, not
    specific to recognised papers" (the locked a40 headline then describes name writing in general, not "knows but cannot say").
  - U2 not supported (bounded) → "P0 readability is not recognition-specific".
  - U3 bounded → "absence of a P0 push holds equally in both groups".
  - Any story / table / deck change needs user approval.

## 5. Secondary (pre-specified, no adjustment)
- Name-type strata (initial-first / given-first, role of the first author's token 0): U1–U3 quantities per stratum and group, n
  reported (answers the a40 follow-up B on fresh papers; "two mechanisms" suggested only if both W_P0 and P_P0 differ by type in
  target, as the a40 follow-up rule).
- Paired nearest-log-citation analysis of U1–U3; per-group values of W_P0, W_PS, P_P0, P_PS; mean of false_0…4 in place of false_0;
  per-layer W and probe curves by group; citation as a continuous moderator within target.

## 6. Checks (WARN only)
Parity shard vs a40 stored values (gold logit, rank, W, exact); DLA sum = gold logit; probe alpha not at grid edge; 49 distractors
per paper; tiny CPU test of the full pipeline.

## 7. Budget and process
CPU precheck → tiny → trial (shard 0 + parity) → rest only if projected ≤ 0.8 A100-80GB GPU-h (≈ 2,040 papers; a40 cost 0.14
GPU-h per 600); else stop and report. Outputs `381_stage13/raw/a41/`, `381_stage13/summary_a41/`.

## 8. Limits (stated in advance)
"Recognised" is defined by Stage 10/11 outputs (group_tight), not independently; controls are scarce above 512 citations, so the
high-citation range rests on few bins; teacher forcing, one prompt format, direct effects only, weak probe (±0.03 MRR in a40);
papers from addenda 16/39 are reused (different prompts).
