# keyvsname — does band A (L52–56) hand band B (L57–61) an abstract key, or already the surname? — reading rules
(written 2026-12-06 BEFORE any data; EXPLORATORY follow-up of X2 "bandkey", not a locked test)

Builds on 381_stage13/summary_bandkey/ (X2; rules sha256 8a2ba9cdae3d5c17…). X2 limit: band A's own direct push on the gold
surname recovers about as much as band B's push, so H-key (band A writes an abstract key that band B turns into the surname) and
H-name (band A already writes the surname direction, band B amplifies it) were not separated.
Code: ~/jlens_work/13_stage13/keyvsname_run.py (new file; imports x2_bandkey, a18b_common, genbattery, e2ext_b read-only; its own
sha256 recorded in every output). Raw: 381_stage13/raw/keyvsname/. Logs: 381_stage13/logs/keyvsname/. Summary: this folder.
Model Qwen3-32B bf16, teacher forcing, the X2 chain prompt and positions (genbattery.chain): PS = first author's surname-first token
position (gold = that token); P0 = first answer position (causality check only).

## Recipients and donors (X2 samples and donor sets reused exactly; PRIMARY sets only, to stay inside the GPU budget)
- b600 target group (X2 primary set; 299 recipients with a chain; fict available for 288). Donors: false_0 (baseline), false_1
  (different-paper control), self (own true title), fict (same-meaning made-up title), tp6 (topic-matched other-team title; X2 frozen
  config raw/x2key/config/b600_tp6.parquet, read only).
- bsa guarded recipients (X2 primary set; 150). Donors: false_0, false_1, self, sa (other paper by the same first author), tp (topic).
- Donor run = donor prompt + the recipient's first-author name tokens (as X2). b600 control group and bsa unguarded are NOT run.

## Subspaces (per recipient; fixed by the CPU precheck from tokenizer + unembedding weights only, before any GPU run)
Let w_t = γ ⊙ W_U[t] (γ = final RMSNorm weight, W_U = lm_head). The direct-logit read-out of token t from a vector v is v · w_t.
- SN ("surname tokens", PRIMARY): span of w_t for every token t in the tokenisations (add_special_tokens = False) of the first
  author's surname string s (decode of the chain's name tokens from the surname-first token on, stripped) in the variants
  " s", "s", " s.lower()", "s.lower()", " s.upper()", "s.upper()", " s.capitalize()", "s.capitalize()" (deduplicated), plus the gold
  token itself. Dimension d_SN = rank of that set (orthonormalised by QR, rank tolerance 1e-6 of the largest diagonal).
- SN16 ("strong"): SN ∪ the 16 tokens (not already in SN) whose w_t has the highest cosine with w_gold over the whole vocabulary.
  d_SN16 = d_SN + 16 unless rank-deficient.
- RND / RND16 (random controls): span of d_SN (resp. d_SN16) i.i.d. Gaussian vectors in the residual space, orthonormalised; seed =
  crc32(paper_id) (+1 for RND16); the same random subspace for every layer and donor of that recipient.
Projection P_X v = Q_X Q_Xᵀ v (fp32), applied separately to each of the five band-A MLP output vectors at PS.

## Copies (one batched forward of the recipient's TRUE chain; edits only at PS, only the MLP outputs of L52–56, as X2)
v_d,l = donor d's L52–56 MLP output at its PS (from a batch-1 donor run); for "self" = the recipient's own true run.
- full:d      v := v_d                        for d in {self, f0, f1, D1, D2}  (= X2 arms; replication anchor)        [condition (i)]
- rm_X:d      v := (I − P_X) v_d              X in {SN, SN16}, d in {self, D1, D2, f0}                                 [condition (ii)]
- rnd_X:d     v := (I − P_RX) v_d             random control of the same dimension, d in {self, D1, D2}                 [(ii) control]
- on_X:d      v := (I − P_X) v_f0 + P_X v_d   d in {self, D1, D2}: false_0 write with only d's surname component put in  [condition (iii)]
              (on_X:self = the true-run surname component inserted into the false_0 write, the condition named in the design)
- on_RX:self  v := (I − P_RX) v_f0 + P_RX v_self   random control for (iii)
(D1, D2) = (fict, tp6) for b600, (sa, tp) for bsa. rm_X:f0 is a diagnostic (effect of zeroing the baseline's own component).
Band B and later layers run freely; all five band-A layers are overwritten at PS (as X2).

## Quantities (as X2; at PS; u = w_gold; s = final-norm scale of the unedited true copy at PS = fixed scale)
- band-B push Bp(c) = Σ_{l=57..61} (MLP_l output(c) · u) · s   (PRIMARY)
- final gold logit GL(c) (own final norm; SECONDARY, same rules applied descriptively)
- band-A direct push Ap(c) = Σ_{52..56} likewise (descriptive; ≈ 0 for rm_SN copies by construction); late L62–63 push (descriptive)
- R_c = Σ_p [X(c) − X(full:f0)] / Σ_p [X(true) − X(full:f0)]   (ratio of means; X = Bp, GL, Ap, late)
- share of (i): sh_c(d) = R_c(d) / R_full(d)  (rm, rnd, on copies of donor d), computed draw by draw.
- Norm share removed: per recipient, layer and donor, ‖P_X v‖² / ‖v‖² (and the same for the summed band-A write Σ_l v_l);
  reported as mean and median over recipients, for SN, SN16, RND, RND16; plus the share of the summed write's direct gold push
  that the subspace carries (= 1 for SN, by construction).
- Statistics: author-team cluster bootstrap 2,000 draws (a18b_common.Boot, seed 47), one draw set shared by all estimates (paired);
  95 % percentile CIs; no multiplicity correction (exploratory).

## Reading rules (Bp, primary subspace SN; per donor d; primary donors self (both sets), fict (b600 target), sa (bsa guarded);
## tp6 and tp get the same rule but are descriptive)
Precondition per donor: R_full(d) CI lower > 0.2, else "d: not interpretable" (share undefined in practice).
- H-key(d):  sh_rm_SN(d) ≥ 0.5  AND  |sh_rnd_SN(d) − 1| ≤ 0.1  AND  sh_on_SN(d) ≤ 0.2
             → "H-key: band B reads more than a written surname".
- H-name(d): sh_rm_SN(d) ≤ 0.2  AND  sh_on_SN(d) ≥ 0.5
             → "H-name: band A already writes the surname, band B amplifies".
             Qualifier: if sh_rnd_SN(d) < 0.9, add "(qualified: random removal of the same dimension also lowers R)".
- otherwise "mixed" (shares sh_rm, sh_on, sh_rnd reported).
Readings use point estimates; a reading is tagged "(CI-firm)" if the matching CI bounds also meet the thresholds (H-key: sh_rm CI
lower ≥ 0.5 and sh_on CI upper ≤ 0.2; H-name: sh_rm CI upper ≤ 0.2 and sh_on CI lower ≥ 0.5), else "(point only)".
Overall reading: if self (b600 target), self (bsa guarded), fict and sa all get the same label → that label; otherwise "mixed across
donors" with the per-donor labels listed.
Robustness: the same rules applied with SN16 (and its RND16 control); if the overall label differs from SN the report says "reading
not robust to subspace size (SN vs SN16)". GL readings reported descriptively with the same rule.
Additivity (descriptive): sh_rm + sh_on, and the baseline-corrected sh_rm − R_rm(f0)/R_full(d).
f1 control: as X2, R_full(f1) is reported; if its CI excludes 0 and |R| > 0.2 → WARN "different-paper baseline unstable".

## Checks (WARN only, numbers kept; only code crashes stop the run)
W1 full:self = true: |Bp(full:self) − Bp(true)| ≤ 0.25 + 0.02 |Bp(true)| on ≥ 0.99 of recipients.
W2 install: in every edited copy, each L52–56 MLP output at PS equals the intended vector (relative L2 error ≤ 1e-2) on ≥ 0.99.
W3 causality: P0 MLP DLA × s of every edited copy equals the unedited true copy (|Δ| ≤ 0.25) on ≥ 0.99.
W4 positions: donor PS token = recipient PS token (= 1; full post-title tail reported as in X2).
W5 replication: per-recipient Bp(true), Bp(full:f0), Bp(full:D1) vs X2 raw (raw/x2key): |Δ| ≤ 0.25 + 0.02 |v| on ≥ 0.95; and
   R_full(fict) b600 target, R_full(sa) bsa guarded within 0.05 of X2 (0.714, 0.934).
W6 projection: rm_SN copies' band-A direct gold push |Σ_A DLA| × s ≤ 0.05 + 0.01 · |Σ_A DLA of full| × s on ≥ 0.99 (bf16 rounding).
W7 subspace: d_SN ≥ 1 for every recipient; rank deficiency of SN16 counted.

## Pipeline / budget
CPU precheck (chains, subspace token lists from tokenizer + lm_head / final-norm weights read on CPU, dims, alignment) → tiny CPU test
on a random 64-layer model (whole pipeline incl. skip-if-done and analysis) → 1-shard GPU trial per run + time projection → full run
(≤ 0.4 GPU-h total, ≤ 2 GPU jobs queued) → CPU analysis → report.md in this folder.

## Limitations (stated in advance)
Exploratory; one prompt format; teacher forcing; edit at PS only; MLP outputs only; "surname direction" = the unembedding read-out
directions of the surname's tokens (+ 16 nearest), so a surname representation that band B reads through other directions (e.g. its
own input norm / non-unembedding features) is not removed — H-key under this test means "band B reads more than the unembedding-
aligned surname component", not proof of an abstract key; removal sets the component to 0 (not to the baseline's value); DLA is the
direct effect only with fixed scale; only primary sets; bsa first-author identity rests on name strings; R and shares are ratios of
means and unstable when the denominator is small.
