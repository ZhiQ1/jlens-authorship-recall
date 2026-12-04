# Where does writing the name break? (EXPLORATORY, post hoc, not pre-registered; 2026-12-02)

Data: new forwards (first-token logits, 6 shards, ~6.8k papers A/B R0 + 600 sample; teacher-forced all-position chain; decoding on the 600 sample). Jobs 12322338/12322673 (first token), 12323250/12326419 (all positions), 12323298/12326420 (decoding). Decision rule written before data: `decision_rule_written_before_data.md`. Tables: step1_tables.md, step2_tables.md, allpos_tables.md, errors_tables.md, decode_tables.md.

## 1. First name token (mostly an initial: 74% of cohort first tokens are initials)
- True first token, true title: median rank 12 (target) vs 15 (control) among 1,619 name-first tokens; rank 1 in 8.7% vs 7.3%; top 3 21% vs 17%.
- With the title DELETED the ranking is almost the same (target median 12, rank-1 8.4%): the title hardly moves the first token. Target − control within bin, rank 1: +0.017 [0.001, 0.032] (tiny).
- Branch: "intermediate" (median 12 > 3, but not flat: normalised entropy 0.63 < 0.8).
- Subtracting the deleted-title prior makes the true token WORSE (median 201) → hypothesis B ("a common-name preference pushes it down") NOT supported → STEP 3 (component ablation) not run.
- Circulating numbers: "median rank 9" = initial-format subset (8–9 here; stored analysis 391_groups/summary_decode_gap_20261114 gave 13 / 9); "54% / 19%" = that stored analysis (53.6% another initial, 19.3% name-like word). "1.5% → 12.3%" not found; the deck's given-initial result is 4.0% → 15.2% (a16 F4, recognised).

## 2. Every later step (teacher-forced: the true earlier tokens are given)
| position | target rank-1 | control rank-1 | deleted-title rank-1 (target) |
|---|---|---|---|
| A1 first token | 0.085 | 0.073 | 0.088 |
| A1 given-name continuation | 0.333 | 0.194 | 0.147 |
| A1 middle initial | 0.237 | 0.140 | 0.103 |
| A1 surname first token | **0.227** | 0.071 | **0.033** |
| A1 surname continuation | 0.667 | 0.323 | 0.179 |
| separator (continue) | 0.816 | 0.885 | 0.861 |
| A2 first token | 0.186 | 0.086 | 0.118 |
| A3 first token | 0.117 | — | 0.085 |
- Once the first token is given, the title strongly helps the surname (rank-1 0.23 vs 0.03 without title; median rank 15 vs 91 for control). Continue-vs-stop decisions are right 99.9%.

## 3. Behaviour: beyond greedy top-1 (600 sample)
- True first author's full name anywhere in the output: target greedy 0.060 → beam 10 0.110 → 10 samples at T 0.7 **0.260 [0.210, 0.310]**; control 0.013 → 0.020 → 0.043.
- First author's surname at position 1: target 0.023 (greedy) → 0.097 (10 samples, T 0.7).

## 4. What is written instead (greedy, a16 F0; groups A/B/C)
- 92% of wrong outputs diverge at the very first token.
- Written first item: not in the cohort data 44%; another cohort author 30%; a cohort surname with another initial 24%; a co-author of this paper 1.7% (A); common surname (top 100) 15%, common given name 10%.

## Reading (exploratory)
The block is at the first token. There the model has almost no paper-specific signal: its choice of initial/given-name token is essentially the no-title name prior. Once the first token is fixed (correctly), the paper-specific knowledge shows up strongly on the surname. Sampling shows the true author is reachable for about a quarter of recognised papers. Consistent with: giving the initial helps (4.0% → 15.2%); the late MLPs contribute least to the first piece; the MC prompt (full names shown) is solved by L50–L52. Not supported: a common-name preference (B) as the cause.
Caveats: exploratory and post hoc; one prompt format (plain "Authors:"); teacher-forced ranks assume the earlier tokens are correct; "anywhere" matches can include coincidental surnames (full-name matches are stricter); paper-level bootstrap for decoding.
