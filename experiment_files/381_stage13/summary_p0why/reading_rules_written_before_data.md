# Why do the late MLPs not write at P0? — reading rules (written 2026-12-02 before running; EXPLORATORY, CPU on stored G1 data)

Data: raw/genbattery/g1 (600-paper a18b sample, teacher-forced; positions P0 = predicts first-author first token, PS = predicts surname first token).
"Gold direction" at a position = the final-norm-scaled unembedding of that position's true next token (DLA as stored: per-layer MLP output · rms · W_U[gold]).
TS = true title − false_0. Team bootstrap 2,000 (a18b_common.Boot, seed 18). Target papers unless stated.

## Step 1a — suppressed? (per-layer MLP DLA onto the gold token, L56–L63, P0 vs PS)
Report per layer and position: mean DLA (true title) and TS, with CIs.
- "Suppressed at P0": at least one layer L56–L63 with TS at P0 < 0 (CI excludes 0) AND the summed negative TS across L56–L63 at P0 ≥ 25 % of the summed positive TS there.
- "Silent at P0": no layer with TS < 0 (CI excludes 0) AND |Σ_{L56–63} TS(P0)| < 1/3 of Σ TS(PS).
- Otherwise "weak but positive" (state the P0/PS ratio).
Also report the raw (true-title) DLA sign per layer: a negative raw DLA at P0 with a positive TS means "pushes the gold token down overall, less so with the true title".

## Step 1b — not activated? (neurons L57–L61, stored at P0 and PS)
- Activation strength: ||a||_2 of the MLP intermediate activation per layer, ratio P0/PS (true title), CI. "Less activated at P0" if ratio < 0.67 with CI upper < 1; "comparably activated" if CI ∋ 1 or ratio ≥ 0.67.
- Same neurons? Jaccard of the top-200 neurons by |a| at P0 vs PS within the same paper, against a baseline of P0 of one paper vs PS of another random paper (same group). Also the same for the TS of activation (|a_true − a_false0|).
- Writers: take the top-200 neurons by positive TS-DLA at PS (per paper). Report their mean |a| at P0 relative to PS, and the P0 TS-DLA of those same neurons.
  - If |a| at P0 ≥ 0.67 × PS but their P0 TS-DLA is ≈ 0 → "active, but their output does not point at the initial" (direction mismatch).
  - If |a| at P0 < 0.67 × PS → "the PS writers are not switched on at P0".
Limitations stated in advance: neurons stored only for L57–L61 (not L56, L62, L63); gold token differs between positions (initial vs surname), so DLA magnitudes compare "push toward the right next token", not the same token.
