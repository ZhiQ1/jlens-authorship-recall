"""EXPLORATORY (new file 2026-12-03, CPU only; not a locked test): what do the block writes L50-L62 carry between "title read"
(~L52) and "name written" (L57-L61)?  Reading rules written before data:
/scratch/zhang.zhiqi2/jlens/381_stage13/summary_midband/rules_written_before_data.md (sha256 checked at start).

Block write w_l = resid_l - resid_{l-1} (attention + MLP combined; only residuals are stored), a40 raw shards (read-only).
  python midband_writeout.py [--shards 0,1 --nb 200 --out DIR]   (default: all 24 analysis shards, nb 2000, summary_midband/)
"""
import argparse, hashlib, json, re, sys, time, unicodedata
from pathlib import Path
import numpy as np, pandas as pd

H = Path.home() / 'jlens_work'; sys.path.insert(0, str(H / '13_stage13'))
import a18b_common as A

RAW = A.R13 / 'raw/a40'; OUT = A.R13 / 'summary_midband'
RULES = OUT / 'rules_written_before_data.md'; RULES_SHA = 'a378b7b0dd88ea082e17181229f7d4437b47015c8c9bdf3a29038d571b9921d1'
SNAP = Path('/scratch/zhang.zhiqi2/hf/hub/models--Qwen--Qwen3-32B/snapshots/9216db5781bf21249d130ec9da846c4624c16137')
CONDS_ALL = ['true', 'false_0', 'delete', 'false_1', 'false_2', 'false_3', 'false_4']
USE = ['true', 'false_0', 'delete']; RES_L = list(range(44, 63)); LAY = list(range(50, 63))
BAND = {'A': list(range(52, 57)), 'B': list(range(57, 62))}; POS = ['P0', 'PS']
CATS = ['name', 'initial', 'format', 'other']; K = 50; SEED = 43; NRAND = 200


def log(*x): print(time.strftime('%Y-%m-%dT%H:%M:%S'), 'midband', *x, flush=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ------------------------------------------------------------------ data
def load(shards):
    fs = sorted(RAW.glob('shard_*.npz')); fs = [f for f in fs if not f.name.endswith('_099.npz')]
    if shards: fs = [f for f in fs if int(f.stem.split('_')[1]) in shards]
    ci = [CONDS_ALL.index(c) for c in USE]; li = [RES_L.index(l) for l in range(49, 63)]
    out = {k: [] for k in ('paper_id', 'resid', 'mlp', 'attn', 'rms', 'gold')}
    for f in fs:
        z = np.load(f)
        assert list(z['conds']) == CONDS_ALL and list(z['res_layers']) == RES_L
        out['paper_id'].append(z['paper_id']); out['gold'].append(z['gold'])
        out['resid'].append(z['resid'][:, ci][:, :, :, li].astype(np.float32))     # [n, 3, 2, 14, d] (L49..62)
        for k in ('mlp', 'attn', 'rms'): out[k].append(z[k][:, ci].astype(np.float64))
    return {k: np.concatenate(v) for k, v in out.items()}, [f.name for f in fs]


def load_unembed():
    import torch
    from safetensors import safe_open
    wm = json.loads((SNAP / 'model.safetensors.index.json').read_text())['weight_map']
    with safe_open(str(SNAP / wm['lm_head.weight']), framework='pt') as f: WU = f.get_tensor('lm_head.weight').float()
    with safe_open(str(SNAP / wm['model.norm.weight']), framework='pt') as f: gam = f.get_tensor('model.norm.weight').float()
    WU.mul_(gam[None]); return WU                                                   # G = gamma ⊙ W_U   [V, d]


def classify(V):
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file(str(SNAP / 'tokenizer.json')); nv = tok.get_vocab_size(with_added_tokens=True)
    nt = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'token_id', 'role'])
    nameset = set(nt[nt.role.isin(['given_first', 'surname_first', 'particle_first'])].token_id.astype(int))
    fmt_words = {'and', 'et', 'al', 'al.', '&'}
    cat = np.full(V, 3, np.int8); valid = np.zeros(V, bool); txt = [''] * V
    for t in range(min(V, nv)):
        s0 = tok.decode([t], skip_special_tokens=False); s = s0.strip(); txt[t] = s0
        if tok.id_to_token(t) is None: continue
        valid[t] = True
        if '�' in s: cat[t] = 3; continue                                       # partial UTF-8 byte piece -> other
        if s == '' or all(unicodedata.category(ch)[0] in 'PS' for ch in s) or s.lower() in fmt_words: cat[t] = 2
        elif len(s) in (1, 2) and s[0].isalpha() and s[0].isupper() and (len(s) == 1 or s[1] == '.'): cat[t] = 1
        elif t in nameset or (len(s) >= 2 and s[0].isupper() and s.isalpha()): cat[t] = 0
    a0 = nt[nt.author_index == 0]
    NP0 = np.unique(a0[a0.token_index == 0].token_id.astype(int)); NPS = np.unique(a0[a0.role == 'surname_first'].token_id.astype(int))
    return cat, valid, txt, NP0, NPS, len(nameset)


# ------------------------------------------------------------------ projection
def project(G, X, gold, valid_t, chunk=384):
    """X [m, d] float32 (already scaled), gold [m] -> top-K ids [m, K], gold logit value, gold rank (1 = top)."""
    import torch
    m = len(X); top = np.zeros((m, K), np.int64); gv = np.zeros(m); gr = np.zeros(m)
    neg = (~valid_t).float() * -1e30
    for s in range(0, m, chunk):
        x = torch.from_numpy(X[s:s + chunk]); lg = x @ G.T + neg
        top[s:s + chunk] = lg.topk(K, -1).indices.numpy()
        if gold is not None:
            g = torch.from_numpy(gold[s:s + chunk]); v = lg.gather(1, g[:, None])
            gv[s:s + chunk] = v[:, 0].numpy(); gr[s:s + chunk] = ((lg > v).sum(1) + 1).numpy()
    return top, gv, gr


def shares(top, cat): return np.stack([(cat[top] == c).mean(-1) for c in range(len(CATS))], -1)


def derange(idx, rng):
    while True:
        p = rng.permutation(len(idx))
        if not (p == np.arange(len(idx))).any(): return idx[p]


def cos(a, b): return (a * b).sum(-1) / (np.linalg.norm(a, axis=-1) * np.linalg.norm(b, axis=-1) + 1e-12)


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--shards'); ap.add_argument('--nb', type=int, default=2000); ap.add_argument('--out')
    a = ap.parse_args(); import torch
    torch.set_num_threads(int(__import__('os').environ.get('SLURM_CPUS_PER_TASK', 4)))
    out = Path(a.out) if a.out else OUT; out.mkdir(parents=True, exist_ok=True); t0 = time.monotonic()
    rs = sha(RULES)
    if rs != RULES_SHA: raise SystemExit(f'RULES CHANGED {rs}')
    shards = [int(x) for x in a.shards.split(',')] if a.shards else None
    D, files = load(shards); pids = D['paper_id']; N = len(pids); log('loaded', N, 'papers', round(time.monotonic() - t0), 's')
    B = A.Boot(nb=a.nb, seed=SEED); grp = B.meta.group_tight.reindex(pids).to_numpy(); T, Cn = grp == 'target', grp == 'control'
    s40 = pd.read_parquet(A.R391 / 'config/prereg40_sample.parquet'); g40 = dict(zip(s40.paper_id, s40.group))
    checks = dict(C3_group_eq_tight=bool(all(g40[p] == g for p, g in zip(pids, grp))))
    R = D['resid']                                                                  # [n, 3, 2, 14, d]  L49..62
    checks['C2_nonfinite'] = int((~np.isfinite(R)).sum())
    Wr = R[:, :, :, 1:] - R[:, :, :, :-1]                                           # [n, 3, 2, 13, d]  w_l, l = 50..62
    del R, D['resid']
    rT = D['rms'][:, 0]                                                              # [n, 2] true-run scale
    G = load_unembed(); V = G.shape[0]; log('unembed', tuple(G.shape), round(time.monotonic() - t0), 's')
    cat, valid, txt, NP0, NPS, nname = classify(V); checks['C4_sizes'] = dict(N_P0=len(NP0), N_PS=len(NPS), name_token_set=nname,
                                                                               vocab_rows=V, valid_rows=int(valid.sum()))
    valid_t = torch.from_numpy(valid)
    base_vocab = [float((cat[valid] == c).mean()) for c in range(4)]
    rng = np.random.default_rng(SEED); Z = rng.standard_normal((NRAND, G.shape[1])).astype(np.float32)
    rtop, _, _ = project(G, Z, None, valid_t); base_rand = shares(rtop, cat).mean(0).tolist()
    log('baselines vocab', np.round(base_vocab, 4), 'random', np.round(base_rand, 4))
    # ---- C1: residual-difference gold projection vs stored DLA (unscaled, true/false_0/delete, L50..62)
    gidx = torch.from_numpy(D['gold'].astype(np.int64))                              # [n, 2]
    Ug = G[gidx.reshape(-1)].reshape(N, 2, -1).numpy()                               # [n, 2, d]
    pr = np.einsum('ncpld,npd->ncpl', Wr, Ug)                                        # [n, 3, 2, 13]
    st = (D['attn'] + D['mlp'])[:, :, LAY].transpose(0, 1, 3, 2)                     # [n, 3, 2, 13]
    dif = np.abs(pr - st); ok = dif <= 0.05 + 0.02 * np.abs(st)
    checks['C1'] = dict(share_ok=float(ok.mean()), max_absdiff=float(dif.max()), median_absdiff=float(np.median(dif)),
                        mean_abs_value=float(np.abs(st).mean()), threshold='|diff| <= 0.05 + 0.02|value| on >= 0.95 of rows')
    if ok.mean() < 0.95: log('WARN C1 residual-diff gold projection vs stored DLA', json.dumps(checks['C1']))
    # ---- vectors: per cond c in (true, false_0, delete, delta) x unit u in (L50..62, A, B)
    units = [str(l) for l in LAY] + ['A', 'B']
    def band(x, b): return x[..., [LAY.index(l) for l in BAND[b]], :].sum(-2)
    Wu = np.concatenate([Wr, band(Wr, 'A')[:, :, :, None], band(Wr, 'B')[:, :, :, None]], 3)        # [n, 3, 2, 15, d]
    Dl = Wu[:, 0] - Wu[:, 1]; Ddel = Wu[:, 0] - Wu[:, 2]                                             # [n, 2, 15, d]
    ALL = np.concatenate([Wu, Dl[:, None], Ddel[:, None]], 1)                                         # [n, 5, 2, 15, d]
    CN = USE + ['delta', 'delta_del']; del Wu
    X = (ALL * rT[:, None, :, None, None]).astype(np.float32)
    gold_b = np.broadcast_to(D['gold'][:, None, :, None], X.shape[:-1]).reshape(-1).astype(np.int64)
    top, gv, gr = project(G, X.reshape(-1, X.shape[-1]), gold_b, valid_t)
    sh = shares(top, cat).reshape(*X.shape[:-1], 4); gr = gr.reshape(X.shape[:-1]); del X
    log('projected', top.shape, round(time.monotonic() - t0), 's')
    # name-direction projections (centred, position matched), fixed true-run scale
    mu = G[valid_t].mean(0).numpy(); nd = np.stack([G[torch.from_numpy(NP0)].mean(0).numpy() - mu, G[torch.from_numpy(NPS)].mean(0).numpy() - mu])
    NAMEP = np.einsum('ncpud,pd->ncpu', ALL, nd) * rT[:, None, :, None]                              # [n, 5, 2, 15]
    # exact gold push from stored DLA (fixed true-run scale): per layer L50..62 and bands
    S = (D['attn'] + D['mlp'])                                                                        # [n, 3, 64, 2]
    def gl(c): x = S[:, c][:, LAY, :]; return np.concatenate([x, x[:, [LAY.index(l) for l in BAND['A']]].sum(1, keepdims=True),
                                                             x[:, [LAY.index(l) for l in BAND['B']]].sum(1, keepdims=True)], 1)  # [n, 15, 2]
    GP = {'true': gl(0) * rT[:, None], 'delta': (gl(0) - gl(1)) * rT[:, None], 'delta_del': (gl(0) - gl(2)) * rT[:, None]}
    # MLP-only and attention-only title-specific gold push per band (descriptive)
    def comp(x, c0, c1, b): return (x[:, c0][:, BAND[b]] - x[:, c1][:, BAND[b]]).sum(1) * rT
    NORM = np.linalg.norm(ALL, axis=-1)                                                               # [n, 5, 2, 15]
    # ---- statistics
    rows = []
    def put(**kw): rows.append(kw)
    def stat(name, v, unit, pos, cond, extra=None):
        for gn, gm in (('target', T), ('control', Cn), ('all', np.ones(N, bool))):
            e, b = B.mean(pids[gm], v[gm]); lo, hi = A.Boot.ci(b); put(quantity=name, unit=unit, pos=pos, cond=cond, group=gn, est=e, lo=lo, hi=hi, n=int(gm.sum()), **(extra or {}))
        e, b, nb_ = B.tc(pids, v, min_n=20); lo, hi = A.Boot.ci(b); put(quantity=name, unit=unit, pos=pos, cond=cond, group='target−control (within bins)', est=e, lo=lo, hi=hi, n=N, bins=nb_)
    for ui, u in enumerate(units):
        for pi, p in enumerate(POS):
            for c, cn in enumerate(CN):
                for k, kn in enumerate(CATS): stat(f'share_{kn}', sh[:, c, pi, ui, k], u, p, cn)
                stat('share_name+initial', sh[:, c, pi, ui, 0] + sh[:, c, pi, ui, 1], u, p, cn)
                stat('name_dir_proj', NAMEP[:, c, pi, ui], u, p, cn); stat('norm', NORM[:, c, pi, ui], u, p, cn)
            for c in (1, 2):                                                         # share differences true − false_0 / delete
                for k in (0, 1, 2):
                    stat(f'share_{CATS[k]}_diff_true_minus_{CN[c]}', sh[:, 0, pi, ui, k] - sh[:, c, pi, ui, k], u, p, 'true')
            for cn in ('true', 'delta', 'delta_del'): stat('gold_push', GP[cn][:, ui, pi], u, p, cn)
            stat('rel_norm_delta', NORM[:, 3, pi, ui] / NORM[:, 0, pi, ui], u, p, 'delta')
            stat('gold_rank_log10', np.log10(gr[:, 3, pi, ui]), u, p, 'delta'); stat('gold_in_top50', (gr[:, 3, pi, ui] <= K).astype(float), u, p, 'delta')
            stat('gold_rank_log10', np.log10(gr[:, 0, pi, ui]), u, p, 'true')
    for b in ('A', 'B'):
        for pi, p in enumerate(POS):
            stat('gold_push_mlp_only', comp(D['mlp'], 0, 1, b)[:, pi], b, p, 'delta'); stat('gold_push_attn_only', comp(D['attn'], 0, 1, b)[:, pi], b, p, 'delta')
    # ---- overlap (T3)
    perm = np.arange(N)
    for gm in (T, Cn): idx = np.where(gm)[0]; perm[idx] = derange(idx, np.random.default_rng(SEED + int(gm[0])))
    dA, dB = Dl[:, :, units.index('A')], Dl[:, :, units.index('B')]                                   # [n, 2, d]
    for pi, p in enumerate(POS):
        same = cos(dA[:, pi], dB[:, pi]); cross = cos(dA[:, pi], dB[perm, pi])
        stat('cos_DA_DB_same', same, 'A·B', p, 'delta'); stat('cos_DA_DB_cross', cross, 'A·B', p, 'delta'); stat('cos_DA_DB_same_minus_cross', same - cross, 'A·B', p, 'delta')
        wA, wB = ALL[:, 0, pi, units.index('A')], ALL[:, 0, pi, units.index('B')]
        stat('cos_wA_wB_true_same', cos(wA, wB), 'A·B', p, 'true'); stat('cos_wA_wB_true_cross', cos(wA, wB[perm]), 'A·B', p, 'true')
        # does Δ_A point along the gold direction that Δ_B pushes? cos(Δ_A, Δ_B) restricted: projection of Δ_A on unit Δ_B
    CM = np.zeros((2, 2, 3, len(LAY), len(LAY)))                                                      # pos, same/cross, group(all,T,C)
    Dly = Dl[:, :, :len(LAY)]
    for pi in range(2):
        for i in range(len(LAY)):
            for j in range(len(LAY)):
                s_ = cos(Dly[:, pi, i], Dly[:, pi, j]); c_ = cos(Dly[:, pi, i], Dly[perm, pi, j])
                for gi, gm in enumerate((np.ones(N, bool), T, Cn)): CM[pi, 0, gi, i, j] = s_[gm].mean(); CM[pi, 1, gi, i, j] = c_[gm].mean()
    np.savez(out / 'cosine_matrix.npz', CM=CM, layers=np.array(LAY), axes=np.array(['pos(P0,PS)', 'same/cross', 'group(all,target,control)', 'layer', 'layer']))
    cmr = []
    for pi, p in enumerate(POS):
        for si, sn in enumerate(('same', 'cross')):
            for gi, gn in enumerate(('all', 'target', 'control')):
                for i, l in enumerate(LAY):
                    cmr.append(dict(pos=p, pairing=sn, group=gn, layer=l, **{f'L{m}': CM[pi, si, gi, i, j] for j, m in enumerate(LAY)}))
    pd.DataFrame(cmr).to_csv(out / 'cosine_matrix.csv', index=False)
    st_ = pd.DataFrame(rows); st_.to_csv(out / 'stats.csv', index=False)
    # top tokens: most frequent top-50 tokens in band A / B, true write and delta, PS / P0, target
    tt = []
    topr = top.reshape(N, len(CN), 2, len(units), K)
    for u in ('A', 'B'):
        for pi, p in enumerate(POS):
            for c, cn in enumerate(CN):
                if cn not in ('true', 'delta'): continue
                for gn, gm in (('target', T), ('control', Cn)):
                    ids, cnt = np.unique(topr[gm, c, pi, units.index(u)], return_counts=True); o = np.argsort(-cnt)[:25]
                    tt.append(dict(unit=u, pos=p, cond=cn, group=gn, top=[(txt[ids[k]], CATS[cat[ids[k]]], round(cnt[k] / gm.sum(), 3)) for k in o]))
    meta = dict(created=time.strftime('%Y-%m-%dT%H:%M:%S'), script_sha256=sha(__file__), rules_sha256=rs, files=files, n=N, n_target=int(T.sum()),
                n_control=int(Cn.sum()), nb=a.nb, seed=SEED, base_vocab=dict(zip(CATS, base_vocab)), base_random=dict(zip(CATS, base_rand)),
                checks=checks, runtime_s=round(time.monotonic() - t0))
    (out / 'meta.json').write_text(json.dumps(meta, indent=1, default=str)); (out / 'top_tokens.json').write_text(json.dumps(tt, indent=1, ensure_ascii=False))
    np.savez(out / 'perpaper.npz', paper_id=pids, group=grp, shares=sh.astype(np.float32), gold_rank=gr.astype(np.float32), namep=NAMEP.astype(np.float32),
             norm=NORM.astype(np.float32), conds=np.array(CN), units=np.array(units), cats=np.array(CATS))
    log('DONE', json.dumps(checks, default=str), meta['runtime_s'], 's')


if __name__ == '__main__':
    main()
