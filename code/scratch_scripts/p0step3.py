"""Stage 13 p0why step 3 (EXPLORATORY, post hoc, not pre-registered; new file 2026-12-02): output-side intervention at P0.

Only position P0 (last prompt token, predicts the first author's first token), only the MLP block outputs of L56-L63, only the
prefill pass. Arms (13): none; own_b{2,3,5} (add (beta-1) * (mlp_true - mlp_false0) of the same paper); wrongdir_b* (another
same-group paper's difference, rescaled per layer to the own norm); rand_b* (random direction, same per-layer norm); sec_gold
(gold first-token direction gamma*W_U[gold], added DLA = PS-minus-P0 mean title-specific push split by PS's layer profile);
sec_wrongtok (model's argmax wrong first token, same magnitude); sec_rand (random, same magnitude). Sanity rows: false_0 and
delete prompts without intervention. Outcomes: teacher-forced rank at P0 and greedy generation (a16 generate, 16 tokens).
Reading rules (written before data; analysis checks the sha256):
  381_stage13/summary_p0why/step3_rules_written_before_data.md
Commands:
  python p0step3.py config                         (CPU: secondary magnitude/profile from stored g1 -> raw/p0step3/config)
  python p0step3.py run --shards 0 [--max-minutes]  (GPU)
  P0S3_ROOT=DIR python p0step3.py tiny --shards 0 --npap 4   (random tiny model, CPU; full pipeline incl. analysis via analyze)
  python p0step3.py analyze [--root DIR] [--out DIR]   (CPU)
Checks are WARN only; only code crashes exit non-zero.
"""
import argparse, hashlib, json, os, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A
import genbattery as GB

ROOT = Path(os.environ.get('P0S3_ROOT', A.R13 / 'raw/p0step3'))
OUT = A.R13 / 'summary_p0why'
RULES = OUT / 'step3_rules_written_before_data.md'
RULES_SHA = 'a2df6dd6d1feccb0aff4d903d3cc636549c6b1a490b5c0e60f9af53fa07d524a'
L = list(range(56, 64)); BETAS = [2, 3, 5]; MAXNEW = 16
ARMS = (['none'] + [f'{k}_b{b}' for k in ('own', 'wrongdir', 'rand') for b in BETAS] + ['sec_gold', 'sec_wrongtok', 'sec_rand'])
NPAP = None


def log(*x): A.log('p0step3', *x)


def seed_of(pid, salt=0): return (int(hashlib.sha256(f'{pid}|{salt}'.encode()).hexdigest()[:8], 16))


# ------------------------------------------------------------------ config (CPU, stored g1)
def config():
    f = ROOT / 'config/sec_profile.json'
    if f.exists(): return json.loads(f.read_text())
    s = A.sample(); grp = dict(zip(s.paper_id, s.group))
    T, F, P = [], [], []
    for fn in sorted((A.R13 / 'raw/genbattery/g1').glob('shard_*.npz')):
        z = np.load(fn); T.append(z['true__dla_mlp'].astype(float)); F.append(z['false_0__dla_mlp'].astype(float)); P += list(z['paper_id'])
    T, F = np.concatenate(T), np.concatenate(F); tg = np.array([grp.get(p) == 'target' for p in P])
    ts = (T - F)[tg][:, L]                                       # [n_t, 8, 3]
    mPS = np.nanmean(ts[:, :, 1], 0); mP0 = np.nanmean(ts[:, :, 0], 0)
    w = mPS.copy(); warn = []
    if (w <= 0).any(): warn.append(f'non-positive PS TS layers {list(np.array(L)[w <= 0])} set to 0'); w = np.clip(w, 0, None)
    w = w / w.sum(); M = float(mPS.sum() - mP0.sum())
    if abs(mPS.sum() - 2.871) > 0.005 or abs(mP0.sum() - 0.578) > 0.005: warn.append(f'sums differ from step 1a: PS {mPS.sum():.4f} P0 {mP0.sum():.4f}')
    for x in warn: log('WARN config', x)
    cfg = dict(M=M, w=w.tolist(), layers=L, sum_TS_PS=float(mPS.sum()), sum_TS_P0=float(mP0.sum()), TS_PS=mPS.tolist(), TS_P0=mP0.tolist(),
               n_target=int(tg.sum()), n_g1_shards=len(sorted((A.R13 / 'raw/genbattery/g1').glob('shard_*.npz'))), warn=warn,
               rules_sha256=RULES_SHA, created=time.strftime('%Y-%m-%dT%H:%M:%S'))
    f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(cfg, indent=1)); print(json.dumps(cfg, indent=1))
    return cfg


# ------------------------------------------------------------------ GPU compute
def setup(C):
    if getattr(C, '_s3', False): return
    m = C.model
    C.prompts['delete'] = C.s10.condition_prompts(A.R10, C.papers, 'delete')[0]
    C.WU = m._lm_head.weight; C.gam = m._final_norm.weight.float()
    C.eps = float(getattr(m._final_norm, 'variance_epsilon', getattr(m._final_norm, 'eps', 1e-6)))
    C.G16 = A.load_mod(A.H / '14_groups/prereg16_a16.py', 'a16_s3')
    C.cfg3 = config(); C.g1ref = {}
    if not C.tiny:
        for f in sorted((A.R13 / 'raw/genbattery/g1').glob('shard_*.npz')):
            z = np.load(f)
            for i, p in enumerate(z['paper_id']): C.g1ref[p] = (float(z['true__gold_logit'][i, 0]), float(z['true__rank_final'][i, 0]))
    C._s3 = True


def mlp_hooks(C, rec=None, add=None, prefill_only=True, counter=None):
    """hooks on layers[l].mlp for l in L. rec: dict -> stores MLP output at the last position (batch row 0, fp32 cpu).
    add: tensor [B, 8, d] added at the last position on the prefill pass (seq len > 1)."""
    torch = C.torch; hooks = []
    for li, l in enumerate(L):
        def hk(mod, i_, o, li=li, l=l):
            t = o if torch.is_tensor(o) else o[0]
            if prefill_only and t.shape[1] == 1: return o
            if counter is not None: counter[l] = counter.get(l, 0) + 1
            if rec is not None: rec[l] = t[0, -1].float().cpu().clone()
            if add is not None:
                t[:, -1] = (t[:, -1].float() + add[:, li].to(t.device, torch.float32)).to(t.dtype)
            return o
        hooks.append((C.model.layers[l].mlp, hk))
    return hooks


def clean_run(C, ids, gold):
    """batch-1 forward recording MLP outputs at P0 (L56-63) and h63 at P0 -> (mlp [8, d], rinv, logits [V], rank)."""
    torch = C.torch; rec = {}
    lg, acts = A.final_logits(C, ids, [len(ids) - 1], hooks=mlp_hooks(C, rec=rec), record_layers=[63])
    h = acts[63][0, -1].float(); rinv = float(torch.rsqrt(h.pow(2).mean() + C.eps))
    lg = lg[0, 0]; gv = lg[gold]; rk = int((lg > gv).sum()) + 1
    return torch.stack([rec[l] for l in L]), rinv, lg, rk


def derange(pids, groups, rng):
    """partner within the same group (and shard); seeded derangement on sorted ids."""
    part = {}; warn = []
    for g in sorted(set(groups)):
        idx = sorted([p for p, gg in zip(pids, groups) if gg == g])
        if len(idx) < 2:
            others = sorted([p for p in pids if p not in idx]); warn += idx
            for p in idx: part[p] = others[int(rng.integers(len(others)))] if others else p
            continue
        while True:
            sh = list(rng.permutation(idx))
            if all(a != b for a, b in zip(idx, sh)): break
        part.update(dict(zip(idx, sh)))
    return part, warn


def compute(C, k):
    setup(C); torch = C.torch; m = C.model; hf = m._hf_model; cfg = C.cfg3
    pids = GB.papers_of('g1', k)
    if NPAP: pids = pids[:NPAP]
    smp = A.sample(); grp = dict(zip(smp.paper_id, smp.group))
    keep, chs = [], {}
    for pid in pids:
        c = {cd: GB.chain(C, pid, cd) for cd in ('true', 'false_0', 'delete')}
        if any(v is None for v in c.values()): continue
        keep.append(pid); chs[pid] = c
    dev_u = C.WU.device; Wv = torch.tensor(cfg['w'], dtype=torch.float32); Mmag = cfg['M']
    # ---- phase 1: clean runs
    clean = {}; chk = dict(parity_dlogit=[], parity_dlog10=[], prefix_maxdiff=[], firstgen_eq_argmax=[], sanity_rows=0, hook_prefill_calls=[])
    for pid in keep:
        cT = chs[pid]['true']; gold = cT['gold']['P0']
        idsT = cT['ids'][:cT['lp']]; idsF = chs[pid]['false_0']['ids'][:chs[pid]['false_0']['lp']]; idsD = chs[pid]['delete']['ids'][:chs[pid]['delete']['lp']]
        mT, rinv, lgT, rkT = clean_run(C, idsT, gold)
        mF, _, lgF, rkF = clean_run(C, idsF, gold)
        lgD = A.final_logits(C, idsD, [len(idsD) - 1])[0, 0]
        l2 = lgT.clone(); l2[gold] = -float('inf'); wrong = int(l2.argmax())
        clean[pid] = dict(mT=mT, mF=mF, d=mT - mF, rinv=rinv, gold=gold, wrong=wrong, rkT=rkT,
                          rkF=rkF, rkD=int((lgD > lgD[gold]).sum()) + 1, glF=float(lgF[gold]), glD=float(lgD[gold]),
                          idsT=idsT, idsF=idsF, idsD=idsD)
        if pid in C.g1ref:
            g0, r0 = C.g1ref[pid]; chk['parity_dlogit'].append(abs(float(lgT[gold]) - g0)); chk['parity_dlog10'].append(abs(np.log10(rkT) - np.log10(r0)))
    part, pwarn = derange(keep, [grp[p] for p in keep], np.random.default_rng(3 + 1000 * k))
    if pwarn: log('WARN partner outside group for', pwarn)
    # ---- phase 2: interventions
    R = {x: [] for x in ('rank', 'gold_logit', 'lse', 'argmax', 'D', 'dlogit_vs_none', 'gen_ids', 'gen_text', 'gen_stop')}
    META = {x: [] for x in ('gold', 'wrong', 'partner', 'rinv', 'dnorm', 'ts_dla_own', 'Ugold_norm', 'rank_clean', 'rank_f0', 'rank_del', 'gl_f0', 'gl_del')}
    for pi_, pid in enumerate(keep):
        c = clean[pid]; d = c['d']; dq = clean[part[pid]]['d']; nd = d.norm(dim=-1)                      # [8, d], [8]
        Ug = (C.WU[c['gold']].float() * C.gam.to(dev_u)).cpu(); Uw = (C.WU[c['wrong']].float() * C.gam.to(dev_u)).cpu()
        ug, uw = Ug / Ug.norm(), Uw / Uw.norm()
        g = torch.Generator().manual_seed(seed_of(pid, 1)); rnd = torch.randn(len(L), d.shape[1], generator=g); rnd = rnd / rnd.norm(dim=-1, keepdim=True)
        g2 = torch.Generator().manual_seed(seed_of(pid, 2)); r2 = torch.randn(d.shape[1], generator=g2); r2 = r2 / r2.norm()
        cl = Mmag * Wv / (Ug.norm() * c['rinv'])                                                            # [8]
        V = []
        for a in ARMS:
            if a == 'none': v = torch.zeros_like(d)
            elif a.startswith('own_'): v = (int(a[-1]) - 1) * d
            elif a.startswith('wrongdir_'): v = (int(a[-1]) - 1) * nd[:, None] * dq / dq.norm(dim=-1, keepdim=True).clamp_min(1e-12)
            elif a.startswith('rand_'): v = (int(a[-1]) - 1) * nd[:, None] * rnd
            elif a == 'sec_gold': v = cl[:, None] * ug[None]
            elif a == 'sec_wrongtok': v = cl[:, None] * uw[None]
            else: v = cl[:, None] * r2[None]
            V.append(v)
        V = torch.stack(V)                                                                                  # [13, 8, d]
        D = (V @ Ug).sum(-1) * c['rinv']                                                                     # [13] linearised added gold DLA
        ids = c['idsT']; B = len(ARMS)
        lg, acts = A.final_logits(C, ids, [len(ids) - 1], batch=B, hooks=mlp_hooks(C, add=V), record_layers=[55, 63])
        lg = lg[:, 0]; gv = lg[:, c['gold']]
        rk = ((lg > gv[:, None]).sum(-1) + 1).cpu().numpy(); lse = torch.logsumexp(lg, -1).cpu().numpy()
        am = lg.argmax(-1).cpu().numpy()
        # check: layers < 56 and positions < P0 unchanged across arms (prefill only at P0)
        dd = max(float((acts[55] - acts[55][:1]).abs().max()), float((acts[63][:, :-1] - acts[63][:1, :-1]).abs().max())); acts = None
        chk['prefix_maxdiff'].append(dd)
        if C.tiny: assert dd < 1e-4, f'intervention leaked outside P0 / before L56: {dd}'
        # generation (hooks on the prefill only)
        cnt = {}; hs = []
        try:
            for mod, fn in mlp_hooks(C, add=V, counter=cnt): hs.append(mod.register_forward_hook(fn))
            gens = C.G16.generate(hf, C.tok, [ids] * B, torch, bs=B, max_new=MAXNEW)
        finally:
            for h in hs: h.remove()
        chk['hook_prefill_calls'].append(sorted(set(cnt.values())))
        if C.tiny: assert set(cnt.values()) == {1} and len(cnt) == len(L), f'prefill hook calls {cnt}'
        fg = [(gi[0][0] if gi[0] else -1) for gi in gens]; chk['firstgen_eq_argmax'] += [int(a == b) for a, b in zip(fg, am)]
        R['rank'].append(rk); R['gold_logit'].append(gv.float().cpu().numpy()); R['lse'].append(lse); R['argmax'].append(am)
        R['D'].append(D.numpy()); R['dlogit_vs_none'].append((gv - gv[0]).float().cpu().numpy())
        R['gen_ids'].append([json.dumps(gi[0]) for gi in gens]); R['gen_text'].append([gi[1] for gi in gens]); R['gen_stop'].append([gi[2] for gi in gens])
        META['gold'].append(c['gold']); META['wrong'].append(c['wrong']); META['partner'].append(part[pid]); META['rinv'].append(c['rinv'])
        META['dnorm'].append(nd.numpy()); META['ts_dla_own'].append(float((d @ Ug).sum() * c['rinv'])); META['Ugold_norm'].append(float(Ug.norm()))
        META['rank_clean'].append(c['rkT']); META['rank_f0'].append(c['rkF']); META['rank_del'].append(c['rkD']); META['gl_f0'].append(c['glF']); META['gl_del'].append(c['glD'])
    # ---- sanity rows: greedy on false_0 / delete prompts (no intervention), batched over the shard
    sp = [clean[p]['idsF'] for p in keep] + [clean[p]['idsD'] for p in keep]
    sg = C.G16.generate(hf, C.tok, sp, torch, bs=25, max_new=MAXNEW) if sp else []
    n = len(keep); chk['sanity_rows'] = len(sg)
    dct = {k_: np.array(v) for k_, v in R.items()}
    dct.update({k_: np.array(v) for k_, v in META.items()})
    dct.update(paper_id=np.array(keep), arms=np.array(ARMS),
               san_gen_ids=np.array([json.dumps(x[0]) for x in sg]).reshape(2, n) if n else np.zeros((2, 0), str),
               san_gen_text=np.array([x[1] for x in sg]).reshape(2, n) if n else np.zeros((2, 0), str), san_conds=np.array(['false_0', 'delete']))
    ck = dict(n_papers=n, partner_outside_group=pwarn)
    if chk['parity_dlogit']:
        a_ = np.array(chk['parity_dlogit']); b_ = np.array(chk['parity_dlog10'])
        ck.update(parity_clean_vs_g1_dlogit_share_le_0p5=float((a_ <= 0.5).mean()), parity_clean_vs_g1_mean_abs_dlog10=float(b_.mean()))
        if (a_ <= 0.5).mean() < 0.95 or b_.mean() > 0.05: log('WARN parity clean true run vs g1', json.dumps(ck))
    if n:
        r_none = dct['rank'][:, 0]; rc = np.array(META['rank_clean'])
        ck['none_batch13_vs_clean_mean_abs_dlog10'] = float(np.abs(np.log10(r_none) - np.log10(rc)).mean())
        ck['prefix_maxdiff_max'] = float(max(chk['prefix_maxdiff'])); ck['firstgen_eq_argmax'] = float(np.mean(chk['firstgen_eq_argmax']))
        ck['hook_prefill_calls'] = sorted({x for y in chk['hook_prefill_calls'] for x in y})
        Ds = dct['D'][:, ARMS.index('sec_gold')]; ck['sec_gold_D_mean'] = float(Ds.mean()); ck['M'] = Mmag
        if abs(Ds.mean() - Mmag) > 0.1 * abs(Mmag): log('WARN sec_gold realised D vs M', Ds.mean(), Mmag)
        if ck['firstgen_eq_argmax'] < 0.98: log('WARN first generated token != TF argmax share', 1 - ck['firstgen_eq_argmax'])
        if ck['none_batch13_vs_clean_mean_abs_dlog10'] > 0.05: log('WARN none(batch 13) vs clean batch-1 rank', ck['none_batch13_vs_clean_mean_abs_dlog10'])
        if not C.tiny and ck['prefix_maxdiff_max'] > 0.5: log('WARN prefix (L55 / positions < P0) differs across arms', ck['prefix_maxdiff_max'])
    return dct, dict(check=ck, exploratory=True, rules_sha256=RULES_SHA, cfg=cfg)


# ------------------------------------------------------------------ analysis (CPU)
def analyze(root, out):
    import pandas as pd
    h = A.sha(RULES)
    if h != RULES_SHA: raise SystemExit(f'step-3 rules file changed: {h}')
    G16 = A.load_mod(A.H / '14_groups/prereg16_a16.py', 'a16_s3a')
    fs = sorted(Path(root).glob('shard_*.npz'))
    if not fs: raise SystemExit('no shards')
    Z = [dict(np.load(f, allow_pickle=False)) for f in fs]; metas = [json.loads(str(z['meta'])) for z in Z]
    cat = lambda k_: np.concatenate([z[k_] for z in Z])
    pids = cat('paper_id'); arms = list(Z[0]['arms']); n = len(pids); na = len(arms)
    rank = cat('rank').astype(float); D = cat('D'); dlog = cat('dlogit_vs_none'); gold = cat('gold')
    gen_ids = cat('gen_ids'); gen_text = cat('gen_text')
    san_text = np.concatenate([z['san_gen_text'] for z in Z], axis=1); san_ids = np.concatenate([z['san_gen_ids'] for z in Z], axis=1)
    P = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'authors']).set_index('paper_id')

    def parse(txt, pid):
        items = G16.split_items(G16.list_text(txt), 'F0'); fa = G16.authors_of(P.at[pid, 'authors'])[0]; tw = G16.words(fa)
        if not items: return False, False
        w = G16.words(items[0]); full = bool(G16.match([fa], [items[0]])[0]); sur = bool(w and tw and w[-1] == tw[-1])
        return full, sur
    FT = np.zeros((n, na)); FULL = np.zeros((n, na)); SUR = np.zeros((n, na))
    for i in range(n):
        for j in range(na):
            gi = json.loads(gen_ids[i, j]); FT[i, j] = float(bool(gi) and gi[0] == gold[i])
            FULL[i, j], SUR[i, j] = parse(gen_text[i, j], pids[i])
    SAN = {}
    for si, sc in enumerate(['false_0', 'delete']):
        ft = np.array([float(bool(json.loads(x)) and json.loads(x)[0] == g) for x, g in zip(san_ids[si], gold)])
        ps = [parse(t, p) for t, p in zip(san_text[si], pids)]
        SAN[sc] = dict(first_tok=ft, full_name=np.array([a for a, _ in ps], float), surname=np.array([b for _, b in ps], float),
                       m=A.nlr(cat('rank_f0' if sc == 'false_0' else 'rank_del')))
    Mt = A.nlr(rank); R1 = (rank == 1).astype(float)
    X = A.Boot(nb=2000, seed=18); s = A.sample(); grp = dict(zip(s.paper_id, s.group))
    tg = np.array([grp.get(p) == 'target' for p in pids]); ct = ~tg
    OUTC = dict(m=Mt, rank1=R1, first_tok=FT, full_name=FULL, surname=SUR, D=D, dlogit=dlog)
    ai = {a: arms.index(a) for a in arms}
    res = dict(n=n, n_target=int(tg.sum()), n_control=int(ct.sum()), rules_sha256=h, checks=[mm.get('check') for mm in metas], cfg=metas[0].get('cfg'))
    rows = []; BT = {}

    for oc, V in OUTC.items():
        for a in arms:
            for gname, mk in (('target', tg), ('control', ct), ('all', np.ones(n, bool))):
                lvl, bl = X.mean(pids[mk], V[mk, ai[a]]); dl, bd = X.mean(pids[mk], (V[:, ai[a]] - V[:, 0])[mk])
                BT[(oc, a, gname, 'level')] = bl; BT[(oc, a, gname, 'd_none')] = bd
                lo, hi = A.Boot.ci(bd)
                rows.append(dict(outcome=oc, arm=a, group=gname, level=lvl, d_vs_none=dl, d_lo=lo, d_hi=hi, n=int(mk.sum())))
            tcv, tcb, nb_ = X.tc(pids, V[:, ai[a]] - V[:, 0], min_n=20); BT[(oc, a, 'tc')] = tcb
            lo, hi = A.Boot.ci(tcb); rows.append(dict(outcome=oc, arm=a, group='T-C(arm-none)', level=np.nan, d_vs_none=tcv, d_lo=lo, d_hi=hi, n=nb_))
    # surname given a correct first token (ratio of sums)
    for a in arms:
        for gname, mk in (('target', tg), ('control', ct), ('all', np.ones(n, bool))):
            e, b = X.ratio(pids[mk], (SUR[:, ai[a]] * FT[:, ai[a]])[mk], FT[mk, ai[a]]); e0, b0 = X.ratio(pids[mk], (SUR[:, 0] * FT[:, 0])[mk], FT[mk, 0])
            lo, hi = A.Boot.ci(b - b0)
            rows.append(dict(outcome='surname_given_first', arm=a, group=gname, level=e, d_vs_none=e - e0, d_lo=lo, d_hi=hi, n=int(FT[mk, ai[a]].sum())))
    df = pd.DataFrame(rows); df.to_csv(out / 'step3_effects.csv', index=False)
    # paired contrasts (target)
    con = []; CB = {}
    def pc(name, a, b, oc='m', mk=tg):
        V = OUTC[oc]; e, bb = X.mean(pids[mk], (V[:, ai[a]] - V[:, ai[b]])[mk]); lo, hi = A.Boot.ci(bb); CB[(name, oc)] = bb
        con.append(dict(contrast=name, outcome=oc, est=e, lo=lo, hi=hi)); return e, lo, hi
    for oc in ('m', 'rank1', 'first_tok', 'full_name'):
        for b_ in BETAS:
            pc(f'own_b{b_}-wrongdir_b{b_}', f'own_b{b_}', f'wrongdir_b{b_}', oc); pc(f'own_b{b_}-rand_b{b_}', f'own_b{b_}', f'rand_b{b_}', oc)
        pc('sec_gold-sec_wrongtok', 'sec_gold', 'sec_wrongtok', oc); pc('sec_gold-sec_rand', 'sec_gold', 'sec_rand', oc)
    CON = pd.DataFrame(con); CON.to_csv(out / 'step3_contrasts.csv', index=False)
    T = df[df.group == 'target'].set_index(['outcome', 'arm']); C_ = CON.set_index(['contrast', 'outcome'])
    # ---- rules
    works = {}; nonspec = {}
    for b_ in BETAS:
        a = f'own_b{b_}'; x = T.loc[('m', a)]
        w1 = x.d_lo > 0; w2 = C_.loc[(f'own_b{b_}-wrongdir_b{b_}', 'm')].lo > 0; w3 = C_.loc[(f'own_b{b_}-rand_b{b_}', 'm')].lo > 0
        works[b_] = bool(w1 and w2 and w3); nonspec[b_] = bool(w1 and not (w2 and w3))
    harmful = all(T.loc[('m', f'own_b{b_}')].d_hi < 0 for b_ in BETAS)
    wb = [b_ for b_ in BETAS if works[b_]]
    bbest = max(wb or BETAS, key=lambda b_: T.loc[('m', f'own_b{b_}')].d_vs_none)
    if wb: prim = 'works'
    elif any(nonspec.values()): prim = 'nonspecific'
    elif harmful: prim = 'harmful'
    else: prim = 'fails'
    def practical(a):
        out_ = {}
        for oc in ('full_name', 'first_tok'):
            x = T.loc[(oc, a)]; out_[oc] = bool(x.d_vs_none >= 0.02 and x.d_lo > 0)
        return out_
    prac = practical(f'own_b{bbest}')
    sx = T.loc[('m', 'sec_gold')]
    sec_works = bool(sx.d_lo > 0 and C_.loc[('sec_gold-sec_wrongtok', 'm')].lo > 0 and C_.loc[('sec_gold-sec_rand', 'm')].lo > 0)
    gap_b = BT[('m', 'sec_gold', 'target', 'd_none')] - BT[('m', f'own_b{bbest}', 'target', 'd_none')]
    gap_e = sx.d_vs_none - T.loc[('m', f'own_b{bbest}')].d_vs_none
    ratio_sp = sx.d_vs_none / T.loc[('m', f'own_b{bbest}')].d_vs_none if T.loc[('m', f'own_b{bbest}')].d_vs_none > 0 else np.inf
    sec_larger = bool(A.Boot.ci(gap_b)[0] > 0 and ratio_sp >= 2)
    # ---- label-injection share (target)
    Ds_e, Ds_b = T.loc[('D', 'sec_gold')].level, BT[('D', 'sec_gold', 'target', 'level')]
    Dp = {b_: (T.loc[('D', f'own_b{b_}')].level, BT[('D', f'own_b{b_}', 'target', 'level')]) for b_ in BETAS}
    bstar = min(BETAS, key=lambda b_: abs(Dp[b_][0] - Ds_e))
    LIS = {}
    for oc in ('m', 'rank1', 'first_tok', 'full_name'):
        dp_e = T.loc[(oc, f'own_b{bstar}')].d_vs_none; dp_b = BT[(oc, f'own_b{bstar}', 'target', 'd_none')]
        ds_e = T.loc[(oc, 'sec_gold')].d_vs_none; ds_b = BT[(oc, 'sec_gold', 'target', 'd_none')]
        with np.errstate(divide='ignore', invalid='ignore'):
            mt_e = dp_e * Ds_e / Dp[bstar][0]; mt_b = dp_b * Ds_b / Dp[bstar][1]
            sh_e = 1 - mt_e / ds_e if ds_e != 0 else np.nan; sh_b = 1 - mt_b / ds_b
            eff = {}
            for b_ in BETAS:
                e_ = T.loc[(oc, f'own_b{b_}')].d_vs_none / Dp[b_][0]; bb = BT[(oc, f'own_b{b_}', 'target', 'd_none')] / Dp[b_][1]
                eff[f'e_p_b{b_}'] = [e_, *A.Boot.ci(bb)] if A.Boot.ci(Dp[b_][1])[0] > 0 else [e_, np.nan, np.nan, 'D_p CI includes 0 -> not reported as efficiency']
            eff['e_s'] = [ds_e / Ds_e, *A.Boot.ci(ds_b / Ds_b)]
        LIS[oc] = dict(primary_effect=[dp_e, *A.Boot.ci(dp_b)], secondary_effect=[ds_e, *A.Boot.ci(ds_b)], beta_star=bstar,
                       D_p_beta_star=[Dp[bstar][0], *A.Boot.ci(Dp[bstar][1])], D_s=[Ds_e, *A.Boot.ci(Ds_b)],
                       primary_matched=[mt_e, *A.Boot.ci(mt_b)], label_injection_share=[sh_e, *A.Boot.ci(sh_b)],
                       gap_decomposition=dict(gap=ds_e - dp_e, label_injection_at_equal_push=ds_e - mt_e, amount=mt_e - dp_e), **eff)
    # ---- readings
    rd = []
    if not sec_works:
        rd.append('Secondary (gold direction) does NOT work -> intervention suspect; no reading of the primary beyond description (rule).')
    else:
        if prim == 'works':
            rd.append(f'R1: primary works (β {wb}; best β={bbest}) and beats wrong-direction and random controls -> P0\'s own write-out is a limiting step'
                      + ('; it changes what is written (' + ', '.join(k_ for k_, v in prac.items() if v) + ')' if any(prac.values()) else '; but it moves the rank, not the written answer (practical-size rule not met)'))
        elif prim in ('fails', 'nonspecific'):
            rd.append(f'R2: primary {prim} (own−none / controls), secondary works -> the bottleneck is the direction, not the amount, of what P0\'s late MLPs write (the secondary is a positive control that supplies the label)')
        elif prim == 'harmful':
            rd.append('R4: primary harmful at every β (generic damage, output-side analogue of addendum 21); secondary works -> direction, not amount')
        if prim == 'works' and sec_larger:
            sh = LIS['m']['label_injection_share']
            rd.append(f'User rule: secondary clearly larger than primary (gap {gap_e:+.3f} m, ratio {ratio_sp:.1f}). Label-injection share (Δm, matched gold push at β*={bstar}) = {sh[0]:.2f} [{sh[1]:.2f}, {sh[2]:.2f}]: that fraction of the secondary effect comes from directly giving the answer; the primary effect ({T.loc[("m", f"own_b{bbest}")].d_vs_none:+.3f}) is reported on its own and not credited to the secondary test.')
    tcx = T.loc[('m', f'own_b{bbest}')]
    tcr = df[(df.group == 'T-C(arm-none)') & (df.outcome == 'm') & (df.arm == f'own_b{bbest}')].iloc[0]
    rd.append(f'R5 (T−C of own_b{bbest} − none, Δm): {tcr.d_vs_none:+.3f} [{tcr.d_lo:+.3f}, {tcr.d_hi:+.3f}] -> ' + ('paper-specific (memorised) gain' if tcr.d_lo > 0 else ('control gains more' if tcr.d_hi < 0 else 'not memory-specific / not resolved')))
    sg = T.loc[('surname_given_first', f'own_b{bbest}')]; ft = T.loc[('first_tok', f'own_b{bbest}')]
    if ft.d_lo > 0 and not (sg.d_lo > 0): rd.append(f'R6: first token improves ({ft.d_vs_none:+.3f}) but surname given a correct first token does not rise ({sg.d_vs_none:+.3f} [{sg.d_lo:+.3f}, {sg.d_hi:+.3f}]) -> the next gate is not fixed by a P0 intervention')
    res.update(primary=dict(verdict=prim, works_by_beta=works, nonspecific_by_beta=nonspec, harmful=harmful, beta_best=bbest, practical=prac),
               secondary=dict(works=sec_works, clearly_larger=sec_larger, gap_m=gap_e, gap_ci=list(A.Boot.ci(gap_b)), ratio=ratio_sp),
               label_injection=LIS, reading=rd,
               sanity={sc: {k_: [float(np.mean(v[tg])), *A.Boot.ci(X.mean(pids[tg], v[tg])[1])] for k_, v in d_.items()} for sc, d_ in SAN.items()})
    json.dump(res, open(out / 'step3_results.json', 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else (bool(o) if isinstance(o, np.bool_) else str(o)))
    # per-paper table
    pp = pd.DataFrame({'paper_id': np.repeat(pids, na), 'group': np.repeat([grp.get(p) for p in pids], na), 'arm': np.tile(arms, n),
                       'rank': rank.ravel(), 'D': D.ravel(), 'dlogit': dlog.ravel(), 'first_tok': FT.ravel(), 'full_name': FULL.ravel(), 'surname': SUR.ravel(),
                       'text': gen_text.ravel()})
    pp.to_parquet(out / 'step3_perpaper.parquet', index=False)
    figure(df, out)
    report(df, CON, res, out)
    print('\n'.join(rd))


def figure(df, out):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    T = df[df.group == 'target']
    ocs = [('m', 'Δ log10(1/rank) at P0 (teacher-forced)'), ('rank1', 'Δ rank-1 at P0'), ('first_tok', 'Δ first token correct (greedy)'), ('full_name', 'Δ full first-author name correct (greedy)')]
    fig, axs = plt.subplots(1, 4, figsize=(17, 4.2))
    col = dict(own='#1f5fbf', wrongdir='#d9822b', rand='#7a7a7a', sec_gold='#2e9e4f', sec_wrongtok='#b23a48', sec_rand='#a0a0a0')
    for ax, (oc, lab) in zip(axs, ocs):
        x = T[T.outcome == oc].set_index('arm')
        for k in ('own', 'wrongdir', 'rand'):
            ys = [0] + [x.at[f'{k}_b{b}', 'd_vs_none'] for b in BETAS]; lo = [0] + [x.at[f'{k}_b{b}', 'd_lo'] for b in BETAS]; hi = [0] + [x.at[f'{k}_b{b}', 'd_hi'] for b in BETAS]
            ax.plot([1] + BETAS, ys, 'o-', color=col[k], label={'own': 'own Δ (primary)', 'wrongdir': 'other paper Δ (same norm)', 'rand': 'random (same norm)'}[k])
            ax.fill_between([1] + BETAS, lo, hi, color=col[k], alpha=0.15)
            ax.annotate(k, (BETAS[-1], ys[-1]), textcoords='offset points', xytext=(4, 0), color=col[k], fontsize=8)
        for j, k in enumerate(('sec_gold', 'sec_wrongtok', 'sec_rand')):
            xx = 6.3 + 0.35 * j; y = x.at[k, 'd_vs_none']
            ax.errorbar([xx], [y], yerr=[[y - x.at[k, 'd_lo']], [x.at[k, 'd_hi'] - y]], fmt='s', color=col[k], label={'sec_gold': 'gold direction (uses label)', 'sec_wrongtok': 'wrong-token direction', 'sec_rand': 'random (sec. norm)'}[k])
            ax.annotate(f'{y:+.2f}', (xx, y), textcoords='offset points', xytext=(4, 2), fontsize=7, color=col[k])
        ax.axhline(0, color='k', lw=0.6); ax.axvline(5.8, color='#cccccc', lw=0.8, ls='--')
        ax.set_xticks([1, 2, 3, 5, 6.65]); ax.set_xticklabels(['1', '2', '3', '5', 'sec.']); ax.set_xlabel('β (primary) | secondary arms'); ax.set_title(lab, fontsize=9)
    axs[0].legend(fontsize=7, loc='upper left')
    fig.suptitle('Step 3 (EXPLORATORY): intervention on P0 late-MLP write-out (L56–L63), target papers, arm − none, team bootstrap 95% CI', fontsize=10)
    fig.tight_layout(); fig.savefig(out / 'step3_effect_vs_beta.png', dpi=130); plt.close(fig)


def report(df, CON, res, out):
    T = df[df.group == 'target'].set_index(['outcome', 'arm']); TC = df[df.group == 'T-C(arm-none)'].set_index(['outcome', 'arm'])
    md = ['# p0why step 3 — output-side intervention at P0 (EXPLORATORY; not pre-registered)\n',
          f"Rules written before data: step3_rules_written_before_data.md (sha256 {res['rules_sha256'][:16]}…, verified). n = {res['n']} papers "
          f"({res['n_target']} target / {res['n_control']} control). Intervention: position P0 only, MLP outputs L56–L63, prefill pass only. "
          f"Secondary magnitude M = {res['cfg']['M']:+.3f} logits (PS − P0 mean TS, target, g1). Team bootstrap 2,000.\n",
          '## Results per arm (target papers; level and arm − none [95% CI]; T−C = within-bin target − control of arm − none)\n',
          '| arm | m level | Δm vs none | rank-1 | Δrank-1 | first tok (gen) | Δfirst tok | full name | Δfull name | surname given first tok | added gold DLA D | Δ gold logit | T−C of Δm |',
          '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for a in ARMS:
        g = lambda oc: T.loc[(oc, a)]
        f = lambda x: f'{x.d_vs_none:+.3f} [{x.d_lo:+.3f}, {x.d_hi:+.3f}]'
        t_ = TC.loc[('m', a)]
        md.append(f"| {a} | {g('m').level:.3f} | {f(g('m'))} | {g('rank1').level:.3f} | {f(g('rank1'))} | {g('first_tok').level:.3f} | {f(g('first_tok'))} | "
                  f"{g('full_name').level:.3f} | {f(g('full_name'))} | {g('surname_given_first').level:.3f} ({g('surname_given_first').d_vs_none:+.3f}) | {g('D').level:+.3f} | {g('dlogit').level:+.3f} | {t_.d_vs_none:+.3f} [{t_.d_lo:+.3f}, {t_.d_hi:+.3f}] |")
    md += ['', '## Paired contrasts (target)\n', '| contrast | outcome | est [95% CI] |', '|---|---|---|']
    for r in CON.itertuples(): md.append(f'| {r.contrast} | {r.outcome} | {r.est:+.3f} [{r.lo:+.3f}, {r.hi:+.3f}] |')
    md += ['', '## Sanity rows (no intervention, target)\n']
    for sc, d_ in res['sanity'].items(): md.append(f'- {sc}: ' + '; '.join(f'{k} {v[0]:.3f}' for k, v in d_.items()))
    md += ['', '## Rule verdicts\n', f"- Primary: **{res['primary']['verdict']}** (works by β {res['primary']['works_by_beta']}; nonspecific {res['primary']['nonspecific_by_beta']}; best β {res['primary']['beta_best']}; practical {res['primary']['practical']})",
           f"- Secondary works: **{res['secondary']['works']}**; clearly larger than primary: {res['secondary']['clearly_larger']} (gap Δm {res['secondary']['gap_m']:+.3f} [{res['secondary']['gap_ci'][0]:+.3f}, {res['secondary']['gap_ci'][1]:+.3f}], ratio {res['secondary']['ratio']:.2f})",
           '', '## Label-injection share (user rule; target)\n',
           '| outcome | primary effect (β*) | secondary effect | D_p(β*) | D_s | primary rescaled to D_s | label-injection share | e_p (per unit D) β2/β3/β5 | e_s |', '|---|---|---|---|---|---|---|---|---|']
    fm = lambda v: f'{v[0]:+.3f} [{v[1]:+.3f}, {v[2]:+.3f}]'
    for oc, x in res['label_injection'].items():
        ep = ' / '.join(f"{x[f'e_p_b{b}'][0]:+.3f}" for b in BETAS)
        md.append(f"| {oc} | {fm(x['primary_effect'])} (β*={x['beta_star']}) | {fm(x['secondary_effect'])} | {fm(x['D_p_beta_star'])} | {fm(x['D_s'])} | {fm(x['primary_matched'])} | {fm(x['label_injection_share'])} | {ep} | {x['e_s'][0]:+.3f} |")
    md += ['', '## Reading (pre-written rules)\n'] + [f'- {r}' for r in res['reading']]
    md += ['', '## Checks (WARN only)\n'] + [f'- shard {i}: {json.dumps(c)}' for i, c in enumerate(res['checks'][:3])] + [f'- … {len(res["checks"])} shards']
    md += ['', '![effect vs beta](step3_effect_vs_beta.png)', '',
           'Limits: exploratory, one sample / prompt format; β grid coarse; linearised DLA ignores the final-norm change; wrong-direction partner from the same shard; '
           'greedy only (16 tokens); the secondary arm uses the answer label by design and is a positive control, not a mechanism.']
    (out / 'step3_report.md').write_text('\n'.join(md))


def main():
    global NPAP
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--shards', default='all')
    ap.add_argument('--max-minutes', type=float, default=40); ap.add_argument('--npap', type=int)
    ap.add_argument('--root'); ap.add_argument('--out')
    a = ap.parse_args(); NPAP = a.npap
    if a.cmd == 'config': config(); return
    if a.cmd == 'analyze':
        root = Path(a.root) if a.root else ROOT; out = Path(a.out) if a.out else OUT; out.mkdir(parents=True, exist_ok=True)
        analyze(root, out); return
    tiny = a.cmd == 'tiny'
    if tiny: assert 'P0S3_ROOT' in os.environ, 'tiny needs P0S3_ROOT'
    units = A.parse_shards(None if a.shards == 'all' else a.shards, GB.NSH)
    t0 = time.monotonic()
    miss, C = A.work(units, lambda k: ROOT / f'shard_{k:03d}.npz', compute, max_minutes=a.max_minutes, tiny=tiny, tag='p0step3')
    log('TIMING total_s', round(time.monotonic() - t0, 1), 'missing', miss)


if __name__ == '__main__':
    main()
