# "Unknown"-type writes at the initial position — reading rules (written 2026-12-03 before running; EXPLORATORY, CPU on a40 residuals)

Data: raw/a40 residual stream L49–L62 at P0 and PS (300 target / 300 control; true, false_0, deleted). Block write w_l = resid_l − resid_{l−1} (attention + MLP combined), band A = L52–56, band B = L57–61, plus L62; projected through γ⊙W_U at the true run's final-norm scale (midband_writeout.py functions, imported read-only).

Token sets (fixed now, by decoded-and-stripped text, case-insensitive):
- UNK (strict): unknown, unk, n/a, na, n.a., none, anonymous, anon, unspecified, unbekannt, inconnu, desconocido, 未知, 不明, 不详, 匿名, 无, 未知的.
  Also any token whose stripped text starts with "unknown" or "未知" or "不明".
- REF (broad, secondary): UNK plus: not, no, nobody, cannot, can't, unclear, sorry, ?, ??, ???, 不, 没有, 无法.
Metrics per paper × condition × position × unit (band A, band B, L62, and each layer L50–L62):
- share_UNK = fraction of the top-50 write tokens in UNK; baseline = the same for 200 random Gaussian directions and the vocabulary share.
- push_UNK = projection of the write on the centred mean UNK direction (mean of γ⊙W_U rows of UNK minus the vocab mean), fixed scale (logit units).
- Final-ish readout: probability mass on UNK tokens from resid L62 (no L63; stated).
Team bootstrap 2,000 (a18b_common.Boot, seed 44); within-bin target − control as in a40.

Readings (fixed now):
- (a) "P0 writes toward 'unknown'": band-A share_UNK at P0 (true title, target) > random baseline AND > PS, both CI-supported, and push_UNK at P0 > 0 (CI > 0).
- (b) If (a) holds: target − control of band-A push_UNK at P0. CI ∋ 0 and bounded within ±50 % of the target value → "recognised papers write 'unknown' just as much" (strong descriptive result: the model writes toward "don't know" even for papers it recognises). Target < control (CI < 0) → "recognition reduces the 'unknown' write". Target > control → "recognised papers write MORE 'unknown'".
- (c) Title dependence: push_UNK true vs false_0 vs deleted at P0 (descriptive; if true ≈ false_0, the 'unknown' write is not title-specific).
- If (a) fails, the earlier mid-band observation ("Unknown/未知/不明" among band-A top tokens at P0) is not a robust share-level effect.
