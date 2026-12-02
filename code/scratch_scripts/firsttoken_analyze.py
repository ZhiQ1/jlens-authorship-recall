"""Stage 13 first-token analysis, CPU part (EXPLORATORY, post hoc; new file 2026-12-02).
Reads raw/firsttoken/shard_*.npz (firsttoken_fwd.py). Writes 381_stage13/summary_firsttoken/.

  step1   ranks of the true first token in the full vocab and within C, margins, flatness, top-competitor categories
  step2   prior subtraction (per-paper deleted-title prior; frequency prior) and decoding-time correction (2-fold team CV)
Team bootstrap (archived author teams, 2,000 draws) via a18b_common.Boot.
"""
import argparse, collections, glob, json, os, sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A

J = Path('/scratch/zhang.zhiqi2/jlens')
RAW = Path(os.environ.get('FT_ROOT', J / '381_stage13/raw/firsttoken'))
OUT = Path(os.environ.get('FT_SUM', J / '381_stage13/summary_firsttoken'))
NB = int(os.environ.get('FT_NB', 2000))
N_MIN = 5   # variant C_N: tokens that start a name for >= N_MIN cohort authors


def load():
    fs = sorted(glob.glob(str(RAW / 'shard_*.npz')))
    parts = [dict(np.load(f, allow_pickle=False)) for f in fs]
    d = {k: np.concatenate([p[k] for p in parts]) for k in parts[0] if k not in ('meta', 'cand_ids')}
    d['cand_ids'] = parts[0]['cand_ids']
    return d, len(fs)


def meta():
    R = A.R10 / 'cohort'
    P = pd.read_parquet(R / 'papers.parquet', columns=['paper_id', 'group_tight', 'citation_bin', 'field', 'recall_level']).set_index('paper_id')
    nt = pd.read_parquet(R / 'name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'token_id', 'role'])
    f = nt[nt.token_index == 0]
    sf = nt[nt.role == 'surname_first']
    used = pd.read_csv(J / '391_groups/papers_used.csv').set_index('paper_id')
    smp = set(pd.read_parquet(A.CFG / 'sample600.parquet').paper_id)
    return P, f, sf, used, smp


def tokdec():
    import transformers
    s10 = A.s11().s10
    tok = s10.tokenizer()
    return lambda i: tok.decode([int(i)])


# ------------------------------------------------------------------ bootstrap helpers
def wquant(W, v, q):
    """per-draw weighted quantile of v (W: [B, n] counts)."""
    o = np.argsort(v, kind='stable'); v = v[o]; W = W[:, o]
    c = np.cumsum(W, 1); tot = c[:, -1:]
    idx = (c >= q * tot).argmax(1)
    return v[idx]


def summ(boot, pids, v, kind='mean'):
    pids = np.asarray(pids); v = np.asarray(v, float); ok = np.isfinite(v); pids, v = pids[ok], v[ok]
    if len(v) == 0: return np.nan, np.nan, np.nan, np.full(NB, np.nan)
    if kind == 'mean':
        e, b = boot.mean(pids, v)
    else:
        q = dict(median=0.5, q25=0.25, q75=0.75)[kind]
        e = float(np.quantile(v, q, method='inverted_cdf')); b = wquant(boot.W(pids), v, q)
    lo, hi = A.Boot.ci(b)
    return e, lo, hi, b


# ------------------------------------------------------------------ per-paper table (step 1)
def per_paper(d, cond, P, f, sf, dec=None):
    sel = d['cond'] == cond
    pid = d['paper_id'][sel]; cl = d['cand_logits'][sel].astype(np.float64); cand = d['cand_ids']
    gid = d['gold_id'][sel]; gv = d['gold_logit'][sel].astype(np.float64)
    pos = {int(t): j for j, t in enumerate(cand)}
    gj = np.array([pos[int(g)] for g in gid])
    n, K = cl.shape
    rankC = (cl > gv[:, None]).sum(1) + 1
    # frequency of each candidate as an author first token (all author positions)
    cnt = collections.Counter(f.token_id.astype(int)); freq = np.array([cnt[int(t)] for t in cand], float)
    inN = freq >= N_MIN
    rankCN = np.where(inN[gj], (cl[:, inN] > gv[:, None]).sum(1) + 1, np.nan)
    # restricted softmax over C
    m = cl.max(1, keepdims=True); e = np.exp(cl - m); Z = e.sum(1); p = e / Z[:, None]
    H = -(p * np.log(np.clip(p, 1e-300, None))).sum(1)
    lseC = (np.log(Z) + m[:, 0])
    pg = p[np.arange(n), gj]
    # competitor = best C token other than the gold
    cm = cl.copy(); cm[np.arange(n), gj] = -np.inf; cj = cm.argmax(1); comp_v = cm[np.arange(n), cj]
    margin = gv - comp_v
    # top-2 margin among C and p_top1 (flatness)
    srt = -np.sort(-cl, 1)
    df = pd.DataFrame(dict(paper_id=pid, gold_id=gid, rank_full=d['gold_rank'][sel], rankC=rankC, rankCN=rankCN,
                           margin=margin, comp_id=cand[cj], H=H, Hn=H / np.log(K), effN=np.exp(H), pgold_C=pg,
                           p_top1_C=p.max(1), top12_gap=srt[:, 0] - srt[:, 1], massC=np.exp(lseC - d['lse'][sel]),
                           gold_logit=gv, top1_full=d['top_ids'][sel][:, 0]))
    df = df.set_index('paper_id')
    df['group'] = P.group_tight.reindex(df.index).to_numpy()
    df['bin'] = P.citation_bin.reindex(df.index).to_numpy()
    df['field'] = P.field.reindex(df.index).to_numpy()
    return df, freq, cl, gj


def categorise(df, freq, cand, f, sf, P, dec):
    """category of the top competitor in C (best non-gold C token), and of the full-vocab top-1 when it is not the gold."""
    co = f[f.author_index > 0].groupby('paper_id').token_id.apply(lambda s: set(int(x) for x in s)).to_dict()
    sfa = sf[sf.author_index == 0].set_index('paper_id').token_id.to_dict()
    fm = f.merge(P[['field']], left_on='paper_id', right_index=True)
    field_toks = fm.groupby('field').token_id.apply(lambda s: set(int(x) for x in s)).to_dict()
    fr = dict(zip(cand.astype(int), freq))
    top20 = set(int(t) for t, _ in collections.Counter(f.token_id.astype(int)).most_common(20))
    candset = set(cand.astype(int))
    txt = {}
    def T(i):
        if i not in txt: txt[i] = dec(i)
        return txt[i]
    def is_initial(i):
        s = T(i).strip(); return len(s) == 1 and s.isalpha() and s.isupper()
    def cat(pid, g, c, field):
        g, c = int(g), int(c)
        if c not in candset:
            s = T(c).strip()
            if not s or not any(ch.isalpha() for ch in s): return 'non-name: punctuation/space'
            return 'non-name: other word'
        if c in co.get(pid, ()): return 'co-author first token'
        if c == sfa.get(pid): return 'own first author surname token'
        gs, cs = T(g).strip(), T(c).strip()
        if is_initial(c):
            if gs and cs and gs[0] == cs[0]: return 'initial of the gold given name'
            return 'another initial'
        if gs and cs and gs[0] == cs[0]: return 'name token with the gold first letter'
        if fr.get(c, 0) >= 20: return 'common given-name token (>=20 cohort authors)'
        if c in field_toks.get(field, ()): return 'rarer cohort name token, same field'
        return 'rarer cohort name token, other field'
    df = df.copy()
    df['comp_cat'] = [cat(p, g, c, fl) for p, g, c, fl in zip(df.index, df.gold_id, df.comp_id, df.field)]
    df['comp_is_top20'] = [int(c) in top20 for c in df.comp_id]
    df['gold_is_initial'] = [is_initial(int(g)) for g in df.gold_id]
    df['top1full_cat'] = [('gold' if int(t) == int(g) else cat(p, g, t, fl)) for p, g, t, fl in zip(df.index, df.gold_id, df.top1_full, df.field)]
    df['comp_text'] = [T(int(c)) for c in df.comp_id]; df['gold_text'] = [T(int(g)) for g in df.gold_id]
    df['top1_text'] = [T(int(t)) for t in df.top1_full]
    return df


def rank_rows(boot, df, label, col):
    rows = []
    for grp in ('target', 'control'):
        s = df[df.group == grp]; pids = s.index.to_numpy(); v = s[col].to_numpy(float)
        r = dict(set=label, metric=col, group=grp, n=int(np.isfinite(v).sum()))
        for k in ('median', 'q25', 'q75'):
            e, lo, hi, _ = summ(boot, pids, v, k); r[k] = e; r[k + '_ci'] = f'[{lo:g}, {hi:g}]'
        for t in (1, 3, 10):
            e, lo, hi, _ = summ(boot, pids, (v <= t).astype(float) * np.where(np.isfinite(v), 1, np.nan)); r[f'top{t}'] = e; r[f'top{t}_ci'] = f'[{lo:.3f}, {hi:.3f}]'
        rows.append(r)
    for t in (1, 3, 10):
        v = (df[col].to_numpy(float) <= t).astype(float) * np.where(np.isfinite(df[col].to_numpy(float)), 1, np.nan)
        e, b, nb = boot.tc(df.index.to_numpy(), v); lo, hi = A.Boot.ci(b)
        rows.append(dict(set=label, metric=col, group=f'T-C within bin top{t}', n=nb, median=e, median_ci=f'[{lo:.3f}, {hi:.3f}]'))
    v = np.log10(df[col].to_numpy(float)); e, b, nb = boot.tc(df.index.to_numpy(), v); lo, hi = A.Boot.ci(b)
    rows.append(dict(set=label, metric=col, group='T-C within bin mean log10 rank', n=nb, median=e, median_ci=f'[{lo:.3f}, {hi:.3f}]'))
    return rows


def cont_rows(boot, df, label, cols):
    rows = []
    for c in cols:
        for grp in ('target', 'control'):
            s = df[df.group == grp]; pids = s.index.to_numpy(); v = s[c].to_numpy(float)
            em, lom, him, _ = summ(boot, pids, v, 'mean'); ed, lod, hid, _ = summ(boot, pids, v, 'median')
            rows.append(dict(set=label, metric=c, group=grp, n=len(v), mean=em, mean_ci=f'[{lom:.3f}, {him:.3f}]', median=ed, median_ci=f'[{lod:.3f}, {hid:.3f}]'))
        e, b, nb = boot.tc(df.index.to_numpy(), df[c].to_numpy(float)); lo, hi = A.Boot.ci(b)
        rows.append(dict(set=label, metric=c, group='T-C within bin (mean)', n=nb, mean=e, mean_ci=f'[{lo:.3f}, {hi:.3f}]'))
    return rows


def cat_rows(boot, df, label, col, mask=None):
    rows = []
    s0 = df if mask is None else df[mask]
    cats = sorted(s0[col].unique())
    for grp in ('target', 'control'):
        s = s0[s0.group == grp]; pids = s.index.to_numpy()
        for c in cats:
            e, lo, hi, _ = summ(boot, pids, (s[col] == c).to_numpy(float))
            rows.append(dict(set=label, variable=col, group=grp, n=len(s), category=c, share=e, ci=f'[{lo:.3f}, {hi:.3f}]'))
    return rows


def md(df):
    df = df.copy()
    for c in df.columns:
        if df[c].dtype.kind == 'f': df[c] = df[c].map(lambda x: '' if not np.isfinite(x) else (f'{x:.3f}' if abs(x) < 100 else f'{x:.0f}'))
    return '| ' + ' | '.join(map(str, df.columns)) + ' |\n|' + '---|' * len(df.columns) + '\n' + '\n'.join('| ' + ' | '.join(map(str, r)) + ' |' for r in df.astype(str).values)


def subsets(df, used, smp):
    g = used.grp.reindex(df.index)
    fw = used.first_written.reindex(df.index)
    out = {'all target vs control': df,
           'R0 groups A vs B (first author unwritten)': df[(g.isin(['A', 'B'])) & (fw == False)].assign(group=lambda x: np.where(used.grp.reindex(x.index) == 'A', 'target', 'control')),
           '600 sample': df[df.index.isin(smp)]}
    return out


def step1(a):
    OUT.mkdir(parents=True, exist_ok=True)
    d, nsh = load(); P, f, sf, used, smp = meta(); dec = tokdec(); boot = A.Boot(nb=NB, seed=20261202)
    res = {}; lines = []
    for cond in ('true', 'delete', 'false_0'):
        df, freq, cl, gj = per_paper(d, cond, P, f, sf)
        df = categorise(df, freq, d['cand_ids'], f, sf, P, dec)
        df.to_parquet(OUT / f'per_paper_{cond}.parquet')
        res[cond] = df
    np.save(OUT / 'cand_freq.npy', freq)
    R, Cn, Ca = [], [], []
    for cond in ('true', 'delete', 'false_0'):
        for lab, s in subsets(res[cond], used, smp).items():
            if cond != 'true' and lab != 'all target vs control': continue
            s = s[s.group.isin(['target', 'control'])]
            L = f'{cond} / {lab}'
            R += rank_rows(boot, s, L, 'rank_full') + rank_rows(boot, s, L, 'rankC') + rank_rows(boot, s, L, 'rankCN')
            Cn += cont_rows(boot, s, L, ['margin', 'Hn', 'effN', 'pgold_C', 'p_top1_C', 'massC'])
            if cond == 'true':
                Ca += cat_rows(boot, s, L, 'comp_cat') + cat_rows(boot, s, L, 'top1full_cat', mask=(s.rank_full > 1))
                Ca += cat_rows(boot, s, L + ' / gold rank 2-5 (decode-gap T3 definition)', 'top1full_cat', mask=(s.rank_full >= 2) & (s.rank_full <= 5))
                for fmt_ in (True, False):
                    ss = s[s.gold_is_initial == fmt_]; L2 = L + (' / gold = initial' if fmt_ else ' / gold = given-name token')
                    R += rank_rows(boot, ss, L2, 'rankC'); Cn += cont_rows(boot, ss, L2, ['margin', 'Hn'])
                    Ca += cat_rows(boot, ss, L2, 'comp_cat')
    R, Cn, Ca = pd.DataFrame(R), pd.DataFrame(Cn), pd.DataFrame(Ca)
    R.to_csv(OUT / 'step1_ranks.csv', index=False); Cn.to_csv(OUT / 'step1_margin_flatness.csv', index=False); Ca.to_csv(OUT / 'step1_competitors.csv', index=False)
    # top competitor tokens (text) for target, true
    t = res['true']; tt = t[(t.group == 'target') & (t.rankC > 1)]
    tw = tt.comp_text.value_counts().head(30).rename_axis('competitor').reset_index(name='n_target')
    tw.to_csv(OUT / 'step1_top_competitor_tokens_target.csv', index=False)
    js = dict(n_shards=nsh, K=int(len(d['cand_ids'])), K_N=int((freq >= N_MIN).sum()), N_MIN=N_MIN,
              n_rows=int(len(d['paper_id'])), nb=NB)
    json.dump(js, open(OUT / 'step1_meta.json', 'w'), indent=1)
    with open(OUT / 'step1_tables.md', 'w') as fh:
        fh.write(f'# Step 1 tables (EXPLORATORY)\n\n{json.dumps(js)}\n\n## Ranks\n\n' + md(R) + '\n\n## Margin / flatness\n\n' + md(Cn) +
                 '\n\n## Competitor categories\n\n' + md(Ca) + '\n\n## Top competitor tokens (target, true, gold not rank 1 in C)\n\n' + md(tw) + '\n')
    print('step1 written', OUT)


# ------------------------------------------------------------------ step 2
def step2(a):
    d, nsh = load(); P, f, sf, used, smp = meta(); boot = A.Boot(nb=NB, seed=20261202)
    cand = d['cand_ids']; pos = {int(t): j for j, t in enumerate(cand)}
    def block(cond):
        sel = d['cond'] == cond; o = np.argsort(d['paper_id'][sel])
        return d['paper_id'][sel][o], d['cand_logits'][sel][o].astype(np.float64), d['gold_id'][sel][o]
    pid, LT, gid = block('true'); pid2, LD, _ = block('delete'); pid3, LF, _ = block('false_0')
    assert (pid == pid2).all() and (pid == pid3).all()
    n = len(pid); gj = np.array([pos[int(g)] for g in gid])
    def lsm(x): m = x.max(1, keepdims=True); return x - m - np.log(np.exp(x - m).sum(1, keepdims=True))
    lpT, lpD, lpF = lsm(LT), lsm(LD), lsm(LF)
    freq = np.load(OUT / 'cand_freq.npy'); lfreq = np.log((freq + 0.5) / (freq + 0.5).sum())
    gpri = lpD.mean(0)  # global (cohort-mean) deleted-title prior
    def rk(S):
        g = S[np.arange(n), gj]; r = (S > g[:, None]).sum(1) + 1
        Sm = S.copy(); Sm[np.arange(n), gj] = -np.inf; return r, g - Sm.max(1)
    scores = {'raw (true title)': lpT, 'true - per-paper deleted-title prior': lpT - lpD, 'true - cohort-mean deleted-title prior': lpT - gpri,
              'true - log frequency prior': lpT - lfreq, 'true - 0.5 x per-paper deleted prior': lpT - 0.5 * lpD,
              'reference: true - false_0': lpT - lpF, 'reference: deleted prior alone': lpD, 'reference: frequency prior alone': np.tile(lfreq, (n, 1))}
    grp = P.group_tight.reindex(pid).to_numpy()
    df0 = pd.DataFrame(index=pid); df0['group'] = grp
    rows = []; per = {}
    for name, S in scores.items():
        r, mg = rk(S); per[name] = r
        df = df0.copy(); df['r'] = r; df['mg'] = mg; df = df[df.group.isin(['target', 'control'])]
        for g_ in ('target', 'control'):
            s = df[df.group == g_]; ids = s.index.to_numpy(); v = s.r.to_numpy(float)
            row = dict(score=name, group=g_, n=len(s))
            e, lo, hi, _ = summ(boot, ids, v, 'median'); row['median_rankC'] = e; row['median_ci'] = f'[{lo:g}, {hi:g}]'
            for t in (1, 2, 3, 10):
                e, lo, hi, _ = summ(boot, ids, (v <= t).astype(float)); row[f'share_le{t}'] = e; row[f'le{t}_ci'] = f'[{lo:.3f}, {hi:.3f}]'
            e, lo, hi, _ = summ(boot, ids, s.mg.to_numpy(float), 'median'); row['median_margin'] = e; row['margin_ci'] = f'[{lo:.2f}, {hi:.2f}]'
            rows.append(row)
        e, b, nb = boot.tc(df.index.to_numpy(), (df.r <= 2).to_numpy(float)); lo, hi = A.Boot.ci(b)
        rows.append(dict(score=name, group='T-C within bin share<=2', n=nb, share_le2=e, le2_ci=f'[{lo:.3f}, {hi:.3f}]'))
    R = pd.DataFrame(rows); R.to_csv(OUT / 'step2_prior_subtraction.csv', index=False)
    pd.DataFrame(per, index=pid).assign(group=grp).to_parquet(OUT / 'step2_per_paper_ranks.parquet')
    # decoding-time correction: score - alpha * per-paper prior, alpha by 2-fold team CV (maximise greedy-in-C accuracy on all papers)
    team = boot.team.reindex(pid).to_numpy(); rng = np.random.default_rng(20261202); ut = np.unique(team)
    fold_of = dict(zip(ut, rng.integers(0, 2, len(ut)))); fold = np.array([fold_of[t] for t in team])
    alphas = np.round(np.arange(0, 1.51, 0.05), 2)
    def acc_in_C(al, idx, prior): S = lpT[idx] - al * prior[idx]; return (S.argmax(1) == gj[idx])
    sel = d['cond'] == 'true'; o = np.argsort(d['paper_id'][sel])
    out = []
    for prior_name, prior in (('per-paper deleted prior', lpD), ('frequency prior', np.tile(lfreq, (n, 1)))):
        chosen = np.zeros(n); pred_inC = np.zeros(n, bool)
        for k in (0, 1):
            tr, te = np.where(fold != k)[0], np.where(fold == k)[0]
            accs = [acc_in_C(al, tr, prior).mean() for al in alphas]; al = alphas[int(np.argmax(accs))]; chosen[te] = al
            S = lpT[te] - al * prior[te]; am = S.argmax(1)
            pred_inC[te] = am == gj[te]
        base_inC = lpT.argmax(1) == gj
        base_full = (d['gold_rank'][sel][o] == 1)
        df = df0.copy(); df['base_inC'] = base_inC; df['corr_inC'] = pred_inC; df['base_full'] = base_full; df['alpha'] = chosen
        df = df[df.group.isin(['target', 'control'])]
        for g_ in ('target', 'control'):
            s = df[df.group == g_]; ids = s.index.to_numpy()
            r = dict(prior=prior_name, group=g_, n=len(s), alpha_fold_values=sorted(set(s.alpha)))
            for c in ('base_full', 'base_inC', 'corr_inC'):
                e, lo, hi, _ = summ(boot, ids, s[c].to_numpy(float)); r[c] = e; r[c + '_ci'] = f'[{lo:.3f}, {hi:.3f}]'
            e, lo, hi, _ = summ(boot, ids, (s.corr_inC.astype(float) - s.base_inC.astype(float)).to_numpy()); r['corr-base_inC'] = e; r['diff_ci'] = f'[{lo:.3f}, {hi:.3f}]'
            out.append(r)
        e, b, nb = boot.tc(df.index.to_numpy(), (df.corr_inC.astype(float) - df.base_inC.astype(float)).to_numpy()); lo, hi = A.Boot.ci(b)
        out.append(dict(prior=prior_name, group='T-C within bin (corr-base)', n=nb, **{'corr-base_inC': e, 'diff_ci': f'[{lo:.3f}, {hi:.3f}]'}))
    D = pd.DataFrame(out); D.to_csv(OUT / 'step2_decoding_correction.csv', index=False)
    with open(OUT / 'step2_tables.md', 'w') as fh:
        fh.write('# Step 2 tables (EXPLORATORY)\n\n## Prior subtraction (ranks within C)\n\n' + md(R) + '\n\n## Decoding-time correction (greedy first token within C; alpha by 2-fold team CV)\n\n' + md(D) + '\n')
    print('step2 written')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); a = ap.parse_args()
    {'step1': step1, 'step2': step2}[a.cmd](a)


if __name__ == '__main__':
    main()
