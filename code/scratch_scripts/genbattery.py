"""Stage 13 generation battery G1-G6 (EXPLORATORY, post hoc, not pre-registered; new file 2026-12-02).

Question: how is the author answer generated and at which gate does it fail? Contrast P0 (last prompt token -> A1 first token;
the title barely matters there) with PS (position predicting the A1 surname-first token after the true given name / initials;
the title matters a lot there). Reading rules: 381_stage13/summary_genbattery/decision_rules_written_before_data.md
(written before any data). Sample = a18b 600 papers (24 shards x 25). Chain = prompt + A1 + ',' (+ A2 first token as gold).
Conditions true / delete / false_0. Readout = Stage 10/11 'final' (block 63 -> model.unembed), ranks = 1 + # strictly greater.

Experiments (units (exp, shard) -> raw/genbattery/<exp>/shard_XXX.npz; skip if exists; checks WARN only):
  g1   one forward per paper x condition with hooks: logit lens + Jacobian lens 'public' at all 64 layers (G1); attention mass
       of P0 / PS / P2 queries at L40-L63 (G3a); DLA of every attention block / MLP / embedding + per-head DLA L40-L63 (G4a);
       L57-L61 down_proj inputs at P0 / PS -> neuron DLA (G6); per-shard sums of L56-L63 attention / MLP outputs (G4b means)
  g2   per-position put-back true -> false_0 at one layer, variants tail / prompt / names (G2)
  g3b  attention-edge blocking from layer l in true and false_0 runs (G3b)
  g4b  single-position mean ablation of each L56-L63 MLP / attention at P0 or PS, true and false_0 (G4b; needs g1 means)
  g5   forced first token (true / top competitor) + greedy continuation (G5)
  g6x  G6 neuron recording on extra cohort papers (same full first-author name pairs + same-surname other-person papers)
Commands: prep (CPU: g6x paper list) | run --exps g1,g2 --shards S [--trial] | remaining | tiny --root DIR
"""
import argparse, json, os, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A

ROOT = Path(os.environ.get('GB_ROOT', A.R13 / 'raw/genbattery'))
NSH = 24
NL = 64; ATT_L = list(range(40, 64)); NEU_L = [57, 58, 59, 60, 61]; ABL_L = list(range(56, 64))
G2_L = [32, 40, 44, 48, 52, 56, 60]; G2_V = ['tail', 'prompt', 'names']
G3_L = [40, 48, 52, 56]; G3_K = ['P0<-title', 'PS<-title', 'P2<-title', 'names<-title', 'PS<-prevnames']
COND3 = ['true', 'delete', 'false_0']
CATS = ['pos0', 'title', 'question', 'colon', 'name_prev', 'self']
COMMA = 11; G5_MAXNEW = 16
LENS = A.J / 'public_neuronpedia/qwen3-32b/jlens/Salesforce-wikitext/Qwen3-32B_jacobian_lens.pt'
TINY_NEU = None


def log(*x): A.log('genbattery', *x)


def out_path(u):
    e, k = u
    return ROOT / e / f'shard_{k:03d}.npz'


_SMP = {}
def papers_of(exp, k, C=None):
    if exp == 'g6x':
        import pandas as pd
        f = ROOT / 'config/g6x_papers.parquet'
        if 'x' not in _SMP: _SMP['x'] = pd.read_parquet(f)
        x = _SMP['x']; return x[x.shard == k].paper_id.tolist()
    if 'm' not in _SMP: _SMP['m'] = A.sample()
    s = _SMP['m']; p = s[s.shard == k].paper_id.tolist()
    return p


def n_shards(exp):
    if exp == 'g6x':
        import pandas as pd
        return int(pd.read_parquet(ROOT / 'config/g6x_papers.parquet').shard.max()) + 1
    return NSH


# ------------------------------------------------------------------ setup helpers
def setup(C):
    """adds delete prompts, lens, weights shortcuts to the context (once)."""
    if getattr(C, '_gb', False): return
    torch = C.torch; m = C.model
    C.prompts['delete'] = C.s10.condition_prompts(A.R10, C.papers, 'delete')[0]
    dev = m._lm_head.weight.device
    C.WU = m._lm_head.weight; C.gam = m._final_norm.weight.float()
    C.eps = float(getattr(m._final_norm, 'variance_epsilon', getattr(m._final_norm, 'eps', 1e-6)))
    if C.tiny:
        g = torch.Generator().manual_seed(1); d = m.d_model
        C.J = {l: (torch.eye(d) + 0.05 * torch.randn(d, d, generator=g)).half() for l in range(NL - 1)}
    else:
        import jlens
        Ls = jlens.JacobianLens.load(str(LENS))
        C.J = {l: Ls.jacobians[l].half().to(A.s11().s10.layer_device(m, l)) for l in range(NL) if l in Ls.jacobians}   # public lens has L0-L62; L63 = identity (= logit lens)
        del Ls
    C.cfg = m._hf_model.config.get_text_config()
    C.H = C.cfg.num_attention_heads; C.KV = C.cfg.num_key_value_heads
    C.hd = getattr(C.cfg, 'head_dim', None) or C.cfg.hidden_size // C.H
    C._gb = True


def chain(C, pid, cond):
    """ids (input, without the last gold), positions dict, golds dict, layout info."""
    ctx = C.ctx[pid]
    if not ctx or ctx[0][0] != 0: return None
    a1 = ctx[0][2]; roles = [C.role[r] for r in ctx[0][1]]
    if 'surname_first' not in roles: return None
    sfi = roles.index('surname_first')
    if sfi < 1: return None
    a2 = ctx[1][2][0] if len(ctx) > 1 and ctx[1][0] == 1 else None
    if cond == 'delete':
        ids = list(C.prompts['delete'][pid][1]); tpos = []
    else:
        L = C.layout(pid, cond); ids = list(L['ids']); tpos = list(L['tpos'])
    lp = len(ids)
    ext = list(a1) + ([COMMA] if a2 is not None else [])
    pos = dict(P0=lp - 1, PS=lp - 1 + sfi, P2=(lp + len(a1)) if a2 is not None else -1)
    gold = dict(P0=a1[0], PS=a1[sfi], P2=a2 if a2 is not None else -1)
    return dict(ids=ids + ext, lp=lp, ext=ext, pos=pos, gold=gold, tpos=tpos, sfi=sfi, a1=list(a1))


POS = ['P0', 'PS', 'P2']


def readout(C, h, gold):
    """h [n, d] residual(s) -> (rank, logprob) of gold [n] under model.unembed (Stage 10 rule)."""
    torch = C.torch
    lg = C.model.unembed(h.float()).float(); g = gold.to(lg.device)
    gv = lg.gather(-1, g[:, None]); rk = ((lg > gv).sum(-1) + 1)
    lp = gv[:, 0] - torch.logsumexp(lg, -1)
    return rk.cpu().numpy(), lp.cpu().numpy()


def rope(x, cos, sin):
    x1, x2 = x[..., : x.shape[-1] // 2], x[..., x.shape[-1] // 2:]
    return x * cos + C_rot(x1, x2) * sin


def C_rot(x1, x2):
    import torch
    return torch.cat((-x2, x1), dim=-1)


# ------------------------------------------------------------------ g1 (G1 + G3a + G4a + G6 recording)
def g1_one(C, ch, light=False):
    """one batch-1 forward with all hooks; returns dict of per-position arrays."""
    torch = C.torch; m = C.model
    P = [ch['pos'][p] for p in POS]; Pv = [p for p in P if p >= 0]; npos = len(Pv)
    gold = torch.tensor([ch['gold'][p] for p in POS if ch['pos'][p] >= 0], device=m.input_device)
    dev_u = C.WU.device
    U = C.WU[gold.to(dev_u)].float() * C.gam.to(dev_u)[None]                 # [npos, d] gamma * W_U[gold]
    rec = {'attn': {}, 'mlp': {}, 'head': {}, 'neu': {}, 'mass': {}, 'attn_raw': {}, 'mlp_raw': {}, 'chk_z': []}
    T = len(ch['ids']); tset = set(ch['tpos']); lp = ch['lp']
    # category index per key position for each query
    catm = np.zeros((npos, len(CATS), T), bool)
    for qi, q in enumerate(Pv):
        for j in range(q + 1):
            if j == q: c = 'self'
            elif j == 0: c = 'pos0'
            elif j in tset: c = 'title'
            elif j == lp - 1: c = 'colon'
            elif j < lp: c = 'question'
            else: c = 'name_prev'
            catm[qi, CATS.index(c), j] = True
    hooks = []; pre = []
    Pt = torch.tensor(Pv, device=m.input_device)
    layers = [] if light else list(range(NL))
    for l in layers:
        lay = m.layers[l]
        def ha(mod, i_, o, l=l):
            t = o if torch.is_tensor(o) else o[0]
            v = t[0, Pt.to(t.device)].float(); rec['attn'][l] = (v * U.to(v.device)).sum(-1)
            if l in ABL_L: rec['attn_raw'][l] = v.detach().clone()
        def hm(mod, i_, o, l=l):
            t = o if torch.is_tensor(o) else o[0]
            v = t[0, Pt.to(t.device)].float(); rec['mlp'][l] = (v * U.to(v.device)).sum(-1)
            if l in ABL_L: rec['mlp_raw'][l] = v.detach().clone()
        hooks += [(lay.self_attn, ha), (lay.mlp, hm)]
    def he(mod, i_, o):
        rec['emb'] = (o[0, Pt.to(o.device)].float() * U.to(o.device)).sum(-1)
    if not light: hooks.append((m._embed_tokens, he))
    if not light:
        for l in ATT_L:
            at = m.layers[l].self_attn
            Wo_u = (U.to(at.o_proj.weight.device) @ at.o_proj.weight.float())          # [npos, H*hd]
            def hz(mod, args, l=l, Wo_u=Wo_u):
                z = args[0][0, Pt.to(args[0].device)].float()                         # [npos, H*hd]
                rec['head'][l] = (z * Wo_u).view(npos, C.H, C.hd).sum(-1)
                if l in rec.get('_zref', {}):
                    zr = rec['_zref'].pop(l); rec['chk_z'].append(float((zr - z).norm() / (z.norm() + 1e-8)))
            pre.append(at.o_proj.register_forward_pre_hook(hz))
            def hq(mod, args, kwargs, l=l):
                hs = kwargs.get('hidden_states', args[0] if args else None); cos, sin = kwargs['position_embeddings']
                B_, T_, _ = hs.shape; H, KV, hd = C.H, C.KV, C.hd
                q = mod.q_norm(mod.q_proj(hs[:, Pt.to(hs.device)]).view(B_, npos, H, hd)).transpose(1, 2).float()
                k = mod.k_norm(mod.k_proj(hs).view(B_, T_, KV, hd)).transpose(1, 2).float()
                cq, sq = cos[:, Pt.to(cos.device)][:, None].float(), sin[:, Pt.to(sin.device)][:, None].float()
                ck, sk = cos[:, None].float(), sin[:, None].float()
                q = rope(q, cq, sq); k = rope(k, ck, sk)
                k = k.repeat_interleave(H // KV, dim=1)
                sc = (q @ k.transpose(-1, -2)) * mod.scaling                        # [1, H, npos, T]
                ar = torch.arange(T_, device=sc.device)
                msk = ar[None, :] > Pt.to(sc.device)[:, None]
                sc = sc.masked_fill(msk[None, None], float('-inf')); pr = torch.softmax(sc, -1)[0]   # [H, npos, T]
                cm = torch.tensor(catm, device=pr.device, dtype=pr.dtype)                     # [npos, ncat, T]
                rec['mass'][l] = torch.einsum('hqt,qct->hqc', pr, cm)
                if l in (48, 56):                                                     # self-check vs the real attention output
                    v = mod.v_proj(hs).view(B_, T_, KV, hd).transpose(1, 2).float().repeat_interleave(H // KV, dim=1)[0]
                    zq = torch.einsum('hqt,htd->qhd', pr, v).reshape(npos, H * hd)
                    rec.setdefault('_zref', {})[l] = zq
                return None
            pre.append(at.register_forward_pre_hook(hq, with_kwargs=True))
    for l in NEU_L:
        dp = m.layers[l].mlp.down_proj
        Wd_u = U.to(dp.weight.device) @ dp.weight.float()                               # [npos, I]
        def hn(mod, args, l=l, Wd_u=Wd_u):
            a = args[0][0, Pt.to(args[0].device)].float()
            rec['neu'][l] = (a[:2].half().cpu(), (a * Wd_u)[:2].cpu())                # P0, PS only
        pre.append(dp.register_forward_pre_hook(hn))
    try:
        lg, acts = A.final_logits(C, ch['ids'], Pv, hooks=hooks, record_layers=list(range(NL)) if not light else [63])
    finally:
        for h in pre: h.remove()
    lg = lg[0]
    gv = lg.gather(-1, gold.to(lg.device)[:, None])[:, 0]
    rk_f = ((lg > gv[:, None]).sum(-1) + 1).cpu().numpy(); lp_f = (gv - torch.logsumexp(lg, -1)).cpu().numpy()
    h63 = acts[63][0, Pt.to(acts[63].device)].float()
    rms = torch.rsqrt(h63.pow(2).mean(-1) + C.eps)                                         # [npos]
    out = dict(rank_final=rk_f, lp_final=lp_f, gold_logit=gv.cpu().numpy(), rms=rms.cpu().numpy(), npos=npos)
    r_ = rms.to(dev_u)
    if not light:
        out['dla_attn'] = torch.stack([rec['attn'][l].to(dev_u) * r_ for l in range(NL)]).cpu().numpy()     # [64, npos]
        out['dla_mlp'] = torch.stack([rec['mlp'][l].to(dev_u) * r_ for l in range(NL)]).cpu().numpy()
        out['dla_emb'] = (rec['emb'].to(dev_u) * r_).cpu().numpy()
        out['dla_head'] = torch.stack([rec['head'][l].to(dev_u) * r_[:, None] for l in ATT_L]).cpu().numpy()  # [24, npos, H]
        out['mass'] = torch.stack([rec['mass'][l].to(dev_u) for l in ATT_L]).cpu().numpy()                   # [24, H, npos, ncat]
        out['chk_z'] = rec['chk_z']
        out['raw_attn'] = torch.stack([rec['attn_raw'][l].to(dev_u) for l in ABL_L]).cpu().numpy()           # [8, npos, d]
        out['raw_mlp'] = torch.stack([rec['mlp_raw'][l].to(dev_u) for l in ABL_L]).cpu().numpy()
        # logit lens / Jacobian lens at all layers
        Hs = torch.stack([acts[l][0, Pt.to(acts[l].device)].to(dev_u) for l in range(NL)])                  # [64, npos, d]
        gg = gold.repeat(NL)
        rk, lpv = readout(C, Hs.reshape(NL * npos, -1), gg)
        out['rank_logit'] = rk.reshape(NL, npos); out['lp_logit'] = lpv.reshape(NL, npos)
        Hj = torch.stack([((acts[l][0, Pt.to(acts[l].device)].float() @ C.J[l].to(acts[l].device).float().T) if l in C.J else acts[l][0, Pt.to(acts[l].device)].float()).to(dev_u) for l in range(NL)])
        rk, lpv = readout(C, Hj.reshape(NL * npos, -1), gg)
        out['rank_jlens'] = rk.reshape(NL, npos); out['lp_jlens'] = lpv.reshape(NL, npos)
    acts = None
    out['neu_act'] = torch.stack([rec['neu'][l][0] for l in NEU_L]).numpy()       # [5, 2, I] fp16
    out['neu_dla'] = torch.stack([rec['neu'][l][1] * rms[:2].cpu()[:, None] for l in NEU_L]).numpy().astype(np.float16)
    return out


def pad_pos(a, npos, axis):
    """arrays have the P2 slot missing when npos == 2 -> insert NaN slot at index 2 along axis."""
    if npos == 3: return a
    sh = list(a.shape); sh[axis] = 1
    return np.concatenate([a.astype(np.float32), np.full(sh, np.nan, np.float32)], axis=axis)


def compute_g1(C, u, light=False):
    setup(C); torch = C.torch; exp, k = u
    pids = papers_of(exp, k)
    if C.tiny: pids = pids[:3]
    conds = ['true', 'false_0'] if light else COND3
    D = {}; keep = []; skipped = 0; sums = None; cnt = 0; chk = dict(dla_sum_absdiff=[], chk_z=[])
    for pid in pids:
        chs = {c: chain(C, pid, c) for c in conds}
        if any(v is None for v in chs.values()): skipped += 1; continue
        keep.append(pid)
        for c in conds:
            o = g1_one(C, chs[c], light=light); n = o.pop('npos')
            if not light:
                tot = o['dla_attn'].sum(0) + o['dla_mlp'].sum(0) + o['dla_emb']
                chk['dla_sum_absdiff'] += list(np.abs(tot - o['gold_logit']) / (0.5 + 0.02 * np.abs(o['gold_logit'])))
                chk['chk_z'] += o.pop('chk_z')
                ra, rm = o.pop('raw_attn'), o.pop('raw_mlp')
                s = np.stack([ra[:, :2], rm[:, :2]]).astype(np.float64)                 # [2, 8, 2(P0,PS), d]
                sums = s if sums is None else sums + s; cnt += 1
            axes = dict(rank_final=0, lp_final=0, gold_logit=0, rms=0, dla_attn=1, dla_mlp=1, dla_emb=0, dla_head=1, mass=2,
                        rank_logit=1, lp_logit=1, rank_jlens=1, lp_jlens=1)
            if c == 'delete': o.pop('neu_act'); o.pop('neu_dla')
            for key, v in o.items():
                if key in axes: v = pad_pos(np.asarray(v), n, axes[key])
                D.setdefault(f'{c}__{key}', []).append(v)
    d = {key: np.stack(v) for key, v in D.items()}
    d['paper_id'] = np.array(keep)
    if sums is not None: d['abl_sum'] = sums; d['abl_cnt'] = np.array(cnt)
    meta = dict(check=dict(n_papers=len(keep), skipped=skipped), exploratory=True)
    if not light:
        x = np.array(chk['dla_sum_absdiff']); meta['check']['dla_sum_within_tol_share'] = float((x <= 1).mean()) if len(x) else None
        z = np.array(chk['chk_z']); meta['check']['attn_recompute_rel_err_max'] = float(z.max()) if len(z) else None
        if len(x) and (x <= 1).mean() < 0.99: log('WARN DLA sum vs gold logit outside tolerance share', 1 - (x <= 1).mean())
        if len(z) and z.max() > 0.02: log('WARN attention recompute rel err', z.max())
        # parity (WARN): final ranks at P0 (true) vs stored firsttoken forward
        try:
            ref = {}
            for f in (A.R13 / 'raw/firsttoken').glob('shard_*.npz'):
                zz = np.load(f); s = zz['cond'] == 'true'; ref.update(dict(zip(zz['paper_id'][s], zz['gold_rank'][s])))
            mm = [(ref[p], r) for p, r in zip(keep, d['true__rank_final'][:, 0]) if p in ref]
            if mm:
                mm = np.array(mm, float); meta['check']['parity_P0_exact'] = float((mm[:, 0] == mm[:, 1]).mean())
                meta['check']['parity_P0_mean_abs_dlog10'] = float(np.abs(np.log10(mm[:, 0]) - np.log10(mm[:, 1])).mean())
                if not C.tiny and meta['check']['parity_P0_mean_abs_dlog10'] > 0.05: log('WARN parity P0', meta['check'])
            # logit lens at L63 == final readout (same residual, same unembed)
            meta['check']['logitlens_L63_eq_final'] = float((d['true__rank_logit'][:, 63] == d['true__rank_final'])[np.isfinite(d['true__rank_final'])].mean())
        except Exception as e: meta['check']['parity_error'] = repr(e)
    return d, meta


# ------------------------------------------------------------------ g2 put-back
def compute_g2(C, u):
    setup(C); torch = C.torch; m = C.model; pids = papers_of('g2', u[1])
    if C.tiny: pids = pids[:3]
    copies = [('none', None, None)] + [(v, l, None) for l in G2_L for v in G2_V]
    R = {'rank_T': [], 'rank_F': [], 'rank_patch': [], 'lp_T': [], 'lp_F': [], 'lp_patch': []}; keep = []; ns = []
    for pid in pids:
        cT, cF = chain(C, pid, 'true'), chain(C, pid, 'false_0')
        if cT is None or cF is None: continue
        ntail = A.s11().common_suffix(C.layout(pid, 'true')['ids'], C.layout(pid, 'false_0')['ids'])
        ntail = min(ntail, cT['lp'] - 1 - max(cT['tpos']), cF['lp'] - 1 - max(cF['tpos'])) + len(cT['ext'])
        nn = len(cT['ext'])
        assert cT['ids'][-ntail:] == cF['ids'][-ntail:], 'tail alignment'
        PT = [cT['pos'][p] for p in POS if cT['pos'][p] >= 0]; PF = [cF['pos'][p] for p in POS if cF['pos'][p] >= 0]
        gold = torch.tensor([cT['gold'][p] for p in POS if cT['pos'][p] >= 0], device=m.input_device)
        lgT, acts = A.final_logits(C, cT['ids'], PT, record_layers=G2_L)
        V = {l: acts[l][0, -ntail:].clone() for l in G2_L}; acts = None
        hooks = []
        for l in G2_L:
            items = [(e, v) for e, (v, ll, _) in enumerate(copies) if ll == l]
            def hk(mod, i_, o, items=items, l=l):
                t = o if torch.is_tensor(o) else o[0]
                for e, v in items:
                    if v == 'tail': t[e, -ntail:] = V[l].to(t.device, t.dtype)
                    elif v == 'prompt': t[e, -ntail:-nn] = V[l][:-nn].to(t.device, t.dtype)
                    else: t[e, -nn:] = V[l][-nn:].to(t.device, t.dtype)
                return o
            hooks.append((m.layers[l], hk))
        lgP = A.final_logits(C, cF['ids'], PF, batch=len(copies), hooks=hooks)
        rT = A.ranks(lgT[0], gold, torch); rP = np.stack([A.ranks(lgP[e], gold, torch) for e in range(len(copies))])
        lpT = (lgT[0].gather(-1, gold[:, None].to(lgT.device))[:, 0] - torch.logsumexp(lgT[0], -1)).cpu().numpy()
        lpP = (lgP.gather(-1, gold[None, :, None].expand(len(copies), -1, 1).to(lgP.device))[..., 0] - torch.logsumexp(lgP, -1)).cpu().numpy()
        n = len(PT)
        R['rank_T'].append(pad_pos(rT, n, 0)); R['lp_T'].append(pad_pos(lpT, n, 0))
        R['rank_F'].append(pad_pos(rP[0], n, 0)); R['lp_F'].append(pad_pos(lpP[0], n, 0))
        R['rank_patch'].append(pad_pos(rP[1:], n, 1)); R['lp_patch'].append(pad_pos(lpP[1:], n, 1)); keep.append(pid); ns.append((ntail, nn))
    d = {k: np.stack(v) for k, v in R.items()}; d['paper_id'] = np.array(keep); d['n_tail'] = np.array(ns)
    d['copies'] = np.array([f'{v}@{l}' for v, l, _ in copies[1:]])
    # self-checks (WARN): tail@60 should be close to the true run at every position
    i60 = list(d['copies']).index('tail@60')
    ok = np.nanmean(np.abs(np.log10(d['rank_patch'][:, i60]) - np.log10(d['rank_T'])))
    meta = dict(check=dict(n_papers=len(keep), tail60_mean_abs_dlog10_vs_true=float(ok)), exploratory=True)
    if ok > 0.1: log('WARN g2 tail@60 far from true', ok)
    return d, meta


# ------------------------------------------------------------------ g3b edge blocking
def g3_masks(C, T, rows_by_copy, dtype):
    """rows_by_copy: list (per copy) of (layer_from, [(query_rows, key_cols)]) or None -> mask_fn(layer)."""
    torch = C.torch; B = len(rows_by_copy)
    causal = torch.ones(T, T, dtype=torch.bool).tril(); neg = torch.finfo(dtype).min; cache = {}
    def fn(layer):
        key = tuple((rb is not None and layer >= rb[0]) for rb in rows_by_copy)
        if key not in cache:
            allow = causal[None].repeat(B, 1, 1)
            for e, on in enumerate(key):
                if on:
                    for qr, kc in rows_by_copy[e][1]:
                        if len(qr) and len(kc): allow[e][torch.tensor(qr)[:, None], torch.tensor(kc)[None, :]] = False
            mk = torch.zeros(B, 1, T, T, dtype=dtype); mk.masked_fill_(~allow[:, None], neg); cache[key] = mk
        return cache[key]
    return fn


def compute_g3b(C, u):
    setup(C); torch = C.torch; m = C.model; pids = papers_of('g3b', u[1])
    if C.tiny: pids = pids[:3]
    copies = [None] + [(l, kd) for l in G3_L for kd in G3_K]
    out = {f'{c}__{k}': [] for c in ('true', 'false_0') for k in ('rank', 'lp')}; keep = []; eqbase = []
    for pid in pids:
        chs = {c: chain(C, pid, c) for c in ('true', 'false_0')}
        if any(v is None for v in chs.values()): continue
        res = {}
        for c, ch in chs.items():
            T = len(ch['ids']); p = ch['pos']; tp = ch['tpos']; prev = list(range(ch['lp'], p['PS']))
            names_rows = list(range(ch['lp'] - 1, T))
            spec = [None]
            for l, kd in copies[1:]:
                if kd == 'P0<-title': r = [([p['P0']], tp)]
                elif kd == 'PS<-title': r = [([p['PS']], tp)]
                elif kd == 'P2<-title': r = [([p['P2']], tp)] if p['P2'] >= 0 else []
                elif kd == 'names<-title': r = [(names_rows, tp)]
                else: r = [([p['PS']], prev)]
                spec.append((l, r))
            PP = [p[q] for q in POS if p[q] >= 0]
            gold = torch.tensor([ch['gold'][q] for q in POS if p[q] >= 0], device=m.input_device)
            lg = A.final_logits(C, ch['ids'], PP, batch=len(copies), mask_fn=g3_masks(C, T, spec, C.dtype))
            rk = np.stack([A.ranks(lg[e], gold, torch) for e in range(len(copies))])
            lpv = (lg.gather(-1, gold[None, :, None].expand(len(copies), -1, 1).to(lg.device))[..., 0] - torch.logsumexp(lg, -1)).cpu().numpy()
            res[c] = (pad_pos(rk, len(PP), 1), pad_pos(lpv, len(PP), 1))
            if c == 'true' and len(eqbase) < 5:          # explicit-mask baseline vs default causal run (WARN)
                l0 = A.final_logits(C, ch['ids'], PP)[0]; eqbase.append(float((A.ranks(l0, gold, torch) == rk[0]).mean()))
        for c in res:
            out[f'{c}__rank'].append(res[c][0]); out[f'{c}__lp'].append(res[c][1])
        keep.append(pid)
    d = {k: np.stack(v) for k, v in out.items()}; d['paper_id'] = np.array(keep)
    d['copies'] = np.array(['none'] + [f'{kd}@{l}' for l, kd in copies[1:]])
    meta = dict(check=dict(n_papers=len(keep), explicit_vs_default_rank_eq=float(np.mean(eqbase)) if eqbase else None), exploratory=True)
    if eqbase and np.mean(eqbase) < 0.75: log('WARN g3b explicit mask baseline vs default', np.mean(eqbase))
    return d, meta


# ------------------------------------------------------------------ g4b mean ablation
def ablation_means(trial=False):
    fs = sorted((ROOT / 'g1').glob('shard_*.npz'))
    if not fs: raise RuntimeError('g4b needs g1 outputs (means)')
    if not trial and len(fs) < NSH: raise RuntimeError(f'g4b needs all {NSH} g1 shards, have {len(fs)}')
    S = None; n = 0
    for f in fs:
        z = np.load(f); S = z['abl_sum'] if S is None else S + z['abl_sum']; n += int(z['abl_cnt'])
    return S / n, [f.name for f in fs], n


def compute_g4b(C, u, trial=False):
    setup(C); torch = C.torch; m = C.model; pids = papers_of('g4b', u[1])
    if C.tiny: pids = pids[:3]
    MU, used, nmu = ablation_means(trial or C.tiny)
    MU = torch.tensor(MU, dtype=torch.float32)                                    # [2 kind, 8 layer, 2 pos, d]
    copies = [None] + [(kind, l, q) for q in ('P0', 'PS') for kind in ('attn', 'mlp') for l in ABL_L]
    out = {f'{c}__{k}': [] for c in ('true', 'false_0') for k in ('rank', 'lp')}; keep = []
    for pid in pids:
        chs = {c: chain(C, pid, c) for c in ('true', 'false_0')}
        if any(v is None for v in chs.values()): continue
        for c, ch in chs.items():
            p = ch['pos']; PP = [p[q] for q in POS if p[q] >= 0]
            gold = torch.tensor([ch['gold'][q] for q in POS if p[q] >= 0], device=m.input_device)
            hooks = []
            for kind in ('attn', 'mlp'):
                for li, l in enumerate(ABL_L):
                    items = [(e, cp[2]) for e, cp in enumerate(copies) if cp is not None and cp[0] == kind and cp[1] == l]
                    mod = m.layers[l].self_attn if kind == 'attn' else m.layers[l].mlp
                    def hk(mod_, i_, o, items=items, ki=0 if kind == 'attn' else 1, li=li):
                        t = o if torch.is_tensor(o) else o[0]
                        for e, q in items:
                            t[e, p[q]] = MU[ki, li, 0 if q == 'P0' else 1].to(t.device, t.dtype)
                        return o
                    hooks.append((mod, hk))
            lg = A.final_logits(C, ch['ids'], PP, batch=len(copies), hooks=hooks)
            rk = np.stack([A.ranks(lg[e], gold, torch) for e in range(len(copies))])
            lpv = (lg.gather(-1, gold[None, :, None].expand(len(copies), -1, 1).to(lg.device))[..., 0] - torch.logsumexp(lg, -1)).cpu().numpy()
            out[f'{c}__rank'].append(pad_pos(rk, len(PP), 1)); out[f'{c}__lp'].append(pad_pos(lpv, len(PP), 1))
        keep.append(pid)
    d = {k: np.stack(v) for k, v in out.items()}; d['paper_id'] = np.array(keep)
    d['copies'] = np.array(['none'] + [f'{k}{l}@{q}' for k, l, q in copies[1:]])
    # self-check: ablating at PS cannot change P0 (causal) -> exact equality of the P0 readout
    iPS = [i for i, c in enumerate(d['copies']) if c.endswith('@PS')]
    eq = float(np.mean([(d['true__rank'][:, i, 0] == d['true__rank'][:, 0, 0]).mean() for i in iPS]))
    meta = dict(check=dict(n_papers=len(keep), means_from=used, means_n=nmu, P0_unchanged_by_PS_ablation=eq), exploratory=True)
    if eq < 0.99: log('WARN g4b PS ablation changed P0', eq)
    return d, meta


# ------------------------------------------------------------------ g5 commitment
def compute_g5(C, u):
    setup(C); torch = C.torch; m = C.model; hf = m._hf_model; tok = C.tok; pids = papers_of('g5', u[1])
    if C.tiny: pids = pids[:3]
    G = A.load_mod(A.H / '14_groups/prereg16_a16.py', 'a16_gb')
    rows = []; prompts = []; meta_rows = []
    for pid in pids:
        cT = chain(C, pid, 'true')
        if cT is None: continue
        lg = A.final_logits(C, C.layout(pid, 'true')['ids'], [cT['lp'] - 1])[0, 0]
        g0 = cT['gold']['P0']; top5 = torch.topk(lg, 5).indices.tolist()
        l2 = lg.clone(); l2[g0] = -float('inf'); wrong = int(l2.argmax())
        for arm, cond, forced in (('true_tok', 'true', g0), ('wrong_tok', 'true', wrong), ('true_tok@false_0', 'false_0', g0), ('true_tok@delete', 'delete', g0)):
            base = list(C.prompts['delete'][pid][1]) if cond == 'delete' else list(C.layout(pid, cond)['ids'])
            prompts.append(base + [forced]); meta_rows.append(dict(paper_id=pid, arm=arm, forced=int(forced), gold0=int(g0), argmax_is_gold=bool(top5[0] == g0),
                                                                  top5=json.dumps(top5), a1_ids=json.dumps(cT['a1']), sfi=cT['sfi']))
    gens = G.generate(hf, tok, prompts, torch, bs=32 if not C.tiny else 4, max_new=G5_MAXNEW)
    for mr, (ids, txt, reason) in zip(meta_rows, gens):
        full = tok.decode([mr['forced']] + list(ids))
        mr.update(gen_ids=json.dumps(ids), text=full, stop=reason); rows.append(mr)
    d = {k: np.array([r[k] for r in rows]) for k in rows[0]} if rows else {}
    # self-check: batched vs single greedy for the first 2 prompts (WARN)
    chk = dict(n_rows=len(rows))
    try:
        s = [G.generate(hf, tok, [pp], torch, bs=1, max_new=G5_MAXNEW)[0][0] for pp in prompts[:2]]
        chk['batch_vs_single_equal'] = float(np.mean([a == b[0] for a, b in zip(s, gens[:2])]))
    except Exception as e: chk['single_error'] = repr(e)
    return d, dict(check=chk, exploratory=True)


# ------------------------------------------------------------------ prep (g6x list, CPU)
def prep(a=None):
    import pandas as pd
    f = ROOT / 'config/g6x_papers.parquet'
    if f.exists(): print('exists', f); return
    P = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'authors', 'group_tight', 'citation_bin'])
    nt = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'role'])
    ok = set(nt[(nt.author_index == 0) & (nt.role == 'surname_first') & (nt.token_index >= 1)].paper_id)
    P = P[P.paper_id.isin(ok)].copy()
    P['fa'] = P.authors.str.split(';').str[0].str.strip(); P['sur'] = P.fa.str.split().str[-1].str.lower()
    P['giv'] = P.fa.str.split().str[0].str.lower()
    rng = np.random.default_rng(20261202); rows = []
    for name, g in P.sort_values('paper_id').groupby('fa', sort=True):
        if len(g) < 2: continue
        pick = g.iloc[np.sort(rng.choice(len(g), 2, replace=False))]
        for i, r in enumerate(pick.itertuples()): rows.append(dict(paper_id=r.paper_id, set='same_person', key=name, sur=r.sur))
        sur = pick.sur.iloc[0]; giv = pick.giv.iloc[0]
        o = P[(P.sur == sur) & (P.giv != giv) & (P.fa != name)]
        if len(o): r = o.iloc[int(rng.integers(len(o)))]; rows.append(dict(paper_id=r.paper_id, set='same_surname_other', key=name, sur=sur))
    X = pd.DataFrame(rows).drop_duplicates('paper_id').reset_index(drop=True)
    X['shard'] = np.arange(len(X)) // 25
    f.parent.mkdir(parents=True, exist_ok=True); X.to_parquet(f, index=False)
    print('g6x papers', len(X), X.set.value_counts().to_dict(), 'shards', X.shard.max() + 1)


COMPUTE = dict(g1=compute_g1, g2=compute_g2, g3b=compute_g3b, g4b=compute_g4b, g5=compute_g5,
               g6x=lambda C, u: compute_g1(C, u, light=True))


def run(a, tiny=False):
    exps = a.exps.split(','); C = None; t0 = time.monotonic(); timing = {}
    for e in exps:
        ns = n_shards(e)
        units = [(e, k) for k in A.parse_shards(None if a.shards == 'all' else a.shards.replace('_', ','), ns)]
        if e == 'g4b' and a.trial:
            fn = lambda C, u: compute_g4b(C, u, trial=True)
            op = lambda u: ROOT / 'g4b_trial' / f'shard_{u[1]:03d}.npz'
        else:
            fn = COMPUTE[e]; op = out_path
        left = a.max_minutes - (time.monotonic() - t0) / 60
        if left < 2: log('no time left for', e); break
        t1 = time.monotonic()
        miss, C = A.work(units, op, fn, max_minutes=left, C=C, tiny=tiny, tag=f'genbattery-{e}')
        timing[e] = round(time.monotonic() - t1, 1)
        log('exp', e, 'seconds', timing[e], 'missing', len(miss))
    log('TIMING', json.dumps(timing))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--exps', default='g1')
    ap.add_argument('--shards', default='all'); ap.add_argument('--max-minutes', type=float, default=50)
    ap.add_argument('--trial', action='store_true'); ap.add_argument('--root')
    a = ap.parse_args()
    if a.cmd == 'prep': prep(a)
    elif a.cmd == 'run': run(a)
    elif a.cmd == 'remaining':
        for e in COMPUTE:
            try: print(e, 'missing', [k for k in range(n_shards(e)) if not out_path((e, k)).exists()])
            except Exception as ex: print(e, repr(ex))
    elif a.cmd == 'tiny':
        assert 'GB_ROOT' in os.environ, 'tiny needs GB_ROOT'
        run(a, tiny=True)


if __name__ == '__main__':
    main()
