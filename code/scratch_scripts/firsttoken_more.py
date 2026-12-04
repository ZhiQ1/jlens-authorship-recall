"""Stage 13 first-token follow-ups, CPU analyses (EXPLORATORY, post hoc; new file 2026-12-02).
  allpos   E1-all / E2-all from raw/firsttoken_allpos/ (firsttoken_allpos.py)
  decode   E3-decode from raw/firsttoken_decode/ (firsttoken_decode.py)
  errors   E4-errors on greedy outputs: addendum-16 B F0 (groups A/B/C, true title, 1,500 papers) + E3 greedy (600 sample)
Writes 381_stage13/summary_firsttoken/{allpos,decode,errors}_*.csv + *_tables.md. Team bootstrap 2,000 (a18b_common.Boot).
"""
import argparse, collections, glob, json, os, re, sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A
from firsttoken_analyze import summ, md

J = Path('/scratch/zhang.zhiqi2/jlens')
OUT = Path(os.environ.get('FT_SUM', J / '381_stage13/summary_firsttoken'))
NB = int(os.environ.get('FT_NB', 2000))


def boot(): return A.Boot(nb=NB, seed=20261202)


def ci(e, lo, hi, d=3): return f'{e:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]' if np.isfinite(e) else ''


def tc(B, df, v):
    e, b, nb = B.tc(df.index.to_numpy(), np.asarray(v, float)); lo, hi = A.Boot.ci(b); return ci(e, lo, hi)


# ------------------------------------------------------------------ E1-all / E2-all
def load_allpos():
    root = Path(os.environ.get('FA_ROOT', J / '381_stage13/raw/firsttoken_allpos'))
    out = {}
    for c in ('T', 'D'):
        parts = []
        for f in sorted(glob.glob(str(root / 'shard_*.npz'))):
            z = np.load(f, allow_pickle=False)
            parts.append(pd.DataFrame({k[2:]: (list(z[k]) if z[k].ndim > 1 else z[k]) for k in z.files if k.startswith(c + '_')}))
        out[c] = pd.concat(parts, ignore_index=True)
    return out


def ptype(r):
    a, t, ro = r.author, r.tok, r.role
    if ro == 'sep': return f'separator after author {a + 1} (continue)' if a < 2 else 'separator after author >=3 (continue)'
    if ro == 'end': return 'end of list (stop)'
    if a > 2: return None
    if ro == 'tok0': return f'A{a + 1} first token'
    if a > 0: return None
    return {'given_cont': 'A1 given-name continuation', 'surname_first': 'A1 surname first token', 'surname_cont': 'A1 surname continuation',
            'punct': "A1 punctuation ('.' after initial etc.)", 'initial_first': 'A1 middle initial', 'given_first': 'A1 second given name',
            'particle_first': 'A1 particle'}.get(ro)


ORDER = ['A1 first token', 'A1 given-name continuation', "A1 punctuation ('.' after initial etc.)", 'A1 middle initial', 'A1 second given name',
         'A1 particle', 'A1 surname first token', 'A1 surname continuation', 'separator after author 1 (continue)', 'A2 first token',
         'separator after author 2 (continue)', 'A3 first token', 'separator after author >=3 (continue)', 'end of list (stop)']


def allpos(a):
    OUT.mkdir(parents=True, exist_ok=True); B = boot()
    P = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'group_tight'])
    grp = dict(zip(P.paper_id, P.group_tight))
    d = load_allpos(); T = d['T']; D = d['D']
    T['ptype'] = [ptype(r) for r in T.itertuples()]; D['ptype'] = [ptype(r) for r in D.itertuples()]
    T['group'] = T.paper_id.map(grp); D['group'] = D.paper_id.map(grp)
    key = ['paper_id', 'author', 'tok', 'role']
    T = T.merge(D[key + ['rank_full', 'rank_set']].rename(columns={'rank_full': 'D_rank_full', 'rank_set': 'D_rank_set'}), on=key, how='left')
    T = T[T.group.isin(['target', 'control']) & T.ptype.notna()]
    T['p_ok'] = np.where(T.role == 'end', T.p_stop > T.p_cont, np.where(T.role == 'sep', T.p_cont > T.p_stop, np.nan))
    T.drop(columns=[c for c in T.columns if c.startswith('top10')]).to_parquet(OUT / 'allpos_per_position.parquet')
    rows = []
    for pt in ORDER:
        s0 = T[T.ptype == pt]
        if not len(s0): continue
        # one value per paper: first occurrence of this position type (lowest author, tok)
        s0 = s0.sort_values(['paper_id', 'author', 'tok']).groupby('paper_id').head(1).set_index('paper_id')
        for g in ('target', 'control'):
            s = s0[s0.group == g]; ids = s.index.to_numpy()
            r = dict(position=pt, group=g, n=len(s))
            r['median rank full [CI]'] = ci(*summ(B, ids, s.rank_full.to_numpy(float), 'median')[:3], d=0)
            r['rank1 full'] = ci(*summ(B, ids, (s.rank_full == 1).to_numpy(float))[:3])
            r['median rank in set'] = ci(*summ(B, ids, s.rank_set.to_numpy(float), 'median')[:3], d=0)
            r['top3 in set'] = ci(*summ(B, ids, (s.rank_set <= 3).to_numpy(float))[:3])
            r['median margin'] = ci(*summ(B, ids, s.margin.to_numpy(float), 'median')[:3], d=2)
            r['mean Hn'] = ci(*summ(B, ids, s.Hn.to_numpy(float))[:3])
            r['mean p_gold (full)'] = ci(*summ(B, ids, np.exp(s.lp_full.to_numpy(float)))[:3])
            r['rank1 after prior subtraction'] = ci(*summ(B, ids, (s.rank_priorsub == 1).to_numpy(float))[:3])
            r['rank<=2 after prior subtraction'] = ci(*summ(B, ids, ((s.rank_priorsub >= 1) & (s.rank_priorsub <= 2)).to_numpy(float))[:3])
            r['rank1 after freq subtraction'] = ci(*summ(B, ids, (s.rank_freqsub == 1).to_numpy(float))[:3])
            r['rank1 full, deleted title'] = ci(*summ(B, ids, (s.D_rank_full == 1).to_numpy(float))[:3])
            if s.role.iloc[0] in ('sep', 'end') if len(s) else False:
                r['decision right (cont vs stop)'] = ci(*summ(B, ids, s.p_ok.to_numpy(float))[:3])
            rows.append(r)
        rows.append(dict(position=pt, group='T-C within bin', n='', **{'rank1 full': tc(B, s0, (s0.rank_full == 1)),
                         'rank1 after prior subtraction': tc(B, s0, (s0.rank_priorsub == 1)), 'mean p_gold (full)': tc(B, s0, np.exp(s0.lp_full))}))
    R = pd.DataFrame(rows).fillna(''); R.to_csv(OUT / 'allpos_by_position.csv', index=False)
    # where does the chain break (author 1, teacher forced): first A1 token not at full-vocab rank 1
    a1 = T[(T.author == 0) & (T.role != 'sep') & (T.role != 'end')].sort_values(['paper_id', 'tok'])
    br = []
    for p, g in a1.groupby('paper_id'):
        bad = g[g.rank_full > 1]
        br.append(dict(paper_id=p, group=g.group.iloc[0], n_tok=len(g), all_rank1=len(bad) == 0,
                       first_break=(bad.ptype.iloc[0] if len(bad) else 'none (all A1 tokens rank 1)'),
                       break_rank=(int(bad.rank_full.iloc[0]) if len(bad) else 1), n_break=len(bad),
                       rest_rank1_given_tok0=bool((g[g.tok > 0].rank_full == 1).all()),
                       rest_mean_rank1=float((g[g.tok > 0].rank_full == 1).mean()) if (g.tok > 0).any() else np.nan))
    br = pd.DataFrame(br).set_index('paper_id'); br.to_csv(OUT / 'allpos_chain_break_A1.csv')
    rows = []
    cats = br.first_break.value_counts().index.tolist()
    for g in ('target', 'control'):
        s = br[br.group == g]; ids = s.index.to_numpy()
        r = dict(group=g, n=len(s), **{'all A1 tokens rank 1': ci(*summ(B, ids, s.all_rank1.to_numpy(float))[:3]),
                                       'all tokens after the first at rank 1': ci(*summ(B, ids, s.rest_rank1_given_tok0.to_numpy(float))[:3]),
                                       'mean share of later A1 tokens at rank 1': ci(*summ(B, ids, s.rest_mean_rank1.to_numpy(float))[:3]),
                                       'mean # A1 tokens not rank 1': ci(*summ(B, ids, s.n_break.to_numpy(float))[:3], d=2)})
        for c in cats: r['first break: ' + c] = ci(*summ(B, ids, (s.first_break == c).to_numpy(float))[:3])
        rows.append(r)
    rows.append(dict(group='T-C within bin', **{'all A1 tokens rank 1': tc(B, br, br.all_rank1), 'all tokens after the first at rank 1': tc(B, br, br.rest_rank1_given_tok0)}))
    Bk = pd.DataFrame(rows).fillna(''); Bk.to_csv(OUT / 'allpos_chain_break_summary.csv', index=False)
    with open(OUT / 'allpos_tables.md', 'w') as fh:
        fh.write('# E1-all / E2-all tables (EXPLORATORY; teacher-forced chain " A1, A2, ..., An.")\n\n## By position (first occurrence per paper)\n\n'
                 + md(R) + '\n\n## Where the A1 chain breaks (teacher forced, full-vocab rank > 1)\n\n' + md(Bk.T.reset_index()) + '\n')
    print('allpos written')


# ------------------------------------------------------------------ E3-decode
def decode(a):
    B = boot(); root = Path(os.environ.get('FD_ROOT', J / '381_stage13/raw/firsttoken_decode'))
    d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(root / 'shard_*.parquet')))], ignore_index=True)
    agg = d.groupby(['paper_id', 'group', 'config']).agg(any_first_full=('first_full', 'max'), any_first_sur=('first_sur', 'max'),
                                                         any_first_full_pos1=('first_full_pos1', 'max'), any_any_full=('any_full', 'max'),
                                                         frac_first_full=('first_full', 'mean'), frac_first_sur=('first_sur', 'mean'),
                                                         nseq=('seq', 'count')).reset_index()
    agg.to_csv(OUT / 'decode_per_paper.csv', index=False)
    rows = []
    for cfg in ['greedy', 'beam5', 'beam10', 'sample_T0.7', 'sample_T1.0']:
        s0 = agg[agg.config == cfg].set_index('paper_id')
        if not len(s0): continue
        for g in ('target', 'control'):
            s = s0[s0.group == g]; ids = s.index.to_numpy()
            rows.append(dict(config=cfg, group=g, n=len(s), seqs=(int(s.nseq.iloc[0]) if len(s) else 0),
                             **{c: ci(*summ(B, ids, s[c].to_numpy(float))[:3]) for c in ['any_first_full', 'any_first_sur', 'any_first_full_pos1', 'any_any_full', 'frac_first_full']}))
        rows.append(dict(config=cfg, group='T-C within bin (bins >= 30/group rarely met in 600 sample -> raw diff)', n='',
                         any_first_full=tc(B, s0, s0.any_first_full)))
        # raw target - control difference (sample is 30 T + 30 C per bin, so the raw difference is already bin-balanced)
        it = s0.group == 'target'
        e, bt = B.mean(s0.index[it].to_numpy(), s0.any_first_full[it].to_numpy(float)); e2, bc = B.mean(s0.index[~it].to_numpy(), s0.any_first_full[~it].to_numpy(float))
        lo, hi = A.Boot.ci(bt - bc); rows.append(dict(config=cfg, group='T-C (raw, bin-balanced sample)', any_first_full=ci(e - e2, lo, hi)))
        e, bt = B.mean(s0.index[it].to_numpy(), s0.any_first_sur[it].to_numpy(float)); e2, bc = B.mean(s0.index[~it].to_numpy(), s0.any_first_sur[~it].to_numpy(float))
        lo, hi = A.Boot.ci(bt - bc); rows[-1]['any_first_sur'] = ci(e - e2, lo, hi)
    # paired gain over greedy
    g0 = agg[agg.config == 'greedy'].set_index('paper_id').any_first_full
    for cfg in ['beam5', 'beam10', 'sample_T0.7', 'sample_T1.0']:
        s0 = agg[agg.config == cfg].set_index('paper_id')
        if not len(s0): continue
        for g in ('target', 'control'):
            s = s0[s0.group == g]; ids = s.index.to_numpy(); v = s.any_first_full.astype(float) - g0.reindex(ids).astype(float)
            rows.append(dict(config=cfg + ' minus greedy', group=g, n=len(s), any_first_full=ci(*summ(B, ids, v.to_numpy())[:3])))
    R = pd.DataFrame(rows).fillna(''); R.to_csv(OUT / 'decode_summary.csv', index=False)
    open(OUT / 'decode_tables.md', 'w').write('# E3-decode (EXPLORATORY; 600 sample, true title)\n\n' + md(R) + '\n')
    print('decode written')


# ------------------------------------------------------------------ E4-errors
def errors(a):
    B = boot()
    M = A.load_mod(A.H / '14_groups/prereg16_a16.py', 'a16_fterr')
    tok = A.s11().s10.tokenizer()
    P = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'authors', 'group_tight', 'field']).set_index('paper_id')
    nt = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'token_id', 'role'])
    nt0 = nt[nt.author_index == 0].sort_values(['paper_id', 'token_index'])
    roles = nt0.groupby('paper_id').role.apply(list).to_dict(); tids = nt0.groupby('paper_id').token_id.apply(list).to_dict()
    # cohort author keys
    allauth = [(p, i, x) for p, s in P.authors.items() for i, x in enumerate(M.authors_of(s))]
    key_si = collections.Counter(); key_s = collections.Counter(); key_g = collections.Counter()
    for p, i, x in allauth:
        w = M.words(x)
        if len(w) >= 1: key_s[w[-1]] += 1
        if len(w) >= 2: key_si[(w[-1], w[0][0])] += 1; key_g[w[0]] += 1 if len(w[0]) > 1 else 0
    top_sur = set(s for s, _ in key_s.most_common(100)); top_given = set(s for s, _ in key_g.most_common(100))
    src = []
    g16 = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(J / '391_groups/raw/a16_B/gen_v2/shard_*.parquet')))])
    g16 = g16[g16.cond == 'F0']
    for r in g16.itertuples(): src.append(('a16 F0 greedy (groups A/B/C)', r.paper_id, r.grp, r.full_text))
    froot = J / '381_stage13/raw/firsttoken_decode'
    if list(froot.glob('shard_*.parquet')):
        e3 = pd.concat([pd.read_parquet(f) for f in sorted(froot.glob('shard_*.parquet'))]); e3 = e3[e3.config == 'greedy']
        for r in e3.itertuples(): src.append(('E3 greedy (600 sample)', r.paper_id, r.group, r.text))
    rows = []
    for so, p, g, txt in src:
        true = M.authors_of(P.at[p, 'authors']); items = M.split_items(M.list_text(txt), 'F0')
        tw = M.words(true[0]); it = items[0] if items else ''; gw = M.words(it)
        full = bool(items) and (M.same(tw, gw, False) or M.same(tw, gw, True))
        sur_ok = bool(gw) and bool(tw) and tw[-1] in (gw[-1], gw[0])
        ini_ok = bool(gw) and bool(tw) and len(tw) > 1 and gw[0][0] == tw[0][0]
        # token divergence vs the cohort spelling and vs the initial rendering ("L. Li" for "Li Li")
        gold = list(tids[p]); rl = list(roles[p]); gen = tok.encode(' ' + it, add_special_tokens=False) if it else []
        def cp(a_, b_):
            n = 0
            while n < min(len(a_), len(b_)) and a_[n] == b_[n]: n += 1
            return n
        n1 = cp(gold, gen)
        ws = true[0].split(); alt = ' ' + ' '.join([w[0] + '.' if (k < len(ws) - 1 and len(w) > 1 and w[0].isalpha()) else w for k, w in enumerate(ws)])
        alt_ids = tok.encode(alt, add_special_tokens=False); n2 = cp(alt_ids, gen)
        if full: dv = 'no divergence (full-name match)'
        elif n1 >= len(gold) or n2 >= len(alt_ids): dv = 'no divergence (prefix)'
        else:
            if n1 >= n2: dv = ('tok0' if n1 == 0 else rl[n1])
            else:
                dv = 'tok0' if n2 == 0 else ('surname (initial rendering)' if n2 >= len(alt_ids) - len(tok.encode(' ' + ws[-1], add_special_tokens=False)) else 'given/initial part (initial rendering)')
        others = true[1:]
        co = bool(items) and any(M.same(M.words(o), gw, False) or M.same(M.words(o), gw, True) for o in others)
        if not items: cat = 'no item'
        elif full: cat = 'true first author'
        elif co: cat = 'a co-author of this paper'
        elif len(gw) >= 2 and key_si[(gw[-1], gw[0][0])] > 0: cat = 'another cohort author (surname + initial)'
        elif gw and gw[-1] in key_s: cat = 'cohort surname, other initial'
        else: cat = 'name not in the cohort data'
        rows.append(dict(source=so, paper_id=p, group=g, first_item=it, true_first=true[0], full=full, surname_ok=sur_ok, initial_ok=ini_ok,
                         diverge_at=dv, written_cat=cat, common_surname=bool(gw) and gw[-1] in top_sur,
                         common_given=bool(gw) and len(gw) > 1 and gw[0] in top_given, wrote_initial=bool(gw) and len(gw) > 1 and len(gw[0]) == 1))
    E = pd.DataFrame(rows); E.to_csv(OUT / 'errors_per_paper.csv', index=False)
    out = []
    for so in E.source.unique():
        for g in sorted(E[E.source == so].group.unique()):
            s = E[(E.source == so) & (E.group == g)].drop_duplicates('paper_id').set_index('paper_id'); ids = s.index.to_numpy()
            r = dict(source=so, group=g, n=len(s))
            for c in ('full', 'surname_ok', 'initial_ok', 'wrote_initial'): r[c] = ci(*summ(B, ids, s[c].to_numpy(float))[:3])
            w = s[~s.full]; wid = w.index.to_numpy(); r['n wrong'] = len(w)
            for c in sorted(E.diverge_at.unique()): r['diverge: ' + c] = ci(*summ(B, wid, (w.diverge_at == c).to_numpy(float))[:3])
            for c in sorted(E.written_cat.unique()): r['written: ' + c] = ci(*summ(B, wid, (w.written_cat == c).to_numpy(float))[:3])
            r['wrong & common surname (top-100)'] = ci(*summ(B, wid, w.common_surname.to_numpy(float))[:3])
            r['wrong & common given name (top-100)'] = ci(*summ(B, wid, w.common_given.to_numpy(float))[:3])
            out.append(r)
    R = pd.DataFrame(out).fillna(''); R.to_csv(OUT / 'errors_summary.csv', index=False)
    open(OUT / 'errors_tables.md', 'w').write('# E4-errors (EXPLORATORY; first generated item vs the true first author)\n\n' + md(R.T.reset_index()) + '\n')
    print('errors written')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); a = ap.parse_args()
    {'allpos': allpos, 'decode': decode, 'errors': errors}[a.cmd](a)


if __name__ == '__main__':
    main()
