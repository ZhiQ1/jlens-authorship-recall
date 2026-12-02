# Pre-registration addendum 36 — LOCKED: E2-ext follow-up, nonlinear writer G_nl (is the low R_G of addendum 35 only a limitation of the linear map?)

Locked 2026-12-01 (EST), user request 2026-12-01 (via coordinator). Written AFTER the addendum 35 results were known
(R̄_G 0.041 [0.021, 0.063], R̄_G/R̄_M 0.061 [0.031, 0.093], linear held-out R² 0.06–0.13) and BEFORE any real-model data of
this follow-up (no nonlinear fit on real data, no G_nl forward). Only a CPU tiny test on the addendum 35 random-model tiny
data may run before the lock. Lock file: `prereg_addendum36.md.sha256`. Supplements addendum 35 (sha256 6f20b193…5e8ca8),
does not change its locked result; the reading of its Q1 verdict is qualified by the rule of section 6 below.

## 1. Question
The addendum 35 linear map M̂_j (rank-256 ridge) explained only 6–13 % of the held-out variance of Δo_j. A low R̄_G is
therefore weak evidence for "lookup": a generic but nonlinear writer could be missed. Does a nonlinear map from the same
state difference Δs (entering L57) to the L57–L61 MLP-output differences, fitted only on OTHER author teams, recover this
paper's author when written into the forward pass?

## 2. Data, folds, rows (identical to addendum 35)
- Fit data: the stored addendum 35 pass-1 fit files `381_stage13/raw/e2ext/fit/shard_XXX_{ds,do,idx}` (Δs = s_T,56 − s_F,56;
  Δo_j = o_T,j − o_F,j, j = 57…61; all name positions, five false titles, 600 papers).
- Rows used for fitting and for held-out R²: as addendum 35 section 5 (name-input positions of every context; prompt-tail
  positions from the first author context only).
- Folds: the frozen `raw/e2ext/config/folds.parquet` (sha256 7b619226…): two author-team folds, inner sub-folds, and the
  within-fold derangement for the shuffled control. Cross-fitting: papers of fold f get the map trained on fold 1 − f.

## 3. Nonlinear map (fixed now)
- Architecture (one shared trunk for the five layers): x = Δs / σ_x → Linear(5120, H) → GELU → Dropout(p) → Linear(H, H) →
  GELU → Dropout(p) → Linear(H, 5 × 5120) → per-layer outputs ŷ_j; Δo_j predicted as σ_j · ŷ_j. σ_x = RMS of Δs over the
  training rows, σ_j = RMS of Δo_j over the training rows (scalars). The prediction is centred so that Δs = 0 gives 0:
  g(x) = f(x) − f(0) (same zero property as the no-intercept linear map).
- Loss: mean squared error on the scaled outputs, averaged over the five layers (equal weight per layer).
- Optimiser: AdamW, learning rate 3e-4, weight decay 1e-2, batch 256, fp32, seed 36; at most 40 epochs.
- Hyper-parameters chosen by inner 2-fold team CV inside the training fold only (train on sub-fold a, evaluate on sub-fold
  1 − a, both directions, losses averaged): grid H ∈ {1024, 4096} × p ∈ {0.0, 0.2}; for the chosen (H, p) the number of epochs
  E* = the epoch with the lowest mean inner held-out loss. Final map = the chosen (H, p) trained on the whole training fold
  for E* epochs. Done separately for each training fold.
- G_nl-shuffled: the identical procedure (own inner CV) on mismatched pairs (Δs of paper p with Δo of the derangement
  partner p′, rows matched by false title, context index and position relative to ':', as addendum 35).
- Held-out R² per layer (uncentred, as addendum 35): R²_j = 1 − Σ‖Δo_j − pred_j‖² / Σ‖Δo_j‖² over the application-fold rows,
  pooled over the two application folds (sums added). The linear R² of addendum 35 is pooled the same way (SSE = (1 − R²)·ΣΔo²
  per fold, added).
- Fitting runs on one GPU (A100-80GB).

## 4. Forward pass (pass "nl", same positions and readout as addendum 35 pass 2)
Per author context and false title k, one batch of 5 rows on the false_k sequence: none; G_nl (MLP output j ← o_F,j (row 0)
+ pred_j(Δs) at the name positions); G_nl-shuffled; M (true-run L57–L61 MLP outputs; same-run reference); beta0_Gnl (G_nl
with zero strength; hard check). Δs from unpatched batch-1 forwards. Readout: lp of the first author's surname-first token;
R_a,k = Σ_p (lp_a − lp_F)/Σ_p (lp_T − lp_F); R̄_a = five-title mean; target (recognised) papers.

## 5. Statistics
Author-team bootstrap, 2,000 draws (`a18b_common.Boot`, seed 18, the same draw matrix as addendum 35 → paired with the
addendum 35 pass-1/pass-2 rows). Q_nl = R̄_G_nl / R̄_M (both from the nl pass); Q_lin = R̄_G / R̄_M (addendum 35 pass 2);
Δ_Q = Q_nl − Q_lin (paired draws). 95 % percentile intervals. One decision (section 6), no multiplicity adjustment; all other
numbers descriptive (per-layer R², G_nl-shuffled, control group, all papers, R̄_G_nl − R̄_G).
Precondition: R̄_M (nl pass) CI lower ≥ 0.2 (else "not interpretable").
Fit-artefact flag: if R̄_G_nl-shuffled has CI lower > 0.05, the verdict carries the flag "the fit itself produces recovery".

## 6. Decision rule (applied in this order; first match wins)
Definitions: a layer "clearly improves" if R²_nl,j ≥ 2 × R²_lin,j AND R²_nl,j ≥ 0.25. "R² clearly higher" = at least 3 of the 5
layers clearly improve. "R² not improved" = fewer than 3 layers have R²_nl,j ≥ R²_lin,j + 0.05.
1. **State (revise)**: Q_nl ≥ 0.6 AND CI lower ≥ 0.4 → "the earlier low R_G was a limitation of the linear map; the conclusion
   is revised toward: the author knowledge is largely already in the name-position state".
2. **Toward state (partial revision)**: not 1, but Δ_Q ≥ 0.2 AND its paired CI lower > 0.1 → "the linear map missed a clear
   part; the 'lookup' conclusion is revised toward 'shared' (part of the knowledge is in the state)".
3. **Strong lookup**: "R² clearly higher" AND Q_nl ≤ 0.3 AND CI upper ≤ 0.45 → "the evidence that the late MLPs add
   paper-specific knowledge (lookup) becomes STRONG".
4. **Uninformative**: "R² not improved" (and none of 1–3) → "the nonlinear map does not fit clearly better; the check is
   uninformative; the addendum 35 lookup reading keeps its linear-map caveat".
5. **Otherwise** → "shared / not decided"; report all numbers.
Any change of the story wording goes to the user first (CLAUDE.md rule 5); a downgrade/qualification follows the autonomous
sync rule.

## 7. Hard checks (WARN only; only code crashes stop)
- beta0_Gnl = none: equal ranks ≥ 0.99, max |Δlp| ≤ 1.0. M (nl pass) vs M (addendum 35 pass 2), target R̄: |Δ| ≤ 0.02.
- g(0) = 0 exactly (code check).
- Tiny CPU test (addendum 35 random-model tiny data): (a) oracle predictor (pred = the true Δo of the context) through the G_nl
  path reproduces M (|Δlp| ≤ 1e-4); (b) zero property; (c) shuffled map held-out R² ≤ 0.05 on tiny data (WARN); (d) fit,
  forward, analysis run end to end; skip-if-done.

## 8. Cost and order
Tiny CPU test → lock → GPU fit (≈ 0.1–0.3 GPU-h) → nl pass (addendum 35 pass 2 took 33.6 min for 5 rows × 24 shards →
≈ 0.6 GPU-h, 2 jobs) → CPU analysis. Projected total ≈ 0.7–0.9 GPU-h; if a measured projection exceeds 2 GPU-h: stop and report.

## 9. Files
Code `~/jlens_work/13_stage13/e2ext_nl.py` (new; imports `e2ext.py` read-only), `e2ext_nl_gpu.sbatch`, `e2ext_nl_cpu.sbatch`.
Maps `381_stage13/raw/e2ext/maps_nl/`, forward `raw/e2ext/pass_nl/`, summary `summary_e2ext/e2ext_nl_report.md`,
`verdict_nl.json`, `fit_nl_report.csv`.

## 10. Limitations
Post hoc follow-up (written after the linear result was known; the rule is fixed before any nonlinear real-data result);
one architecture family; same 600 papers; a nonlinear map fitted across teams can still miss a writer that needs other
inputs (e.g. attention context) than Δs at the same position.
