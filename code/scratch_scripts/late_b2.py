"""Late layers L50-L63, batch 2 (EXPLORATORY; user-approved 2026-12-03; new file). 3b path patching band A (L52-56 attn/mlp
title-specific write) -> receiver MLP inputs L56-61 only; 3c clustering of L56-63 MLP neurons; Q4 transplant of true-run late
block outputs into the false_0 run.

Reading rules written before data: 381_stage13/summary_latelayers/rules_batch2_written_before_data.md (sha256 checked at start).
Read-only imports: a18b_common, a40_writeout (sample, chain via genbattery), late_b1 (setup: token / competitor sets, metrics).

Commands:
  work --shards 99|0-11|all    GPU: per shard npz (skip if done)          -> raw/latelayers_b2/shard_KKK.npz
  analyze [--root --out]       CPU: 3b / 3c / Q4 tables, figures, report  -> summary_latelayers/batch2_report.md
  tiny --root DIR              random 64-layer model, whole pipeline (CPU)
Only code crashes exit non-zero; all numeric checks are WARN.
"""
import argparse, hashlib, json, os, sys, time
from pathlib import Path
import numpy as np

H = Path.home() / 'jlens_work'; sys.path.insert(0, str(H / '13_stage13'))
import a18b_common as A
import a40_writeout as A40
import late_b1 as L1

RULES = A.R13 / 'summary_latelayers/rules_batch2_written_before_data.md'
RULES_SHA = 'fcbc03b879da54f02a7df04e256e1770cf9b6695693a889cde04c41b291d40f6'
P = dict(out=A.R13 / 'raw/latelayers_b2', sum=A.R13 / 'summary_latelayers')
LAY = list(range(50, 64)); NBLK = 28; POS = ['P0', 'PS']; NB, BSEED = 2000, 47; PARITY = 99
A_L = [52, 53, 54, 55, 56]; B_L = [57, 58, 59, 60, 61]; RCV = [56, 57, 58, 59, 60, 61]; NEU = list(range(56, 64))
GRP = {'I (L56-58, L60)': [56, 57, 58, 60], 'II (L59, L61-63)': [59, 61, 62, 63]}
MET = L1.MET; GI, MI = MET.index('gold_logit'), MET.index('m')
def bidx(l, c): return (l - 50) * 2 + c
SENDERS = {'A_all': [(l, c) for l in A_L for c in (0, 1)], 'A_attn': [(l, 0) for l in A_L], 'A_mlp': [(l, 1) for l in A_L],
           **{f'L{l}': [(l, 0), (l, 1)] for l in A_L}, 'none': []}
SEND_PS = ['A_all', 'A_attn', 'A_mlp', 'L52', 'L53', 'L54', 'L55', 'L56']; SEND_P0 = ['A_all', 'A_attn', 'A_mlp']
RECV = ['R56', 'R57', 'R58', 'R59', 'R60', 'R61', 'J']
def rl_of(r): return RCV if r == 'J' else [int(r[1:])]
ARMS = {'A': [(l, c) for l in A_L for c in (0, 1)], 'B': [(l, c) for l in B_L for c in (0, 1)],
        'A+B': [(l, c) for l in A_L + B_L for c in (0, 1)], 'all': [(l, c) for l in LAY for c in (0, 1)],
        'A_mlp': [(l, 1) for l in A_L], 'B_mlp': [(l, 1) for l in B_L]}
QROWS = [('clean', None, 1)] + [(k, k, 1) for k in ['A', 'B', 'A+B', 'all', 'A_mlp', 'B_mlp']] + [('all@P0', 'all', 0)]
DIRS3 = ['gold', 'comp', 'prior', 'type']
TINY = {'on': False, 'npap': None}


def layout(q):
    rows = [('clean', '', '')]
    if q == 'PS': rows.append(('null', 'none', 'R57'))
    for S in (SEND_PS if q == 'PS' else SEND_P0):
        for r in RECV: rows.append(('path', S, r))
    for r in RECV: rows.append(('rte', '', r))
    rows.append(('send_all', 'A_all', ''))
    return rows
LAYOUT = {q: layout(q) for q in POS}
def row_index(q, kind, S='', r=''):
    return LAYOUT[q].index((kind, S, r))


def log(*x): print(time.strftime('%Y-%m-%dT%H:%M:%S'), 'late_b2', *x, flush=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check_rules():
    h = sha(RULES)
    if h != RULES_SHA: raise SystemExit(f'RULES CHANGED {h}')
    return h


def mask_for(S, rl):
    m = np.zeros(NBLK, np.float32)
    for l, c in SENDERS[S]:
        if l < rl or (l == rl and c == 0): m[bidx(l, c)] = 1
    return m


# ------------------------------------------------------------------ GPU
def run(C, ids, Pv, B, qi, out_spec, in_spec, recF, Ud, rec_acts):
    """batched forward. out_spec {(li,ci): (rows, poss, vals[k,d])}; in_spec {rl: (rows, mask[k,28])} (receiver MLP input path
    patch at q = Pv[qi]); returns lg [B,2,V], h63 [B,2,d], R0 [14,2,2,d] (row 0 block outputs at both positions), DL [B,28,ndir]
    (unscaled block DLA at q on Ud, after patching; None if Ud is None), ACT [8,2,I] fp16 row 0 (if rec_acts)."""
    torch = C.torch; m = C.model; Pt = torch.tensor(Pv); q = Pv[qi]; R0 = {}; DL = {}; ACT = {}; hooks = []; pre = []
    for li, l in enumerate(LAY):
        lay = m.layers[l]
        for ci, mod in enumerate((lay.self_attn, lay.mlp)):
            def h(mod_, i_, o, li=li, ci=ci):
                t = o if torch.is_tensor(o) else o[0]
                R0[(li, ci)] = t[0, Pt.to(t.device)].float().clone()
                sp = out_spec.get((li, ci))
                if sp is not None:
                    rows, poss, vals = sp; t[rows.to(t.device), poss.to(t.device)] = vals.to(t.device, t.dtype)
                if Ud is not None: DL[(li, ci)] = (t[:, q].float() @ Ud.to(t.device).T)
            hooks.append((mod, h))
        if l in in_spec:
            def hn(mod_, i_, o, l=l):
                rows, mk = in_spec[l]; x = i_[0]; dv = x.device
                need = [j for j in range(NBLK) if bool(mk[:, j].any())]
                Dm = torch.zeros(NBLK, x.shape[-1], device=dv, dtype=torch.float32)
                for j in need: Dm[j] = R0[(j // 2, j % 2)][qi].to(dv) - recF[j // 2, j % 2, qi].to(dv)
                xp = x[rows.to(dv), q].float() - mk.to(dv) @ Dm
                var = xp.pow(2).mean(-1, keepdim=True)
                eps = getattr(mod_, 'variance_epsilon', getattr(mod_, 'eps', 1e-6))
                o[rows.to(dv), q] = mod_.weight * (xp * torch.rsqrt(var + eps)).to(x.dtype)
                return o
            hooks.append((lay.post_attention_layernorm, hn))
    if rec_acts:
        for l in NEU:
            def hp(mod_, args, l=l):
                ACT[l] = args[0][0, Pt.to(args[0].device)].half().cpu()
            pre.append(m.layers[l].mlp.down_proj.register_forward_pre_hook(hp))
    try:
        lg, acts = A.final_logits(C, ids, Pv, batch=B, hooks=hooks, record_layers=[63])
    finally:
        for x in pre: x.remove()
    dv = C.WU.device
    h63 = acts[63][:, Pt.to(acts[63].device)].float().to(dv); acts = None
    R = torch.stack([torch.stack([R0[(li, ci)] for ci in range(2)]) for li in range(len(LAY))]).to(dv)
    D = torch.stack([DL[(j // 2, j % 2)].to(dv) for j in range(NBLK)], 1) if Ud is not None else None
    Ac = torch.stack([ACT[l] for l in NEU]) if rec_acts else None
    return lg.to(dv), h63, R, D, Ac


def build_out_spec(entries, d):
    """entries: list of (row, li, ci, pos, val[d]) -> spec."""
    torch = __import__('torch'); g = {}
    for row, li, ci, pos, val in entries: g.setdefault((li, ci), []).append((row, pos, val))
    return {k: (torch.tensor([x[0] for x in v]), torch.tensor([x[1] for x in v]), torch.stack([x[2] for x in v])) for k, v in g.items()}


def one(C, pid, G):
    torch = C.torch; dv = C.WU.device
    chs = {c: G.chain(C, pid, c) for c in ('true', 'false_0', 'delete')}
    if any(v is None for v in chs.values()): return None
    ch = chs['true']; Pv = [ch['pos'][q] for q in POS]; gold = [ch['gold'][q] for q in POS]
    Pf = [chs['false_0']['pos'][q] for q in POS]; Pd = [chs['delete']['pos'][q] for q in POS]
    comps = [C.TYPE[0][C.TYPE[0] != gold[0]], torch.tensor(C.PSCOMP.get(pid, []), device=dv, dtype=torch.long)]
    # 1 delete, 2 false_0 (single rows)
    lgD, hD, _, _, actD = run(C, chs['delete']['ids'], Pd, 1, 0, {}, {}, None, None, True)
    lgF, hF, recF, _, actF = run(C, chs['false_0']['ids'], Pf, 1, 0, {}, {}, None, None, True)
    prior, Ud, U4 = [], [], []
    for qi in range(2):
        xd = lgD[0, qi].clone(); xd[gold[qi]] = -float('inf'); pr = xd.topk(20).indices; prior.append(pr)
        ug = C.WUf[gold[qi]] * C.gam
        uc = (C.WUf[comps[qi]].mean(0) * C.gam) if len(comps[qi]) else torch.full_like(ug, float('nan'))
        up = C.WUf[pr].mean(0) * C.gam; ut = C.WUf[C.TYPE[qi]].mean(0) * C.gam
        Ud.append(torch.stack([ug, ug - uc])); U4.append(torch.stack([ug, uc, up, ut]))
    out = {}
    # 3/4 true batches
    for qi, q in enumerate(POS):
        L = LAYOUT[q]; ent = []; ins = {}
        for k, (kind, S, r) in enumerate(L):
            if kind in ('path', 'null'):
                for rl in rl_of(r): ins.setdefault(rl, []).append((k, mask_for(S, rl)))
            elif kind == 'rte':
                for rl in rl_of(r): ent.append((k, rl - 50, 1, Pv[qi], recF[rl - 50, 1, qi]))
            elif kind == 'send_all':
                for l, c in SENDERS[S]: ent.append((k, l - 50, c, Pv[qi], recF[l - 50, c, qi]))
        ins = {rl: (torch.tensor([x[0] for x in v]), torch.tensor(np.stack([x[1] for x in v]))) for rl, v in ins.items()}
        lg, h, R0, DL, Ac = run(C, ch['ids'], Pv, len(L), qi, build_out_spec(ent, None), ins, recF, Ud[qi], qi == 1)
        rms = L1.rms_of(C, h); s0 = rms[0, qi]
        if qi == 1: lgT0 = lg[0]; R0S = R0; actT = Ac; rmsT = rms[0]
        mm = np.zeros((len(L), 2, len(MET)), np.float32)
        for qj in range(2):
            x = lg[0, qj].clone(); x[gold[qj]] = -float('inf'); tw = int(x.argmax())
            mm[:, qj] = L1.metrics(C, lg[:, qj], gold[qj], qj, comps[qj], tw, prior[qj], rms[:, qj])
        out[f'm{q}'] = mm
        out[f'dl{q}'] = (DL * s0).cpu().numpy().astype(np.float32)
        out[f'ts{q}'] = (((R0[:, :, qi] - recF[:, :, qi]).reshape(NBLK, -1) @ Ud[qi].T) * s0).cpu().numpy().astype(np.float32)
        out[f'tsF{q}'] = ((recF[:, :, qi].reshape(NBLK, -1) @ Ud[qi].T) * s0).cpu().numpy().astype(np.float32)
    # 5 transplant batch on the false_0 prompt
    ent = []
    for k, (nm, arm, qi) in enumerate(QROWS):
        if arm is None: continue
        for l, c in ARMS[arm]: ent.append((k, l - 50, c, Pf[qi], R0S[l - 50, c, qi]))
    lg, h, _, _, _ = run(C, chs['false_0']['ids'], Pf, len(QROWS), 1, build_out_spec(ent, None), {}, None, None, False)
    rms = L1.rms_of(C, h); mq = np.zeros((len(QROWS), 2, len(MET)), np.float32)
    for qj in range(2):
        x = lgT0[qj].clone(); x[gold[qj]] = -float('inf'); tw = int(x.argmax())
        mq[:, qj] = L1.metrics(C, lg[:, qj], gold[qj], qj, comps[qj], tw, prior[qj], rms[:, qj])
        if qj == 0: mf = np.zeros((2, len(MET)), np.float32); md = np.zeros((2, len(MET)), np.float32)
        mf[qj] = L1.metrics(C, lgF[:, qj], gold[qj], qj, comps[qj], tw, prior[qj], L1.rms_of(C, hF[:, qj]))[0]
        md[qj] = L1.metrics(C, lgD[:, qj], gold[qj], qj, comps[qj], tw, prior[qj], L1.rms_of(C, hD[:, qj]))[0]
    out.update(mQ=mq, mF=mf, mD=md)
    # 3c neuron data
    wu = []
    for l in NEU:
        W = C.model.layers[l].mlp.down_proj.weight
        wu.append((torch.stack(U4).reshape(8, -1).to(W.device, W.dtype) @ W).float().reshape(2, 4, -1).cpu())
    wu = torch.stack(wu, 2)                                                         # [2, 4, 8, I]
    out['acts'] = torch.stack([actT, actF, actD]).numpy()                           # [3, 8, 2, I] fp16
    out['wu'] = wu.half().numpy()
    out['rms3'] = np.stack([rmsT.cpu().numpy(), L1.rms_of(C, hF[0]).cpu().numpy(), L1.rms_of(C, hD[0]).cpu().numpy()]).astype(np.float32)
    out['ncomp'] = np.array([len(c) for c in comps])
    # C6 in-run: neuron DLA sum vs layer MLP DLA (true row, PS)
    s = rmsT[1].cpu().float()
    nd = (actT[:, 1].float() * wu[1, 0].float()).sum(-1) * s                         # [8]
    out['c6'] = np.stack([nd.numpy(), out['dlPS'][0, [bidx(l, 1) for l in NEU], 0]]).astype(np.float32)
    return out


def papers_of(k):
    s = A40.load_sample(); x = s[s.shard == k].paper_id.tolist()
    return x[:TINY['npap']] if TINY['npap'] else x


def compute(C, k):
    L1.setup(C); G = A40.gb(); keep = []; res = []; skipped = 0
    for pid in papers_of(k):
        r = one(C, pid, G)
        if r is None: skipped += 1; continue
        keep.append(pid); res.append(r)
    d = {x: np.stack([r[x] for r in res]) for x in res[0]}
    d.update(paper_id=np.array(keep))
    ck = dict(n_papers=len(keep), skipped=skipped)
    mS = d['mPS']; z = np.abs(mS[:, row_index('PS', 'null', 'none', 'R57'), 1, GI] - mS[:, 0, 1, GI]); ck['C2_null_maxabs'] = float(z.max())
    ck['C4_P0_unchanged_share'] = float((np.abs(mS[:, :, 0, GI] - mS[:, :1, 0, GI]) <= 0.25).mean())
    c6 = d['c6']; ck['C6_share'] = float((np.abs(c6[:, 0] - c6[:, 1]) <= 0.1 + 0.02 * np.abs(c6[:, 1])).mean()); ck['C6_maxabs'] = float(np.abs(c6[:, 0] - c6[:, 1]).max())
    ck['C5_q4clean_vs_f0_maxabs'] = float(np.abs(d['mQ'][:, 0, :, GI] - d['mF'][:, :, GI]).max())
    for kk, v in ck.items(): pass
    if ck['C2_null_maxabs'] > 0.25 or ck['C4_P0_unchanged_share'] < 0.99 or ck['C6_share'] < 0.95: log('WARN in-run check', ck)
    return d, dict(check=ck, script_b2_sha256=sha(__file__), rules_b2_sha256=RULES_SHA, shard=k,
                   layout={q: ['|'.join(r) for r in LAYOUT[q]] for q in POS}, qrows=[r[0] for r in QROWS])


def out_path(k): return P['out'] / f'shard_{k:03d}.npz'


def work(a, tiny=False):
    check_rules(); units = []
    for x in a.shards.replace('_', ',').split(','):
        x = x.strip()
        if x == str(PARITY): units.append(PARITY)
        elif x: units += A.parse_shards(None if x == 'all' else x, A40.n_shards())
    t0 = time.monotonic()
    miss, C = A.work(units, out_path, compute, max_minutes=a.max_minutes, tiny=tiny, tag='late_b2')
    log('TIMING total_s', round(time.monotonic() - t0, 1), 'units', units, 'missing', miss)
    return miss


# ------------------------------------------------------------------ analysis (CPU)
def load_raw(root, parity=False):
    fs = sorted(Path(root).glob('shard_*.npz'))
    fs = [f for f in fs if f.name.endswith(f'_{PARITY:03d}.npz') == parity]
    parts = [dict(np.load(f)) for f in fs]
    keys = [k for k in parts[0] if k != 'meta']
    d = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    d['metas'] = [json.loads(str(p['meta'])) for p in parts]; d['shards'] = [int(f.stem.split('_')[1]) for f in fs]
    return d


def checks(d):
    ck = {}
    R = L1.a40_ref(d['paper_id']); ok = [i for i, r in enumerate(R) if r is not None]; ck['n_a40'] = len(ok)
    if ok:
        for nm, gl, mm, ci in (('true', d['mPS'][:, 0, :, GI], d['mPS'][:, 0, :, MI], 0), ('false_0', d['mF'][:, :, GI], d['mF'][:, :, MI], 1)):
            a = np.array([np.abs(gl[i] - R[i]['g'][ci]) for i in ok]); rk = np.rint(10 ** (-mm))
            e = np.array([rk[i] == R[i]['r'][ci] for i in ok])
            ck[f'C1_{nm}_dlogit_max'] = float(a.max()); ck[f'C1_{nm}_both_share'] = float(((a <= 0.5) & e).mean())
    mS = d['mPS']; dS = d['dlPS']; i0 = row_index('PS', 'null', 'none', 'R57')
    ck['C2_null_final_share'] = float((np.abs(mS[:, i0, 1, GI] - mS[:, 0, 1, GI]) <= 0.25).mean())
    ck['C2_null_push_share'] = float((np.abs(dS[:, i0, bidx(57, 1), 0] - dS[:, 0, bidx(57, 1), 0]) <= 0.25).mean())
    c3 = []
    for q in POS:
        for rl in RCV:
            k = row_index(q, 'rte', '', f'R{rl}'); v = d[f'dl{q}'][:, k, bidx(rl, 1), 0]; f = d[f'tsF{q}'][:, bidx(rl, 1), 0]
            c3.append(np.abs(v - f) <= 0.25 + 0.02 * np.abs(f))
    ck['C3_rte_share'] = float(np.mean(c3))
    ck['C4_P0_unchanged_share'] = float((np.abs(mS[:, :, 0, GI] - mS[:, :1, 0, GI]) <= 0.25).mean())
    ck['C5_share'] = float((np.abs(d['mQ'][:, 0, :, GI] - d['mF'][:, :, GI]) <= 0.5).mean())
    c6 = d['c6']; ck['C6_share'] = float((np.abs(c6[:, 0] - c6[:, 1]) <= 0.1 + 0.02 * np.abs(c6[:, 1])).mean())
    thr = dict(C1_true_both_share=0.95, C1_false_0_both_share=0.95, C2_null_final_share=0.99, C2_null_push_share=0.99, C3_rte_share=0.95,
               C4_P0_unchanged_share=0.99, C5_share=0.95, C6_share=0.95)
    ck['WARN'] = [f'{k} {ck[k]:.3f} < {t}' for k, t in thr.items() if k in ck and ck[k] < t]
    for w in ck['WARN']: log('WARN', w)
    return ck


def analyze(a):
    import pandas as pd
    root = Path(a.root) if a.root else P['out']; out = Path(a.out) if a.out else P['sum']; out.mkdir(parents=True, exist_ok=True)
    tiny = bool(getattr(a, 'tiny', False)); rh = check_rules(); t0 = time.monotonic()
    d = load_raw(root); pids = d['paper_id']; N = len(pids)
    s = A40.load_sample(); g = dict(zip(s.paper_id, s.group)); Gp = np.array([g[p] for p in pids]); T, Cn = Gp == 'target', Gp == 'control'
    B = A.Boot(nb=NB, seed=BSEED)
    chk = checks(d); chk['group_eq_tight'] = bool((B.meta.group_tight.reindex(pids).to_numpy() == Gp).all())
    chk['gpu'] = [m_.get('check') for m_ in d['metas']]
    try: chk['parity_shard'] = {k: v for k, v in checks(load_raw(root, parity=True)).items()}
    except Exception as e: chk['parity_shard'] = f'unavailable: {e}'
    def ci(v, m_): e, b = B.mean(pids[m_], v[m_]); lo, hi = A.Boot.ci(b); return e, lo, hi, b
    def rat(n_, d_, m_): e, b = B.ratio(pids[m_], n_[m_], d_[m_]); lo, hi = A.Boot.ci(b); return e, lo, hi, b
    def tc(v, pm=None):
        pm = np.ones(N, bool) if pm is None else pm
        e, b, nb_ = B.tc(pids[pm], v[pm], min_n=20); lo, hi = A.Boot.ci(b); return e, lo, hi, nb_
    # ================= 3b
    rows3b = []
    for qi, q in enumerate(POS):
        m_ = d[f'm{q}'].astype(float); dl = d[f'dl{q}'].astype(float); ts = d[f'ts{q}'].astype(float)
        sTE = m_[:, 0, qi, GI] - m_[:, row_index(q, 'send_all', 'A_all', ''), qi, GI]
        for r in RECV:
            js = [bidx(rl, 1) for rl in rl_of(r)]
            TSr = ts[:, js, 0].sum(1); TSid = ts[:, js, 1].sum(1)
            TEr = m_[:, 0, qi, GI] - m_[:, row_index(q, 'rte', '', r), qi, GI]
            for S in (SEND_PS if q == 'PS' else SEND_P0):
                k = row_index(q, 'path', S, r)
                PEp = dl[:, 0, js, 0].sum(1) - dl[:, k, js, 0].sum(1); PEi = dl[:, 0, js, 1].sum(1) - dl[:, k, js, 1].sum(1)
                PEf = m_[:, 0, qi, GI] - m_[:, k, qi, GI]; PEm = m_[:, 0, qi, MI] - m_[:, k, qi, MI]
                R_ = dict(pos=q, receiver=r, sender=S)
                for nm, v in (('PE_push', PEp), ('PE_id', PEi), ('PE_final', PEf), ('PE_m', PEm), ('TS_r', TSr), ('TS_id', TSid), ('TE_final_r', TEr), ('sender_TE', sTE)):
                    e, lo, hi, _ = ci(v, T); R_[nm] = e; R_[nm + '_lo'] = lo; R_[nm + '_hi'] = hi
                    R_[nm + '_control'] = ci(v, Cn)[0]
                for nm, n_, d_ in (('share_push', PEp, TSr), ('share_id', PEi, TSid), ('share_final', PEf, TEr)):
                    e, lo, hi, _ = rat(n_, d_, T); R_[nm] = e; R_[nm + '_lo'] = lo; R_[nm + '_hi'] = hi
                for nm, v in (('PE_push', PEp), ('PE_final', PEf)):
                    e, lo, hi, nb_ = tc(v); R_[nm + '_tc'] = e; R_[nm + '_tc_lo'] = lo; R_[nm + '_tc_hi'] = hi
                def lab(lo, hi, sh, what='push'):
                    if lo > 0: return ('reads band A\'s title write' + (' (identity)' if what == 'id' else '') + (' — B1' if sh >= 0.30 else ' — B1-partial (< 30 %)'))
                    if hi < 0: return 'B− lowers receiver ' + what + ' via its input'
                    return 'B0 no detectable input'
                R_['label'] = lab(R_['PE_push_lo'], R_['PE_push_hi'], R_['share_push']) + (' (P0 contrast)' if q == 'P0' else '')
                R_['label_id'] = lab(R_['PE_id_lo'], R_['PE_id_hi'], R_['share_id'], 'id') + (' (P0 contrast)' if q == 'P0' else '')
                rows3b.append(R_)
    Q3 = pd.DataFrame(rows3b); Q3.to_csv(out / 'b2_3b_path.csv', index=False)
    nadd = {}
    for qi, q in enumerate(POS):
        m_ = d[f'm{q}'].astype(float)
        for S in (SEND_PS if q == 'PS' else SEND_P0):
            pe = lambda r: m_[:, 0, qi, GI] - m_[:, row_index(q, 'path', S, r), qi, GI]
            e1 = ci(sum(pe(r) for r in RECV[:-1]), T); e2 = ci(pe('J'), T)
            nadd[f'{q}|{S}|receivers'] = dict(sum_single=e1[:3], joint=e2[:3])
        if q == 'PS':
            for r in RECV:
                pe = lambda S: m_[:, 0, qi, GI] - m_[:, row_index(q, 'path', S, r), qi, GI]
                nadd[f'PS|{r}|senders'] = dict(sum_layers=ci(sum(pe(f'L{l}') for l in A_L), T)[:3], A_all=ci(pe('A_all'), T)[:3],
                                               attn_plus_mlp=ci(pe('A_attn') + pe('A_mlp'), T)[:3])
    # ================= Q4
    q4 = []
    tr = d['mPS'][:, 0].astype(float); f0 = d['mQ'][:, 0].astype(float)
    for k, (nm, arm, qi) in enumerate(QROWS):
        if arm is None: continue
        pt = d['mQ'][:, k].astype(float)
        R_ = dict(arm=nm, pos=POS[qi])
        for mn, mi in (('gold', GI), ('m', MI)):
            num = pt[:, qi, mi] - f0[:, qi, mi]; den = tr[:, qi, mi] - f0[:, qi, mi]
            eT, loT, hiT, bT = rat(num, den, T); eC, loC, hiC, bC = rat(num, den, Cn); df_ = bT - bC; l2, h2 = A.Boot.ci(df_)
            R_.update({f'R_{mn}': eT, f'R_{mn}_lo': loT, f'R_{mn}_hi': hiT, f'R_{mn}_control': eC, f'R_{mn}_control_lo': loC, f'R_{mn}_control_hi': hiC,
                       f'R_{mn}_TminusC': eT - eC, f'R_{mn}_TminusC_lo': l2, f'R_{mn}_TminusC_hi': h2,
                       f'num_{mn}': float(num[T].mean()), f'den_{mn}': float(den[T].mean())})
        q4.append(R_)
    Q4 = pd.DataFrame(q4); Q4.to_csv(out / 'b2_q4_transplant.csv', index=False)
    rq = Q4.set_index('arm'); q4r = []
    ge = lambda k: rq.loc[k, 'R_gold'] >= 0.5
    sup = lambda k: ('supported' if rq.loc[k, 'R_m'] >= 0.5 else 'gold-logit only') + (', CI-supported' if rq.loc[k, 'R_gold_lo'] >= 0.5 else '')
    if ge('A') and ge('B'): q4r.append(f'"either band sufficient (redundant)" [A: {sup("A")}; B: {sup("B")}]')
    elif ge('A'): q4r.append(f'"band A sufficient" [{sup("A")}]')
    elif ge('B'): q4r.append(f'"band B sufficient" [{sup("B")}]')
    elif ge('A+B'): q4r.append(f'"both needed" [{sup("A+B")}]')
    elif ge('all'): q4r.append(f'"all L50–63 needed" [{sup("all")}]')
    if not ge('all'): q4r.append('"late outputs at PS do not restore the title effect (it lives in the residual before L50 / other positions)"')
    # ================= 3c
    c3 = cluster3c(d, pids, T, Cn, B, out, tiny)
    figs = plot(Q3, Q4, c3, out, int(T.sum()), int(Cn.sum()))
    meta = dict(created=time.strftime('%Y-%m-%dT%H:%M:%S'), rules_sha256=rh, script_sha256=sha(__file__), n=N, n_target=int(T.sum()),
                n_control=int(Cn.sum()), shards=d['shards'], tiny=tiny, boot=dict(nb=NB, seed=BSEED))
    res = dict(meta=meta, checks=chk, nonadditivity=nadd, q4_readings=q4r, c3=c3['json'])
    (out / 'batch2_results.json').write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o)))
    report(out, meta, chk, Q3, nadd, Q4, q4r, c3, figs)
    log('ANALYSIS DONE', round(time.monotonic() - t0), 's')


FEAT = ['TS_act', 'pres_act', 'TC_act', 'TS_gold', 'TS_id', 'TS_prior', 'TS_type', 'pres_gold']


def cluster3c(d, pids, T, Cn, B, out, tiny):
    import pandas as pd
    from sklearn.cluster import KMeans
    from sklearn.metrics import silhouette_score
    N = len(pids); team = B.team.loc[list(pids)].to_numpy(); FIT = team % 2 == 0; EV = ~FIT
    acts = d['acts']; wu = d['wu']; s = d['rms3'][:, 0].astype(np.float32)                 # s [N, 2]
    I = acts.shape[-1]; rows = []; js = dict(fit_n=int(FIT.sum()), eval_n=int(EV.sum()), groups={})
    def ci(v, m_): e, b = B.mean(pids[m_], v[m_]); lo, hi = A.Boot.ci(b); return e, lo, hi
    def rat(n_, d_, m_): e, b = B.ratio(pids[m_], n_[m_], d_[m_]); lo, hi = A.Boot.ci(b); return e, lo, hi
    def tc(v, m_):
        e, b, nb_ = B.tc(pids[m_], v[m_], min_n=20); lo, hi = A.Boot.ci(b); return e, lo, hi, nb_
    def per_paper(li, qi):
        at, af, ad = (acts[:, c, li, qi].astype(np.float32) for c in range(3))
        w = wu[:, qi, :, li].astype(np.float32); sc = s[:, qi][:, None]
        tsa = at - af; pra = af - ad
        return dict(TS_act=tsa, pres_act=pra, TS_gold=tsa * w[:, 0] * sc, TS_id=tsa * (w[:, 0] - w[:, 1]) * sc, TS_prior=tsa * w[:, 2] * sc,
                    TS_type=tsa * w[:, 3] * sc, pres_gold=pra * w[:, 0] * sc)
    cent_tab = []
    for gname, lays in GRP.items():
        F, idx, ppT, ppP = [], [], {}, {}
        tot = {q: np.zeros(N) for q in POS}
        for l in lays:
            li = NEU.index(l); x = per_paper(li, 1); y = per_paper(li, 0)
            tot['PS'] += x['TS_gold'].sum(1); tot['P0'] += y['TS_gold'].sum(1)
            fm = {k: x[k][FIT].mean(0) for k in x}; fm['TC_act'] = x['TS_act'][FIT & T].mean(0) - x['TS_act'][FIT & Cn].mean(0)
            K = min(400, I)
            cand = set(np.argsort(-np.abs(fm['TS_gold']))[:K]) | set(np.argsort(-np.abs(fm['TS_id']))[:K]) | set(np.argsort(-np.abs(fm['pres_gold']))[:K])
            cand = np.array(sorted(cand))
            F.append(np.stack([fm[f][cand] for f in FEAT], 1)); idx += [(l, int(i)) for i in cand]
            ppT[l] = {k: x[k][:, cand] for k in ('TS_gold', 'TS_id')}; ppP[l] = {k: y[k][:, cand] for k in ('TS_gold', 'TS_id')}
        F = np.concatenate(F); med = np.median(F, 0); mad = 1.4826 * np.median(np.abs(F - med), 0); mad[mad == 0] = 1
        med = np.nan_to_num(med); mad = np.where(np.isfinite(mad), mad, 1)
        X = np.clip((F - med) / mad, -5, 5)
        if not np.isfinite(X).all(): log('WARN 3c non-finite features set to 0', gname, int((~np.isfinite(X)).sum())); X = np.nan_to_num(X)
        rng = np.random.default_rng(BSEED); sub = rng.choice(len(X), min(5000, len(X)), replace=False)
        sil = {}; fits = {}
        for k in range(2, 9):
            if k >= len(X): break
            km = KMeans(n_clusters=k, n_init=20, random_state=BSEED).fit(X); lab = km.labels_
            sizes = np.bincount(lab, minlength=k)
            try: sil[k] = float(silhouette_score(X[sub], lab[sub]))
            except Exception: sil[k] = float('nan')
            fits[k] = (km, lab, sizes)
        order = sorted([k for k in sil if np.isfinite(sil[k])], key=lambda k: -sil[k])
        kk = next((k for k in order if fits[k][2].min() >= 0.02 * len(X)), order[0] if order else 2)
        km, lab, sizes = fits[kk]
        cen = km.cluster_centers_
        def name(c):
            v = dict(zip(FEAT, c)); pm = max(v, key=v.get); am = max(v, key=lambda f: abs(v[f]))
            if v[pm] > 0 and pm == 'TS_id': return 'identity'
            if v[pm] > 0 and pm == 'TS_prior': return 'prior lift'
            if v[pm] > 0 and pm == 'TS_type': return 'name-type'
            if am in ('pres_act', 'pres_gold') and abs(v['TS_act']) < abs(v['pres_act']): return 'title-presence / topic'
            if v[pm] > 0 and pm == 'TS_gold': return 'gold writer'
            if v[am] < 0: return 'anti'
            return 'mixed'
        gj = dict(k=kk, silhouette=sil, n_candidates=len(X), sizes=sizes.tolist(), center_scale=dict(median=med.tolist(), mad=mad.tolist()))
        lay_arr = np.array([l for l, _ in idx]);
        for c in range(kk):
            sel = lab == c; nm_ = name(cen[c])
            r = dict(group=gname, cluster=c, name=nm_, n=int(sel.sum()), **{f'size_L{l}': int((sel & (lay_arr == l)).sum()) for l in lays},
                     **{f'cen_{f}': float(cen[c, j]) for j, f in enumerate(FEAT)})
            for q, pp in (('PS', ppT), ('P0', ppP)):
                sg = np.zeros(N); si = np.zeros(N); off = 0
                for l in lays:
                    nl = pp[l]['TS_gold'].shape[1]; m_ = sel[off:off + nl]; off += nl
                    sg += pp[l]['TS_gold'][:, m_].sum(1); si += pp[l]['TS_id'][:, m_].sum(1)
                for nm, v in (('gold', sg), ('id', si)):
                    e, lo, hi = ci(v, EV & T); r[f'{q}_{nm}'] = e; r[f'{q}_{nm}_lo'] = lo; r[f'{q}_{nm}_hi'] = hi
                    r[f'{q}_{nm}_control'] = ci(v, EV & Cn)[0]
                    e, lo, hi, nb_ = tc(v, EV); r[f'{q}_{nm}_tc'] = e; r[f'{q}_{nm}_tc_lo'] = lo; r[f'{q}_{nm}_tc_hi'] = hi; r[f'{q}_tc_nbins'] = nb_
                    r[f'{q}_{nm}_full_sel_biased'] = ci(v, T)[0]
                e, lo, hi = rat(sg, tot[q], EV & T); r[f'{q}_share_of_group_gold'] = e; r[f'{q}_share_lo'] = lo; r[f'{q}_share_hi'] = hi
            gl = r['PS_gold_lo'] > 0
            if gl and r['PS_gold_tc_lo'] > 0: r['reading'] = 'identity-like'
            elif gl and r['PS_gold_tc'] > 0: r['reading'] = 'identity-like (T − C not CI-supported)'
            elif r['PS_id_lo'] > 0: r['reading'] = 'identity push CI > 0 but gold push not (described)'
            else: r['reading'] = ''
            if gl:
                if r['P0_gold_lo'] > 0 and r['P0_gold'] >= r['PS_gold'] / 3: r['pos_reading'] = 'both positions'
                elif not (r['P0_gold_lo'] > 0) or r['P0_gold'] < r['PS_gold'] / 3: r['pos_reading'] = 'PS-specific'
            else: r['pos_reading'] = ''
            rows.append(r)
        e, lo, hi = ci(tot['PS'], EV & T); gj['group_total_PS_gold'] = (e, lo, hi); gj['group_total_P0_gold'] = ci(tot['P0'], EV & T)
        js['groups'][gname] = gj
    df = pd.DataFrame(rows); df.to_csv(out / 'b2_3c_clusters.csv', index=False)
    return dict(df=df, json=js)


def plot(Q3, Q4, c3, out, nt, nc):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    grey = '#8a8f98'; figs = []
    def foot(fig, l1, l2, l3, y0=-0.02):
        fig.text(0.5, y0, l1, ha='center', color=grey, fontsize=10); fig.text(0.5, y0 - 0.035, l2, ha='center', color=grey, fontsize=10)
        fig.text(0.5, y0 - 0.07, l3, ha='center', color=grey, fontsize=9.5)
    # 3b
    fig, ax = plt.subplots(1, 3, figsize=(17, 5.6), gridspec_kw=dict(width_ratios=[3, 3, 2]))
    x = Q3[Q3.pos == 'PS']
    for a, col, ttl in ((ax[0], 'share_push', 'PS: share of receiver title-specific push\nexplained by the sender→receiver-input path'),
                        (ax[1], 'PE_final', 'PS: path effect on final gold logit')):
        M = x.pivot(index='sender', columns='receiver', values=col).reindex(index=SEND_PS, columns=RECV)
        lo = x.pivot(index='sender', columns='receiver', values=('PE_push_lo' if col == 'share_push' else 'PE_final_lo')).reindex(index=SEND_PS, columns=RECV)
        hi = x.pivot(index='sender', columns='receiver', values=('PE_push_hi' if col == 'share_push' else 'PE_final_hi')).reindex(index=SEND_PS, columns=RECV)
        vm = np.nanmax(np.abs(M.to_numpy())) or 1
        im = a.imshow(M.to_numpy(float), cmap='RdBu_r', vmin=-vm, vmax=vm, aspect='auto')
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                s_ = lo.iloc[i, j] > 0 or hi.iloc[i, j] < 0
                a.text(j, i, f'{M.iloc[i, j]:+.2f}' + ('*' if s_ else ''), ha='center', va='center', fontsize=7.5, weight='bold' if s_ else 'normal')
                if col == 'share_push' and lo.iloc[i, j] > 0 and M.iloc[i, j] >= 0.30: a.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, fill=False, ec='k', lw=1.8))
        a.set_xticks(range(len(RECV))); a.set_xticklabels(RECV); a.set_yticks(range(len(SEND_PS))); a.set_yticklabels(SEND_PS); a.set_title(ttl, fontsize=10)
        fig.colorbar(im, ax=a, fraction=0.04)
    a = ax[2]; y = Q3[(Q3.sender == 'A_all')]
    for qi, (q, c) in enumerate((('P0', '#adb5bd'), ('PS', '#d9480f'))):
        z = y[y.pos == q].set_index('receiver').reindex(RECV)
        a.bar(np.arange(len(RECV)) + (qi - .5) * .38, z.PE_push, .38, color=c, label=q,
              yerr=[z.PE_push - z.PE_push_lo, z.PE_push_hi - z.PE_push], capsize=2)
        a.text(len(RECV) - 1 + (qi - .5) * .38, z.PE_push.iloc[-1], f' {q}', color=c, fontsize=9, weight='bold', va='bottom')
    a.axhline(0, color=grey, lw=.8); a.set_xticks(range(len(RECV))); a.set_xticklabels(RECV); a.set_title('sender A_all: receiver push lost (P0 vs PS)', fontsize=10)
    a.spines[['top', 'right']].set_visible(False)
    fig.tight_layout()
    foot(fig, r'$PE_{push}=s\,[out_r(\mathrm{clean})-out_r(\mathrm{path})]\cdot u_{gold}$,  $share=\overline{PE_{push}}/\overline{s\,(out_r^{true}-out_r^{false_0})\cdot u_{gold}}$',
         rf'$n={nt}$ target papers; * = 95% CI excludes 0 (push CI for the left map); box = CI > 0 and share $\geq$ 0.30',
         'share ≥ 0.30 with CI > 0: this receiver MLP reads band A\'s title write as its input')
    f = out / 'b2_3b_path.png'; fig.savefig(f, dpi=140, bbox_inches='tight'); plt.close(fig); figs.append(f.name)
    # Q4
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    for a, mn in zip(ax, ('gold', 'm')):
        arms = list(Q4.arm); xx = np.arange(len(arms))
        for gi_, (gn, c, suf) in enumerate((('target', '#d9480f', ''), ('control', '#2a6fdb', '_control'))):
            v = Q4[f'R_{mn}{suf}']; lo = Q4[f'R_{mn}{suf}_lo']; hi = Q4[f'R_{mn}{suf}_hi']
            a.bar(xx + (gi_ - .5) * .38, v, .38, color=c, yerr=[v - lo, hi - v], capsize=2)
            for i_, vv in enumerate(v): a.text(xx[i_] + (gi_ - .5) * .38, vv, f'{vv:.2f}', ha='center', va='bottom', fontsize=7, color=c)
            a.text(xx[-1] + 0.6, v.iloc[-1], gn, color=c, fontsize=9, weight='bold')
        a.axhline(0.5, color='k', ls='--', lw=1); a.text(-0.6, 0.52, 'R = 0.5: rule threshold', fontsize=8)
        a.axhline(1, color=grey, ls=':', lw=1); a.axhline(0, color=grey, lw=.8)
        a.set_xticks(xx); a.set_xticklabels(arms); a.set_title(f'Recovery R on {"final gold logit" if mn == "gold" else "m = log10(1/rank)"}', fontsize=10)
        a.spines[['top', 'right']].set_visible(False)
    fig.tight_layout()
    foot(fig, r'$R=\overline{(x_{patched}-x_{false_0})}\,/\,\overline{(x_{true}-x_{false_0})}$  at PS (all@P0 at P0)',
         rf'$n={nt}$ target, ${nc}$ control papers; 95% CI author-team bootstrap', 'R ≈ 1: copying these blocks\' true outputs fully restores the title effect')
    f = out / 'b2_q4_transplant.png'; fig.savefig(f, dpi=140, bbox_inches='tight'); plt.close(fig); figs.append(f.name)
    # 3c
    df = c3['df']; gs = list(GRP)
    fig, ax = plt.subplots(2, len(gs), figsize=(16, 9))
    for gi_, gn in enumerate(gs):
        x = df[df.group == gn].reset_index(drop=True)
        if not len(x): continue
        a = ax[0, gi_]; M = x[[f'cen_{f}' for f in FEAT]].to_numpy(float)
        im = a.imshow(M, cmap='RdBu_r', vmin=-5, vmax=5, aspect='auto')
        for i in range(M.shape[0]):
            for j in range(M.shape[1]): a.text(j, i, f'{M[i, j]:+.1f}', ha='center', va='center', fontsize=7)
        a.set_xticks(range(len(FEAT))); a.set_xticklabels(FEAT, rotation=30, fontsize=8)
        a.set_yticks(range(len(x))); a.set_yticklabels([f'c{r.cluster} {r.name} (n={r.n})' for r in x.itertuples()], fontsize=8)
        a.set_title(f'group {gn}: standardised centroids (FIT half)', fontsize=10)
        a = ax[1, gi_]; xx = np.arange(len(x))
        for qi, (q, c) in enumerate((('P0', '#adb5bd'), ('PS', '#d9480f'))):
            v = x[f'{q}_gold']; lo = x[f'{q}_gold_lo']; hi = x[f'{q}_gold_hi']
            a.bar(xx + (qi - .5) * .38, v, .38, color=c, yerr=[v - lo, hi - v], capsize=2)
            for i_, vv in enumerate(v): a.text(xx[i_] + (qi - .5) * .38, vv, f'{vv:+.2f}', ha='center', va='bottom', fontsize=7, color=c)
            a.text(xx[-1] + .45, v.iloc[-1], q, color=c, fontsize=9, weight='bold')
        for i_, r in enumerate(x.itertuples()):
            if str(r.reading).startswith('identity-like'): a.scatter([i_ + .19], [r.PS_gold], s=160, facecolors='none', edgecolors='k', lw=1.4, zorder=5)
        a.axhline(0, color=grey, lw=.8); a.set_xticks(xx); a.set_xticklabels([f'c{r.cluster}\n{r.name}' for r in x.itertuples()], fontsize=8)
        a.set_title('summed title-specific gold DLA per cluster (EVAL half, target)', fontsize=10); a.spines[['top', 'right']].set_visible(False)
    fig.tight_layout()
    foot(fig, r'$\mathrm{TS\text{-}DLA}_{gold}(c)=\sum_{i\in c}(a_i^{true}-a_i^{false_0})\,(w_i\cdot u_{gold})\,s^{true}$',
         rf'clusters fit on the FIT half (even author teams); bars: EVAL half target papers; circled = identity-like', 'TS-DLA > 0: this cluster\'s title-specific activation change pushes the right next token')
    f = out / 'b2_3c_clusters.png'; fig.savefig(f, dpi=140, bbox_inches='tight'); plt.close(fig); figs.append(f.name)
    return figs


def f3(x):
    try: return f'{x:+.3f}' if np.isfinite(x) else 'nan'
    except Exception: return str(x)
def cis(r, k): return f'{f3(r[k])} [{f3(r[k + "_lo"])}, {f3(r[k + "_hi"])}]'


def report(out, meta, chk, Q3, nadd, Q4, q4r, c3, figs):
    L = ['# Late layers L50–L63, batch 2 (3b path patching, 3c neuron clusters, Q4 transplant) — EXPLORATORY', '',
         f'Run {meta["created"]}; rules sha256 {meta["rules_sha256"][:16]}… (verified); script sha256 {meta["script_sha256"][:16]}…; papers {meta["n"]} '
         f'(target {meta["n_target"]}, control {meta["n_control"]}); author-team bootstrap {NB} (seed {BSEED}), 95 % percentile CI.'
         + (' **TINY TEST — random model, numbers meaningless.**' if meta['tiny'] else ''), '',
         '## 3b — path patching: band-A title write → receiver MLP input only (target)', '',
         'PE_push = receiver gold push lost when only its MLP input sees the sender\'s false_0 write (fixed scale); share = PE_push / receiver title-specific push; '
         'PE_final = final gold logit lost; TE_final_r = final gold logit lost when the receiver\'s own output is set to false_0.', '']
    for q in POS:
        L += [f'### {q}', '', '| sender | receiver | PE_push [CI] | TS_r | share_push [CI] | PE_id [CI] | share_id | PE_final [CI] | TE_final_r | share_final | PE_push T−C [CI] | label (push) | label (identity) |',
              '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
        for r in Q3[Q3.pos == q].to_dict('records'):
            L.append(f'| {r["sender"]} | {r["receiver"]} | {cis(r, "PE_push")} | {f3(r["TS_r"])} | {cis(r, "share_push")} | {cis(r, "PE_id")} | {f3(r["share_id"])} | '
                     f'{cis(r, "PE_final")} | {f3(r["TE_final_r"])} | {f3(r["share_final"])} | {f3(r["PE_push_tc"])} [{f3(r["PE_push_tc_lo"])}, {f3(r["PE_push_tc_hi"])}] | {r["label"]} | {r["label_id"]} |')
        s_ = Q3[(Q3.pos == q)].iloc[0]
        L += ['', f'- all-paths band-A (A_all) total effect on final gold logit at {q}: {cis(s_, "sender_TE")}', '']
    L += ['### Non-additivity (final gold logit, target)', '']
    for k, v in nadd.items(): L.append(f'- {k}: ' + '; '.join(f'{a} {f3(b[0])} [{f3(b[1])}, {f3(b[2])}]' for a, b in v.items()))
    L += ['', '## 3c — neuron clusters (L56–63 MLP neurons; FIT half = even author teams for selection + clustering, EVAL half = odd teams for all numbers)', '',
          f'FIT papers {c3["json"]["fit_n"]}, EVAL papers {c3["json"]["eval_n"]}. k-means, k by silhouette (k = 2…8, smallest cluster ≥ 2 %).', '']
    for gn, gj in c3['json']['groups'].items():
        L.append(f'- group {gn}: candidates {gj["n_candidates"]}, chosen k = {gj["k"]}, silhouette ' + ', '.join(f'k{k}={v:.3f}' for k, v in gj['silhouette'].items())
                 + f'; group total TS-DLA_gold (EVAL target) PS {f3(gj["group_total_PS_gold"][0])} [{f3(gj["group_total_PS_gold"][1])}, {f3(gj["group_total_PS_gold"][2])}], '
                 f'P0 {f3(gj["group_total_P0_gold"][0])} [{f3(gj["group_total_P0_gold"][1])}, {f3(gj["group_total_P0_gold"][2])}]')
    L += ['']
    df = c3['df']
    for gn, lays in GRP.items():
        x = df[df.group == gn]
        L += [f'### group {gn}', '', '| cluster | name | n | per layer | centroid (TS_act, pres_act, TC_act, TS_gold, TS_id, TS_prior, TS_type, pres_gold) | PS gold [CI] | PS gold T−C [CI] | PS id [CI] | PS share of group gold [CI] | P0 gold [CI] | P0 id | reading | P0 vs PS |',
              '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
        for r in x.to_dict('records'):
            pl = ', '.join(f'L{l}:{r[f"size_L{l}"]}' for l in lays)
            cen = ', '.join(f'{r[f"cen_{f}"]:+.1f}' for f in FEAT)
            L.append(f'| c{r["cluster"]} | {r["name"]} | {r["n"]} | {pl} | {cen} | {cis(r, "PS_gold")} | {cis(r, "PS_gold_tc")} | {cis(r, "PS_id")} | '
                     f'{f3(r["PS_share_of_group_gold"])} [{f3(r["PS_share_lo"])}, {f3(r["PS_share_hi"])}] | {cis(r, "P0_gold")} | {f3(r["P0_id"])} | {r["reading"]} | {r["pos_reading"]} |')
        L.append('')
    L += ['Full-sample (selection-biased) cluster sums, control means and T−C bin counts: `b2_3c_clusters.csv`.', '',
          '## Q4 — transplant of true-run block outputs into the false_0 run', '',
          '| arm | pos | R gold [CI] (target) | R gold control [CI] | R gold T−C [CI] | R m [CI] (target) | R m control | mean true − false_0 (gold) |', '|---|---|---|---|---|---|---|---|']
    for r in Q4.to_dict('records'):
        L.append(f'| {r["arm"]} | {r["pos"]} | {cis(r, "R_gold")} | {cis(r, "R_gold_control")} | {cis(r, "R_gold_TminusC")} | {cis(r, "R_m")} | {f3(r["R_m_control"])} | {f3(r["den_gold"])} |')
    L += ['', '### Q4 readings (rules §3)', ''] + [f'- {x}' for x in q4r] + ['',
          '## Checks (WARN only)', '', '- ' + json.dumps({k: v for k, v in chk.items() if k != 'gpu'}, default=str)[:3000],
          '- per-shard in-run: ' + json.dumps(chk.get('gpu'), default=str)[:1500], '', 'Figures: ' + ', '.join(f'`{f}`' for f in figs), '',
          '## Limits', '', '- Path patching swaps in false_0 values (different earlier context) at one position; sender → receiver routes via other positions '
          '(attention) are not tested. 3c clusters depend on the candidate rule, features and k; names are labels. Q4 copies outputs at one position, '
          'attention context stays false. Teacher-forced chain prompt; one false title; exploratory, not a locked test.']
    (out / 'batch2_report.md').write_text('\n'.join(L) + '\n')


# ------------------------------------------------------------------ tiny
def tiny(a):
    root = Path(a.root); P['out'] = root / 'raw'; P['sum'] = root / 'summary'; TINY['on'] = True; TINY['npap'] = a.npap
    class X: pass
    w = X(); w.max_minutes = a.max_minutes
    for sh in ('0,1', '99'): w.shards = sh; work(w, tiny=True)
    n0 = len(list(P['out'].glob('shard_*.npz'))); w.shards = '0'; work(w, tiny=True)
    log('tiny skip-if-done: files before/after', n0, len(list(P['out'].glob('shard_*.npz'))))
    y = X(); y.root = str(P['out']); y.out = str(P['sum']); y.tiny = True; analyze(y); log('TINY DONE')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--shards', default='99')
    ap.add_argument('--max-minutes', type=float, default=50); ap.add_argument('--root'); ap.add_argument('--out')
    ap.add_argument('--npap', type=int, default=3); ap.add_argument('--tiny', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'work': work(a)
    elif a.cmd == 'analyze': analyze(a)
    elif a.cmd == 'tiny': tiny(a)
    else: raise SystemExit('unknown command')


if __name__ == '__main__':
    main()
