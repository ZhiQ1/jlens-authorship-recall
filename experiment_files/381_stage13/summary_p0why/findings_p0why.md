# P0 write-out findings (EXPLORATORY; not in docs until the user approves)

## F1 (step 1 + step 2 together): readable at both positions, written out only at the surname position
- Step 2 (linear probe, name-embedding space, candidate set = same-given-name distractors): the title-specific first-author information is **about equally readable at P0 and PS** through L44–L62. PS − P0 CI includes 0 at every layer except L61, where P0 is ahead (−0.036 [−0.072, −0.003]). Peaks: P0 +0.032 MRR (L60), PS +0.022 (L55–56).
- Step 1 (late-MLP output on the gold-token logit): the title-specific push differs **about five-fold**. Σ L56–63: P0 +0.58 [0.34, 0.81] vs PS +2.87 [2.38, 3.35], ratio 0.20 [0.12, 0.29]. P0's MLPs are not suppressed (no negative layer) and not inactive (activation norm ratio 0.98 [0.95, 1.00]).
- **So:** the information is equally readable at the two positions; the difference is only whether it is written into that token. This is the most direct evidence so far that the failure is stuck at write-out.
- **Limit:** probe CI half-width about ±0.03 MRR. At this resolution moderate differences cannot be excluded, so the probe result means "no difference detectable", not "identical". The probe is weak (≈480 training rows per 5,120-d fit; crude whole-name embedding target; only 65 % of set-ii distractors share the exact given-name tokens).

### Correction to F1 (2026-12-02, after step 3; job 12348746)
Step 1a scored the true and false_0 runs each with its own final-norm scale. Holding the scale at the true run's value (so only the MLP output direction counts):
- P0 title-specific push Σ L56–63: **+0.10 [−0.23, +0.44]** (was +0.58); control +0.15 → **no detectable push at P0**.
- PS: **+2.27 [+1.71, +2.81]** (was +2.87); control +0.81.
- Ratio P0/PS 0.04 [−0.12, 0.18] (was 0.20).
So the "five-fold / 1/5" wording is replaced by: **the late MLPs write a title-specific push toward the surname at PS (+2.3 logits) and essentially none toward the initial at P0 (≈0, CI includes 0)**; most of the earlier +0.58 at P0 was a final-norm scale difference between runs. F1's reading (readable at both positions, written out only at PS) holds and is sharper. The same scaling caveat applies to the battery's G4a P0 vs PS DLA (0.70 vs 3.50) — to be re-checked before use.
