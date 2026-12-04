# X1 reading rules (EXPLORATORY; written 2026-12-03 before any X1 data; read-only after writing)

Question: is the missing title-specific push at the first answer token (a40 T2, a41 U3) a property of the FIRST ANSWER POSITION,
or of the TOKEN TYPE that sits there in the chain prompt (an initial / given name)?

Sample: addendum-40 sample (prereg40_sample.parquet, non-parity rows; 300 target / 300 control), papers passing genbattery.chain.
Title conditions: true, false_0, false_1. Teacher forcing. Same recording as a40 (a40_writeout.one, read-only import).
Formats (first author only):
- SF  (surname-first list): Stage-10 "\nAuthors:" prompt + " Surname" + "," + " Given/initials".
      F = position predicting the surname's first token (= first answer position); G = position predicting the first token after ", ".
- CIT (citation, a39 S1): prompt ending "\nIn-text citation: (" + "Surname". F = last prompt position (gold = surname first token).
- Reference (already stored, a40 raw): chain prompt W_P0 (initial / given first) and W_PS (surname, not first).
Quantity: W = Σ_{L56..63} MLP DLA on the gold token, (true − false_0), both at the true-run final-norm scale (fixed scale).
Secondary: false_0 replaced by mean(false_0, false_1).
Statistics: a18b_common.Boot (team clusters, 2,000 draws, seed 51), percentile 95 % CI; target − control within citation bins (B.tc).

Readings (primary = W_SF(F), all papers; CIT(F) the replication):
R1  W_SF(F) ≥ 1.0 with CI lower bound > 0  → the late MLPs DO push the surname at the first answer position:
    the gate is the token type (they write surnames, not initials), not the position.
R2  CI of W_SF(F) inside (−0.5, +0.5)       → the first answer position itself is silent (position gate).
R3  otherwise (e.g. 0 < W < 1 with CI > 0, or wide) → "partial / inconclusive"; report the paired difference
    W_SF(F) − W_chain(PS) (same papers) and W_SF(F) − W_chain(P0) and say which it is closer to.
Consistency: if SF and CIT disagree (one R1, other R2), report "format-dependent" and do not generalise.
Also reported (descriptive): W_SF(G) by name type (initial-first vs given-first, role of token 0 of the first author in the cohort);
target vs control (within bins) for W_SF(F) and W_CIT(F); gold logit / rank of the surname at F.
Checks (WARN only): DLA sum (mlp+attn+emb)·rms = gold logit (tolerance 0.5 + 2 %); tokenisation of the appended name equals
re-tokenising the full text (count reported, not filtered).
Limits stated in advance: teacher forcing; formats differ from the chain prompt in more than the token order; direct effects only.
