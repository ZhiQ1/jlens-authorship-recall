"""EXPLORATORY follow-ups on the addendum 40 data (new file 2026-12-03; CPU only; not part of the locked tests).
(A) Three title conditions side by side (true / false_0 / deleted, + mean of false_0..4): absolute late-MLP push on the gold
    token, rms, gold logit, rank, attention and earlier-layer contributions → where does true − deleted = −0.82 at P0 come from?
(B) Name-type split (first author's first token = initial vs given name): T1/T2/T3 quantities per type.
Reading rules written in summary_a40_followup/rules_written_before_data.md before running.
"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A
import a40_writeout as W

OUT = A.R13 / 'summary_a40_followup'; OUT.mkdir(exist_ok=True)
D = W.load_raw(A.R13 / 'raw/a40')
pids = D['paper_id']; C = list(W.CONDS); ci = {c: C.index(c) for c in C}
mlp, att, emb, rms = (D[k].astype(float) for k in ('mlp', 'attn', 'emb', 'rms'))   # mlp/attn [n,7,64,2]; emb/rms [n,7,2]
gl = D['gold_logit'].astype(float); rk = D['rank'].astype(float)
B = A.Boot(nb=2000, seed=41); G = B.meta.group_tight.reindex(pids).to_numpy()
nt = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'role'])
t0 = nt[(nt.author_index == 0) & (nt.token_index == 0)].set_index('paper_id').role.reindex(pids).to_numpy()
L = list(range(56, 64)); E = list(range(0, 56)); FAL = [c for c in C if c.startswith('false')]


def cond_arr(f, c):
    return np.mean([f(x) for x in FAL], 0) if c == 'false_mean' else f(c)


def q(c, pi):
    """per-paper quantities for condition c at position pi."""
    rt = rms[:, ci['true'], pi]
    def g(x):
        i = ci[x]; r = rms[:, i, pi]
        return dict(mlp_fixed=mlp[:, i, L, pi].sum(1) * rt, mlp_own=mlp[:, i, L, pi].sum(1) * r,
                    attn_fixed=att[:, i, L, pi].sum(1) * rt, early_fixed=(mlp[:, i, E, pi].sum(1) + att[:, i, E, pi].sum(1) + emb[:, i, pi]) * rt,
                    rms=r, gold_logit=gl[:, i, pi], m=-np.log10(rk[:, i, pi]))
    if c == 'false_mean':
        parts = [g(x) for x in FAL]; return {k: np.mean([p[k] for p in parts], 0) for k in parts[0]}
    return g(c)


def est(v, m):
    e, b = B.mean(pids[m], v[m]); lo, hi = A.Boot.ci(b); return e, lo, hi


rows = []
for grp in ('target', 'control'):
    m = G == grp
    for pi, p in enumerate(['P0', 'PS']):
        Q = {c: q(c, pi) for c in ('true', 'false_0', 'delete', 'false_mean')}
        for k in Q['true']:
            for c in Q:
                e, lo, hi = est(Q[c][k], m); rows.append(dict(group=grp, pos=p, qty=k, what=c, est=e, lo=lo, hi=hi))
            for a, b_ in [('true', 'false_0'), ('true', 'delete'), ('false_0', 'delete'), ('true', 'false_mean'), ('false_mean', 'delete')]:
                e, lo, hi = est(Q[a][k] - Q[b_][k], m); rows.append(dict(group=grp, pos=p, qty=k, what=f'{a} − {b_}', est=e, lo=lo, hi=hi))
T = pd.DataFrame(rows); T.to_csv(OUT / 'threecond.csv', index=False)

# (B) name type split
R = np.load(A.R13 / 'summary_a40/probe_perpaper.npz', allow_pickle=True)
assert (R['paper_id'] == pids).all(), 'probe paper order differs'
RR = R['R']; lay = list(R['layers']); Ls = [lay.index(l) for l in range(56, 63)]
P_ts = {pi: (RR[Ls, pi, ci['true'], 1, 1] - RR[Ls, pi, ci['false_0'], 1, 1]).mean(0) for pi in range(2)}
rows = []
for typ in ('initial_first', 'given_first', 'all'):
    for grp in ('target', 'control'):
        m = (G == grp) & ((t0 == typ) if typ != 'all' else True)
        W0 = q('true', 0)['mlp_fixed'] - q('false_0', 0)['mlp_fixed']; WS = q('true', 1)['mlp_fixed'] - q('false_0', 1)['mlp_fixed']
        for nm, v in [('W_P0', W0), ('W_PS', WS), ('W_PS − W_P0', WS - W0), ('P_P0', P_ts[0]), ('P_PS', P_ts[1])]:
            e, lo, hi = est(v, m); rows.append(dict(type=typ, group=grp, qty=nm, n=int(m.sum()), est=e, lo=lo, hi=hi))
N = pd.DataFrame(rows); N.to_csv(OUT / 'nametype.csv', index=False)
print('first-token roles:', pd.Series(t0).value_counts().to_dict())


def tab(df, idx):
    df = df.copy(); df['val'] = [f'{e:+.3f} [{lo:+.3f}, {hi:+.3f}]' for e, lo, hi in zip(df.est, df.lo, df.hi)]
    return df.pivot_table(index=idx, columns='what' if 'what' in df else 'qty', values='val', aggfunc='first')


def mdt(df):
    df = df.reset_index(); cols = [str(c) for c in df.columns]
    return '\n'.join(['| ' + ' | '.join(cols) + ' |', '|' + '---|' * len(cols)] + ['| ' + ' | '.join(str(v) for v in r) + ' |' for r in df.values])


md = ['# Addendum 40 follow-ups (EXPLORATORY; not locked; team bootstrap 2,000, seed 41)\n',
      '## A. Three title conditions side by side (Σ L56–63 unless noted; "fixed" = scored with the true run\'s final-norm scale)\n']
for grp in ('target', 'control'):
    for p in ('P0', 'PS'):
        md += [f'### {grp}, {p}\n', mdt(tab(T[(T.group == grp) & (T.pos == p)], 'qty')), '']
md += ['## B. Name-type split (W fixed scale, true − false_0; P = probe TS-MRR mean L56–62, set ii)\n', mdt(tab(N.assign(what=N.qty), ['type', 'group'])), '']
(OUT / 'report.md').write_text('\n'.join(md)); print('\n'.join(md))
