"""[Stage 13 · X2] EXPLORATORY (new file 2026-12-03): what "key" does band A (L52-56) hand to band B (L57-61)?
Recipient = true-title chain (genbattery.chain); at PS the L52-56 MLP outputs are replaced by those of a donor run (donor title +
the recipient's name tokens). Donors = addendum 37 sets (fict made-up same-meaning title, same-first-author paper, topic paper) +
false_0 (baseline), false_1 (control), tp6 (topic control for b600), self (construction check).

Rules (written before any data, read-only, sha checked at every start): 381_stage13/summary_bandkey/rules_written_before_data.md
Read-only imports: a18b_common, genbattery (chain), e2ext_b (recipients, fict titles, norm, EMB). Model weights never changed.

Commands:
  precheck                       CPU: freeze tp6 donors for b600, chains, donor alignment (WARN only)  -> raw/x2key/config/
  tiny --root DIR [--npap N]     whole pipeline on a random 64-layer model (CPU), incl. skip-if-done and analysis
  work --run b600|bsa --shards S GPU                                                                    -> raw/x2key/<run>/shard_KKK.npz
  analyze [--root DIR --out DIR] CPU                                                                    -> summary_bandkey/
Only code crashes exit non-zero; every numeric check is a WARN.
"""
import argparse, hashlib, json, os, sys, time
from pathlib import Path
import numpy as np

H = Path.home() / 'jlens_work'
sys.path.insert(0, str(H / '13_stage13'))
import a18b_common as A

RULES = A.R13 / 'summary_bandkey/rules_written_before_data.md'
RULES_SHA = '8a2ba9cdae3d5c17bbbe8dbe85a6c71f0f141f2ce2f87964ba7263cf5f47d696'
P = dict(out=A.R13 / 'raw/x2key', sum=A.R13 / 'summary_bandkey')
NL = 64; A_L = [52, 53, 54, 55, 56]; B_L = [57, 58, 59, 60, 61]; LATE = [62, 63]; POS = ['P0', 'PS']
NB, BSEED = 2000, 47
COPIES = {'b600': ['true', 'self', 'f0', 'f1', 'fict', 'tp6'], 'bsa': ['true', 'self', 'f0', 'f1', 'sa', 'tp']}
TINY = {'on': False, 'npap': None}


def log(*x): print(time.strftime('%Y-%m-%dT%H:%M:%S'), 'x2', *x, flush=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_rules():
    h = sha(RULES)
    if h != RULES_SHA: raise SystemExit(f'RULES CHANGED {h}')
    return h


_M = {}
def gb():
    if 'gb' not in _M:
        import genbattery; _M['gb'] = genbattery
    return _M['gb']
def eb():
    if 'eb' not in _M:
        import e2ext_b; _M['eb'] = e2ext_b
    return _M['eb']


# ------------------------------------------------------------------ samples / donors
def sample600(): return A.sample()
def bsa(): return eb().recipients()


def papers_of(run, k):
    if run == 'b600': s = sample600(); x = s[s.shard == k].paper_id.tolist()
    else: s = bsa(); x = s[s.shard == k].paper_id.tolist()
    return x[:TINY['npap']] if TINY['npap'] else x


def n_shards(run): return int((sample600() if run == 'b600' else bsa()).shard.max()) + 1


def tp6_path(): return P['out'] / 'config/b600_tp6.parquet'


def freeze_tp6():
    """topic donor for the 600 sample, addendum 37 rule (same field, highest mpnet cosine, other team, no shared surname)."""
    import pandas as pd
    f = tp6_path()
    if f.exists(): return pd.read_parquet(f)
    E = eb(); norm = E.norm
    Pp = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'authors', 'field', 'title', 'year'])
    B = A.Boot(nb=10); team = B.team.reindex(Pp.paper_id).to_numpy()
    sur = Pp.authors.map(lambda s: {norm(x).split()[-1] for x in s.split('; ') if norm(x)}).tolist()
    emb = np.load(E.EMB)['mpnet']; Um = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-9)
    pos = {p: i for i, p in enumerate(Pp.paper_id)}; field = Pp.field.to_numpy(); rows = []
    for pid in sample600().paper_id:
        i = pos[pid]; cand = np.where((field == field[i]) & (team != team[i]))[0]; s = Um[cand] @ Um[i]; tp, tc = None, np.nan
        for j in np.argsort(-s):
            c = cand[j]
            if not (sur[c] & sur[i]): tp, tc = Pp.paper_id.iloc[c], float(s[j]); break
        rows.append(dict(paper_id=pid, donor_tp6=tp, cos_tp6=tc))
    d = pd.DataFrame(rows); f.parent.mkdir(parents=True, exist_ok=True); d.to_parquet(f, index=False)
    (f.parent / 'b600_tp6.json').write_text(json.dumps(dict(created=time.strftime('%F %T'), n=len(d), missing=int(d.donor_tp6.isna().sum()),
                                                            mean_cos=float(d.cos_tp6.mean()), sha256=sha(f)), indent=1))
    return d


def donor_prompts(C, run, pid):
    """name -> prompt ids (without name tokens) for every donor of this recipient; None if unavailable."""
    E = eb(); out = {'self': C.layout(pid, 'true')['ids'], 'f0': C.layout(pid, 'false_0')['ids'], 'f1': C.layout(pid, 'false_1')['ids']}
    year = C.P.loc[pid, 'year']
    if run == 'b600':
        FI = E.fict(); out['fict'] = list(FI[pid][1]) if pid in FI else None
        if '_tp6' not in _M: _M['_tp6'] = dict(freeze_tp6()[['paper_id', 'donor_tp6']].itertuples(index=False))
        q = _M['_tp6'].get(pid); out['tp6'] = E.frame_prompt(C, q, year)['ids'] if q is not None else None
    else:
        RC = bsa().set_index('paper_id')
        out['sa'] = E.frame_prompt(C, RC.loc[pid, 'donor_sa'], year)['ids']; out['tp'] = E.frame_prompt(C, RC.loc[pid, 'donor_tp'], year)['ids']
    return out


def donor_chain(chT, pids_):
    lp = len(pids_)
    return dict(ids=list(pids_) + chT['ext'], pos=dict(P0=lp - 1, PS=lp - 1 + chT['sfi']))


def tail_short_ok(C, pid, dids):
    """info only: last S-1 tokens equal (the token after the title can merge with the title end, e.g. '."')."""
    LT = C.layout(pid, 'true'); S = len(LT['ids']) - 1 - max(LT['tpos'])
    return S > 1 and list(dids)[-(S - 1):] == LT['ids'][-(S - 1):]


def tail_ok(C, pid, dids):
    """donor prompt ends with the recipient's post-title tail (W4)."""
    LT = C.layout(pid, 'true'); S = len(LT['ids']) - 1 - max(LT['tpos'])
    return S > 0 and list(dids)[-S:] == LT['ids'][-S:]


# ------------------------------------------------------------------ GPU pieces
def setup(C):
    if getattr(C, '_x2', False): return
    m = C.model
    C.WU = m._lm_head.weight; C.gam = m._final_norm.weight.float()
    C.eps = float(getattr(m._final_norm, 'variance_epsilon', getattr(m._final_norm, 'eps', 1e-6)))
    C.env['x2_rules_sha256'] = RULES_SHA; C._x2 = True


def run(C, ids, Pq, gold, specs=None, batch=1):
    """one forward of `batch` copies; specs[e] = {layer: (pos, vec[d])} replaces that copy's MLP output at pos.
    Records at Pq (P0, PS): MLP / attention DLA on u (64 layers), embedding DLA, band-A MLP output vectors, final-norm scale,
    final gold logit and rank."""
    torch = C.torch; m = C.model; specs = specs or [{}] * batch
    dev_u = C.WU.device; U = C.WU[gold.to(dev_u)].float() * C.gam.to(dev_u)[None]          # [2, d]
    Pt = torch.tensor(Pq, device=m.input_device)
    rec = dict(mlp={}, attn={}, vec={}); hooks = []
    for l in range(NL):
        lay = m.layers[l]
        def hm(mod, i_, o, l=l):
            t = o if torch.is_tensor(o) else o[0]
            for e, sp in enumerate(specs):
                if l in sp:
                    p, v = sp[l]; t[e, p] = v.to(t.device, t.dtype)
            v = t[:, Pt.to(t.device)].float()
            rec['mlp'][l] = (v * U.to(v.device)[None]).sum(-1)
            if l in A_L: rec['vec'][l] = v
            return o
        def ha(mod, i_, o, l=l):
            t = o if torch.is_tensor(o) else o[0]; v = t[:, Pt.to(t.device)].float(); rec['attn'][l] = (v * U.to(v.device)[None]).sum(-1)
        hooks += [(lay.mlp, hm), (lay.self_attn, ha)]
    def he(mod, i_, o): rec['emb'] = (o[:, Pt.to(o.device)].float() * U.to(o.device)[None]).sum(-1)
    hooks.append((m._embed_tokens, he))
    lg, acts = A.final_logits(C, ids, Pq, batch=batch, hooks=hooks, record_layers=[63])
    gv = lg.gather(-1, gold.to(lg.device)[None, :, None].expand(batch, -1, 1))[..., 0]
    rk = ((lg > gv[..., None]).sum(-1) + 1).float()
    h63 = acts[63][:, Pt.to(acts[63].device)].float(); rms = torch.rsqrt(h63.pow(2).mean(-1) + C.eps)
    lg = acts = None
    st = lambda d, L: torch.stack([d[l].to(dev_u) for l in L], 1)
    return dict(mlp=st(rec['mlp'], range(NL)), attn=st(rec['attn'], range(NL)), emb=rec['emb'].to(dev_u), vec=st(rec['vec'], A_L),
                rms=rms.to(dev_u), gold_logit=gv.to(dev_u), rank=rk.to(dev_u))


def compute(C, u):
    run_, k = u; setup(C); torch = C.torch; G = gb(); m = C.model
    cps = COPIES[run_]; pids = papers_of(run_, k)
    out = {x: [] for x in ('mlp', 'attn', 'emb', 'rms', 'gold_logit', 'rank', 'valid', 'donor_mlpA', 'donor_rms', 'donor_gl')}
    keep, skipped = [], []; chk = dict(w1=[], w2=[], w3=[], w4=[], w6=[])
    for pid in pids:
        chT = G.chain(C, pid, 'true')
        if chT is None: skipped.append(pid); continue
        gold = torch.tensor([chT['gold'][q] for q in POS], device=m.input_device)
        PT = [chT['pos'][q] for q in POS]; psT = chT['pos']['PS']
        dpr = donor_prompts(C, run_, pid)
        vecs, valid, dA, drms, dgl = {}, [], [], [], []
        for c in cps:
            if c == 'true': valid.append(True); dA.append(np.full(5, np.nan)); drms.append(np.nan); dgl.append(np.nan); continue
            ids_d = dpr.get(c)
            if ids_d is None: valid.append(False); dA.append(np.full(5, np.nan)); drms.append(np.nan); dgl.append(np.nan); continue
            ch = donor_chain(chT, ids_d)
            okw4 = ch['ids'][ch['pos']['PS']] == chT['ids'][psT] and tail_ok(C, pid, ids_d); chk['w4'].append(okw4)
            r = run(C, ch['ids'], [ch['pos'][q] for q in POS], gold)
            vecs[c] = r['vec'][0, :, 1]                                                       # [5, d] at donor PS
            valid.append(True); dA.append(r['mlp'][0, A_L, 1].double().cpu().numpy()); drms.append(float(r['rms'][0, 1])); dgl.append(float(r['gold_logit'][0, 1]))
        specs = [({l: (psT, vecs[c][j]) for j, l in enumerate(A_L)} if (c != 'true' and c in vecs) else {}) for c in cps]
        T = run(C, chT['ids'], PT, gold, specs=specs, batch=len(cps))
        cpu = lambda x: x.double().cpu().numpy()
        M, Att, Em, R_, GL = cpu(T['mlp']), cpu(T['attn']), cpu(T['emb']), cpu(T['rms']), cpu(T['gold_logit'])
        s = R_[0]
        Bp = M[:, B_L, 1].sum(1) * s[1]
        if 'self' in vecs: chk['w1'].append(abs(Bp[cps.index('self')] - Bp[0]) <= 0.25 + 0.02 * abs(Bp[0]))
        for e, c in enumerate(cps):
            if c == 'true' or not valid[e]: continue
            d = np.abs(M[e, A_L, 1] - dA[e]); chk['w2'] += list(d <= 1e-3 + 1e-3 * np.abs(dA[e]))
            chk['w3'] += list(np.abs((M[e, :, 0] - M[0, :, 0]) * s[0]) <= 0.25)
        tot = (M[0].sum(0) + Att[0].sum(0) + Em[0]) * R_[0]
        chk['w6'] += list(np.abs(tot - GL[0]) <= 0.5 + 0.02 * np.abs(GL[0]))
        for x, v in (('mlp', M), ('attn', Att), ('emb', Em), ('rms', R_), ('gold_logit', GL), ('rank', cpu(T['rank']))):
            out[x].append(v.astype(np.float32))
        out['valid'].append(np.array(valid)); out['donor_mlpA'].append(np.stack(dA).astype(np.float32))
        out['donor_rms'].append(np.array(drms, np.float32)); out['donor_gl'].append(np.array(dgl, np.float32)); keep.append(pid)
    if keep: d = {x: np.stack(v) for x, v in out.items()}
    else: d = {x: np.zeros((0,)) for x in out}
    d.update(paper_id=np.array(keep), copies=np.array(cps), skipped=np.array(skipped))
    sh = lambda x: float(np.mean(x)) if len(x) else None
    ck = dict(n_papers=len(keep), skipped=len(skipped), w1_share=sh(chk['w1']), w2_share=sh(chk['w2']), w3_share=sh(chk['w3']),
              w4_share=sh(chk['w4']), w6_share=sh(chk['w6']))
    for key, thr in (('w1_share', 0.99), ('w2_share', 0.99), ('w3_share', 0.99), ('w4_share', 1.0), ('w6_share', 0.99)):
        if ck[key] is not None and ck[key] < thr: log(f'WARN {key}', ck[key], 'threshold', thr, 'unit', u)
    return d, dict(check=ck, script_sha256=sha(__file__), rules_sha256=RULES_SHA, exploratory=True)


def out_path(u): return P['out'] / u[0] / f'shard_{u[1]:03d}.npz'


def units_of(run_, s):
    if s == 'all': return [(run_, k) for k in range(n_shards(run_))]
    return [(run_, k) for k in A.parse_shards(s.replace('_', ','), n_shards(run_))]


def do_work(run_, shards, max_minutes, tiny=False, C=None):
    check_rules(); t0 = time.monotonic()
    miss, C = A.work(units_of(run_, shards), out_path, compute, max_minutes=max_minutes, C=C, tiny=tiny, tag=f'x2-{run_}')
    log('TIMING work_s', run_, round(time.monotonic() - t0, 1), 'missing', miss); return miss, C


# ------------------------------------------------------------------ precheck (CPU)
def precheck(a=None):
    import pandas as pd
    check_rules(); tp = freeze_tp6(); G = gb(); C = A.make_ctx(tiny=True); rows = []
    for run_ in ('b600', 'bsa'):
        pl = (sample600() if run_ == 'b600' else bsa()).paper_id.tolist()
        for pid in pl:
            chT = G.chain(C, pid, 'true')
            if chT is None: rows.append(dict(run=run_, paper_id=pid, chain=False)); continue
            dpr = donor_prompts(C, run_, pid); r = dict(run=run_, paper_id=pid, chain=True)
            for c in COPIES[run_][1:]:
                ids = dpr.get(c); r[f'has_{c}'] = ids is not None
                if ids is not None:
                    ch = donor_chain(chT, ids); r[f'w4_{c}'] = bool(ch['ids'][ch['pos']['PS']] == chT['ids'][chT['pos']['PS']] and tail_ok(C, pid, ids))
                    r[f'len_{c}'] = len(ch['ids']); r[f'w4short_{c}'] = bool(tail_short_ok(C, pid, ids))
            rows.append(r)
    df = pd.DataFrame(rows); P['out'].joinpath('config').mkdir(parents=True, exist_ok=True); df.to_csv(P['out'] / 'config/precheck_units.csv', index=False)
    rep = {}
    for run_ in ('b600', 'bsa'):
        x = df[df.run == run_]; y = x[x.chain]
        rep[run_] = dict(n=len(x), chain=int(x.chain.sum()), **{f'has_{c}': int(y[f'has_{c}'].sum()) for c in COPIES[run_][1:]},
                         **{f'w4_{c}': float(y[f'w4_{c}'].dropna().astype(float).mean()) for c in COPIES[run_][1:]},
                         **{f'w4short_{c}': float(y[f'w4short_{c}'].dropna().astype(float).mean()) for c in COPIES[run_][1:]},
                         max_len=int(np.nanmax(y[[f'len_{c}' for c in COPIES[run_][1:]]].to_numpy())))
    if 'group' in sample600():
        s = sample600().set_index('paper_id'); y = df[(df.run == 'b600') & df.chain]
        rep['b600']['target_chain'] = int((s.loc[y.paper_id, 'group'] == 'target').sum())
        rep['b600']['target_with_fict'] = int((s.loc[y[y.has_fict].paper_id, 'group'] == 'target').sum())
    r = bsa().set_index('paper_id'); y = df[(df.run == 'bsa') & df.chain]; rep['bsa']['guarded_chain'] = int(r.loc[y.paper_id, 'guarded'].sum())
    rep['tp6_missing'] = int(tp.donor_tp6.isna().sum()); rep['tp6_mean_cos'] = float(tp.cos_tp6.mean()); rep['rules_sha256'] = RULES_SHA
    log('precheck', json.dumps(rep, default=str))
    for run_ in ('b600', 'bsa'):
        for c in COPIES[run_][1:]:
            if rep[run_][f'w4_{c}'] < 1: log('WARN precheck W4', run_, c, rep[run_][f'w4_{c}'])
    (P['out'] / 'config/precheck.json').write_text(json.dumps(rep, indent=1, default=str)); log('PRECHECK DONE')


# ------------------------------------------------------------------ analysis
def load_raw(root, run_):
    fs = sorted((Path(root) / run_).glob('shard_*.npz')); parts = [dict(np.load(f)) for f in fs]; parts = [p for p in parts if len(p['paper_id'])]
    keys = ('paper_id', 'mlp', 'attn', 'emb', 'rms', 'gold_logit', 'rank', 'valid', 'donor_mlpA')
    d = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    d['metas'] = [json.loads(str(np.load(f)['meta'])) for f in fs]; d['n_files'] = len(fs)
    d['skipped'] = int(sum(len(np.load(f)['skipped']) for f in fs)); return d


def analyze(a):
    import pandas as pd
    root = Path(a.root) if a.root else P['out']; out = Path(a.out) if a.out else P['sum']; out.mkdir(parents=True, exist_ok=True)
    tiny = bool(getattr(a, 'tiny', False)); rh = check_rules(); B = A.Boot(nb=NB, seed=BSEED)
    rows, BO, checks, DATA = [], {}, {}, {}
    for run_ in ('b600', 'bsa'):
        D = load_raw(root, run_); pids = D['paper_id']; cps = COPIES[run_]; ci_ = cps.index
        s = D['rms'][:, 0].astype(float)                                                       # [n, 2] unedited true copy scale
        mlp = D['mlp'].astype(float)
        X = {'Bp': mlp[:, :, B_L, 1].sum(2) * s[:, 1:2], 'GL': D['gold_logit'][:, :, 1].astype(float),
             'Ap': mlp[:, :, A_L, 1].sum(2) * s[:, 1:2], 'Lp': mlp[:, :, LATE, 1].sum(2) * s[:, 1:2]}
        DATA[run_] = (pids, X, D['valid'])
        if run_ == 'b600':
            g = sample600().set_index('paper_id').group.reindex(pids).to_numpy()
            sets = {'b600 target (primary)': g == 'target', 'b600 control': g == 'control', 'b600 all': np.ones(len(pids), bool)}
        else:
            r = bsa().set_index('paper_id'); gd = r.guarded.reindex(pids).to_numpy().astype(bool); gg = r.group.reindex(pids).to_numpy()
            sets = {'bsa guarded (primary)': gd, 'bsa guarded target': gd & (gg == 'target'), 'bsa all': np.ones(len(pids), bool)}
        for sname, msk in sets.items():
            e, b = B.mean(pids[msk], X['Bp'][msk, 0] - X['Bp'][msk, ci_('f0')]); BO[(sname, 'gap_Bp')] = (e, b)
            e2, b2 = B.mean(pids[msk], X['GL'][msk, 0] - X['GL'][msk, ci_('f0')]); BO[(sname, 'gap_GL')] = (e2, b2)
            for c in cps[1:]:
                mv = msk & D['valid'][:, ci_(c)]
                for q in ('Bp', 'GL', 'Ap', 'Lp'):
                    num = X[q][mv, ci_(c)] - X[q][mv, ci_('f0')]; den = X[q][mv, 0] - X[q][mv, ci_('f0')]
                    e, b = B.ratio(pids[mv], num, den); BO[(sname, c, q)] = (e, b); lo, hi = A.Boot.ci(b)
                    rows.append(dict(set=sname, donor=c, quantity=f'R_{q}', estimate=e, lo=lo, hi=hi, n=int(mv.sum()),
                                     mean_gap=float(np.mean(den)) if len(den) else np.nan))
                e, b = B.mean(pids[mv], X['Bp'][mv, ci_(c)] - X['Bp'][mv, ci_('f0')]); lo, hi = A.Boot.ci(b)
                rows.append(dict(set=sname, donor=c, quantity='Bp(d) − Bp(f0)', estimate=e, lo=lo, hi=hi, n=int(mv.sum())))
        mc = [x.get('check', {}) for x in D['metas']]
        checks[run_] = {k: (min([c[k] for c in mc if c.get(k) is not None]) if any(c.get(k) is not None for c in mc) else None)
                        for k in ('w1_share', 'w2_share', 'w3_share', 'w4_share', 'w6_share')}
        checks[run_].update(n_files=D['n_files'], n_papers=len(pids), skipped=D['skipped'])
    # W5 parity with bandAB (papers in both)
    try:
        fb = sorted((A.R13 / 'raw/bandAB').glob('shard_*.npz'))
        if fb and not tiny:
            zz = [dict(np.load(f)) for f in fb]; bp = np.concatenate([z['paper_id'] for z in zz]); bm = np.concatenate([z['mlp'] for z in zz]).astype(float)
            br = np.concatenate([z['rms'] for z in zz]).astype(float); bc = [str(x) for x in zz[0]['conds']]
            idx = {p: i for i, p in enumerate(bp)}; ok = []
            for run_ in ('b600', 'bsa'):
                pids, X, _ = DATA[run_]; cps = COPIES[run_]
                for j, p in enumerate(pids):
                    if p not in idx: continue
                    i = idx[p]; sT = br[i, bc.index('true'), 1]
                    for ours, theirs in ((0, 'true'), (cps.index('f0'), 'rpos@PS')):
                        v = bm[i, bc.index(theirs), B_L, 1].sum() * sT; ok.append(abs(X['Bp'][j, ours] - v) <= 0.25 + 0.02 * abs(v))
            checks['w5_parity_bandAB'] = dict(n=len(ok), share=float(np.mean(ok)) if ok else None)
            if ok and np.mean(ok) < 0.95: log('WARN W5 parity bandAB', np.mean(ok))
    except Exception as ex: log('WARN W5 failed', repr(ex)); checks['w5_parity_bandAB'] = repr(ex)
    tab = pd.DataFrame(rows); tab.to_csv(out / 'x2key_recovery.csv', index=False)
    # ---- readings
    est = lambda k: BO[k][0]; ci = lambda k: A.Boot.ci(BO[k][1])
    def diff(k1, k2):
        b = BO[k1][1] - BO[k2][1]; return BO[k1][0] - BO[k2][0], A.Boot.ci(b), b
    P6, PS_ = 'b600 target (primary)', 'bsa guarded (primary)'
    rd = {}
    pre = {s_: ci((s_, 'gap_Bp'))[0] > 0 for s_ in (P6, PS_)}
    rd['precondition_gap_Bp'] = {s_: dict(gap=est((s_, 'gap_Bp')), ci=ci((s_, 'gap_Bp')), ok=pre[s_]) for s_ in (P6, PS_)}
    R = lambda s_, c: (est((s_, c, 'Bp')), ci((s_, c, 'Bp')))
    tags = []
    # K1
    rf, cf = R(P6, 'fict'); rt6, ct6 = R(P6, 'tp6'); df_, dfc, _ = diff((P6, 'fict', 'Bp'), (P6, 'tp6', 'Bp'))
    rd['fict_minus_tp6'] = dict(est=df_, ci=dfc)
    k1 = pre[P6] and rf >= 0.5 and cf[0] > 0
    if k1:
        t = "K1 band A's key is meaning-based"
        if dfc[0] > 0: t += ' — beyond topic (meaning of THIS title, not just its field/topic)'
        elif rt6 >= 0.5: t += ' — but not separable from topic-level similarity'
        tags.append(t)
    # K2
    rs, cs = R(PS_, 'sa'); rtp, ctp = R(PS_, 'tp'); ds, dsc, _ = diff((PS_, 'sa', 'Bp'), (PS_, 'tp', 'Bp')); rd['sa_minus_tp'] = dict(est=ds, ci=dsc)
    if pre[PS_] and rs >= 0.5:
        tags.append('K2 band A already writes author-level information' if dsc[0] > 0 else 'K2-partial: same-author donor works, not separable from topic')
    k2 = pre[PS_] and rs >= 0.5 and dsc[0] > 0
    # K3
    allR = [R(P6, 'fict'), R(P6, 'tp6'), R(PS_, 'sa'), R(PS_, 'tp')]
    if all(c_[1] < 0.5 for _, c_ in allR): tags.append('K3 key is paper-specific beyond meaning (only the own title restores ≥ half)')
    elif all(r_ < 0.5 for r_, _ in allR) and not tags: tags.append('K3-leaning: all donors < 0.5 but some CI reaches 0.5 (inconclusive)')
    if not tags: tags.append('K4 inconclusive')
    partial = [f'{s_.split()[0]}:{c}' for s_, c in ((P6, 'fict'), (P6, 'tp6'), (PS_, 'sa'), (PS_, 'tp')) if 0.2 <= R(s_, c)[0] < 0.5 and R(s_, c)[1][0] > 0]
    if partial: tags.append('partial transfer (0.2–0.5, CI > 0): ' + ', '.join(partial))
    warns = []
    for s_ in (P6, PS_):
        r1, c1 = R(s_, 'f1')
        if (c1[0] > 0 or c1[1] < 0) and abs(r1) > 0.2: warns.append(f'WARN different-paper baseline unstable in {s_}: R_B(f1) {r1:+.3f} {c1}')
        rs_, cs_ = R(s_, 'self')
        if not (0.95 <= rs_ <= 1.05): warns.append(f'WARN construction: R_B(self) {rs_:+.3f} in {s_}')
    for s_, c in ((P6, 'fict'), (P6, 'tp6'), (PS_, 'sa'), (PS_, 'tp')):
        ra = est((s_, c, 'Ap'))
        if ra >= 0.5: warns.append(f'NOTE {c}: R_A = {ra:+.3f} ≥ 0.5 — the donor\'s band-A write itself already pushes the gold token (key and content not separated)')
    if any(w.startswith('WARN different') for w in warns): tags = [t + ' (qualified by unstable baseline)' for t in tags]
    rd['readings'] = tags; rd['warns'] = warns; rd['checks'] = checks
    (out / 'x2key_verdict.json').write_text(json.dumps(rd, indent=1, default=lambda o: list(o) if isinstance(o, tuple) else str(o)))
    # ---- figure
    fig = out / 'x2key_recovery.png'
    try:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        f, axs = plt.subplots(1, 2, figsize=(13, 5))
        for ax, (s_, cl, ttl) in zip(axs, ((P6, ['self', 'f1', 'fict', 'tp6'], 'b600 target'), (PS_, ['self', 'f1', 'sa', 'tp'], 'bsa guarded'))):
            for qo, q, col in ((-0.18, 'Bp', '#2b6cb0'), (0.18, 'GL', '#c05621')):
                es = [est((s_, c, q)) for c in cl]; cc = [ci((s_, c, q)) for c in cl]
                x = np.arange(len(cl)) + qo
                ax.bar(x, es, width=0.34, color=col, yerr=[[e - c_[0] for e, c_ in zip(es, cc)], [c_[1] - e for e, c_ in zip(es, cc)]], capsize=3,
                       label='band-B push (L57–61)' if q == 'Bp' else 'final gold logit')
                for xi, e in zip(x, es): ax.text(xi, e, f'{e:+.2f}', ha='center', va='bottom' if e >= 0 else 'top', fontsize=8)
            for yv, lab in ((0, 'false_0 (baseline)'), (0.5, 'reading threshold 0.5'), (1, 'own true title (ceiling)')):
                ax.axhline(yv, color='k' if yv != 0.5 else '#c53030', lw=0.8, ls='-' if yv != 0.5 else '--'); ax.text(len(cl) - 0.5, yv, lab, ha='right', va='bottom', fontsize=8)
            ax.set_xticks(np.arange(len(cl))); ax.set_xticklabels(cl); ax.set_title(f'{ttl}: recovery R when band A (L52–56) at PS comes from donor', fontsize=9)
            ax.set_ylabel('R = (donor − false_0) / (true − false_0)'); ax.legend(fontsize=8, loc='upper left')
        f.tight_layout(); f.savefig(fig, dpi=130); plt.close(f)
    except Exception as ex: log('WARN figure failed', repr(ex))
    # ---- report
    f3 = lambda x: 'nan' if x is None or not np.isfinite(x) else f'{x:+.3f}'
    fc = lambda c: f'[{f3(c[0])}, {f3(c[1])}]'
    L = ['# X2 — What key does band A (L52–56) hand to band B (L57–61)? — EXPLORATORY', '',
         f'Run {time.strftime("%Y-%m-%dT%H:%M:%S")}; rules `rules_written_before_data.md` sha256 {rh[:16]}… (verified); script sha256 {sha(__file__)[:16]}…; '
         f'author-team bootstrap {NB} (seed {BSEED}), 95 % percentile CIs, no multiplicity correction. Edit: L52–56 MLP outputs at PS of the true chain := donor run\'s '
         'values at its PS. R = Σ(X(donor) − X(false_0)) / Σ(X(true) − X(false_0)); X = band-B push (Σ L57–61 MLP DLA on the gold surname token, fixed true-run scale; primary), '
         'final gold logit (own scale), band-A direct push, late L62–63 push.' + (' **TINY TEST — random model, numbers meaningless.**' if tiny else ''), '',
         '## Readings (rules K1–K4)', ''] + [f'- {t}' for t in tags] + [f'- {w}' for w in warns] + [
         '', f'Precondition (gap Bp(true) − Bp(f0) CI > 0): ' + '; '.join(f'{k_}: {f3(v["gap"])} {fc(v["ci"])} ok={v["ok"]}' for k_, v in rd['precondition_gap_Bp'].items()),
         f'R_B(fict) − R_B(tp6) = {f3(df_)} {fc(dfc)};  R_B(sa) − R_B(tp) = {f3(ds)} {fc(dsc)}', '',
         '## Recovery table', '', '| set | donor | n | R band-B push [CI] | R final gold logit [CI] | R band-A direct push [CI] | R late L62–63 [CI] |', '|---|---|---|---|---|---|---|']
    for s_ in [x for x in dict.fromkeys(tab.set)]:
        for c in [x for x in dict.fromkeys(tab[tab.set == s_].donor)]:
            cells = [f'{f3(est((s_, c, q)))} {fc(ci((s_, c, q)))}' for q in ('Bp', 'GL', 'Ap', 'Lp')]
            n_ = int(tab[(tab.set == s_) & (tab.donor == c) & (tab.quantity == 'R_Bp')].n.iloc[0])
            L.append(f'| {s_} | {c} | {n_} | ' + ' | '.join(cells) + ' |')
    L += ['', 'Gaps (true − f0): ' + '; '.join(f'{s_}: Bp {f3(BO[(s_, "gap_Bp")][0])} {fc(A.Boot.ci(BO[(s_, "gap_Bp")][1]))}, GL {f3(BO[(s_, "gap_GL")][0])} {fc(A.Boot.ci(BO[(s_, "gap_GL")][1]))}'
                                           for s_ in dict.fromkeys(tab.set)), '',
          '## Checks (WARN only; numbers kept)', '', f'- {json.dumps(checks, default=str)}',
          '- thresholds: W1 self = true band-B push (≤ 0.25 + 0.02|v|, ≥ 0.99); W2 donor band-A DLA installed (≤ 1e-3 + 1e-3|v|, ≥ 0.99); W3 P0 unchanged (≤ 0.25, ≥ 0.99); '
          'W4 donor PS token and post-title tail = recipient (= 1); W5 parity with bandAB true / rpos@PS (≥ 0.95); W6 DLA sum ≈ gold logit (≥ 0.99).', '',
          f'Figure: `{fig.name}`; table `x2key_recovery.csv`; verdict `x2key_verdict.json`.', '',
          '## Caveats', '', '- Exploratory, not a locked test; one prompt format; teacher forcing; edit at PS only (band-A writes at title / earlier positions untouched); '
          'MLP outputs only; DLA = direct effect on the gold logit, fixed scale; bsa recipients few, first-author identity rests on name strings; a same-author donor may itself be '
          'recognised; made-up titles may share rare words with the true title; R is a ratio of means.']
    (out / 'report.md').write_text('\n'.join(L) + '\n'); log('ANALYSIS DONE', out)


# ------------------------------------------------------------------ tiny
def tiny(a):
    root = Path(a.root); P['out'] = root / 'raw'; TINY['on'] = True; TINY['npap'] = a.npap
    # tp6 config comes from the real precheck (design, not data); copy path
    real_tp6 = A.R13 / 'raw/x2key/config/b600_tp6.parquet'
    if real_tp6.exists():
        (P['out'] / 'config').mkdir(parents=True, exist_ok=True)
        import shutil; shutil.copy(real_tp6, P['out'] / 'config/b600_tp6.parquet')
    C = None
    for run_ in ('b600', 'bsa'):
        _, C = do_work(run_, '0_1', a.max_minutes, tiny=True, C=C)
    n_before = len(list((P['out'] / 'b600').glob('shard_*.npz'))); do_work('b600', '0', a.max_minutes, tiny=True, C=C)
    log('tiny skip-if-done: files before/after', n_before, len(list((P['out'] / 'b600').glob('shard_*.npz'))))
    # tiny-only construction checks: self copy reproduces true exactly in fp32
    for run_ in ('b600', 'bsa'):
        z = np.load(P['out'] / run_ / 'shard_000.npz'); M = z['mlp']; cps = list(z['copies']); i = cps.index('self')
        log('tiny check self==true max|Δ mlp DLA|', run_, float(np.abs(M[:, i] - M[:, 0]).max()), 'gold logit', float(np.abs(z['gold_logit'][:, i] - z['gold_logit'][:, 0]).max()))
    class X: pass
    y = X(); y.root = str(P['out']); y.out = str(root / 'summary'); y.tiny = True
    analyze(y); log('TINY DONE')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--run', default='b600'); ap.add_argument('--shards', default='0')
    ap.add_argument('--max-minutes', type=float, default=50); ap.add_argument('--root'); ap.add_argument('--out')
    ap.add_argument('--npap', type=int, default=3); ap.add_argument('--tiny', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'precheck': precheck(a)
    elif a.cmd == 'work':
        C = None
        for r_ in a.run.split('_'): _, C = do_work(r_, a.shards, a.max_minutes, C=C)
    elif a.cmd == 'analyze': analyze(a)
    elif a.cmd == 'tiny': tiny(a)
    else: raise SystemExit('unknown command')


if __name__ == '__main__':
    main()
