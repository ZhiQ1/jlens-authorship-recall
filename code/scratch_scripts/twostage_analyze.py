"""Two-stage decoding ("X4", twostage) analysis (EXPLORATORY; new file 2026-12-03). CPU only.
Reads raw/twostage/shard_*.npz, extracts names (twostage_run.name_of), scores / ranks the 10 candidates, matches with the a16
matcher and applies the readings of summary_twostage/rules_written_before_data.md.
  python twostage_analyze.py [--root DIR] [--out DIR]
"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np

H = Path.home() / 'jlens_work'
sys.path.insert(0, str(H / '13_stage13'))
import a18b_common as A
import a41_tc as A41
import twostage_run as TS

NB, BSEED = 2000, 41
METRICS = ['greedy', 'top1', 'top5', 'any10', 'top1_k5', 'any5']


def per_paper(root, tok):
    import pandas as pd
    fs = sorted(Path(root).glob('shard_*.npz')); M = TS.a16()
    Pp = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'authors']).set_index('paper_id')
    rows, cand_rows, metas = [], [], []
    for f in fs:
        z = np.load(f, allow_pickle=False); metas.append(json.loads(str(z['meta'])))
        for i, pid in enumerate(z['paper_id']):
            ta = M.authors_of(Pp.at[pid, 'authors'])[0]
            for ci, c in enumerate(z['conds']):
                names, sc, hf_, hs_, emp = [], [], [], [], 0
                for j in range(TS.K):
                    ids = [int(z['cand'][i, ci, j])] + [int(t) for t in z['gen'][i, ci, j]]
                    lps = np.concatenate([[float(z['cand_lp'][i, ci, j])], z['gen_lp'][i, ci, j].astype(float)])
                    nm, s, st = TS.name_of(tok, ids, lps); h1, h2 = TS.hits(ta, nm)
                    names.append(nm); sc.append(s); hf_.append(h1); hs_.append(h2); emp += int(not np.isfinite(s))
                    cand_rows.append(dict(paper_id=pid, cond=str(c), j=j, first_tok=ids[0], first_lp=float(lps[0]), name=nm, score=s,
                                          stop=st, hit_full=h1, hit_sur=h2))
                order = sorted(range(TS.K), key=lambda j: (-sc[j], j)); o5 = sorted(range(5), key=lambda j: (-sc[j], j))
                r = dict(paper_id=pid, cond=str(c), true_a1=ta, gold_rank=int(z['gold_rank'][i, ci]), gold_lp=float(z['gold_lp'][i, ci]),
                         in_top5=bool(z['gold_rank'][i, ci] <= 5), in_top10=bool(z['gold_rank'][i, ci] <= 10), n_empty=emp,
                         greedy_name=names[0], top1_name=names[order[0]], top1_j=order[0])
                for key, H_ in (('full', hf_), ('sur', hs_)):
                    r[f'greedy_{key}'] = H_[0]; r[f'top1_{key}'] = H_[order[0]]; r[f'top5_{key}'] = any(H_[j] for j in order[:5])
                    r[f'any10_{key}'] = any(H_); r[f'top1_k5_{key}'] = H_[o5[0]]; r[f'any5_{key}'] = any(H_[:5])
                rows.append(r)
    return pd.DataFrame(rows), pd.DataFrame(cand_rows), metas


def F(e, b, d=3):
    lo, hi = A.Boot.ci(b); return f'{e:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]'


def Fs(e, b, d=3):
    lo, hi = A.Boot.ci(b); return f'{e:+.{d}f} [{lo:+.{d}f}, {hi:+.{d}f}]'


def analyze(root, out, tiny=False):
    import pandas as pd
    out = Path(out); out.mkdir(parents=True, exist_ok=True); t0 = time.monotonic(); rs = TS.check_rules()
    tok = A.s11().s10.tokenizer()
    df, cd, metas = per_paper(root, tok)
    s = A41.load_sample(); sm = s[~s.parity].set_index('paper_id')
    df['group'] = df.paper_id.map(sm.group); df['bin'] = df.paper_id.map(sm.citation_bin)
    df.to_parquet(out / 'per_paper.parquet'); cd.to_parquet(out / 'per_candidate.parquet')
    B = A.Boot(nb=NB, seed=BSEED)
    RES = dict(rules_sha256=rs, created=time.strftime('%Y-%m-%dT%H:%M:%S'), tiny=tiny, n_shards=len(metas),
               n_rows=len(df), boot=dict(nb=NB, seed=BSEED), checks={}, rates={}, tc={}, diffs={})
    mc = [m.get('check', {}) for m in metas]
    RES['checks'] = dict(skipped=sum(c.get('skipped', 0) for c in mc),
                         single_name_equal_mean=float(np.nanmean([c['single_name_equal'] for c in mc if c.get('single_name_equal') is not None] or [np.nan])),
                         single_tok_equal_mean=float(np.nanmean([c['single_tok_equal'] for c in mc if c.get('single_tok_equal') is not None] or [np.nan])),
                         single_argmax_equal_mean=float(np.nanmean([c['single_argmax_equal'] for c in mc if c.get('single_argmax_equal') is not None] or [np.nan])),
                         distinct10_min=float(min(c.get('distinct10', 1) for c in mc)) if mc else None,
                         empty_candidates_share=float(df.n_empty.sum() / (len(df) * TS.K)) if len(df) else None,
                         group_eq_tight=bool((B.meta.group_tight.reindex(df.paper_id).to_numpy() == df.group.to_numpy()).all()))
    warns = []
    for k, thr in (('single_name_equal_mean', 1.0), ('single_argmax_equal_mean', 1.0)):
        v = RES['checks'][k]
        if np.isfinite(v) and v < thr: warns.append(f'WARN {k} = {v:.3f} (threshold {thr})')
    W = {c: df[df.cond == c].set_index('paper_id') for c in TS.CONDS}
    pids_all = W['true'].index.to_numpy(); assert (W['false_0'].index.to_numpy() == pids_all).all()
    grp = W['true'].group.to_numpy(); bins = W['true'].bin.to_numpy()
    boots = {}
    tab = []
    for key in ('full', 'sur'):
        for met in METRICS + ['in_top5', 'in_top10']:
            col = met if met.startswith('in_') else f'{met}_{key}'
            if met.startswith('in_') and key == 'sur': continue
            for c in TS.CONDS:
                v = W[c][col].to_numpy(float)
                for g in ('target', 'control'):
                    sel = grp == g; e, b = B.mean(pids_all[sel], v[sel]); boots[(key, met, c, g)] = b
                    tab.append(dict(match=key, metric=met, cond=c, group=g, rate=e, lo=A.Boot.ci(b)[0], hi=A.Boot.ci(b)[1], n=int(sel.sum())))
                e, b, used = A41.tc_eq(B, pids_all, v, grp, bins); boots[(key, met, c, 'tc')] = b
                tab.append(dict(match=key, metric=met, cond=c, group='T-C', rate=e, lo=A.Boot.ci(b)[0], hi=A.Boot.ci(b)[1], n=len(used)))
    T = pd.DataFrame(tab); T.to_csv(out / 'rates.csv', index=False)
    # paired differences (target; and control) : metric - greedy ; true - false_0 ; growth of title-specific part
    dif = []
    for key in ('full', 'sur'):
        for g in ('target', 'control'):
            sel = grp == g; p = pids_all[sel]
            vt = {m: W['true'][f'{m}_{key}'].to_numpy(float)[sel] for m in METRICS}
            vf = {m: W['false_0'][f'{m}_{key}'].to_numpy(float)[sel] for m in METRICS}
            for m in METRICS[1:]:
                e, b = B.mean(p, vt[m] - vt['greedy']); dif.append(dict(match=key, group=g, what=f'{m} - greedy (true title)', est=e, lo=A.Boot.ci(b)[0], hi=A.Boot.ci(b)[1]))
                boots[(key, g, 'd', m)] = b
            for m in METRICS:
                e, b = B.mean(p, vt[m] - vf[m]); dif.append(dict(match=key, group=g, what=f'{m}: true - false_0', est=e, lo=A.Boot.ci(b)[0], hi=A.Boot.ci(b)[1]))
            for m in ('top1', 'top5', 'any10'):
                gv = (vt[m] - vf[m]) - (vt['greedy'] - vf['greedy'])
                e, b = B.mean(p, gv); dif.append(dict(match=key, group=g, what=f'growth of true - false_0: {m} vs greedy', est=e, lo=A.Boot.ci(b)[0], hi=A.Boot.ci(b)[1]))
                boots[(key, g, 'G', m)] = b
        # T-C of (top5 - greedy)
        v = W['true'][f'top5_{key}'].to_numpy(float) - W['true'][f'greedy_{key}'].to_numpy(float)
        e, b, _ = A41.tc_eq(B, pids_all, v, grp, bins); dif.append(dict(match=key, group='T-C', what='top5 - greedy (true title)', est=e, lo=A.Boot.ci(b)[0], hi=A.Boot.ci(b)[1]))
    D = pd.DataFrame(dif); D.to_csv(out / 'differences.csv', index=False)
    # share of hits with the true first token inside the top-k
    tt = W['true'][grp == 'target']
    hit_any = tt.any10_full.to_numpy(bool)
    RES['hits_true_first_token_in_top10'] = float(tt.in_top10.to_numpy(bool)[hit_any].mean()) if hit_any.any() else None
    RES['hits_any10_from_other_first_token'] = int(((tt.any10_full.to_numpy(bool)) & (~tt.in_top10.to_numpy(bool))).sum())
    RES['top1_pick_is_c1_share_target_true'] = float((tt.top1_j == 0).mean())
    # ---- readings (primary: full match, target, true title)
    Tt = T.set_index(['match', 'metric', 'cond', 'group'])
    d_e = D[(D.match == 'full') & (D.group == 'target') & (D.what == 'top5 - greedy (true title)')].iloc[0]
    tc5 = Tt.loc[('full', 'top5', 'true', 'T-C')]
    if d_e.lo > 0 and tc5.lo > 0: rd = 'R1: the knowledge is retrievable when the initial gate is searched'
    elif d_e.hi < 0.03: rd = 'R2: searching the first token does not unlock the name'
    elif d_e.lo > 0: rd = 'R3: search raises recovery but not recognition-specifically'
    else: rd = 'R4: inconclusive'
    gr = D[(D.match == 'full') & (D.group == 'target') & (D.what == 'growth of true - false_0: top5 vs greedy')].iloc[0]
    g5 = Tt.loc[('full', 'greedy', 'true', 'target')]; t5 = Tt.loc[('full', 'top5', 'true', 'target')]
    RES['reading'] = rd; RES['primary'] = dict(top5_minus_greedy=[d_e.est, d_e.lo, d_e.hi], tc_top5=[tc5.rate, tc5.lo, tc5.hi],
                                               ratio_top5_over_greedy=float(t5.rate / g5.rate) if g5.rate > 0 else None,
                                               growth_title_specific_top5=[gr.est, gr.lo, gr.hi])
    RES['warns'] = warns
    # ---- markdown tables
    L = ['# Two-stage decoding (X4, twostage) - tables (EXPLORATORY)', '',
         f'Rules sha256 {rs}. n target {int((grp == "target").sum())}, control {int((grp == "control").sum())}. Team bootstrap {NB} (seed {BSEED}); T-C = a41 equal-bin-weight within-bin.', '']
    for key, lab in (('full', 'full-name match (surname + first initial)'), ('sur', 'surname-only match')):
        L += [f'## Recovery, {lab}', '', '| metric | target true | control true | T-C true | target false_0 | control false_0 | T-C false_0 |', '|---|---|---|---|---|---|---|']
        for met in METRICS + (['in_top5', 'in_top10'] if key == 'full' else []):
            cells = []
            for c in TS.CONDS:
                for g in ('target', 'control', 'T-C'):
                    x = Tt.loc[(key, met, c, g)]; cells.append((f'{x.rate:+.3f}' if g == 'T-C' else f'{x.rate:.3f}') + f' [{x.lo:.3f}, {x.hi:.3f}]')
            L.append(f'| {met} | ' + ' | '.join([cells[0], cells[1], cells[2], cells[3], cells[4], cells[5]]) + ' |')
        L += ['', '| difference | group | estimate [95% CI] |', '|---|---|---|']
        for r in D[D.match == key].itertuples(): L.append(f'| {r.what} | {r.group} | {r.est:+.3f} [{r.lo:+.3f}, {r.hi:+.3f}] |')
        L.append('')
    L += [f'Reading (pre-written rule): **{rd}**', '', 'Checks: ' + json.dumps(RES['checks'], default=str), ''] + warns
    (out / 'tables.md').write_text('\n'.join(L) + '\n')
    (out / 'results.json').write_text(json.dumps(RES, indent=1, default=float))
    print('\n'.join(L)); print('analysis seconds', round(time.monotonic() - t0, 1))
    return RES


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root', default=str(TS.P['out'])); ap.add_argument('--out', default=str(TS.P['sum']))
    a = ap.parse_args(); analyze(a.root, a.out)


if __name__ == '__main__':
    main()
