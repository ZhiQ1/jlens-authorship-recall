"""X5 (EXPLORATORY, new file 2026-12-03): given-first P0 push — author memory or topic prior? Rules summary_givenfirst/rules_written_before_data.md."""
import sys; from pathlib import Path; import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A, a40_writeout as W
OUT = A.R13 / 'summary_givenfirst'
D = W.load_raw(A.R13 / 'raw/a41'); pids = D['paper_id']; C = list(W.CONDS)
mlp = D['mlp'].astype(float); rms = D['rms'].astype(float); L = list(range(56, 64))
W0 = (mlp[:, C.index('true'), L, 0].sum(1) - mlp[:, C.index('false_0'), L, 0].sum(1)) * rms[:, C.index('true'), 0]
gold0 = D['gold'][:, 0].astype(int)
B = A.Boot(nb=2000, seed=45); grp = B.meta.group_tight.reindex(pids).to_numpy()
P = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'field', 'citation_bin']).set_index('paper_id')
nt = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'token_id', 'role'])
t0 = nt[(nt.author_index == 0) & (nt.token_index == 0)].set_index('paper_id')
role = t0.role.reindex(pids).to_numpy()
coh = t0[['token_id']].join(P[['field']], how='inner')
cnt_f = coh.groupby(['field', 'token_id']).size(); n_f = coh.groupby('field').size(); cnt_a = coh.groupby('token_id').size(); n_a = len(coh)
fld = P.field.reindex(pids).to_numpy(); cb = P.citation_bin.reindex(pids).to_numpy()
pf = np.array([(cnt_f.get((f, g), 0) - 1) / max(n_f.get(f, 1) - 1, 1) for f, g in zip(fld, gold0)])
pa = np.array([(cnt_a.get(g, 0) - 1) / (n_a - 1) for g in gold0])
m = role == 'given_first'; T = (grp == 'target').astype(float)
X = pd.DataFrame(dict(y=W0, T=T, lp=np.log(pf + 1e-4), cb=cb))[m]
X['lpz'] = (X.lp - X.lp.mean()) / X.lp.std()
Dm = pd.get_dummies(X.cb, prefix='cb', drop_first=True).astype(float)
Xm = np.column_stack([np.ones(len(X)), X['T'], X['lpz'], Dm.values]); y = X.y.values; pm = pids[m]
def ols(idx): 
    b, *_ = np.linalg.lstsq(Xm[idx], y[idx], rcond=None); return b[1], b[2]
bT, bP = ols(np.arange(len(y)))
# team bootstrap over papers via Boot's team draws: resample with the Boot weights
Wt = B.W(pm); bs = []                                    # team-cluster bootstrap weights [nb, n] (shared draw)
for w in Wt:
    sw = np.sqrt(w); b_, *_ = np.linalg.lstsq(Xm * sw[:, None], y * sw, rcond=None); bs.append((b_[1], b_[2]))
bs = np.array(bs); ciT = np.percentile(bs[:, 0], [2.5, 97.5]); ciP = np.percentile(bs[:, 1], [2.5, 97.5])
# matched same-token contrast
gm = gold0[m]; Tm = T[m] == 1; diffs = []; dp = []
for i in np.where(Tm)[0]:
    j = np.where((~Tm) & (gm == gm[i]))[0]
    if len(j): diffs.append(y[i] - y[j].mean()); dp.append(pm[i])
diffs = np.array(diffs)
e, b = B.mean(np.array(dp), diffs) if len(diffs) else (np.nan, np.array([np.nan])); lo, hi = A.Boot.ci(b) if len(diffs) else (np.nan, np.nan)
mem = ciT[0] > 0 and len(diffs) >= 30 and lo > 0; pri = ciP[0] > 0 and (ciT[0] <= 0 or (len(diffs) >= 30 and lo <= 0))
rd = ('prior plus memory' if mem and ciP[0] > 0 else 'author memory' if mem else 'topic prior' if pri else 'not determined')
if len(diffs) < 30: rd += ' (matched contrast not informative: n < 30)'
txt = [f'# X5 given-first P0 push (EXPLORATORY; a41 data; n given-first {int(m.sum())}: T {int(Tm.sum())}, C {int((~Tm).sum())})', '',
       f'- raw means: W_P0 target {y[Tm].mean():+.3f}, control {y[~Tm].mean():+.3f}',
       f'- OLS target coefficient (adj. for log field prior + citation bin): {bT:+.3f} [{ciT[0]:+.3f}, {ciT[1]:+.3f}]',
       f'- prior slope (per SD of log field prior): {bP:+.3f} [{ciP[0]:+.3f}, {ciP[1]:+.3f}]',
       f'- matched same-gold-token contrast (target − control mean): {e:+.3f} [{lo:+.3f}, {hi:+.3f}], n targets with a match {len(diffs)}',
       f'- field prior share: median {np.median(pf[m]):.4f}; whole-cohort prior median {np.median(pa[m]):.4f}', '',
       f'**Reading (rule): {rd}**', '', 'Team bootstrap: a18b_common.Boot shared team-cluster weights (weighted OLS per draw) and Boot.mean for the matched contrast.']
(OUT / 'report.md').write_text('\n'.join(txt)); print('\n'.join(txt))
