# Two-stage decoding (X4) — report (EXPLORATORY)

Rules: sha a9308a10… and clarification C1 (sha 18d086aa…), both written before data. Full tables: tables.md and results.json.
Sample: a41 frozen sample, 921 target / 921 citation-matched control; Stage-10 prompt; true title and false_0.
Jobs: 12388752 (CPU precheck + tiny), 12388816 (trial), 12394144 (full, 74/74 shards), 12394285 (analysis). About 0.25 A100-h.

**Reading (rule): R1, "the knowledge is retrievable when the initial gate is searched".**
- top-5 − greedy (target) = +0.054 [0.040, 0.069];
- target − control at top-5 = +0.090 [0.063, 0.116].

Size: small in absolute terms. Recovery of the true first author (surname + first initial, first-author slot):

| decoding | target | control |
|---|---|---|
| greedy | 1.8 % | 0.1 % |
| best of 10 by log-prob, the model's own pick | 3.0 % | 0.1 % |
| among the 5 best-scored | 7.3 % | 0.5 % |
| any of 10 | 8.7 % | 1.5 % |

- The "5 best" and "any of 10" rows need an oracle to pick among the candidates.
- Under false_0, target recovery is 0.000 at every depth. The gain is title-specific: true − false_0 grows by +0.054 from greedy to top-5.
- The true first token is in the top 10 for 46.8 % of target papers (false_0 36.5 %), yet the name comes out in only about 1 in 5 of those. This agrees with G5: forcing the right initial is not enough.

WARN (kept): batched cached decoding vs batch-1 greedy on 2 papers per shard matched names 0.85 and argmax 0.92 (threshold 1.0). Likely bf16 batching numerics. The greedy column uses the same path, so the paired differences are consistent.

Limits:
- one prompt format;
- only the first token is searched;
- total log-prob favours short names;
- chance matches (control any-of-10 1.5 %);
- the oracle pick for the top-5 and any-of-10 rows.
