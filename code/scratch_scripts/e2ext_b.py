"""E2-ext group B (prereg addendum 37, 391_groups/config/prereg_addendum37.md). New file 2026-12-01; imports e2ext.py read-only.
  freeze            (CPU) bsa recipients (same-first-author donor q, topic donor t), shards -> raw/e2ext_b/config/
  work --run b600|bsa [--shards S]   (GPU) forward runs (arms of addendum 37 section 3)
  analyze           (CPU) decision rules T1-T3 -> summary_e2ext/e2ext_b_report.md, verdict_b.json
  tiny --root DIR   (CPU) random 64-layer model checks
"""
import argparse, hashlib, json, os, re, sys, time, unicodedata
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A
import e2ext as E

ADD37 = A.R391 / 'config/prereg_addendum37.md'
ROOTB = Path(os.environ.get('E2B_ROOT', A.R13 / 'raw/e2ext_b'))
FICT = A.R391 / 'raw/a20v2_freeze/fict_titles.parquet'; EMB = A.R13 / 'summary_explore_x4_source_20261121/emb.npz'
M5 = E.M_LAYERS; M7 = M5 + [62, 63]; ATT = list(range(57, 64))
def _s(src, ls): return {l: src for l in ls}
ARMS_600 = [dict(name='none'), dict(name='beta0', blk={56: 'Z'}, mlp=_s('Z', M5)), dict(name='S@56', blk={56: 'T'}),
            dict(name='SM@56', blk={56: 'T'}, mlp=_s('C', M5)), dict(name='SM+@56', blk={56: 'T'}, mlp=_s('C', M7)),
            dict(name='SA@56', blk={56: 'T'}, attn=_s('C', ATT)), dict(name='SAM@56', blk={56: 'T'}, mlp=_s('C', M7), attn=_s('C', ATT)),
            dict(name='M', mlp=_s('T', M5)), dict(name='fict:M', mlp=_s('FI', M5)), dict(name='fict:S@56', blk={56: 'FI'}),
            dict(name='dp:M', mlp=_s('D', M5)), dict(name='dp:S@56', blk={56: 'D'})]
ARMS_SA = [dict(name='none'), dict(name='beta0', blk={56: 'Z'}, mlp=_s('Z', M5)), dict(name='M', mlp=_s('T', M5)), dict(name='S@56', blk={56: 'T'}),
           dict(name='sa:M', mlp=_s('SA', M5)), dict(name='sa:S@56', blk={56: 'SA'}), dict(name='tp:M', mlp=_s('TP', M5)), dict(name='tp:S@56', blk={56: 'TP'}),
           dict(name='dp:M', mlp=_s('D', M5)), dict(name='dp:S@56', blk={56: 'D'})]
DONOR_SRC = {'D': 'dp', 'FI': 'fict', 'SA': 'sa', 'TP': 'tp'}
_S = {}


def log(*x): A.log('e2ext_b', *x)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def norm(a): return ' '.join(re.sub(r'[^a-z ]', ' ', unicodedata.normalize('NFKD', a).encode('ascii', 'ignore').decode().lower()).split())
def out_path(u): return ROOTB / u[0] / f'shard_{u[1]:03d}.npz'


def check37():
    f = Path(str(ADD37) + '.sha256')
    if not f.exists() or f.read_text().split()[0] != sha(ADD37): raise SystemExit('ADDENDUM 37 NOT LOCKED / CHANGED')


# ------------------------------------------------------------------ freeze (bsa recipients)
def freeze(a=None):
    import pandas as pd
    f = ROOTB / 'config/recipients.parquet'
    if f.exists(): print('exists', f); return pd.read_parquet(f)
    P = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'authors', 'group_tight', 'citation_bin', 'field', 'title', 'year'])
    B = A.Boot(nb=10); team = B.team.reindex(P.paper_id).to_numpy()
    P['fa'] = P.authors.str.split('; ').str[0].map(norm)
    P['sur'] = P.authors.map(lambda s: {norm(x).split()[-1] for x in s.split('; ') if norm(x)})
    P['co'] = P.authors.map(lambda s: {norm(x).split()[-1] for x in s.split('; ')[1:] if norm(x)})
    ok = P.fa.str.split().str.len() >= 2; cnt = P[ok].fa.value_counts()
    emb = np.load(EMB)['mpnet']; Um = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-9)
    pos = {p: i for i, p in enumerate(P.paper_id)}; field = P.field.to_numpy(); rng = np.random.default_rng(37); rows = []
    for fa_, g in P[ok & P.fa.map(cnt).ge(2)].groupby('fa', sort=True):
        for r in g.sort_values('paper_id').itertuples():
            others = g[g.paper_id != r.paper_id].sort_values('paper_id')
            guard = others[(others.field == r.field) | others.co.map(lambda s: bool(s & r.co))]
            pool = guard if len(guard) else others; q = pool.paper_id.iloc[rng.integers(len(pool))]
            i = pos[r.paper_id]; cand = np.where((field == field[i]) & (team != team[i]))[0]; s = Um[cand] @ Um[i]; tp, tc = None, np.nan
            for j in np.argsort(-s):
                c = cand[j]
                if not (P.sur.iloc[c] & r.sur): tp, tc = P.paper_id.iloc[c], float(s[j]); break
            rows.append(dict(paper_id=r.paper_id, first_author=fa_, donor_sa=q, guarded=bool(len(guard)), donor_tp=tp, cos_tp=tc,
                             cos_sa=float(Um[pos[q]] @ Um[i]), group=r.group_tight, citation_bin=r.citation_bin, field=r.field))
    d = pd.DataFrame(rows).dropna(subset=['donor_tp']).reset_index(drop=True)
    d = d.iloc[np.random.default_rng(37).permutation(len(d))].reset_index(drop=True); d['shard'] = np.arange(len(d)) // 25
    f.parent.mkdir(parents=True, exist_ok=True); d.to_parquet(f, index=False)
    info = dict(created=time.strftime('%F %T'), n=len(d), guarded=int(d.guarded.sum()), groups=d.group.value_counts().to_dict(),
                groups_guarded=d[d.guarded].group.value_counts().to_dict(), bins=d.citation_bin.value_counts().to_dict(), shards=int(d.shard.max()) + 1,
                mean_cos_sa=float(d.cos_sa.mean()), mean_cos_tp=float(d.cos_tp.mean()), sha256=sha(f))
    (f.parent / 'recipients.json').write_text(json.dumps(info, indent=1, default=str)); print(json.dumps(info, default=str)); return d


def recipients():
    import pandas as pd
    if 'r' not in _S: _S['r'] = pd.read_parquet(ROOTB / 'config/recipients.parquet')
    return _S['r']


def fict():
    import pandas as pd
    if 'f' not in _S: f = pd.read_parquet(FICT); _S['f'] = {r.paper_id: (r.prompt, json.loads(r.prompt_ids)) for r in f.itertuples()}
    return _S['f']


def donor_layout(C, text, ids=None):
    ids = ids or C.tok(text).input_ids; tpos = C.s11.title_positions(C.tok, text, ids); return dict(ids=list(ids), tpos=tpos)


def frame_prompt(C, q, year_p):
    import a18b_common  # noqa
    title = C.P.loc[q, 'title']; text = C.s11.s10.PROMPT.format(title=title, year=year_p); return donor_layout(C, text)


def aligned(Fk, Ld, name, n):
    D = Ld['ids'] + name[:-1]; import itertools  # noqa
    ok = n <= A.s11().common_suffix(Fk, D) and n <= len(D) - 1 - max(Ld['tpos'])
    if ok and Fk[-n:] != D[-n:]: raise RuntimeError('DONOR ALIGNMENT VIOLATED')
    return ok


# ------------------------------------------------------------------ batched forward with attention sites
def run_batch(C, seq, pos_out, arms, n, vals):
    torch = C.torch; assert len(arms[0]) == 1
    sites = {}
    for e, arm in enumerate(arms):
        for kind in ('blk', 'mlp', 'attn'):
            for l, s in arm.get(kind, {}).items(): sites.setdefault((kind, l), []).append((e, s))
    hooks = []
    for (kind, l), items in sites.items():
        mod = {'blk': C.model.layers[l], 'mlp': C.model.layers[l].mlp, 'attn': C.model.layers[l].self_attn}[kind]; V = vals.get((kind, l), {})
        def hk(m_, i_, o, items=items, V=V):
            t = o if torch.is_tensor(o) else o[0]
            for e, s in items:
                cur = t[e, -n:]
                if s == 'C': new = t[0, -n:].clone()
                elif s == 'Z': new = (cur.float() + 0.0 * (V['T'].to(t.device).float() - cur.float())).to(t.dtype)
                else: new = V[s].to(t.device, t.dtype)
                t[e, -n:] = new
            return o
        hooks.append((mod, hk))
    return A.final_logits(C, seq, pos_out, batch=len(arms), hooks=hooks)


def compute(C, u):
    torch = C.torch; run = u[0]
    if run == 'b600': sm = E.smp(); papers = sm[sm.shard == u[1]].paper_id.tolist(); arms_all = ARMS_600; RC = None
    else: RC = recipients().set_index('paper_id'); papers = RC[RC.shard == u[1]].index.tolist(); arms_all = ARMS_SA
    names = [a['name'] for a in arms_all]; FI = fict() if run == 'b600' else None
    R = dict(row_id=[], row_ctx=[], rank_true=[], lp_true=[]); per = {k: dict(rank=[], lp=[], rankF1=[], lpF1=[]) for k in range(5)}
    ctx_pid, ctx_ai, valid = [], [], []; nctx = 0; drops = {}
    for pid in papers:
        Lt = C.layout(pid, 'true'); year = C.P.loc[pid, 'year']
        donors = {}
        if run == 'b600' and pid in FI: donors['FI'] = donor_layout(C, FI[pid][0], FI[pid][1])
        if run == 'bsa': donors['SA'] = frame_prompt(C, RC.loc[pid, 'donor_sa'], year); donors['TP'] = frame_prompt(C, RC.loc[pid, 'donor_tp'], year)
        for ci, (ai, rids, name) in enumerate(C.ctx[pid]):
            gold = torch.tensor(name, device=C.model.input_device)
            T = Lt['ids'] + name[:-1]; recT = E.record(C, T, [len(Lt['ids']) - 1 + j for j in range(len(name))]); rT, lT = E.score(C, recT['lg'], gold)
            recF = {c: E.record(C, C.layout(pid, c)['ids'] + name[:-1], [len(C.layout(pid, c)['ids']) - 1 + j for j in range(len(name))]) for c in A.FALSES}
            recD = {s: E.record(C, Ld['ids'] + name[:-1], [len(Ld['ids']) - 1 + j for j in range(len(name))]) for s, Ld in donors.items()}
            R['row_id'] += list(rids); R['row_ctx'] += [nctx] * len(name); R['rank_true'].append(rT); R['lp_true'].append(lT); vk = []
            for k, c in enumerate(A.FALSES):
                Lf = C.layout(pid, c); F = Lf['ids'] + name[:-1]; posF = [len(Lf['ids']) - 1 + j for j in range(len(name))]
                n = E.tails_for(C, pid, c) + len(name) - 1; okd, jd = E.dp_alignment(C, pid, name, k, n)
                src_ok = {'D': okd}
                for s, Ld in donors.items(): src_ok[s] = aligned(F, Ld, name, n)
                vals = {}
                for l in [56]:
                    v = dict(T=recT['blk'][l][-n:])
                    if okd: v['D'] = recF[A.FALSES[jd]]['blk'][l][-n:]
                    for s in donors:
                        if src_ok[s]: v[s] = recD[s]['blk'][l][-n:]
                    vals[('blk', l)] = v
                for j in M5:
                    v = dict(T=recT['mlp'][j][-n:])
                    if okd: v['D'] = recF[A.FALSES[jd]]['mlp'][j][-n:]
                    for s in donors:
                        if src_ok[s]: v[s] = recD[s]['mlp'][j][-n:]
                    vals[('mlp', j)] = v
                arms, va = [], []
                for a in arms_all:
                    srcs = set(a.get('blk', {}).values()) | set(a.get('mlp', {}).values())
                    good = all(src_ok.get(s, False) for s in srcs if s in DONOR_SRC)
                    arms.append(a if good else dict(name=a['name'])); va.append(good)
                    if not good: drops[a['name']] = drops.get(a['name'], 0) + 1
                lg = run_batch(C, F, posF, arms, n, vals)
                sc = [E.score(C, lg[i], gold) for i in range(len(arms))]; r1, l1 = E.score(C, recF[c]['lg'], gold)
                per[k]['rank'].append(np.stack([x[0] for x in sc], 1).astype(np.int32)); per[k]['lp'].append(np.stack([x[1] for x in sc], 1).astype(np.float32))
                per[k]['rankF1'].append(r1); per[k]['lpF1'].append(l1); vk.append(va)
            ctx_pid.append(pid); ctx_ai.append(ai); valid.append(vk); nctx += 1
    d = dict(row_id=np.array(R['row_id']), row_ctx=np.array(R['row_ctx']), arms=np.array(names), papers=np.array(papers), rank_true=np.concatenate(R['rank_true']),
             lp_true=np.concatenate(R['lp_true']), ctx_pid=np.array(ctx_pid), ctx_ai=np.array(ctx_ai), ctx_valid=np.array(valid))
    for k in range(5):
        for key in ('rank', 'lp', 'rankF1', 'lpF1'): d[f'{key}_{k}'] = np.concatenate(per[k][key])
    ib = names.index('beta0')
    eq = float(np.mean([(d[f'rank_{k}'][:, ib] == d[f'rank_{k}'][:, 0]).mean() for k in range(5)])); mx = max(float(np.abs(d[f'lp_{k}'][:, ib] - d[f'lp_{k}'][:, 0]).max()) for k in range(5))
    return d, dict(check=dict(beta0=dict(eq_rank=eq, max_dlp=mx, status='OK' if (eq >= 0.99 and mx <= 1.0) else 'WARN'), dropped=drops))


def nshards(run): return 24 if run == 'b600' else int(recipients().shard.max()) + 1
def units(run, shards=None): return [(run, k) for k in A.parse_shards(None if shards is None else str(shards).replace('_', ','), nshards(run))]
def work(run, shards, max_minutes, C=None):
    miss, C = A.work(units(run, shards), out_path, compute, max_minutes, C=C, tiny=A.TINY, tag=f'e2ext_b_{run}'); return miss, C


# ------------------------------------------------------------------ analysis
def load(run):
    import pandas as pd
    nt = E.name_tokens(); out = []
    for u in units(run):
        if not out_path(u).exists(): continue
        z = np.load(out_path(u)); info = nt.reindex(z['row_id'])
        out.append(dict(z=z, pid=info.paper_id.to_numpy(), ai=info.author_index.to_numpy(), role=info.role.to_numpy(), valid=z['ctx_valid'][z['row_ctx']]))
    return out


def tables(Pp, arms, rowsel):
    """per k: DataFrame paper x {n:arm, d:arm}: sums over the selected rows of (lp_arm − lp_F) and (lp_T − lp_F), both over the
    rows where that arm is valid (donor aligned)."""
    import pandas as pd
    res = {}
    for k in range(5):
        parts = []
        for x in Pp:
            z = x['z']; m = rowsel(x); a_ = list(z['arms']); F = z[f'lp_{k}'][m, 0]; den = z['lp_true'][m] - F; d = {}
            for nm in arms:
                ok = x['valid'][m, k, a_.index(nm)]; d[f'n:{nm}'] = np.where(ok, z[f'lp_{k}'][m, a_.index(nm)] - F, np.nan); d[f'd:{nm}'] = np.where(ok, den, np.nan)
            parts.append(pd.DataFrame(d, index=x['pid'][m]))
        res[k] = pd.concat(parts).groupby(level=0).sum(min_count=1)
    return res


def rec(B, tabs, arm, ps):
    pts, bs = [], []
    for k in range(5):
        t = tabs[k].reindex(ps); e, b = B.ratio(t.index.to_numpy(), t[f'n:{arm}'].to_numpy(), t[f'd:{arm}'].to_numpy()); pts.append(e); bs.append(b)
    return float(np.nanmean(pts)), np.nanmean(bs, 0), pts


def analyze(a=None):
    import pandas as pd
    if not A.TINY: check37()
    B = A.Boot(); grp = B.meta.group_tight; SUM = E.SUM; SUM.mkdir(parents=True, exist_ok=True)
    prim = lambda x: (x['ai'] == 0) & (x['role'] == 'surname_first')
    f = lambda e, b: f'{e:+.3f} [{B.ci(b)[0]:+.3f}, {B.ci(b)[1]:+.3f}]'
    BT, rows = {}, []
    def add(tag, tabs, arm, ps):
        e, b, pts = rec(B, tabs, arm, ps); BT[(tag, arm)] = (e, b); rows.append(dict(set=tag, arm=arm, R=e, lo=B.ci(b)[0], hi=B.ci(b)[1], n=len(ps))); return e, b
    V = {}
    P6 = load('b600')
    if P6:
        T6 = tables(P6, [a['name'] for a in ARMS_600[1:]], prim); allp = T6[0].index.to_numpy(); tg = allp[grp.reindex(allp).to_numpy() == 'target']
        for arm in [a['name'] for a in ARMS_600[1:]]: add('b600 target', T6, arm, tg)
    PS = load('bsa'); RC = recipients().set_index('paper_id') if PS else None
    if PS:
        TS = tables(PS, [a['name'] for a in ARMS_SA[1:]], prim); allr = TS[0].index.to_numpy()
        sets = {'bsa guarded (primary)': allr[RC.guarded.reindex(allr).to_numpy().astype(bool)], 'bsa all 355': allr,
                'bsa guarded target': allr[RC.guarded.reindex(allr).to_numpy().astype(bool) & (grp.reindex(allr).to_numpy() == 'target')]}
        for s_, ps in sets.items():
            for arm in [a['name'] for a in ARMS_SA[1:]]: add(s_, TS, arm, ps)
        # co-author readout: other authors whose surname is not among the donor's authors
        Pa = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'authors']).set_index('paper_id').authors
        dsur = {p: {norm(x).split()[-1] for x in Pa[RC.loc[p, 'donor_sa']].split('; ') if norm(x)} for p in RC.index}
        psur = {p: [norm(x).split()[-1] if norm(x) else '' for x in Pa[p].split('; ')] for p in RC.index}
        def cosel(x):
            return np.array([(ai > 0) and (ai < len(psur[p])) and (psur[p][ai] not in dsur[p]) for p, ai in zip(x['pid'], x['ai'])])
        TC = tables(PS, ['sa:M', 'tp:M', 'M'], cosel)
        for arm in ('sa:M', 'tp:M', 'M'): add('bsa guarded, co-author tokens', TC, arm, np.intersect1d(sets['bsa guarded (primary)'], TC[0].index.to_numpy()))
    RT = pd.DataFrame(rows); RT.to_csv(SUM / 'recovery_b.csv', index=False)
    ps_, names_ = [], []
    if PS:
        e1 = BT[('bsa guarded (primary)', 'sa:M')][0] - BT[('bsa guarded (primary)', 'tp:M')][0]; b1 = BT[('bsa guarded (primary)', 'sa:M')][1] - BT[('bsa guarded (primary)', 'tp:M')][1]
        ec = BT[('bsa guarded, co-author tokens', 'sa:M')][0] - BT[('bsa guarded, co-author tokens', 'tp:M')][0]; bc = BT[('bsa guarded, co-author tokens', 'sa:M')][1] - BT[('bsa guarded, co-author tokens', 'tp:M')][1]
        ps_.append(B.p(b1)); names_.append('T1')
    if P6:
        e2 = BT[('b600 target', 'fict:M')][0] - BT[('b600 target', 'dp:M')][0]; b2 = BT[('b600 target', 'fict:M')][1] - BT[('b600 target', 'dp:M')][1]
        e3 = BT[('b600 target', 'SM@56')][0] - BT[('b600 target', 'SM+@56')][0]; b3 = BT[('b600 target', 'SM@56')][1] - BT[('b600 target', 'SM+@56')][1]
        ps_ += [B.p(b2), B.p(b3)]; names_ += ['T2', 'T3']
    rej, adj = E.holm(np.nan_to_num(np.array(ps_, float), nan=1.0)) if ps_ else ([], [])
    H = dict(zip(names_, zip(rej, adj, ps_)))
    within = lambda b, e: B.ci(b)[0] > -0.05 and B.ci(b)[1] < 0.05
    if PS:
        pre = B.ci(BT[('bsa guarded (primary)', 'M')][1])[0] >= 0.2
        if not pre: t1 = 'not interpretable (R_M self CI lower < 0.2)'
        elif e1 >= 0.05 and H['T1'][0] and e1 > 0:
            t1 = 'author-level transfer beyond topic: the late MLPs write this paper\'s first author from another paper of the same author'
            if B.ci(bc)[1] < 0.05: t1 += '; co-author D CI upper < δ → consistent with a lookup returning the donor paper\'s author list'
            elif ec >= 0.05 and B.ci(bc)[0] > 0: t1 += '; co-author D ≥ δ → author-level knowledge beyond the donor paper\'s list'
        elif within(b1, e1): t1 = 'no author-level transfer beyond topic: knowledge keyed per paper'
        else: t1 = 'not decided'
        V['T1'] = dict(D_auth=e1, ci=B.ci(b1), p=H['T1'][2], p_holm=H['T1'][1], D_coauthor=ec, ci_coauthor=B.ci(bc), precondition=bool(pre), verdict=t1)
    if P6:
        eF = BT[('b600 target', 'fict:M')][0] / BT[('b600 target', 'M')][0]
        with np.errstate(invalid='ignore', divide='ignore'): bF = BT[('b600 target', 'fict:M')][1] / BT[('b600 target', 'M')][1]
        if e2 >= 0.05 and H['T2'][0] and e2 > 0:
            t2 = 'a meaning-only key makes the late MLPs supply part of the authors' + (' — most of what the true run supplies' if (eF >= 0.6 and B.ci(bF)[0] >= 0.4) else '')
        elif within(b2, e2): t2 = 'a meaning-only key does not make the late MLPs supply the authors (no more than a different real title)'
        else: t2 = 'not decided'
        V['T2'] = dict(D_fict=e2, ci=B.ci(b2), p=H['T2'][2], p_holm=H['T2'][1], share_fict_over_M=eF, share_ci=B.ci(bF), verdict=t2)
        Cc, bC = BT[('b600 target', 'SM@56')]
        parts = {'L62–L63 MLPs': (e3, b3), 'late attention (all MLPs frozen)': (BT[('b600 target', 'SM+@56')][0] - BT[('b600 target', 'SAM@56')][0], BT[('b600 target', 'SM+@56')][1] - BT[('b600 target', 'SAM@56')][1]),
                 'direct residual path': BT[('b600 target', 'SAM@56')]}
        main = [k for k, (e, b) in parts.items() if e >= 0.5 * Cc and B.ci(b)[0] > 0 and (k != 'L62–L63 MLPs' or H['T3'][0])]
        V['T3'] = dict(C=Cc, C_ci=B.ci(bC), D_62=e3, ci=B.ci(b3), p=H['T3'][2], p_holm=H['T3'][1], parts={k: dict(est=e, ci=B.ci(b)) for k, (e, b) in parts.items()},
                       attn_removed_MLPs_free=dict(est=BT[('b600 target', 'S@56')][0] - BT[('b600 target', 'SA@56')][0], ci=B.ci(BT[('b600 target', 'S@56')][1] - BT[('b600 target', 'SA@56')][1])),
                       verdict=('main path: ' + ', '.join(main)) if main else 'mixed paths')
    (SUM / 'verdict_b.json').write_text(json.dumps(V, indent=1, default=float))
    chk = {run: [json.loads(str(x['z']['meta'])).get('check', {}) for x in (Pp or [])] for run, Pp in (('b600', P6), ('bsa', PS))}
    L = ['# E2-ext group B (addendum 37)', '', f'Pre-registered (addendum 37, sha256 {sha(ADD37)[:12]}…). b600 {len(P6)}/24 shards; bsa {len(PS)} shards. '
         'Primary readout: lp of the first author\'s surname-first token; R = Σ(lp_arm − lp_F)/Σ(lp_T − lp_F), five-title mean; team bootstrap 2,000 (paired).', '', '## Decisions', '']
    for k_, v in V.items(): L.append(f'- **{k_}**: ' + json.dumps({kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items() if kk != 'parts'}, default=str))
    if 'T3' in V: L.append('  - T3 parts: ' + json.dumps(V['T3']['parts'], default=lambda x: round(float(x), 4)))
    L += ['', '## Recovery by arm', '', E.md(RT.round(4)), '', '## Checks (WARN only)', '']
    for run, cs in chk.items():
        L.append(f'- {run}: beta0 {pd.Series([c.get("beta0", {}).get("status") for c in cs]).value_counts().to_dict()}; dropped (context×title) per arm: '
                 + json.dumps({k: sum(c.get("dropped", {}).get(k, 0) for c in cs) for k in set().union(*[c.get("dropped", {}).keys() for c in cs])}))
    if P6:
        ref = pd.read_csv(SUM / 'recovery_primary.csv') if (SUM / 'recovery_primary.csv').exists() else None
        if ref is not None:
            r_ = ref[(ref.group == 'target') & (ref.pass_ == 'pass1')].set_index('arm').R
            for arm in ('S@56', 'SM@56', 'M'):
                dd = BT[('b600 target', arm)][0] - r_.get(arm, np.nan); L.append(f'- {arm} b600 − addendum 35: {dd:+.4f} (tol 0.02) → {"OK" if abs(dd) <= 0.02 else "WARN"}')
    (SUM / 'e2ext_b_report.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L)); return V


# ------------------------------------------------------------------ tiny
def tiny(a):
    global ROOTB
    import pandas as pd
    A.TINY = True; root = Path(a.root); ROOTB = root / 'raw_b'; E.ROOT = root / 'raw'; E.SUM = root / 'summary_b'; ok, nums = {}, {}
    C = A.make_ctx(tiny=True); sm = A.sample(); E._SMP['m'] = pd.concat([sm[sm.shard == k].head(1) for k in range(24)])
    d = freeze(); _S['r'] = d[d.shard <= 2].groupby('shard').head(2).reset_index(drop=True)
    miss, C = work('b600', '0-3', 600, C); ok['b600 units'] = not miss
    miss, C = work('bsa', '0-2', 600, C); ok['bsa units'] = not miss
    z = np.load(out_path(('b600', 0)))
    nums['beta0 vs none'] = max(float(np.abs(z[f'lp_{k}'][:, 1] - z[f'lp_{k}'][:, 0]).max()) for k in range(5)); ok['beta0 = none'] = nums['beta0 vs none'] <= 1e-4
    # explicit no-swap clamp rows and self-donor
    torch = C.torch; pid = E._SMP['m'].paper_id.iloc[0]; ai, rids, name = C.ctx[pid][0]; Lt = C.layout(pid, 'true')
    recT = E.record(C, Lt['ids'] + name[:-1], [len(Lt['ids']) - 1 + j for j in range(len(name))]); gold = torch.tensor(name); w = {'a': 0.0, 'b': 0.0, 'c': 0.0}
    for k, c in enumerate(A.FALSES):
        Lf = C.layout(pid, c); F = Lf['ids'] + name[:-1]; posF = [len(Lf['ids']) - 1 + j for j in range(len(name))]; n = E.tails_for(C, pid, c) + len(name) - 1
        recF = E.record(C, F, posF)
        vals = {('blk', 56): dict(T=recT['blk'][56][-n:], SELF=recF['blk'][56][-n:])}
        for j in M5: vals[('mlp', j)] = dict(T=recT['mlp'][j][-n:], SA=recT['mlp'][j][-n:])
        arms = [dict(name='none'), dict(name='SAM_noswap', blk={56: 'SELF'}, mlp=_s('C', M7), attn=_s('C', ATT)), dict(name='A_noswap', attn=_s('C', ATT)),
                dict(name='M', mlp=_s('T', M5)), dict(name='sa_self', mlp=_s('SA', M5))]
        lp = [E.score(C, x, gold)[1] for x in run_batch(C, F, posF, arms, n, vals)]
        w['a'] = max(w['a'], float(np.abs(lp[1] - lp[0]).max())); w['b'] = max(w['b'], float(np.abs(lp[2] - lp[0]).max())); w['c'] = max(w['c'], float(np.abs(lp[4] - lp[3]).max()))
    nums.update({'clamp-all no swap vs none': w['a'], 'attention clamp no swap vs none': w['b'], 'donor = own true run vs M': w['c']})
    ok['clamp-all no swap = none'] = w['a'] <= 1e-4; ok['attention clamp no swap = none'] = w['b'] <= 1e-4; ok['self donor = M'] = w['c'] <= 1e-4
    ok['clamps bite'] = bool(np.abs(z['lp_0'][:, 6] - z['lp_0'][:, 2]).max() > 1e-6)
    mt = out_path(('b600', 0)).stat().st_mtime; work('b600', '0-3', 600, C); ok['skip-if-done'] = out_path(('b600', 0)).stat().st_mtime == mt
    try: analyze(); ok['analysis ran'] = (E.SUM / 'e2ext_b_report.md').exists()
    except Exception: import traceback; traceback.print_exc(); ok['analysis ran'] = False
    for k, v in nums.items(): print('E2B TINY NUM', k, v, flush=True)
    for k, v in ok.items(): print('E2B TINY CHECK', 'PASS' if v else 'FAIL', k, flush=True)
    r = all(ok.values()); print('E2B TINY', 'PASS' if r else 'FAIL', flush=True); (root / 'tiny_b_result.json').write_text(json.dumps(dict(ok=ok, nums=nums), indent=1, default=str)); return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['freeze', 'work', 'analyze', 'tiny', 'remaining']); ap.add_argument('--run', default='b600'); ap.add_argument('--shards')
    ap.add_argument('--max-minutes', type=float, default=50); ap.add_argument('--root'); a = ap.parse_args()
    if a.cmd == 'tiny': sys.exit(0 if tiny(a) else 1)
    if a.cmd == 'freeze': freeze(a); return
    if a.cmd == 'remaining':
        for r in ('b600', 'bsa'): print(r, [u[1] for u in units(r) if not out_path(u).exists()])
        return
    check37(); E.check_addendum()
    if a.cmd == 'work': work(a.run, a.shards, a.max_minutes)
    else: analyze(a)


if __name__ == '__main__':
    main()
