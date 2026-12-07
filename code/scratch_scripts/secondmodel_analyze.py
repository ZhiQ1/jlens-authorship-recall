"""X3 second-model replication (EXPLORATORY; new file 2026-12-04) - CPU analysis.

Applies 381_stage13/summary_secondmodel/rules_written_before_data.md (sha256 checked) literally to raw/secondmodel/ and writes
summary_secondmodel/{report.md, results.json, stats.csv, curves.csv, secondmodel_W.png}. Read-only imports: a18b_common (Boot),
a41_tc (load_sample, tc_eq, BINS), secondmodel_run (constants). The 32B comparison recomputes W (L56-63, false_0, fixed true-run
scale) from the stored a41 raw shards for the same papers with the same bootstrap draw.
Usage: secondmodel_analyze.py [--root DIR --out DIR]
"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np

H = Path.home() / 'jlens_work'; sys.path.insert(0, str(H / '13_stage13'))
import a18b_common as A
import a41_tc as A41
import secondmodel_run as SM

NB, BSEED, D = 2000, 3103, 0.5
A41_RAW = A.R13 / 'raw/a41'


def log(*x): print(time.strftime('%Y-%m-%dT%H:%M:%S'), 'secondmodel-analyze', *x, flush=True)


def load_raw(root):
    fs = sorted(Path(root).glob('shard_*.npz')); parts = [dict(np.load(f)) for f in fs]
    keys = ('paper_id', 'mlp', 'attn', 'emb', 'rms', 'gold_logit', 'rank', 'a1', 'sfi', 'pos', 'gold')
    d = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    d['shards'] = [int(f.stem.split('_')[1]) for f in fs]; d['metas'] = [json.loads(str(p['meta'])) for p in parts]
    return d


def w32(pids):
    """per-paper 32B W (L56-63, true - false_0, fixed true-run scale) from the stored a41 raw shards; NaN where absent."""
    out = {}
    for f in sorted(A41_RAW.glob('shard_*.npz')):
        if f.name.endswith('_099.npz'): continue
        z = np.load(f); mlp = z['mlp'].astype(float); rms = z['rms'].astype(float)
        it, i0 = A41.CONDS.index('true'), A41.CONDS.index('false_0')
        Wf = (mlp[:, it][:, A41.W_L] - mlp[:, i0][:, A41.W_L]).sum(1) * rms[:, it]
        rk = z['rank'][:, it].astype(float)
        for i, q in enumerate(z['paper_id']): out[q] = (Wf[i], rk[i])
    W = np.full((len(pids), 2), np.nan); R = np.full((len(pids), 2), np.nan)
    for j, q in enumerate(pids):
        if q in out: W[j], R[j] = out[q]
    return W, R


def ci(b): return A.Boot.ci(b)
def inside(c, d=D): return bool(np.isfinite(c[0]) and c[0] > -d and c[1] < d)


def analyze(root=None, out=None, tiny=False, a41_raw=A41_RAW):
    import pandas as pd
    root = Path(root or SM.P['out']); out = Path(out or SM.P['sum']); out.mkdir(parents=True, exist_ok=True); t0 = time.monotonic()
    hr = SM.check_rules(); s = SM.sample().set_index('paper_id')
    Dd = load_raw(root); pids = Dd['paper_id']; N = len(pids)
    Gp = s.group.reindex(pids).to_numpy(); bins = s.citation_bin.reindex(pids).to_numpy(); T, Cn = Gp == 'target', Gp == 'control'
    B = A.Boot(nb=NB, seed=BSEED)
    nt = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'role'])
    fa = nt[(nt.author_index == 0) & (nt.token_index == 0)].set_index('paper_id').role.reindex(pids).to_numpy()
    mc = [m.get('check', {}) for m in Dd['metas']]
    checks = dict(dla_sum_within_tol_share_min=min((c.get('dla_sum_within_tol_share') or 1) for c in mc),
                  dla_ratio_max=max((c.get('dla_ratio_max') or 0) for c in mc), skipped=sum(c.get('skipped', 0) for c in mc),
                  true_P0_rank_le10_share=float((Dd['rank'][:, 0, 0] <= 10).mean()), true_PS_rank_le10_share=float((Dd['rank'][:, 0, 1] <= 10).mean()))
    gpu_s = sum(float(m.get('seconds', 0)) for m in Dd['metas'])
    meta = dict(rules_sha256=hr, model=SM.MODEL, revision=SM.REV, sample_sha256=SM.sha(A41.sample_path()), script_sha256=SM.sha(__file__),
                run_script_sha256=SM.sha(SM.__file__), created=time.strftime('%Y-%m-%dT%H:%M:%S'), n=N, n_target=int(T.sum()),
                n_control=int(Cn.sum()), n_sample=int(len(s)), shards=len(Dd['shards']), tiny=tiny, compute_seconds_sum=round(gpu_s, 1),
                boot=dict(nb=NB, seed=BSEED, kind='author-team cluster bootstrap, one shared draw (a18b_common.Boot)'))
    ci_ = SM.CONDS.index
    mlp, rms = Dd['mlp'].astype(float), Dd['rms'].astype(float); rT = rms[:, ci_('true')][:, None, :]
    Dl = (mlp[:, ci_('true')] - mlp[:, ci_('false_0')]) * rT                                           # [n, 40, pos]
    Dm = (mlp[:, ci_('true')] - np.mean([mlp[:, ci_(c)] for c in SM.FALSES], 0)) * rT
    W = Dl[:, SM.W_L].sum(1); W8 = Dl[:, SM.W8_L].sum(1); Wm = Dm[:, SM.W_L].sum(1)
    rows = []
    def put(name, e, b, n, section, **kw):
        lo, hi = ci(b); r = dict(quantity=name, estimate=e, lo=lo, hi=hi, n=int(n), p=A.Boot.p(b), section=section, **kw); rows.append(r); return r
    def pm(name, v, m, section, **kw):
        e, b = B.mean(pids[m], v[m]); return put(name, e, b, int((m & np.isfinite(v)).sum()), section, **kw)
    def tcq(name, v, section, mask=None, **kw):
        mm = np.ones(N, bool) if mask is None else mask
        e, b, bu = A41.tc_eq(B, pids[mm], v[mm], Gp[mm], bins[mm]); return put(name, e, b, int(mm.sum()), section, bins=len(bu), **kw)
    # ---- primary (rules sec. 6)
    rP0 = pm('W_P0 [target] (Σ L32–39)', W[:, 0], T, 'primary'); rPS = pm('W_PS [target] (Σ L32–39)', W[:, 1], T, 'primary')
    rG = pm('W_PS − W_P0 [target] (Σ L32–39)', W[:, 1] - W[:, 0], T, 'primary')
    rTC = tcq('TC[W_PS − W_P0] (Σ L32–39, equal bin weights)', W[:, 1] - W[:, 0], 'primary')
    cP0, cPS, cG, cT = (rP0['lo'], rP0['hi']), (rPS['lo'], rPS['hi']), (rG['lo'], rG['hi']), (rTC['lo'], rTC['hi'])
    if inside(cP0) and cPS[0] > 0: ra = 'the first-token silence replicates'
    else:
        why = []
        if cP0[0] >= D: why.append('P0 push present (W_P0 CI ≥ +0.5)')
        if cP0[1] <= -D: why.append('P0 push reversed (W_P0 CI ≤ −0.5)')
        if cPS[1] < 0: why.append('no PS push (W_PS CI < 0)')
        if cG[1] < 0: why.append('no PS > P0 asymmetry (W_PS − W_P0 CI < 0)')
        if why: ra = 'not replicated: ' + '; '.join(why)
        else:
            w2 = []
            if not inside(cP0): w2.append('W_P0 CI crosses ±0.5')
            if not cPS[0] > 0: w2.append('W_PS CI includes 0')
            ra = 'inconclusive: ' + '; '.join(w2)
    if np.isfinite(cT[0]) and cT[0] > 0: rb = 'the recognition-specific surname push replicates'
    elif inside(cT): rb = 'not replicated (bounded: no recognition difference ≥ 0.5)'
    elif np.isfinite(cT[1]) and cT[1] < 0: rb = 'not replicated (reversed)'
    else: rb = 'inconclusive (CI includes 0 and crosses ±0.5)'
    # ---- secondary
    for nm, X in (('Σ L32–39', W), ('last 1/8: Σ L35–39', W8), ('Σ L32–39, true − mean(false_0…4)', Wm)):
        for gname, gm in (('target', T), ('control', Cn)):
            if nm == 'Σ L32–39' and gname == 'target': continue
            pm(f'W_P0 [{gname}] ({nm})', X[:, 0], gm, 'per-group'); pm(f'W_PS [{gname}] ({nm})', X[:, 1], gm, 'per-group')
            pm(f'W_PS − W_P0 [{gname}] ({nm})', X[:, 1] - X[:, 0], gm, 'per-group')
        if nm != 'Σ L32–39': tcq(f'TC[W_PS − W_P0] ({nm})', X[:, 1] - X[:, 0], 'per-group')
        tcq(f'TC[W_P0] ({nm})', X[:, 0], 'per-group'); tcq(f'TC[W_PS] ({nm})', X[:, 1], 'per-group')
    # readings under the last-1/8 window (descriptive only)
    r8 = {r['quantity']: r for r in rows}
    # ---- 14B's own gold ranks (true title)
    rk = Dd['rank'].astype(float); lr = np.log10(rk[:, ci_('true')]); dlr = np.log10(rk[:, ci_('false_0')]) - lr
    rank_tab = []
    for q, qn in ((0, 'P0 (first author first token)'), (1, 'PS (surname first token)')):
        for gname, gm in (('target', T), ('control', Cn)):
            x = rk[gm, ci_('true'), q]
            rank_tab.append(dict(position=qn, group=gname, n=int(gm.sum()), median=float(np.median(x)), share_rank1=float((x == 1).mean()),
                                 share_le10=float((x <= 10).mean()), mean_log10=float(lr[gm, q].mean())))
            pm(f'log10 rank, true title, {POSN[q]} [{gname}]', lr[:, q], gm, 'rank')
            pm(f'title effect on log10 rank (false_0 − true), {POSN[q]} [{gname}]', dlr[:, q], gm, 'rank')
        tcq(f'TC[log10 rank true title, {POSN[q]}] (negative = target ranked better)', lr[:, q], 'rank')
        tcq(f'TC[log10 rank false_0 − true, {POSN[q]}] (positive = larger title effect for target)', dlr[:, q], 'rank')
    # ---- 32B comparison on the same papers
    cmp32 = {}
    if a41_raw is not None and Path(a41_raw).exists():
        W3, R3 = w32(pids); ok = np.isfinite(W3[:, 0]); cmp32['n_matched'] = int(ok.sum())
        for gname, gm in (('target', T), ('control', Cn)):
            g = gm & ok
            pm(f'32B W_P0 [{gname}] (Σ L56–63)', W3[:, 0], g, '32B'); pm(f'32B W_PS [{gname}] (Σ L56–63)', W3[:, 1], g, '32B')
            pm(f'32B W_PS − W_P0 [{gname}] (Σ L56–63)', W3[:, 1] - W3[:, 0], g, '32B')
            pm(f'14B − 32B W_P0 [{gname}] (paired)', W[:, 0] - W3[:, 0], g, '32B'); pm(f'14B − 32B W_PS [{gname}] (paired)', W[:, 1] - W3[:, 1], g, '32B')
        tcq('32B TC[W_PS − W_P0] (Σ L56–63)', W3[:, 1] - W3[:, 0], '32B', mask=ok)
        tcq('32B TC[W_P0] (Σ L56–63)', W3[:, 0], '32B', mask=ok)
        tcq('14B − 32B TC[W_PS − W_P0] (paired papers)', (W[:, 1] - W[:, 0]) - (W3[:, 1] - W3[:, 0]), '32B', mask=ok)
        for q in range(2):
            v = lambda x: x[ok & np.isfinite(R3[:, q])]
            cmp32[f'spearman_log10rank_true_{POSN[q]}_14B_vs_32B'] = float(pd.Series(v(lr[:, q])).corr(pd.Series(np.log10(v(R3[:, q]))), method='spearman'))
            cmp32[f'spearman_W_{POSN[q]}_14B_vs_32B'] = float(pd.Series(W[ok, q]).corr(pd.Series(W3[ok, q]), method='spearman'))
            for gname, gm in (('target', T), ('control', Cn)):
                x = R3[gm & ok, q]; cmp32[f'32B_rank_true_{POSN[q]}_{gname}'] = dict(median=float(np.median(x)), share_rank1=float((x == 1).mean()), share_le10=float((x <= 10).mean()))
    pub = {}
    for nm, f in (('a40', A.R13 / 'summary_a40/results.json'), ('a41', A.R13 / 'summary_a41/results.json')):
        if f.exists():
            z = json.loads(f.read_text()); pub[nm] = [dict(test=c['test'], estimate=c['estimate'], ci95=c['ci95'], holm_ci=c['holm_ci'], verdict=c['verdict']) for c in z['confirmatory']]
            pub[nm + '_secondary'] = {r['quantity']: [r['estimate'], r['lo'], r['hi']] for r in z['secondary'] if r['quantity'].startswith(('W_P0 [', 'W_PS [', 'W_PS − W_P0 [', 'W_P0 fixed [', 'W_PS fixed [', 'W_PS − W_P0 fixed ['))}
    # ---- name types
    for ft in ('initial_first', 'given_first'):
        for gname, gm in (('target', T), ('control', Cn)):
            mm = gm & (fa == ft); pm(f'W_P0 [{gname}, {ft}]', W[:, 0], mm, 'name-type'); pm(f'W_PS [{gname}, {ft}]', W[:, 1], mm, 'name-type')
        tcq(f'TC[W_P0] within {ft}', W[:, 0], 'name-type', mask=fa == ft)
    # ---- curves
    cur = []
    for gname, gm in (('target', T), ('control', Cn)):
        for l in range(SM.NL):
            for q in range(2):
                e, b = B.mean(pids[gm], Dl[gm, l, q]); lo, hi = ci(b); cur.append(dict(group=gname, layer=l, pos=POSN[q], est=e, lo=lo, hi=hi))
    cv = pd.DataFrame(cur); cv.to_csv(out / 'curves.csv', index=False)
    st = pd.DataFrame(rows); st.to_csv(out / 'stats.csv', index=False)
    figp = out / 'secondmodel_W.png'; plot(cv, rows, figp, int(T.sum()), int(Cn.sum()), pub, cmp32)
    res = dict(meta=meta, checks=checks, readings=dict(a=ra, b=rb), primary=[rP0, rPS, rG, rTC], stats=rows, ranks=rank_tab, cmp32=cmp32, published_32B=pub)
    (out / 'results.json').write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else (list(o) if isinstance(o, (tuple, np.ndarray)) else str(o))))
    report(out, meta, checks, ra, rb, [rP0, rPS, rG, rTC], st, rank_tab, cmp32, pub, figp)
    log('ANALYSIS DONE', round(time.monotonic() - t0), 's', ra, '|', rb)
    return res


POSN = ['P0', 'PS']


def plot(cv, rows, f, nt, nc, pub, cmp32):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    col = {'P0': '#2a6fdb', 'PS': '#d9480f'}; ls = {'target': '-', 'control': '--'}; grey = '#8a8f98'
    fig, ax = plt.subplots(1, 2, figsize=(14, 5.4)); a0 = ax[0]; a0.axvspan(31.5, 39.5, color='#f1f3f5', zorder=0)
    for g in ('target', 'control'):
        for q in ('P0', 'PS'):
            x = cv[(cv.group == g) & (cv.pos == q) & (cv.layer >= 20)].sort_values('layer')
            a0.fill_between(x.layer, x.lo, x.hi, color=col[q], alpha=0.14 if g == 'target' else 0.07, lw=0)
            a0.plot(x.layer, x.est, ls[g], marker='o' if g == 'target' else None, ms=3, lw=1.6, color=col[q])
            a0.annotate(f'{q} {g}', (x.layer.iloc[-1], x.est.iloc[-1]), xytext=(5, 0), textcoords='offset points', color=col[q], fontsize=9, va='center', weight='bold')
    a0.axhline(0, color=grey, lw=0.8); yl = a0.get_ylim()
    a0.text(35.5, yl[1] - 0.04 * (yl[1] - yl[0]), 'W window L32–39', ha='center', color='#495057', fontsize=9)
    a0.set_title('Qwen3-14B: title-specific MLP push on the gold token per layer', fontsize=10); a0.set_xlabel('layer'); a0.set_ylabel('D_q,l (logit)')
    r = {x['quantity']: x for x in rows}; a1 = ax[1]
    items = [('W_P0 [target]', r['W_P0 [target] (Σ L32–39)'], 'W_P0 fixed [target]', 'a41_W_P0 [target]'),
             ('W_PS [target]', r['W_PS [target] (Σ L32–39)'], None, 'a41_W_PS [target]'),
             ('W_PS − W_P0 [target]', r['W_PS − W_P0 [target] (Σ L32–39)'], None, 'a41_W_PS − W_P0 [target]'),
             ('TC[W_PS − W_P0]', r['TC[W_PS − W_P0] (Σ L32–39, equal bin weights)'], None, 'a41_U1')]
    a41s = pub.get('a41_secondary', {}); a41c = {c['test']: c for c in pub.get('a41', [])}
    for i, (lab, x14, _, key) in enumerate(items):
        a1.errorbar([i - 0.12], [x14['estimate']], yerr=[[x14['estimate'] - x14['lo']], [x14['hi'] - x14['estimate']]], fmt='o', ms=9, color='#5f3dc4', capsize=4)
        a1.annotate(f"{x14['estimate']:+.2f}", (i - 0.12, x14['estimate']), xytext=(-34, 0), textcoords='offset points', fontsize=9, color='#5f3dc4', va='center')
        k = key.replace('a41_', '')
        if k in a41c: v = (a41c[k]['estimate'], a41c[k]['ci95'][0], a41c[k]['ci95'][1])
        elif k in a41s: v = tuple(a41s[k])
        else: v = None
        if v:
            a1.errorbar([i + 0.12], [v[0]], yerr=[[v[0] - v[1]], [v[2] - v[0]]], fmt='s', ms=7, color='#868e96', capsize=4)
            a1.annotate(f'{v[0]:+.2f}', (i + 0.12, v[0]), xytext=(6, 0), textcoords='offset points', fontsize=9, color='#495057', va='center')
    a1.axhspan(-D, D, color='#fff3bf', alpha=0.6, zorder=0); a1.text(-0.45, D, '±0.5 band (δ)', fontsize=8.5, color='#946200', va='bottom')
    a1.axhline(0, color=grey, lw=0.8); a1.set_xticks(range(len(items))); a1.set_xticklabels([x[0] for x in items], fontsize=9)
    a1.plot([], [], 'o', color='#5f3dc4', label='Qwen3-14B (Σ L32–39)'); a1.plot([], [], 's', color='#868e96', label='Qwen3-32B a41 (Σ L56–63)'); a1.legend(fontsize=8.5, frameon=False, loc='upper left')
    a1.set_title('Same papers (a41 sample), 14B vs 32B, 95% CI', fontsize=10)
    for axx in ax: axx.spines[['top', 'right']].set_visible(False)
    fig.text(0.5, -0.03, r'$W_q=\sum_{l\in\mathrm{last\,8}}(\mathrm{mlp}^{true}_{l}-\mathrm{mlp}^{false_0}_{l})\cdot w_{gold}(q)\,\mathrm{rms}^{true}(q),\quad \mathrm{TC}[x]=\frac{1}{11}\sum_b(\bar x^{T}_b-\bar x^{C}_b)$', ha='center', color=grey, fontsize=10)
    fig.text(0.5, -0.08, rf'$n={nt}$ target, $n={nc}$ control; author-team bootstrap 2,000, 95% CI', ha='center', color=grey, fontsize=10)
    fig.text(0.5, -0.13, 'W_P0 inside ±0.5 with W_PS > 0: the late MLPs push the surname but not the first token', ha='center', color=grey, fontsize=9.5)
    fig.tight_layout(); fig.savefig(f, dpi=150, bbox_inches='tight'); plt.close(fig)


def report(out, meta, checks, ra, rb, prim, st, rank_tab, cmp32, pub, fig):
    f3 = lambda x: f'{x:+.3f}' if x is not None and np.isfinite(x) else 'nan'
    L = ['# X3 — second-model replication on Qwen3-14B (EXPLORATORY)', '',
         f'Run {meta["created"]}; model {meta["model"]} @ {meta["revision"]}; rules sha256 {meta["rules_sha256"]} (verified); sample (a41) sha256 '
         f'{meta["sample_sha256"][:16]}…; scripts {meta["run_script_sha256"][:12]}… / {meta["script_sha256"][:12]}…; shards {meta["shards"]}; papers {meta["n"]} of '
         f'{meta["n_sample"]} (target {meta["n_target"]}, control {meta["n_control"]}); summed per-shard compute {meta["compute_seconds_sum"]} s. '
         f'Groups = Qwen3-32B group_tight. Intervals: {meta["boot"]["kind"]}, {meta["boot"]["nb"]} draws, seed {meta["boot"]["seed"]}; 95% percentile, no adjustment.'
         + (' **TINY TEST — random model, numbers meaningless.**' if meta['tiny'] else ''), '',
         '## 1. Primary quantities (W = Σ L32–39 MLP push on the gold token, true − false_0, fixed true-run final-norm scale)', '',
         '| quantity | estimate | 95% CI | n |', '|---|---|---|---|']
    for r in prim: L.append(f'| {r["quantity"]} | **{f3(r["estimate"])}** | [{f3(r["lo"])}, {f3(r["hi"])}] | {r["n"]} |')
    L += ['', '## 2. Readings (fixed before data, applied literally)', '', f'- (a) first-token silence: **{ra}**.', f'- (b) recognition-specific surname push: **{rb}**.',
          '- No story / table / deck change follows; any use needs user approval.', '',
          '## 3. Qwen3-32B comparison', '']
    for nm in ('a40', 'a41'):
        for c in pub.get(nm, []):
            L.append(f'- 32B {nm} {c["test"]}: {f3(c["estimate"])} [95% {f3(c["ci95"][0])}, {f3(c["ci95"][1])}; Holm {f3(c["holm_ci"][0])}, {f3(c["holm_ci"][1])}] — {c["verdict"]}')
    for k, v in pub.get('a41_secondary', {}).items(): L.append(f'- 32B a41 {k}: {f3(v[0])} [{f3(v[1])}, {f3(v[2])}]')
    L += ['', '| quantity (same papers, same bootstrap draw) | estimate | 95% CI | n |', '|---|---|---|---|']
    for r in st[st.section == '32B'].itertuples(): L.append(f'| {r.quantity} | {f3(r.estimate)} | [{f3(r.lo)}, {f3(r.hi)}] | {r.n} |')
    L += ['', f'Other 32B vs 14B: {json.dumps(cmp32)}', '']
    for sec, title in (('per-group', 'Secondary: per group, other windows (last 1/8 of depth = L35–39), mean of false_0…4'),
                       ('rank', "Descriptive: the 14B model's own gold ranks (true title)"), ('name-type', 'Name-type strata')):
        L += [f'## {title}', '', '| quantity | estimate | 95% CI | p | n |', '|---|---|---|---|---|']
        for r in st[st.section == sec].itertuples(): L.append(f'| {r.quantity} | {f3(r.estimate)} | [{f3(r.lo)}, {f3(r.hi)}] | {r.p:.4f} | {r.n} |')
        L.append('')
    L += ['| position | group | n | median rank | share rank 1 | share rank ≤ 10 | mean log10 rank |', '|---|---|---|---|---|---|---|']
    for r in rank_tab: L.append(f'| {r["position"]} | {r["group"]} | {r["n"]} | {r["median"]:.0f} | {r["share_rank1"]:.3f} | {r["share_le10"]:.3f} | {r["mean_log10"]:.3f} |')
    L += ['', '## Checks (WARN only; numbers and thresholds kept)', '',
          f'- DLA sum = gold logit (tolerance 0.5 + 0.02|logit|, threshold ≥ 0.99 of rows): min share over shards {checks["dla_sum_within_tol_share_min"]}, max ratio {checks["dla_ratio_max"]:.3f}.',
          f'- Chain rule: papers skipped {checks["skipped"]} (threshold 0).',
          f'- Model sanity (true title, no threshold): P0 gold rank ≤ 10 share {checks["true_P0_rank_le10_share"]:.3f}; PS {checks["true_PS_rank_le10_share"]:.3f}.',
          '- Tokenizer equality and tiny 40-layer test: see raw/secondmodel/precheck.json and PROGRESS.md.', '',
          f'Figure: `{Path(fig).name}`.', '',
          '## Limits (stated before data)', '',
          '- Groups come from the 32B model (group_tight), not from the 14B; same model family and tokenizer (weak independence); δ = 0.5 logit not '
          'rescaled to the 14B logit scale; "last 8 layers" = 20% of 14B depth vs 12.5% of 32B depth (last-1/8 window L35–39 reported as secondary); '
          'teacher forcing, one prompt format, direct effects only; the probe (a40 T3 / a41 U2) is not repeated.']
    (out / 'report.md').write_text('\n'.join(L) + '\n')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root'); ap.add_argument('--out'); a = ap.parse_args()
    analyze(a.root, a.out)


if __name__ == '__main__':
    main()
