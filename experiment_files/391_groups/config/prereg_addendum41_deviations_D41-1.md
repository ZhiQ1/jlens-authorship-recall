# Addendum 41 — deviations and clarifications log

Prereg: prereg_addendum41.md, sha256 fad09f98231d8e396941d5a1649a82b091fccb81a893df6061042ea45f6e0ea7 (unchanged).
Written 2026-12-03 before the sample freeze and before any data of this design; entries are appended, never edited.
Implementation: ~/jlens_work/13_stage13/a41_tc.py (imports a40_writeout.py read-only; a40 clarifications C40-c..g carry over
where applicable: draw mechanics C40-d, candidate sets C40-e, U3 label when not bounded as C40-f, "mean of false_0…4" applied to
both W and P as C40-g).

## Clarifications of details the prereg leaves open (not changes of any definition)

- C41-a (k_b vs the chain rule; exact bin matching). Counts after the §2 exclusions (sample600 + prereg40_sample incl. parity;
  paper_id column, the files have no ctrl* columns), controls per bin: 0-2 266, 3-4 270, 5-8 247, 9-16 190, 17-32 157,
  33-64 133, 65-128 126, 129-256 95, 257-512 75, 513-1024 23, 1025-2048 29 (chain-rule failures among them: 2, 1, 1, 0, 1, 1, 0,
  0, 0, 1, 0). k_b = min(100, available controls) as written; when a bin has fewer chain-rule-eligible controls than k_b (only
  513-1024: 23 available, 22 eligible) the targets drawn in that bin equal the number of controls actually obtained, so that
  counts stay equal per bin (exact matching, the stated purpose). Resulting size: 100 ×7 + 95 + 75 + 22 + 29 = 921 per group
  (1,842 papers), not the "≈ 1,020" of §2 (that figure was an approximation; 129-256 and 257-512 have < 100 controls after the
  exclusions). The draw rule itself is unchanged.
- C41-b (draw stream). One numpy default_rng(1241); bins in ascending citation order (cite_lo of the a16 module); per bin first
  one rng.permutation of the bin's control candidates (paper_id order), walked to k_b (chain-rule failures skipped and counted),
  then one rng.permutation of the bin's target candidates, walked the same way.
- C41-c (pairing). Within each bin, controls and targets are each sorted by (log(1 + citations), paper_id) and paired by rank
  order (the optimal one-dimensional nearest-log-citation matching for equal counts). Stored as pair_id in the sample file.
- C41-d (paired analysis bootstrap). Paired difference per pair; author-team cluster bootstrap with the same shared draw: each
  pair weighted by (count of the target paper's team) × (count of the control paper's team) in the draw. Mean over pairs;
  two-sided bootstrap p (TOST p for the W_P0 bounded question).
- C41-e (U-tests p and verdicts). U1, U2: two-sided bootstrap p (Boot.p) of the equal-weight within-bin TC; U3: TOST p = max of
  the one-sided bootstrap p against ±0.5 (as a40 T2). Verdict labels exactly as a40 (U3: "bounded" / "not bounded" + where the
  Holm CI lies, as C40-f). Reading 2 ("U1 not supported and its Holm CI inside (−δ, +δ)") is applied literally: U1 verdict
  ≠ "supported" and Holm CI inside (−0.5, +0.5).
- C41-f (TC bootstrap draw). For each bin and group the team-weighted mean in the draw; a draw in which some bin/group has zero
  weight is NaN and dropped (count reported). Equal bin weights = simple mean over the 11 bins.
- C41-g (name-type strata). Type = role of the first author's token 0 in name_tokens (initial_first / given_first; other roles
  excluded from the strata, counts reported). Per stratum and group: means of W_P0, W_PS, W_PS − W_P0, P_P0, P_PS (team
  bootstrap); also the within-stratum TC with equal bin weights over the bins that have ≥ 1 paper per group in the stratum
  (bins used reported). "Two mechanisms" rule (a40 follow-up B): suggested only if, within target, the per-type pattern differs
  in sign or in significance (95% CI excluding 0 in one type but not the other) for BOTH W_P0 and P_P0; the type difference
  (given_first − initial_first) with its 95% CI is reported as well.
- C41-h (citation moderator). Within target, team-bootstrap weighted least-squares slope of each U quantity on
  log2(1 + citations).
- C41-i (parity, check §6). Parity shard 99 papers are compared with the stored a40 raw shard_000 (same papers, same code path):
  |Δ gold logit| ≤ 0.5 and rank equal on ≥ 0.95 of rows, |Δ W| ≤ 0.5 on ≥ 0.95 of rows (WARN thresholds; exact-equality share
  and max |Δ| reported).

## Deviations (bugs / process)

- none so far.
