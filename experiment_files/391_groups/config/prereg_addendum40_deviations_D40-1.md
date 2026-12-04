# Addendum 40 — deviations and clarifications log

Prereg: prereg_addendum40.md, sha256 729ffee25cc9738d1cbef78413a6136073da7a08de0ae5c7d13a708a9d345a06 (unchanged).
Each entry is written when it happens, before any contrast is computed. Entries are appended, never edited.

## Clarifications of details the prereg leaves open (written 2026-12-02, before the sample freeze; not changes of any definition)

- C40-a (frame): sample600's frame (Stage 11 sample, 1,186 papers) has only 293 unused papers per group, fewer than the quota of
  300, so the fresh frame is the cohort papers with the same group definition (group_tight target / control; sample600 group ==
  group_tight for all its papers).
- C40-b (bin shares for `allocate`): the per-group citation-bin counts of sample600 (30 per bin, the same 10 bins, all ≤ 1,024
  citations); bins above 1,024 get 0.
- C40-c (exclusions): "every paper of" a sample file is read as its paper_id column plus its ctrl*_paper_id columns (conservative).
- C40-d (draw mechanics): per bin, one rng.permutation of the bin's candidates (paper_id order), walked in order; a paper failing
  the genbattery chain rule (first author present, surname-first token at index ≥ 1) is skipped and the next draw taken.
- C40-e (probe candidates): candidate sets built with the p0ps_probe.py logic verbatim (set ii: same given-name token prefix, then
  same first token, then any; set i: random sample first authors of the same test fold), candidate rng seed 20261202 as there.
- C40-f (T2 label when not bounded): the prereg defines only the "bounded" label for T2; otherwise the report says "not bounded"
  and describes the Holm CI (above 0 / below 0 / crossing ±δ1). T2 "rejected" = TOST p ≤ its Holm level; the bounded decision
  uses the Holm-adjusted CI as written.
- C40-g (secondary "deleted / mean of false_0…4 in place of false_0"): applied to both W and the probe P.

## Deviations (bugs / process)

- none so far.
