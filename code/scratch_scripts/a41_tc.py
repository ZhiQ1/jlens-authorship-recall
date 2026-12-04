"""Addendum 41 (LOCKED 2026-12-03): is "readable but not written" specific to recognised papers? Citation-bin matched
target vs control on the addendum 40 design.

Contract: /scratch/zhang.zhiqi2/jlens/391_groups/config/prereg_addendum41.md (sha256 checked at every start, recorded in every
output meta); clarifications C41-a..i in prereg_addendum41_deviations_D41-1.md (written before the freeze). New file 2026-12-03.
Read-only imports (never edited): a40_writeout (one-forward recording, chain prompts via genbattery, probe + candidate sets,
holm / verdict / TOST helpers, load_raw), a18b_common (Ctx, work, Boot), 14_groups/prereg16_a16.py (cite_lo).

Commands:
  freeze                      exact citation-bin matched sample (CPU; refuses to overwrite)   -> 391_groups/config/prereg41_*
  precheck                    CPU: chain prompts, positions, golds, candidate-set fill (WARN only)
  tiny --root DIR             whole pipeline on a random 64-layer Qwen3-shaped model (CPU) incl. analysis and skip-if-done
  work --shards 0,99|all|a-b [--max-minutes M]                                                -> 381_stage13/raw/a41/shard_KKK.npz
  remaining
  analyze [--root DIR --out DIR]                                                              -> 381_stage13/summary_a41/
Only code crashes exit non-zero; every numeric check is a WARN (numbers and thresholds kept).
"""
import argparse, hashlib, json, os, sys, time
from pathlib import Path
import numpy as np

H = Path.home() / 'jlens_work'; J = Path('/scratch/zhang.zhiqi2/jlens')
sys.path.insert(0, str(H / '13_stage13'))
import a18b_common as A
import a40_writeout as W40

CFG = J / '391_groups/config'
PREREG = CFG / 'prereg_addendum41.md'; PREREG_SHA = 'fad09f98231d8e396941d5a1649a82b091fccb81a893df6061042ea45f6e0ea7'
DEVF = CFG / 'prereg_addendum41_deviations_D41-1.md'
P = dict(cfg=Path(os.environ.get('A41_CFG', CFG)), out=Path(os.environ.get('A41_OUT', A.R13 / 'raw/a41')),
         sum=Path(os.environ.get('A41_SUM', A.R13 / 'summary_a41')))
A40_RAW = A.R13 / 'raw/a40'
SEED, PER_SHARD, CAP, PARITY = 1241, 25, 100, 99
BINS = ['0-2', '3-4', '5-8', '9-16', '17-32', '33-64', '65-128', '129-256', '257-512', '513-1024', '1025-2048']
CONDS, FALSES, POS, NL = W40.CONDS, W40.FALSES, W40.POS, W40.NL
RES_L, W_L, PR_L = W40.RES_L, W40.W_L, W40.PR_L
NB, BSEED, ALPHA, D1, D2, D3 = 2000, 41, 0.05, 0.5, 0.01, 0.5      # U1 δ, U2 δ, U3 bound
TINY = {'on': False, 'npap': None}


def log(*x): print(time.strftime('%Y-%m-%dT%H:%M:%S'), 'a41', *x, flush=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sample_path(): return P['cfg'] / 'prereg41_sample.parquet'


def check_prereg():
    h = sha(PREREG)
    if h != PREREG_SHA: raise SystemExit(f'PREREG 41 CHANGED {h}')
    return h


def dev_sha(): return sha(DEVF) if DEVF.exists() else None


# ------------------------------------------------------------------ freeze (sec. 2; C41-a..c)
def freeze(a=None):
    import pandas as pd
    check_prereg(); f = sample_path()
    if f.exists(): raise SystemExit(f'{f} exists; refusing to overwrite')
    M = W40.a16()
    assert [b for b in sorted(BINS, key=M.cite_lo)] == BINS
    p = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'group_tight', 'citation_bin', 'citations'])
    p['citations'] = p.citations.astype(int)                  # stored as strings in papers.parquet
    s6 = pd.read_parquet(A.CFG / 'sample600.parquet'); s40 = pd.read_parquet(CFG / 'prereg40_sample.parquet')
    excl = set()
    for df in (s6, s40):
        for c in [c for c in df.columns if c == 'paper_id' or (c.startswith('ctrl') and c.endswith('paper_id'))]: excl |= set(df[c].dropna())
    rule = W40._Rule(); rng = np.random.default_rng(SEED)
    cand = p[p.group_tight.isin(['target', 'control']) & ~p.paper_id.isin(excl)].sort_values('paper_id')
    rec = dict(created=time.strftime('%Y-%m-%dT%H:%M:%S'), script_sha256=sha(__file__), prereg_sha256=PREREG_SHA,
               deviations_sha256=dev_sha(), seed=SEED, cap=CAP, bins=BINS,
               frame='cohort papers with group_tight in {target, control}, citation bins 0-2 .. 1025-2048',
               exclusions='paper_id (and ctrl*_paper_id if any) of a18b sample600 and prereg40_sample incl. parity rows',
               n_excluded_ids=len(excl),
               rng_order='bins ascending; per bin: rng.permutation of control candidates (paper_id order) walked to k_b, then '
                         'rng.permutation of target candidates walked to the number of controls obtained (C41-a/b); chain-rule '
                         'failures skipped and counted', per_bin={})
    rows = []
    for b in BINS:
        xc = cand[(cand.citation_bin == b) & (cand.group_tight == 'control')].reset_index(drop=True)
        xt = cand[(cand.citation_bin == b) & (cand.group_tight == 'target')].reset_index(drop=True)
        kb = min(CAP, len(xc)); info = dict(avail_control=len(xc), avail_target=len(xt), k_b=kb)
        got = {}
        for g, x, k in (('control', xc, kb), ('target', xt, None)):
            if k is None: k = len(got['control'])
            sel = []; nf = 0
            for i in rng.permutation(len(x)):
                if len(sel) >= k: break
                pid = x.paper_id.iloc[i]
                if rule.ok(pid): sel.append(pid)
                else: nf += 1
            got[g] = sel; info[f'replaced_chain_rule_{g}'] = nf; info[f'n_{g}'] = len(sel)
        if len(got['target']) < len(got['control']):       # never expected (targets plentiful); keep counts equal
            log('WARN freeze: target shortfall in bin', b); got['control'] = got['control'][:len(got['target'])]
        cit = p.set_index('paper_id').citations
        srt = {g: sorted(got[g], key=lambda q: (float(np.log1p(cit[q])), q)) for g in got}
        for g in ('control', 'target'):
            for i, q in enumerate(srt[g]):
                rows.append(dict(paper_id=q, group=g, citation_bin=b, citations=int(cit[q]), pair_id=f'{b}:{i:03d}'))
        rec['per_bin'][b] = info; log('bin', b, json.dumps(info))
    s = pd.DataFrame(rows).sort_values('paper_id').reset_index(drop=True)
    s['shard'] = np.arange(len(s)) // PER_SHARD; s['parity'] = False
    p40 = s40[~s40.parity].head(25)[['paper_id', 'group', 'citation_bin']].copy()
    p40['citations'] = p40.paper_id.map(p.set_index('paper_id').citations).astype(int); p40['pair_id'] = ''
    p40['shard'] = PARITY; p40['parity'] = True
    df = pd.concat([s, p40], ignore_index=True)
    P['cfg'].mkdir(parents=True, exist_ok=True)
    df.to_parquet(f, index=False); h = sha(f); Path(str(f) + '.sha256').write_text(f'{h}  {f.name}\n'); os.chmod(f, 0o444)
    m = df[~df.parity]
    pr = m.pivot_table(index='pair_id', columns='group', values='citations', aggfunc='first')
    rec.update(n=len(m), n_shards=int(m.shard.max()) + 1, sha256=h, groups=m.group.value_counts().to_dict(),
               bin_counts=pd.crosstab(m.citation_bin, m.group).to_dict(), parity_n=int(df.parity.sum()),
               parity_rule='first 25 papers of prereg40_sample (= its shard 0); checks only, never analysed',
               overlap_with_exclusions=int(m.paper_id.isin(excl).sum()), chain_rule_fail_in_sample=int((~m.paper_id.map(rule.ok)).sum()),
               n_pairs=int(len(pr)), pair_mean_abs_dlog1p_cit=float(np.abs(np.log1p(pr.target) - np.log1p(pr.control)).mean()),
               replaced_total={g: int(sum(v[f'replaced_chain_rule_{g}'] for v in rec['per_bin'].values())) for g in ('control', 'target')})
    (P['cfg'] / 'prereg41_freeze.json').write_text(json.dumps(rec, indent=1, default=str)); log('frozen', json.dumps(rec, default=str)[:2000])


def load_sample():
    import pandas as pd
    f = sample_path(); ref = Path(str(f) + '.sha256').read_text().split()[0]
    if sha(f) != ref: raise SystemExit(f'SAMPLE CHANGED {f}')
    return pd.read_parquet(f)


def papers_of(k):
    s = load_sample(); x = s[s.shard == k].paper_id.tolist()
    return x[:TINY['npap']] if TINY['npap'] else x


def n_shards():
    s = load_sample(); return int(s[~s.parity].shard.max()) + 1


# ------------------------------------------------------------------ GPU work (sec. 3; recording = a40 one())
def setup(C):
    if getattr(C, '_a41', False): return
    W40.setup(C)
    C.a40ref = {}
    if not C.tiny:
        f = A40_RAW / 'shard_000.npz'
        if f.exists():
            z = np.load(f); mlp = z['mlp'].astype(float); rms = z['rms'].astype(float)
            it, i0 = CONDS.index('true'), CONDS.index('false_0')
            Wf = (mlp[:, it][:, W_L] - mlp[:, i0][:, W_L]).sum(1) * rms[:, it]            # [n, pos]
            for i, q in enumerate(z['paper_id']):
                C.a40ref[q] = dict(gold_logit=z['gold_logit'][i].astype(float), rank=z['rank'][i].astype(float), W=Wf[i])
    C.env['prereg41_sha256'] = PREREG_SHA; C.env['deviations41_sha256'] = dev_sha(); C._a41 = True


def compute(C, k):
    setup(C); G = W40.gb(); pids = papers_of(k)
    out = {x: [] for x in ('mlp', 'attn', 'emb', 'rms', 'gold_logit', 'rank', 'resid')}; keep, A1, SFI, POSA, GOLD = [], [], [], [], []
    chk = dict(dla=[], dlogit=[], rank_eq=[], dW=[]); skipped = 0
    for pid in pids:
        chs = {c: G.chain(C, pid, c) for c in CONDS}
        if any(v is None for v in chs.values()): skipped += 1; continue
        res = {c: W40.one(C, chs[c]) for c in CONDS}
        for x in out: out[x].append(np.stack([res[c][x] for c in CONDS]))
        ch = chs['true']; keep.append(pid); A1.append(json.dumps(ch['a1'])); SFI.append(ch['sfi'])
        POSA.append([[chs[c]['pos'][q] for q in POS] for c in CONDS]); GOLD.append([ch['gold'][q] for q in POS])
        for c in CONDS:
            r = res[c]; tot = (r['mlp'].sum(0) + r['attn'].sum(0) + r['emb']) * r['rms']
            chk['dla'] += list(np.abs(tot - r['gold_logit']) / (0.5 + 0.02 * np.abs(r['gold_logit'])))
        if pid in C.a40ref:
            ref = C.a40ref[pid]
            g = np.stack([res[c]['gold_logit'] for c in CONDS]); rk = np.stack([res[c]['rank'] for c in CONDS])
            chk['dlogit'] += list(np.abs(g - ref['gold_logit']).ravel()); chk['rank_eq'] += list((rk == ref['rank']).ravel())
            T, F = res['true'], res['false_0']; Wf = ((T['mlp'][W_L] - F['mlp'][W_L]).sum(0)) * T['rms']
            chk['dW'] += list(np.abs(Wf - ref['W']))
    d = {x: np.stack(v) for x, v in out.items()}
    for x in ('mlp', 'attn', 'emb', 'rms', 'gold_logit'): d[x] = d[x].astype(np.float32)
    d.update(paper_id=np.array(keep), a1=np.array(A1), sfi=np.array(SFI), pos=np.array(POSA), gold=np.array(GOLD),
             conds=np.array(CONDS), positions=np.array(POS), res_layers=np.array(RES_L))
    ck = dict(n_papers=len(keep), skipped=skipped)
    x = np.array(chk['dla']); ck['dla_sum_within_tol_share'] = float((x <= 1).mean()) if len(x) else None
    if len(x) and (x <= 1).mean() < 0.99: log('WARN check: DLA sum vs gold logit outside tolerance (0.5 + 0.02|logit|), share', 1 - (x <= 1).mean())
    if chk['dlogit']:
        a_ = np.array(chk['dlogit']); e_ = np.array(chk['rank_eq'], float); w = np.array(chk['dW'])
        ck.update(parity_rows=len(a_), parity_dlogit_max=float(a_.max()), parity_dlogit_exact_share=float((a_ == 0).mean()),
                  parity_rank_equal_share=float(e_.mean()), parity_both_share=float(((a_ <= 0.5) & (e_ > 0)).mean()),
                  parity_W_n=len(w), parity_W_absdiff_max=float(w.max()), parity_W_exact_share=float((w == 0).mean()),
                  parity_W_share_le_0p5=float((w <= 0.5).mean()))
        if ck['parity_both_share'] < 0.95: log('WARN parity: gold logit / rank vs a40 below 0.95', json.dumps(ck))
        if ck['parity_W_share_le_0p5'] < 0.95: log('WARN parity: W vs a40 below 0.95', json.dumps(ck))
    elif k == PARITY and not C.tiny: log('WARN parity shard has no a40 reference rows')
    return d, dict(check=ck, script_sha256=sha(__file__), sample_sha256=sha(sample_path()), shard=k)   # prereg41 / deviations sha come via C.env


def out_path(k): return P['out'] / f'shard_{k:03d}.npz'


def work(a, tiny=False):
    check_prereg(); units = []
    for x in a.shards.replace('_', ',').split(','):
        x = x.strip()
        if x == str(PARITY): units.append(PARITY)
        elif x: units += A.parse_shards(None if x == 'all' else x, n_shards())
    t0 = time.monotonic()
    miss, C = A.work(units, out_path, compute, max_minutes=a.max_minutes, tiny=tiny, tag='a41')
    log('TIMING total_s', round(time.monotonic() - t0, 1), 'units', units, 'missing', miss)
    return miss


# ------------------------------------------------------------------ precheck (CPU)
def precheck(a=None):
    import pandas as pd
    check_prereg(); s = load_sample(); G = W40.gb(); C = A.make_ctx(tiny=True); setup(C)
    m = s[~s.parity]; rows = []; bad = []
    for r in s.itertuples():
        chs = {c: G.chain(C, r.paper_id, c) for c in CONDS}
        if any(v is None for v in chs.values()): bad.append(r.paper_id); continue
        t = chs['true']
        rows.append(dict(paper_id=r.paper_id, shard=r.shard, parity=r.parity, len_true=len(t['ids']),
                         len_max=max(len(v['ids']) for v in chs.values()), sfi=t['sfi'], n_title_true=len(t['tpos']),
                         gold_same=all(v['gold'] == t['gold'] for v in chs.values()),
                         ps_after_p0=all(v['pos']['PS'] > v['pos']['P0'] for v in chs.values()),
                         ext_same=all(v['ext'] == t['ext'] for v in chs.values()), no_title_delete=len(chs['delete']['tpos']) == 0))
    df = pd.DataFrame(rows)
    B = A.Boot(nb=10, seed=0)
    tight = B.meta.group_tight.reindex(m.paper_id).to_numpy(); cb = B.meta.citation_bin.reindex(m.paper_id).to_numpy()
    nt = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'role'])
    t0 = nt[(nt.author_index == 0) & (nt.token_index == 0)].set_index('paper_id').role
    ct = pd.crosstab(m.citation_bin, m.group)
    rep = dict(n=len(s), n_main=len(m), chain_none=len(bad), group_eq_tight=float((m.group.to_numpy() == tight).mean()),
               bin_eq_cohort=float((m.citation_bin.to_numpy() == cb).mean()), equal_counts_per_bin=bool((ct.target == ct.control).all()),
               pairs_complete=bool((m.groupby('pair_id').group.nunique() == 2).all() and m.pair_id.value_counts().eq(2).all()),
               gold_same_all_conds=float(df.gold_same.mean()), ps_after_p0=float(df.ps_after_p0.mean()), ext_same=float(df.ext_same.mean()),
               delete_has_no_title=float(df.no_title_delete.mean()), title_tokens_min=int(df.n_title_true.min()),
               len_true_mean=float(df.len_true.mean()), len_max=int(df.len_max.max()), sfi_counts=df.sfi.value_counts().to_dict(),
               shards=int(m.shard.max()) + 1, per_shard_min_max=[int(m.shard.value_counts().min()), int(m.shard.value_counts().max())],
               bins=ct.to_dict(), fa_type_by_group=pd.crosstab(m.paper_id.map(t0), m.group).to_dict(),
               parity_eq_a40_shard0=bool(set(s[s.parity].paper_id) == set(np.load(A40_RAW / 'shard_000.npz')['paper_id'])) if (A40_RAW / 'shard_000.npz').exists() else None)
    fill = W40.candidate_sets(m.paper_id.to_numpy(), [tuple(C.ctx[p][0][2]) for p in m.paper_id],
                              np.array([W40.chs_sfi(C, p) for p in m.paper_id]))[2]
    rep.update(set_ii_min=int(fill[:, 2].min()), set_ii_share_same_given=float(fill[:, 0].mean() / 49), set_ii_full_same_given=float((fill[:, 0] >= 49).mean()))
    for k, v in rep.items(): log('precheck', k, v)
    if bad: log('WARN chain None for', len(bad), bad[:5])
    if rep['set_ii_min'] < 49: log('WARN check: some papers have fewer than 49 set-ii distractors', rep['set_ii_min'])
    if not rep['equal_counts_per_bin'] or not rep['pairs_complete']: log('WARN sample: unequal bin counts or incomplete pairs')
    P['out'].mkdir(parents=True, exist_ok=True); df.to_csv(P['out'] / 'precheck_units.csv', index=False)
    (P['out'] / 'precheck.json').write_text(json.dumps(rep, indent=1, default=str)); log('PRECHECK DONE')


# ------------------------------------------------------------------ estimators
def tc_eq(B, pids, v, grp, bins, min_n=1):
    """equal-bin-weight within-bin target - control (sec. 4); bins need >= min_n papers per group. Returns est, boot, bins used."""
    v = np.asarray(v, float); ok = np.isfinite(v); pids, v, grp, bins = np.asarray(pids)[ok], v[ok], np.asarray(grp)[ok], np.asarray(bins)[ok]
    Wt = B.W(pids); est, bt, used = [], [], []
    for b in [b for b in BINS if b in set(bins)]:
        it = (bins == b) & (grp == 'target'); ic = (bins == b) & (grp == 'control')
        if it.sum() < min_n or ic.sum() < min_n: continue
        est.append(v[it].mean() - v[ic].mean()); used.append(b)
        with np.errstate(invalid='ignore', divide='ignore'):
            bt.append((Wt[:, it] @ v[it]) / Wt[:, it].sum(1) - (Wt[:, ic] @ v[ic]) / Wt[:, ic].sum(1))
    if not est: return np.nan, np.full(B.nb, np.nan), []
    bt = np.stack(bt); bt[~np.isfinite(bt)] = np.nan
    return float(np.mean(est)), bt.mean(0), used          # NaN if any bin has zero weight in a draw (C41-f)


def paired(B, pt, pc, vt, vc):
    """paired difference per pair; bootstrap weight = count(target team) x count(control team) (C41-d)."""
    d = np.asarray(vt, float) - np.asarray(vc, float); ok = np.isfinite(d); d = d[ok]
    Wp = B.W(np.asarray(pt)[ok]) * B.W(np.asarray(pc)[ok])
    with np.errstate(invalid='ignore', divide='ignore'): b = (Wp @ d) / Wp.sum(1)
    return float(d.mean()), b, int(ok.sum())


def slope(B, pids, x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); ok = np.isfinite(x) & np.isfinite(y); x, y, pids = x[ok], y[ok], np.asarray(pids)[ok]
    def wls(w):
        sw = w.sum(-1, keepdims=True); mx = (w * x).sum(-1, keepdims=True) / sw; my = (w * y).sum(-1, keepdims=True) / sw
        return ((w * (x - mx) * (y - my)).sum(-1) / (w * (x - mx) ** 2).sum(-1))
    return float(wls(np.ones((1, len(x))))[0]), wls(B.W(pids))


# ------------------------------------------------------------------ analysis (sec. 4-5)
def analyze(a):
    import pandas as pd
    root = Path(a.root) if a.root else P['out']; out = Path(a.out) if a.out else P['sum']; out.mkdir(parents=True, exist_ok=True)
    tiny = bool(getattr(a, 'tiny', False)); t0 = time.monotonic()
    ph = check_prereg(); s = load_sample(); smain = s[~s.parity].set_index('paper_id')
    D = W40.load_raw(root); pids = D['paper_id']; N = len(pids); ci_ = CONDS.index
    Gp = smain.group.reindex(pids).to_numpy(); bins = smain.citation_bin.reindex(pids).to_numpy()
    cit = smain.citations.reindex(pids).to_numpy().astype(float); pair = smain.pair_id.reindex(pids).to_numpy()
    T, Cn = Gp == 'target', Gp == 'control'
    B = A.Boot(nb=NB, seed=BSEED)
    grp_ok = bool((B.meta.group_tight.reindex(pids).to_numpy() == Gp).all())
    nt = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'role'])
    fa = nt[(nt.author_index == 0) & (nt.token_index == 0)].set_index('paper_id').role.reindex(pids).to_numpy()
    meta = dict(prereg41_sha256=ph, deviations41_sha256=dev_sha(), sample_sha256=sha(sample_path()), script_sha256=sha(__file__),
                a40_script_sha256=sha(W40.__file__), created=time.strftime('%Y-%m-%dT%H:%M:%S'),
                n=N, n_target=int(T.sum()), n_control=int(Cn.sum()), n_sample=int(len(smain)), shards=D['shards'], tiny=tiny,
                group_labels_eq_group_tight=grp_ok, bin_counts=pd.crosstab(bins, Gp).to_dict(),
                boot=dict(nb=NB, seed=BSEED, kind='author-team cluster bootstrap, one shared draw (a18b_common.Boot)'))
    mc = [m_.get('check', {}) for m_ in D['metas']]
    checks = dict(dla_sum_within_tol_share_min=min((c.get('dla_sum_within_tol_share') or 1) for c in mc),
                  skipped=sum(c.get('skipped', 0) for c in mc), parity=(D['parity_meta'] or {}).get('check'))
    # ---- W (fixed true-run final-norm scale), a40 sec. 4
    mlp, rms = D['mlp'].astype(float), D['rms'].astype(float); rT = rms[:, ci_('true')][:, None, :]
    def Dfix(cond):
        F = np.mean([mlp[:, ci_(c)] for c in FALSES], 0) if cond == 'false_mean' else mlp[:, ci_(cond)]
        return (mlp[:, ci_('true')] - F) * rT                                                       # [n, 64, pos]
    Dl = Dfix('false_0'); W = Dl[:, W_L].sum(1); Wm = Dfix('false_mean')[:, W_L].sum(1)
    # ---- probe, fitted on true-title rows of both groups together (a40 probe on all analysed papers)
    R, alph, pck = W40.probe(D, pids, tiny); checks['probe'] = pck
    np.savez(out / 'probe_perpaper.npz', R=R, paper_id=pids, layers=np.array(RES_L), conds=np.array(CONDS), group=Gp, alpha=alph)
    def TSm(cond='false_0', si=1, mi=1):
        F = np.mean([R[:, :, ci_(c), si, mi] for c in FALSES], 0) if cond == 'false_mean' else R[:, :, ci_(cond), si, mi]
        return R[:, :, ci_('true'), si, mi] - F                                                      # [layer, pos, n]
    pl = [RES_L.index(l) for l in PR_L]
    Pp = TSm()[pl].mean(0); Pm = TSm('false_mean')[pl].mean(0)                                       # [pos, n]
    U = {'U1': W[:, 1] - W[:, 0], 'U2': Pp[0], 'U3': W[:, 0]}
    # ---- primary family (sec. 4)
    tcr = {k: tc_eq(B, pids, v, Gp, bins) for k, v in U.items()}
    e1, b1, bu1 = tcr['U1']; e2, b2, bu2 = tcr['U2']; e3, b3, bu3 = tcr['U3']
    p1 = A.Boot.p(b1); p2 = A.Boot.p(b2); p3 = max(W40.p_one(b3, '+', D3), W40.p_one(b3, '-', D3))
    lev, rej = W40.holm(np.array([p1, p2, p3]))
    h1, h2, h3 = W40.ci_at(b1, lev[0]), W40.ci_at(b2, lev[1]), W40.ci_at(b3, lev[2])
    v1 = W40.verdict(e1, rej[0], h1, D1); v2 = W40.verdict(e2, rej[1], h2, D2)
    u3b = W40.inside(h3, D3)
    if u3b: v3 = 'the P0 push does not differ by recognition (bounded)'
    elif np.isfinite(h3[0]) and h3[0] > 0: v3 = 'not bounded: TC of the P0 push > 0 (Holm CI above 0)'
    elif np.isfinite(h3[1]) and h3[1] < 0: v3 = 'not bounded: TC of the P0 push < 0 (Holm CI below 0)'
    else: v3 = 'not bounded (inconclusive: Holm CI crosses ±0.5)'
    nan_draws = {k: int((~np.isfinite(v[1])).sum()) for k, v in tcr.items()}
    checks['tc_nan_draws'] = nan_draws
    conf = [dict(test='U1', quantity='TC[W_PS − W_P0] (Σ L56–63 MLP push, fixed true-run scale; within-bin target − control, equal bin weights)',
                 delta=D1, estimate=e1, ci95=A.Boot.ci(b1), holm_level=lev[0], holm_ci=h1, p=p1, p_kind='two-sided bootstrap',
                 rejected=bool(rej[0]), verdict=v1, bins=len(bu1)),
            dict(test='U2', quantity='TC[P_P0] (probe mean TS-MRR L56–62, set ii)', delta=D2, estimate=e2, ci95=A.Boot.ci(b2),
                 holm_level=lev[1], holm_ci=h2, p=p2, p_kind='two-sided bootstrap', rejected=bool(rej[1]), verdict=v2, bins=len(bu2)),
            dict(test='U3', quantity='TC[W_P0] inside (−0.5, +0.5)', delta=D3, estimate=e3, ci95=A.Boot.ci(b3), holm_level=lev[2],
                 holm_ci=h3, p=p3, p_kind='TOST (max of one-sided bootstrap p vs ±0.5)', rejected=bool(rej[2]), verdict=v3, bins=len(bu3))]
    pd.DataFrame([{k: (json.dumps([float(x) for x in v]) if isinstance(v, tuple) else v) for k, v in r.items()} for r in conf]).to_csv(out / 'confirmatory.csv', index=False)
    # ---- readings (sec. 4, literal)
    readings = []
    if v1 == 'supported' and v2 == 'supported':
        readings.append('U1 and U2 supported → "readable but not written is recognition-specific: recognised papers carry more readable first-author '
                        'information at the initial position and a larger write-out gap than citation-matched unrecognised papers".')
    if v1 != 'supported' and W40.inside(h1, D1):
        readings.append('U1 not supported and its Holm CI inside (−δ, +δ) → "the write-out asymmetry is a general name-writing behaviour, not specific to '
                        'recognised papers" (the locked a40 headline then describes name writing in general, not "knows but cannot say").')
    if v2 == 'no effect (bounded)': readings.append('U2 not supported (bounded) → "P0 readability is not recognition-specific".')
    if u3b: readings.append('U3 bounded → "absence of a P0 push holds equally in both groups".')
    if len(readings) == 0:
        readings.append('None of the fixed readings applies (no reading is triggered by the verdicts above); report the estimates and verdicts only.')
    readings.append('Any story / table / deck change needs user approval.')
    # ---- secondary (sec. 5; no adjustment)
    sec = []
    def put(name, est, b, n=None, extra=None):
        lo, hi = A.Boot.ci(b); row = dict(quantity=name, estimate=est, lo=lo, hi=hi, n=n, p=A.Boot.p(b)); row.update(extra or {}); sec.append(row)
        return row
    def pm(name, v, m, extra=None):
        e, b = B.mean(pids[m], v[m]); return put(name, e, b, int((m & np.isfinite(v)).sum()), extra)
    qty = {'W_P0': W[:, 0], 'W_PS': W[:, 1], 'W_PS − W_P0': W[:, 1] - W[:, 0], 'P_P0': Pp[0], 'P_PS': Pp[1]}
    for gname, gm in (('target', T), ('control', Cn)):
        for nm, v in qty.items(): pm(f'{nm} [{gname}]', v, gm, dict(section='per-group'))
    for nm in ('W_PS', 'P_PS'):
        e, b, bu = tc_eq(B, pids, qty[nm], Gp, bins); put(f'TC[{nm}] (equal bin weights)', e, b, N, dict(section='per-group', bins=len(bu)))
    # false_mean in place of false_0
    qm = {'W_PS − W_P0': Wm[:, 1] - Wm[:, 0], 'P_P0': Pm[0], 'W_P0': Wm[:, 0], 'W_PS': Wm[:, 1], 'P_PS': Pm[1]}
    for nm, v in qm.items():
        e, b, bu = tc_eq(B, pids, v, Gp, bins); put(f'TC[{nm}], true − mean(false_0…4)', e, b, N, dict(section='false_mean', bins=len(bu)))
        for gname, gm in (('target', T), ('control', Cn)): pm(f'{nm}, true − mean(false_0…4) [{gname}]', v, gm, dict(section='false_mean'))
    # paired nearest-log-citation analysis
    pdf = pd.DataFrame(dict(pid=pids, g=Gp, pair=pair, i=np.arange(N)))
    pv = pdf.pivot_table(index='pair', columns='g', values='i', aggfunc='first').dropna().astype(int)
    it_, ic_ = pv['target'].to_numpy(), pv['control'].to_numpy()
    for k, nm in (('U1', 'W_PS − W_P0'), ('U2', 'P_P0'), ('U3', 'W_P0')):
        e, b, n = paired(B, pids[it_], pids[ic_], U[k][it_], U[k][ic_])
        extra = dict(section='paired', p_tost=max(W40.p_one(b, '+', D3), W40.p_one(b, '-', D3)) if k == 'U3' else None)
        put(f'paired T − C [{nm}] ({k})', e, b, n, extra)
    sec.append(dict(quantity='pairs: mean |Δ log(1+citations)|', estimate=float(np.abs(np.log1p(cit[it_]) - np.log1p(cit[ic_])).mean()),
                    lo=np.nan, hi=np.nan, n=len(it_), p=np.nan, section='paired'))
    # name-type strata (C41-g)
    ntab = []
    for ft in ('initial_first', 'given_first'):
        for gname, gm in (('target', T), ('control', Cn)):
            mm = gm & (fa == ft)
            for nm, v in qty.items():
                r = pm(f'{nm} [{gname}, {ft}]', v, mm, dict(section='name-type')); ntab.append(dict(type=ft, group=gname, **r))
        for k, nm in (('U1', 'W_PS − W_P0'), ('U2', 'P_P0'), ('U3', 'W_P0')):
            ms = fa == ft; e, b, bu = tc_eq(B, pids[ms], U[k][ms], Gp[ms], bins[ms])
            r = put(f'TC[{nm}] within {ft} (bins with ≥1 per group)', e, b, int(ms.sum()), dict(section='name-type', bins=len(bu)))
            ntab.append(dict(type=ft, group='TC', **r))
    other = {str(k): int(v) for k, v in pd.Series(fa).value_counts().items() if k not in ('initial_first', 'given_first')}
    two = {}
    for nm in ('W_P0', 'P_P0'):
        v = qty[nm]; a_, b_ = T & (fa == 'initial_first'), T & (fa == 'given_first')
        ea, ba = B.mean(pids[a_], v[a_]); eb, bb = B.mean(pids[b_], v[b_])
        la, lb = A.Boot.ci(ba), A.Boot.ci(bb); sa, sb = (la[0] > 0 or la[1] < 0), (lb[0] > 0 or lb[1] < 0)
        dd = bb - ba; r = put(f'{nm} given_first − initial_first [target]', eb - ea, dd, int(a_.sum() + b_.sum()), dict(section='name-type'))
        two[nm] = dict(initial_first=ea, given_first=eb, sig_initial=bool(sa), sig_given=bool(sb), sign_differs=bool(np.sign(ea) != np.sign(eb)),
                       differs_rule=bool((np.sign(ea) != np.sign(eb)) or (sa != sb)), diff=eb - ea, diff_ci=[r['lo'], r['hi']])
    two['two_mechanisms_suggested'] = bool(two['W_P0']['differs_rule'] and two['P_P0']['differs_rule'])
    two['other_roles_excluded'] = other
    # citation moderator within target
    lc = np.log2(1 + cit)
    for k, nm in (('U1', 'W_PS − W_P0'), ('U2', 'P_P0'), ('U3', 'W_P0')):
        e, b = slope(B, pids[T], lc[T], U[k][T]); put(f'slope of {nm} on log2(1+citations) [target]', e, b, int(T.sum()), dict(section='moderator'))
    # per-bin table (descriptive)
    for bn in BINS:
        for nm, v in (('W_PS − W_P0', U['U1']), ('P_P0', U['U2']), ('W_P0', U['U3'])):
            mt, mc_ = T & (bins == bn), Cn & (bins == bn)
            if mt.sum() and mc_.sum():
                sec.append(dict(quantity=f'per-bin {bn}: {nm} target − control', estimate=float(np.nanmean(v[mt]) - np.nanmean(v[mc_])), lo=np.nan, hi=np.nan,
                                n=int(mt.sum() + mc_.sum()), p=np.nan, section='per-bin'))
    # per-layer curves by group
    curves = []
    for gname, gm in (('target', T), ('control', Cn)):
        for l in range(NL):
            for q in range(2):
                e, b = B.mean(pids[gm], Dl[gm, l, q]); lo, hi = A.Boot.ci(b); curves.append(dict(kind='D_fixed', group=gname, layer=l, pos=POS[q], est=e, lo=lo, hi=hi))
        TS = TSm()
        for li, l in enumerate(RES_L):
            for q in range(2):
                e, b = B.mean(pids[gm], TS[li, q, gm]); lo, hi = A.Boot.ci(b); curves.append(dict(kind='TS_MRR_setii', group=gname, layer=l, pos=POS[q], est=e, lo=lo, hi=hi))
    cv = pd.DataFrame(curves); cv.to_csv(out / 'curves.csv', index=False)
    secdf = pd.DataFrame(sec); secdf.to_csv(out / 'secondary.csv', index=False)
    ntdf = pd.DataFrame(ntab); ntdf.to_csv(out / 'nametype.csv', index=False)
    fig_path = out / 'a41_W_probe_by_group.png'; plot(cv, conf, fig_path, int(T.sum()), int(Cn.sum()))
    res = dict(meta=meta, checks=checks, confirmatory=conf, readings=readings, secondary=sec, two_mechanisms=two,
               deviations_file=str(DEVF))
    (out / 'results.json').write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else (list(o) if isinstance(o, (tuple, np.ndarray)) else str(o))))
    report(out, meta, checks, conf, readings, secdf, ntdf, two, fig_path)
    log('ANALYSIS DONE', round(time.monotonic() - t0), 's', json.dumps([(c['test'], round(c['estimate'], 4), c['verdict']) for c in conf]))


def plot(cv, conf, f, nt, nc):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    col = {'P0': '#2a6fdb', 'PS': '#d9480f'}; ls = {'target': '-', 'control': '--'}; grey = '#8a8f98'
    fig, ax = plt.subplots(1, 2, figsize=(14, 5.4)); c = {r['test']: r for r in conf}
    a0 = ax[0]; a0.axvspan(55.5, 63.5, color='#f1f3f5', zorder=0)
    for g in ('target', 'control'):
        for q in ('P0', 'PS'):
            x = cv[(cv.kind == 'D_fixed') & (cv.group == g) & (cv.pos == q) & (cv.layer >= 40)].sort_values('layer')
            a0.fill_between(x.layer, x.lo, x.hi, color=col[q], alpha=0.12 if g == 'target' else 0.07, lw=0)
            a0.plot(x.layer, x.est, ls[g], marker='o' if g == 'target' else None, ms=3, lw=1.6, color=col[q])
            a0.annotate(f'{q} {g}', (x.layer.iloc[-1], x.est.iloc[-1]), xytext=(5, 0), textcoords='offset points', color=col[q], fontsize=9, va='center', weight='bold')
    a0.axhline(0, color=grey, lw=0.8); yl = a0.get_ylim()
    a0.text(59.5, yl[1] - 0.04 * (yl[1] - yl[0]), 'W window L56–63', ha='center', color='#495057', fontsize=9)
    a0.text(0.02, 0.97, f"① TC[W_PS − W_P0] = {c['U1']['estimate']:+.2f}   ③ TC[W_P0] = {c['U3']['estimate']:+.2f}", transform=a0.transAxes, va='top', fontsize=9.5)
    a0.set_title('Title-specific MLP push on the gold token per layer, target (solid) vs control (dashed)', fontsize=10)
    a0.set_xlabel('layer'); a0.set_ylabel('D_q,l (logit)')
    a1 = ax[1]; a1.axvspan(55.5, 62.5, color='#f1f3f5', zorder=0)
    for g in ('target', 'control'):
        for q in ('P0', 'PS'):
            x = cv[(cv.kind == 'TS_MRR_setii') & (cv.group == g) & (cv.pos == q)].sort_values('layer')
            a1.fill_between(x.layer, x.lo, x.hi, color=col[q], alpha=0.12 if g == 'target' else 0.07, lw=0)
            a1.plot(x.layer, x.est, ls[g], marker='o' if g == 'target' else None, ms=3, lw=1.6, color=col[q])
            a1.annotate(f'{q} {g}', (x.layer.iloc[-1], x.est.iloc[-1]), xytext=(5, 0), textcoords='offset points', color=col[q], fontsize=9, va='center', weight='bold')
    a1.axhline(0, color=grey, lw=0.8); yl = a1.get_ylim()
    a1.text(59, yl[1] - 0.04 * (yl[1] - yl[0]), 'P window L56–62', ha='center', color='#495057', fontsize=9)
    a1.text(0.02, 0.97, f"② TC[P_P0] = {c['U2']['estimate']:+.3f}", transform=a1.transAxes, va='top', fontsize=9.5)
    a1.set_title('Linear probe TS-MRR = MRR(true) − MRR(false_0), 50 candidates (set ii)', fontsize=10)
    a1.set_xlabel('layer (block output)'); a1.set_ylabel('TS-MRR')
    for axx in ax: axx.spines[['top', 'right']].set_visible(False)
    fig.text(0.5, -0.03, r'$\mathrm{TC}[x]=\frac{1}{11}\sum_{b}(\bar{x}^{target}_{b}-\bar{x}^{control}_{b}),\quad D_{q,l}=(\mathrm{mlp}^{true}_{l}-\mathrm{mlp}^{false_0}_{l})\cdot w_{gold}(q)\,\mathrm{rms}^{true}(q)$',
             ha='center', color=grey, fontsize=10)
    fig.text(0.5, -0.08, rf'$n={nt}$ target, $n={nc}$ control (equal counts in each of 11 citation bins); author-team bootstrap 2,000, 95% CI bands', ha='center', color=grey, fontsize=10)
    fig.text(0.5, -0.13, 'TC > 0: recognised papers show more of the quantity than citation-matched unrecognised papers', ha='center', color=grey, fontsize=9.5)
    fig.tight_layout(); fig.savefig(f, dpi=150, bbox_inches='tight'); plt.close(fig)


def report(out, meta, checks, conf, readings, sec, ntdf, two, fig):
    f3 = lambda x: f'{x:+.3f}' if x is not None and np.isfinite(x) else 'nan'
    L = ['# Addendum 41 (LOCKED) — is "readable but not written" specific to recognised papers? (citation-matched target vs control)', '',
         f'Run {meta["created"]}; prereg sha256 {meta["prereg41_sha256"]} (verified); deviations file sha256 {str(meta["deviations41_sha256"])[:16]}…; '
         f'sample sha256 {meta["sample_sha256"][:16]}…; script sha256 {meta["script_sha256"][:16]}…; shards {len(meta["shards"])} (parity shard 99 excluded); '
         f'papers analysed {meta["n"]} of {meta["n_sample"]} (target {meta["n_target"]}, control {meta["n_control"]}); group labels = group_tight: '
         f'{meta["group_labels_eq_group_tight"]}. Intervals: {meta["boot"]["kind"]}, {meta["boot"]["nb"]} draws, seed {meta["boot"]["seed"]}; percentile.'
         + (' **TINY TEST — random model, numbers meaningless.**' if meta['tiny'] else ''), '',
         f'Bin counts (target = control by design): {json.dumps(meta["bin_counts"])}', '',
         '## 1. Primary family (Holm over 3, α = 0.05; TC = within-citation-bin target − control, equal bin weights)', '',
         '| test | quantity | δ | estimate | 95% CI | Holm level | Holm-adj. CI | p | rejected | verdict |', '|---|---|---|---|---|---|---|---|---|---|']
    for r in conf:
        L.append(f'| {r["test"]} | {r["quantity"]} | {r["delta"]} | **{f3(r["estimate"])}** | [{f3(r["ci95"][0])}, {f3(r["ci95"][1])}] | {r["holm_level"]:.4f} | '
                 f'[{f3(r["holm_ci"][0])}, {f3(r["holm_ci"][1])}] | {r["p"]:.4f} ({r["p_kind"]}) | {r["rejected"]} | **{r["verdict"]}** |')
    L += ['', '## 2. Readings (fixed at the lock, applied literally)', ''] + [f'- {r}' for r in readings]
    L += ['', '## 3. Secondary (pre-specified, no adjustment; 95% CI)', '']
    for secname, title in (('per-group', 'Per-group values'), ('paired', 'Paired nearest-log-citation analysis'),
                           ('false_mean', 'Mean of false_0…4 in place of false_0'), ('moderator', 'Citation as a continuous moderator (target)'),
                           ('per-bin', 'Per-bin target − control (descriptive, point estimates)')):
        L += [f'### {title}', '', '| quantity | estimate | 95% CI | p | n |', '|---|---|---|---|---|']
        for r in sec[sec.section == secname].itertuples():
            extra = f' (TOST p {r.p_tost:.4f})' if hasattr(r, 'p_tost') and r.p_tost is not None and isinstance(r.p_tost, float) and np.isfinite(r.p_tost) else ''
            pp_ = f'{r.p:.4f}' if r.p is not None and np.isfinite(r.p) else ''
            L.append(f'| {r.quantity} | {f3(r.estimate)} | [{f3(r.lo)}, {f3(r.hi)}] | {pp_}{extra} | {"" if r.n is None or (isinstance(r.n, float) and np.isnan(r.n)) else int(r.n)} |')
        L.append('')
    L += ['### Name-type strata (first author token 0: initial_first / given_first)', '',
          '| type | group | quantity | estimate | 95% CI | n |', '|---|---|---|---|---|---|']
    for r in ntdf.itertuples():
        L.append(f'| {r.type} | {r.group} | {r.quantity} | {f3(r.estimate)} | [{f3(r.lo)}, {f3(r.hi)}] | {r.n} |')
    L += ['', '| target: type difference (given_first − initial_first) | estimate | 95% CI | n |', '|---|---|---|---|']
    for r in sec[(sec.section == 'name-type') & sec.quantity.str.contains('given_first − initial_first')].itertuples():
        L.append(f'| {r.quantity} | {f3(r.estimate)} | [{f3(r.lo)}, {f3(r.hi)}] | {r.n} |')
    L += ['', f'"Two mechanisms" rule (a40 follow-up B; both W_P0 and P_P0 must differ by type in target in sign or significance): '
          f'W_P0 differs {two["W_P0"]["differs_rule"]}, P_P0 differs {two["P_P0"]["differs_rule"]} → two mechanisms suggested: '
          f'**{two["two_mechanisms_suggested"]}**. Other first-token roles excluded from the strata: {json.dumps(two["other_roles_excluded"])}.', '',
          '## 4. Checks (WARN only; numbers and thresholds kept)', '',
          f'- Parity shard 99 vs stored a40 shard 0 (thresholds: |Δ gold logit| ≤ 0.5 and rank equal on ≥ 0.95 of rows; |Δ W| ≤ 0.5 on ≥ 0.95): '
          f'{json.dumps(checks.get("parity"), default=str)}.',
          f'- DLA sum = gold logit (tolerance 0.5 + 0.02|logit|): min share within tolerance over analysed shards {checks["dla_sum_within_tol_share_min"]}; '
          f'papers skipped by the chain rule {checks["skipped"]}.',
          f'- Probe alpha not at grid edge; 49 distractors per paper: {json.dumps(checks.get("probe"), default=str)}.',
          f'- Bootstrap draws dropped (a bin/group with zero weight): {json.dumps(checks.get("tc_nan_draws"))}.',
          '- Tiny CPU full-pipeline test: see PROGRESS.md / logs (run before the GPU trial).', '',
          f'Figure: `{Path(fig).name}` (left: D_q,l per layer by group and position; right: probe TS-MRR per layer by group and position).', '',
          '## 5. Exploratory (post hoc, not part of the locked tests)', '', '- (none added by the analysis script; see below if any)', '',
          '## 6. Limits (stated in the prereg, sec. 8)', '',
          '- "Recognised" is defined by Stage 10/11 outputs (group_tight), not independently; controls are scarce above 512 citations, so the high-citation '
          'range rests on few bins (513-1024: 22 pairs, 1025-2048: 29 pairs); teacher forcing, one prompt format, direct effects only, weak probe (±0.03 MRR in '
          'a40); papers from addenda 16/39 are reused (different prompts).']
    (out / 'report.md').write_text('\n'.join(L) + '\n')


# ------------------------------------------------------------------ tiny
def tiny(a):
    root = Path(a.root); P['cfg'] = root / 'config'; P['out'] = root / 'raw'; P['sum'] = root / 'summary'
    TINY['on'] = True; TINY['npap'] = a.npap
    if not sample_path().exists(): freeze()
    class X: pass
    w = X(); w.shards = 'all'; w.max_minutes = a.max_minutes
    miss = work(w, tiny=True)
    w.shards = '99'; work(w, tiny=True)
    n_before = len(list(P['out'].glob('shard_*.npz'))); w.shards = '0'; work(w, tiny=True)
    log('tiny skip-if-done: files before/after', n_before, len(list(P['out'].glob('shard_*.npz'))))
    y = X(); y.root = str(P['out']); y.out = str(P['sum']); y.tiny = True
    analyze(y); log('TINY DONE', 'missing', miss)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--shards', default='0,99')
    ap.add_argument('--max-minutes', type=float, default=50); ap.add_argument('--root'); ap.add_argument('--out')
    ap.add_argument('--npap', type=int, default=4); ap.add_argument('--tiny', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'freeze': freeze(a)
    elif a.cmd == 'precheck': precheck(a)
    elif a.cmd == 'work': work(a)
    elif a.cmd == 'remaining':
        check_prereg(); print('missing', [k for k in list(range(n_shards())) + [PARITY] if not out_path(k).exists()])
    elif a.cmd == 'analyze': analyze(a)
    elif a.cmd == 'tiny': tiny(a)
    else: raise SystemExit('unknown command')


if __name__ == '__main__':
    main()
