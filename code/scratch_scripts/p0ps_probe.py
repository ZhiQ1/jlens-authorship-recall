"""Stage 13 p0why-probe analysis (EXPLORATORY; new file 2026-12-02). Implements
381_stage13/summary_p0why/probe_rules_written_before_data.md (sha256 085ab282...; written before any real data).
Reads raw/p0ps_resid/shard_*.npz; ridge probes residual -> mean input embedding of the first author's full name, per layer x
position, fitted on true-title rows of the training team folds, scored on held-out rows (true / false_0 / delete) by ranking the
true author among 50 candidates (set i random, set ii same given name). Team bootstrap 2,000 (a18b_common.Boot).
  python p0ps_probe.py [--root DIR] [--out DIR] [--tiny]
"""
import argparse, json, os, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A

RULES = A.R13 / 'summary_p0why/probe_rules_written_before_data.md'
RULES_SHA = '085ab282e9c78c4a38a50f6779ea25d65c2afd61af90859f327a7bc5ab293b14'
ALPHAS = 10.0 ** np.arange(1, 7.01, 0.5); NC = 50; SEED = 20261202
CH_TOP1 = 1 / NC; CH_MRR = float(np.mean(1 / np.arange(1, NC + 1)))
HEAD_L = list(range(44, 63))


def log(*x): A.log('p0ps_probe', *x)


def load(root):
    fs = sorted(Path(root).glob('shard_*.npz')); parts = [dict(np.load(f)) for f in fs]
    d = {k: np.concatenate([p[k] for p in parts]) for k in ('paper_id', 'resid', 'gold_logit', 'rank_final', 'a1', 'sfi')}
    d['layers'] = parts[0]['layers'].tolist(); d['conds'] = parts[0]['conds'].tolist(); d['n_shards'] = len(fs)
    d['checks'] = [json.loads(str(p['meta'])).get('check', {}) for p in parts]
    return d


def embed_rows(ids, tiny, d):
    ids = sorted(set(ids))
    if tiny:
        rng = np.random.default_rng(5); E = rng.standard_normal((max(ids) + 1, d)).astype(np.float32)
        return {t: E[t] for t in ids}
    import torch
    from safetensors import safe_open
    snap = sorted(Path('/scratch/zhang.zhiqi2/hf/hub/models--Qwen--Qwen3-32B/snapshots').glob('9216db5781bf21249d130ec9da846c4624c16137'))[0]
    idx = json.loads((snap / 'model.safetensors.index.json').read_text())['weight_map']['model.embed_tokens.weight']
    with safe_open(str(snap / idx), framework='pt') as f:
        sl = f.get_slice('model.embed_tokens.weight')
        E = {t: sl[t:t + 1].float().numpy()[0] for t in ids}
    return E


def cohort_first_authors():
    """{paper_id: (token tuple, given-prefix tuple)} for cohort first authors with surname_first at index >= 1."""
    import pandas as pd
    nt = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'token_id', 'role'])
    nt = nt[nt.author_index == 0].sort_values(['paper_id', 'token_index'])
    out = {}
    for pid, g in nt.groupby('paper_id', sort=False):
        r = g.role.tolist(); t = tuple(int(x) for x in g.token_id)
        if 'surname_first' not in r: continue
        s = r.index('surname_first')
        if s < 1: continue
        out[pid] = (t, t[:s])
    return out


def ridge_fit_predict(Xtr, Ytr, Xte_list, alpha):
    mu = Xtr.mean(0); sd = Xtr.std(0); sd = np.maximum(sd, 1e-3)
    Z = (Xtr - mu) / sd; ym = Ytr.mean(0); Yc = Ytr - ym
    U, s, Vt = np.linalg.svd(Z, full_matrices=False)
    UtY = U.T @ Yc
    outs = []
    for a in np.atleast_1d(alpha):
        Wd = (s / (s ** 2 + a))[:, None] * UtY                       # [k, dy]; W = Vt.T @ Wd
        outs.append([(((X - mu) / sd) @ Vt.T) @ Wd + ym for X in Xte_list])
    return outs, ym


def choose_alpha(Xtr, Ytr, ftr):
    err = np.zeros(len(ALPHAS))
    for f in np.unique(ftr):
        i, o = ftr != f, ftr == f
        preds, _ = ridge_fit_predict(Xtr[i], Ytr[i], [Xtr[o]], ALPHAS)
        err += np.array([((p[0] - Ytr[o]) ** 2).sum() for p in preds])
    return float(ALPHAS[int(np.argmin(err))])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root', default=str(A.R13 / 'raw/p0ps_resid'))
    ap.add_argument('--out', default=str(A.R13 / 'summary_p0why')); ap.add_argument('--tiny', action='store_true')
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); t0 = time.monotonic()
    rs = A.sha(RULES); assert rs == RULES_SHA, f'rules file changed {rs}'
    import pandas as pd
    D = load(a.root); pids = D['paper_id']; N = len(pids); Ls = D['layers']; conds = D['conds']
    log('papers', N, 'shards', D['n_shards'], 'layers', Ls[0], '-', Ls[-1])
    # ---- folds + teams (same call as Boot)
    c13 = A.load_mod(A.H / '13_stage13/stage13_cpu.py', 'c13_p0ps')
    P = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id']); folds_all, _ = c13.group_folds(P.paper_id.to_numpy())
    fold = pd.Series(np.asarray(folds_all), index=P.paper_id.to_numpy()).loc[pids].to_numpy()
    smp = A.sample(); grp = dict(zip(smp.paper_id, smp.group)); G_ = np.array([grp[p] for p in pids])
    log('fold sizes', dict(zip(*np.unique(fold, return_counts=True))), 'groups', dict(zip(*np.unique(G_, return_counts=True))))
    # ---- names and targets
    CA = cohort_first_authors()
    a1 = [tuple(json.loads(x)) for x in D['a1']]; sfi = D['sfi']
    chk = dict(a1_eq_cohort=float(np.mean([CA.get(p, (None,))[0] == t for p, t in zip(pids, a1)])))
    if chk['a1_eq_cohort'] < 0.99: log('WARN a1 vs cohort tokens', chk['a1_eq_cohort'])
    E = embed_rows([t for v in CA.values() for t in v[0]] + [t for x in a1 for t in x], a.tiny, D['resid'].shape[-1])
    def tgt(t): return np.mean([E[x] for x in t], 0)
    # ---- candidate sets (per paper; fixed across layers / positions / conditions)
    rng = np.random.default_rng(SEED)
    cand = {'i': [], 'ii': []}; fill = []; fold_of = dict(zip(pids, fold)); POOL = {}
    for f in np.unique(fold):
        train_names = {a1[j] for j in range(N) if fold[j] != f}
        pg = {}
        for q, (t, g) in CA.items():
            if (q not in fold_of or fold_of[q] == f) and t not in train_names: pg.setdefault(t, g)
        POOL[f] = (train_names, sorted(pg.items()))
    for n_, p in enumerate(pids):
        f = fold[n_]; train_names, pool = POOL[f]; true = a1[n_]; bad = train_names | {true}
        loc = sorted({a1[j] for j in range(N) if fold[j] == f and j != n_} - bad)
        ci = [loc[k] for k in rng.choice(len(loc), min(NC - 1, len(loc)), replace=False)]
        giv = true[:sfi[n_]]; pool = [(t, g) for t, g in pool if t != true]
        sel = []; got = []
        for lvl in ([t for t, g in pool if g == giv], [t for t, g in pool if t[0] == true[0]], [t for t, g in pool]):
            ss = set(sel); rest = [t for t in lvl if t not in ss]
            k = min(NC - 1 - len(sel), len(rest))
            if k > 0: sel += [rest[j] for j in rng.choice(len(rest), k, replace=False)]
            got.append(len(sel))
        fill.append(got); cand['i'].append(ci); cand['ii'].append(sel)
    fill = np.array(fill)
    chk.update(set_i_min_n=int(min(len(c) for c in cand['i'])), set_ii_min_n=int(min(len(c) for c in cand['ii'])),
               set_ii_share_same_given_mean=float(fill[:, 0].mean() / (NC - 1)), set_ii_share_le_same_first_tok_mean=float(fill[:, 1].mean() / (NC - 1)),
               set_ii_papers_full_same_given=float((fill[:, 0] >= NC - 1).mean()))
    log('candidate checks', json.dumps(chk))
    Y = np.stack([tgt(t) for t in a1])
    CV = {s: [np.stack([tgt(t) for t in [a1[n_]] + cand[s][n_]]) for n_ in range(N)] for s in cand}   # row 0 = true
    # ---- probes
    R = np.zeros((len(Ls), 2, len(conds), 2, 2, N))   # layer, pos, cond, set(i, ii), metric(top1, rr), paper
    alph = np.zeros((len(Ls), 2, 5)); ti = conds.index('true'); MC = {}   # ym = training-fold target mean, same for all layers
    for li, l in enumerate(Ls):
        for pi in range(2):
            X = D['resid'][:, :, pi, li].astype(np.float32)                      # [N, cond, d]
            for fi, f in enumerate(np.unique(fold)):
                tr, te = fold != f, fold == f
                al = choose_alpha(X[tr, ti], Y[tr], fold[tr]); alph[li, pi, fi] = al
                preds, ym = ridge_fit_predict(X[tr, ti], Y[tr], [X[te, c] for c in range(len(conds))], al)
                idx = np.where(te)[0]
                for c in range(len(conds)):
                    pr = preds[0][c] - ym; pr /= np.linalg.norm(pr, axis=1, keepdims=True) + 1e-12
                    for si, s in enumerate(('i', 'ii')):
                        for r_, n_ in enumerate(idx):
                            if (s, n_) not in MC:
                                M = CV[s][n_] - ym; MC[(s, n_)] = M / (np.linalg.norm(M, axis=1, keepdims=True) + 1e-12)
                            M = MC[(s, n_)]
                            sc = M @ pr[r_]; rk = 1 + (sc[1:] > sc[0]).sum()
                            R[li, pi, c, si, 0, n_] = rk == 1; R[li, pi, c, si, 1, n_] = 1.0 / rk
        log(f'layer {l} done {time.monotonic() - t0:.0f}s alpha', alph[li].tolist())
    np.savez(out / 'probe_perpaper.npz', R=R, paper_id=pids, layers=np.array(Ls), conds=np.array(conds), group=G_, fold=fold, alpha=alph)
    # ---- statistics
    B = A.Boot(nb=2000, seed=18); T, Cn = G_ == 'target', G_ == 'control'
    rows = []; BOOT = {}
    def put(key, est, b):
        lo, hi = A.Boot.ci(b); BOOT[key] = (est, b)
        rows.append(dict(zip(('layer', 'pos', 'quant', 'set', 'metric', 'grp'), key), est=est, lo=lo, hi=hi))
    for li, l in enumerate(Ls):
        for si, s in enumerate(('i', 'ii')):
            for mi, mname in enumerate(('top1', 'mrr')):
                for pi, pn in enumerate(('P0', 'PS', 'PS-P0')):
                    def v(c):
                        if pi < 2: return R[li, pi, c, si, mi]
                        return R[li, 1, c, si, mi] - R[li, 0, c, si, mi]
                    qs = {cn: v(c) for c, cn in enumerate(conds)}
                    qs['TS'] = qs['true'] - qs['false_0']; qs['true-delete'] = qs['true'] - qs['delete']
                    for qn, vv in qs.items():
                        e, b = B.mean(pids[T], vv[T]); put((l, pn, qn, s, mname, 'target'), e, b)
                        e, b = B.mean(pids[Cn], vv[Cn]); put((l, pn, qn, s, mname, 'control'), e, b)
                        e, b, _ = B.tc(pids, vv, min_n=20); put((l, pn, qn, s, mname, 'T-C'), e, b)
    df = pd.DataFrame(rows); df.to_csv(out / 'probe_curves.csv', index=False)
    # ---- L* and L90
    def lstar(quant='TS', s='ii', m='mrr', g='target', sign=1):
        ok = []
        for l in HEAD_L:
            lo, hi = A.Boot.ci(sign * BOOT[(l, 'PS-P0', quant, s, m, g)][1]); ok.append(lo > 0)
        for i in range(len(HEAD_L)):
            if all(ok[i:]): return HEAD_L[i]
        return None
    def l90(pos, quant, s='ii', m='mrr', g='target', chance=0.0):
        e = np.array([BOOT[(l, pos, quant, s, m, g)][0] - chance for l in HEAD_L]); mx = e.max()
        return None if mx <= 0 else HEAD_L[int(np.argmax(e >= 0.9 * mx))]
    res = dict(rules_sha256=rs, n=N, n_target=int(T.sum()), n_control=int(Cn.sum()), checks=chk, alpha_median=float(np.median(alph)),
               alpha_range=[float(alph.min()), float(alph.max())], gpu_checks=D['checks'],
               Lstar_headline=lstar(),
               Lstar_secondary=dict(top1=lstar(m='top1'), set_i=lstar(s='i'), control=lstar(g='control'), T_minus_C=lstar(g='T-C'),
                                    true_condition=lstar(quant='true'), true_condition_set_i=lstar(quant='true', s='i')),
               P0_ahead_layers=[l for l in HEAD_L if A.Boot.ci(-BOOT[(l, 'PS-P0', 'TS', 'ii', 'mrr', 'target')][1])[0] > 0],
               L90=dict(TS_P0=l90('P0', 'TS'), TS_PS=l90('PS', 'TS'), true_P0=l90('P0', 'true', chance=CH_MRR), true_PS=l90('PS', 'true', chance=CH_MRR)))
    # R0: TS CI includes 0 at every head layer at both positions
    sig = {pn: [l for l in HEAD_L if A.Boot.ci(BOOT[(l, pn, 'TS', 'ii', 'mrr', 'target')][1])[0] > 0] for pn in ('P0', 'PS')}
    res['TS_sig_layers'] = sig
    ls = res['Lstar_headline']; p0a = res['P0_ahead_layers']
    run3 = any(all(l + k in p0a for k in range(3)) for l in HEAD_L)
    if not sig['P0'] and not sig['PS']: verdict = 'R0 inconclusive (probe insensitive)'
    elif ls is None: verdict = 'R4 never apart'
    elif ls >= 54: verdict = 'R1 late divergence'
    elif ls <= 48: verdict = 'R2 early divergence'
    else: verdict = 'R3 intermediate'
    if run3: verdict += ' + R5 P0 ahead at >= 3 consecutive layers'
    res['verdict'] = verdict
    (out / 'probe_results.json').write_text(json.dumps(res, indent=1, default=str))
    log('RESULT', json.dumps({k: res[k] for k in ('Lstar_headline', 'Lstar_secondary', 'L90', 'verdict', 'TS_sig_layers', 'P0_ahead_layers')}, default=str))
    # ---- plot
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.6))
    col = {'P0': '#2a6fdb', 'PS': '#d9480f'}
    def band(axx, pos, quant, g='target', s='ii', m='mrr', label=None, c=None, chance=0.0):
        sub = df[(df.pos == pos) & (df.quant == quant) & (df.set == s) & (df.metric == m) & (df.grp == g)].sort_values('layer')
        sub = sub[sub.layer <= 62]
        axx.fill_between(sub.layer, sub.lo - chance, sub.hi - chance, color=c, alpha=0.18, lw=0)
        axx.plot(sub.layer, sub.est - chance, '-o', color=c, ms=3.5, lw=1.8, label=label)
        xl, yl = sub.layer.iloc[-1], sub.est.iloc[-1] - chance
        axx.annotate(label, (xl, yl), xytext=(4, 0), textcoords='offset points', color=c, fontsize=9, va='center')
    for pn in ('P0', 'PS'): band(ax[0], pn, 'TS', label=pn, c=col[pn])
    ax[0].set_title('TS = MRR(true) − MRR(false_0), set ii, target'); ax[0].axhline(0, color='#888', lw=0.8)
    band(ax[1], 'PS-P0', 'TS', label='PS − P0', c='#5f3dc4'); ax[1].axhline(0, color='#888', lw=0.8)
    ax[1].set_title('D = TS(PS) − TS(P0), set ii, target')
    for pn in ('P0', 'PS'): band(ax[2], pn, 'true', label=pn, c=col[pn], chance=CH_MRR)
    ax[2].axhline(0, color='#888', lw=0.8); ax[2].set_title('true-title MRR − chance, set ii, target')
    for axx in ax:
        axx.set_xlabel('layer (block output)'); axx.set_xlim(43.5, 63.5); axx.spines[['top', 'right']].set_visible(False)
        if ls is not None:
            axx.axvline(ls, color='#c92a2a', ls='--', lw=1); axx.text(ls + 0.2, axx.get_ylim()[1] * 0.92, f'L* = L{ls}', color='#c92a2a', fontsize=9)
    fig.text(0.5, -0.02, f'n = {int(T.sum())} target papers; team bootstrap 2,000, 95% CI bands; 50 candidates (chance MRR {CH_MRR:.3f}); '
             f'probe fitted on true-title rows, 5 team folds. EXPLORATORY.', ha='center', fontsize=8.5, color='#555')
    fig.tight_layout(); fig.savefig(out / 'probe_curves.png', dpi=150, bbox_inches='tight')
    log('done', round(time.monotonic() - t0), 's')


if __name__ == '__main__':
    main()
