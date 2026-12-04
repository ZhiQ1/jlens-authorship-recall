"""Step 1 (EXPLORATORY, CPU): why do the late MLPs not write at P0?  New file 2026-12-02.
Rules: 381_stage13/summary_p0why/reading_rules_written_before_data.md (sha 5f253f39...).
Data: raw/genbattery/g1 (stored DLA per MLP layer at P0/PS/P2; neuron activations + neuron DLA L57-L61 at P0/PS).
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A
import genbattery_analyze as G

OUT = A.R13 / 'summary_p0why'; OUT.mkdir(exist_ok=True)
X = G.Ctx(); d = G.load('g1')
pids = d['paper_id']; tg = G.grp_mask(X, pids, 'target'); ct = G.grp_mask(X, pids, 'control')
L = list(range(56, 64)); NEU_L = [57, 58, 59, 60, 61]; K = 200
res = {}; md = ['# Step 1 — why do the late MLPs not write at P0? (EXPLORATORY; target papers; team bootstrap 2,000)\n']


def ci(v, m):
    e, b = X.B.mean(pids[m], v[m]); lo, hi = A.Boot.ci(b); return e, lo, hi, b


def ratio(num, den, m):
    e, b = X.B.ratio(pids[m], num[m], den[m]); lo, hi = A.Boot.ci(b); return e, lo, hi


# ---------- 1a: per-layer MLP DLA onto the gold token ----------
Tm = d['true__dla_mlp'].astype(float); Fm = d['false_0__dla_mlp'].astype(float)   # [n, 64, 3]
rows = []; sums = {}
for pi, p in enumerate(['P0', 'PS']):
    for l in L:
        raw = Tm[:, l, pi]; ts = Tm[:, l, pi] - Fm[:, l, pi]
        e1, lo1, hi1, _ = ci(raw, tg); e2, lo2, hi2, _ = ci(ts, tg); e3, lo3, hi3, _ = ci(ts, ct)
        rows.append(dict(pos=p, layer=l, raw_true=e1, raw_lo=lo1, raw_hi=hi1, TS=e2, TS_lo=lo2, TS_hi=hi2,
                         TS_control=e3, TSc_lo=lo3, TSc_hi=hi3))
    s_ts = (Tm[:, L, pi] - Fm[:, L, pi]).sum(1); s_raw = Tm[:, L, pi].sum(1)
    sums[p] = dict(TS=ci(s_ts, tg)[:3], raw=ci(s_raw, tg)[:3], TS_control=ci(s_ts, ct)[:3])
A1 = pd.DataFrame(rows); A1.to_csv(OUT / 'step1a_mlp_dla.csv', index=False)
p0 = A1[A1.pos == 'P0']
neg_sig = p0[(p0.TS_hi < 0)]
pos_sum = p0.TS.clip(lower=0).sum(); neg_sum = -p0.TS.clip(upper=0).sum()
r_p0ps = ratio((Tm[:, L, 0] - Fm[:, L, 0]).sum(1), (Tm[:, L, 1] - Fm[:, L, 1]).sum(1), tg)
if len(neg_sig) and neg_sum >= 0.25 * pos_sum: v1a = 'suppressed at P0'
elif not len(neg_sig) and abs(sums['P0']['TS'][0]) < sums['PS']['TS'][0] / 3: v1a = 'silent at P0'
else: v1a = f'weak but positive at P0 (P0/PS = {r_p0ps[0]:.2f})'
res['1a'] = dict(verdict=v1a, neg_sig_layers=neg_sig.layer.tolist(), pos_sum=pos_sum, neg_sum=neg_sum,
                 ratio_P0_PS=r_p0ps, sums=sums,
                 raw_negative_layers_P0=p0[p0.raw_hi < 0].layer.tolist(), raw_negative_layers_PS=A1[(A1.pos == 'PS') & (A1.raw_hi < 0)].layer.tolist())
md += ['## 1a MLP output projected on the gold-token direction (DLA, logit units), L56–L63\n',
       G.md_table(A1.set_index(['pos', 'layer']).drop(columns=['TSc_lo', 'TSc_hi'])), '',
       f"Σ L56–63 TS: P0 {sums['P0']['TS'][0]:+.3f} [{sums['P0']['TS'][1]:+.3f}, {sums['P0']['TS'][2]:+.3f}], "
       f"PS {sums['PS']['TS'][0]:+.3f} [{sums['PS']['TS'][1]:+.3f}, {sums['PS']['TS'][2]:+.3f}]; ratio P0/PS {r_p0ps[0]:.2f} [{r_p0ps[1]:.2f}, {r_p0ps[2]:.2f}]",
       f"Σ L56–63 raw (true title): P0 {sums['P0']['raw'][0]:+.3f}, PS {sums['PS']['raw'][0]:+.3f}",
       f"P0 layers with TS < 0 (CI excl. 0): {neg_sig.layer.tolist()}; P0 negative/positive TS mass {neg_sum:.3f}/{pos_sum:.3f}",
       f"Raw DLA < 0 (CI excl. 0): P0 {res['1a']['raw_negative_layers_P0']}, PS {res['1a']['raw_negative_layers_PS']}",
       f"**Reading (rule): {v1a}**\n"]

# ---------- 1b: neurons L57–L61 ----------
At = d['true__neu_act'].astype(np.float32); Af = d['false_0__neu_act'].astype(np.float32)   # [n, 5, 2, I]
Dt = d['true__neu_dla'].astype(np.float32); Df = d['false_0__neu_dla'].astype(np.float32)
n = len(pids); rng = np.random.default_rng(1202)
perm = np.arange(n)
for g in (tg, ct):                                    # random partner within the same group
    idx = np.where(g)[0]; sh = idx.copy()
    while True:
        rng.shuffle(sh)
        if (sh != idx).all(): break
    perm[idx] = sh


def topk(x, k=K): return np.argpartition(-x, k, axis=-1)[..., :k]


def jacc(a, b):
    return np.array([len(np.intersect1d(a[i], b[i], assume_unique=True)) / len(np.union1d(a[i], b[i])) for i in range(len(a))])


rows = []
for li, l in enumerate(NEU_L):
    n0 = np.linalg.norm(At[:, li, 0], axis=-1); nS = np.linalg.norm(At[:, li, 1], axis=-1)
    rN = ratio(n0, nS, tg)
    t0 = topk(np.abs(At[:, li, 0])); tS = topk(np.abs(At[:, li, 1]))
    j_same = jacc(t0, tS); j_rand = jacc(t0, tS[perm])
    d0 = topk(np.abs(At[:, li, 0] - Af[:, li, 0])); dS = topk(np.abs(At[:, li, 1] - Af[:, li, 1]))
    jd_same = jacc(d0, dS); jd_rand = jacc(d0, dS[perm])
    wS = topk(Dt[:, li, 1] - Df[:, li, 1])           # PS writers: top positive TS-DLA at PS
    a0 = np.take_along_axis(np.abs(At[:, li, 0]), wS, -1).mean(-1); aS = np.take_along_axis(np.abs(At[:, li, 1]), wS, -1).mean(-1)
    w_ts0 = np.take_along_axis(Dt[:, li, 0] - Df[:, li, 0], wS, -1).sum(-1); w_tsS = np.take_along_axis(Dt[:, li, 1] - Df[:, li, 1], wS, -1).sum(-1)
    w0 = topk(Dt[:, li, 0] - Df[:, li, 0]); jw_same = jacc(w0, wS); jw_rand = jacc(w0, wS[perm])
    row = dict(layer=l)
    row.update(norm_ratio_P0_PS=rN[0], nr_lo=rN[1], nr_hi=rN[2])
    for nm, v in [('jac_act_same', j_same), ('jac_act_rand', j_rand), ('jac_dact_same', jd_same), ('jac_dact_rand', jd_rand),
                  ('jac_writer_same', jw_same), ('jac_writer_rand', jw_rand)]:
        row[nm] = ci(v, tg)[0]
    e, lo, hi, _ = ci(j_same - j_rand, tg); row.update(jac_act_diff=e, jad_lo=lo, jad_hi=hi)
    rA = ratio(a0, aS, tg); row.update(writers_act_ratio_P0_PS=rA[0], war_lo=rA[1], war_hi=rA[2])
    e0 = ci(w_ts0, tg); eS = ci(w_tsS, tg)
    row.update(writers_TSDLA_at_P0=e0[0], wP0_lo=e0[1], wP0_hi=e0[2], writers_TSDLA_at_PS=eS[0])
    rows.append(row)
B1 = pd.DataFrame(rows); B1.to_csv(OUT / 'step1b_neurons.csv', index=False)
# pooled over L57-61
n0 = sum(np.linalg.norm(At[:, li, 0], axis=-1) for li in range(5)); nS = sum(np.linalg.norm(At[:, li, 1], axis=-1) for li in range(5))
rNp = ratio(n0, nS, tg)
wa0 = np.zeros(n); waS = np.zeros(n); wt0 = np.zeros(n); wtS = np.zeros(n)
for li in range(5):
    wS = topk(Dt[:, li, 1] - Df[:, li, 1])
    wa0 += np.take_along_axis(np.abs(At[:, li, 0]), wS, -1).mean(-1); waS += np.take_along_axis(np.abs(At[:, li, 1]), wS, -1).mean(-1)
    wt0 += np.take_along_axis(Dt[:, li, 0] - Df[:, li, 0], wS, -1).sum(-1); wtS += np.take_along_axis(Dt[:, li, 1] - Df[:, li, 1], wS, -1).sum(-1)
rWA = ratio(wa0, waS, tg); eW0 = ci(wt0, tg)[:3]; eWS = ci(wtS, tg)[:3]
less_act = rNp[0] < 0.67 and rNp[2] < 1
v_norm = 'less activated at P0' if less_act else 'comparably activated'
if rWA[0] >= 0.67: v_w = 'PS writers active at P0, but their output does not point at the initial' if abs(eW0[0]) < 0.25 * eWS[0] else 'PS writers active at P0 and also push the initial'
else: v_w = 'the PS writers are not switched on at P0'
res['1b'] = dict(norm_ratio_pooled=rNp, norm_verdict=v_norm, writers_act_ratio=rWA, writers_TSDLA_P0=eW0, writers_TSDLA_PS=eWS, writers_verdict=v_w)
md += ['## 1b Neurons L57–L61 (stored at P0 and PS)\n', G.md_table(B1.set_index('layer')), '',
       f'Pooled ‖a‖ ratio P0/PS {rNp[0]:.2f} [{rNp[1]:.2f}, {rNp[2]:.2f}] → **{v_norm}**',
       f'PS writers (top-200 by TS-DLA at PS, per layer): |a| at P0 / PS {rWA[0]:.2f} [{rWA[1]:.2f}, {rWA[2]:.2f}]; '
       f'their TS-DLA at P0 {eW0[0]:+.3f} [{eW0[1]:+.3f}, {eW0[2]:+.3f}] vs at PS {eWS[0]:+.3f} [{eWS[1]:+.3f}, {eWS[2]:+.3f}] → **{v_w}**',
       'Jaccard columns: same paper P0 vs PS against random-partner baseline (act = |a|; dact = |a_true − a_false0|; writer = top TS-DLA).',
       '', 'Limits: neurons only L57–L61; the gold token differs between positions (initial vs surname).']
(OUT / 'step1_report.md').write_text('\n'.join(md))
json.dump(res, open(OUT / 'step1_results.json', 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
print('\n'.join(md))
