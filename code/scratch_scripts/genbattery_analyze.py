"""Stage 13 generation battery G1-G6 - CPU analysis (EXPLORATORY; new file 2026-12-02).
Reads raw/genbattery/<exp>/shard_*.npz, applies the reading rules of
381_stage13/summary_genbattery/decision_rules_written_before_data.md, writes summary_genbattery/{*.csv, results.json, tables.md}.
Team bootstrap (a18b_common.Boot, 2,000 draws); within-bin target - control with min 20 papers per group and bin.
  python genbattery_analyze.py [--exps g1,g2,g3,g4,g5,g6] [--root DIR] [--out DIR]
"""
import argparse, collections, json, os, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A

ROOT = Path(os.environ.get('GB_ROOT', A.R13 / 'raw/genbattery')); OUT = A.R13 / 'summary_genbattery'
POS = ['P0', 'PS', 'P2']; NL = 64; ATT_L = list(range(40, 64)); ABL_L = list(range(56, 64))
CATS = ['pos0', 'title', 'question', 'colon', 'name_prev', 'self']
RES = {}; MD = []


def nlr(r): return -np.log10(np.asarray(r, float))


def load(exp):
    fs = sorted((ROOT / exp).glob('shard_*.npz'))
    if not fs: return None
    parts = [dict(np.load(f, allow_pickle=False)) for f in fs]
    keys = [k for k in parts[0] if k not in ('meta', 'copies', 'abl_sum', 'abl_cnt')]
    d = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    if 'copies' in parts[0]: d['copies'] = parts[0]['copies']
    d['_n_shards'] = len(fs); d['_meta'] = [json.loads(str(p['meta'])) for p in parts]
    return d


def md_table(df, fmt='{:.3f}'):
    df = df.reset_index(); cols = [str(c) for c in df.columns]
    out = ['| ' + ' | '.join(cols) + ' |', '|' + '---|' * len(cols)]
    for _, r in df.iterrows():
        out.append('| ' + ' | '.join(fmt.format(v) if isinstance(v, (float, np.floating)) else str(v) for v in r.values) + ' |')
    return '\n'.join(out)


def F(e, b, dd=3):
    lo, hi = A.Boot.ci(b); return f'{e:+.{dd}f} [{lo:+.{dd}f}, {hi:+.{dd}f}]'


class Ctx:
    def __init__(self):
        import pandas as pd
        self.B = A.Boot(nb=2000, seed=18)
        s = A.sample(); self.grp = dict(zip(s.paper_id, s.group))


def grp_mask(X, pids, g): return np.array([X.grp.get(p) == g for p in pids])


def mean_ci(X, pids, v):
    e, b = X.B.mean(pids, v); lo, hi = A.Boot.ci(b); return dict(est=e, lo=lo, hi=hi), b


def tc(X, pids, v):
    e, b, nb = X.B.tc(pids, v, min_n=20); lo, hi = A.Boot.ci(b); return dict(est=e, lo=lo, hi=hi, nbins=nb), b


# ------------------------------------------------------------------ G1
def g1(X):
    import pandas as pd
    d = load('g1')
    if d is None: return
    pids = d['paper_id']; tg = grp_mask(X, pids, 'target'); ctl = grp_mask(X, pids, 'control')
    rows = []; lstar = {}
    for r in ('logit', 'jlens'):
        mT, mF, mD = nlr(d[f'true__rank_{r}']), nlr(d[f'false_0__rank_{r}']), nlr(d[f'delete__rank_{r}'])
        lT, lF, lD = d[f'true__lp_{r}'], d[f'false_0__lp_{r}'], d[f'delete__lp_{r}']
        for pi, p in enumerate(POS):
            sig = []
            for l in range(NL):
                ts = mT[:, l, pi] - mF[:, l, pi]; td = mT[:, l, pi] - mD[:, l, pi]
                a, b = mean_ci(X, pids[tg], ts[tg]); c_, _ = mean_ci(X, pids[tg], td[tg]); t_, _ = tc(X, pids, ts)
                lt, _ = mean_ci(X, pids[tg], (lT[:, l, pi] - lF[:, l, pi])[tg])
                rows.append(dict(readout=r, pos=p, layer=l, m_true=np.nanmean(mT[tg, l, pi]), m_false=np.nanmean(mF[tg, l, pi]), m_delete=np.nanmean(mD[tg, l, pi]),
                                 TS_false=a['est'], TS_false_lo=a['lo'], TS_false_hi=a['hi'], TS_del=c_['est'], TS_del_lo=c_['lo'], TS_del_hi=c_['hi'],
                                 TC_TS_false=t_['est'], TC_lo=t_['lo'], TC_hi=t_['hi'], lpTS_false=lt['est'], lpTS_lo=lt['lo'], lpTS_hi=lt['hi'],
                                 rank1_true=np.nanmean(d[f'true__rank_{r}'][tg, l, pi] == 1), rank1_false=np.nanmean(d[f'false_0__rank_{r}'][tg, l, pi] == 1)))
                sig.append(a['lo'] > 0)
            ls = None
            for l in range(NL):
                later = sig[l:]
                if sig[l] and np.mean(later) >= 0.9: ls = l; break
            lstar[f'{r}_{p}'] = ls
    # final readout
    for pi, p in enumerate(POS):
        mT, mF, mD = nlr(d['true__rank_final'][:, pi]), nlr(d['false_0__rank_final'][:, pi]), nlr(d['delete__rank_final'][:, pi])
        a, _ = mean_ci(X, pids[tg], (mT - mF)[tg]); c_, _ = mean_ci(X, pids[tg], (mT - mD)[tg]); t_, _ = tc(X, pids, mT - mF)
        lt, _ = mean_ci(X, pids[tg], (d['true__lp_final'][:, pi] - d['false_0__lp_final'][:, pi])[tg])
        rows.append(dict(readout='final', pos=p, layer=63, m_true=np.nanmean(mT[tg]), m_false=np.nanmean(mF[tg]), m_delete=np.nanmean(mD[tg]),
                         TS_false=a['est'], TS_false_lo=a['lo'], TS_false_hi=a['hi'], TS_del=c_['est'], TS_del_lo=c_['lo'], TS_del_hi=c_['hi'],
                         TC_TS_false=t_['est'], TC_lo=t_['lo'], TC_hi=t_['hi'], lpTS_false=lt['est'], lpTS_lo=lt['lo'], lpTS_hi=lt['hi'],
                         rank1_true=np.nanmean(d['true__rank_final'][tg, pi] == 1), rank1_false=np.nanmean(d['false_0__rank_final'][tg, pi] == 1)))
    df = pd.DataFrame(rows); df.to_csv(OUT / 'g1_trajectory.csv', index=False)
    fin = df[df.readout == 'final'].set_index('pos')
    ratio = fin.at['P0', 'TS_false'] / fin.at['PS', 'TS_false'] if fin.at['PS', 'TS_false'] else np.nan
    reading = []
    for r in ('logit', 'jlens'):
        l0, ls_ = lstar[f'{r}_P0'], lstar[f'{r}_PS']
        if ls_ is not None and (l0 is None or ratio < 1 / 3): reading.append(f'{r}: signal reaches PS (l*={ls_}) but not P0 in usable size (l*(P0)={l0}, L63 ratio {ratio:.2f})')
        elif l0 is not None and ratio >= 1 / 3: reading.append(f'{r}: signal reaches P0 too (l*(P0)={l0}); first-token failure is not routing')
        else: reading.append(f'{r}: rule not decisive (l*(PS)={ls_}, l*(P0)={l0}, ratio {ratio:.2f})')
        if ls_ is not None: reading.append(f'{r}: l*(PS)={ls_} -> ' + ('consistent with arrival L40-L52' if ls_ <= 52 else ('only at the late layers' if ls_ >= 56 else 'between arrival and late layers')))
    RES['g1'] = dict(lstar=lstar, final_ratio_P0_over_PS=ratio, reading=reading, n=int(tg.sum()), n_control=int(ctl.sum()),
                     checks=[m['check'] for m in d['_meta']][:3])
    MD.append('## G1 trajectory (target, TS = true − false_0, m = log10(1/rank))\n')
    MD.append('| readout | pos | layer | m_true | TS_false [CI] | TS_del [CI] | T−C of TS_false [CI] | rank-1 true/false |')
    MD.append('|---|---|---|---|---|---|---|---|')
    for _, x in df[(df.layer.isin([0, 16, 24, 32, 40, 44, 48, 50, 52, 54, 56, 58, 60, 62, 63]))].iterrows():
        MD.append(f"| {x.readout} | {x.pos} | {x.layer} | {x.m_true:.3f} | {x.TS_false:+.3f} [{x.TS_false_lo:+.3f}, {x.TS_false_hi:+.3f}] | {x.TS_del:+.3f} [{x.TS_del_lo:+.3f}, {x.TS_del_hi:+.3f}] | {x.TC_TS_false:+.3f} [{x.TC_lo:+.3f}, {x.TC_hi:+.3f}] | {x.rank1_true:.3f}/{x.rank1_false:.3f} |")
    MD.append(f'\nl* = {lstar}; reading: ' + ' | '.join(reading) + '\n')


# ------------------------------------------------------------------ G2
def g2(X):
    import pandas as pd
    d = load('g2')
    if d is None: return
    pids = d['paper_id']; cop = list(d['copies']); rows = []
    mT, mF, mP = nlr(d['rank_T']), nlr(d['rank_F']), nlr(d['rank_patch'])
    for g in ('target', 'control'):
        gm = grp_mask(X, pids, g)
        for ci, c in enumerate(cop):
            v, l = c.split('@')
            for pi, p in enumerate(POS):
                num = (mP[:, ci, pi] - mF[:, pi])[gm]; den = (mT[:, pi] - mF[:, pi])[gm]
                e, b = X.B.ratio(pids[gm], num, den); lo, hi = A.Boot.ci(b)
                ga, _ = mean_ci(X, pids[gm], num); gap, _ = mean_ci(X, pids[gm], den)
                rows.append(dict(group=g, variant=v, layer=int(l), pos=p, R=e, R_lo=lo, R_hi=hi, gain=ga['est'], gain_lo=ga['lo'], gain_hi=ga['hi'], gap=gap['est'], gap_lo=gap['lo'], gap_hi=gap['hi']))
    df = pd.DataFrame(rows); df.to_csv(OUT / 'g2_putback.csv', index=False)
    t = df[df.group == 'target'].set_index(['variant', 'layer', 'pos'])
    gapP0, gapPS = t.loc[('tail', 52, 'P0'), 'gap'], t.loc[('tail', 52, 'PS'), 'gap']
    rd = []
    first80 = next((l for l in sorted(set(df.layer)) if t.loc[('tail', l, 'PS'), 'R'] >= 0.8), None)
    if first80 is not None and first80 <= 52 and gapP0 < gapPS / 3: rd.append(f'delivered to the name region and used at PS (R_PS(tail) >= 0.8 from L{first80}); P0 gap {gapP0:.3f} < 1/3 of PS gap {gapPS:.3f}')
    else: rd.append(f'first layer R_PS(tail) >= 0.8: {first80}; P0 gap {gapP0:.3f} vs PS gap {gapPS:.3f}')
    late_names = [l for l in (52, 56, 60) if t.loc[('names', l, 'PS'), 'R'] >= 0.5]
    late_prompt = [l for l in (52, 56, 60) if t.loc[('prompt', l, 'PS'), 'R'] >= 0.5]
    if late_names: rd.append(f'late layers: PS gets the paper information from the name positions\' own states (names R >= 0.5 at L{late_names})')
    if late_prompt: rd.append(f'still re-read from the prompt tail late (prompt R >= 0.5 at L{late_prompt})')
    if abs(t.loc[('tail', 52, 'P0'), 'R'] - t.loc[('tail', 52, 'PS'), 'R']) < 0.15 and gapP0 < gapPS / 3:
        rd.append('P0 receives the same state (R similar at L52) but its gap is small: it does not convert it into a different first token')
    RES['g2'] = dict(reading=rd, checks=[m['check'] for m in d['_meta']][:3], n=int(grp_mask(X, pids, 'target').sum()))
    MD.append('## G2 per-position put-back (target; R = Σ gain / Σ gap; gain/gap in m)\n')
    MD.append('| variant | layer | R_P0 [CI] | R_PS [CI] | R_P2 [CI] | gain P0 / PS |'); MD.append('|---|---|---|---|---|---|')
    for v in ('tail', 'prompt', 'names'):
        for l in sorted(set(df.layer)):
            x = [t.loc[(v, l, p)] for p in POS]
            MD.append(f'| {v} | {l} | ' + ' | '.join(f'{y.R:.3f} [{y.R_lo:.3f}, {y.R_hi:.3f}]' for y in x) + f' | {x[0].gain:+.3f} / {x[1].gain:+.3f} |')
    MD.append(f'\ngap (true − false_0, m) P0 {gapP0:.3f}, PS {gapPS:.3f}, P2 {t.loc[("tail", 52, "P2"), "gap"]:.3f}. Reading: ' + ' | '.join(rd) + '\n')


# ------------------------------------------------------------------ G3
def g3(X):
    import pandas as pd
    d = load('g1')
    if d is not None:
        pids = d['paper_id']; tg = grp_mask(X, pids, 'target'); rows = []
        for c in ('true', 'false_0', 'delete'):
            M = d[f'{c}__mass']                                    # [n, 24, H, 3, 6]
            mh = np.nanmean(M, 2); mx = np.nanmax(M, 2)
            for li, l in enumerate(ATT_L):
                for pi, p in enumerate(POS):
                    for ki, k in enumerate(CATS):
                        rows.append(dict(cond=c, layer=l, pos=p, cat=k, mean_heads=np.nanmean(mh[tg, li, pi, ki]), max_head=np.nanmean(mx[tg, li, pi, ki])))
        df = pd.DataFrame(rows); df.to_csv(OUT / 'g3a_attention_mass.csv', index=False)
        M = d['true__mass']; win = slice(ATT_L.index(44), ATT_L.index(55) + 1)
        tP0 = np.nanmean(M[:, win, :, 0, 1], (1, 2)); tPS = np.nanmean(M[:, win, :, 1, 1], (1, 2)); tP2 = np.nanmean(M[:, win, :, 2, 1], (1, 2))
        df_, bd = X.B.mean(pids[tg], (tPS - tP0)[tg]); rt, br = X.B.ratio(pids[tg], tPS[tg], tP0[tg])
        lo, hi = A.Boot.ci(bd); rlo, rhi = A.Boot.ci(br)
        # top heads by title mass at PS (window)
        hm = np.nanmean(M[tg][:, win][:, :, :, 1, 1], 0)             # [12, H]
        top = np.dstack(np.unravel_index(np.argsort(-hm.ravel())[:8], hm.shape))[0]
        tops = [dict(layer=44 + int(a), head=int(b), mass_PS=float(hm[a, b]), mass_P0=float(np.nanmean(M[tg][:, ATT_L.index(44) + int(a), b, 0, 1]))) for a, b in top]
        rd = 'PS reads the title directly more than P0' if (lo > 0 and rt >= 2) else ('no difference in direct title reading' if rt < 1.25 else 'PS reads the title somewhat more (ratio between 1.25 and 2 or CI includes 0)')
        RES['g3a'] = dict(title_mass_L44_55=dict(P0=float(np.nanmean(tP0[tg])), PS=float(np.nanmean(tPS[tg])), P2=float(np.nanmean(tP2[tg])),
                                                 diff=df_, diff_ci=[lo, hi], ratio=rt, ratio_ci=[rlo, rhi]), top_heads_PS=tops, reading=rd)
        MD.append('## G3a attention mass (true title, target, mean over heads, L44–L55)\n')
        sub = df[(df.cond == 'true') & df.layer.isin(range(44, 56))].groupby(['pos', 'cat']).mean_heads.mean().unstack()
        MD.append(md_table(sub))
        MD.append(f'\ntitle mass PS − P0 {F(df_, bd, 4)}; ratio PS/P0 {rt:.2f} [{rlo:.2f}, {rhi:.2f}]. Top PS title heads: ' + ', '.join(f"L{t['layer']}H{t['head']} {t['mass_PS']:.2f} (P0 {t['mass_P0']:.2f})" for t in tops[:5]) + f'. Reading: {rd}\n')
    d = load('g3b')
    if d is None: return
    pids = d['paper_id']; cop = list(d['copies']); rows = []
    for g in ('target', 'control'):
        gm = grp_mask(X, pids, g)
        for met in ('m', 'lp'):
            T_ = nlr(d['true__rank']) if met == 'm' else d['true__lp']; Fv = nlr(d['false_0__rank']) if met == 'm' else d['false_0__lp']
            for ci, c in enumerate(cop[1:], start=1):
                for pi, p in enumerate(POS):
                    base = (T_[:, 0, pi] - Fv[:, 0, pi])[gm]; blk = (T_[:, ci, pi] - Fv[:, ci, pi])[gm]
                    e, b = X.B.ratio(pids[gm], base - blk, base); lo, hi = A.Boot.ci(b)
                    ab, abb = X.B.mean(pids[gm], base - blk); alo, ahi = A.Boot.ci(abb)
                    tl, tlb = X.B.mean(pids[gm], (T_[:, 0, pi] - T_[:, ci, pi])[gm]); tlo, thi = A.Boot.ci(tlb)
                    rows.append(dict(group=g, metric=met, copy=c, pos=p, loss_frac=e, lo=lo, hi=hi, abs_loss=ab, abs_lo=alo, abs_hi=ahi,
                                     true_run_loss=tl, true_lo=tlo, true_hi=thi, TS_base=float(np.nanmean(base))))
    df = pd.DataFrame(rows); df.to_csv(OUT / 'g3b_edge_block.csv', index=False)
    t = df[(df.group == 'target') & (df.metric == 'm')].set_index(['copy', 'pos'])
    x = t.loc[('PS<-title@40', 'PS')]; y = t.loc[('PS<-prevnames@40', 'PS')]
    rd = []
    if x.loss_frac >= 0.3 and x.lo > 0: rd.append('PS reads the title directly late')
    elif x.loss_frac < 0.1: rd.append('PS gets the title information through earlier positions, not by direct reading')
    else: rd.append('PS direct title reading: partial (10–30%)')
    if y.loss_frac >= 0.5: rd.append('the paper information reaches PS mainly via the given-name tokens (caveat: block also removes the given-name identity)')
    RES['g3b'] = dict(reading=rd, PS_title40=x.to_dict(), PS_prev40=y.to_dict(), checks=[m['check'] for m in d['_meta']][:3])
    MD.append('## G3b edge blocking (target, loss fraction of TS = true − false_0 in m at the read position)\n')
    MD.append('| block | read P0 | read PS | read P2 | TS loss in true run only (PS) |'); MD.append('|---|---|---|---|---|')
    for c in cop[1:]:
        MD.append(f'| {c} | ' + ' | '.join(f'{t.loc[(c, p)].loss_frac:.3f} [{t.loc[(c, p)].lo:.3f}, {t.loc[(c, p)].hi:.3f}]' for p in POS) + f' | {t.loc[(c, "PS")].true_run_loss:+.3f} |')
    MD.append(f'\nTS base (m): P0 {t.loc[(cop[1], "P0")].TS_base:.3f}, PS {t.loc[(cop[1], "PS")].TS_base:.3f}, P2 {t.loc[(cop[1], "P2")].TS_base:.3f}. Reading: ' + ' | '.join(rd) + '\n')


# ------------------------------------------------------------------ G4
def g4(X):
    import pandas as pd
    d = load('g1')
    if d is not None:
        pids = d['paper_id']; tg = grp_mask(X, pids, 'target'); rows = []
        for pi, p in enumerate(POS):
            comps = []
            for kind in ('attn', 'mlp'):
                ts = d[f'true__dla_{kind}'][:, :, pi] - d[f'false_0__dla_{kind}'][:, :, pi]
                for l in range(50, 64): comps.append((f'{kind}{l}', ts[:, l]))
            tot = np.sum([c[1] for c in comps], 0)
            te, tb = X.B.mean(pids[tg], tot[tg])
            for name, v in comps:
                e, b = X.B.mean(pids[tg], v[tg]); lo, hi = A.Boot.ci(b); sh, sb = X.B.ratio(pids[tg], v[tg], tot[tg])
                rows.append(dict(pos=p, comp=name, ts_dla=e, lo=lo, hi=hi, share=sh, true_dla=float(np.nanmean(d[f'true__dla_{name[:-2] if name[-2:].isdigit() else name}'][tg, int(name[-2:]), pi])) if False else np.nan))
            rows.append(dict(pos=p, comp='SUM_L50_63', ts_dla=te, lo=A.Boot.ci(tb)[0], hi=A.Boot.ci(tb)[1], share=1.0))
            for nm, ls in (('MLP57_61', range(57, 62)), ('MLP50_63', range(50, 64)), ('ATTN50_63', range(50, 64)), ('ALL_L0_49', range(0, 50))):
                kinds = ('mlp',) if nm.startswith('MLP') else (('attn',) if nm.startswith('ATTN') else ('attn', 'mlp'))
                v = sum(d[f'true__dla_{k}'][:, l, pi] - d[f'false_0__dla_{k}'][:, l, pi] for k in kinds for l in ls)
                e, b = X.B.mean(pids[tg], v[tg]); sh, sb = X.B.ratio(pids[tg], v[tg], tot[tg])
                rows.append(dict(pos=p, comp=nm, ts_dla=e, lo=A.Boot.ci(b)[0], hi=A.Boot.ci(b)[1], share=sh))
        df = pd.DataFrame(rows); df.to_csv(OUT / 'g4a_dla.csv', index=False)
        t = df.set_index(['pos', 'comp'])
        tot_ps = t.loc[('PS', 'SUM_L50_63'), 'ts_dla']
        writers = [c for c in df[df.pos == 'PS'].comp if c[:4] in ('attn', 'mlp5', 'mlp6') and (c.startswith('attn') or c.startswith('mlp'))
                   and t.loc[('PS', c), 'lo'] > 0 and t.loc[('PS', c), 'ts_dla'] >= 0.05 * tot_ps]
        silent = [c for c in writers if t.loc[('P0', c), 'ts_dla'] < t.loc[('PS', c), 'ts_dla'] / 3]
        m_ps, m_p0 = t.loc[('PS', 'MLP57_61')], t.loc[('P0', 'MLP57_61')]
        rd = [f'writers at PS: {writers}; silent at P0: {silent}']
        if m_ps.share >= 0.5 and m_p0.ts_dla < m_ps.ts_dla / 3: rd.append('late MLPs write the paper-specific part at the surname position only')
        elif m_p0.ts_dla >= m_ps.ts_dla / 3: rd.append('late MLPs write at P0 too; first token fails by competition / cancellation')
        else: rd.append(f'L57-61 MLP share at PS {m_ps.share:.2f} (< 0.5): rule for "late MLPs write" not met')
        # per-head DLA (TS) top heads at PS
        H = d['true__dla_head'] - d['false_0__dla_head']          # [n, 24, 3, H]
        hm = np.nanmean(H[tg], 0)
        top = []
        for pi, p in enumerate(POS[:2]):
            idx = np.argsort(-hm[:, pi, :].ravel())[:6]
            for q in idx:
                a, b = np.unravel_index(q, hm[:, pi, :].shape); top.append(dict(pos=p, layer=ATT_L[a], head=int(b), ts_dla=float(hm[a, pi, b]), other=float(hm[a, 1 - pi, b])))
        RES['g4a'] = dict(reading=rd, MLP57_61=dict(PS=m_ps.to_dict(), P0=m_p0.to_dict()), top_heads=top,
                          dla_check=[m['check'].get('dla_sum_within_tol_share') for m in d['_meta']])
        MD.append('## G4a direct logit attribution (target, TS = true − false_0, logit units)\n')
        MD.append('| component | P0 TS-DLA [CI] | PS TS-DLA [CI] | PS share | P2 TS-DLA |'); MD.append('|---|---|---|---|---|')
        for c in [c for c in df[df.pos == 'PS'].comp]:
            MD.append(f"| {c} | {t.loc[('P0', c), 'ts_dla']:+.3f} [{t.loc[('P0', c), 'lo']:+.3f}, {t.loc[('P0', c), 'hi']:+.3f}] | {t.loc[('PS', c), 'ts_dla']:+.3f} [{t.loc[('PS', c), 'lo']:+.3f}, {t.loc[('PS', c), 'hi']:+.3f}] | {t.loc[('PS', c), 'share']:.3f} | {t.loc[('P2', c), 'ts_dla']:+.3f} |")
        MD.append('\nTop TS heads: ' + ', '.join(f"{x['pos']} L{x['layer']}H{x['head']} {x['ts_dla']:+.3f} (other pos {x['other']:+.3f})" for x in top) + '\n\nReading: ' + ' | '.join(rd) + '\n')
    d = load('g4b')
    if d is None: return
    pids = d['paper_id']; cop = list(d['copies']); tg = grp_mask(X, pids, 'target'); rows = []
    for met in ('m', 'lp'):
        T_ = nlr(d['true__rank']) if met == 'm' else d['true__lp']; Fv = nlr(d['false_0__rank']) if met == 'm' else d['false_0__lp']
        for ci, c in enumerate(cop[1:], start=1):
            q = c.split('@')[1]; pi = POS.index(q)
            base = (T_[:, 0, pi] - Fv[:, 0, pi])[tg]; ab = (T_[:, ci, pi] - Fv[:, ci, pi])[tg]
            e, b = X.B.mean(pids[tg], base - ab); lo, hi = A.Boot.ci(b)
            r_, rb = X.B.ratio(pids[tg], base - ab, base)
            tl, tlb = X.B.mean(pids[tg], (T_[:, 0, pi] - T_[:, ci, pi])[tg])
            rows.append(dict(metric=met, comp=c.split('@')[0], pos=q, dTS=e, lo=lo, hi=hi, frac_of_TS=r_, frac_lo=A.Boot.ci(rb)[0], frac_hi=A.Boot.ci(rb)[1],
                             true_run_loss=tl, true_lo=A.Boot.ci(tlb)[0], true_hi=A.Boot.ci(tlb)[1], TS_base=float(np.nanmean(base))))
    df = pd.DataFrame(rows); df.to_csv(OUT / 'g4b_mean_ablation.csv', index=False)
    t = df[df.metric == 'm'].set_index(['comp', 'pos'])
    tsPS = t.iloc[0].TS_base if False else float(df[(df.metric == 'm') & (df.pos == 'PS')].TS_base.iloc[0])
    writers = [c for c in sorted(set(df.comp)) if t.loc[(c, 'PS'), 'lo'] > 0 and t.loc[(c, 'PS'), 'dTS'] >= 0.05 * tsPS]
    silent = [c for c in writers if t.loc[(c, 'P0'), 'dTS'] < t.loc[(c, 'PS'), 'dTS'] / 3]
    RES['g4b'] = dict(writers_PS=writers, silent_P0=silent, TS_base_PS=tsPS, checks=[m['check'] for m in d['_meta']][:2])
    MD.append('## G4b single-position mean ablation (target; ΔTS = TS_base − TS_ablated in m; true-run loss in m)\n')
    MD.append('| comp | ΔTS at P0 [CI] | ΔTS at PS [CI] | frac of TS at PS | true-run loss P0 / PS |'); MD.append('|---|---|---|---|---|')
    for c in sorted(set(df.comp), key=lambda s: (s[:3], int(s[-2:]))):
        a, b = t.loc[(c, 'P0')], t.loc[(c, 'PS')]
        MD.append(f'| {c} | {a.dTS:+.4f} [{a.lo:+.4f}, {a.hi:+.4f}] | {b.dTS:+.4f} [{b.lo:+.4f}, {b.hi:+.4f}] | {b.frac_of_TS:.3f} | {a.true_run_loss:+.4f} / {b.true_run_loss:+.4f} |')
    MD.append(f'\nTS base PS (m) {tsPS:.3f}, P0 {float(df[(df.metric == "m") & (df.pos == "P0")].TS_base.iloc[0]):.3f}. Writers at PS (CI-lo > 0, >= 5% of TS): {writers}; silent at P0: {silent}\n')


# ------------------------------------------------------------------ G5
def g5(X):
    import pandas as pd
    fs = sorted((ROOT / 'g5').glob('shard_*.npz'))
    if not fs: return
    G = A.load_mod(A.H / '14_groups/prereg16_a16.py', 'a16_gba')
    df = pd.concat([pd.DataFrame({k: v for k, v in np.load(f).items() if k != 'meta'}) for f in fs], ignore_index=True)
    P = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'authors']).set_index('paper_id')
    nt = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'token_id'])
    first = nt[nt.token_index == 0].set_index(['paper_id', 'author_index']).token_id.to_dict()
    pairs = set(); surs = set()
    for pid, au in P.authors.items():
        for i, a in enumerate(G.authors_of(au)):
            w = G.words(a)
            if not w: continue
            surs.add(w[-1])
            if (pid, i) in first: pairs.add((int(first[(pid, i)]), w[-1]))
    cfirst = set(nt[nt.token_index == 0].token_id.astype(int))
    cat = []; wsur = []
    for r in df.itertuples():
        items = G.split_items(G.list_text(r.text), 'F0'); w = G.words(items[0]) if items else []
        tw = G.words(G.authors_of(P.at[r.paper_id, 'authors'])[0])
        s = w[-1] if w else ''
        if not w: c = 'no_item'
        elif tw and s == tw[-1]: c = 'true_surname'
        elif (int(r.forced), s) in pairs: c = 'cohort_author_consistent'
        elif s in surs: c = 'cohort_surname_other'
        else: c = 'not_in_data'
        cat.append(c); wsur.append(s)
    df['cat'] = cat; df['written_surname'] = wsur; df['group'] = df.paper_id.map(X.grp); df['forced_in_Cfirst'] = df.forced.isin(cfirst)
    df.drop(columns=['gen_ids']).to_parquet(OUT / 'g5_rows.parquet')
    rows = []; boots = {}
    for arm in sorted(df.arm.unique()):
        for g in ('target', 'control'):
            x = df[(df.arm == arm) & (df.group == g)]
            if arm == 'wrong_tok': x = x[x.forced != x.gold0]
            for c in ('true_surname', 'cohort_author_consistent', 'cohort_surname_other', 'not_in_data', 'no_item'):
                e, b = X.B.mean(x.paper_id.values, (x.cat == c).values.astype(float)); lo, hi = A.Boot.ci(b)
                rows.append(dict(arm=arm, group=g, cat=c, rate=e, lo=lo, hi=hi, n=len(x))); boots[(arm, g, c)] = b
    tab = pd.DataFrame(rows); tab.to_csv(OUT / 'g5_rates.csv', index=False)
    t = tab.set_index(['arm', 'group', 'cat'])
    rw, rt = t.loc[('wrong_tok', 'target', 'true_surname'), 'rate'], t.loc[('true_tok', 'target', 'true_surname'), 'rate']
    ratio = rw / rt if rt else np.nan
    rb = boots[('wrong_tok', 'target', 'true_surname')] / boots[('true_tok', 'target', 'true_surname')]
    rd = ['surname retrieved largely regardless of the initial' if ratio >= 0.5 else ('surname knowledge is conditional on the initial' if ratio <= 0.2 else 'partly conditional on the initial')]
    cons = t.loc[('wrong_tok', 'target', 'cohort_author_consistent'), 'rate']
    if cons >= 0.25: rd.append('person-level completion (coherent known person for the forced initial)')
    dtc = {}
    for arm in ('true_tok', 'wrong_tok', 'true_tok@false_0', 'true_tok@delete'):
        b = boots[(arm, 'target', 'true_surname')] - boots[(arm, 'control', 'true_surname')]
        dtc[arm] = [t.loc[(arm, 'target', 'true_surname'), 'rate'] - t.loc[(arm, 'control', 'true_surname'), 'rate'], *A.Boot.ci(b)]
    RES['g5'] = dict(ratio_wrong_over_true=ratio, ratio_ci=list(A.Boot.ci(rb)), reading=rd, target_minus_control_true_surname=dtc,
                     wrong_forced_in_Cfirst=float(df[df.arm == 'wrong_tok'].forced_in_Cfirst.mean()),
                     argmax_is_gold=float(df[df.arm == 'true_tok'].argmax_is_gold.mean()))
    MD.append('## G5 commitment (first written name after a forced first token; greedy)\n')
    MD.append(md_table(t.rate.unstack('cat')))
    MD.append(f'\nwrong/true ratio of true-surname rate (target) {ratio:.2f} [{A.Boot.ci(rb)[0]:.2f}, {A.Boot.ci(rb)[1]:.2f}]; T−C true-surname: ' +
              ', '.join(f'{k} {v[0]:+.3f} [{v[1]:+.3f}, {v[2]:+.3f}]' for k, v in dtc.items()) + '. Reading: ' + ' | '.join(rd) + '\n')


# ------------------------------------------------------------------ G6
def kq(v, qs=(0.5, 0.8, 0.9)):
    s = np.sort(v)[::-1]; D = v.sum()
    if not np.isfinite(D) or D <= 0: return [np.nan] * len(qs)
    cs = np.cumsum(s); return [int(np.searchsorted(cs, q * D) + 1) for q in qs]


def kabs(v, qs=(0.5, 0.8, 0.9)):
    a = np.sort(np.abs(v))[::-1]; cs = np.cumsum(a); return [int(np.searchsorted(cs, q * cs[-1]) + 1) for q in qs]


def kpos(v, qs=(0.5, 0.8, 0.9)):
    """post hoc addition (not in the pre-written rule): share of the POSITIVE TS mass only (no cancellation)."""
    p = np.sort(v[v > 0])[::-1]
    if not len(p): return [np.nan] * len(qs)
    cs = np.cumsum(p); return [int(np.searchsorted(cs, q * cs[-1]) + 1) for q in qs]


def jacc(a, b): return len(a & b) / len(a | b)


def pair_stats(top, pairs, rng, nrand=5000, keys=None):
    js = [jacc(top[i], top[j]) for i, j in pairs]
    n = len(top); rr = []
    while len(rr) < nrand:
        i, j = rng.integers(n, size=2)
        if i != j and (keys is None or keys[i] != keys[j]): rr.append(jacc(top[i], top[j]))
    return np.array(js), np.array(rr)


def g6(X):
    import pandas as pd
    out = {}
    rng = np.random.default_rng(6)
    for exp in ('g1', 'g6x'):
        d = load(exp)
        if d is None: continue
        pids = d['paper_id']
        ts = (d['true__neu_dla'].astype(np.float32) - d['false_0__neu_dla'].astype(np.float32))        # [n, 5, 2, I]
        res = {}
        for pi, p in enumerate(('P0', 'PS')):
            V = ts[:, :, pi, :].reshape(len(pids), -1)
            K = np.array([kq(v) for v in V]); Ka = np.array([kabs(v) for v in V]); Kp = np.array([kpos(v) for v in V]); Dsum = V.sum(1)
            posmass = np.clip(V, 0, None).sum(1); absmass = np.abs(V).sum(1)
            sel = grp_mask(X, pids, 'target') if exp == 'g1' else np.ones(len(pids), bool)
            ok = sel & np.isfinite(K[:, 0])
            res[p] = dict(n=int(sel.sum()), n_Dpos=int(ok.sum()), D_mean=float(Dsum[sel].mean()), k50=float(np.median(K[ok, 0])), k80=float(np.median(K[ok, 1])), k90=float(np.median(K[ok, 2])),
                          k50_iqr=[float(x) for x in np.percentile(K[ok, 0], [25, 75])] if ok.any() else None,
                          kpos50=float(np.nanmedian(Kp[sel, 0])), kpos80=float(np.nanmedian(Kp[sel, 1])), kpos90=float(np.nanmedian(Kp[sel, 2])),
                          net_over_abs_mass=float(np.median(Dsum[sel] / absmass[sel])), kabs50=float(np.median(Ka[sel, 0])), kabs80=float(np.median(Ka[sel, 1])), kabs90=float(np.median(Ka[sel, 2])))
            k50, k90 = res[p]['k50'], res[p]['k90']
            res[p]['reading'] = 'sparse' if (k50 <= 100 and k90 <= 1000) else ('distributed' if k50 >= 1000 else 'intermediate')
            top = [set(np.argsort(-v)[:200].tolist()) for v in V]
            if exp == 'g1':
                P = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'authors']).set_index('paper_id')
                sur = [P.at[q, 'authors'].split(';')[0].split()[-1].lower() for q in pids]
                by = collections.defaultdict(list)
                for i, s in enumerate(sur): by[s].append(i)
                pairs = [(a, b) for v in by.values() for x, a in enumerate(v) for b in v[x + 1:]]
                js, rr = pair_stats(top, pairs, rng, keys=sur)
                bs = [np.mean(rng.choice(js, len(js))) - np.mean(rng.choice(rr, len(js))) for _ in range(2000)]
                res[p]['overlap'] = dict(same_surname=float(js.mean()), n_pairs=len(js), random_diff_surname=float(rr.mean()), diff=float(js.mean() - rr.mean()), diff_ci=[float(x) for x in np.percentile(bs, [2.5, 97.5])])
            else:
                X6 = pd.read_parquet(ROOT / 'config/g6x_papers.parquet').set_index('paper_id')
                st = X6.loc[pids, 'set'].values; key = X6.loc[pids, 'key'].values; idx = {q: i for i, q in enumerate(pids)}
                byk = collections.defaultdict(lambda: dict(sp=[], so=[]))
                for i, (s_, k_) in enumerate(zip(st, key)): byk[k_]['sp' if s_ == 'same_person' else 'so'].append(i)
                same_p = [(v['sp'][0], v['sp'][1]) for v in byk.values() if len(v['sp']) == 2]
                same_s = [(a, b) for v in byk.values() for a in v['sp'] for b in v['so']]
                surk = X6.loc[pids, 'sur'].values
                jp, rr = pair_stats(top, same_p, rng, keys=surk); js, _ = pair_stats(top, same_s, rng, nrand=1, keys=surk)
                keys_with_both = [k for k, v in byk.items() if len(v['sp']) == 2 and v['so']]
                # cluster bootstrap over names (keys) with both kinds of pairs
                bs = []
                for _ in range(2000):
                    kk = rng.choice(len(keys_with_both), len(keys_with_both))
                    a_ = [jacc(top[byk[keys_with_both[q]]['sp'][0]], top[byk[keys_with_both[q]]['sp'][1]]) for q in kk]
                    b_ = [np.mean([jacc(top[x], top[y]) for x in byk[keys_with_both[q]]['sp'] for y in byk[keys_with_both[q]]['so']]) for q in kk]
                    bs.append(np.mean(a_) - np.mean(b_))
                jp_b = [jacc(top[byk[k]['sp'][0]], top[byk[k]['sp'][1]]) for k in keys_with_both]
                js_b = [np.mean([jacc(top[x], top[y]) for x in byk[k]['sp'] for y in byk[k]['so']]) for k in keys_with_both]
                diff = float(np.mean(jp_b) - np.mean(js_b)); ci = [float(x) for x in np.percentile(bs, [2.5, 97.5])]
                if ci[0] > 0 and diff >= 0.05: r6 = 'author units'
                elif abs(diff) < 0.02 and np.mean(jp_b) - rr.mean() >= 0.05 and np.mean(js_b) - rr.mean() >= 0.05: r6 = 'token units'
                else: r6 = 'no shared units beyond chance' if np.mean(jp_b) - rr.mean() < 0.05 else 'shared beyond random, person-vs-token not separated by the rule'
                res[p]['overlap'] = dict(same_person=float(jp.mean()), n_same_person=len(jp), same_surname_other=float(js.mean()), n_same_surname=len(js), random=float(rr.mean()),
                                         matched_names=len(keys_with_both), person_minus_surname=diff, ci=ci, reading=r6)
        out[exp] = res
    RES['g6'] = out
    MD.append('## G6 late-MLP neurons (L57–L61; 128,000 neurons; TS neuron DLA = true − false_0)\n')
    MD.append('```\n' + json.dumps(out, indent=1, default=float) + '\n```\n')


def main():
    global ROOT, OUT
    ap = argparse.ArgumentParser(); ap.add_argument('--exps', default='g1,g2,g3,g4,g5,g6'); ap.add_argument('--root'); ap.add_argument('--out')
    a = ap.parse_args()
    if a.root: ROOT = Path(a.root)
    if a.out: OUT = Path(a.out)
    OUT.mkdir(parents=True, exist_ok=True); X = Ctx()
    for e in a.exps.split(','):
        try: globals()[e](X)
        except Exception as ex:
            import traceback; traceback.print_exc(); RES[f'{e}_error'] = repr(ex)
    (OUT / 'results.json').write_text(json.dumps(RES, indent=1, default=lambda o: float(o) if np.isscalar(o) else str(o)))
    (OUT / 'tables.md').write_text('# Generation battery tables (EXPLORATORY; auto-generated by genbattery_analyze.py)\n\n' + '\n'.join(MD))
    print('\n'.join(MD)[:6000])
    if any(k.endswith('_error') for k in RES): print('ERRORS', [k for k in RES if k.endswith('_error')]); sys.exit(1)


if __name__ == '__main__':
    main()
