# After-surname negative push: reading rules (EXPLORATORY; written 2026-12-06 before computing any of the quantities below)

Data: the X1 raw data (raw/gatetype/, SF format: Stage-10 prompt + " Surname" + "," + " Given").
Position G predicts the first token after "Surname, ". Conditions: true, false_0, false_1.
Known before writing these rules: W_SF(G) = Σ L56–63 MLP DLA, true − false_0, at the fixed true-run scale, is −1.05 [−1.39, −0.74].
Nothing else at G has been looked at.

Quantities at G (team bootstrap, a18b_common.Boot, 2,000 draws, seed 61; strata: all / target / control / initial_first / given_first):
- Q1 behaviour:
  - Δgold logit = gold_logit(true) − gold_logit(false_0);
  - Δlog10 rank = log10 rank(true) − log10 rank(false_0), negative = better.
- Q2 decomposition at the fixed true-run scale, all as true − false_0: MLP L56–63; MLP rest; attention L56–63; attention rest; embedding.
  The terms sum to Δgold logit only up to scale.
- Q3 scale: rms(true) / rms(false_0); MLP L56–63 at the own scale. This rules a scale artefact in or out.

Readings:
- R-a: Δgold logit CI > 0 and Δlog10 rank CI < 0 → the title HELPS the next name token behaviourally.
  The negative late-MLP push is then offset elsewhere: name the component(s) with a positive CI.
  This agrees with a39 P3.
- R-b: Δgold logit CI < 0 → the title HURTS at G. This conflicts with a39 P3, so report the format difference
  (a39 measured initials after a given surname in its own format).
- R-c: otherwise → no behavioural title effect at G (bounded or inconclusive).
- Scale: if own-scale MLP L56–63 CI includes 0 while fixed-scale is negative → "the negative push is partly a scale effect".
