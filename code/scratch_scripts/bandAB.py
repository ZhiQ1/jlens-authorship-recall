"""[Stage 13 · bandAB] EXPLORATORY (user-approved 2026-12-03): do the late layers (band B = L57-61) transform what the mid band
(band A = L52-56) wrote, or cancel it? Causal edits of band-A MLP outputs on the true-title run, read out in band B.

Rules (written before any data, read-only, sha checked at every start): 381_stage13/summary_bandAB/rules_written_before_data.md
Read-only imports: a18b_common (Ctx, final_logits, work, Boot), genbattery.chain (chain prompt, P0/PS, golds), a40_writeout
(sample loader; a40 raw used for the parity check). New file 2026-12-03.

Commands:
  precheck                         CPU: chains, title alignment true vs false_0, positions (WARN only)
  tiny --root DIR [--npap N]       whole pipeline on a random 64-layer Qwen3-shaped model (CPU), incl. skip-if-done and analysis
  means --shards all               cross-paper mean of L52-56 MLP outputs at P0 / PS (clean true runs)  -> raw/bandAB/means/
  work --shards 0|all              interventions                                                       -> raw/bandAB/shard_KKK.npz
  analyze [--root DIR --out DIR]                                                                       -> summary_bandAB/
Only code crashes exit non-zero; every numeric check is a WARN.
"""
import argparse, hashlib, json, os, sys, time
from pathlib import Path
import numpy as np

H = Path.home() / 'jlens_work'
sys.path.insert(0, str(H / '13_stage13'))
import a18b_common as A

RULES = A.R13 / 'summary_bandAB/rules_written_before_data.md'
RULES_SHA = '23cc040c6a7c35749b863d1f88b1a69b5a77e7d2d67ce56d9b69f81b6b3b5126'
P = dict(out=A.R13 / 'raw/bandAB', sum=A.R13 / 'summary_bandAB')
NL = 64; A_L = [52, 53, 54, 55, 56]; B_L = [57, 58, 59, 60, 61]; LATE = [62, 63]; REC_L = list(range(50, 64)); POS = ['P0', 'PS']
K = 200; NB, BSEED = 2000, 45
COPIES = ['true', 'rpos@P0', 'rpos@PS', 'rall', 'mean@P0', 'mean@PS'] + [f'r{l}@{q}' for q in POS for l in A_L] + \
         ['flip@P0', 'flip@PS', 'fflip@P0', 'fflip@PS']
CONDS = ['false_0'] + COPIES
TINY = {'on': False, 'npap': None}


def log(*x): print(time.strftime('%Y-%m-%dT%H:%M:%S'), 'bandAB', *x, flush=True)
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
def a40():
    if 'a40' not in _M:
        import a40_writeout; _M['a40'] = a40_writeout
    return _M['a40']


def load_sample(): return a40().load_sample()
def papers_of(k):
    s = load_sample(); x = s[(s.shard == k) & (~s.parity)].paper_id.tolist()
    return x[:TINY['npap']] if TINY['npap'] else x
def n_shards():
    s = load_sample(); return int(s[~s.parity].shard.max()) + 1


# ------------------------------------------------------------------ alignment true -> false_0
def align(C, chT, chF, pid):
    """positions of the true prompt from the first title token onward and their false_0 partners.
    title span: relative index j = floor(i * nF / nT); post-title: aligned from the end (identical suffix)."""
    LT, LF = C.layout(pid, 'true'), C.layout(pid, 'false_0')
    t0, t1 = LT['tpos'][0], LT['tpos'][-1]; f0, f1 = LF['tpos'][0], LF['tpos'][-1]
    nT, nF = t1 - t0 + 1, f1 - f0 + 1
    lt, lf = len(chT['ids']), len(chF['ids'])
    pt = list(range(t0, lt)); pf = []
    for p in pt:
        if p <= t1: pf.append(f0 + ((p - t0) * nF) // nT)
        else: pf.append(lf - (lt - p))
    sT, sF = chT['ids'][t1 + 1:], chF['ids'][f1 + 1:]; ns = min(len(sT), len(sF))
    ok = dict(prefix_same=chT['ids'][:t0] == chF['ids'][:f0], suffix_same=sT == sF, suffix_tail_same=sT[len(sT) - ns:] == sF[len(sF) - ns:],
              q_map=all(pf[pt.index(chT['pos'][q])] == chF['pos'][q] for q in POS), contiguous=LT['tpos'] == list(range(t0, t1 + 1)))
    return pt, pf, ok


# ------------------------------------------------------------------ GPU pieces
def setup(C):
    if getattr(C, '_bab', False): return
    m = C.model
    C.WU = m._lm_head.weight; C.gam = m._final_norm.weight.float()
    C.eps = float(getattr(m._final_norm, 'variance_epsilon', getattr(m._final_norm, 'eps', 1e-6)))
    C.env['bandAB_rules_sha256'] = RULES_SHA; C._bab = True


def run(C, ch, Pq, gold, specs=None, batch=1, cache_pos=None):
    """one forward of `batch` copies of ch['ids'].
    specs: list (len batch) of dicts layer -> list of (kind, pos_true list, pos_false list, extra) applied to that copy's MLP output.
    Records at positions Pq (P0, PS): MLP / attention DLA on u (all 64 layers), embedding DLA, MLP output vectors L50-63,
    down_proj inputs L57-61, final-norm scale, final gold logit and rank. cache_pos: return full band-A MLP outputs (false_0 cache)."""
    torch = C.torch; m = C.model; specs = specs or [{}] * batch
    dev_u = C.WU.device; U = C.WU[gold.to(dev_u)].float() * C.gam.to(dev_u)[None]          # [2, d]
    Pt = torch.tensor(Pq, device=m.input_device)
    rec = dict(mlp={}, attn={}, vec={}, neu={}, cache={})
    hooks = []; pre = []
    for l in range(NL):
        lay = m.layers[l]
        def hm(mod, i_, o, l=l):
            t = o if torch.is_tensor(o) else o[0]
            for e, sp in enumerate(specs):
                for kind, pt, pf, ex in sp.get(l, ()):
                    if kind == 'rs': t[e, pt] = ex[pf].to(t.device, t.dtype)
                    elif kind == 'mean': t[e, pt] = ex.to(t.device, t.dtype)
                    elif kind == 'flip': t[e, pt] = (2 * ex[pf].to(t.device).float() - t[e, pt].float()).to(t.dtype)
                    elif kind == 'fflip': t[e, pt] = -t[e, pt]
            v = t[:, Pt.to(t.device)].float()                                                # [B, 2, d]
            rec['mlp'][l] = (v * U.to(v.device)[None]).sum(-1)
            if l in REC_L: rec['vec'][l] = v
            if cache_pos is not None and l in A_L: rec['cache'][l] = t[0].detach().clone()
            return o
        def ha(mod, i_, o, l=l):
            t = o if torch.is_tensor(o) else o[0]; v = t[:, Pt.to(t.device)].float(); rec['attn'][l] = (v * U.to(v.device)[None]).sum(-1)
        hooks += [(lay.mlp, hm), (lay.self_attn, ha)]
    def he(mod, i_, o): rec['emb'] = (o[:, Pt.to(o.device)].float() * U.to(o.device)[None]).sum(-1)
    hooks.append((m._embed_tokens, he))
    for l in B_L:
        dp = m.layers[l].mlp.down_proj
        def hn(mod, args, l=l):
            rec['neu'][l] = args[0][:, Pt.to(args[0].device)].float()                       # [B, 2, I]
        pre.append(dp.register_forward_pre_hook(hn))
    try:
        lg, acts = A.final_logits(C, ch['ids'], Pq, batch=batch, hooks=hooks, record_layers=[63])
    finally:
        for h in pre: h.remove()
    gv = lg.gather(-1, gold.to(lg.device)[None, :, None].expand(batch, -1, 1))[..., 0]       # [B, 2]
    rk = ((lg > gv[..., None]).sum(-1) + 1).float()
    h63 = acts[63][:, Pt.to(acts[63].device)].float(); rms = torch.rsqrt(h63.pow(2).mean(-1) + C.eps)
    lg = acts = None
    st = lambda d, L: torch.stack([d[l].to(dev_u) for l in L], 1)                             # [B, L, 2, ...]
    Wd = torch.stack([(U.to(m.layers[l].mlp.down_proj.weight.device) @ m.layers[l].mlp.down_proj.weight.float()).to(dev_u) for l in B_L])  # [5, 2, I]
    return dict(mlp=st(rec['mlp'], range(NL)), attn=st(rec['attn'], range(NL)), emb=rec['emb'].to(dev_u), vec=st(rec['vec'], REC_L),
                neu=st(rec['neu'], B_L), wd=Wd, rms=rms.to(dev_u), gold_logit=gv.to(dev_u), rank=rk.to(dev_u), cache=rec['cache'])


def load_means():
    fs = sorted((P['out'] / 'means').glob('shard_*.npz'))
    if not TINY['on'] and len(fs) < n_shards(): raise RuntimeError(f'means need all {n_shards()} shards, have {len(fs)}')
    S = None; n = 0
    for f in fs:
        z = np.load(f); S = z['sum'] if S is None else S + z['sum']; n += int(z['n'])
    return S / n, n, [f.name for f in fs]


def compute_means(C, k):
    setup(C); torch = C.torch; G = gb(); S = None; n = 0; keep = []
    for pid in papers_of(k):
        ch = G.chain(C, pid, 'true')
        if ch is None: continue
        gold = torch.tensor([ch['gold'][q] for q in POS], device=C.model.input_device)
        r = run(C, ch, [ch['pos'][q] for q in POS], gold)
        v = r['vec'][0, [REC_L.index(l) for l in A_L]].double().cpu().numpy()                  # [5, 2, d]
        S = v if S is None else S + v; n += 1; keep.append(pid)
    return dict(sum=S, n=np.array(n), paper_id=np.array(keep)), dict(check=dict(n_papers=n), shard=k, script_sha256=sha(__file__))


def compute(C, k):
    setup(C); torch = C.torch; G = gb(); m = C.model
    MU, nmu, mfiles = load_means(); MU = torch.tensor(MU, dtype=torch.float32)                 # [5, 2, d]
    pids = papers_of(k)
    ref = None
    if not C.tiny:
        f = A.R13 / f'raw/a40/shard_{k:03d}.npz'
        if f.exists():
            z = np.load(f); ref = {q: i for i, q in enumerate(z['paper_id'])}; refz = {x: z[x] for x in ('mlp', 'rms', 'gold_logit')}
    out = {x: [] for x in ('mlp', 'attn', 'emb', 'rms', 'gold_logit', 'rank', 'proj', 'comp', 'vB_norm', 'vA_norm', 'dA_norm', 'wact', 'wdla', 'wdla_all')}
    keep, okal = [], []
    chk = dict(parity_logit=[], parity_push=[], c2_rpos=[], c2_flip52=[], c2_flip_band=[], c3=[], c4=[])
    iA = [REC_L.index(l) for l in A_L]; iB = [REC_L.index(l) for l in B_L]; ci = {c: i for i, c in enumerate(COPIES)}
    for pid in pids:
        chT, chF = G.chain(C, pid, 'true'), G.chain(C, pid, 'false_0')
        if chT is None or chF is None: continue
        pt, pf, ok = align(C, chT, chF, pid); okal.append(ok)
        gold = torch.tensor([chT['gold'][q] for q in POS], device=m.input_device)
        F = run(C, chF, [chF['pos'][q] for q in POS], gold, cache_pos=True)
        Fc = F['cache']                                                                        # l -> [T_F, d]
        qT = {q: chT['pos'][q] for q in POS}; qF = {q: chF['pos'][q] for q in POS}
        specs = []
        for c in COPIES:
            sp = {}
            if c == 'rall':
                for l in A_L: sp[l] = [('rs', pt, pf, Fc[l])]
            elif c != 'true':
                kind, q = c.split('@'); qi = POS.index(q)
                if kind == 'rpos': sp = {l: [('rs', [qT[q]], [qF[q]], Fc[l])] for l in A_L}
                elif kind == 'mean': sp = {l: [('mean', [qT[q]], None, MU[j, qi][None])] for j, l in enumerate(A_L)}
                elif kind == 'flip': sp = {l: [('flip', [qT[q]], [qF[q]], Fc[l])] for l in A_L}
                elif kind == 'fflip': sp = {l: [('fflip', [qT[q]], None, None)] for l in A_L}
                else: l = int(kind[1:]); sp = {l: [('rs', [qT[q]], [qF[q]], Fc[l])]}
            specs.append(sp)
        T = run(C, chT, [qT[q] for q in POS], gold, specs=specs, batch=len(COPIES))
        # ---- merge: cond axis = [false_0] + COPIES
        cat = lambda key: torch.cat([F[key], T[key]], 0)
        mlp, att, emb, rms, gl, rk = cat('mlp'), cat('attn'), cat('emb'), cat('rms'), cat('gold_logit'), cat('rank')
        vec = cat('vec')                                                                       # [21, 14, 2, d]
        neu = cat('neu')                                                                       # [21, 5, 2, I]
        Fv = F['vec'][0]                                                                       # [14, 2, d]
        dA = (T['vec'][0, iA] - Fv[iA]).sum(0)                                                 # [2, d]
        dAn = dA.norm(dim=-1); dh = dA / (dAn[:, None] + 1e-12)
        proj = (vec * dh[None, None]).sum(-1)                                                  # [21, 14, 2]
        vB = (vec[:, iB] - Fv[iB][None]).sum(1); vA = (vec[:, iA] - Fv[iA][None]).sum(1)       # [21, 2, d]
        comp = (vB * dh[None]).sum(-1)
        wd = T['wd']                                                                           # [5, 2, I]
        ts = (T['neu'][0] - F['neu'][0]) * wd                                                  # [5, 2, I]
        kk = min(K, ts.shape[-1])
        idx = {'PS': ts[:, 1].topk(kk, dim=-1).indices}                                        # [5, kk]
        wact = torch.zeros(len(CONDS), 2, len(B_L), 2, device=wd.device); wdla = torch.zeros_like(wact)
        for si, sname in enumerate(('PS', 'q')):
            for qi in range(2):
                ix = idx['PS'] if sname == 'PS' else ts[:, qi].topk(kk, dim=-1).indices
                w = wd[:, qi].gather(-1, ix)                                                   # [5, kk]
                a = neu[:, :, qi].gather(-1, ix[None].expand(len(CONDS), -1, -1))              # [21, 5, kk]
                wact[:, si, :, qi] = (torch.sign(w)[None] * a).mean(-1); wdla[:, si, :, qi] = (a * w[None]).sum(-1)
        wdla_all = (neu * wd[None]).sum(-1)                                                    # [21, 5, 2] all neurons (= MLP DLA minus bias)
        rT = rms[1]                                                                            # clean true copy
        # ---- checks (WARN only)
        tol = lambda d, v: np.abs(d) <= 0.25 + 0.02 * np.abs(v)
        cpu = lambda x: x.double().cpu().numpy()
        M, R, GL = cpu(mlp), cpu(rms), cpu(gl); rTn = cpu(rT)
        for q in POS:
            qi = POS.index(q)
            e = 1 + ci[f'rpos@{q}']; chk['c2_rpos'] += list(np.abs((M[e, A_L, qi] - M[0, A_L, qi]) * rTn[qi]))
            e = 1 + ci[f'flip@{q}']
            chk['c2_flip52'].append(abs((M[e, 52, qi] - (2 * M[0, 52, qi] - M[1, 52, qi])) * rTn[qi]))
            chk['c2_flip_band'].append(abs((M[e, A_L, qi].sum() - (2 * M[0, A_L, qi].sum() - M[1, A_L, qi].sum())) * rTn[qi]))
        for c in COPIES:
            if c.endswith('@PS'):
                e = 1 + ci[c]; chk['c3'] += list(np.abs((M[e, :, 0] - M[1, :, 0]) * rTn[0])) + [abs(GL[e, 0] - GL[1, 0])]
        tot = (M.sum(1) + cpu(att).sum(1) + cpu(emb)) * R
        chk['c4'] += list((np.abs(tot - GL) / (0.5 + 0.02 * np.abs(GL))).ravel())
        if ref is not None and pid in ref:
            i = ref[pid]
            for e, rc in ((1, 0), (0, 1)):                                                     # ours (true copy, false_0) vs a40 (true idx0, false_0 idx1)
                chk['parity_logit'] += list(np.abs(GL[e] - refz['gold_logit'][i, rc]))
                pv = refz['mlp'][i, rc][REC_L] * refz['rms'][i, rc][None]
                chk['parity_push'] += list((tol(M[e, REC_L] * R[e][None] - pv, pv)).ravel())
        for x, v in (('mlp', mlp), ('attn', att), ('emb', emb), ('rms', rms), ('gold_logit', gl), ('rank', rk), ('proj', proj), ('comp', comp),
                     ('vB_norm', vB.norm(dim=-1)), ('vA_norm', vA.norm(dim=-1)), ('dA_norm', dAn), ('wact', wact), ('wdla', wdla), ('wdla_all', wdla_all)):
            out[x].append(v.float().cpu().numpy())
        keep.append(pid)
    d = {x: np.stack(v) for x, v in out.items()}
    d.update(paper_id=np.array(keep), conds=np.array(CONDS), positions=np.array(POS), rec_layers=np.array(REC_L))
    ck = dict(n_papers=len(keep), skipped=len(pids) - len(keep), means_n=nmu, means_files=len(mfiles), K=kk,
              align_prefix_same=float(np.mean([o['prefix_same'] for o in okal])), align_suffix_same=float(np.mean([o['suffix_same'] for o in okal])), align_suffix_tail_same=float(np.mean([o['suffix_tail_same'] for o in okal])),
              align_q_map=float(np.mean([o['q_map'] for o in okal])), title_contiguous=float(np.mean([o['contiguous'] for o in okal])))
    sh = lambda x, thr: float((np.asarray(x) <= thr).mean()) if len(x) else None
    ck.update(c2_rpos_share_le_0p25=sh(chk['c2_rpos'], 0.25), c2_rpos_max=float(max(chk['c2_rpos'])),
              c2_flip52_share_le_0p25=sh(chk['c2_flip52'], 0.25), c2_flip52_max=float(max(chk['c2_flip52'])),
              c2_flip_band_info_max=float(max(chk['c2_flip_band'])), c3_share_le_0p25=sh(chk['c3'], 0.25), c3_max=float(max(chk['c3'])),
              c4_share_within=sh(chk['c4'], 1.0))
    if chk['parity_logit']:
        ck.update(c1_rows=len(chk['parity_logit']), c1_logit_share_le_0p5=sh(chk['parity_logit'], 0.5), c1_logit_max=float(max(chk['parity_logit'])),
                  c1_push_share_within=float(np.mean(chk['parity_push'])))
        if ck['c1_logit_share_le_0p5'] < 0.95 or ck['c1_push_share_within'] < 0.95: log('WARN C1 parity vs a40', json.dumps(ck))
    elif not C.tiny: log('WARN C1: no a40 reference rows for shard', k)
    for key, thr in (('c2_rpos_share_le_0p25', 0.99), ('c2_flip52_share_le_0p25', 0.99), ('c3_share_le_0p25', 0.99), ('c4_share_within', 0.99)):
        if ck[key] is not None and ck[key] < thr: log(f'WARN {key}', ck[key], 'threshold', thr)
    for key in ('align_prefix_same', 'align_suffix_tail_same', 'align_q_map'):
        if ck[key] < 1: log(f'WARN {key}', ck[key])
    return d, dict(check=ck, script_sha256=sha(__file__), rules_sha256=RULES_SHA, shard=k, exploratory=True)


def out_path(k): return P['out'] / f'shard_{k:03d}.npz'
def means_path(k): return P['out'] / f'means/shard_{k:03d}.npz'


def units_of(s):
    if s == 'all': return list(range(n_shards()))
    return A.parse_shards(s.replace('_', ','), n_shards())


def do_means(a, tiny=False, C=None):
    check_rules(); t0 = time.monotonic()
    miss, C = A.work(units_of(a.shards), means_path, compute_means, max_minutes=a.max_minutes, C=C, tiny=tiny, tag='bandAB-means')
    log('TIMING means_s', round(time.monotonic() - t0, 1), 'missing', miss); return miss, C


def do_work(a, tiny=False, C=None):
    check_rules(); t0 = time.monotonic()
    miss, C = A.work(units_of(a.shards), out_path, compute, max_minutes=a.max_minutes, C=C, tiny=tiny, tag='bandAB')
    log('TIMING work_s', round(time.monotonic() - t0, 1), 'missing', miss); return miss, C


def means_then_work(a):
    class X: pass
    w = X(); w.shards = 'all'; w.max_minutes = a.max_minutes
    miss, C = do_means(w)
    if miss: raise SystemExit(f'means missing {miss}')
    do_work(a, C=C)


# ------------------------------------------------------------------ precheck (CPU)
def precheck(a=None):
    import pandas as pd
    check_rules(); s = load_sample(); m = s[~s.parity]; G = gb(); C = A.make_ctx(tiny=True); rows = []; bad = []
    for pid in m.paper_id:
        chT, chF = G.chain(C, pid, 'true'), G.chain(C, pid, 'false_0')
        if chT is None or chF is None: bad.append(pid); continue
        pt, pf, ok = align(C, chT, chF, pid)
        rows.append(dict(paper_id=pid, len_true=len(chT['ids']), len_false=len(chF['ids']), n_from_title=len(pt),
                         gold_same=chT['gold'] == chF['gold'], pf_in_range=min(pf) >= 0 and max(pf) < len(chF['ids']),
                         pf_monotone=all(b >= a_ for a_, b in zip(pf, pf[1:])), **ok))
    df = pd.DataFrame(rows)
    rep = dict(n=len(m), chain_none=len(bad), **{c: float(df[c].mean()) for c in ('gold_same', 'pf_in_range', 'pf_monotone', 'prefix_same', 'suffix_tail_same',
                                                                                  'suffix_same', 'q_map', 'contiguous')},
               len_true_max=int(df.len_true.max()), len_true_mean=float(df.len_true.mean()), n_from_title_mean=float(df.n_from_title.mean()),
               shards=n_shards(), copies=len(COPIES), rules_sha256=RULES_SHA)
    for k, v in rep.items(): log('precheck', k, v)
    for c in ('gold_same', 'pf_in_range', 'prefix_same', 'suffix_same', 'q_map'):
        if rep[c] < 1: log('WARN precheck', c, rep[c])
    P['out'].mkdir(parents=True, exist_ok=True); df.to_csv(P['out'] / 'precheck_units.csv', index=False)
    (P['out'] / 'precheck.json').write_text(json.dumps(rep, indent=1, default=str)); log('PRECHECK DONE')


# ------------------------------------------------------------------ analysis
def load_raw(root):
    fs = sorted(Path(root).glob('shard_*.npz')); parts = [dict(np.load(f)) for f in fs]
    keys = ('paper_id', 'mlp', 'attn', 'emb', 'rms', 'gold_logit', 'rank', 'proj', 'comp', 'vB_norm', 'vA_norm', 'dA_norm', 'wact', 'wdla', 'wdla_all')
    d = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    d['shards'] = [int(f.stem.split('_')[1]) for f in fs]; d['metas'] = [json.loads(str(p['meta'])) for p in parts]
    return d


def analyze(a):
    import pandas as pd
    root = Path(a.root) if a.root else P['out']; out = Path(a.out) if a.out else P['sum']; out.mkdir(parents=True, exist_ok=True)
    tiny = bool(getattr(a, 'tiny', False)); rh = check_rules()
    D = load_raw(root); pids = D['paper_id']; N = len(pids); c_ = CONDS.index
    s = load_sample(); grp = dict(zip(s[~s.parity].paper_id, s[~s.parity].group)); Gp = np.array([grp[p] for p in pids])
    T, Cn = Gp == 'target', Gp == 'control'
    B = A.Boot(nb=NB, seed=BSEED)
    mlp, att, rms, gl, rk = (D[x].astype(float) for x in ('mlp', 'attn', 'rms', 'gold_logit', 'rank'))
    rT = rms[:, c_('true')]                                                                    # [n, 2] fixed scale
    push = mlp * rT[:, None, None, :]                                                          # [n, cond, 64, 2]
    band = lambda L: push[:, :, L].sum(2)                                                      # [n, cond, 2]
    Ap, Bp, Lp = band(A_L), band(B_L), band(LATE)
    mm = -np.log10(rk)
    comp = D['comp'].astype(float); wact, wdla = D['wact'].astype(float), D['wdla'].astype(float) * rT[:, None, None, None, :]
    Wa = wact.mean(3); Wd = wdla.sum(3)                                                        # [n, cond, set, pos]
    rows = []
    def stat(q, cond, name, v, grpname='target', m=None):
        m = T if m is None else m; e, b = B.mean(pids[m], v[m]); lo, hi = A.Boot.ci(b)
        rows.append(dict(pos=q, cond=cond, quantity=name, group=grpname, estimate=e, lo=lo, hi=hi, n=int((m & np.isfinite(v)).sum()))); return e, b
    def tcs(q, cond, name, v):
        e, b, nb_ = B.tc(pids, v, min_n=20); lo, hi = A.Boot.ci(b)
        rows.append(dict(pos=q, cond=cond, quantity=name, group='target−control (bins)', estimate=e, lo=lo, hi=hi, n=N, bins=nb_)); return e, b
    BOOT = {}
    for qi, q in enumerate(POS):
        conds_q = ['false_0', 'true', 'rall'] + [c for c in COPIES if c.endswith('@' + q)]
        t1 = c_('true')
        for cond in conds_q:
            j = c_(cond)
            V = {'band-B push Bp − Bp(true)': Bp[:, j, qi] - Bp[:, t1, qi],
                 'band-B push rel. false_0 [Bp − Bp(false_0)]': Bp[:, j, qi] - Bp[:, c_('false_0'), qi],
                 'band-A push ΔAp (direct-only prediction)': Ap[:, j, qi] - Ap[:, t1, qi],
                 'late L62–63 push ΔLp': Lp[:, j, qi] - Lp[:, t1, qi],
                 'B-on-A component comp': comp[:, j, qi], 'Δcomp': comp[:, j, qi] - comp[:, t1, qi],
                 'writer act ΔW_act (set PS)': Wa[:, j, 0, qi] - Wa[:, t1, 0, qi], 'writer act ΔW_act (set q)': Wa[:, j, 1, qi] - Wa[:, t1, 1, qi],
                 'writer push ΔW_dla (set PS)': Wd[:, j, 0, qi] - Wd[:, t1, 0, qi],
                 'Δ final gold logit (total)': gl[:, j, qi] - gl[:, t1, qi], 'Δm = Δlog10(1/rank)': mm[:, j, qi] - mm[:, t1, qi],
                 'mediated = total − direct': (gl[:, j, qi] - gl[:, t1, qi]) - (Ap[:, j, qi] - Ap[:, t1, qi]),
                 '|v_B| title-specific B write norm': D['vB_norm'][:, j, qi].astype(float)}
            for l in B_L + LATE: V[f'ΔL{l} push'] = push[:, j, l, qi] - push[:, t1, l, qi]
            for name, v in V.items():
                e, b = stat(q, cond, name, v); BOOT[(q, cond, name)] = (e, b)
                if name in ('band-B push Bp − Bp(true)', 'Δ final gold logit (total)', 'Δcomp', 'writer act ΔW_act (set PS)'):
                    stat(q, cond, name, v, 'control', Cn); tcs(q, cond, name, v)
        for name, v in (('clean TS_B = Bp(true) − Bp(false_0)', Bp[:, t1, qi] - Bp[:, 0, qi]), ('clean TS_A', Ap[:, t1, qi] - Ap[:, 0, qi]),
                        ('clean comp(true) (B on A)', comp[:, t1, qi]), ('|d_A|', D['dA_norm'][:, qi].astype(float)),
                        ('clean cos(v_B, d_A)', comp[:, t1, qi] / (D['vB_norm'][:, t1, qi] + 1e-12))):
            e, b = stat(q, 'clean', name, v); BOOT[(q, 'clean', name)] = (e, b)
            stat(q, 'clean', name, v, 'control', Cn); tcs(q, 'clean', name, v)
        e, b = stat(q, 'flip−rpos', 'ΔB(flip) − ΔB(rpos)', Bp[:, c_(f'flip@{q}'), qi] - Bp[:, c_(f'rpos@{q}'), qi]); BOOT[(q, 'flip−rpos', 'B')] = (e, b)
        e, b = stat(q, 'flip−rpos', 'ΔW_act(flip) − ΔW_act(rpos) (set PS)', Wa[:, c_(f'flip@{q}'), 0, qi] - Wa[:, c_(f'rpos@{q}'), 0, qi])
    tab = pd.DataFrame(rows); tab.to_csv(out / 'bandAB_stats.csv', index=False)
    # ---- readings (rules R1-R4)
    ci = lambda key: A.Boot.ci(BOOT[key][1]); est = lambda key: BOOT[key][0]
    neg = lambda key: ci(key)[1] < 0; posv = lambda key: ci(key)[0] > 0
    readings = []
    for q in POS:
        tsB = abs(est((q, 'clean', 'clean TS_B = Bp(true) − Bp(false_0)'))); bound = 0.10 * tsB
        compneg = neg((q, 'clean', 'clean comp(true) (B on A)'))
        flipB_up = posv((q, f'flip@{q}', 'band-B push Bp − Bp(true)'))
        flip_further = neg((q, 'flip−rpos', 'B'))
        for rem in (f'rpos@{q}', 'rall'):
            kB = (q, rem, 'band-B push Bp − Bp(true)'); kW = (q, rem, 'writer act ΔW_act (set PS)'); kc = (q, rem, 'Δcomp')
            r1p, r1w = neg(kB), neg(kW); r1 = r1p and r1w and flip_further
            r2push = posv(kB); r2comp = compneg and posv(kc); r2 = (r2push or r2comp) and flipB_up
            lo, hi = ci(kB); r3 = lo > -bound and hi < bound
            tag = []
            if r1: tag.append('R1 transform (B depends on A; flip goes further)')
            elif r1p and r1w: tag.append('R1 partial: B push and writer activation depend on A, but flip does not go further (CI)')
            elif r1p: tag.append('R1 partial: B push depends on A, writer activation not CI-supported')
            if r2: tag.append('R2 cancel')
            elif r2comp and not r2push: tag.append("R2 partial: B's anti-A component depends on A (partial cancellation of A's direction), not a cancellation of gold push")
            elif r2push: tag.append('R2 partial: removal raises B push but flip does not raise B')
            if r3: tag.append(f'R3 independent (ΔB CI inside ±{bound:.3f})')
            if not tag: tag.append('R4 inconclusive')
            readings.append(dict(pos=q, removal=rem, dB=est(kB), dB_ci=ci(kB), dWact=est(kW), dWact_ci=ci(kW), dcomp=est(kc), dcomp_ci=ci(kc),
                                 flip_dB=est((q, f'flip@{q}', 'band-B push Bp − Bp(true)')), flip_dB_ci=ci((q, f'flip@{q}', 'band-B push Bp − Bp(true)')),
                                 flip_minus_rpos=est((q, 'flip−rpos', 'B')), flip_minus_rpos_ci=ci((q, 'flip−rpos', 'B')),
                                 clean_TS_B=est((q, 'clean', 'clean TS_B = Bp(true) − Bp(false_0)')), bound=bound, clean_comp=est((q, 'clean', 'clean comp(true) (B on A)')),
                                 clean_comp_ci=ci((q, 'clean', 'clean comp(true) (B on A)')), reading='; '.join(tag)))
            kt, kd, km = (q, rem, 'Δ final gold logit (total)'), (q, rem, 'band-A push ΔAp (direct-only prediction)'), (q, rem, 'mediated = total − direct')
            ml, mh = ci(km)
            tv = ('band A acts mostly through later layers' if (abs(est(km)) > abs(est(kd)) and (ml > 0 or mh < 0))
                  else "band A's effect on the output ≈ its direct write" if ml <= 0 <= mh else 'mediated part CI-supported but smaller than direct')
            readings[-1].update(total=est(kt), total_ci=ci(kt), direct=est(kd), direct_ci=ci(kd), mediated=est(km), mediated_ci=ci(km), total_vs_direct=tv)
    pd.DataFrame(readings).to_csv(out / 'bandAB_readings.csv', index=False)
    # ---- checks
    mc = [x.get('check', {}) for x in D['metas']]
    agg = lambda k, f=min: (f([c[k] for c in mc if c.get(k) is not None]) if any(c.get(k) is not None for c in mc) else None)
    checks = {k: agg(k) for k in ('c1_logit_share_le_0p5', 'c1_push_share_within', 'c2_rpos_share_le_0p25', 'c2_flip52_share_le_0p25', 'c3_share_le_0p25',
                                  'c4_share_within', 'align_prefix_same', 'align_suffix_same', 'align_suffix_tail_same', 'align_q_map')}
    checks.update(c1_logit_max=agg('c1_logit_max', max), c2_rpos_max=agg('c2_rpos_max', max), c3_max=agg('c3_max', max),
                  c2_flip_band_info_max=agg('c2_flip_band_info_max', max), skipped=sum(c.get('skipped', 0) for c in mc), means_n=agg('means_n'))
    # ---- figure
    fig = out / 'bandAB_bandB_push.png'
    try:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        f, axs = plt.subplots(1, 2, figsize=(14, 5.5), sharey=False)
        for qi, q in enumerate(POS):
            ax = axs[qi]; cl = ['false_0', 'true', f'rpos@{q}', 'rall', f'mean@{q}'] + [f'r{l}@{q}' for l in A_L] + [f'flip@{q}', f'fflip@{q}']
            es, los, his = [], [], []
            for c in cl:
                e, b = BOOT[(q, c, 'band-B push rel. false_0 [Bp − Bp(false_0)]')]; lo, hi = A.Boot.ci(b); es.append(e); los.append(e - lo); his.append(hi - e)
            col = ['#8a8f98', '#2b6cb0'] + ['#c05621'] * 2 + ['#805ad5'] + ['#d69e2e'] * 5 + ['#c53030', '#9b2c2c']
            x = np.arange(len(cl)); ax.bar(x, es, color=col, yerr=[los, his], capsize=3)
            for xi, e in zip(x, es): ax.text(xi, e, f'{e:+.2f}', ha='center', va='bottom' if e >= 0 else 'top', fontsize=8)
            ax.axhline(es[1], color='#2b6cb0', ls='--', lw=1); ax.text(len(cl) - 0.5, es[1], 'clean true (title-specific B push)', color='#2b6cb0', ha='right', va='bottom', fontsize=8)
            ax.axhline(0, color='k', lw=0.8)
            ax.set_xticks(x); ax.set_xticklabels(cl, rotation=45, ha='right', fontsize=8)
            ax.set_title(f'{q}: band-B (L57–61) MLP gold push, relative to false_0 run (target, n={int(T.sum())})', fontsize=9)
            ax.set_ylabel('Σ L57–61 push − false_0 (logit units, true-run scale)')
        f.tight_layout(); f.savefig(fig, dpi=130); plt.close(f)
    except Exception as ex: log('WARN figure failed', repr(ex))
    # ---- report
    f3 = lambda x: 'nan' if x is None or not np.isfinite(x) else f'{x:+.3f}'
    fc = lambda c: f'[{f3(c[0])}, {f3(c[1])}]'
    L = ['# Band A → band B: transform or cancel? — EXPLORATORY', '',
         f'Run {time.strftime("%Y-%m-%dT%H:%M:%S")}; rules `rules_written_before_data.md` sha256 {rh[:16]}… (verified before computing); script sha256 {sha(__file__)[:16]}…; '
         f'shards {len(D["shards"])}, papers {N} ({int(T.sum())} target / {int(Cn.sum())} control); author-team bootstrap {NB} (seed {BSEED}); 95% percentile CIs, no multiplicity correction. '
         'Band A = L52–56, band B = L57–61 (MLP outputs only). Push = MLP output · γ⊙W_U[gold] × clean-true final-norm scale at q (fixed scale). '
         'A-mean uses the cross-paper mean of each band-A layer\'s MLP output at that position type over the clean true runs of the 600 analysis papers (incl. the paper itself). '
         'A-resample-all: title span mapped by relative index, post-title aligned from the end.' + (' **TINY TEST — random model, numbers meaningless.**' if tiny else ''), '',
         '## Readings (rules R1–R4, target group)', '', '| pos | removal | ΔB [CI] | ΔW_act set PS [CI] | Δcomp [CI] | flip ΔB [CI] | flip − rpos ΔB [CI] | clean TS_B (±10% bound) | reading |', '|---|---|---|---|---|---|---|---|---|']
    for r in readings:
        L.append(f'| {r["pos"]} | {r["removal"]} | {f3(r["dB"])} {fc(r["dB_ci"])} | {f3(r["dWact"])} {fc(r["dWact_ci"])} | {f3(r["dcomp"])} {fc(r["dcomp_ci"])} | '
                 f'{f3(r["flip_dB"])} {fc(r["flip_dB_ci"])} | {f3(r["flip_minus_rpos"])} {fc(r["flip_minus_rpos_ci"])} | {f3(r["clean_TS_B"])} (±{r["bound"]:.3f}) | {r["reading"]} |')
    L += ['', '## Total vs direct (target): Δ final gold logit vs band A\'s own direct change', '', '| pos | removal | total [CI] | direct-only ΔAp [CI] | mediated [CI] | reading |', '|---|---|---|---|---|---|']
    for r in readings:
        L.append(f'| {r["pos"]} | {r["removal"]} | {f3(r["total"])} {fc(r["total_ci"])} | {f3(r["direct"])} {fc(r["direct_ci"])} | {f3(r["mediated"])} {fc(r["mediated_ci"])} | {r["total_vs_direct"]} |')
    L += ['', '## Per condition (target; Δ vs clean true copy; 95% CI)', '']
    show = ['band-B push Bp − Bp(true)', 'band-A push ΔAp (direct-only prediction)', 'late L62–63 push ΔLp', 'Δcomp', 'writer act ΔW_act (set PS)', 'writer push ΔW_dla (set PS)',
            'Δ final gold logit (total)', 'Δm = Δlog10(1/rank)']
    for q in POS:
        L += [f'### {q}', '', '| cond | ' + ' | '.join(show) + ' |', '|---' * (len(show) + 1) + '|']
        for cond in ['false_0', 'rall'] + [c for c in COPIES if c.endswith('@' + q)]:
            cells = []
            for nm in show:
                e, b = BOOT[(q, cond, nm)]; cells.append(f'{f3(e)} {fc(A.Boot.ci(b))}')
            L.append(f'| {cond} | ' + ' | '.join(cells) + ' |')
        L += ['', 'Clean: ' + '; '.join(f'{nm} {f3(BOOT[(q, "clean", nm)][0])} {fc(A.Boot.ci(BOOT[(q, "clean", nm)][1]))}' for nm in
                                     ('clean TS_B = Bp(true) − Bp(false_0)', 'clean TS_A', 'clean comp(true) (B on A)', '|d_A|', 'clean cos(v_B, d_A)')), '']
        L += ['Per band-B / late layer, Δ push (target): ' + '; '.join(
            f'{cond}: ' + ', '.join(f'L{l} {f3(BOOT[(q, cond, f"ΔL{l} push")][0])}' for l in B_L + LATE) for cond in ['false_0', f'rpos@{q}', 'rall', f'flip@{q}']), '']
    L += ['## Target − control (within citation bins) and control: see `bandAB_stats.csv` (group column). Key rows:', '']
    for r in tab[(tab.group != 'target') & tab.quantity.isin(['band-B push Bp − Bp(true)', 'Δ final gold logit (total)']) & tab.cond.isin(['rpos@P0', 'rpos@PS', 'rall', 'flip@P0', 'flip@PS'])].itertuples():
        L.append(f'- {r.pos} {r.cond} {r.quantity} [{r.group}]: {f3(r.estimate)} [{f3(r.lo)}, {f3(r.hi)}]')
    L += ['', '## Checks (WARN only; numbers kept)', '', f'- {json.dumps(checks, default=str)}',
          '- thresholds: C1 |Δ gold logit| ≤ 0.5 and |Δ push_l| ≤ 0.25 + 0.02|v| on ≥ 0.95 (vs raw/a40, batch-1); C2 rpos band-A push at q = false_0 value (≤ 0.25 on ≥ 0.99), flip exact for L52 '
          '(later band-A layers react to upstream edits; band-level difference is info only); C3 PS-only edits leave P0 unchanged (≤ 0.25 on ≥ 0.99); C4 DLA sum ≈ gold logit (≤ 0.5 + 0.02|logit| on ≥ 0.99).',
          '', f'Figure: `{fig.name}` (band-B push relative to the false_0 run per condition; PS and P0; dashed = clean true).', '',
          '## Caveats', '', '- Exploratory, not preregistered as a locked test; one prompt format, teacher forcing; MLP outputs only (attention in bands A/B not edited); '
          'DLA counts direct effects on the gold logit only; fixed scale = clean-true final norm (own-scale final logit reported as the real output); '
          'resampling uses one false title (false_0); title-span alignment for A-resample-all is approximate; writer neurons are selected on the same clean runs they are measured on (selection bias favours a clean-run TS signal, not the intervention contrasts).']
    (out / 'report.md').write_text('\n'.join(L) + '\n'); log('ANALYSIS DONE', out)


# ------------------------------------------------------------------ tiny
def tiny(a):
    root = Path(a.root); P['out'] = root / 'raw'; P['sum'] = root / 'summary'; TINY['on'] = True; TINY['npap'] = a.npap
    class X: pass
    w = X(); w.shards = '0'; w.max_minutes = a.max_minutes
    _, C = do_means(w, tiny=True)
    w.shards = '0,1'; do_work(w, tiny=True, C=C)
    n_before = len(list(P['out'].glob('shard_*.npz'))); w.shards = '0'; do_work(w, tiny=True, C=C)
    log('tiny skip-if-done: files before/after', n_before, len(list(P['out'].glob('shard_*.npz'))))
    y = X(); y.root = str(P['out']); y.out = str(P['sum']); y.tiny = True
    analyze(y); log('TINY DONE')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--shards', default='0')
    ap.add_argument('--max-minutes', type=float, default=50); ap.add_argument('--root'); ap.add_argument('--out')
    ap.add_argument('--npap', type=int, default=3); ap.add_argument('--tiny', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'precheck': precheck(a)
    elif a.cmd == 'means': do_means(a)
    elif a.cmd == 'work': do_work(a)
    elif a.cmd == 'means_work': means_then_work(a)
    elif a.cmd == 'analyze': analyze(a)
    elif a.cmd == 'tiny': tiny(a)
    else: raise SystemExit('unknown command')


if __name__ == '__main__':
    main()
