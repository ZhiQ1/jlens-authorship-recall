# Band A → band B: transform or cancel? — reading rules (written 2026-12-03 before any data; EXPLORATORY, user-approved, not a locked test)

Code: ~/jlens_work/13_stage13/bandAB.py (sha recorded in every output). Sample: 391_groups/config/prereg40_sample.parquet (300 target / 300 control, the a40 sample; parity shard 99 not analysed). Prompt, positions P0 / PS, gold tokens: genbattery.chain (as a40). Band A = L52–L56, band B = L57–L61, late = L62–L63. Model Qwen3-32B bf16.

## Runs per paper
1. clean false_0 run (batch 1); its band-A MLP outputs at every position are cached.
2. one batch of copies of the true-title prompt: clean true, and the interventions below. Every intervention edits only MLP outputs of band-A layers.
   - A-resample-pos@q: L52–56 MLP output at q only := the false_0 value at q (q = P0 or PS, separate copies).
   - A-resample-all: L52–56 MLP output at every position from the first title token onward := false_0 value. Post-title positions are aligned from the end (identical suffix); title tokens are mapped by relative index j = floor(i · n_false / n_true) (titles differ in length; stated). Measured at both P0 and PS.
   - A-mean@q: L52–56 MLP output at q := cross-paper mean of that layer's MLP output at that position type (P0 or PS) over the clean true runs of all 600 analysis papers (includes the paper itself, weight 1/600).
   - per-layer resample@q: one of L52, L53, L54, L55, L56 resampled alone at q (10 copies).
   - flip@q: m_l := m_l − 2(m_l − m_l^false0) = 2 m_l^false0 − m_l for l in L52–56 at q (title-specific part reversed).
   - fullflip@q (secondary): m_l := −m_l for l in L52–56 at q.
   q-specific conditions are read only at their own q.

## Quantities (at position q; u = γ ⊙ W_U[gold_q]; s = final-norm scale of the CLEAN TRUE run at q = fixed scale)
- push_l(c) = (m_l(c) · u) · s; band-B push Bp(c) = Σ_{57–61} push_l(c); late push Lp(c) = Σ_{62–63}; band-A push Ap(c) = Σ_{52–56}.
- clean title-specific band-B push TS_B = Bp(true) − Bp(false_0); TS_A likewise.
- ΔB(c) = Bp(c) − Bp(true) (effect of the intervention on band B); per layer likewise.
- band-A title-specific direction d_A = Σ_{52–56} (m_l(true) − m_l(false_0)) at q (clean), unit d̂_A.
  band-B title-specific write v_B(c) = Σ_{57–61} (m_l(c) − m_l(false_0)); comp(c) = v_B(c) · d̂_A (residual units); clean comp(true) is the "B on A" component (negative = B writes against A).
  Δcomp(c) = comp(c) − comp(true).
- writer neurons: per paper, per layer L57–61, the 200 neurons with the largest clean TS-DLA_i = (a_i(true) − a_i(false_0)) · (W_down[:, i] · u) at PS ("set PS", primary; applied at both positions) and at q itself ("set q", secondary). a_i = down_proj input. writer activation W_act(c) = mean over the 1000 neurons of sign(W_down[:, i] · u) · a_i; writer push W_dla(c) = Σ a_i (W_down[:, i] · u) · s. ΔW_act, ΔW_dla vs clean true.
- final: gold logit (each run's own final norm; this is the real output) and m = log10(1/rank); Δ vs clean true.
- total vs direct: total = Δ final gold logit; direct-only prediction = ΔAp(c) (band A's own change at q at fixed scale, i.e. what band A's direct effect alone would predict); mediated = total − direct; the share carried by band B = ΔB(c), by L62–63 = ΔLp(c).

Statistics: target group primary, per position separately; author-team cluster bootstrap 2,000 draws (a18b_common.Boot, seed 45), 95 % percentile CIs, no multiplicity correction (exploratory). Control group and target − control within citation bins (Stage 10 weights, ≥ 20 per group per bin, as a40) reported as secondary.

## Reading rules (per position q, target group; "removal" = A-resample-pos@q and A-resample-all, each judged separately and both reported)
R1 "B depends on A (transform)": removal lowers band-B push (ΔB CI < 0) AND lowers writer activation (ΔW_act, set PS, CI < 0), AND flip@q lowers band-B push further than A-resample-pos@q (ΔB(flip) − ΔB(resample-pos) CI < 0).
   Partial versions are reported as such ("B push depends on A but flip does not go further", "push drops but writer activation not CI-supported").
R2 "B cancels A": removal raises band-B push (ΔB CI > 0) OR, with clean comp(true) < 0 (CI < 0), removal moves comp toward / past 0 (Δcomp CI > 0); AND flip@q raises band-B push (ΔB(flip) CI > 0).
   If only the comp criterion holds and band-B push does not rise, the reading is "B's anti-A component depends on A (partial cancellation of A's direction), not a cancellation of gold push".
R3 "independent": ΔB(removal) 95 % CI inside ±0.10 · |mean TS_B| (target, same position) — band B unaffected within 10 % of its clean title-specific push.
R4 none of R1–R3: "inconclusive" (report the numbers).
If R1 and R2 both hold (e.g. push falls but the anti-A component also shrinks), report both: "B reads A's gold content (transform) while its anti-A component is A-dependent".
Per-layer resamples, A-mean, fullflip: descriptive only (which band-A layer drives band B; mean-ablation as a comparison to resampling).
Total vs direct: |mediated| larger than |direct| with CI excluding 0 → "band A acts mostly through later layers"; mediated CI including 0 → "band A's effect on the output ≈ its direct write". Sign stated.
P0 and PS reported separately; a rule that holds at PS but not at P0 is reported as position-specific. Any statement goes only into the exploratory report; no deck / hypothesis-table change without the user.

## Checks (WARN only, numbers kept; only code crashes stop the run)
C1 parity: clean true / false_0 per-layer MLP DLA (L50–63) and gold logit vs raw/a40 (same papers, batch-1 runs): |Δ gold logit| ≤ 0.5 and |Δ push_l| ≤ 0.25 + 0.02 |value| on ≥ 0.95 of rows (batched bf16 vs batch-1).
C2 construction: in A-resample-pos@q the band-A MLP outputs at q equal the cached false_0 values (|Δ push| ≤ 0.25 on ≥ 0.99); flip gives Ap = 2 Ap(false_0) − Ap(true) within the same tolerance.
C3 causality: copies intervening only at PS leave every P0 quantity of that copy equal to the clean copy (≤ 0.25 on ≥ 0.99).
C4 DLA sum: Σ all attention + MLP + embedding DLA × own scale ≈ final gold logit (|Δ| ≤ 0.5 + 0.02 |logit| on ≥ 0.99).
C5 tiny CPU full pipeline (random 64-layer model) incl. skip-if-done and analysis, before the GPU trial; 1-shard GPU trial + projection; budget ≤ 0.5 GPU-h.
