"""Addendum 40 (LOCKED 2026-12-02): readable but not written - is the title-specific first-author information present at the
initial position (P0) while the late MLPs write no title-specific push toward the initial there (unlike at PS)?

Plan (the contract): /scratch/zhang.zhiqi2/jlens/391_groups/config/prereg_addendum40.md, sha256 checked at every start, never
edited; recorded in every output meta. New file 2026-12-02. Read-only imports (never edited): a18b_common (Ctx, work, Boot,
final_logits), genbattery.chain (chain prompt, P0/PS positions and gold tokens, exactly as g1), p0ps_probe (ridge, alpha CV,
embeddings, cohort first authors), 14_groups/prereg16_a16.py (allocate, cite_lo).

Commands:
  freeze                      draw the fresh sample (CPU; refuses to overwrite)            -> 391_groups/config/prereg40_*
  precheck                    CPU: chain rule, positions, golds, title positions, candidate-set fill (WARN only)
  tiny --root DIR             whole pipeline on a random 64-layer Qwen3-shaped model (CPU) incl. analysis and skip-if-done
  work --shards 0,99|all [--max-minutes M]                                                  -> 381_stage13/raw/a40/shard_KKK.npz
  remaining
  analyze [--root DIR --out DIR]                                                            -> 381_stage13/summary_a40/
Only code crashes exit non-zero; every numeric check is a WARN (numbers and thresholds kept).
"""
import argparse, hashlib, json, os, sys, time
from pathlib import Path
import numpy as np

H = Path.home() / 'jlens_work'; J = Path('/scratch/zhang.zhiqi2/jlens')
sys.path.insert(0, str(H / '13_stage13'))
import a18b_common as A

CFG = J / '391_groups/config'
PREREG = CFG / 'prereg_addendum40.md'; PREREG_SHA = '729ffee25cc9738d1cbef78413a6136073da7a08de0ae5c7d13a708a9d345a06'
P = dict(cfg=Path(os.environ.get('A40_CFG', CFG)), out=Path(os.environ.get('A40_OUT', A.R13 / 'raw/a40')),
         sum=Path(os.environ.get('A40_SUM', A.R13 / 'summary_a40')))
SEED, PER_SHARD, QUOTA, PARITY = 1240, 25, {'target': 300, 'control': 300}, 99
CONDS = ['true', 'false_0', 'delete', 'false_1', 'false_2', 'false_3', 'false_4']; FALSES = ['false_0', 'false_1', 'false_2', 'false_3', 'false_4']
POS = ['P0', 'PS']; NL = 64; RES_L = list(range(44, 63)); W_L = list(range(56, 64)); PR_L = list(range(56, 63)); G4_L = list(range(50, 64))
NB, BSEED, ALPHA, D1, D3 = 2000, 40, 0.05, 0.5, 0.01
CAND_SEED = 20261202                          # as p0ps_probe.py (candidate draws)
TINY = {'on': False, 'npap': None}


def log(*x): print(time.strftime('%Y-%m-%dT%H:%M:%S'), 'a40', *x, flush=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sample_path(): return P['cfg'] / 'prereg40_sample.parquet'


def check_prereg():
    h = sha(PREREG)
    if h != PREREG_SHA: raise SystemExit(f'PREREG 40 CHANGED {h}')
    return h


_M = {}
def a16():
    if 'a16' not in _M: _M['a16'] = A.load_mod(H / '14_groups/prereg16_a16.py', 'a16_for_a40')
    return _M['a16']
def gb():
    if 'gb' not in _M:
        import genbattery; _M['gb'] = genbattery
    return _M['gb']
def pp():
    if 'pp' not in _M:
        import p0ps_probe; _M['pp'] = p0ps_probe
    return _M['pp']


# ------------------------------------------------------------------ chain rule (genbattery.chain lines 90-95, without the model)
class _Rule:
    def __init__(self):
        import pandas as pd
        s11 = A.s11(); _, toks = s11.cohort(); self.ctx = s11.contexts_of(toks)
        rt = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['row_id', 'role']); self.role = dict(zip(rt.row_id, rt.role))

    def ok(self, pid):
        ctx = self.ctx.get(pid)
        if not ctx or ctx[0][0] != 0: return False
        roles = [self.role[r] for r in ctx[0][1]]
        return 'surname_first' in roles and roles.index('surname_first') >= 1


# ------------------------------------------------------------------ freeze (sec. 2)
def freeze(a=None):
    import pandas as pd
    check_prereg(); M = a16(); f = sample_path()
    if f.exists(): raise SystemExit(f'{f} exists; refusing to overwrite')
    p = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'group_tight', 'citation_bin'])
    s6 = pd.read_parquet(A.CFG / 'sample600.parquet')
    e39 = pd.read_parquet(CFG / 'prereg39_sample.parquet'); e16 = pd.read_parquet(CFG / 'prereg16_sample_B.parquet')
    excl = set(s6.paper_id)
    for df in (e39, e16):
        for c in [c for c in df.columns if c == 'paper_id' or (c.startswith('ctrl') and c.endswith('paper_id'))]: excl |= set(df[c].dropna())
    rule = _Rule(); rng = np.random.default_rng(SEED)
    rec = dict(created=time.strftime('%Y-%m-%dT%H:%M:%S'), script_sha256=sha(__file__), prereg_sha256=PREREG_SHA, seed=SEED,
               frame='cohort papers with group_tight in {target, control} (= sample600 group definition; sample600 group == group_tight '
                     f'for all its papers: {bool((s6.merge(p, on="paper_id").group == s6.merge(p, on="paper_id").group_tight).all())})',
               share='per-group citation-bin counts of sample600 (30 per bin x 10 bins, all <= 1,024 citations); bins above 1,024 get 0',
               exclusions='paper_id and ctrl*_paper_id columns of sample600, prereg39_sample, prereg16_sample_B', n_excluded_ids=len(excl),
               rng_order='target bins (ascending citations) then control bins; per bin one rng.permutation of the bin candidates (paper_id order); '
                         'walk the permutation, papers failing the genbattery chain rule are replaced by the next draw')
    rows = []
    for g in ['target', 'control']:
        sh = s6[s6.group == g].citation_bin.value_counts().to_dict()
        sh = {b: v for b, v in sh.items() if M.cite_lo(b) <= 1024}
        cand = p[(p.group_tight == g) & ~p.paper_id.isin(excl)].sort_values('paper_id')
        avail = {b: int((cand.citation_bin == b).sum()) for b in sh}
        alloc, notes = M.allocate(sh, avail, QUOTA[g]); repl = {}; short = {}
        for b in sorted(sh, key=M.cite_lo):
            x = cand[cand.citation_bin == b].reset_index(drop=True); k = alloc[b]; got = []; nf = 0
            for i in rng.permutation(len(x)):
                if len(got) >= k: break
                pid = x.paper_id.iloc[i]
                if rule.ok(pid): got.append(pid)
                else: nf += 1
            repl[b] = nf
            if len(got) < k: short[b] = k - len(got)
            rows += [dict(paper_id=q, group=g, citation_bin=b) for q in got]
        rec[f'alloc_{g}'] = dict(alloc=alloc, notes=notes, candidates=int(len(cand)), avail=avail, replaced_chain_rule=repl, shortfall=short)
        log(g, alloc, notes, 'replaced', sum(repl.values()), 'short', short)
    s = pd.DataFrame(rows).sort_values('paper_id').reset_index(drop=True)
    s['shard'] = np.arange(len(s)) // PER_SHARD; s['parity'] = False
    par = s6.head(25)[['paper_id', 'group', 'citation_bin']].copy(); par['shard'] = PARITY; par['parity'] = True
    df = pd.concat([s, par], ignore_index=True)
    P['cfg'].mkdir(parents=True, exist_ok=True)
    df.to_parquet(f, index=False); h = sha(f); Path(str(f) + '.sha256').write_text(f'{h}  {f.name}\n'); os.chmod(f, 0o444)
    m = df[~df.parity]
    rec.update(n=len(m), n_shards=int(m.shard.max()) + 1, sha256=h, groups=m.group.value_counts().to_dict(),
               bins=pd.crosstab(m.citation_bin, m.group).to_dict(), parity_n=int(df.parity.sum()),
               parity_rule='first 25 rows of sample600 (= its shard 0); checks only, never analysed',
               overlap_with_exclusions=int(m.paper_id.isin(excl).sum()), chain_rule_fail_in_sample=int((~m.paper_id.map(rule.ok)).sum()))
    (P['cfg'] / 'prereg40_freeze.json').write_text(json.dumps(rec, indent=1, default=str)); log('frozen', json.dumps(rec, default=str)[:1500])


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


# ------------------------------------------------------------------ GPU work (sec. 3)
def setup(C):
    if getattr(C, '_a40', False): return
    m = C.model
    C.prompts['delete'] = C.s10.condition_prompts(A.R10, C.papers, 'delete')[0]       # as genbattery.setup, without the lens
    C.WU = m._lm_head.weight; C.gam = m._final_norm.weight.float()
    C.eps = float(getattr(m._final_norm, 'variance_epsilon', getattr(m._final_norm, 'eps', 1e-6)))
    C.g1ref = {}
    if not C.tiny:
        for f in sorted((A.R13 / 'raw/genbattery/g1').glob('shard_*.npz')):
            z = np.load(f); rt, rf = z['true__rms'][:, :2].astype(float), z['false_0__rms'][:, :2].astype(float)
            Tm, Fm = z['true__dla_mlp'][:, W_L, :2].astype(float).sum(1), z['false_0__dla_mlp'][:, W_L, :2].astype(float).sum(1)
            for i, q in enumerate(z['paper_id']):
                C.g1ref[q] = dict(cond={c: (z[f'{c}__gold_logit'][i, :2], z[f'{c}__rank_final'][i, :2]) for c in ('true', 'false_0', 'delete')},
                                  W_fixed=Tm[i] - Fm[i] / rf[i] * rt[i], W_own=Tm[i] - Fm[i])
    C.env['prereg40_sha256'] = PREREG_SHA; C._a40 = True


def one(C, ch):
    """one batch-1 forward: unscaled DLA of every attention / MLP block and the embedding on gamma*W_U[gold] at P0, PS;
    final-norm scale (rsqrt mean square of the block-63 output), final gold logit / rank; residual L44-L62 (fp16)."""
    torch = C.torch; m = C.model
    Pv = [ch['pos'][q] for q in POS]; gold = torch.tensor([ch['gold'][q] for q in POS], device=m.input_device)
    dev_u = C.WU.device; U = C.WU[gold.to(dev_u)].float() * C.gam.to(dev_u)[None]           # [2, d]
    rec = {'attn': {}, 'mlp': {}}; Pt = torch.tensor(Pv, device=m.input_device); hooks = []
    for l in range(NL):
        lay = m.layers[l]
        def ha(mod, i_, o, l=l):
            t = o if torch.is_tensor(o) else o[0]; v = t[0, Pt.to(t.device)].float(); rec['attn'][l] = (v * U.to(v.device)).sum(-1)
        def hm(mod, i_, o, l=l):
            t = o if torch.is_tensor(o) else o[0]; v = t[0, Pt.to(t.device)].float(); rec['mlp'][l] = (v * U.to(v.device)).sum(-1)
        hooks += [(lay.self_attn, ha), (lay.mlp, hm)]
    def he(mod, i_, o): rec['emb'] = (o[0, Pt.to(o.device)].float() * U.to(o.device)).sum(-1)
    hooks.append((m._embed_tokens, he))
    lg, acts = A.final_logits(C, ch['ids'], Pv, hooks=hooks, record_layers=RES_L + [63])
    lg = lg[0]; gv = lg.gather(-1, gold.to(lg.device)[:, None])[:, 0]
    rk = ((lg > gv[:, None]).sum(-1) + 1).cpu().numpy().astype(np.float64)
    h63 = acts[63][0, Pt.to(acts[63].device)].float(); rms = torch.rsqrt(h63.pow(2).mean(-1) + C.eps)
    R = torch.stack([acts[l][0, Pt.to(acts[l].device)].float().cpu() for l in RES_L], 1).half().numpy()   # [2, 19, d]
    acts = None
    return dict(mlp=torch.stack([rec['mlp'][l].to(dev_u) for l in range(NL)]).cpu().numpy(),
                attn=torch.stack([rec['attn'][l].to(dev_u) for l in range(NL)]).cpu().numpy(),
                emb=rec['emb'].to(dev_u).cpu().numpy(), rms=rms.cpu().numpy(), gold_logit=gv.float().cpu().numpy(), rank=rk, resid=R)


def compute(C, k):
    setup(C); G = gb(); pids = papers_of(k)
    out = {x: [] for x in ('mlp', 'attn', 'emb', 'rms', 'gold_logit', 'rank', 'resid')}; keep, A1, SFI, POSA, GOLD = [], [], [], [], []
    chk = dict(dla=[], dlogit=[], dlog10=[], rank_eq=[], W_fixed_absdiff=[], W_own_absdiff=[]); skipped = 0
    for pid in pids:
        chs = {c: G.chain(C, pid, c) for c in CONDS}
        if any(v is None for v in chs.values()): skipped += 1; continue
        res = {c: one(C, chs[c]) for c in CONDS}
        for x in out: out[x].append(np.stack([res[c][x] for c in CONDS]))
        ch = chs['true']; keep.append(pid); A1.append(json.dumps(ch['a1'])); SFI.append(ch['sfi'])
        POSA.append([[chs[c]['pos'][q] for q in POS] for c in CONDS]); GOLD.append([ch['gold'][q] for q in POS])
        for c in CONDS:
            r = res[c]; tot = (r['mlp'].sum(0) + r['attn'].sum(0) + r['emb']) * r['rms']
            chk['dla'] += list(np.abs(tot - r['gold_logit']) / (0.5 + 0.02 * np.abs(r['gold_logit'])))
        if pid in C.g1ref:
            ref = C.g1ref[pid]
            for c, (g0, r0) in ref['cond'].items():
                chk['dlogit'] += list(np.abs(res[c]['gold_logit'] - g0)); chk['rank_eq'] += list(res[c]['rank'] == r0)
                chk['dlog10'] += list(np.abs(np.log10(res[c]['rank']) - np.log10(r0)))
            T, F = res['true'], res['false_0']
            Wf = ((T['mlp'][W_L] - F['mlp'][W_L]).sum(0)) * T['rms']; Wo = T['mlp'][W_L].sum(0) * T['rms'] - F['mlp'][W_L].sum(0) * F['rms']
            chk['W_fixed_absdiff'] += list(np.abs(Wf - ref['W_fixed'])); chk['W_own_absdiff'] += list(np.abs(Wo - ref['W_own']))
    d = {x: np.stack(v) for x, v in out.items()}
    for x in ('mlp', 'attn', 'emb', 'rms', 'gold_logit'): d[x] = d[x].astype(np.float32)
    d.update(paper_id=np.array(keep), a1=np.array(A1), sfi=np.array(SFI), pos=np.array(POSA), gold=np.array(GOLD),
             conds=np.array(CONDS), positions=np.array(POS), res_layers=np.array(RES_L))
    ck = dict(n_papers=len(keep), skipped=skipped)
    x = np.array(chk['dla']); ck['dla_sum_within_tol_share'] = float((x <= 1).mean()) if len(x) else None
    if len(x) and (x <= 1).mean() < 0.99: log('WARN check 1b: DLA sum vs gold logit outside tolerance, share', 1 - (x <= 1).mean())
    if chk['dlogit']:
        a_ = np.array(chk['dlogit']); e_ = np.array(chk['rank_eq'], float)
        ck.update(parity_rows=len(a_), parity_dlogit_max=float(a_.max()), parity_dlogit_share_le_0p5=float((a_ <= 0.5).mean()),
                  parity_rank_equal_share=float(e_.mean()), parity_mean_abs_dlog10rank=float(np.mean(chk['dlog10'])),
                  parity_both_share=float(((a_ <= 0.5) & (e_ > 0)).mean()))
        # check 1 (sec. 7): gold logit within 0.5 (2 bf16 units at |logit| 32-64) and rank equal for >= 0.95 of rows (WARN only)
        if ck['parity_both_share'] < 0.95: log('WARN check 1: parity vs stored g1 below 0.95', json.dumps(ck))
        w = np.array(chk['W_fixed_absdiff']); wo = np.array(chk['W_own_absdiff'])
        ck.update(W_fixed_parity_n=len(w), W_fixed_absdiff_max=float(w.max()), W_fixed_absdiff_mean=float(w.mean()),
                  W_fixed_share_le_0p5=float((w <= 0.5).mean()), W_own_absdiff_max=float(wo.max()))
        if (w <= 0.5).mean() < 0.95: log('WARN check 2: recomputed fixed-scale W vs exploratory', json.dumps(ck))
    elif k == PARITY and not C.tiny: log('WARN parity shard has no g1 reference rows')
    return d, dict(check=ck, script_sha256=sha(__file__), sample_sha256=sha(sample_path()), shard=k)


def out_path(k): return P['out'] / f'shard_{k:03d}.npz'


def work(a, tiny=False):
    check_prereg(); units = []
    for x in a.shards.replace('_', ',').split(','):
        x = x.strip()
        if x == str(PARITY): units.append(PARITY)
        elif x: units += A.parse_shards(None if x == 'all' else x, n_shards())
    t0 = time.monotonic()
    miss, C = A.work(units, out_path, compute, max_minutes=a.max_minutes, tiny=tiny, tag='a40')
    log('TIMING total_s', round(time.monotonic() - t0, 1), 'units', units, 'missing', miss)
    return miss


# ------------------------------------------------------------------ precheck (CPU)
def precheck(a=None):
    import pandas as pd
    check_prereg(); s = load_sample(); G = gb(); C = A.make_ctx(tiny=True); setup(C)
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
    tight = A.Boot(nb=10, seed=0).meta.group_tight.reindex(m.paper_id).to_numpy()
    nt = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'role'])
    t0 = nt[(nt.author_index == 0) & (nt.token_index == 0)].set_index('paper_id').role
    rep = dict(n=len(s), n_main=len(m), chain_none=len(bad), group_eq_tight=float((m.group.to_numpy() == tight).mean()),
               gold_same_all_conds=float(df.gold_same.mean()), ps_after_p0=float(df.ps_after_p0.mean()), ext_same=float(df.ext_same.mean()),
               delete_has_no_title=float(df.no_title_delete.mean()), title_tokens_min=int(df.n_title_true.min()),
               len_true_mean=float(df.len_true.mean()), len_max=int(df.len_max.max()), sfi_counts=df.sfi.value_counts().to_dict(),
               shards=int(m.shard.max()) + 1, per_shard=m.shard.value_counts().sort_index().tolist(),
               bins=pd.crosstab(m.citation_bin, m.group).to_dict(), fa_type=m.paper_id.map(t0).value_counts().to_dict(),
               parity_in_sample600_shard0=bool(set(s[s.parity].paper_id) <= set(A.sample().query('shard == 0').paper_id)))
    # candidate-set fill (check 3 part 2, CPU, before data)
    fill = candidate_sets(m.paper_id.to_numpy(), [tuple(json.loads(json.dumps(C.ctx[p][0][2]))) for p in m.paper_id],
                          np.array([chs_sfi(C, p) for p in m.paper_id]))[2]
    rep.update(set_ii_min=int(fill[:, 2].min()), set_ii_share_same_given=float(fill[:, 0].mean() / 49), set_ii_full_same_given=float((fill[:, 0] >= 49).mean()))
    for k, v in rep.items(): log('precheck', k, v)
    if bad: log('WARN chain None for', len(bad), bad[:5])
    if rep['set_ii_min'] < 49: log('WARN check 3: some papers have fewer than 49 set-ii distractors', rep['set_ii_min'])
    P['out'].mkdir(parents=True, exist_ok=True); df.to_csv(P['out'] / 'precheck_units.csv', index=False)
    (P['out'] / 'precheck.json').write_text(json.dumps(rep, indent=1, default=str)); log('PRECHECK DONE')


def chs_sfi(C, pid):
    roles = [C.role[r] for r in C.ctx[pid][0][1]]; return roles.index('surname_first')


# ------------------------------------------------------------------ probe pieces (sec. 4; logic of p0ps_probe.py set i / set ii)
_FOLD = {}
def folds_of(pids):
    import pandas as pd
    if 'f' not in _FOLD:
        c13 = A.load_mod(A.H / '13_stage13/stage13_cpu.py', 'c13_a40')
        Pp = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id']); fa, _ = c13.group_folds(Pp.paper_id.to_numpy())
        _FOLD['f'] = pd.Series(np.asarray(fa), index=Pp.paper_id.to_numpy())
    return _FOLD['f'].loc[list(pids)].to_numpy()


def candidate_sets(pids, a1, sfi):
    """set i: 49 random first authors of other sample papers in the same test fold (not training-fold names);
    set ii: 49 cohort first authors sharing the given-name tokens (then the first token, then any), pool = cohort papers outside
    the sample or in the same test fold, never a training-fold author. Returns (cand_i, cand_ii, fill[n, 3])."""
    CA = pp().cohort_first_authors(); fold = folds_of(pids); N = len(pids); NC = pp().NC
    rng = np.random.default_rng(CAND_SEED); cand = {'i': [], 'ii': []}; fill = []; fold_of = dict(zip(pids, fold)); POOL = {}
    for f in np.unique(fold):
        train_names = {a1[j] for j in range(N) if fold[j] != f}; pg = {}
        for q, (t, g) in CA.items():
            if (q not in fold_of or fold_of[q] == f) and t not in train_names: pg.setdefault(t, g)
        POOL[f] = (train_names, sorted(pg.items()))
    for n_, p in enumerate(pids):
        f = fold[n_]; train_names, pool = POOL[f]; true = a1[n_]; bad = train_names | {true}
        loc = sorted({a1[j] for j in range(N) if fold[j] == f and j != n_} - bad)
        ci = [loc[k] for k in rng.choice(len(loc), min(NC - 1, len(loc)), replace=False)]
        giv = true[:sfi[n_]]; pool = [(t, g) for t, g in pool if t != true]; sel = []; got = []
        for lvl in ([t for t, g in pool if g == giv], [t for t, g in pool if t[0] == true[0]], [t for t, g in pool]):
            ss = set(sel); rest = [t for t in lvl if t not in ss]; k = min(NC - 1 - len(sel), len(rest))
            if k > 0: sel += [rest[j] for j in rng.choice(len(rest), k, replace=False)]
            got.append(len(sel))
        fill.append(got); cand['i'].append(ci); cand['ii'].append(sel)
    return cand['i'], cand['ii'], np.array(fill)


def probe(D, pids, tiny):
    """returns R[layer, pos, cond, set(i, ii), metric(top1, rr), paper], alpha[layer, pos, fold], checks."""
    PPm = pp(); fold = folds_of(pids); N = len(pids)
    a1 = [tuple(json.loads(x)) for x in D['a1']]; sfi = D['sfi']
    ci, cii, fill = candidate_sets(pids, a1, sfi)
    CA = PPm.cohort_first_authors()
    E = PPm.embed_rows([t for v in CA.values() for t in v[0]] + [t for x in a1 for t in x], tiny, D['resid'].shape[-1])
    tgt = lambda t: np.mean([E[x] for x in t], 0)
    Y = np.stack([tgt(t) for t in a1]); CV = {s: [np.stack([tgt(t) for t in [a1[n]] + c[n]]) for n in range(N)] for s, c in (('i', ci), ('ii', cii))}
    R = np.full((len(RES_L), 2, len(CONDS), 2, 2, N), np.nan); folds = np.unique(fold); alph = np.zeros((len(RES_L), 2, len(folds)))
    ti = CONDS.index('true'); t0 = time.monotonic()
    for li, l in enumerate(RES_L):
        for pi in range(2):
            X = D['resid'][:, :, pi, li].astype(np.float32)
            for fi, f in enumerate(folds):
                tr, te = fold != f, fold == f
                al = PPm.choose_alpha(X[tr, ti], Y[tr], fold[tr]); alph[li, pi, fi] = al
                preds, ym = PPm.ridge_fit_predict(X[tr, ti], Y[tr], [X[te, c] for c in range(len(CONDS))], al)
                idx = np.where(te)[0]
                Ms = {}
                for s in ('i', 'ii'):
                    for n in idx:
                        M = CV[s][n] - ym; Ms[(s, n)] = M / (np.linalg.norm(M, axis=1, keepdims=True) + 1e-12)
                for c in range(len(CONDS)):
                    pr = preds[0][c] - ym; pr /= np.linalg.norm(pr, axis=1, keepdims=True) + 1e-12
                    for si, s in enumerate(('i', 'ii')):
                        for r_, n in enumerate(idx):
                            sc = Ms[(s, n)] @ pr[r_]; rk = 1 + (sc[1:] > sc[0]).sum()
                            R[li, pi, c, si, 0, n] = rk == 1; R[li, pi, c, si, 1, n] = 1.0 / rk
        log(f'probe layer {l} {time.monotonic() - t0:.0f}s alpha', alph[li].tolist())
    edge = float(np.isin(alph, [PPm.ALPHAS[0], PPm.ALPHAS[-1]]).mean())
    ck = dict(alpha_edge_share=edge, alpha_median=float(np.median(alph)), alpha_range=[float(alph.min()), float(alph.max())],
              set_ii_min_n=int(min(len(c) for c in cii)), set_i_min_n=int(min(len(c) for c in ci)),
              set_ii_share_same_given=float(fill[:, 0].mean() / (PPm.NC - 1)), set_ii_full_same_given=float((fill[:, 0] >= PPm.NC - 1).mean()),
              fold_sizes={int(k): int(v) for k, v in zip(*np.unique(fold, return_counts=True))})
    if edge > 0: log('WARN check 3: probe alpha at the grid edge, share', edge)
    if ck['set_ii_min_n'] < PPm.NC - 1 or ck['set_i_min_n'] < PPm.NC - 1: log('WARN check 3: fewer than 49 distractors', ck['set_ii_min_n'], ck['set_i_min_n'])
    return R, alph, ck


# ------------------------------------------------------------------ analysis (sec. 5-6)
def holm(ps, alpha=ALPHA):
    order = np.argsort(ps); m = len(ps); lev = np.zeros(m); rej = np.zeros(m, bool); go = True
    for i, j in enumerate(order):
        lev[j] = alpha / (m - i)
        if go and ps[j] <= lev[j]: rej[j] = True
        else: go = False
    return lev, rej


def ci_at(b, level):
    b = np.asarray(b, float); b = b[np.isfinite(b)]
    return (np.nan, np.nan) if len(b) < 100 else tuple(np.percentile(b, [100 * level / 2, 100 * (1 - level / 2)]))


def inside(ci, d): return bool(np.isfinite(ci[0]) and ci[0] > -d and ci[1] < d)


def verdict(e, rej, hci, d):
    if rej and e > 0: return 'supported' if e >= d else 'positive but below δ (small)'
    if rej and e < 0: return 'reversed'
    if inside(hci, d): return 'no effect (bounded)'
    return 'not supported (inconclusive)'


def p_one(b, side, d):
    """one-sided bootstrap p (floor 1/len): side '+' tests H0 'value >= +d' (share of draws >= d); '-' tests 'value <= -d'."""
    b = np.asarray(b, float); b = b[np.isfinite(b)]
    if not len(b): return np.nan
    s = (b >= d).mean() if side == '+' else (b <= -d).mean()
    return max(min(1.0, float(s)), 1 / len(b))


def load_raw(root):
    fs = [f for f in sorted(Path(root).glob('shard_*.npz')) if not f.name.endswith(f'_{PARITY:03d}.npz')]
    parts = [dict(np.load(f)) for f in fs]
    keys = ('paper_id', 'mlp', 'attn', 'emb', 'rms', 'gold_logit', 'rank', 'resid', 'a1', 'sfi', 'pos', 'gold')
    d = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    d['shards'] = [int(f.stem.split('_')[1]) for f in fs]; d['metas'] = [json.loads(str(p['meta'])) for p in parts]
    pf = Path(root) / f'shard_{PARITY:03d}.npz'
    d['parity_meta'] = json.loads(str(np.load(pf)['meta'])) if pf.exists() else None
    return d


def analyze(a):
    import pandas as pd
    root = Path(a.root) if a.root else P['out']; out = Path(a.out) if a.out else P['sum']; out.mkdir(parents=True, exist_ok=True)
    tiny = bool(getattr(a, 'tiny', False)); t0 = time.monotonic()
    ph = check_prereg(); s = load_sample(); smain = s[~s.parity]
    D = load_raw(root); pids = D['paper_id']; N = len(pids); ci_ = CONDS.index
    grp = dict(zip(smain.paper_id, smain.group)); Gp = np.array([grp[p] for p in pids]); T, Cn = Gp == 'target', Gp == 'control'
    B = A.Boot(nb=NB, seed=BSEED)
    tight = B.meta.group_tight.reindex(pids).to_numpy(); grp_ok = bool((tight == Gp).all())
    nt = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'role'])
    fa = nt[(nt.author_index == 0) & (nt.token_index == 0)].set_index('paper_id').role.reindex(pids).to_numpy()
    meta = dict(prereg40_sha256=ph, sample_sha256=sha(sample_path()), script_sha256=sha(__file__), created=time.strftime('%Y-%m-%dT%H:%M:%S'),
                n=N, n_target=int(T.sum()), n_control=int(Cn.sum()), shards=D['shards'], tiny=tiny, group_labels_eq_group_tight=grp_ok,
                boot=dict(nb=NB, seed=BSEED, kind='author-team cluster bootstrap, one shared draw (a18b_common.Boot)'))
    # ---- GPU checks summary
    mc = [m_.get('check', {}) for m_ in D['metas']]
    checks = dict(dla_sum_within_tol_share_min=min((c.get('dla_sum_within_tol_share') or 1) for c in mc), skipped=sum(c.get('skipped', 0) for c in mc),
                  parity=(D['parity_meta'] or {}).get('check'))
    # ---- write-out quantities (sec. 4): mlp/attn unscaled [n, cond, 64, pos]; rms [n, cond, pos]
    mlp, att, rms = D['mlp'].astype(float), D['attn'].astype(float), D['rms'].astype(float)
    rT = rms[:, ci_('true')][:, None, :]                                                          # [n, 1, pos]
    def Dfix(x, cond):                                                       # per layer, both outputs at the true-run scale
        if cond == 'false_mean': F = np.mean([x[:, ci_(c)] for c in FALSES], 0)
        else: F = x[:, ci_(cond)]
        return (x[:, ci_('true')] - F) * rT
    def Down(x, cond):
        if cond == 'false_mean': F = np.mean([x[:, ci_(c)] * rms[:, ci_(c)][:, None, :] for c in FALSES], 0)
        else: F = x[:, ci_(cond)] * rms[:, ci_(cond)][:, None, :]
        return x[:, ci_('true')] * rT - F
    Dl = Dfix(mlp, 'false_0')                                                                     # [n, 64, 2]
    W = Dl[:, W_L].sum(1)                                                                         # [n, 2]
    # ---- probe (sec. 4)
    R, alph, pck = probe(D, pids, tiny); checks['probe'] = pck
    np.savez(out / 'probe_perpaper.npz', R=R, paper_id=pids, layers=np.array(RES_L), conds=np.array(CONDS), group=Gp, alpha=alph)
    def TSm(cond='false_0', si=1, mi=1):                                                          # [layer, pos, n]
        if cond == 'false_mean': F = np.mean([R[:, :, ci_(c), si, mi] for c in FALSES], 0)
        else: F = R[:, :, ci_(cond), si, mi]
        return R[:, :, ci_('true'), si, mi] - F
    pl = [RES_L.index(l) for l in PR_L]
    def Pq(cond='false_0', si=1, mi=1): return TSm(cond, si, mi)[pl].mean(0)                     # [pos, n]
    Pp = Pq()
    # ---- primary family
    tg = pids[T]
    e1, b1 = B.mean(tg, (W[:, 1] - W[:, 0])[T]); e2, b2 = B.mean(tg, W[T, 0]); e3, b3 = B.mean(tg, Pp[0, T])
    p1 = A.Boot.p(b1); p2 = max(p_one(b2, '+', D1), p_one(b2, '-', D1)); p3 = A.Boot.p(b3)
    lev, rej = holm(np.array([p1, p2, p3]))
    h1, h2, h3 = ci_at(b1, lev[0]), ci_at(b2, lev[1]), ci_at(b3, lev[2])
    v1 = verdict(e1, rej[0], h1, D1); v3 = verdict(e3, rej[2], h3, D3)
    t2b = inside(h2, D1)
    if t2b: v2 = 'no title-specific push at P0 (bounded)'
    elif np.isfinite(h2[0]) and h2[0] > 0: v2 = 'not bounded: P0 push > 0 (Holm CI above 0)'
    elif np.isfinite(h2[1]) and h2[1] < 0: v2 = 'not bounded: P0 push < 0 (Holm CI below 0)'
    else: v2 = 'not bounded (inconclusive: Holm CI crosses ±δ1)'
    conf = [dict(test='T1', quantity='W_PS − W_P0 (Σ L56–63 MLP, fixed true-run final-norm scale), target', delta=D1, estimate=e1, ci95=A.Boot.ci(b1),
                 holm_level=lev[0], holm_ci=h1, p=p1, p_kind='two-sided bootstrap', rejected=bool(rej[0]), verdict=v1),
            dict(test='T2', quantity='W_P0 inside (−δ1, +δ1), target', delta=D1, estimate=e2, ci95=A.Boot.ci(b2), holm_level=lev[1], holm_ci=h2,
                 p=p2, p_kind='TOST (max of one-sided bootstrap p vs ±δ1)', rejected=bool(rej[1]), verdict=v2),
            dict(test='T3', quantity='P_P0 = mean TS-MRR L56–62 (set ii), target', delta=D3, estimate=e3, ci95=A.Boot.ci(b3), holm_level=lev[2],
                 holm_ci=h3, p=p3, p_kind='two-sided bootstrap', rejected=bool(rej[2]), verdict=v3)]
    pd.DataFrame([{k: (json.dumps([float(x) for x in v]) if isinstance(v, tuple) else v) for k, v in r.items()} for r in conf]).to_csv(out / 'confirmatory.csv', index=False)
    # ---- readings (sec. 5, literal)
    t1s, t3s = v1 == 'supported', v3 == 'supported'; readings = []
    if t1s and t2b and t3s:
        readings.append('T1 supported AND T2 bounded AND T3 supported → headline "readable but not written: at the initial position the first-author '
                        'information is readable, yet the late MLPs write no title-specific push toward the initial, while at the surname position they do".')
    if t1s and not t2b: readings.append('T1 supported, T2 not bounded → "written much less at the initial position" (not "not written").')
    if not t3s:
        r = 'T3 not supported → the "readable" part is not confirmed; report T1/T2 alone'
        if t1s and t2b: r += ' ("not written at the initial position").'
        elif t1s: r += ' ("written much less at the initial position").'
        else: r += '.'
        readings.append(r)
    if not t1s: readings.append('T1 not supported → the exploratory write-out asymmetry does not replicate.')
    readings.append('Any story / hypothesis-table / deck change from this needs user approval.')
    # ---- secondary (sec. 6; no adjustment)
    sec = []
    def put(name, est, b, n=None, extra=None):
        lo, hi = A.Boot.ci(b); sec.append(dict(quantity=name, estimate=est, lo=lo, hi=hi, n=n, **(extra or {})))
        return est, lo, hi
    def pm(name, v, m, extra=None):
        e, b = B.mean(pids[m], v[m]); return put(name, e, b, int((m & np.isfinite(v)).sum()), extra)
    for gname, gm in (('target', T), ('control', Cn)):
        pm(f'W_P0 fixed [{gname}]', W[:, 0], gm); pm(f'W_PS fixed [{gname}]', W[:, 1], gm); pm(f'W_PS − W_P0 fixed [{gname}]', W[:, 1] - W[:, 0], gm)
        pm(f'P_P0 [{gname}]', Pp[0], gm); pm(f'P_PS [{gname}]', Pp[1], gm); pm(f'P_PS − P_P0 [{gname}]', Pp[1] - Pp[0], gm)
    e, b = B.ratio(tg, W[T, 0], W[T, 1]); put('ratio W_P0 / W_PS fixed [target]', e, b, int(T.sum()))
    for nm, v in (('W_PS − W_P0 fixed', W[:, 1] - W[:, 0]), ('P_P0', Pp[0]), ('W_P0 fixed', W[:, 0]), ('P_PS', Pp[1])):
        e, b, nbins = B.tc(pids, v, min_n=20); put(f'{nm}: target − control (within bins, Stage 10 weights, ≥ 20/group/bin)', e, b, N, dict(bins=nbins))
    Wown = Down(mlp, 'false_0')[:, W_L].sum(1)
    for q in range(2):
        pm(f'W_{POS[q]} own-norm (each run its own final-norm scale) [target]', Wown[:, q], T)
        pm(f'W_{POS[q]} own − fixed [target]', Wown[:, q] - W[:, q], T)
    pm('W_PS − W_P0 own-norm [target]', Wown[:, 1] - Wown[:, 0], T)
    for comp, X in (('attention only', Dfix(att, 'false_0')), ('MLP + attention', Dfix(att, 'false_0') + Dfix(mlp, 'false_0')), ('MLP only', Dfix(mlp, 'false_0'))):
        for q in range(2): pm(f'{comp} Σ L50–63 fixed, {POS[q]} [target]', X[:, G4_L, q].sum(1), T)
    for comp, X in (('attention only', Down(att, 'false_0')), ('MLP + attention', Down(att, 'false_0') + Down(mlp, 'false_0'))):
        for q in range(2): pm(f'{comp} Σ L50–63 own-norm, {POS[q]} [target]', X[:, G4_L, q].sum(1), T)
    for cond in ('delete', 'false_mean'):
        Wc = Dfix(mlp, cond)[:, W_L].sum(1); Pc = Pq(cond)
        pm(f'W_P0 fixed, true − {cond} [target]', Wc[:, 0], T); pm(f'W_PS fixed, true − {cond} [target]', Wc[:, 1], T)
        pm(f'W_PS − W_P0 fixed, true − {cond} [target]', Wc[:, 1] - Wc[:, 0], T)
        pm(f'P_P0, true − {cond} [target]', Pc[0], T); pm(f'P_PS, true − {cond} [target]', Pc[1], T)
    for si, sn in ((0, 'set i (random)'), (1, 'set ii')):
        for mi, mn in ((0, 'top-1'), (1, 'MRR')):
            if (si, mi) == (1, 1): continue
            Px = Pq('false_0', si, mi); pm(f'P_P0 {sn} {mn} [target]', Px[0], T); pm(f'P_PS {sn} {mn} [target]', Px[1], T)
    for ft in ('initial_first', 'given_first'):
        mm = T & (fa == ft)
        pm(f'W_P0 fixed [target, {ft}]', W[:, 0], mm); pm(f'W_PS fixed [target, {ft}]', W[:, 1], mm)
        pm(f'W_PS − W_P0 fixed [target, {ft}]', W[:, 1] - W[:, 0], mm); pm(f'P_P0 [target, {ft}]', Pp[0], mm); pm(f'P_PS [target, {ft}]', Pp[1], mm)
    # per-layer curves
    curves = []
    for l in range(NL):
        for q in range(2):
            for nm, X in (('D_fixed', Dl), ('D_own', Down(mlp, 'false_0'))):
                e, b = B.mean(tg, X[T, l, q]); lo, hi = A.Boot.ci(b); curves.append(dict(kind=nm, layer=l, pos=POS[q], est=e, lo=lo, hi=hi))
    TS = TSm(); timing = {}
    for li, l in enumerate(RES_L):
        for q, nm in ((0, 'P0'), (1, 'PS'), (None, 'PS−P0')):
            v = TS[li, 1] - TS[li, 0] if q is None else TS[li, q]
            e, b = B.mean(tg, v[T]); lo, hi = A.Boot.ci(b); curves.append(dict(kind='TS_MRR_setii', layer=l, pos=nm, est=e, lo=lo, hi=hi))
    cv = pd.DataFrame(curves); cv.to_csv(out / 'curves.csv', index=False)
    for nm in ('P0', 'PS'):
        x = cv[(cv.kind == 'TS_MRR_setii') & (cv.pos == nm)].sort_values('layer'); sig = x[x.lo > 0].layer.tolist()
        timing[nm] = dict(first_layer_TS_CI_above_0=sig[0] if sig else None, layers_TS_CI_above_0=sig,
                          peak_layer=int(x.layer.iloc[int(np.argmax(x.est.to_numpy()))]), peak=float(x.est.max()))
    x = cv[(cv.kind == 'TS_MRR_setii') & (cv.pos == 'PS−P0')]
    timing['PS−P0'] = dict(layers_CI_above_0=x[x.lo > 0].layer.tolist(), layers_CI_below_0=x[x.hi < 0].layer.tolist())
    secdf = pd.DataFrame(sec); secdf.to_csv(out / 'secondary.csv', index=False)
    # ---- figure
    fig_path = out / 'a40_W_probe.png'; plot(cv, conf, fig_path, int(T.sum()))
    res = dict(meta=meta, checks=checks, confirmatory=conf, readings=readings, secondary=sec, timing=timing,
               deviations_file=str(CFG / 'prereg_addendum40_deviations_D40-1.md'))
    (out / 'results.json').write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else (list(o) if isinstance(o, (tuple, np.ndarray)) else str(o))))
    report(out, meta, checks, conf, readings, secdf, timing, fig_path)
    log('ANALYSIS DONE', round(time.monotonic() - t0), 's', json.dumps([(c['test'], round(c['estimate'], 4), c['verdict']) for c in conf]))


def plot(cv, conf, f, nt):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    col = {'P0': '#2a6fdb', 'PS': '#d9480f', 'PS−P0': '#5f3dc4'}; grey = '#8a8f98'
    fig, ax = plt.subplots(1, 2, figsize=(14, 5.2))
    a0 = ax[0]; a0.axvspan(55.5, 63.5, color='#f1f3f5', zorder=0); a0.text(59.5, 0.0, '', ha='center')
    for q in ('P0', 'PS'):
        x = cv[(cv.kind == 'D_fixed') & (cv.pos == q) & (cv.layer >= 40)].sort_values('layer')
        a0.fill_between(x.layer, x.lo, x.hi, color=col[q], alpha=0.18, lw=0); a0.plot(x.layer, x.est, '-o', ms=3, lw=1.6, color=col[q])
        a0.annotate(q, (x.layer.iloc[-1], x.est.iloc[-1]), xytext=(5, 0), textcoords='offset points', color=col[q], fontsize=10, va='center', weight='bold')
    a0.axhline(0, color=grey, lw=0.8)
    yl = a0.get_ylim(); a0.text(59.5, yl[1] - 0.04 * (yl[1] - yl[0]), 'W window L56–63', ha='center', color='#495057', fontsize=9)
    c = {r['test']: r for r in conf}
    a0.text(0.02, 0.97, f"① W_P0 = {c['T2']['estimate']:+.2f}  ② W_PS − W_P0 = {c['T1']['estimate']:+.2f}", transform=a0.transAxes, va='top', fontsize=9.5)
    a0.set_title('Title-specific MLP push on the gold token per layer (fixed true-run final-norm scale)', fontsize=10)
    a0.set_xlabel('layer'); a0.set_ylabel('D_q,l (logit)')
    a1 = ax[1]; a1.axvspan(55.5, 62.5, color='#f1f3f5', zorder=0)
    for q in ('P0', 'PS'):
        x = cv[(cv.kind == 'TS_MRR_setii') & (cv.pos == q)].sort_values('layer')
        a1.fill_between(x.layer, x.lo, x.hi, color=col[q], alpha=0.18, lw=0); a1.plot(x.layer, x.est, '-o', ms=3, lw=1.6, color=col[q])
        a1.annotate(q, (x.layer.iloc[-1], x.est.iloc[-1]), xytext=(5, 0), textcoords='offset points', color=col[q], fontsize=10, va='center', weight='bold')
    a1.axhline(0, color=grey, lw=0.8)
    yl = a1.get_ylim(); a1.text(59, yl[1] - 0.04 * (yl[1] - yl[0]), 'P window L56–62', ha='center', color='#495057', fontsize=9)
    a1.text(0.02, 0.97, f"③ P_P0 = {c['T3']['estimate']:+.3f}", transform=a1.transAxes, va='top', fontsize=9.5)
    a1.set_title('Linear probe: TS-MRR = MRR(true) − MRR(false_0), 50 candidates (set ii)', fontsize=10); a1.set_xlabel('layer (block output)'); a1.set_ylabel('TS-MRR')
    for axx in ax: axx.spines[['top', 'right']].set_visible(False)
    fig.text(0.27, -0.03, r'$D_{q,l}=(\mathrm{mlp}^{true}_{l}-\mathrm{mlp}^{false_0}_{l})\cdot w_{gold}(q)\times \mathrm{rms}^{true}(q)$', ha='center', color=grey, fontsize=10)
    fig.text(0.73, -0.03, r'$\mathrm{TS\text{-}MRR}=\mathrm{MRR}_{true}-\mathrm{MRR}_{false_0}$', ha='center', color=grey, fontsize=10)
    fig.text(0.5, -0.08, rf'$n={nt}$ target papers; author-team bootstrap 2,000, 95% CI bands', ha='center', color=grey, fontsize=10)
    fig.text(0.5, -0.13, 'D > 0: the MLPs at this layer push the right next token more with the true title than with a false one', ha='center', color=grey, fontsize=9.5)
    fig.tight_layout(); fig.savefig(f, dpi=150, bbox_inches='tight'); plt.close(fig)


def report(out, meta, checks, conf, readings, sec, timing, fig):
    f3 = lambda x: f'{x:+.3f}' if np.isfinite(x) else 'nan'
    L = ['# Addendum 40 (LOCKED) — readable but not written at the initial position', '',
         f'Run {meta["created"]}; prereg sha256 {meta["prereg40_sha256"]} (verified); sample sha256 {meta["sample_sha256"][:16]}…; script sha256 '
         f'{meta["script_sha256"][:16]}…; shards {len(meta["shards"])} (parity shard 99 excluded); papers {meta["n"]} (target {meta["n_target"]}, control '
         f'{meta["n_control"]}); group labels = group_tight: {meta["group_labels_eq_group_tight"]}. Intervals: {meta["boot"]["kind"]}, '
         f'{meta["boot"]["nb"]} draws, seed {meta["boot"]["seed"]}; percentile intervals.' + (' **TINY TEST — random model, numbers meaningless.**' if meta['tiny'] else ''), '',
         '## 1. Primary family (Holm over 3, α = 0.05; target papers)', '',
         '| test | quantity | δ | estimate | 95% CI | Holm level | Holm-adj. CI | p | rejected | verdict |', '|---|---|---|---|---|---|---|---|---|---|']
    for r in conf:
        L.append(f'| {r["test"]} | {r["quantity"]} | {r["delta"]} | **{f3(r["estimate"])}** | [{f3(r["ci95"][0])}, {f3(r["ci95"][1])}] | {r["holm_level"]:.4f} | '
                 f'[{f3(r["holm_ci"][0])}, {f3(r["holm_ci"][1])}] | {r["p"]:.4f} ({r["p_kind"]}) | {r["rejected"]} | **{r["verdict"]}** |')
    L += ['', '## 2. Readings (fixed at the lock, applied literally)', ''] + [f'- {r}' for r in readings]
    L += ['', '## 3. Secondary / descriptive (no adjustment; 95% CI)', '', '| quantity | estimate | 95% CI | n |', '|---|---|---|---|']
    for r in sec.itertuples():
        L.append(f'| {r.quantity} | {f3(r.estimate)} | [{f3(r.lo)}, {f3(r.hi)}] | {"" if r.n is None or (isinstance(r.n, float) and np.isnan(r.n)) else int(r.n)} |')
    L += ['', '### Probe timing (descriptive only; target, TS-MRR set ii, 95% CI > 0)', '']
    for k, v in timing.items(): L.append(f'- {k}: {json.dumps(v)}')
    L += ['', '## 4. Checks (WARN only; numbers and thresholds kept)', '',
          f'- Check 1 (parity shard 99 vs stored g1; threshold: |Δ gold logit| ≤ 0.5 and rank equal on ≥ 0.95 of rows) + DLA sum = gold logit: '
          f'{json.dumps(checks.get("parity"), default=str)}; analysed shards: min share of rows with DLA sum within tolerance (0.5 + 0.02|logit|) '
          f'{checks["dla_sum_within_tol_share_min"]}; papers skipped by the chain rule {checks["skipped"]}.',
          '- Check 2 (recomputed fixed-scale W vs exploratory g1 value, same papers): see W_fixed_* in the parity entry above (threshold used: |Δ| ≤ 0.5 on ≥ 0.95).',
          f'- Check 3 (probe alpha not at the grid edge; 49 distractors per paper): {json.dumps(checks.get("probe"), default=str)}.',
          '- Check 4 (tiny CPU full-pipeline test): see PROGRESS.md / logs (run before the GPU trial).',
          '', f'Figure: `{Path(fig).name}` (left: D_q,l per layer, P0 vs PS, with the W window; right: probe TS-MRR per layer, P0 vs PS).',
          '', '## 5. Exploratory (post hoc, not part of the locked tests)', '', '- (none added by the analysis script; see the helper report)', '',
          '## 6. Limits (stated in the prereg, sec. 9)', '',
          '- One prompt format (chain prompt, true first author teacher-forced); teacher forcing, not generation; the gold token differs between positions '
          '(initial vs surname), so W compares "push toward the right next token"; DLA counts direct effects only; the probe target is a crude whole-name '
          'embedding and the probe is weak; fresh with respect to the exploratory P0/PS data and addenda 16/39, not to Stage 10 aggregates; citation bins '
          'above 1,024 not sampled.']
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
