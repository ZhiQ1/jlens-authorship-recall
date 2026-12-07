# After-surname findings (EXPLORATORY; the rule reading is in report.md; this interpretation was written after the data)

**Rule reading R-a:** the true title HELPS the token after "Surname,". This agrees with a39 P3, so there is no behavioural conflict.
- Δgold logit (true − false_0): +2.36 [2.07, 2.65]; target +3.72, control +0.99.
- Δlog10 rank: −0.25 [−0.29, −0.21], i.e. better.
- The positive component is attention L56–63: +1.42 [1.22, 1.64] at the fixed scale (target +2.22).

**The "negative MLP push" (−1.05) depends on the scale convention.**
- Fixed true-run scale: −1.05 [−1.40, −0.73]. Own scale: +0.20 [0.02, 0.38].
- At G the true-run final-norm scale is much larger than under false_0: rms ratio 1.16 overall, 1.26 in target.
- The rule's "scale" clause was written for the own-scale CI including 0. It did not fire, because the own-scale CI is above 0.
- Plainly: the sign of the late-MLP term at G flips with the scale choice, so it should not be read as a negative push.

**So:** after the surname the title helps the next name token, mainly through late attention. Puzzle #7 is resolved as "scale-dependent MLP term, behaviour positive".
- Side note for method: the fixed-scale W used for P0/PS is only safe where the rms ratio stays near 1. That holds for the true vs false comparisons at P0/PS used so far; it was not checked here beforehand.

**Limits:**
- teacher forcing; SF format only;
- the components do not sum to Δgold logit because the final-norm scale differs between runs.
