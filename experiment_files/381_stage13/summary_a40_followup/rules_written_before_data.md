# Addendum 40 follow-ups — reading rules (written 2026-12-03 before running; EXPLORATORY, CPU on a40 data)

## A. Where does true − deleted = −0.82 at P0 come from?
Side by side for true / false_0 / deleted (+ mean false_0..4), target and control, P0 and PS: Σ L56–63 MLP push on the gold
token with the true run's scale (mlp_fixed) and with each run's own scale (mlp_own), attention L56–63, all earlier layers
L0–55 + embedding (early_fixed), rms, final gold logit, m = log10(1/rank).
- "Deleted baseline is high": mlp_fixed(deleted) > mlp_fixed(true) ≈ mlp_fixed(false_0) → the negative sign comes from the
  no-title prompt getting an extra late push toward the initial (a title-absent default), not from the true title lowering it.
- "False titles raise the baseline": mlp_fixed(false_0) > mlp_fixed(true) and false_0 − deleted > 0 → the false-title
  comparison hides a negative effect of having any title.
- "Any title lowers it": true ≈ false_0 < deleted → having a title (true or false) removes a default push; the T2 null holds
  against false titles but the title itself is not neutral.
- If the final gold logit / m does not show the same ordering, state that the late-MLP difference is compensated elsewhere.
Same reading applied to control papers (if the pattern is the same in control, it is a prompt-length / title-presence effect,
not recognition).

## B. Name-type split
Per first-token type (initial_first vs given_first; role of the first author's token 0 in name_tokens) and group: W_P0,
W_PS, W_PS − W_P0 (fixed scale, true − false_0), P_P0, P_PS (probe TS-MRR mean L56–62, set ii). Descriptive; report n and CIs.
"Two mechanisms" is only suggested if the per-type pattern differs in sign or in significance for BOTH W and P, not for P alone.
