"""E2-ext follow-up PART A (2026-12-01, user-approved): EXPLORATORY CPU analyses on stored E2-ext data, no new forwards.
New file; imports e2ext.py / a18b_common.py read-only.
 1a  structure of the late-MLP output difference Δo = o_T − o_F at the first author's surname-first predicting position
     (L57–L61; residual space only — MLP hidden activations were not stored): participation ratio, top-PC shares, shared
     component; similarity of Δo between papers sharing the gold surname-first token / the first-author surname vs random pairs.
 3a  recovery of M, S⊘M@56, S@56 (pass 1) and G (pass 2) split by name-token role.
 3b  projection of Δs (state entering L57) and Δo onto the H3 name-position probe direction q_56(t) (probe refit at L56 with
     the addendum 25 recipe on cohort papers OUTSIDE the 600 sample).
Output: 381_stage13/summary_e2ext/explore_cpu_20261201.md (+ csv).  Usage: python e2ext_explore_cpu_20261201.py [--tiny]
"""
import json, re, sys, time, unicodedata
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A
import e2ext as E

TINY = '--tiny' in sys.argv
OUT = E.SUM / ('explore_cpu_20261201_tiny' if TINY else 'explore_cpu_20261201'); OUT.mkdir(parents=True, exist_ok=True)
RNG = np.random.default_rng(1201)
def log(*x): print(time.strftime('%F %T'), *x, flush=True)
def md(df): return E.md(df)


def norm(a): return ' '.join(re.sub(r'[^a-z ]', ' ', unicodedata.normalize('NFKD', a).encode('ascii', 'ignore').decode().lower()).split())


# ------------------------------------------------------------------ data at the surname-first position
NT = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['row_id', 'paper_id', 'author_index', 'token_index', 'token_id', 'role'])
SF = NT[(NT.author_index == 0) & (NT.role == 'surname_first')].drop_duplicates('paper_id').set_index('paper_id')
shards = [k for k in range(E.NSH) if E.fitf(k, 'idx.npz').exists()][: (3 if TINY else None)]
DS, DO, PID = [], [], []
for k in shards:
    z = np.load(E.fitf(k, 'idx.npz')); ix = pd.DataFrame(dict(pid=z['pid'], ai=z['ai'], k=z['k'], rel=z['rel']))
    t = SF.token_index.reindex(ix.pid).to_numpy(); sel = np.where((ix.ai.to_numpy() == 0) & (ix.rel.to_numpy() == t))[0]
    ds = np.load(E.fitf(k, 'ds.npy'), mmap_mode='r'); do = np.load(E.fitf(k, 'do.npy'), mmap_mode='r')
    DS.append(np.asarray(ds[sel], np.float32)); DO.append(np.asarray(do[sel], np.float32)); PID.append(ix.pid.to_numpy()[sel])
ds = np.concatenate(DS); do = np.concatenate(DO); pid = np.concatenate(PID)
papers = np.array(sorted(set(pid))); pix = {p: i for i, p in enumerate(papers)}
cnt = np.bincount([pix[p] for p in pid], minlength=len(papers))
Ds = np.zeros((len(papers), ds.shape[1])); Do = np.zeros((len(papers), do.shape[1], do.shape[2]))
np.add.at(Ds, [pix[p] for p in pid], ds); np.add.at(Do, [pix[p] for p in pid], do); Ds /= cnt[:, None]; Do /= cnt[:, None, None]   # five-title means
log('papers', len(papers), 'rows', len(pid), 'titles per paper', np.bincount(cnt))
B = A.Boot(); grp = B.meta.group_tight.reindex(papers).to_numpy()
P = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'authors']).set_index('paper_id')
L = ['# E2-ext follow-up — CPU explorations (EXPLORATORY, post hoc, not pre-registered)', '',
     f'Stored addendum 35 data only (no new forwards). {len(papers)} papers; Δ vectors at the first author\'s surname-first predicting position, '
     'five-title means unless stated. Intervals: author-team bootstrap 2,000 draws (a18b Boot). None of this changes any locked result or story wording.', '']


# ------------------------------------------------------------------ 1a structure
def pr_stats(M):
    Mc = M - M.mean(0); ev = np.linalg.eigvalsh(Mc @ Mc.T)[::-1].clip(0); evu = np.linalg.eigvalsh(M @ M.T)[::-1].clip(0)
    mean_share = float((M.mean(0) ** 2).sum() / (M ** 2).sum(1).mean())
    cos = (M / np.linalg.norm(M, axis=1, keepdims=True)) @ (M / np.linalg.norm(M, axis=1, keepdims=True)).T
    return dict(PR_centred=float(ev.sum() ** 2 / (ev ** 2).sum()), PR_uncentred=float(evu.sum() ** 2 / (evu ** 2).sum()),
                top1=float(ev[0] / ev.sum()), top5=float(ev[:5].sum() / ev.sum()), top20=float(ev[:20].sum() / ev.sum()),
                n_for_50pct=int(np.searchsorted(np.cumsum(ev) / ev.sum(), 0.5) + 1), n_for_90pct=int(np.searchsorted(np.cumsum(ev) / ev.sum(), 0.9) + 1),
                shared_mean_share=mean_share, mean_pair_cos=float((cos.sum() - len(M)) / (len(M) * (len(M) - 1))), mean_norm=float(np.linalg.norm(M, axis=1).mean()))
rows = [dict(vector='Δs (L56 out = L57 in)', **pr_stats(Ds))]
for jj, j in enumerate(E.M_LAYERS): rows.append(dict(vector=f'Δo L{j}', **pr_stats(Do[:, jj])))
rows.append(dict(vector='ΣΔo L57–61', **pr_stats(Do.sum(1))))
T1 = pd.DataFrame(rows); T1.to_csv(OUT / '1a_structure.csv', index=False)
L += ['## 1a. Is Δo carried by a few directions or spread out?', '',
      '**What is possible:** only residual-space vectors were stored (Δo_j = o_T,j − o_F,j, 5,120 dims). The L57–L61 MLP hidden activations '
      '(25,600 units per layer) were NOT stored, so "how many MLP neurons" cannot be answered from stored data; that needs a forward pass that '
      'records the down_proj inputs (≈ 0.3 GPU-h). Reported instead: dimensionality across papers in residual space.', '',
      f'PR = participation ratio of the across-paper covariance (n = {len(papers)} papers; maximum possible = {len(papers) - 1}); topK = variance share of the top K PCs; '
      'shared_mean_share = ‖mean Δ‖² / mean ‖Δ‖² (1 = every paper the same vector, 0 = no common part).', '', md(T1.round(4)), '']

# pairs sharing the gold surname-first token / first-author surname / first-author given-name start (confound control)
fa = P.authors.reindex(papers).str.split('; ').str[0].map(norm).to_numpy()
sur = np.array([x.split()[-1] if x else '' for x in fa]); giv = np.array([x.split()[0] if len(x.split()) > 1 else '' for x in fa])
tok = SF.token_id.reindex(papers).to_numpy(); team = B.team.reindex(papers).to_numpy()
def pairs_by(key):
    out = []
    for v in pd.unique(key):
        if v == '' or v is None: continue
        ii = np.where(key == v)[0]
        out += [(a, b) for x, a in enumerate(ii) for b in ii[x + 1:] if fa[a] != fa[b] or True]
    return out
def cosm(M, pr): Mn = M / np.linalg.norm(M, axis=1, keepdims=True); return np.array([Mn[a] @ Mn[b] for a, b in pr])
null_pairs = []
while len(null_pairs) < 20000:
    a, b = RNG.integers(len(papers), size=2)
    if a != b and team[a] != team[b]: null_pairs.append((a, b))
prow = []
for nm, key in (('same gold surname-first token', tok), ('same first-author surname (string)', sur), ('same first-author given-name start (confound control)', giv)):
    pr = pairs_by(key)
    if nm.startswith('same first-author given'): pr = [(a, b) for a, b in pr if tok[a] != tok[b]]
    for vn, M in (('ΣΔo L57–61', Do.sum(1)), ('Δo L57', Do[:, 0]), ('Δo L61', Do[:, 4]), ('Δs', Ds)):
        if not pr: prow.append(dict(pairs=nm, vector=vn, n_pairs=0)); continue
        c = cosm(M, pr); cn = cosm(M, null_pairs)
        perm = np.array([cn[RNG.integers(len(cn), size=len(c))].mean() for _ in range(2000)])
        prow.append(dict(pairs=nm, vector=vn, n_pairs=len(pr), mean_cos=float(c.mean()), null_mean_cos=float(cn.mean()), diff=float(c.mean() - cn.mean()),
                         p_perm_one_sided=float(((perm >= c.mean()).sum() + 1) / 2001)))
T1b = pd.DataFrame(prow); T1b.to_csv(OUT / '1a_pairs.csv', index=False)
L += ['### Do papers whose first authors share a name have more similar Δo?', '',
      'No two papers in the 600 sample share a first author (0 pairs; in the whole cohort 176 first authors have ≥ 2 papers, 16 of them with a paper in the sample), '
      'so the nearest available test uses papers whose first author shares the gold surname-first token or the surname string. Null = random pairs from '
      'different author teams (20,000); p = share of 2,000 random pair-sets of the same size with mean cosine ≥ observed. Caveat: a shared surname token also means '
      'shared teacher-forced inputs/targets at that position, so similarity can come from the token itself rather than from stored author knowledge; the '
      'given-name row is a partial control (same name start, different surname token).', '', md(T1b.round(4)), '']


# ------------------------------------------------------------------ 3a role split
log('3a')
roles = NT.set_index('row_id')
def role_group(ai, role):
    if ai == 0:
        if role == 'surname_first': return 'A0 surname, first piece'
        if role == 'surname_cont': return 'A0 surname, rest'
        if role in ('given_first', 'given_cont', 'initial_first', 'particle_first'): return 'A0 given name / initial'
        return 'A0 punctuation'
    return 'other authors, surname first piece' if role == 'surname_first' else ('other authors, punctuation' if role == 'punct' else 'other authors, rest')
GROUPS = ['A0 surname, first piece', 'A0 given name / initial', 'A0 surname, rest', 'A0 punctuation', 'other authors, surname first piece', 'other authors, rest', 'other authors, punctuation']
def split(kind, arms):
    Pp = E.load_pass(kind); res = {}
    for k in range(5):
        parts = []
        for x in Pp:
            z = x['z']; rid = z['row_id']; info = roles.reindex(rid); g = [role_group(a, r) for a, r in zip(info.author_index, info.role)]
            a_ = list(z['arms']); d = dict(p=info.paper_id.to_numpy(), g=g, den=z['lp_true'] - z[f'lp_{k}'][:, 0])
            for arm in arms: d[arm] = z[f'lp_{k}'][:, a_.index(arm)] - z[f'lp_{k}'][:, 0]
            parts.append(pd.DataFrame(d))
        res[k] = pd.concat(parts).groupby(['g', 'p']).sum()
    return res
S1 = split('pass1', ['M', 'SM@56', 'S@56', 'M@57', 'M@61']); S2 = split('pass2', ['G', 'M'])
tg = set(np.array(B.meta.index[B.meta.group_tight == 'target']))
r3 = []
for g_ in GROUPS:
    for src, S_, arm in (('p1', S1, 'S@56'), ('p1', S1, 'M'), ('p1', S1, 'SM@56'), ('p1', S1, 'M@57'), ('p1', S1, 'M@61'), ('p2', S2, 'G'), ('p2', S2, 'M')):
        pts, bs, dens = [], [], []
        for k in range(5):
            if g_ not in S_[k].index.get_level_values(0): continue
            t_ = S_[k].loc[g_]; t_ = t_[t_.index.isin(tg)]
            e, b = B.ratio(t_.index.to_numpy(), t_[arm].to_numpy(), t_.den.to_numpy()); pts.append(e); bs.append(b); dens.append(t_.den.mean())
        if not pts: continue
        bb = np.nanmean(bs, 0); r3.append(dict(role_group=g_, arm=f'{arm} ({src})', R=float(np.mean(pts)), lo=B.ci(bb)[0], hi=B.ci(bb)[1], gap_T_minus_F_per_paper=float(np.mean(dens))))
T3 = pd.DataFrame(r3); T3.to_csv(OUT / '3a_role_split.csv', index=False)
W3 = T3.pivot(index='role_group', columns='arm', values='R').reindex(GROUPS)
gap = T3.drop_duplicates('role_group').set_index('role_group').gap_T_minus_F_per_paper.reindex(GROUPS)
W3.insert(0, 'Σ(lp_T − lp_F) per paper', gap)
L += ['## 3a. Recovery by name-token role (target papers, five-title mean, lp readout, ratio of sums)', '',
      'R = Σ(lp_arm − lp_F)/Σ(lp_T − lp_F) over the tokens of that role group. First column = mean true-vs-false lp gap per paper summed over the '
      'group\'s tokens (where the true title helps). Groups with a small gap give unstable ratios.', '', md(W3.round(3).reset_index()), '',
      'Intervals:', '', md(T3.round(3)), '']


# ------------------------------------------------------------------ 3b probe projection
log('3b probe refit at L56')
vr = np.load(A.R13 / 'summary_alltok/vocab_rows.npz'); nw = vr['norm_weight'].astype(np.float32); vtok = vr['token_id']
U = vr['lm_head_rows'].astype(np.float32)
smp = set(A.sample().paper_id); Tr = NT.set_index('row_id')
fs = sorted((A.R13 / 'raw/b2_npprobe/true').glob('shard_*.npz'))[: (4 if TINY else None)]
Xs, Ys = [], []
for f in fs:
    z = np.load(f); rid = z['row_id']; info = Tr.reindex(rid)
    sel = (info.role.to_numpy() == 'surname_first') & ~info.paper_id.isin(smp).to_numpy()
    zy = np.load(A.R13 / 'raw/allTok_L63' / f.name); yp = pd.Series(np.arange(len(zy['row_id'])), index=zy['row_id']).reindex(rid[sel])
    ok = yp.notna().to_numpy(); Xs.append(z['resid_L56'][sel][ok].astype(np.float32)); Ys.append(zy['resid'][yp[ok].astype(int).to_numpy()].astype(np.float32))
X = np.concatenate(Xs); Y = np.concatenate(Ys); del Xs, Ys
mu, sd = X.mean(0), X.std(0) + 1e-6; Az = (X - mu) / sd; G = Az.T @ Az
Wm = np.linalg.solve(G + np.trace(G) / G.shape[0] * np.eye(G.shape[0], dtype=np.float32), Az.T @ (Y - Y.mean(0))); del Az, G, X, Y
Q = ((Wm / sd[:, None]) * nw[None, :]) @ U.T              # [d, n_vocab]: probe logit change for token t = Δ · Q[:, t]
log('probe rows fitted; Q', Q.shape)
vpos = pd.Series(np.arange(len(vtok)), index=vtok)
gi = vpos.reindex(tok).to_numpy(); okp = ~np.isnan(gi); gi = np.nan_to_num(gi).astype(int)
mis = np.roll(np.arange(len(papers)), 7)                   # fixed mismatched paper (another paper's gold token)
def readout(M):
    S = M @ Q                                              # [papers, vocab]
    cen = S - S.mean(1, keepdims=True)
    g = cen[np.arange(len(M)), gi]; m = cen[np.arange(len(M)), gi[mis]]
    rank = (S > S[np.arange(len(M)), gi][:, None]).sum(1) + 1
    return g, m, rank
r3b = []
vecs = [('Δs (state entering L57) — "key"', Ds), ('ΣΔo L57–61 (added by late MLPs) — "answer"', Do.sum(1))] + [(f'Δo L{j}', Do[:, jj]) for jj, j in enumerate(E.M_LAYERS)]
for nm, M in vecs:
    g, m, rk = readout(M)
    for gname, sel in (('target', (grp == 'target') & okp), ('control', (grp == 'control') & okp)):
        e, b = B.mean(papers[sel], g[sel]); em, bm = B.mean(papers[sel], (g - m)[sel])
        r3b.append(dict(vector=nm, group=gname, probe_gold_centred=e, lo=B.ci(b)[0], hi=B.ci(b)[1], gold_minus_mismatched=em, gm_lo=B.ci(bm)[0], gm_hi=B.ci(bm)[1],
                        median_rank_of_gold_among_vocab=float(np.median(rk[sel])), n=int(sel.sum())))
T3b = pd.DataFrame(r3b); T3b.to_csv(OUT / '3b_probe_projection.csv', index=False)
L += ['## 3b. Probe-readable author information: in the arriving state ("key") or in what the late MLPs add ("answer")?', '',
      f'Probe = the H3 name-position ridge map (addendum 25 recipe: surname-first rows of the true runs, standardised X, α = tr(G)/d, target = L63 residual, '
      f'projected through final-norm weight × lm_head rows of the {len(vtok):,} cohort name tokens), refit at L56 on {len(fs)} b2_npprobe shards, '
      'excluding the 600 sample papers (out-of-sample for these papers). Readout of a difference vector Δ: probe logit change Δ·q(t) for the gold '
      'surname-first token, centred over the name-token vocabulary; gold − mismatched = the same minus another paper\'s gold token. '
      'Caveat: the probe is fitted on L56 states; applying it to the MLP outputs added at L57–L61 assumes the same residual coordinates (descriptive only). '
      f'{int((~okp).sum())} papers whose gold token is not in the vocabulary are excluded.', '', md(T3b.round(3)), '']
(E.SUM / ('explore_cpu_20261201_tiny.md' if TINY else 'explore_cpu_20261201.md')).write_text('\n'.join(L) + '\n'); print('\n'.join(L))
