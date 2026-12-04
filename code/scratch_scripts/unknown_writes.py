"""EXPLORATORY (new file 2026-12-03): do the mid-band writes at the initial position point toward 'unknown'-type tokens?
Rules: 381_stage13/summary_unknown/rules_written_before_data.md (sha caa0c3ae...). Reuses midband_writeout.py read-only."""
import sys, json, time
from pathlib import Path
import numpy as np, pandas as pd, torch
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A
import midband_writeout as M

OUT = A.R13 / 'summary_unknown'; RULES_SHA = 'caa0c3ae84e8e7dda6040cccd051f583fb9013cf0c9ec3622a61f0d81aeefc8a'
assert M.sha(OUT / 'rules_written_before_data.md') == RULES_SHA, 'rules changed'
torch.set_num_threads(4); t0 = time.monotonic()
UNK = {'unknown', 'unk', 'n/a', 'na', 'n.a.', 'none', 'anonymous', 'anon', 'unspecified', 'unbekannt', 'inconnu', 'desconocido',
       '未知', '不明', '不详', '匿名', '无', '未知的'}
REF_EXTRA = {'not', 'no', 'nobody', 'cannot', "can't", 'unclear', 'sorry', '?', '??', '???', '不', '没有', '无法'}

D, _ = M.load(None); pids = D['paper_id']; N = len(pids)
B = A.Boot(nb=2000, seed=44); grp = B.meta.group_tight.reindex(pids).to_numpy(); T, C = grp == 'target', grp == 'control'
R = D['resid']; Wr = R[:, :, :, 1:] - R[:, :, :, :-1]; RL62 = R[:, :, :, -1].copy(); del R, D['resid']   # Wr [n,3,2,13,d] L50..62
rT = D['rms'][:, 0]                                                                                   # [n,2]
G = M.load_unembed(); V = G.shape[0]
cat, valid, txt, *_ = M.classify(V)
s = [t.strip().lower() for t in txt]
unk = np.array([valid[i] and (s[i] in UNK or s[i].startswith('unknown') or s[i].startswith('未知') or s[i].startswith('不明')) for i in range(V)])
ref = unk | np.array([valid[i] and s[i] in REF_EXTRA for i in range(V)])
print('UNK tokens', int(unk.sum()), [txt[i] for i in np.where(unk)[0][:40]]); print('REF tokens', int(ref.sum()))
valid_t = torch.from_numpy(valid)
LAY = M.LAY; units = {**{str(l): [LAY.index(l)] for l in LAY}, 'A': [LAY.index(l) for l in range(52, 57)], 'B': [LAY.index(l) for l in range(57, 62)], 'L62': [LAY.index(62)]}
mu = G[valid_t].mean(0); du = (G[torch.from_numpy(unk)].mean(0) - mu).numpy()
rng = np.random.default_rng(44); Z = rng.standard_normal((200, G.shape[1])).astype(np.float32)
rtop, _, _ = M.project(G, Z, None, valid_t); base_rand = float(unk[rtop].mean()); base_vocab = float(unk[valid].mean())
rows = []; CN = ['true', 'false_0', 'delete']


def est(v, m):
    e, b = B.mean(pids[m], v[m]); lo, hi = A.Boot.ci(b); return e, lo, hi, b


store = {}
for un, li in units.items():
    X = Wr[:, :, :, li].sum(3) * rT[:, None, :, None]                                                   # [n,3,2,d]
    top, _, _ = M.project(G, X.reshape(-1, X.shape[-1]).astype(np.float32), None, valid_t)
    shU = unk[top].mean(-1).reshape(N, 3, 2); shR = ref[top].mean(-1).reshape(N, 3, 2)
    push = np.einsum('ncpd,d->ncp', X, du)
    store[un] = dict(shU=shU, shR=shR, push=push)
    for ci, c in enumerate(CN):
        for pi, p in enumerate(['P0', 'PS']):
            for g, m in [('target', T), ('control', C)]:
                for nm, v in [('share_UNK', shU[:, ci, pi]), ('share_REF', shR[:, ci, pi]), ('push_UNK', push[:, ci, pi])]:
                    e, lo, hi, _ = est(v, m); rows.append(dict(unit=un, cond=c, pos=p, group=g, metric=nm, est=e, lo=lo, hi=hi))
# final-ish readout: UNK probability mass from resid L62
lg = torch.from_numpy((RL62 * rT[:, None, :, None]).reshape(-1, RL62.shape[-1]).astype(np.float32)) @ G.T
lg[:, ~valid_t] = -1e30; pm = torch.softmax(lg, -1)[:, torch.from_numpy(unk)].sum(-1).numpy().reshape(N, 3, 2)
for ci, c in enumerate(CN):
    for pi, p in enumerate(['P0', 'PS']):
        for g, m in [('target', T), ('control', C)]:
            e, lo, hi, _ = est(pm[:, ci, pi], m); rows.append(dict(unit='L62_readout', cond=c, pos=p, group=g, metric='prob_UNK', est=e, lo=lo, hi=hi))
df = pd.DataFrame(rows); df.to_csv(OUT / 'unknown_stats.csv', index=False)
# key contrasts (band A, true title)
K = {}
A_ = store['A']
for nm, v, m in [('A share_UNK P0 − random (target)', A_['shU'][:, 0, 0] - base_rand, T),
                 ('A share_UNK P0 − PS (target)', A_['shU'][:, 0, 0] - A_['shU'][:, 0, 1], T),
                 ('A push_UNK P0 (target)', A_['push'][:, 0, 0], T),
                 ('A push_UNK P0 − PS (target)', A_['push'][:, 0, 0] - A_['push'][:, 0, 1], T),
                 ('A push_UNK P0 true − false_0 (target)', A_['push'][:, 0, 0] - A_['push'][:, 1, 0], T),
                 ('A push_UNK P0 true − deleted (target)', A_['push'][:, 0, 0] - A_['push'][:, 2, 0], T),
                 ('B push_UNK P0 (target)', store['B']['push'][:, 0, 0], T),
                 ('L62 prob_UNK P0 (target)', pm[:, 0, 0], T), ('L62 prob_UNK PS (target)', pm[:, 0, 1], T)]:
    e, lo, hi, _ = est(v, m); K[nm] = (e, lo, hi)
e, b, nb = B.tc(pids, A_['push'][:, 0, 0], min_n=20); lo, hi = A.Boot.ci(b); K['A push_UNK P0 target − control (within bins)'] = (e, lo, hi)
for g, m in [('control', C)]:
    e, lo, hi, _ = est(A_['push'][:, 0, 0], m); K['A push_UNK P0 (control)'] = (e, lo, hi)
    e, lo, hi, _ = est(A_['shU'][:, 0, 0] - base_rand, m); K['A share_UNK P0 − random (control)'] = (e, lo, hi)
# readings
a_ok = K['A share_UNK P0 − random (target)'][1] > 0 and K['A share_UNK P0 − PS (target)'][1] > 0 and K['A push_UNK P0 (target)'][1] > 0
tc = K['A push_UNK P0 target − control (within bins)']; tv = K['A push_UNK P0 (target)'][0]
if not a_ok: rd = '(a) fails: the band-A "unknown" tokens at P0 are not a robust share-level effect.'
else:
    if tc[1] > 0: rb = 'recognised papers write MORE "unknown"'
    elif tc[2] < 0: rb = 'recognition reduces the "unknown" write'
    elif tc[1] > -0.5 * abs(tv) and tc[2] < 0.5 * abs(tv): rb = 'recognised papers write "unknown" just as much (bounded within ±50 % of the target value)'
    else: rb = 'target − control inconclusive (CI ∋ 0, not bounded)'
    rd = f'(a) holds: P0 writes toward "unknown" in band A. (b) {rb}.'
md = ['# "Unknown"-type writes at the initial position (EXPLORATORY; a40 residuals; rules sha caa0c3ae…)\n',
      f'UNK token set: {int(unk.sum())} tokens (e.g. {", ".join(repr(txt[i]) for i in np.where(unk)[0][:25])}); REF set {int(ref.sum())}.',
      f'Baselines: share_UNK of random directions {base_rand:.4f}, vocabulary share {base_vocab:.4f}.\n', '## Key contrasts\n']
md += [f'- {k}: {e:+.4f} [{lo:+.4f}, {hi:+.4f}]' for k, (e, lo, hi) in K.items()]
md += ['', f'**Reading (rule): {rd}**', '', '## Per unit (target, true title): share_UNK / push_UNK at P0 and PS\n', '| unit | P0 share | PS share | P0 push | PS push |', '|---|---|---|---|---|']
for un in list(units):
    f = lambda met, p: df[(df.unit == un) & (df.cond == 'true') & (df.pos == p) & (df.group == 'target') & (df.metric == met)].est.iloc[0]
    md.append(f'| {un} | {f("share_UNK", "P0"):.4f} | {f("share_UNK", "PS"):.4f} | {f("push_UNK", "P0"):+.3f} | {f("push_UNK", "PS"):+.3f} |')
md += ['', 'Limits: attention + MLP combined (residual differences); L63 not stored; token sets are text heuristics; teacher forcing, one prompt.']
(OUT / 'report.md').write_text('\n'.join(md)); print('\n'.join(md)); print('secs', round(time.monotonic() - t0))
