# X2 — What "key" does band A (L52–56) hand to band B (L57–61)? — reading rules (written 2026-12-03 BEFORE any data; EXPLORATORY, not a locked test)

Open puzzle #4. Code: ~/jlens_work/13_stage13/x2_bandkey.py (new file; imports a18b_common, genbattery, e2ext_b read-only; sha recorded
in every output). Raw: 381_stage13/raw/x2key/. Summary: 381_stage13/summary_x2/ (this directory also holds unrelated files of an older
2026-11-05 "X2" subspace analysis: fit_sanity.csv, subspaces_L*.npz, x2_capture.csv — not part of this experiment).
Model Qwen3-32B bf16, teacher forcing, chain prompt and positions of genbattery.chain (as a40 / bandAB): Stage 10 prompt + the first
author's name tokens; PS = first author's surname-first token position (gold = that token), P0 = first answer position.

## Recipients and donors (= addendum 37 donor sets / papers, reused exactly)
- Run "b600": addendum 35/37 600-paper sample (a18b_config/sample600.parquet, 24 shards). Donors per recipient p:
  - false_0 (real title of another paper, same frame) = BASELINE; false_1 = second different-paper control;
  - fict = addendum 20 made-up title with the same meaning (391_groups/raw/a20v2_freeze/fict_titles.parquet; its stored prompt ids;
    574 of the 600 papers);
  - tp6 = topic-matched different-author real title (NEW control, same rule as the addendum 37 topic donor: same field, highest
    all-mpnet-base-v2 title cosine, different author team, no shared author surname; prompt = Stage 10 prompt with that title and
    p's year). Fixed by the CPU precheck before any GPU run.
- Run "bsa": addendum 37 same-first-author recipients (raw/e2ext_b/config/recipients.parquet, 355; primary = 150 guarded).
  Donors: false_0 (baseline), false_1 (control), sa = other paper by the same first author (addendum 37 donor_sa), tp = addendum 37
  topic donor (donor_tp). sa / tp prompts = Stage 10 prompt with the donor title and the RECIPIENT's year (as addendum 37).
- Every donor run = donor prompt + the RECIPIENT's first-author name tokens (teacher forced), so the donor's PS holds the same token
  with the same name prefix. Recipients without a chain (genbattery.chain None: first author not given-first etc.) are skipped
  and counted.

## Arms (one batched forward of the recipient's TRUE chain; edits only at PS, only the MLP outputs of L52, L53, L54, L55, L56)
- true: unedited (CEILING).
- self: L52–56 MLP outputs at PS := the recipient's own true values from a separate batch-1 forward (construction check, R ≈ 1).
- f0: := the false_0 donor run's L52–56 MLP outputs at its PS (BASELINE; = bandAB rpos@PS).
- f1: := false_1 donor's (different-paper control; expected R ≈ 0).
- fict, tp6 (b600) / sa, tp (bsa): := that donor run's L52–56 MLP outputs at its PS.
All five band-A layers are overwritten at PS (later band-A layers' natural reaction is therefore replaced too); band B and later layers
run freely.

## Quantities (at PS; u = γ ⊙ W_U[gold]; s = final-norm scale of the unedited true copy at PS = fixed scale)
- band-B push Bp(c) = Σ_{l=57..61} (MLP_l output(c) · u) · s   (PRIMARY)
- final gold logit GL(c) (each copy's own final norm; the real output)   (SECONDARY)
- band-A push Ap(c) = Σ_{52..56} likewise (descriptive: how much gold the donor's band-A write pushes directly); late push L62–63
  (descriptive).
- Recovery R_X(d) = Σ_p [X(d) − X(f0)] / Σ_p [X(true) − X(f0)]   (ratio of means over the set; X = Bp, GL, Ap).
- Statistics: author-team cluster bootstrap 2,000 draws (a18b_common.Boot, seed 47), one draw set shared by all estimates (paired);
  95 % percentile CIs; no multiplicity correction (exploratory). Differences of R are taken draw by draw.

## Sets
- fict, tp6, f1 in b600: PRIMARY = target group (as addendum 37); control group secondary.
- sa, tp, f1 in bsa: PRIMARY = guarded recipients (all groups, n ≈ 150, as addendum 37 T1); secondary: guarded target-only, all 355.
- Recipients for which a donor is missing (no fict title, no chain) drop out of that donor's R only; n reported per R.

## Reading rules (on R_B = R of band-B push, primary sets; GL reported alongside, same rules applied descriptively)
P0 (precondition, per set): mean gap Bp(true) − Bp(f0) with 95 % CI lower > 0; otherwise that set is "not interpretable".
K1 meaning-based key: R_B(fict) ≥ 0.5 (point) with CI lower > 0 → "band A's key is meaning-based".
    Qualifier: if additionally R_B(fict) − R_B(tp6) has CI lower > 0 → "…beyond topic (meaning of THIS title, not just its field/topic)";
    if R_B(tp6) ≥ 0.5 as well and the difference CI includes 0 → "…but not separable from topic-level similarity".
K2 author-level: R_B(sa) ≥ 0.5 (point) AND R_B(sa) − R_B(tp) CI lower > 0 → "band A already writes author-level information".
    If R_B(sa) ≥ 0.5 but the difference CI includes 0 → "same-author donor works, not separable from topic".
K3 paper-specific: every donor R_B (fict, tp6, sa, tp) has CI upper < 0.5 (only the own title restores ≥ half) → "key is paper-specific
    beyond meaning". If all point estimates are < 0.5 but some CI reaches 0.5 → "leaning paper-specific (inconclusive)".
K4 otherwise → "inconclusive" (numbers reported).
K1 and K2 can hold together (both reported). Intermediate R (0.2–0.5 with CI > 0) is reported as "partial transfer" for that donor.
Control rules (do not change the reading, qualify it):
- f1: if R_B(f1) CI excludes 0 and |R_B(f1)| > 0.2 → WARN "different-paper baseline unstable" and every reading is reported as
  "qualified by unstable baseline".
- self: R_B(self) outside [0.95, 1.05] → WARN construction.
- Ap: if a donor's R_A (band-A direct gold push) is ≥ 0.5 the report says the donor's band-A write itself already pushes the gold
  token (so "key" and "content" are not separated for that donor); stated, no change to the reading.
Any statement goes only into summary_x2/report.md (exploratory); no deck / doc / STATUS change.

## Checks (WARN only, numbers kept; only code crashes stop the run)
W1 self = true: |Bp(self) − Bp(true)| ≤ 0.25 + 0.02 |Bp(true)| on ≥ 0.99 of recipients (batched vs batch-1 bf16).
W2 install: in every swapped copy, each L52–56 MLP DLA at PS equals the donor run's value (|Δ| ≤ 1e-3 + 1e-3·|v|, unscaled) on ≥ 0.99.
W3 causality: P0 (before PS) quantities of every edited copy equal the unedited true copy (|Δ MLP DLA × s| ≤ 0.25) on ≥ 0.99.
W4 positions: donor PS token = recipient PS token and the donor prompt ends with the same post-title tail ids as the recipient's
   (checked in the CPU precheck and in every unit).
W5 parity with bandAB for papers in both samples: Bp(true), Bp(f0) vs raw/bandAB (true, rpos@PS): |Δ| ≤ 0.25 + 0.02|v| on ≥ 0.95.
W6 DLA sum: Σ embedding + attention + MLP DLA × own scale ≈ final gold logit (|Δ| ≤ 0.5 + 0.02 |logit|) on ≥ 0.99 (unedited copy).

## Pipeline / budget
CPU precheck (chains, donors, tp6 freeze, alignment) → tiny CPU test on a random 64-layer model (whole pipeline incl. skip-if-done and
analysis) → 1-shard GPU trial per run + projection → full run (≤ 0.6 GPU-h total, ≤ 2 GPU jobs queued) → CPU analysis → report.md.

## Limitations (stated in advance)
Exploratory; one prompt format; teacher forcing; edit at PS only (title-position band-A writes untouched); MLP outputs only; DLA = direct
effect on the gold logit only, fixed scale; bsa recipients few and first-author identity rests on name strings (homonyms possible); a
same-author donor may itself be recognised (its band-A write may be the donor paper's own author recall); fictitious titles may share
rare words with the true title; recovery is a ratio of means and is unstable if the gap is small.
