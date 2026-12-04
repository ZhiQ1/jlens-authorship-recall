"""Late layers batch 2 — POST-HOC 3c supplement (written 2026-12-03 AFTER seeing the batch-2 report; not part of the pre-written
readings). Reason: the pre-written T − C criterion (within-bin, >= 20 papers / group / bin) is not evaluable in the EVAL half
(no bin reaches 20 per group), so every cluster's T − C came out NaN and the reading fell through. This script rebuilds the
identical clusters (same code path / seed as late_b2.cluster3c; sizes are checked against b2_3c_clusters.csv) and reports:
  (a) EVAL-half within-bin T − C with min_n = 10;  (b) full-sample within-bin T − C with min_n = 20 (selection pooled T and C);
  (c) the pre-written reading re-applied with "T − C not evaluable" handled explicitly.
Read-only import of late_b2. New file. Output: summary_latelayers/b2_3c_posthoc.{csv,md}.
"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path.home() / 'jlens_work/13_stage13'))
import late_b2 as L2
import a18b_common as A
from sklearn.cluster import KMeans


def main():
    L2.check_rules(); out = L2.P['sum']
    d = L2.load_raw(L2.P['out']); pids = d['paper_id']; N = len(pids)
    s = L2.A40.load_sample(); g = dict(zip(s.paper_id, s.group)); Gp = np.array([g[p] for p in pids]); T, Cn = Gp == 'target', Gp == 'control'
    B = A.Boot(nb=L2.NB, seed=L2.BSEED); team = B.team.loc[list(pids)].to_numpy(); FIT = team % 2 == 0; EV = ~FIT
    acts = d['acts']; wu = d['wu']; sc_ = d['rms3'][:, 0].astype(np.float32); I = acts.shape[-1]
    ref = pd.read_csv(out / 'b2_3c_clusters.csv')
    def pp(li, qi):
        at, af, ad = (acts[:, c, li, qi].astype(np.float32) for c in range(3)); w = wu[:, qi, :, li].astype(np.float32); sc = sc_[:, qi][:, None]
        tsa = at - af; pra = af - ad
        return dict(TS_act=tsa, pres_act=pra, TS_gold=tsa * w[:, 0] * sc, TS_id=tsa * (w[:, 0] - w[:, 1]) * sc, TS_prior=tsa * w[:, 2] * sc,
                    TS_type=tsa * w[:, 3] * sc, pres_gold=pra * w[:, 0] * sc)
    def tcx(v, m_, mn):
        e, b, nb_ = B.tc(pids[m_], v[m_], min_n=mn); lo, hi = A.Boot.ci(b); return e, lo, hi, nb_
    def ci(v, m_):
        e, b = B.mean(pids[m_], v[m_]); lo, hi = A.Boot.ci(b); return e, lo, hi
    rows = []
    for gname, lays in L2.GRP.items():
        F, ppT, ppP, lay_list = [], {}, {}, []
        for l in lays:
            li = L2.NEU.index(l); x = pp(li, 1); y = pp(li, 0)
            fm = {k: x[k][FIT].mean(0) for k in x}; fm['TC_act'] = x['TS_act'][FIT & T].mean(0) - x['TS_act'][FIT & Cn].mean(0)
            K = min(400, I)
            cand = np.array(sorted(set(np.argsort(-np.abs(fm['TS_gold']))[:K]) | set(np.argsort(-np.abs(fm['TS_id']))[:K]) | set(np.argsort(-np.abs(fm['pres_gold']))[:K])))
            F.append(np.stack([fm[f][cand] for f in L2.FEAT], 1)); lay_list.append(len(cand))
            ppT[l] = {k: x[k][:, cand] for k in ('TS_gold', 'TS_id')}; ppP[l] = {k: y[k][:, cand] for k in ('TS_gold', 'TS_id')}
        F = np.concatenate(F); med = np.median(F, 0); mad = 1.4826 * np.median(np.abs(F - med), 0); mad[mad == 0] = 1
        med = np.nan_to_num(med); mad = np.where(np.isfinite(mad), mad, 1); X = np.nan_to_num(np.clip((F - med) / mad, -5, 5))
        r0 = ref[ref.group == gname]; k = len(r0)
        lab = KMeans(n_clusters=k, n_init=20, random_state=L2.BSEED).fit(X).labels_
        sizes = np.bincount(lab, minlength=k).tolist(); ok = sizes == r0.sort_values('cluster').n.tolist()
        print(gname, 'sizes', sizes, 'match report:', ok, flush=True)
        for c in range(k):
            sel = lab == c; rr = r0[r0.cluster == c].iloc[0]; r = dict(group=gname, cluster=c, name=rr['name'], n=int(sel.sum()), sizes_match=ok)
            for q, P_ in (('PS', ppT), ('P0', ppP)):
                sg = np.zeros(N); si = np.zeros(N); off = 0
                for l, nl in zip(lays, lay_list):
                    m_ = sel[off:off + nl]; off += nl; sg += P_[l]['TS_gold'][:, m_].sum(1); si += P_[l]['TS_id'][:, m_].sum(1)
                for nm, v in (('gold', sg), ('id', si)):
                    r[f'{q}_{nm}_eval'] = ci(v, EV & T)
                    r[f'{q}_{nm}_tc_eval_min10'] = tcx(v, EV, 10)
                    r[f'{q}_{nm}_tc_full_min20'] = tcx(v, np.ones(N, bool), 20)
            g_lo = r['PS_gold_eval'][1] > 0
            def rd(tc):
                if not g_lo: return '—'
                if not np.isfinite(tc[0]): return 'title-specific gold push; T − C not evaluable'
                if tc[1] > 0: return 'identity-like'
                return 'identity-like (T − C not CI-supported)' if tc[0] > 0 else 'title-specific gold push, T − C ≤ 0'
            r['reading_eval_min10'] = rd(r['PS_gold_tc_eval_min10']); r['reading_full_min20'] = rd(r['PS_gold_tc_full_min20'])
            rows.append(r)
    f = lambda t: f'{t[0]:+.3f} [{t[1]:+.3f}, {t[2]:+.3f}]' + (f' ({t[3]} bins)' if len(t) > 3 else '')
    L = ['# Batch 2 · 3c POST-HOC supplement (written after seeing the data; not a pre-written reading)', '',
         'Pre-written T − C (EVAL half, ≥ 20 / group / bin) was not evaluable (no bin reached 20 per group). Same clusters rebuilt (sizes checked).', '',
         '| group | cluster | name | n | sizes match | PS gold EVAL [CI] | PS gold T−C EVAL min10 | PS gold T−C full min20 | PS id T−C full min20 | P0 gold EVAL | reading (EVAL min10) | reading (full min20) |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        L.append(f'| {r["group"]} | c{r["cluster"]} | {r["name"]} | {r["n"]} | {r["sizes_match"]} | {f(r["PS_gold_eval"])} | {f(r["PS_gold_tc_eval_min10"])} | '
                 f'{f(r["PS_gold_tc_full_min20"])} | {f(r["PS_id_tc_full_min20"])} | {f(r["P0_gold_eval"])} | {r["reading_eval_min10"]} | {r["reading_full_min20"]} |')
    (out / 'b2_3c_posthoc.md').write_text('\n'.join(L) + '\n')
    pd.DataFrame([{k: (json.dumps([float(x) for x in v]) if isinstance(v, tuple) else v) for k, v in r.items()} for r in rows]).to_csv(out / 'b2_3c_posthoc.csv', index=False)
    print('\n'.join(L))


if __name__ == '__main__':
    main()
