# Addendum 39 — recorded deviations (2026-12-02, before any full result)

Written after the trial shard 0 only (50 papers; job 12328393); no confirmatory contrast had been computed. The locked addendum
(prereg_addendum39.md, sha256 ebbde14317bb77cb1200d6898c51c080b8991c929bc1e00cc7f3f71d06b51815) is unchanged.

- D39-1 (secondary analysis added; primary unchanged). Under S2 the model often writes a sentence on the same line, e.g.
  ' "Maier". The second author's surname is "von Luxburg", …'. The locked head rule (first non-empty line cut at ` et al`, `,`,
  `;`, `(`, `)`, ` and `, `&`; correct if the true surname = first or last word of the head) still finds the first-named
  surname through the first word, but the LAST word of such a head can be another author's surname (possible spurious match).
  The locked rule stays PRIMARY. Added as SECONDARY (sensitivity, both S1 and S2, true and chance): "strict head" = the locked
  head additionally cut at the first '.' that follows ≥ 2 letters or at the first double quote after the first word, quotes
  removed; correct only if the true surname equals the FIRST word (or, for a multi-word head of ≤ 3 words, the last word).
  Computed on CPU from the stored generated text; reported beside every primary Part 1 result.
- D39-2 (process). The trial job was meant to run shard 0 and the parity shard 99; `sbatch --export=ALL,SHARDS=0,99` split the
  value at the comma, so only shard 0 ran. The parity shard runs in the second job of the remaining shards (12337528). No
  definition changes.
- Note (WARN only, as locked): batched vs one-by-one greedy F0 agreed in 0/2 checked prompts on shard 0 (S1/S2 2/2); bf16
  batch effects on 80-token generations, as in earlier runs; kept.
