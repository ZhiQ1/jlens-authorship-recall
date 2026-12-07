"""[Stage 13 · keyvsname] EXPLORATORY (new file 2026-12-06): follow-up of X2 (x2_bandkey.py, imported read-only).
Does band A (L52-56 MLP outputs at PS) hand band B (L57-61) an abstract key (H-key) or already the surname direction (H-name)?
Copies of the recipient's true chain with band A at PS := full donor write / donor write with the surname subspace projected out /
random subspace of the same dimension projected out / false_0 write with only the donor's surname component put in.

Rules (written before any data, read-only, sha checked at every start): 381_stage13/summary_keyvsname/rules_written_before_data.md
Commands:
  precheck                       CPU: chains, surname token sets + top-16 unembedding neighbours (lm_head read on CPU) -> raw/keyvsname/config/
  tiny --root DIR [--npap N]     whole pipeline on a random 64-layer model (CPU), incl. skip-if-done and analysis
  work --run b600|bsa|b600_bsa --shards S   GPU                                               -> raw/keyvsname/<run>/shard_KKK.npz
  analyze [--root DIR --out DIR] CPU                                                           -> summary_keyvsname/
Only code crashes exit non-zero; every numeric check is a WARN.
"""
import argparse, hashlib, json, sys, time, zlib
from pathlib import Path
import numpy as np

H = Path.home() / 'jlens_work'
sys.path.insert(0, str(H / '13_stage13'))
import a18b_common as A
import x2_bandkey as X

RULES = A.R13 / 'summary_keyvsname/rules_written_before_data.md'
RULES_SHA = '0e1d7f1d94340a2fe247c4869f2b8d94af4829ee9ccb663a45e8bb59e8d0508a'
P = dict(out=A.R13 / 'raw/keyvsname', sum=A.R13 / 'summary_keyvsname', cfg=A.R13 / 'raw/keyvsname/config', x2raw=A.R13 / 'raw/x2key')
A_L, B_L, LATE, POS = X.A_L, X.B_L, X.LATE, X.POS
NB, BSEED, TOPK = 2000, 47, 16
DON = {'b600': ['fict', 'tp6'], 'bsa': ['sa', 'tp']}
SUBS = ['SN', 'SN16']                      # rnd controls: RSN, RSN16
TINY = {'on': False, 'npap': None}
CHUNK = {'n': 28}


def log(*x): print(time.strftime('%Y-%m-%dT%H:%M:%S'), 'kvn', *x, flush=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_rules():
    h = sha(RULES)
    if h != RULES_SHA: raise SystemExit(f'RULES CHANGED {h}')
    return h


def copies(run_):
    D = ['self'] + DON[run_]
    c = ['true', 'self', 'f0', 'f1'] + DON[run_]
    for s in SUBS: c += [f'rm_{s}:{d}' for d in D + ['f0']]
    for s in SUBS: c += [f'rnd_{s}:{d}' for d in D]
    for s in SUBS: c += [f'on_{s}:{d}' for d in D]
    c += [f'on_R{s}:self' for s in SUBS]
    return c


# ------------------------------------------------------------------ recipients (primary sets only)
def recipients(run_):
    if run_ == 'b600': s = X.sample600(); return s[s.group == 'target'][['paper_id', 'shard']]
    s = X.bsa(); return s[s.guarded.astype(bool)][['paper_id', 'shard']]


def papers_of(run_, k):
    s = recipients(run_); x = s[s.shard == k].paper_id.tolist()
    return x[:TINY['npap']] if TINY['npap'] else x


def n_shards(run_): return int((X.sample600() if run_ == 'b600' else X.bsa()).shard.max()) + 1


# ------------------------------------------------------------------ subspace token sets (CPU precheck; design only)
def surname_tokens(tok, chT):
    a1, sfi = chT['a1'], chT['sfi']; s = tok.decode(a1[sfi:]).strip()
    vs = []
    for b in (s, s.lower(), s.upper(), s.capitalize()):
        for v in (' ' + b, b):
            if v not in vs: vs.append(v)
    ids = [a1[sfi]]
    for v in vs:
        for t in tok.encode(v, add_special_tokens=False):
            if t not in ids: ids.append(int(t))
    return s, vs, [int(t) for t in ids]


def load_unembed_cpu():
    import torch
    from safetensors import safe_open
    s10 = A.s11().s10
    snap = Path('/scratch/zhang.zhiqi2/hf/hub/models--Qwen--Qwen3-32B/snapshots') / s10.REV
    idx = json.loads((snap / 'model.safetensors.index.json').read_text())['weight_map']
    out = {}
    for k in ('lm_head.weight', 'model.norm.weight'):
        with safe_open(str(snap / idx[k]), framework='pt') as f: out[k] = f.get_tensor(k).float()
    return out['lm_head.weight'] * out['model.norm.weight'][None], out['model.norm.weight']


def cfg_path(): return P['cfg'] / 'subspace_tokens.parquet'


def precheck(a=None):
    import pandas as pd, torch
    check_rules(); torch.set_num_threads(8)
    G = X.gb(); C = A.make_ctx(tiny=True); X.freeze_tp6()
    log('loading lm_head + final norm on CPU'); Wg, gam = load_unembed_cpu(); nrm = Wg.norm(dim=1); log('unembed', tuple(Wg.shape))
    rows = []
    for run_ in ('b600', 'bsa'):
        for pid in recipients(run_).paper_id:
            chT = G.chain(C, pid, 'true')
            if chT is None: rows.append(dict(run=run_, paper_id=pid, chain=False)); continue
            s, vs, ids = surname_tokens(C.tok, chT); g = chT['gold']['PS']
            cos = (Wg @ Wg[g]) / (nrm * nrm[g] + 1e-12); cos[torch.tensor(ids)] = -2
            tv, ti = torch.topk(cos, TOPK)
            M1 = Wg[ids].T.double(); r1 = torch.linalg.matrix_rank(M1).item()
            M2 = Wg[ids + ti.tolist()].T.double(); r2 = torch.linalg.matrix_rank(M2).item()
            dpr = X.donor_prompts(C, run_, pid); w4 = {}
            for c in ['self', 'f0', 'f1'] + DON[run_]:
                q = dpr.get(c)
                if q is None: w4[f'has_{c}'] = False; continue
                ch = X.donor_chain(chT, q); w4[f'has_{c}'] = True
                w4[f'w4ps_{c}'] = bool(ch['ids'][ch['pos']['PS']] == chT['ids'][chT['pos']['PS']]); w4[f'w4tail_{c}'] = bool(X.tail_ok(C, pid, q))
            rows.append(dict(run=run_, paper_id=pid, chain=True, gold=int(g), surname=s, variants=json.dumps(vs), sn_tokens=json.dumps(ids),
                             sn_pieces=json.dumps([C.tok.decode([t]) for t in ids]), top_tokens=json.dumps(ti.tolist()),
                             top_pieces=json.dumps([C.tok.decode([t]) for t in ti.tolist()]), top_cos=json.dumps([round(float(x), 4) for x in tv]),
                             d_SN=int(r1), d_SN16=int(r2), n_sn_tokens=len(ids), **w4))
    df = pd.DataFrame(rows); P['cfg'].mkdir(parents=True, exist_ok=True); df.to_parquet(cfg_path(), index=False)
    df.drop(columns=[]).to_csv(P['cfg'] / 'subspace_tokens.csv', index=False)
    rep = dict(rules_sha256=RULES_SHA, created=time.strftime('%F %T'), sha256_cfg=sha(cfg_path()))
    for run_ in ('b600', 'bsa'):
        y = df[(df.run == run_) & df.chain]
        rep[run_] = dict(n=int((df.run == run_).sum()), chain=int(len(y)), d_SN_mean=float(y.d_SN.mean()), d_SN_min=int(y.d_SN.min()), d_SN_max=int(y.d_SN.max()),
                         d_SN16_mean=float(y.d_SN16.mean()), sn16_rank_deficient=int((y.d_SN16 < y.n_sn_tokens + TOPK).sum()),
                         sn_rank_deficient=int((y.d_SN < y.n_sn_tokens).sum()),
                         **{k: float(y[k].dropna().astype(float).mean()) for k in y.columns if k.startswith(('has_', 'w4ps_', 'w4tail_'))})
        if rep[run_]['d_SN_min'] < 1: log('WARN W7 d_SN < 1', run_)
        for k, v in rep[run_].items():
            if k.startswith('w4ps_') and v < 1: log('WARN precheck W4 PS token', run_, k, v)
    ex = df[df.chain].head(6)[['run', 'paper_id', 'surname', 'sn_pieces', 'top_pieces', 'd_SN', 'd_SN16']].to_dict('records')
    rep['examples'] = ex
    (P['cfg'] / 'precheck.json').write_text(json.dumps(rep, indent=1, default=str)); log('precheck', json.dumps(rep, default=str)[:3000]); log('PRECHECK DONE')


_CFG = {}
def subcfg():
    if 'c' not in _CFG:
        import pandas as pd
        d = pd.read_parquet(cfg_path()); d = d[d.chain]
        _CFG['c'] = {(r.run, r.paper_id): (json.loads(r.sn_tokens), json.loads(r.top_tokens)) for r in d.itertuples()}
    return _CFG['c']


# ------------------------------------------------------------------ GPU pieces
def basis(C, toks):
    """orthonormal basis [d, k] (fp32) of span{gamma * W_U[t]}; rank tolerance 1e-6 of the largest |R_ii|."""
    torch = C.torch; dev = C.WU.device
    M = (C.WU[torch.tensor(toks, device=dev)].float() * C.gam.to(dev)[None]).T
    Q, R = torch.linalg.qr(M); d = R.diagonal().abs(); keep = d > 1e-6 * d.max()
    return Q[:, keep]


def rbasis(C, k, seed):
    torch = C.torch; g = torch.Generator().manual_seed(int(seed))
    M = torch.randn(C.WU.shape[1], k, generator=g, dtype=torch.float32).to(C.WU.device)
    return torch.linalg.qr(M)[0]


def proj(Q, v): return (v @ Q) @ Q.T      # v [..., d]


def compute(C, u):
    run_, k = u; X.setup(C); torch = C.torch; G = X.gb(); m = C.model
    cps = copies(run_); pids = papers_of(run_, k); SC = subcfg(); dev = C.WU.device
    dnames = ['self', 'f0', 'f1'] + DON[run_]
    keys = ('mlp', 'attn', 'emb', 'rms', 'gold_logit', 'rank', 'valid', 'donor_mlpA', 'normsh', 'gpushsh', 'dims')
    out = {x: [] for x in keys}; keep, skipped = [], []; chk = dict(w1=[], w2=[], w3=[], w4=[], w6=[])
    for pid in pids:
        chT = G.chain(C, pid, 'true')
        if chT is None or (run_, pid) not in SC: skipped.append(pid); continue
        gold = torch.tensor([chT['gold'][q] for q in POS], device=m.input_device)
        PT = [chT['pos'][q] for q in POS]; psT = chT['pos']['PS']; dpr = X.donor_prompts(C, run_, pid)
        V, dA = {}, {}
        for c in dnames:
            ids_d = dpr.get(c)
            if ids_d is None: continue
            ch = X.donor_chain(chT, ids_d); chk['w4'].append(ch['ids'][ch['pos']['PS']] == chT['ids'][psT])
            r = X.run(C, ch['ids'], [ch['pos'][q] for q in POS], gold)
            V[c] = r['vec'][0, :, 1].float().to(dev); dA[c] = r['mlp'][0, A_L, 1].double().cpu().numpy()
        snt, topt = SC[(run_, pid)]
        Qs = {'SN': basis(C, snt), 'SN16': basis(C, snt + topt)}
        seed = zlib.crc32(str(pid).encode())
        Qs['RSN'] = rbasis(C, Qs['SN'].shape[1], seed); Qs['RSN16'] = rbasis(C, Qs['SN16'].shape[1], seed + 1)
        dims = np.array([Qs[x].shape[1] for x in ('SN', 'SN16', 'RSN', 'RSN16')])
        # norm shares (donor x subspace x [5 layers + summed write]) and share of the summed write's direct gold push
        U = C.WU[gold[1].to(dev)].float() * C.gam.to(dev)
        nsh = np.full((len(dnames), 4, 6), np.nan, np.float32); gsh = np.full((len(dnames), 4), np.nan, np.float32)
        for i, c in enumerate(dnames):
            if c not in V: continue
            vv = torch.cat([V[c], V[c].sum(0, keepdim=True)], 0)
            for j, x in enumerate(('SN', 'SN16', 'RSN', 'RSN16')):
                pv = proj(Qs[x], vv); nsh[i, j] = (pv.pow(2).sum(-1) / vv.pow(2).sum(-1)).cpu().numpy()
                gsh[i, j] = float((pv[-1] @ U) / (vv[-1] @ U))
        # intended band-A vectors per copy
        tgt, valid = [], []
        for c in cps:
            if c == 'true': tgt.append(None); valid.append(True); continue
            if ':' not in c: d, op, s_ = c, 'full', None
            else: h, d = c.split(':'); op, s_ = h.split('_', 1)
            need = [d] + (['f0'] if op == 'on' else [])
            if any(n not in V for n in need): tgt.append(None); valid.append(False); continue
            if op == 'full': v = V[d]
            elif op == 'rm': v = V[d] - proj(Qs[s_], V[d])
            elif op == 'rnd': Q = Qs['R' + s_]; v = V[d] - proj(Q, V[d])
            else: Q = Qs[s_]; v = V['f0'] - proj(Q, V['f0']) + proj(Q, V[d])
            tgt.append(v); valid.append(True)
        specs = [({l: (psT, t[j]) for j, l in enumerate(A_L)} if t is not None else {}) for t in tgt]
        parts = []
        for i0 in range(0, len(cps), CHUNK['n']):
            parts.append(X.run(C, chT['ids'], PT, gold, specs=specs[i0:i0 + CHUNK['n']], batch=len(specs[i0:i0 + CHUNK['n']])))
        T = {x: torch.cat([p[x] for p in parts], 0) for x in ('mlp', 'attn', 'emb', 'rms', 'gold_logit', 'rank', 'vec')}
        cpu = lambda x: x.double().cpu().numpy()
        M, Att, Em, R_, GL = cpu(T['mlp']), cpu(T['attn']), cpu(T['emb']), cpu(T['rms']), cpu(T['gold_logit'])
        s = R_[0]; Bp = M[:, B_L, 1].sum(1) * s[1]; Ap = M[:, A_L, 1].sum(1) * s[1]
        if 'self' in V: chk['w1'].append(abs(Bp[cps.index('self')] - Bp[0]) <= 0.25 + 0.02 * abs(Bp[0]))
        for e, c in enumerate(cps):
            if tgt[e] is None: continue
            got = T['vec'][e, :, 1].float(); err = ((got - tgt[e]).norm(dim=-1) / (tgt[e].norm(dim=-1) + 1e-9)).cpu().numpy()
            chk['w2'] += list(err <= 1e-2); chk['w3'] += list(np.abs((M[e, :, 0] - M[0, :, 0]) * s[0]) <= 0.25)
            if c.startswith('rm_SN:'):
                fd = c.split(':')[1]; ref = abs(Ap[cps.index(fd)]) if fd in cps else 0.0
                chk['w6'].append(abs(Ap[e]) <= 0.05 + 0.01 * ref)
        da = np.full((len(dnames), 5), np.nan)
        for i, c in enumerate(dnames):
            if c in dA: da[i] = dA[c]
        for x, v in (('mlp', M), ('attn', Att), ('emb', Em), ('rms', R_), ('gold_logit', GL), ('rank', cpu(T['rank']))):
            out[x].append(v.astype(np.float32))
        out['valid'].append(np.array(valid)); out['donor_mlpA'].append(da.astype(np.float32)); out['normsh'].append(nsh); out['gpushsh'].append(gsh)
        out['dims'].append(dims); keep.append(pid)
    d = {x: np.stack(v) for x, v in out.items()} if keep else {x: np.zeros((0,)) for x in out}
    d.update(paper_id=np.array(keep), copies=np.array(cps), donors=np.array(dnames), skipped=np.array(skipped))
    sh = lambda x: float(np.mean(x)) if len(x) else None
    ck = dict(n_papers=len(keep), skipped=len(skipped), **{f'{k_}_share': sh(v) for k_, v in chk.items()})
    for key, thr in (('w1_share', 0.99), ('w2_share', 0.99), ('w3_share', 0.99), ('w4_share', 1.0), ('w6_share', 0.99)):
        if ck[key] is not None and ck[key] < thr: log(f'WARN {key}', ck[key], 'threshold', thr, 'unit', u)
    return d, dict(check=ck, script_sha256=sha(__file__), rules_sha256=RULES_SHA, x2_script_sha256=sha(X.__file__), exploratory=True)


def out_path(u): return P['out'] / u[0] / f'shard_{u[1]:03d}.npz'


def units_of(run_, s):
    if s == 'all': return [(run_, k) for k in range(n_shards(run_))]
    return [(run_, k) for k in A.parse_shards(s.replace('_', ','), n_shards(run_))]


def do_work(run_, shards, max_minutes, tiny=False, C=None):
    check_rules(); t0 = time.monotonic()
    miss, C = A.work(units_of(run_, shards), out_path, compute, max_minutes=max_minutes, C=C, tiny=tiny, tag=f'kvn-{run_}')
    log('TIMING work_s', run_, round(time.monotonic() - t0, 1), 'missing', miss); return miss, C


# ------------------------------------------------------------------ analysis
def load_raw(root, run_):
    fs = sorted((Path(root) / run_).glob('shard_*.npz')); parts = [dict(np.load(f)) for f in fs]; parts = [p for p in parts if len(p['paper_id'])]
    keys = ('paper_id', 'mlp', 'gold_logit', 'rms', 'valid', 'normsh', 'gpushsh', 'dims')
    d = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    d['donors'] = [str(x) for x in parts[0]['donors']]
    d['metas'] = [json.loads(str(np.load(f)['meta'])) for f in fs]; d['n_files'] = len(fs)
    d['skipped'] = int(sum(len(np.load(f)['skipped']) for f in fs)); return d


def analyze(a):
    import pandas as pd
    root = Path(a.root) if a.root else P['out']; out = Path(a.out) if a.out else P['sum']; out.mkdir(parents=True, exist_ok=True)
    tiny = bool(getattr(a, 'tiny', False)); rh = check_rules(); B = A.Boot(nb=NB, seed=BSEED)
    SETS = {'b600': 'b600 target (primary)', 'bsa': 'bsa guarded (primary)'}
    BO, rows, checks, DATA, NS = {}, [], {}, {}, []
    for run_ in ('b600', 'bsa'):
        D = load_raw(root, run_); pids = D['paper_id']; cps = copies(run_); ci_ = cps.index; sname = SETS[run_]
        s = D['rms'][:, 0].astype(float); mlp = D['mlp'].astype(float)
        Xq = {'Bp': mlp[:, :, B_L, 1].sum(2) * s[:, 1:2], 'GL': D['gold_logit'][:, :, 1].astype(float),
              'Ap': mlp[:, :, A_L, 1].sum(2) * s[:, 1:2], 'Lp': mlp[:, :, LATE, 1].sum(2) * s[:, 1:2]}
        DATA[run_] = (pids, Xq, D)
        e, b = B.mean(pids, Xq['Bp'][:, 0] - Xq['Bp'][:, ci_('f0')]); BO[(sname, 'gap_Bp')] = (e, b)
        e, b = B.mean(pids, Xq['GL'][:, 0] - Xq['GL'][:, ci_('f0')]); BO[(sname, 'gap_GL')] = (e, b)
        for c in cps[1:]:
            mv = D['valid'][:, ci_(c)].astype(bool)
            for q in Xq:
                num = Xq[q][mv, ci_(c)] - Xq[q][mv, ci_('f0')]; den = Xq[q][mv, 0] - Xq[q][mv, ci_('f0')]
                e, b = B.ratio(pids[mv], num, den); BO[(sname, c, q)] = (e, b); lo, hi = A.Boot.ci(b)
                rows.append(dict(set=sname, cond=c, quantity=f'R_{q}', estimate=e, lo=lo, hi=hi, n=int(mv.sum())))
        # norm shares
        for i, dn in enumerate(D['donors']):
            for j, x in enumerate(('SN', 'SN16', 'RSN', 'RSN16')):
                v = D['normsh'][:, i, j, :].astype(float); g = D['gpushsh'][:, i, j].astype(float)
                NS.append(dict(set=sname, donor=dn, subspace=x, dim_mean=float(np.mean(D['dims'][:, j])), dim_median=float(np.median(D['dims'][:, j])),
                               dim_min=int(np.min(D['dims'][:, j])), dim_max=int(np.max(D['dims'][:, j])),
                               **{f'normshare_L{l}_mean': float(np.nanmean(v[:, k])) for k, l in enumerate(A_L)},
                               normshare_layers_mean=float(np.nanmean(v[:, :5])), normshare_layers_median=float(np.nanmedian(v[:, :5])),
                               normshare_sum_mean=float(np.nanmean(v[:, 5])), normshare_sum_median=float(np.nanmedian(v[:, 5])),
                               goldpush_share_sum_median=float(np.nanmedian(g))))
        mc = [x.get('check', {}) for x in D['metas']]
        checks[run_] = {k: (min([c[k] for c in mc if c.get(k) is not None]) if any(c.get(k) is not None for c in mc) else None)
                        for k in ('w1_share', 'w2_share', 'w3_share', 'w4_share', 'w6_share')}
        checks[run_].update(n_files=D['n_files'], n_papers=len(pids), skipped=D['skipped'])
    # W5 replication vs X2 raw
    w5 = {}
    try:
        if not tiny:
            for run_ in ('b600', 'bsa'):
                fs = sorted((P['x2raw'] / run_).glob('shard_*.npz')); zz = [dict(np.load(f)) for f in fs]
                bp = np.concatenate([z['paper_id'] for z in zz]); bm = np.concatenate([z['mlp'] for z in zz]).astype(float)
                br = np.concatenate([z['rms'] for z in zz]).astype(float); xc = [str(x) for x in zz[0]['copies']]; idx = {p: i for i, p in enumerate(bp)}
                pids, Xq, _ = DATA[run_]; cps = copies(run_); ok = []
                for j, p in enumerate(pids):
                    if p not in idx: continue
                    i = idx[p]; sT = br[i, 0, 1]
                    for c in ('true', 'f0', DON[run_][0]):
                        v = bm[i, xc.index(c), B_L, 1].sum() * sT; o = Xq['Bp'][j, cps.index(c)]
                        if np.isfinite(v) and np.isfinite(o): ok.append(abs(o - v) <= 0.25 + 0.02 * abs(v))
                w5[run_] = dict(n=len(ok), share=float(np.mean(ok)) if ok else None)
                if ok and np.mean(ok) < 0.95: log('WARN W5 parity X2', run_, np.mean(ok))
    except Exception as ex: log('WARN W5 failed', repr(ex)); w5['error'] = repr(ex)
    checks['w5_replication_x2'] = w5
    pd.DataFrame(rows).to_csv(out / 'keyvsname_recovery.csv', index=False); nst = pd.DataFrame(NS); nst.to_csv(out / 'keyvsname_normshare.csv', index=False)
    # ---- readings
    est = lambda k: BO[k][0]; ci = lambda k: A.Boot.ci(BO[k][1])
    def share(sname, c, d, q='Bp'):
        b = BO[(sname, c, q)][1] / BO[(sname, d, q)][1]; return BO[(sname, c, q)][0] / BO[(sname, d, q)][0], A.Boot.ci(b), b
    rd = dict(rules_sha256=rh, gaps={}, per_donor={}, warns=[], checks=checks)
    for sname in SETS.values(): rd['gaps'][sname] = dict(Bp=(est((sname, 'gap_Bp')), ci((sname, 'gap_Bp'))), GL=(est((sname, 'gap_GL')), ci((sname, 'gap_GL'))))
    def label(sname, d, sub, q='Bp'):
        rf, cf = est((sname, d, q)), ci((sname, d, q))
        if not (cf[0] > 0.2): return dict(label=f'{d}: not interpretable (R_full CI lower ≤ 0.2)', R_full=rf, R_full_ci=cf)
        rm, rmc, _ = share(sname, f'rm_{sub}:{d}', d, q); rn, rnc, _ = share(sname, f'rnd_{sub}:{d}', d, q); on, onc, _ = share(sname, f'on_{sub}:{d}', d, q)
        rm0 = est((sname, f'rm_{sub}:f0', q)) / rf
        res = dict(R_full=rf, R_full_ci=cf, sh_rm=rm, sh_rm_ci=rmc, sh_rnd=rn, sh_rnd_ci=rnc, sh_on=on, sh_on_ci=onc,
                   additivity=rm + on, sh_rm_baseline_corrected=rm - rm0)
        if rm >= 0.5 and abs(rn - 1) <= 0.1 and on <= 0.2:
            res['label'] = 'H-key: band B reads more than a written surname'
            res['firm'] = bool(rmc[0] >= 0.5 and onc[1] <= 0.2)
        elif rm <= 0.2 and on >= 0.5:
            res['label'] = 'H-name: band A already writes the surname, band B amplifies'
            if rn < 0.9: res['label'] += ' (qualified: random removal of the same dimension also lowers R)'
            res['firm'] = bool(rmc[1] <= 0.2 and onc[0] >= 0.5)
        else: res['label'] = 'mixed'; res['firm'] = None
        if res['firm'] is not None: res['label'] += ' (CI-firm)' if res['firm'] else ' (point only)'
        return res
    overall = {}
    for sub in SUBS:
        for q in ('Bp', 'GL'):
            per = {}
            for run_ in ('b600', 'bsa'):
                sname = SETS[run_]
                for d in ['self'] + DON[run_]: per[f'{run_}:{d}'] = label(sname, d, sub, q)
            rd['per_donor'][f'{sub}/{q}'] = per
            prim = [per[k]['label'] for k in ('b600:self', 'bsa:self', 'b600:fict', 'bsa:sa')]
            base = [p_.split(' (')[0] for p_ in prim]
            ok1 = len(set(base)) == 1 and not base[0].endswith('not interpretable')
            overall[f'{sub}/{q}'] = (base[0] if ok1 else 'mixed across donors: ' + '; '.join(f'{k}={v}' for k, v in zip(('b600:self', 'bsa:self', 'b600:fict', 'bsa:sa'), prim)))
    rd['overall'] = overall
    kind = lambda t: 'H-key' if t.startswith('H-key') else 'H-name' if t.startswith('H-name') else 'mixed'
    if kind(overall['SN/Bp']) != kind(overall['SN16/Bp']):
        rd['warns'].append('reading not robust to subspace size (SN vs SN16)')
    for run_ in ('b600', 'bsa'):
        sname = SETS[run_]; r1, c1 = est((sname, 'f1', 'Bp')), ci((sname, 'f1', 'Bp'))
        if (c1[0] > 0 or c1[1] < 0) and abs(r1) > 0.2: rd['warns'].append(f'WARN different-paper baseline unstable in {sname}: R_B(f1) {r1:+.3f}')
        rs = est((sname, 'self', 'Bp'))
        if not (0.95 <= rs <= 1.05): rd['warns'].append(f'WARN construction: R_B(full:self) {rs:+.3f} in {sname}')
    anchors = {('b600', 'fict'): 0.714, ('bsa', 'sa'): 0.934}
    for (run_, d), v in anchors.items():
        r = est((SETS[run_], d, 'Bp'))
        if abs(r - v) > 0.05 and not tiny: rd['warns'].append(f'WARN W5 anchor: R_full({d}) {r:+.3f} vs X2 {v:+.3f}')
        rd.setdefault('anchors', {})[f'{run_}:{d}'] = dict(now=r, x2=v)
    for run_, ck in checks.items():
        if run_ == 'w5_replication_x2': continue
        for k_, thr in (('w1_share', 0.99), ('w2_share', 0.99), ('w3_share', 0.99), ('w4_share', 1.0), ('w6_share', 0.99)):
            if ck.get(k_) is not None and ck[k_] < thr: rd['warns'].append(f'WARN {run_} {k_} {ck[k_]:.3f} < {thr}')
    (out / 'keyvsname_verdict.json').write_text(json.dumps(rd, indent=1, default=lambda o: list(o) if isinstance(o, tuple) else str(o)))
    # ---- figure
    fig = out / 'keyvsname_recovery.png'
    try:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        conds = [('full', '{d}', '#2b6cb0'), ('rm SN', 'rm_SN:{d}', '#c53030'), ('rnd SN', 'rnd_SN:{d}', '#718096'), ('on SN', 'on_SN:{d}', '#2f855a'),
                 ('rm SN16', 'rm_SN16:{d}', '#fc8181'), ('rnd SN16', 'rnd_SN16:{d}', '#a0aec0'), ('on SN16', 'on_SN16:{d}', '#68d391')]
        f, axs = plt.subplots(1, 2, figsize=(15, 5.2))
        for ax, run_ in zip(axs, ('b600', 'bsa')):
            sname = SETS[run_]; ds = ['self'] + DON[run_]; w = 0.12
            for k_, (lab, pat, col) in enumerate(conds):
                es = [est((sname, pat.format(d=d), 'Bp')) for d in ds]; cc = [ci((sname, pat.format(d=d), 'Bp')) for d in ds]
                x = np.arange(len(ds)) + (k_ - 3) * w
                ax.bar(x, es, width=w, color=col, label=lab, yerr=[[e - c_[0] for e, c_ in zip(es, cc)], [c_[1] - e for e, c_ in zip(es, cc)]], capsize=2)
                for xi, e in zip(x, es): ax.text(xi, e + 0.02, f'{e:.2f}', ha='center', va='bottom', fontsize=6, rotation=90)
            for yv, lab, ls in ((0, 'false_0 baseline', '-'), (1, 'own true title', '-'), (0.2, '0.2', ':'), (0.5, '0.5', '--')):
                ax.axhline(yv, color='k' if ls == '-' else '#c53030', lw=0.8, ls=ls); ax.text(len(ds) - 0.45, yv, lab, ha='right', va='bottom', fontsize=7)
            ax.set_xticks(np.arange(len(ds))); ax.set_xticklabels(ds); ax.set_ylabel('R band-B push = (copy − false_0)/(true − false_0)')
            ax.set_title(f'{sname}: band A at PS = donor write, surname subspace removed / only', fontsize=9); ax.legend(fontsize=7, ncol=4, loc='upper right')
        f.tight_layout(); f.savefig(fig, dpi=130); plt.close(f)
    except Exception as ex: log('WARN figure failed', repr(ex))
    # ---- report
    f3 = lambda x: 'nan' if x is None or not np.isfinite(x) else f'{x:+.3f}'
    fc = lambda c: f'[{f3(c[0])}, {f3(c[1])}]'
    L = ['# keyvsname — abstract key or written surname? band A (L52–56) → band B (L57–61) — EXPLORATORY', '',
         f'Run {time.strftime("%Y-%m-%dT%H:%M:%S")}; rules `rules_written_before_data.md` sha256 {rh[:16]}… (verified); script sha256 {sha(__file__)[:16]}…; '
         f'bootstrap {NB} author-team draws (seed {BSEED}), 95 % percentile CIs.' + (' **TINY TEST — random model, numbers meaningless.**' if tiny else ''), '',
         '## Overall readings', ''] + [f'- {k}: {v}' for k, v in overall.items()] + [f'- {w}' for w in rd['warns']] + ['', '## Per donor (Bp, primary subspace SN, then SN16)', '']
    for key in ('SN/Bp', 'SN16/Bp', 'SN/GL'):
        L += [f'### {key}', '', '| donor | R_full [CI] | share rm [CI] | share rnd [CI] | share on [CI] | rm+on | rm − rm(f0) | label |', '|---|---|---|---|---|---|---|---|']
        for k_, v in rd['per_donor'][key].items():
            if 'sh_rm' not in v: L.append(f'| {k_} | {f3(v["R_full"])} {fc(v["R_full_ci"])} | | | | | | {v["label"]} |'); continue
            L.append(f'| {k_} | {f3(v["R_full"])} {fc(v["R_full_ci"])} | {f3(v["sh_rm"])} {fc(v["sh_rm_ci"])} | {f3(v["sh_rnd"])} {fc(v["sh_rnd_ci"])} | '
                     f'{f3(v["sh_on"])} {fc(v["sh_on_ci"])} | {f3(v["additivity"])} | {f3(v["sh_rm_baseline_corrected"])} | {v["label"]} |')
        L.append('')
    L += ['## Recovery table R (relative to true − false_0)', '', '| set | copy | n | R band-B push | R final gold logit | R band-A direct | R late L62–63 |', '|---|---|---|---|---|---|---|']
    tab = pd.DataFrame(rows)
    for sname in SETS.values():
        for c in dict.fromkeys(tab[tab.set == sname].cond):
            n_ = int(tab[(tab.set == sname) & (tab.cond == c) & (tab.quantity == 'R_Bp')].n.iloc[0])
            L.append(f'| {sname} | {c} | {n_} | ' + ' | '.join(f'{f3(est((sname, c, q)))} {fc(ci((sname, c, q)))}' for q in ('Bp', 'GL', 'Ap', 'Lp')) + ' |')
    L += ['', 'Gaps (true − false_0): ' + '; '.join(f'{s_}: Bp {f3(v["Bp"][0])} {fc(v["Bp"][1])}, GL {f3(v["GL"][0])} {fc(v["GL"][1])}' for s_, v in rd['gaps'].items()), '',
          '## Subspace dimension and removed norm share (band-A write at PS; mean over recipients)', '',
          '| set | donor | subspace | dim mean [min–max] | ‖Pv‖²/‖v‖² per layer (mean / median) | summed write (mean / median) | share of summed write gold push (median) |', '|---|---|---|---|---|---|---|']
    for r in NS:
        if r['donor'] not in ('self', 'f0', 'fict', 'sa'): continue
        L.append(f'| {r["set"]} | {r["donor"]} | {r["subspace"]} | {r["dim_mean"]:.1f} [{r["dim_min"]}–{r["dim_max"]}] | {r["normshare_layers_mean"]:.4f} / {r["normshare_layers_median"]:.4f} | '
                 f'{r["normshare_sum_mean"]:.4f} / {r["normshare_sum_median"]:.4f} | {r["goldpush_share_sum_median"]:.3f} |')
    L += ['', '## Checks (WARN only)', '', f'- {json.dumps(checks, default=str)}',
          '- W1 full:self = true Bp; W2 installed vector rel. error ≤ 1e-2; W3 P0 unchanged; W4 donor PS token; W5 replication vs X2 raw (≥ 0.95) + anchors ±0.05; W6 rm_SN band-A gold push ≈ 0.', '',
          f'Figure `{fig.name}`; tables `keyvsname_recovery.csv`, `keyvsname_normshare.csv`; verdict `keyvsname_verdict.json`.', '',
          '## Caveats', '', '- Exploratory; one prompt format; teacher forcing; edit at PS only; MLP outputs only; "surname direction" = unembedding read-out directions of the '
          'surname tokens (+16 nearest) — band B could read surname information through other directions, so H-key here means "more than the unembedding-aligned '
          'surname component"; removal sets the component to 0 (not to the baseline value); DLA direct effect with fixed scale; primary sets only; ratios of means.']
    (out / 'report.md').write_text('\n'.join(L) + '\n'); log('ANALYSIS DONE', out)


# ------------------------------------------------------------------ tiny
def tiny(a):
    root = Path(a.root); real_cfg = cfg_path(); P['out'] = root / 'raw'; TINY['on'] = True; TINY['npap'] = a.npap
    P['cfg'] = real_cfg.parent                                     # design config from the real precheck (tokens only)
    C = None
    for run_ in ('b600', 'bsa'): _, C = do_work(run_, '0_1', a.max_minutes, tiny=True, C=C)
    nb = len(list((P['out'] / 'b600').glob('shard_*.npz'))); do_work('b600', '0', a.max_minutes, tiny=True, C=C)
    log('tiny skip-if-done files before/after', nb, len(list((P['out'] / 'b600').glob('shard_*.npz'))))
    for run_ in ('b600', 'bsa'):
        z = np.load(P['out'] / run_ / 'shard_000.npz'); M = z['mlp']; cps = list(z['copies']); i = cps.index('self'); s = z['rms'][:, 0, 1]
        log('tiny self==true max|Δ mlp DLA|', run_, float(np.abs(M[:, i] - M[:, 0]).max()))
        j = cps.index('rm_SN:self'); log('tiny rm_SN:self band-A gold DLA (should be ~0)', run_, float(np.abs(M[:, j, A_L, 1].sum(1)).max()),
                                         'vs full', float(np.abs(M[:, i, A_L, 1].sum(1)).max()))
        k = cps.index('on_SN:self'); h = cps.index('f0')
        log('tiny on_SN:self band-A gold DLA == full self (all gold push lives in SN)', run_, float(np.abs(M[:, k, A_L, 1] - M[:, i, A_L, 1]).max()))
        log('tiny dims', run_, z['dims'].tolist()[:3], 'normsh self SN', z['normsh'][:, 0, 0, :].round(4).tolist()[:2])
    class Y: pass
    y = Y(); y.root = str(P['out']); y.out = str(root / 'summary'); y.tiny = True
    analyze(y); log('TINY DONE')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--run', default='b600'); ap.add_argument('--shards', default='0')
    ap.add_argument('--max-minutes', type=float, default=50); ap.add_argument('--root'); ap.add_argument('--out')
    ap.add_argument('--npap', type=int, default=2); ap.add_argument('--tiny', action='store_true'); ap.add_argument('--chunk', type=int, default=28)
    a = ap.parse_args(); CHUNK['n'] = a.chunk
    if a.cmd == 'precheck': precheck(a)
    elif a.cmd == 'work':
        C = None
        for r_ in a.run.split('_'): _, C = do_work(r_, a.shards, a.max_minutes, C=C)
    elif a.cmd == 'analyze': analyze(a)
    elif a.cmd == 'tiny': tiny(a)
    else: raise SystemExit('unknown command')


if __name__ == '__main__':
    main()
