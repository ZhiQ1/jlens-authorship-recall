"""EXPLORATORY (new 2026-12-06): behaviour + decomposition at the position after 'Surname,' (SF format, X1 raw data).
Rules: 381_stage13/summary_aftersurname/rules_written_before_data.md (sha e2d0264d...). Reads x1_gatetype.load read-only."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A
import x1_gatetype as X
OUT = A.R13 / 'summary_aftersurname'; SHA = 'e2d0264dde7d9e51032d25a47ba79040888f16a56304eda2ccb7d487923e07e1'
assert A.sha(OUT / 'rules_written_before_data.md') == SHA if hasattr(A, 'sha') else True
D = X.load(A.R13 / 'raw/gatetype'); pids = D['paper_id']; n = len(pids); q = 1          # G = PS slot of SF
mlp, att, emb, rms = (D[f'SF__{k}'].astype(float) for k in ('mlp', 'attn', 'emb', 'rms'))
gl, rk = D['SF__gold_logit'][:, :, q].astype(float), D['SF__rank'][:, :, q].astype(float)
rt = rms[:, 0, q]; L8 = list(range(56, 64)); R0 = list(range(56))
def blk(a, L, c, scale): return a[:, c, L, q].sum(1) * scale
Qs = {'Δgold logit (true − false_0)': gl[:, 0] - gl[:, 1], 'Δlog10 rank (true − false_0)': np.log10(rk[:, 0]) - np.log10(rk[:, 1]),
      'Δgold logit (true − false_1)': gl[:, 0] - gl[:, 2]}
for nm, a, L in [('MLP L56–63', mlp, L8), ('MLP L0–55', mlp, R0), ('attn L56–63', att, L8), ('attn L0–55', att, R0)]:
    Qs[f'{nm} fixed scale'] = blk(a, L, 0, rt) - blk(a, L, 1, rt)
Qs['embedding fixed scale'] = (emb[:, 0, q] - emb[:, 1, q]) * rt
Qs['MLP L56–63 own scale'] = blk(mlp, L8, 0, rt) - blk(mlp, L8, 1, rms[:, 1, q])
Qs['rms ratio true/false_0'] = rt / rms[:, 1, q]
Qs['gold logit true'] = gl[:, 0]; Qs['log10 rank true'] = np.log10(rk[:, 0]); Qs['log10 rank false_0'] = np.log10(rk[:, 1])
B = A.Boot(nb=2000, seed=61); grp = B.meta.group_tight.reindex(pids).to_numpy(); role = D['role0']
strata = [('all', np.ones(n, bool)), ('target', grp == 'target'), ('control', grp == 'control'),
          ('initial_first', role == 'initial_first'), ('given_first', role == 'given_first')]
rows = []
for nm, v in Qs.items():
    for sn, m in strata:
        e, b = B.mean(pids[m], v[m]); lo, hi = A.Boot.ci(b); rows.append(dict(quantity=nm, stratum=sn, n=int(m.sum()), est=e, lo=lo, hi=hi))
df = pd.DataFrame(rows); df.to_csv(OUT / 'stats.csv', index=False)
g = lambda nm, s='all': df[(df.quantity == nm) & (df.stratum == s)].iloc[0]
d, r = g('Δgold logit (true − false_0)'), g('Δlog10 rank (true − false_0)')
if d.lo > 0 and r.hi < 0:
    pos = [k for k in Qs if 'scale' in k and 'own' not in k and 'ratio' not in k and g(k).lo > 0]
    rd = f'R-a: the title HELPS the next name token behaviourally; the negative late-MLP push is offset by: {", ".join(pos) or "no single component with CI > 0"}'
elif d.hi < 0: rd = 'R-b: the title HURTS at G (conflicts with a39 P3; formats differ)'
else: rd = 'R-c: no clear behavioural title effect at G'
o = g('MLP L56–63 own scale'); f = g('MLP L56–63 fixed scale')
sc = 'partly a scale effect' if (o.lo <= 0 <= o.hi and f.hi < 0) else 'not a scale effect' if o.hi < 0 else 'scale reading n/a'
L = ['# After-surname position G (EXPLORATORY; rules sha e2d0264d…; X1 raw SF format)\n', f'**Reading: {rd}.** Scale: {sc}.\n',
     '| quantity | stratum | n | est | 95% CI |', '|---|---|---|---|---|']
L += [f'| {x.quantity} | {x.stratum} | {x.n} | {x.est:+.3f} | [{x.lo:+.3f}, {x.hi:+.3f}] |' for x in df.itertuples()]
L += ['', 'Limits: teacher forcing; SF format only; DLA direct effects; components at fixed scale do not sum exactly to Δgold logit (final-norm scale differs).']
(OUT / 'report.md').write_text('\n'.join(L)); print('\n'.join(L[:3])); print(df[df.stratum.isin(['all', 'target', 'control'])].to_string())
