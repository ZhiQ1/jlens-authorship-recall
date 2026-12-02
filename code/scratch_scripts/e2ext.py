"""E2-ext (prereg addendum 35, 391_groups/config/prereg_addendum35.md) - gap 1: is this paper's author knowledge already in
the name-position state (arm G, primary) or looked up in the L57-L61 MLP weights? New file 2026-12-01.

Builds on a18b item 6 / item 3 (same 600-paper sample, same swap positions = last n = tails_for + len(name) - 1 positions,
same Stage 10 readout). Frozen scripts are imported read-only (a18b_common -> 361_stage11 -> 351_stage10; prereg16_a16 for
the generator / scorer).

Commands
  freeze                 (CPU) two author-team folds + inner sub-folds + within-fold derangement -> raw/e2ext/config/
  pass1  [--shards S]    (GPU) 24 arms x 5 false titles per author context; G fit data (all name positions)
  fit                    (CPU) reduced-rank ridge maps M_j (team-fold cross-fitting) + G-shuffled -> raw/e2ext/maps/
  pass2  [--shards S]    (GPU) none, G, G-shuffled, M, beta0_G
  gen    [--shards S]    (GPU) greedy generation, false_0 only, 7 arms (prefill-only patch at the prompt tail)
  trial  [--shards 0]    (GPU) pass1 + gen on one shard with timing and parity (WARN only)
  gate   --stage p1|p2 --round R   (CPU) written rule: missing units -> resubmit (<= 4 rounds); complete -> next stage
  launch                 submit the full chain (pass1 x2 + gen -> gate p1 -> fit -> pass2 -> gate p2 -> analyze)
  analyze                (CPU) decision rules of addendum 35 sections 7-8 -> summary_e2ext/
  tiny   --root DIR      (CPU) whole pipeline on a random 64-layer model, checks (i)-(v) of addendum 35 section 9.6
Checks are WARN only except the different-paper donor alignment (code error).
"""
import argparse, hashlib, json, os, subprocess, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A

HERE = Path(__file__).resolve().parent
ADDENDUM = A.R391 / 'config/prereg_addendum35.md'
ROOT = Path(os.environ.get('E2EXT_ROOT', A.R13 / 'raw/e2ext')); SUM = Path(os.environ.get('E2EXT_SUM', A.R13 / 'summary_e2ext'))
LOGS = A.R13 / 'logs/e2ext'
S_LAYERS = [40, 48, 52, 56]; M_LAYERS = [57, 58, 59, 60, 61]; ALLM = {j: None for j in M_LAYERS}
SEED = 35; RANK = 256; LAM_GRID = [1e-4, 1e-3, 1e-2, 1e-1, 1.0, 10.0]
NSH = 24


def _mall(src): return {j: src for j in M_LAYERS}


ARMS1 = ([dict(name='none'), dict(name='beta0', blk={56: 'Z'}, mlp=_mall('Z'))]
         + [dict(name=f'S@{l}', blk={l: 'T'}) for l in S_LAYERS]
         + [dict(name=f'SM@{l}', blk={l: 'T'}, mlp=_mall('C')) for l in S_LAYERS]
         + [dict(name='M', mlp=_mall('T'))]
         + [dict(name=f'M@{j}', mlp={j: 'T'}) for j in M_LAYERS]
         + [dict(name=f'S+M@{l}', blk={l: 'T'}, mlp=_mall('T')) for l in (40, 48)]
         + [dict(name='dp:S@48', blk={48: 'D'}), dict(name='dp:S@56', blk={56: 'D'}), dict(name='dp:M', mlp=_mall('D')),
            dict(name='dp:SM@56', blk={56: 'D'}, mlp=_mall('C'))]
         + [dict(name='rand:S@56', blk={56: 'R'}), dict(name='rand:M', mlp=_mall('R'))])
ARMS2 = [dict(name='none'), dict(name='G', mlp=_mall('G')), dict(name='Gsh', mlp=_mall('GS')), dict(name='M', mlp=_mall('T')),
         dict(name='beta0_G', mlp=_mall('G0'))]
GEN_ARMS = [dict(name='false'), dict(name='S@48', blk={48: 'T'}), dict(name='S@56', blk={56: 'T'}), dict(name='M', mlp=_mall('T')),
            dict(name='SM@56', blk={56: 'T'}, mlp=_mall('C')), dict(name='dp:S@56', blk={56: 'D'})]
N1 = [a['name'] for a in ARMS1]; N2 = [a['name'] for a in ARMS2]
assert len(ARMS1) == 24 and N1[0] == 'none' and N2[0] == 'none'
_SMP = {}


def log(*x): A.log('e2ext', *x)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def uses(arm, src): return src in list(arm.get('blk', {}).values()) + list(arm.get('mlp', {}).values())


def check_addendum():
    f = Path(str(ADDENDUM) + '.sha256')
    if not ADDENDUM.exists() or not f.exists(): raise SystemExit('ADDENDUM 35 NOT LOCKED (no .sha256): real-model runs are not allowed')
    h = sha(ADDENDUM)
    if f.read_text().split()[0] != h: raise SystemExit(f'ADDENDUM 35 CHANGED: {h}')
    return h


def smp():
    if 'm' not in _SMP: _SMP['m'] = A.sample()
    return _SMP['m']


def tails_for(C, pid, cond):
    """= a18b_item6.tails_for (aligned post-title prompt tail length)."""
    s11 = C.s11; Lt = C.layout(pid, 'true'); Lf = C.layout(pid, cond)
    return min(s11.common_suffix(Lt['ids'], Lf['ids']), len(Lt['ids']) - 1 - max(Lt['tpos']), len(Lf['ids']) - 1 - max(Lf['tpos']))


def out_path(u): return ROOT / u[0] / f'shard_{u[1]:03d}.npz'
def units(kind, shards=None): return [(kind, k) for k in A.parse_shards(None if shards is None else str(shards).replace('_', ','), NSH)]
def fitf(k, what): return ROOT / 'fit' / f'shard_{k:03d}_{what}'


# ------------------------------------------------------------------ forward helpers
def record(C, ids, pos):
    """unpatched batch-1 forward: block outputs at S_LAYERS and 63, MLP outputs at M_LAYERS ([T, d] each), final logits."""
    rec = {}
    hs = [(C.model.layers[j].mlp, (lambda m_, i_, o, j=j: rec.__setitem__(j, (o if C.torch.is_tensor(o) else o[0])[0].detach().clone()))) for j in M_LAYERS]
    lg, acts = A.final_logits(C, ids, pos, hooks=hs, record_layers=S_LAYERS + [63])
    return dict(blk={l: acts[l][0] for l in S_LAYERS}, mlp=rec, h63=acts[63][0], lg=lg[0])


def score(C, lg, gold):
    torch = C.torch; g = gold.to(lg.device)
    lp = torch.log_softmax(lg.float(), -1).gather(-1, g[:, None])[:, 0].cpu().numpy()
    return A.ranks(lg, gold, torch), lp


def run_batch(C, seq, pos_out, arms, n, vals, prefill_len=None):
    """one forward of len(arms) copies of seq; arm e sets the last n positions of the sites it names:
    T/D/SELF fixed values; C = row 0 (unpatched 'none') at hook time; Z = current + 0*(T - current); R = row0 + |delta| r_hat;
    G/GS = row0 + prediction; G0 = row0 + 0*prediction; O = row0 + (T - F) (oracle). Row 0 must be unpatched.
    prefill_len: only patch when the hooked tensor has this sequence length (generation prefill)."""
    torch = C.torch; assert not arms[0].get('blk') and not arms[0].get('mlp')
    sites = {}
    for e, arm in enumerate(arms):
        for l, s in arm.get('blk', {}).items(): sites.setdefault(('blk', l), []).append((e, s))
        for j, s in arm.get('mlp', {}).items(): sites.setdefault(('mlp', j), []).append((e, s))
    hooks = []
    for (kind, l), items in sites.items():
        mod = C.model.layers[l] if kind == 'blk' else C.model.layers[l].mlp; V = vals[(kind, l)]
        def hk(m_, i_, o, items=items, V=V):
            t = o if torch.is_tensor(o) else o[0]
            if prefill_len is not None and t.shape[1] != prefill_len: return o
            base = t[0, -n:].float()
            for e, s in items:
                cur = t[e, -n:]
                if s == 'C': new = t[0, -n:].clone()
                elif s == 'Z': new = (cur.float() + 0.0 * (V['T'].to(t.device).float() - cur.float())).to(t.dtype)
                elif s in ('T', 'D', 'SELF'): new = V[s].to(t.device, t.dtype)
                elif s == 'R': new = (base + V['Rn'].to(t.device) * V['Rdir'].to(t.device)).to(t.dtype)
                elif s in ('G', 'GS', 'O'): new = (base + V[s].to(t.device)).to(t.dtype)
                elif s == 'G0': new = (base + 0.0 * V['G'].to(t.device)).to(t.dtype)
                else: raise ValueError(s)
                t[e, -n:] = new
            return o
        hooks.append((mod, hk))
    if pos_out is None: return hooks
    return A.final_logits(C, seq, pos_out, batch=len(arms), hooks=hooks)


def rgen(pid, k, ci, site):
    g = C_torch().Generator().manual_seed(SEED + int(int(pid[:8], 16) % 100000) + 1000 * k + 100 * ci + site); return g


def C_torch():
    import torch; return torch


def context_values(C, pid, ci, recT, recF, k, n, Lseq, dp_ok, j_d):
    """value dict per site for false title k (last n positions)."""
    torch = C.torch; vals = {}; rf = recF[A.FALSES[k]]
    for si, l in enumerate(S_LAYERS):
        T = recT['blk'][l][-n:]; F = rf['blk'][l][-n:]; v = dict(T=T, SELF=F)
        if dp_ok: v['D'] = recF[A.FALSES[j_d]]['blk'][l][-n:]
        if l == 56:
            d = (T.float() - F.float()); z = torch.randn(n, d.shape[1], generator=rgen(pid, k, ci, 1))
            v['Rn'] = d.norm(dim=1, keepdim=True).cpu(); v['Rdir'] = z / z.norm(dim=1, keepdim=True)
        vals[('blk', l)] = v
    for jj, j in enumerate(M_LAYERS):
        T = recT['mlp'][j][-n:]; F = rf['mlp'][j][-n:]; d = T.float() - F.float()
        z = torch.randn(n, d.shape[1], generator=rgen(pid, k, ci, 10 + jj))
        v = dict(T=T, SELF=F, O=d, Rn=d.norm(dim=1, keepdim=True).cpu(), Rdir=z / z.norm(dim=1, keepdim=True))
        if dp_ok: v['D'] = recF[A.FALSES[j_d]]['mlp'][j][-n:]
        vals[('mlp', j)] = v
    return vals


def dp_alignment(C, pid, name, k, n):
    """different-paper donor false_j: the first j in (k+1, k+2, k+3, k+4) mod 5 whose last n token ids equal those of false_k
    and whose post-title length is >= n; none -> dropped (ok False). Hard code check on the chosen donor."""
    Lk = C.layout(pid, A.FALSES[k]); Fk = Lk['ids'] + name[:-1]
    for s in range(1, 5):
        j = (k + s) % 5; Lj = C.layout(pid, A.FALSES[j]); Fj = Lj['ids'] + name[:-1]
        if n <= C.s11.common_suffix(Fk, Fj) and n <= len(Fj) - 1 - max(Lj['tpos']):
            if Fk[-n:] != Fj[-n:]: raise RuntimeError(f'DONOR ALIGNMENT VIOLATED {pid} k={k} j={j} n={n}')     # hard code check
            return True, j
    return False, (k + 1) % 5


def dla_const(C):
    m = C.model; g = m._final_norm.weight.detach().float(); eps = float(getattr(m._final_norm, 'variance_epsilon', getattr(m._final_norm, 'eps', 1e-6)))
    return g, eps


# ------------------------------------------------------------------ pass 1 / pass 2 compute
def compute_pass(C, u, which):
    torch = C.torch; sm = smp(); papers = sm[sm.shard == u[1]].paper_id.tolist(); arms_all = ARMS1 if which == 'pass1' else ARMS2
    g_norm, eps = dla_const(C); WU = C.model._lm_head.weight
    maps = load_maps(C) if which == 'pass2' else None
    R = dict(row_id=[], row_ctx=[], rank_true=[], lp_true=[]); per = {k: dict(rank=[], lp=[], rankF1=[], lpF1=[]) for k in range(5)}
    ctx_pid, ctx_ai, ctx_n, ctx_dp, ctx_dj, dla = [], [], [], [], [], []
    fit = dict(ds=[], do=[], ci=[], ai=[], k=[], rel=[], pid=[])
    nctx = 0
    for pid in papers:
        Lt = C.layout(pid, 'true')
        for ci, (ai, rids, name) in enumerate(C.ctx[pid]):
            gold = torch.tensor(name, device=C.model.input_device)
            T = Lt['ids'] + name[:-1]; posT = [len(Lt['ids']) - 1 + j for j in range(len(name))]
            recT = record(C, T, posT); rT, lT = score(C, recT['lg'], gold)
            recF = {}
            for c in A.FALSES:
                Lf = C.layout(pid, c); recF[c] = record(C, Lf['ids'] + name[:-1], [len(Lf['ids']) - 1 + j for j in range(len(name))])
            R['row_id'] += list(rids); R['row_ctx'] += [nctx] * len(name); R['rank_true'].append(rT); R['lp_true'].append(lT)
            sf = [t for t, r in enumerate(rids) if C.role.get(r) == 'surname_first']
            ns, dps, djs, dl = [], [], [], np.full((5, len(M_LAYERS)), np.nan)
            for k, c in enumerate(A.FALSES):
                Lf = C.layout(pid, c); F = Lf['ids'] + name[:-1]; posF = [len(Lf['ids']) - 1 + j for j in range(len(name))]
                n = tails_for(C, pid, c) + len(name) - 1; ok, jd = dp_alignment(C, pid, name, k, n)
                vals = context_values(C, pid, ci, recT, recF, k, n, len(F), ok, jd)
                if which == 'pass2':
                    ds = (recT['blk'][56][-n:].float() - recF[c]['blk'][56][-n:].float())
                    f_app = maps['fold'][pid]; mp = maps[1 - f_app]
                    for jj, j in enumerate(M_LAYERS):
                        vals[('mlp', j)]['G'] = (ds.to(mp['BV'][jj].device) @ mp['BV'][jj]) @ mp['V'][jj].T
                        vals[('mlp', j)]['GS'] = (ds.to(mp['BVs'][jj].device) @ mp['BVs'][jj]) @ mp['Vs'][jj].T
                arms = [a if (ok or not uses(a, 'D')) else dict(name=a['name']) for a in arms_all]
                lg = run_batch(C, F, posF, arms, n, vals)
                sc_ = [score(C, lg[i], gold) for i in range(len(arms))]; rk = np.stack([x[0] for x in sc_], 1); lp = np.stack([x[1] for x in sc_], 1)
                r1, l1 = score(C, recF[c]['lg'], gold)
                per[k]['rank'].append(rk.astype(np.int32)); per[k]['lp'].append(lp.astype(np.float32)); per[k]['rankF1'].append(r1); per[k]['lpF1'].append(l1)
                ns.append(n); dps.append(ok); djs.append(jd)
                # DLA at the surname-first predicting position (first author only)
                if ai == 0 and sf:
                    t = sf[0]; w = len(Lf['ids']) - 1 + t - (len(F) - n)
                    h = recF[c]['h63'][len(Lf['ids']) - 1 + t].float(); r_ = torch.rsqrt((h * h).mean() + eps)
                    gw = (g_norm.to(WU.device) * WU[name[t]].float()).to(h.device)
                    for jj, j in enumerate(M_LAYERS):
                        dvec = vals[('mlp', j)]['G'][w] if which == 'pass2' else vals[('mlp', j)]['O'][w]
                        dl[k, jj] = float(r_ * (dvec.to(h.device).float() @ gw))
                if which == 'pass1':
                    fit['ds'].append((recT['blk'][56][-n:].float() - recF[c]['blk'][56][-n:].float()).half().cpu().numpy())
                    fit['do'].append(np.stack([vals[('mlp', j)]['O'].half().cpu().numpy() for j in M_LAYERS], 1))
                    rel = np.arange(len(F) - n, len(F)) - (len(Lf['ids']) - 1)
                    fit['rel'].append(rel.astype(np.int16)); fit['k'].append(np.full(n, k, np.int8)); fit['ci'].append(np.full(n, ci, np.int16))
                    fit['ai'].append(np.full(n, ai, np.int16)); fit['pid'] += [pid] * n
            ctx_pid.append(pid); ctx_ai.append(ai); ctx_n.append(ns); ctx_dp.append(dps); ctx_dj.append(djs); dla.append(dl); nctx += 1
    d = dict(row_id=np.array(R['row_id']), row_ctx=np.array(R['row_ctx']), arms=np.array([a['name'] for a in arms_all]), papers=np.array(papers),
             rank_true=np.concatenate(R['rank_true']), lp_true=np.concatenate(R['lp_true']), ctx_pid=np.array(ctx_pid), ctx_ai=np.array(ctx_ai),
             ctx_n=np.array(ctx_n), ctx_dp_ok=np.array(ctx_dp), ctx_dp_j=np.array(ctx_dj), dla=np.stack(dla))
    for k in range(5):
        for key in ('rank', 'lp', 'rankF1', 'lpF1'): d[f'{key}_{k}'] = np.concatenate(per[k][key])
    if which == 'pass1':
        f = fitf(u[1], ''); f.parent.mkdir(parents=True, exist_ok=True)
        for key, arr in (('ds', np.concatenate(fit['ds'])), ('do', np.concatenate(fit['do']))):
            tmp = fitf(u[1], f'{key}.tmp{os.getpid()}.npy'); np.save(tmp, arr); os.replace(tmp, fitf(u[1], f'{key}.npy'))
        A.save_npz(fitf(u[1], 'idx.npz'), dict(pid=np.array(fit['pid']), ci=np.concatenate(fit['ci']), ai=np.concatenate(fit['ai']),
                                               k=np.concatenate(fit['k']), rel=np.concatenate(fit['rel'])), dict(created=time.strftime('%F %T')))
    return d, dict(check=unit_check(d, which, u[1]))


def unit_check(d, which, shard):
    """WARN-only checks (addendum 35 section 9.1-9.3)."""
    out = {}
    try:
        b = 'beta0' if which == 'pass1' else 'beta0_G'; ib = list(d['arms']).index(b)
        eqr = np.mean([(d[f'rank_{k}'][:, ib] == d[f'rank_{k}'][:, 0]).mean() for k in range(5)])
        mx = max(float(np.abs(d[f'lp_{k}'][:, ib] - d[f'lp_{k}'][:, 0]).max()) for k in range(5))
        out['beta0'] = dict(eq_rank=float(eqr), max_dlp=mx, thr_eq=0.99, thr_dlp=1.0, status='OK' if (eqr >= 0.99 and mx <= 1.0) else 'WARN')
        eq1 = np.mean([(d[f'rank_{k}'][:, 0] == d[f'rankF1_{k}']).mean() for k in range(5)])
        sh = np.mean([(np.abs(d[f'lp_{k}'][:, 0] - d[f'lpF1_{k}']) <= 1.0).mean() for k in range(5)])
        mx1 = max(float(np.abs(d[f'lp_{k}'][:, 0] - d[f'lpF1_{k}']).max()) for k in range(5))
        out['none_vs_batch1'] = dict(eq_rank=float(eq1), share_dlp_le1=float(sh), max_dlp=mx1, status='OK' if (eq1 >= 0.75 and sh >= 0.99) else 'WARN')
        out['dp_dropped'] = int((~d['ctx_dp_ok']).sum()); out['dp_pairs'] = int(d['ctx_dp_ok'].size)
        if which == 'pass1' and not A.TINY: out['parity_item3'] = parity_item3(d, shard)
    except Exception as ex: out['note'] = f'check crashed: {ex!r}'; out['status'] = 'WARN'
    return out


def p1_recovery(rid, nt, R, none, valid=None):
    """P1 estimand: paper means of (patched - none) and (true - none) in log10(1/rank), ratio of means."""
    import pandas as pd
    tk = name_tokens().paper_id; pid = tk.reindex(rid).to_numpy(); ok = np.ones(len(rid), bool) if valid is None else valid
    df = pd.DataFrame({'p': pid[ok], 'n': (R - none)[ok], 'd': (nt - none)[ok]}).groupby('p').mean()
    return float(df.n.mean() / df.d.mean())


_NT = {}
def name_tokens():
    import pandas as pd
    if 'nt' not in _NT: _NT['nt'] = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['row_id', 'paper_id', 'author_index', 'role']).set_index('row_id')
    return _NT['nt']


def parity_item3(d, shard):
    """S@48 / S@52 vs a18b item 3 whole_tail@48 / @52 on the same papers (P1 estimand, five-title mean; row-level equal ranks)."""
    f = A.R13 / 'raw/a18b_item3/main' / f'shard_{shard:03d}.npz'
    if not f.exists(): return dict(status='NO_STORED')
    z = np.load(f); order = list(z['order']); pos = {int(r): i for i, r in enumerate(z['row_id'])}
    m = np.array([int(r) in pos for r in d['row_id']]); ix = np.array([pos[int(r)] for r in d['row_id'][m]])
    res = {}
    for l in (48, 52):
        mine, ref, eq = [], [], []
        a = list(d['arms']).index(f'S@{l}')
        for k, c in enumerate(A.FALSES):
            nt = A.nlr(d['rank_true'][m]); Rk = A.nlr(d[f'rank_{k}'][m]); mine.append(p1_recovery(d['row_id'][m], nt, Rk[:, a], Rk[:, 0]))
            Z = A.nlr(z[f'rank_{c}'][ix]); ref.append(p1_recovery(d['row_id'][m], A.nlr(z['rank_true'][ix]), Z[:, order.index(f'whole_tail@{l}')], Z[:, order.index('none')]))
            eq.append(float((d[f'rank_{k}'][m, a] == z[f'rank_{c}'][ix, order.index(f'whole_tail@{l}')]).mean()))
        res[f'L{l}'] = dict(mine=float(np.mean(mine)), item3_same_papers=float(np.mean(ref)), diff=float(np.mean(mine) - np.mean(ref)), eq_rank_share=float(np.mean(eq)),
                            tol=0.02, status='OK' if abs(np.mean(mine) - np.mean(ref)) <= 0.02 else 'WARN')
    res['reference'] = dict(item3_600=dict(L48=0.804, L52=0.988), published_1186=dict(L48=0.821, L52=0.995))
    return res


# ------------------------------------------------------------------ generation (secondary)
_A16 = {}
def a16():
    if 'm' not in _A16: _A16['m'] = A.load_mod(A.H / '14_groups/prereg16_a16.py', 'a16_frozen_for_e2ext')
    return _A16['m']


def compute_gen(C, u):
    torch = C.torch; G = a16(); sm = smp(); papers = sm[sm.shard == u[1]].paper_id.tolist(); hf = C.model._hf_model
    allp = sm.paper_id.tolist(); out = {k: [] for k in ('paper_id', 'arm', 'text', 'items', 'n_tail', 'dp_ok', 'dp_j', 'gen_ids')}; sc_rows = []
    for pid in papers:
        Lt, L0 = C.layout(pid, 'true'), C.layout(pid, 'false_0')
        n = tails_for(C, pid, 'false_0'); P0 = L0['ids']; ok = False
        for jg in range(1, 5):                                     # first false_j (j = 1..4) aligned with false_0 on the prompt tail
            L1 = C.layout(pid, A.FALSES[jg]); P1 = L1['ids']
            if n <= C.s11.common_suffix(P0, P1) and n <= len(P1) - 1 - max(L1['tpos']):
                if P0[-n:] != P1[-n:]: raise RuntimeError(f'GEN DONOR ALIGNMENT VIOLATED {pid}')
                ok = True; break
        rT, r1 = record(C, Lt['ids'], [len(Lt['ids']) - 1]), record(C, P1, [len(P1) - 1])
        vals = {}
        for l in (48, 56): vals[('blk', l)] = dict(T=rT['blk'][l][-n:], D=r1['blk'][l][-n:] if ok else None)
        for j in M_LAYERS: vals[('mlp', j)] = dict(T=rT['mlp'][j][-n:])
        arms = [a if (ok or not uses(a, 'D')) else dict(name=a['name']) for a in GEN_ARMS]
        hooks = run_batch(C, None, None, arms, n, vals, prefill_len=len(P0)); hs = []
        try:
            for mod, fn in hooks: hs.append(mod.register_forward_hook(fn))
            gens = G.generate(hf, C.tok, [P0] * len(arms), torch, bs=len(arms))
        finally:
            for h in hs: h.remove()
        gens = [G.generate(hf, C.tok, [Lt['ids']], torch, bs=1)[0]] + gens
        true = G.authors_of(C.P.loc[pid, 'authors']); ctrl = G.authors_of(C.P.loc[allp[(allp.index(pid) + 1) % len(allp)], 'authors'])
        for name, (gid, full, stop) in zip(['true'] + [a['name'] for a in GEN_ARMS], gens):
            txt = G.list_text(full); items = G.split_items(txt, 'F0'); s = G.score_gen(items, true, ctrl)
            out['paper_id'].append(pid); out['arm'].append(name); out['text'].append(full); out['items'].append(json.dumps(items)); out['n_tail'].append(n)
            out['dp_ok'].append(ok); out['dp_j'].append(jg if ok else -1); out['gen_ids'].append(json.dumps(gid)); sc_rows.append(s)
    d = {k: np.array(v) for k, v in out.items()}
    for key in ('first_sur_pos1', 'first_full_pos1', 'any_full', 'first_full', 'any_sur', 'n_items'): d[key] = np.array([s[key] for s in sc_rows])
    eq = [d['text'][i] == d['text'][i + 1] for i in range(0, len(d['arm']), len(GEN_ARMS) + 1)]
    return d, dict(check=dict(n_papers=len(papers), dp_dropped=int((~d['dp_ok'][::len(GEN_ARMS) + 1]).sum()), true_eq_false_text_share=float(np.mean(eq))))


# ------------------------------------------------------------------ freeze (folds) and fit (CPU)
def freeze(a=None, papers=None):
    import pandas as pd
    cfg = ROOT / 'config'; f = cfg / 'folds.parquet'
    if f.exists(): print('exists', f); return pd.read_parquet(f)
    B = A.Boot(nb=10); sm = smp() if papers is None else papers
    pids = sm.paper_id.to_numpy(); team = B.team.loc[list(pids)].to_numpy()
    def split(pp, tt, seed):
        u = np.unique(tt); rng = np.random.default_rng(seed); u = u[rng.permutation(len(u))]
        cnt = {x: int((tt == x).sum()) for x in u}; order = sorted(u, key=lambda x: -cnt[x])        # stable: ties keep permutation order
        fold, size = {}, [0, 0]
        for x in order: g = 0 if size[0] <= size[1] else 1; fold[x] = g; size[g] += cnt[x]
        return np.array([fold[x] for x in tt])
    fold = split(pids, team, SEED); sub = np.zeros(len(pids), int)
    for g in (0, 1): m = fold == g; sub[m] = split(pids[m], team[m], 351)
    partner = np.empty(len(pids), object)
    for g in (0, 1):
        ix = np.where(fold == g)[0]; ix = ix[np.argsort(pids[ix])]; o = ix[np.random.default_rng(SEED).permutation(len(ix))]
        for i in range(len(o)): partner[o[i]] = pids[o[(i + 1) % len(o)]]
    df = pd.DataFrame(dict(paper_id=pids, team=team, fold=fold, subfold=sub, shuffle_partner=partner))
    cfg.mkdir(parents=True, exist_ok=True); df.to_parquet(f, index=False)
    info = dict(created=time.strftime('%F %T'), n=len(df), fold_sizes=df.fold.value_counts().to_dict(), sub_sizes={f'{a}_{b}': int(v) for (a, b), v in df.groupby(['fold', 'subfold']).size().items()},
                teams_both_folds=int(df.groupby('team').fold.nunique().gt(1).sum()), sha256=sha(f), rule='addendum 35 section 5')
    (cfg / 'folds.json').write_text(json.dumps(info, indent=1, default=str)); print(json.dumps(info, default=str)); return df


def fit(a=None):
    """reduced-rank ridge maps per layer (addendum 35 section 5); sufficient statistics in float64."""
    import pandas as pd, torch
    torch.set_num_threads(int(os.environ.get('SLURM_CPUS_PER_TASK', '8')))
    F = pd.read_parquet(ROOT / 'config/folds.parquet').set_index('paper_id')
    have = [k for k in range(NSH) if fitf(k, 'idx.npz').exists() and out_path(('pass1', k)).exists()]
    DS, DO, IX = [], [], []
    for k in have:
        z = np.load(fitf(k, 'idx.npz')); DS.append(np.load(fitf(k, 'ds.npy'))); DO.append(np.load(fitf(k, 'do.npy')))
        IX.append(pd.DataFrame(dict(pid=z['pid'], ci=z['ci'], k=z['k'], rel=z['rel'])))
    ds = np.concatenate(DS); do = np.concatenate(DO); ix = pd.concat(IX, ignore_index=True); del DS, DO
    ix['fold'] = F.fold.reindex(ix.pid).to_numpy(); ix['sub'] = F.subfold.reindex(ix.pid).to_numpy()
    if ix.fold.isna().any(): raise RuntimeError('papers without fold')
    keep = ((ix.rel >= 1) | (ix.ci == 0)).to_numpy()
    key = {kk: i for i, kk in enumerate(zip(ix.pid, ix.ci, ix.k, ix.rel))}
    pmap = F.shuffle_partner.to_dict()
    part = np.array([key.get((pmap[p], c, kk, r), -1) for p, c, kk, r in zip(ix.pid, ix.ci, ix.k, ix.rel)])
    d = ds.shape[1]; nl = len(M_LAYERS); r = min(RANK, d)
    log('fit rows', len(ix), 'kept', int(keep.sum()), 'shuffled matched', int((keep & (part >= 0)).sum()), 'd', d, 'shards', len(have))
    def stats(rows, yrows):
        XtX = torch.zeros(d, d, dtype=torch.float64); XtY = torch.zeros(nl, d, d, dtype=torch.float64); YY = np.zeros(nl); N = 0
        for s in range(0, len(rows), 4096):
            X = torch.from_numpy(ds[rows[s:s + 4096]].astype(np.float64)); Y = torch.from_numpy(do[yrows[s:s + 4096]].astype(np.float64))
            XtX += X.T @ X; N += len(X)
            for j in range(nl): XtY[j] += X.T @ Y[:, j]; YY[j] += float((Y[:, j] ** 2).sum())
        return dict(XtX=XtX, XtY=XtY, YY=YY, N=N)
    S = {}
    for kind in ('real', 'shuf'):
        for f_ in (0, 1):
            for sb in (0, 1):
                m = keep & (ix.fold.to_numpy() == f_) & (ix['sub'].to_numpy() == sb)
                if kind == 'shuf': m &= part >= 0
                rows = np.where(m)[0]; S[(kind, f_, sb)] = stats(rows, rows if kind == 'real' else part[rows]); log('stats', kind, f_, sb, len(rows))
    def add(a_, b_): return dict(XtX=a_['XtX'] + b_['XtX'], XtY=a_['XtY'] + b_['XtY'], YY=a_['YY'] + b_['YY'], N=a_['N'] + b_['N'])
    def sse_terms(tr, te):
        """held-out SSE(lambda) per layer for full-rank ridge, from eigenbasis of the training X'X."""
        w, U = torch.linalg.eigh(tr['XtX']); w = w.clamp_min(0); A_ = U.T @ te['XtX'] @ U; mu = float(w.mean()); out = np.zeros((len(LAM_GRID), nl))
        for j in range(nl):
            Z = U.T @ tr['XtY'][j]; M2 = Z @ Z.T; q = ((U.T @ te['XtY'][j]) * Z).sum(1)
            for li, c in enumerate(LAM_GRID):
                D = 1.0 / (w + c * mu)
                out[li, j] = te['YY'][j] - 2 * float((D * q).sum()) + float((D[:, None] * A_ * D[None, :] * M2.T).sum())
        return out
    maps, rep = {}, []
    for kind in ('real', 'shuf'):
        for f_ in (0, 1):
            s0, s1 = S[(kind, f_, 0)], S[(kind, f_, 1)]
            cv = sse_terms(s0, s1) + sse_terms(s1, s0); li = cv.argmin(0)
            tr = add(s0, s1); te = add(S[(kind, 1 - f_, 0)], S[(kind, 1 - f_, 1)])
            w, U = torch.linalg.eigh(tr['XtX']); w = w.clamp_min(0); mu = float(w.mean())
            BV, VV = [], []
            for j in range(nl):
                lam = LAM_GRID[li[j]] * mu; D = 1.0 / (w + lam); Z = U.T @ tr['XtY'][j]; Bm = U @ (D[:, None] * Z)
                Ch = Z.T @ ((D * D * w)[:, None] * Z); ev, V = torch.linalg.eigh(Ch); V = V[:, -r:]
                BVj = Bm @ V; BV.append(BVj.float().numpy()); VV.append(V.float().numpy())
                sse = te['YY'][j] - 2 * float(((BVj.T @ te['XtY'][j]) * V.T).sum()) + float(((BVj.T @ te['XtX']) * BVj.T).sum())
                sse_tr = tr['YY'][j] - 2 * float(((BVj.T @ tr['XtY'][j]) * V.T).sum()) + float(((BVj.T @ tr['XtX']) * BVj.T).sum())
                rep.append(dict(kind=kind, train_fold=f_, layer=M_LAYERS[j], lam_c=LAM_GRID[li[j]], lam=lam, rank=r, n_train=tr['N'], n_apply=te['N'],
                                r2_train=1 - sse_tr / tr['YY'][j], r2_heldout_applyfold=1 - sse / te['YY'][j], cv_sse=cv[:, j].tolist()))
            maps[(kind, f_)] = (np.stack(BV), np.stack(VV))
    (ROOT / 'maps').mkdir(parents=True, exist_ok=True)
    for f_ in (0, 1):
        A.save_npz(ROOT / 'maps' / f'train{f_}.npz', dict(BV=maps[('real', f_)][0], V=maps[('real', f_)][1], BVs=maps[('shuf', f_)][0], Vs=maps[('shuf', f_)][1],
                   layers=np.array(M_LAYERS)), dict(created=time.strftime('%F %T'), rank=r, shards=have, folds_sha256=sha(ROOT / 'config/folds.parquet')))
    R_ = pd.DataFrame(rep); SUM.mkdir(parents=True, exist_ok=True); R_.to_csv(SUM / 'fit_report.csv', index=False)
    print(R_.drop(columns=['cv_sse']).to_string()); return R_


def load_maps(C):
    import pandas as pd
    if 'maps' in _SMP: return _SMP['maps']
    torch = C.torch; dev = next(C.model.layers[57].parameters()).device; out = {}
    F = pd.read_parquet(ROOT / 'config/folds.parquet'); out['fold'] = dict(zip(F.paper_id, F.fold.astype(int)))
    for f_ in (0, 1):
        z = np.load(ROOT / 'maps' / f'train{f_}.npz')
        out[f_] = {k: [torch.tensor(z[k][j], device=dev, dtype=torch.float32) for j in range(len(M_LAYERS))] for k in ('BV', 'V', 'BVs', 'Vs')}
    _SMP['maps'] = out; return out


# ------------------------------------------------------------------ work loops
def work(kind, shards, max_minutes, C=None):
    comp = {'pass1': lambda C, u: compute_pass(C, u, 'pass1'), 'pass2': lambda C, u: compute_pass(C, u, 'pass2'), 'gen': compute_gen}[kind]
    if kind == 'pass2' and not (ROOT / 'maps/train0.npz').exists(): raise RuntimeError('maps missing: run fit first')
    miss, C = A.work(units(kind, shards), out_path, comp, max_minutes, C=C, tiny=A.TINY, tag=f'e2ext_{kind}'); return miss, C


def trial(a):
    check_addendum(); t0 = time.time(); C = A.make_ctx(False); tl = time.time() - t0; log(f'model load {tl:.0f}s')
    res = dict(load_s=tl, shards=a.shards)
    for kind in ('pass1', 'gen'):
        t1 = time.time(); miss, C = work(kind, a.shards, a.max_minutes, C); res[f'{kind}_s'] = time.time() - t1; res[f'{kind}_missing'] = len(miss)
        for u in units(kind, a.shards):
            if out_path(u).exists(): res[f'{kind}_check_{u[1]}'] = json.loads(str(np.load(out_path(u))['meta'])).get('check')
    n1 = len(units('pass1', a.shards))
    p1 = res['pass1_s'] / n1 * NSH / 3600; gen = res['gen_s'] / n1 * NSH / 3600
    p2 = p1 * (6 + 5 * 5) / (6 + 5 * 24)                                  # row-forward scaling (1 true + 5 false + 5 x rows)
    nj = 2 + 1 + 1                                                         # model loads: pass1 x2, gen x1, pass2 x1
    res['projection_gpu_h'] = dict(pass1=p1, pass2=p2, gen=gen, loads=nj * tl / 3600, total=p1 + p2 + gen + nj * tl / 3600, threshold=5.0)
    LOGS.mkdir(parents=True, exist_ok=True); (ROOT / 'trial.json').write_text(json.dumps(res, indent=1, default=str)); print('TRIAL', json.dumps(res, default=str))


# ------------------------------------------------------------------ slurm chain
def sbatch(args, name):
    cmd = ['sbatch', '--parsable', '-J', name] + args
    for att in range(3):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            if r.returncode == 0 and r.stdout.strip(): jid = r.stdout.strip().split(';')[0]; log('submitted', name, jid); return jid
            log('sbatch error', r.stderr.strip())
        except Exception as ex: log('sbatch exception', repr(ex))
        time.sleep(20)
        q = subprocess.run(['squeue', '-u', os.environ.get('USER', 'zhang.zhiqi2'), '-h', '-n', name, '-o', '%i'], capture_output=True, text=True)
        if q.stdout.strip(): jid = q.stdout.split()[-1]; log('found after error', name, jid); return jid
    raise RuntimeError(f'sbatch failed: {name}')


def gpu_job(cmd, shards, minutes=52, dep=None, name=None):
    ex = []
    try:
        e = subprocess.run([str(Path.home() / 'conda-envs/jlens/bin/python'), str(A.H / 'killguard.py'), 'exclude', '--name', name or f'e2x_{cmd}', '--minutes', '60'],
                           capture_output=True, text=True, timeout=120).stdout.strip().splitlines()
        if e and e[-1].startswith('--exclude='): ex = [e[-1]]
    except Exception: pass
    args = ex + ([f'--dependency={dep}'] if dep else []) + [f'--export=ALL,CMD={cmd},SHARDS={shards},MAXMIN={minutes}', str(HERE / 'e2ext_gpu.sbatch')]
    return sbatch(args, name or f'e2x_{cmd}')


def cpu_job(cmd, extra='', dep=None, name=None):
    args = ([f'--dependency={dep}'] if dep else []) + [f'--export=ALL,CMD={cmd},EXTRA={extra}', str(HERE / 'e2ext_cpu.sbatch')]
    return sbatch(args, name or f'e2x_{cmd}')


def missing(kind): return [u[1] for u in units(kind) if not out_path(u).exists()]
def shard_str(ks): return '_'.join(str(k) for k in ks)      # '_' because sbatch --export splits on ','


def chunks(ks, nj):
    nj = max(1, min(nj, len(ks))); return [ks[i::nj] for i in range(nj)]


def launch(a):
    check_addendum(); jobs = {}
    m1 = missing('pass1'); mg = missing('gen'); ids = []
    for i, ch in enumerate(chunks(m1, 2)): ids.append(gpu_job('pass1', shard_str(ch), name=f'e2x_p1_{i}'))
    for i, ch in enumerate(chunks(mg, 2)): ids.append(gpu_job('gen', shard_str(ch), name=f'e2x_gen_{i}'))
    g = cpu_job('gate', '--stage p1 --round 1', dep='afterany:' + ':'.join(ids) if ids else None, name='e2x_gate1')
    jobs.update(gpu=ids, gate1=g); print('LAUNCH', json.dumps(jobs)); (ROOT / 'chain.json').write_text(json.dumps(dict(launch=jobs, at=time.strftime('%F %T')), indent=1))
    return jobs


def gate(a):
    """written rule (addendum 35 section 10): missing units -> resubmit only those (<= 4 rounds, then stop with exit 1);
    p1 complete -> fit (CPU) -> pass2 (GPU, afterok) -> gate p2; p2 complete -> analyze."""
    st, rd = a.stage, a.round; rec = ROOT / 'chain.json'; J = json.loads(rec.read_text()) if rec.exists() else {}
    if st == 'p1':
        m1, mg = missing('pass1'), missing('gen'); log('gate p1 round', rd, 'missing pass1', m1, 'gen', mg)
        if m1 or mg:
            if rd >= 4: print('GATE STOP: still missing after 4 rounds', m1, mg); sys.exit(1)
            ids = [gpu_job('pass1', shard_str(ch), name=f'e2x_p1r{rd}_{i}') for i, ch in enumerate(chunks(m1, 2))]
            if mg: ids.append(gpu_job('gen', shard_str(mg), name=f'e2x_genr{rd}'))
            g = cpu_job('gate', f'--stage p1 --round {rd + 1}', dep='afterany:' + ':'.join(ids), name=f'e2x_gate1r{rd + 1}')
            J[f'p1_round{rd}'] = dict(resubmit=ids, gate=g)
        else:
            f = cpu_job('fit', name='e2x_fit'); p = gpu_job('pass2', 'all', dep=f'afterok:{f}', name='e2x_p2')
            g = cpu_job('gate', '--stage p2 --round 1', dep=f'afterany:{p}', name='e2x_gate2'); J['p1_done'] = dict(fit=f, pass2=p, gate2=g)
    else:
        if not (ROOT / 'maps/train0.npz').exists(): print('GATE STOP: maps missing (fit failed?)'); sys.exit(1)
        m2, mg = missing('pass2'), missing('gen'); log('gate p2 round', rd, 'missing pass2', m2, 'gen', mg)
        if m2 or mg:
            if rd >= 4: print('GATE STOP: still missing after 4 rounds', m2, mg); sys.exit(1)
            ids = ([gpu_job('pass2', shard_str(m2), name=f'e2x_p2r{rd}')] if m2 else []) + ([gpu_job('gen', shard_str(mg), name=f'e2x_genr2{rd}')] if mg else [])
            g = cpu_job('gate', f'--stage p2 --round {rd + 1}', dep='afterany:' + ':'.join(ids), name=f'e2x_gate2r{rd + 1}')
            J[f'p2_round{rd}'] = dict(resubmit=ids, gate=g)
        else:
            J['analyze'] = cpu_job('analyze', name='e2x_analyze')
    rec.write_text(json.dumps(J, indent=1)); print('GATE', st, rd, json.dumps(J))
    try: A.write_daily(f'{time.strftime("%F %T")} e2ext gate {st} round {rd}: ' + json.dumps(J)[-300:])
    except Exception: pass


# ------------------------------------------------------------------ analysis
def load_pass(kind):
    import pandas as pd
    Z = [np.load(out_path(u)) for u in units(kind) if out_path(u).exists()]
    if not Z: return None
    nt = name_tokens(); out = []
    for z in Z:
        rid = z['row_id']; ctx = z['row_ctx']; dp = z['ctx_dp_ok'][ctx]          # [rows, 5]
        info = nt.reindex(rid); prim = ((info.author_index == 0) & (info.role == 'surname_first')).to_numpy()
        out.append(dict(z=z, rid=rid, pid=info.paper_id.to_numpy(), prim=prim, dp=dp))
    return out


def paper_tables(P, arms, field='lp'):
    """primary readout: per false title k, DataFrame paper x {T, F, arm...} of lp at the first author's surname-first token;
    dp arms NaN where the donor pair was dropped."""
    import pandas as pd
    res = {}
    for k in range(5):
        parts = []
        for x in P:
            z = x['z']; m = x['prim']; a = list(z['arms'])
            d = {'T': z['lp_true'][m], 'F': z[f'lp_{k}'][m, 0]}
            for nm in arms:
                v = z[f'lp_{k}'][m, a.index(nm)].astype(float).copy()
                if nm.startswith('dp:'): v[~x['dp'][m, k]] = np.nan
                d[nm] = v
            parts.append(pd.DataFrame(d, index=x['pid'][m]))
        res[k] = pd.concat(parts).groupby(level=0).mean()
    return res


def rec_boot(B, tabs, arm, pids_sel, base='F'):
    """R_bar (five-title mean of ratio-of-sums) point and bootstrap draws, papers pids_sel."""
    pts, bs = [], []
    for k in range(5):
        t = tabs[k].reindex(pids_sel); num = (t[arm] - t[base]).to_numpy(); den = (t['T'] - t[base]).to_numpy()
        e, b = B.ratio(t.index.to_numpy(), num, den); pts.append(e); bs.append(b)
    return float(np.mean(pts)), np.nanmean(bs, 0), pts


def p1_boot(B, P, arm, pids_sel):
    """secondary: P1 estimand (log10(1/rank), all name tokens, paper means first), five-title mean."""
    import pandas as pd
    pts, bs = [], []
    for k in range(5):
        parts = []
        for x in P:
            z = x['z']; a = list(z['arms']); nt = A.nlr(z['rank_true']); R = A.nlr(z[f'rank_{k}']); v = R[:, a.index(arm)]
            ok = np.ones(len(nt), bool) if not arm.startswith('dp:') else x['dp'][:, k]
            parts.append(pd.DataFrame({'p': x['pid'][ok], 'n': (v - R[:, 0])[ok], 'd': (nt - R[:, 0])[ok]}))
        df = pd.concat(parts).groupby('p').mean().reindex(pids_sel).dropna()
        e, b = B.ratio(df.index.to_numpy(), df.n.to_numpy(), df.d.to_numpy()); pts.append(e); bs.append(b)
    return float(np.mean(pts)), np.nanmean(bs, 0)


def md(df):
    try: return df.to_markdown(index=False)
    except Exception: return '```\n' + df.to_string(index=False) + '\n```'


def holm(ps, alpha=0.05):
    o = np.argsort(ps); m = len(ps); rej = np.zeros(m, bool); adj = np.zeros(m); run = 0.0
    for i, j in enumerate(o):
        run = max(run, min(1.0, (m - i) * ps[j])); adj[j] = run
    stop = False
    for i, j in enumerate(o):
        if not stop and ps[j] <= alpha / (m - i): rej[j] = True
        else: stop = True
    return rej, adj


def analyze(a=None):
    import pandas as pd
    if not A.TINY: check_addendum()
    B = A.Boot(); SUM.mkdir(parents=True, exist_ok=True)
    P1, P2 = load_pass('pass1'), load_pass('pass2')
    papers = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'recall_level']).set_index('paper_id')
    grp = B.meta.group_tight
    T1 = paper_tables(P1, N1[1:]); allp = T1[0].index.to_numpy()
    sel = {'target': allp[grp.reindex(allp).to_numpy() == 'target'], 'control': allp[grp.reindex(allp).to_numpy() == 'control'], 'all': allp}
    sel['target_R0'] = sel['target'][papers.recall_level.reindex(sel['target']).to_numpy() == 'R0']
    f = lambda e, b: f'{e:+.3f} [{B.ci(b)[0]:+.3f}, {B.ci(b)[1]:+.3f}]'
    rows, BT = [], {}
    for g_, ps in sel.items():
        for arm in N1[1:]:
            e, b, pts = rec_boot(B, T1, arm, ps); BT[('p1', arm, g_)] = (e, b)
            rows.append(dict(pass_='pass1', arm=arm, group=g_, R=e, lo=B.ci(b)[0], hi=B.ci(b)[1], rmin=min(pts), rmax=max(pts), n=len(ps)))
    T2 = None
    if P2:
        T2 = paper_tables(P2, N2[1:]); allp2 = T2[0].index.to_numpy()
        for g_, ps in sel.items():
            ps2 = np.intersect1d(ps, allp2)
            for arm in N2[1:]:
                e, b, pts = rec_boot(B, T2, arm, ps2); BT[('p2', arm, g_)] = (e, b)
                rows.append(dict(pass_='pass2', arm=arm, group=g_, R=e, lo=B.ci(b)[0], hi=B.ci(b)[1], rmin=min(pts), rmax=max(pts), n=len(ps2)))
    RT = pd.DataFrame(rows); RT.to_csv(SUM / 'recovery_primary.csv', index=False)
    # P1 estimand (secondary) for pass-1 arms, all + target
    p1rows = []
    for g_ in ('all', 'target'):
        for arm in N1[1:]:
            e, b = p1_boot(B, P1, arm, sel[g_]); p1rows.append(dict(arm=arm, group=g_, R_p1=e, lo=B.ci(b)[0], hi=B.ci(b)[1]))
    PT = pd.DataFrame(p1rows); PT.to_csv(SUM / 'recovery_p1estimand.csv', index=False)
    # ---- decision rules (target)
    tg = 'target'; V = {}
    eM1, bM1 = BT[('p1', 'M', tg)]; eS56, bS56 = BT[('p1', 'S@56', tg)]
    q3a_e = eM1 - BT[('p1', 'dp:M', tg)][0]; q3a_b = bM1 - BT[('p1', 'dp:M', tg)][1]
    q3b_e = eS56 - BT[('p1', 'dp:S@56', tg)][0]; q3b_b = bS56 - BT[('p1', 'dp:S@56', tg)][1]
    q2_e = BT[('p1', 'SM@56', tg)][0] - BT[('p1', 'dp:SM@56', tg)][0]; q2_b = BT[('p1', 'SM@56', tg)][1] - BT[('p1', 'dp:SM@56', tg)][1]
    if T2 is not None:
        eG, bG = BT[('p2', 'G', tg)]; eM, bM = BT[('p2', 'M', tg)]
        with np.errstate(invalid='ignore', divide='ignore'): qb = bG / bM
        qe = eG / eM; qlo, qhi = B.ci(qb); bb = qb[np.isfinite(qb)]
        p_q1 = float(min(1.0, 2 * (bb < 0.4).mean(), 2 * (bb > 0.45).mean())) if len(bb) else np.nan
        p_q1 = max(p_q1, 1 / len(bb)) if len(bb) else np.nan
    else: eG = eM = qe = qlo = qhi = p_q1 = np.nan; bG = bM = qb = np.full(B.nb, np.nan)
    ps = np.array([p_q1, B.p(q3a_b), B.p(q3b_b)]); rej, adj = holm(np.nan_to_num(ps, nan=1.0))
    pre_ok = bool(np.isfinite(eM) and B.ci(bM)[0] >= 0.2)
    if not pre_ok: q1 = 'precondition failed: the late-MLP outputs alone are not sufficient (R_M CI lower < 0.2); R_G/R_M not interpreted'
    elif qe >= 0.6 and qlo >= 0.4: q1 = 'knowledge already in the name-position state; the late MLPs write it' if rej[0] else 'shared / not decided (unadjusted rule met for "state", not after Holm)'
    elif qe <= 0.3 and qhi <= 0.45: q1 = 'the late MLPs add paper-specific knowledge (lookup)' if rej[0] else 'shared / not decided (unadjusted rule met for "lookup", not after Holm)'
    else: q1 = 'shared / not decided'
    spec_a = bool(q3a_e >= 0.05 and rej[1]); spec_b = bool(q3b_e >= 0.05 and rej[2])
    rand_flag = [arm for arm in ('rand:S@56', 'rand:M') if B.ci(BT[('p1', arm, tg)][1])[0] > 0.05]
    nonspec = (not spec_a) or (not spec_b) or bool(rand_flag)
    q2 = bool(q2_e >= 0.05 and B.ci(q2_b)[0] > 0)
    # Q4 and group contrasts
    def tcv(tabs, arm):
        v = np.nanmean([(tabs[k][arm] - tabs[k]['F']).reindex(allp).to_numpy() for k in range(5)], 0); return B.tc(allp, v)
    gc = []
    for nm, tabs, arm in (('lp_M - lp_F', T1, 'M'), ('lp_SM@56 - lp_F', T1, 'SM@56')) + ((('lp_G - lp_F', T2, 'G'),) if T2 is not None else ()):
        e, b, nb = tcv(tabs, arm); gc.append(dict(quantity=nm, tc=e, lo=B.ci(b)[0], hi=B.ci(b)[1], bins=nb))
    GC = pd.DataFrame(gc); GC.to_csv(SUM / 'group_contrast.csv', index=False)
    q4 = GC.set_index('quantity').loc['lp_G - lp_F'] if T2 is not None else None
    # late-MLPs-not-needed pattern
    lmnn = (not pre_ok) and all(abs(BT[('p1', f'SM@{l}', tg)][0] - BT[('p1', f'S@{l}', tg)][0]) < 0.05 for l in S_LAYERS)
    V = dict(Q1=dict(ratio=qe, lo=qlo, hi=qhi, R_G=eG, R_G_ci=B.ci(bG), R_M=eM, R_M_ci=B.ci(bM), precondition_RM_lo_ge_0_2=pre_ok, p=ps[0], p_holm=adj[0], holm_reject=bool(rej[0]), verdict=q1,
                     share_SM56_over_S56=BT[('p1', 'SM@56', tg)][0] / eS56),
             Q2=dict(diff=q2_e, ci=B.ci(q2_b), verdict='the swapped state helps even with the late MLPs frozen' if q2 else 'not shown'),
             Q3a=dict(diff=q3a_e, ci=B.ci(q3a_b), p=ps[1], p_holm=adj[1], specific=spec_a), Q3b=dict(diff=q3b_e, ci=B.ci(q3b_b), p=ps[2], p_holm=adj[2], specific=spec_b),
             Q4=(dict(tc=float(q4.tc), ci=(float(q4.lo), float(q4.hi)), verdict='larger for recognised papers' if q4.lo > 0 else 'not shown') if q4 is not None else None),
             nonspecific_flag=dict(flag=nonspec, random_controls_above_delta=rand_flag), late_mlps_not_needed_pattern=bool(lmnn), delta=0.05, n_target=len(sel['target']))
    (SUM / 'verdict.json').write_text(json.dumps(V, indent=1, default=float))
    # DLA (descriptive)
    dl = []
    for P_, nm in ((P1, 'M (o_T - o_F)'), (P2, 'G (M_hat ds)')):
        if not P_: continue
        D = np.concatenate([x['z']['dla'] for x in P_]); cp = np.concatenate([x['z']['ctx_pid'] for x in P_]); ok = np.isfinite(D[:, 0, 0])
        for g_ in ('target', 'control'):
            m = ok & (grp.reindex(cp).to_numpy() == g_)
            for jj, j in enumerate(M_LAYERS): dl.append(dict(delta=nm, group=g_, layer=j, dla_mean=float(np.nanmean(D[m, :, jj])), n=int(m.sum())))
    DL = pd.DataFrame(dl); DL.to_csv(SUM / 'dla.csv', index=False)
    # generation (descriptive)
    GZ = [np.load(out_path(u)) for u in units('gen') if out_path(u).exists()]; GN = None
    if GZ:
        gd = pd.concat([pd.DataFrame({k: z[k] for k in ('paper_id', 'arm', 'first_sur_pos1', 'first_full_pos1', 'any_full', 'dp_ok')}) for z in GZ])
        gr = []
        for g_ in ('target', 'control'):
            for arm, x in gd.groupby('arm', sort=False):
                x = x[grp.reindex(x.paper_id).to_numpy() == g_]
                if arm == 'dp:S@56': x = x[x.dp_ok]
                for oc in ('first_sur_pos1', 'first_full_pos1', 'any_full'):
                    e, b = B.mean(x.paper_id.to_numpy(), x[oc].astype(float).to_numpy()); gr.append(dict(group=g_, arm=arm, outcome=oc, rate=e, lo=B.ci(b)[0], hi=B.ci(b)[1], n=len(x)))
        GN = pd.DataFrame(gr); GN.to_csv(SUM / 'generation.csv', index=False)
    FR = pd.read_csv(SUM / 'fit_report.csv') if (SUM / 'fit_report.csv').exists() else None
    checks = {kind: [json.loads(str(x['z']['meta'])).get('check', {}) for x in (P_ or [])] for kind, P_ in (('pass1', P1), ('pass2', P2))}
    # pass1 M vs pass2 M parity
    par_m = (BT[('p2', 'M', tg)][0] - eM1) if T2 is not None else np.nan
    # ---- report
    L = ['# E2-ext (addendum 35) — state vs late-MLP lookup', '',
         f'Pre-registered (addendum 35, locked, sha256 {sha(ADDENDUM)[:12]}…). 600-paper a18b sample; pass 1 {len(P1)}/24 shards, pass 2 {len(P2 or [])}/24, generation {len(GZ)}/24. '
         'Primary readout: lp of the first author\'s surname-first token; recovery R = Σ(lp_arm − lp_F)/Σ(lp_T − lp_F) per false title, five-title mean; author-team bootstrap 2,000 draws (paired).', '',
         '## Decision (recognised = target papers)', '',
         f'- Precondition R̄_M (pass 2) = {f(eM, bM)}; CI lower ≥ 0.2: **{pre_ok}**',
         f'- **Q1 (primary)** R̄_G / R̄_M = {qe:+.3f} [{qlo:+.3f}, {qhi:+.3f}] (R̄_G {f(eG, bG)}); p {ps[0]:.4f}, Holm p {adj[0]:.4f} → **{q1}**',
         f'- Q3a R̄_M − R̄_dp:M = {f(q3a_e, q3a_b)}, Holm p {adj[1]:.4f} → specific: **{spec_a}**',
         f'- Q3b R̄_S@56 − R̄_dp:S@56 = {f(q3b_e, q3b_b)}, Holm p {adj[2]:.4f} → specific: **{spec_b}**',
         f'- Q2 (auxiliary) R̄_SM@56 − R̄_dp:SM@56 = {f(q2_e, q2_b)} → {V["Q2"]["verdict"]}',
         f'- Q4 (secondary) T − C of lp_G − lp_F: ' + (f'{V["Q4"]["tc"]:+.3f} [{V["Q4"]["ci"][0]:+.3f}, {V["Q4"]["ci"][1]:+.3f}] → {V["Q4"]["verdict"]}' if V['Q4'] else 'n/a'),
         f'- Non-specific flag: {nonspec} (random controls with CI lower > δ: {rand_flag or "none"}); late-MLPs-not-needed pattern: {lmnn}',
         f'- Share R̄_SM@56 / R̄_S@56 = {V["Q1"]["share_SM56_over_S56"]:.3f}', '',
         '## Recovery by arm (primary lp readout; five-title mean, [95% CI], min/max over titles)', '', '| pass | arm | target | control | all | target R0-only |', '|---|---|---|---|---|---|']
    for (ps_, arm), x in RT.groupby(['pass_', 'arm'], sort=False):
        c = {r.group: f'{r.R:+.3f} [{r.lo:+.3f}, {r.hi:+.3f}]' for r in x.itertuples()}
        L.append(f'| {ps_} | {arm} | {c.get("target")} | {c.get("control")} | {c.get("all")} | {c.get("target_R0")} |')
    L += ['', '## P1 estimand (log10(1/rank), all name tokens; secondary, comparable with item 3 / slides 94–97)', '', '| arm | all | target |', '|---|---|---|']
    for arm, x in PT.groupby('arm', sort=False):
        c = {r.group: f'{r.R_p1:+.3f} [{r.lo:+.3f}, {r.hi:+.3f}]' for r in x.itertuples()}; L.append(f'| {arm} | {c.get("all")} | {c.get("target")} |')
    L += ['', '## Target − control within citation bins (secondary)', '', md(GC) if len(GC) else '', '']
    if FR is not None: L += ['## G fit (held-out R² on the application fold)', '', md(FR.drop(columns=['cv_sse'])), '']
    if len(DL): L += ['## Direct logit attribution at the surname-first position (descriptive)', '', md(DL), '']
    if GN is not None: L += ['## Generation, false_0, prompt-tail patch (secondary, descriptive)', '', md(GN), '']
    st = {k: pd.Series([c.get('beta0', {}).get('status') for c in v]).value_counts().to_dict() for k, v in checks.items()}
    st2 = {k: pd.Series([c.get('none_vs_batch1', {}).get('status') for c in v]).value_counts().to_dict() for k, v in checks.items()}
    par = [c.get('parity_item3') for c in checks['pass1'] if c.get('parity_item3')]
    L += ['## Checks (WARN only)', '', f'- beta0 = none: {st}; none vs batch-1 false: {st2}',
          f'- dp pairs dropped: {sum(c.get("dp_dropped", 0) for c in checks["pass1"])} of {sum(c.get("dp_pairs", 0) for c in checks["pass1"])}',
          f'- pass-2 M − pass-1 M (target): {par_m:+.4f} (tol 0.02) → {"OK" if abs(par_m) <= 0.02 else "WARN"}' if np.isfinite(par_m) else '- pass-2 M parity: n/a']
    s48 = p1_boot(B, P1, 'S@48', sel['all'])[0]; s52 = p1_boot(B, P1, 'S@52', sel['all'])[0]
    L += [f'- put-back parity (P1 estimand, all papers): S@48 {s48:.3f} vs item 3 600-paper 0.804 (published 1,186: 0.821); S@52 {s52:.3f} vs 0.988 (0.995); '
          f'per-shard parity statuses: {pd.Series([p.get("L48", {}).get("status") for p in par]).value_counts().to_dict()} / {pd.Series([p.get("L52", {}).get("status") for p in par]).value_counts().to_dict()}']
    (SUM / 'e2ext_report.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L)); return V


# ------------------------------------------------------------------ tiny test
def tiny(a):
    global ROOT, SUM
    import pandas as pd
    A.TINY = True; root = Path(a.root); ROOT = root / 'raw'; SUM = root / 'summary'; ok = {}; nums = {}
    C = A.make_ctx(tiny=True); sm = A.sample(); _SMP['m'] = pd.concat([sm[sm.shard == k].head(2) for k in range(NSH)])
    freeze(papers=_SMP['m'])
    ns = argparse.Namespace(shards='all', max_minutes=600)
    miss, C = work('pass1', 'all', 600, C); ok['pass1 all units written'] = not miss
    z = np.load(out_path(('pass1', 0))); ib = N1.index('beta0')
    d0 = max(float(np.abs(z[f'lp_{k}'][:, ib] - z[f'lp_{k}'][:, 0]).max()) for k in range(5))
    d1 = max(float(np.abs(z[f'lp_{k}'][:, 0] - z[f'lpF1_{k}']).max()) for k in range(5))
    nums['(i) beta0 vs none max|dlp|'] = d0; nums['(i) none vs plain false max|dlp|'] = d1
    ok['(i) beta0 reproduces base'] = d0 <= 1e-4 and d1 <= 1e-4
    # (ii)-(iv): explicit configurations on one context
    torch = C.torch; pid = _SMP['m'][_SMP['m'].shard == 0].paper_id.iloc[0]; ci = 0; ai, rids, name = C.ctx[pid][ci]; Lt = C.layout(pid, 'true')
    gold = torch.tensor(name); T = Lt['ids'] + name[:-1]; recT = record(C, T, [len(Lt['ids']) - 1 + j for j in range(len(name))])
    recF = {c: record(C, C.layout(pid, c)['ids'] + name[:-1], [len(C.layout(pid, c)['ids']) - 1 + j for j in range(len(name))]) for c in A.FALSES}
    worst = {'ii': 0.0, 'iii': 0.0, 'iv': 0.0}
    for k, c in enumerate(A.FALSES):
        Lf = C.layout(pid, c); F = Lf['ids'] + name[:-1]; posF = [len(Lf['ids']) - 1 + j for j in range(len(name))]
        n = tails_for(C, pid, c) + len(name) - 1; okd, jd = dp_alignment(C, pid, name, k, n); vals = context_values(C, pid, ci, recT, recF, k, n, len(F), okd, jd)
        arms = [dict(name='none'), dict(name='SM_noswap56', blk={56: 'SELF'}, mlp=_mall('C')), dict(name='SM_noswap40', blk={40: 'SELF'}, mlp=_mall('C')),
                dict(name='M_self', mlp=_mall('SELF')), dict(name='M', mlp=_mall('T')), dict(name='G_oracle', mlp=_mall('O'))]
        lg = run_batch(C, F, posF, arms, n, vals); lp = [score(C, lg[i], gold)[1] for i in range(len(arms))]
        worst['ii'] = max(worst['ii'], float(np.abs(lp[1] - lp[0]).max()), float(np.abs(lp[2] - lp[0]).max()))
        worst['iii'] = max(worst['iii'], float(np.abs(lp[3] - lp[0]).max())); worst['iv'] = max(worst['iv'], float(np.abs(lp[5] - lp[4]).max()))
    nums.update({f'({k}) max|dlp|': v for k, v in worst.items()})
    ok['(ii) S-frozen-M with no state swap reproduces the false run'] = worst['ii'] <= 1e-4
    ok['(iii) M with donor = self reproduces base'] = worst['iii'] <= 1e-4
    ok['(iv) G with oracle delta-o reproduces M'] = worst['iv'] <= 1e-4
    # (v) donor alignment over all tiny units (hard check raised inside compute if violated) + dropped count
    dps = np.concatenate([np.load(out_path(u))['ctx_dp_ok'].ravel() for u in units('pass1')])
    nums['(v) dp pairs used / dropped'] = (int(dps.sum()), int((~dps).sum())); ok['(v) different-paper donor positions align (no violation raised)'] = True
    ok['M changes lp (hooks bite)'] = bool(np.abs(z['lp_0'][:, N1.index('M')] - z['lp_0'][:, 0]).max() > 1e-6)
    try: fit(); ok['fit ran'] = (ROOT / 'maps/train1.npz').exists()
    except Exception: import traceback; traceback.print_exc(); ok['fit ran'] = False
    miss, C = work('pass2', 'all', 600, C); ok['pass2 all units written'] = not miss
    z2 = np.load(out_path(('pass2', 0)))
    nums['pass2 beta0_G vs none max|dlp|'] = max(float(np.abs(z2[f'lp_{k}'][:, N2.index('beta0_G')] - z2[f'lp_{k}'][:, 0]).max()) for k in range(5))
    nums['pass2 M vs pass1 M max|dlp|'] = max(float(np.abs(z2[f'lp_{k}'][:, N2.index('M')] - z[f'lp_{k}'][:, N1.index('M')]).max()) for k in range(5))
    ok['pass2 beta0_G = none'] = nums['pass2 beta0_G vs none max|dlp|'] <= 1e-4; ok['pass2 M = pass1 M'] = nums['pass2 M vs pass1 M max|dlp|'] <= 1e-4
    miss, C = work('gen', '0-2', 600, C); ok['gen units written'] = not miss
    g = np.load(out_path(('gen', 0))); fa = [i for i, x in enumerate(g['arm']) if x == 'false']
    ok['gen arms complete'] = len(g['arm']) == len(_SMP['m'][_SMP['m'].shard == 0]) * (len(GEN_ARMS) + 1)
    mt = out_path(('pass1', 0)).stat().st_mtime; work('pass1', 'all', 600, C); ok['skip-if-done'] = out_path(('pass1', 0)).stat().st_mtime == mt
    try: analyze(); ok['analysis ran'] = (SUM / 'e2ext_report.md').exists()
    except Exception: import traceback; traceback.print_exc(); ok['analysis ran'] = False
    for k, v in nums.items(): print('E2EXT TINY NUM', k, v, flush=True)
    for k, v in ok.items(): print('E2EXT TINY CHECK', 'PASS' if v else 'FAIL', k, flush=True)
    r = all(ok.values()); print('E2EXT TINY', 'PASS' if r else 'FAIL', flush=True)
    (root / 'tiny_result.json').write_text(json.dumps(dict(ok=ok, nums=nums, result=r), indent=1, default=str)); return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['freeze', 'pass1', 'fit', 'pass2', 'gen', 'trial', 'gate', 'launch', 'analyze', 'tiny', 'remaining'])
    ap.add_argument('--shards'); ap.add_argument('--max-minutes', type=float, default=50); ap.add_argument('--root')
    ap.add_argument('--stage', default='p1'); ap.add_argument('--round', type=int, default=1)
    a = ap.parse_args()
    if a.cmd == 'tiny': sys.exit(0 if tiny(a) else 1)
    if a.cmd == 'remaining':
        for k in ('pass1', 'pass2', 'gen'): print(k, 'missing', missing(k))
        return
    if a.cmd == 'freeze': freeze(a); return
    check_addendum()
    if a.cmd in ('pass1', 'pass2', 'gen'): work(a.cmd, a.shards, a.max_minutes); return
    {'fit': fit, 'trial': trial, 'gate': gate, 'launch': launch, 'analyze': analyze}[a.cmd](a)


if __name__ == '__main__':
    main()
