# Decision rule for STEP 2 / STEP 3 (written 2026-12-02 ~04:05, BEFORE any real step-1 data existed; EXPLORATORY, post hoc)

Candidate set C = all distinct first tokens of all cohort author names (1,619 tokens; 74% of author first tokens are
single-letter initials, so C contains the 26 letters plus given-name pieces). Variant C_5 = tokens starting a name for >= 5 authors (403 tokens).
Primary set = all target vs all control papers (group_tight), true title, final readout at the last prompt token.

Branch rule (applied to the TRUE-title rank of the gold first token within C):
1. "Retrieved but not first" (go to STEP 2): target median rank within C <= 3 AND within-bin target - control in the
   top-3 share has CI-lo > 0.
2. Hypothesis A, STOP (no STEP 3): target median rank within C > |C|/10 (= 162) OR target mean normalised entropy of the
   C-restricted softmax >= 0.8 (flat).
3. Intermediate (neither 1 nor 2: near the top of C but not top-3): STEP 2 is CPU-only on already-saved logits, so it is
   still run as a DESCRIPTIVE check, but labelled "intermediate"; STEP 3 (GPU) only if the STEP-2 criterion below fires.

STEP-2 criterion for hypothesis B ("a common-name preference pushes it down"): after subtracting the per-paper
deleted-title prior (log-softmax within C, true - delete), the share of TARGET papers with the gold token at rank 1-2
within C is >= 0.50, AND it exceeds the raw share by >= 0.15 absolute, AND within-bin target - control of that share has
CI-lo > 0. If not met -> no STEP 3.
