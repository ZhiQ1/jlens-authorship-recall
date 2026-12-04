# X5 — is the given-first P0 push author memory or a topic → given-name prior? (written 2026-12-03 before running; EXPLORATORY, CPU on a41 data)

Data: raw/a41 (921 T / 921 C, citation-matched). W_P0 = Σ L56–63 MLP push on the gold first token, true − false_0, true-run scale (as a40/a41).
Stratum: first author's token 0 role = given_first.
Prior covariate (computed from the cohort, leave-one-out): prior_field = share of cohort first authors in the same field whose first name token equals
this paper's gold first token; prior_all = the same share over the whole cohort.
Analyses (team bootstrap 2,000, seed 45):
1. OLS within given-first: W_P0 ~ target + z(log prior_field) (+ citation bin fixed effects). Report the target coefficient and the prior slope.
2. Matched contrast: each given-first target paper vs control papers with the same gold first token (any field) — W_P0 difference.
Readings:
- "Author memory": target coefficient > 0 (CI > 0) after the prior covariate, and the matched same-token contrast > 0 (CI > 0).
- "Topic prior": prior slope > 0 (CI > 0) AND the target coefficient's CI includes 0 after adjustment, or the matched contrast CI includes 0.
- Both can hold ("prior plus memory"). If the matched set is too small (< 30 target papers with a same-token control), say "matched contrast not informative".
