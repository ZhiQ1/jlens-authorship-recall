"""E2-ext follow-up (prereg addendum 36, 391_groups/config/prereg_addendum36.md): nonlinear writer G_nl. New file 2026-12-01.

Imports e2ext.py (addendum 35) read-only and reuses its stored fit data, folds, forward helpers and analysis helpers.
Commands
  fit      (GPU) shared-trunk MLP Δs -> Δo_57..61, inner team-CV over H x dropout x epochs, team-fold cross-fitting, + shuffled
  work     (GPU) [--shards S] nl pass: none, G_nl, G_nl_sh, M, beta0_G  -> raw/e2ext/pass_nl/
  analyze  (CPU) decision rule of addendum 36 section 6 -> summary_e2ext/e2ext_nl_report.md, verdict_nl.json
  tiny     (CPU) --root DIR (an addendum 35 tiny root with raw/fit, raw/pass1, raw/config): oracle / zero / shuffled checks
"""
import argparse, copy, hashlib, json, os, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A
import e2ext as E

ADD36 = A.R391 / 'config/prereg_addendum36.md'
HGRID = [1024, 4096]; PGRID = [0.0, 0.2]; MAX_EP = 40; LR = 3e-4; WD = 1e-2; BS = 256; SEED = 36
ARMS = [dict(name='none'), dict(name='G_nl', mlp=E._mall('G')), dict(name='G_nl_sh', mlp=E._mall('GS')), dict(name='M', mlp=E._mall('T')),
        dict(name='beta0_G', mlp=E._mall('G0'))]
NAMES = [a['name'] for a in ARMS]
_S = {}


def log(*x): A.log('e2ext_nl', *x)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check36():
    f = Path(str(ADD36) + '.sha256')
    if not f.exists(): raise SystemExit('ADDENDUM 36 NOT LOCKED')
    if f.read_text().split()[0] != sha(ADD36): raise SystemExit('ADDENDUM 36 CHANGED')


# ------------------------------------------------------------------ model
def make_net(d, H, p, nl):
    import torch.nn as nn
    return nn.Sequential(nn.Linear(d, H), nn.GELU(), nn.Dropout(p), nn.Linear(H, H), nn.GELU(), nn.Dropout(p), nn.Linear(H, nl * d))


class NL:
    """trained map: predict(ds [n, d] tensor) -> [n, nl, d] float32 with g(0) = 0."""
    def __init__(self, net, sx, sy, d, nl):
        self.net, self.sx, self.sy, self.d, self.nl = net.eval(), float(sx), np.asarray(sy, np.float32), d, nl

    def predict(self, x):
        import torch
        with torch.no_grad():
            dev = next(self.net.parameters()).device; x = x.to(dev).float() / self.sx
            out = self.net(x) - self.net(torch.zeros(1, x.shape[1], device=dev))
            return out.view(len(x), self.nl, self.d) * torch.tensor(self.sy, device=dev)[None, :, None]


def train(X, Y, tr, va, H, p, epochs, d, nl, dev, log_every=False):
    """X [N, d] fp16 tensor, Y [N, nl, d] fp16 tensor (on dev); tr / va index tensors. Returns net, per-epoch val loss, scales."""
    import torch
    torch.manual_seed(SEED); g = torch.Generator(device='cpu').manual_seed(SEED)
    sx = float(X[tr].float().pow(2).mean().sqrt()); sy = Y[tr].float().pow(2).mean(dim=(0, 2)).sqrt().cpu().numpy()
    syt = torch.tensor(sy, device=dev)[None, :, None]
    net = make_net(d, H, p, nl).to(dev); opt = torch.optim.AdamW(net.parameters(), lr=LR, weight_decay=WD); hist = []
    for ep in range(epochs):
        net.train(); perm = tr[torch.randperm(len(tr), generator=g).to(tr.device)]
        for s in range(0, len(perm), BS):
            b = perm[s:s + BS]; x = X[b].float() / sx; y = (Y[b].float() / syt).view(len(b), -1)
            loss = ((net(x) - net(torch.zeros(1, d, device=dev)) - y) ** 2).mean(); opt.zero_grad(); loss.backward(); opt.step()
        if va is not None:
            net.eval(); tot = 0.0
            with torch.no_grad():
                z0 = net(torch.zeros(1, d, device=dev))
                for s in range(0, len(va), 2048):
                    b = va[s:s + 2048]; tot += float(((net(X[b].float() / sx) - z0 - (Y[b].float() / syt).view(len(b), -1)) ** 2).sum())
            hist.append(tot / (len(va) * nl * d))
    return NL(net, sx, sy, d, nl), hist


def sse_layers(m, X, Y, rows):
    import torch
    sse = np.zeros(m.nl); yy = np.zeros(m.nl)
    for s in range(0, len(rows), 2048):
        b = rows[s:s + 2048]; pr = m.predict(X[b]); y = Y[b].float()
        sse += ((y - pr) ** 2).sum(dim=(0, 2)).cpu().numpy(); yy += (y ** 2).sum(dim=(0, 2)).cpu().numpy()
    return sse, yy


def fit(a=None):
    import pandas as pd, torch
    tiny = A.TINY; dev = 'cuda' if torch.cuda.is_available() else 'cpu'
    hgrid, pgrid, max_ep = (([64, 256], [0.0, 0.2], 10) if tiny else (HGRID, PGRID, MAX_EP))
    F = pd.read_parquet(E.ROOT / 'config/folds.parquet').set_index('paper_id')
    have = [k for k in range(E.NSH) if E.fitf(k, 'idx.npz').exists() and E.out_path(('pass1', k)).exists()]
    DS, DO, IX = [], [], []
    for k in have:
        z = np.load(E.fitf(k, 'idx.npz')); DS.append(np.load(E.fitf(k, 'ds.npy'), mmap_mode='r')); DO.append(np.load(E.fitf(k, 'do.npy'), mmap_mode='r'))
        IX.append(pd.DataFrame(dict(pid=z['pid'], ci=z['ci'], k=z['k'], rel=z['rel'])))
    ix = pd.concat(IX, ignore_index=True); keep = ((ix.rel >= 1) | (ix.ci == 0)).to_numpy()
    off = np.cumsum([0] + [len(x) for x in DS]); kept_full = np.where(keep)[0]
    def gather(arrs, rows):
        out = []
        for si in range(len(arrs)):
            r = rows[(rows >= off[si]) & (rows < off[si + 1])] - off[si]
            if len(r): out.append(np.asarray(arrs[si][r]))
        return np.concatenate(out)
    ds = gather(DS, kept_full); do = gather(DO, kept_full); ixk = ix.iloc[kept_full].reset_index(drop=True); del DS, DO
    ixk['fold'] = F.fold.reindex(ixk.pid).to_numpy(); ixk['sub'] = F.subfold.reindex(ixk.pid).to_numpy()
    key = {kk: i for i, kk in enumerate(zip(ixk.pid, ixk.ci, ixk.k, ixk.rel))}; pmap = F.shuffle_partner.to_dict()
    part = np.array([key.get((pmap[p], c, kk, r), -1) for p, c, kk, r in zip(ixk.pid, ixk.ci, ixk.k, ixk.rel)])
    N, nl, d = do.shape; log('nl fit rows', N, 'd', d, 'dev', dev, 'shards', len(have), 'grid', hgrid, pgrid, max_ep)
    X = torch.from_numpy(ds).to(dev); Y = torch.from_numpy(do).to(dev); del ds, do
    fold = ixk.fold.to_numpy(); sub = ixk['sub'].to_numpy(); rep, maps = [], {}
    for kind in ('real', 'shuf'):
        if kind == 'real': Xk, Yk, valid = X, Y, np.ones(N, bool)
        else:
            valid = part >= 0; Yk = Y[torch.from_numpy(np.where(valid, part, 0)).to(dev)]; Xk = X
        for f_ in (0, 1):
            t0 = time.time(); cv = {}
            for H in hgrid:
                for p in pgrid:
                    hs = []
                    for a_ in (0, 1):
                        tr = torch.from_numpy(np.where(valid & (fold == f_) & (sub == a_))[0]).to(dev); va = torch.from_numpy(np.where(valid & (fold == f_) & (sub == 1 - a_))[0]).to(dev)
                        hs.append(train(Xk, Yk, tr, va, H, p, max_ep, d, nl, dev)[1])
                    cv[(H, p)] = np.mean(hs, 0)
            (H, p), curve = min(cv.items(), key=lambda kv: kv[1].min()); E_ = int(np.argmin(curve)) + 1
            tr = torch.from_numpy(np.where(valid & (fold == f_))[0]).to(dev); ap = torch.from_numpy(np.where(valid & (fold == 1 - f_))[0]).to(dev)
            m, _ = train(Xk, Yk, tr, None, H, p, E_, d, nl, dev); maps[(kind, f_)] = m
            sse, yy = sse_layers(m, Xk, Yk, ap); sse_t, yy_t = sse_layers(m, Xk, Yk, tr)
            z0 = float(m.predict(torch.zeros(1, d)).abs().max())
            for j in range(nl):
                rep.append(dict(kind=kind, train_fold=f_, layer=E.M_LAYERS[j], H=H, dropout=p, epochs=E_, n_train=len(tr), n_apply=len(ap), sse_apply=sse[j], yy_apply=yy[j],
                                r2_heldout_applyfold=1 - sse[j] / yy[j], r2_train=1 - sse_t[j] / yy_t[j], g0_maxabs=z0,
                                cv_min=float(curve.min()), cv_grid=json.dumps({f'{k_[0]}_{k_[1]}': float(v.min()) for k_, v in cv.items()})))
            log('fit', kind, f_, 'H', H, 'p', p, 'E', E_, 'r2 apply', np.round(1 - sse / yy, 3).tolist(), f'{time.time() - t0:.0f}s')
            (E.ROOT / 'maps_nl').mkdir(parents=True, exist_ok=True)
            torch.save(dict(state=m.net.state_dict(), H=H, p=p, sx=m.sx, sy=m.sy, d=d, nl=nl, epochs=E_), E.ROOT / 'maps_nl' / f'{kind}_train{f_}.pt')
    R_ = pd.DataFrame(rep); E.SUM.mkdir(parents=True, exist_ok=True); R_.to_csv(E.SUM / 'fit_nl_report.csv', index=False)
    # linear SSE on the same application rows: SSE = (1 - R2_lin) * yy (yy recomputed here on identical rows)
    print(R_.drop(columns=['cv_grid']).to_string()); return R_


def load_nl(C):
    import pandas as pd, torch
    if 'm' in _S: return _S['m']
    dev = next(C.model.layers[57].parameters()).device; out = {}
    F = pd.read_parquet(E.ROOT / 'config/folds.parquet'); out['fold'] = dict(zip(F.paper_id, F.fold.astype(int)))
    for kind in ('real', 'shuf'):
        for f_ in (0, 1):
            z = torch.load(E.ROOT / 'maps_nl' / f'{kind}_train{f_}.pt', map_location='cpu', weights_only=False)
            net = make_net(z['d'], z['H'], z['p'], z['nl']); net.load_state_dict(z['state']); net = net.to(dev).float()
            out[(kind, f_)] = NL(net, z['sx'], z['sy'], z['d'], z['nl'])
    _S['m'] = out; return out


# ------------------------------------------------------------------ nl forward pass
def compute_nl(C, u, oracle=False):
    torch = C.torch; sm = E.smp(); papers = sm[sm.shard == u[1]].paper_id.tolist(); maps = None if oracle else load_nl(C)
    R = dict(row_id=[], row_ctx=[], rank_true=[], lp_true=[]); per = {k: dict(rank=[], lp=[], rankF1=[], lpF1=[]) for k in range(5)}
    ctx_pid, ctx_ai, ctx_n = [], [], []; nctx = 0
    for pid in papers:
        Lt = C.layout(pid, 'true')
        for ci, (ai, rids, name) in enumerate(C.ctx[pid]):
            gold = torch.tensor(name, device=C.model.input_device)
            T = Lt['ids'] + name[:-1]; recT = E.record(C, T, [len(Lt['ids']) - 1 + j for j in range(len(name))]); rT, lT = E.score(C, recT['lg'], gold)
            recF = {c: E.record(C, C.layout(pid, c)['ids'] + name[:-1], [len(C.layout(pid, c)['ids']) - 1 + j for j in range(len(name))]) for c in A.FALSES}
            R['row_id'] += list(rids); R['row_ctx'] += [nctx] * len(name); R['rank_true'].append(rT); R['lp_true'].append(lT); ns = []
            for k, c in enumerate(A.FALSES):
                Lf = C.layout(pid, c); F = Lf['ids'] + name[:-1]; posF = [len(Lf['ids']) - 1 + j for j in range(len(name))]
                n = E.tails_for(C, pid, c) + len(name) - 1
                vals = E.context_values(C, pid, ci, recT, recF, k, n, len(F), False, 0)
                if oracle:
                    for j in E.M_LAYERS: vals[('mlp', j)]['G'] = vals[('mlp', j)]['O']; vals[('mlp', j)]['GS'] = 0 * vals[('mlp', j)]['O']
                else:
                    ds = recT['blk'][56][-n:].float() - recF[c]['blk'][56][-n:].float(); f_ = maps['fold'][pid]
                    pg = maps[('real', 1 - f_)].predict(ds); ps = maps[('shuf', 1 - f_)].predict(ds)
                    for jj, j in enumerate(E.M_LAYERS): vals[('mlp', j)]['G'] = pg[:, jj]; vals[('mlp', j)]['GS'] = ps[:, jj]
                lg = E.run_batch(C, F, posF, ARMS, n, vals)
                sc = [E.score(C, lg[i], gold) for i in range(len(ARMS))]; r1, l1 = E.score(C, recF[c]['lg'], gold)
                per[k]['rank'].append(np.stack([x[0] for x in sc], 1).astype(np.int32)); per[k]['lp'].append(np.stack([x[1] for x in sc], 1).astype(np.float32))
                per[k]['rankF1'].append(r1); per[k]['lpF1'].append(l1); ns.append(n)
            ctx_pid.append(pid); ctx_ai.append(ai); ctx_n.append(ns); nctx += 1
    d = dict(row_id=np.array(R['row_id']), row_ctx=np.array(R['row_ctx']), arms=np.array(NAMES), papers=np.array(papers), rank_true=np.concatenate(R['rank_true']),
             lp_true=np.concatenate(R['lp_true']), ctx_pid=np.array(ctx_pid), ctx_ai=np.array(ctx_ai), ctx_n=np.array(ctx_n),
             ctx_dp_ok=np.ones((nctx, 5), bool), dla=np.full((nctx, 5, 5), np.nan))
    for k in range(5):
        for key in ('rank', 'lp', 'rankF1', 'lpF1'): d[f'{key}_{k}'] = np.concatenate(per[k][key])
    ib = NAMES.index('beta0_G')
    eq = float(np.mean([(d[f'rank_{k}'][:, ib] == d[f'rank_{k}'][:, 0]).mean() for k in range(5)])); mx = max(float(np.abs(d[f'lp_{k}'][:, ib] - d[f'lp_{k}'][:, 0]).max()) for k in range(5))
    return d, dict(check=dict(beta0=dict(eq_rank=eq, max_dlp=mx, status='OK' if (eq >= 0.99 and mx <= 1.0) else 'WARN')))


def work(shards, max_minutes, C=None, kind='pass_nl', oracle=False):
    if not oracle and not (E.ROOT / 'maps_nl/real_train1.pt').exists(): raise RuntimeError('nl maps missing: run fit first')
    miss, C = A.work(E.units(kind, shards), E.out_path, lambda C, u: compute_nl(C, u, oracle), max_minutes, C=C, tiny=A.TINY, tag=f'e2ext_{kind}'); return miss, C


# ------------------------------------------------------------------ analysis
def analyze(a=None):
    import pandas as pd
    if not A.TINY: check36()
    B = A.Boot(); grp = B.meta.group_tight
    PN, P2 = E.load_pass('pass_nl'), E.load_pass('pass2')
    TN = E.paper_tables(PN, ['G_nl', 'G_nl_sh', 'M']); T2 = E.paper_tables(P2, ['G', 'M'])
    allp = np.intersect1d(TN[0].index.to_numpy(), T2[0].index.to_numpy())
    g_ = grp.reindex(allp).to_numpy(); sel = {'target': allp[g_ == 'target'], 'control': allp[g_ == 'control'], 'all': allp}
    f = lambda e, b: f'{e:+.3f} [{B.ci(b)[0]:+.3f}, {B.ci(b)[1]:+.3f}]'
    BT, rows = {}, []
    for gname, ps in sel.items():
        for tag, tabs, arm in (('nl', TN, 'G_nl'), ('nl', TN, 'G_nl_sh'), ('nl', TN, 'M'), ('lin', T2, 'G'), ('lin', T2, 'M')):
            e, b, pts = E.rec_boot(B, tabs, arm, ps); BT[(tag, arm, gname)] = (e, b)
            rows.append(dict(pass_=tag, arm=arm, group=gname, R=e, lo=B.ci(b)[0], hi=B.ci(b)[1], n=len(ps)))
    RT = pd.DataFrame(rows); E.SUM.mkdir(parents=True, exist_ok=True); RT.to_csv(E.SUM / 'recovery_nl.csv', index=False)
    t = 'target'; eGn, bGn = BT[('nl', 'G_nl', t)]; eMn, bMn = BT[('nl', 'M', t)]; eG, bG = BT[('lin', 'G', t)]; eM2, bM2 = BT[('lin', 'M', t)]
    with np.errstate(invalid='ignore', divide='ignore'): qn_b = bGn / bMn; ql_b = bG / bM2
    qn = eGn / eMn; ql = eG / eM2; dq = qn - ql; dq_b = qn_b - ql_b
    qn_lo, qn_hi = B.ci(qn_b); dq_lo, dq_hi = B.ci(dq_b)
    # per-layer held-out R2 (pooled over the two application folds), linear vs nonlinear
    FN = pd.read_csv(E.SUM / 'fit_nl_report.csv'); FL = pd.read_csv(E.SUM / 'fit_report.csv')
    r2 = []
    for kind in ('real', 'shuf'):
        for j in E.M_LAYERS:
            n_ = FN[(FN.kind == kind) & (FN.layer == j)]; l_ = FL[(FL.kind == kind) & (FL.layer == j)].set_index('train_fold')
            yy = n_.yy_apply.sum(); r2n = 1 - n_.sse_apply.sum() / yy
            r2l = 1 - sum((1 - l_.loc[int(r.train_fold), 'r2_heldout_applyfold']) * r.yy_apply for r in n_.itertuples()) / yy
            r2.append(dict(kind=kind, layer=j, r2_linear=r2l, r2_nonlinear=r2n, clearly_improves=bool(r2n >= 2 * r2l and r2n >= 0.25), improves_005=bool(r2n >= r2l + 0.05)))
    R2 = pd.DataFrame(r2); R2.to_csv(E.SUM / 'r2_linear_vs_nl.csv', index=False); rr = R2[R2.kind == 'real']
    clear = int(rr.clearly_improves.sum()) >= 3; not_impr = int(rr.improves_005.sum()) < 3
    pre = bool(B.ci(bMn)[0] >= 0.2); art = bool(B.ci(BT[('nl', 'G_nl_sh', t)][1])[0] > 0.05)
    if not pre: verdict = 'not interpretable: R_M (nl pass) CI lower < 0.2'
    elif qn >= 0.6 and qn_lo >= 0.4: verdict = 'STATE (revise): the earlier low R_G was a limitation of the linear map; revise toward "the author knowledge is largely already in the name-position state"'
    elif dq >= 0.2 and dq_lo > 0.1: verdict = 'TOWARD STATE (partial revision): the linear map missed a clear part; revise "lookup" toward "shared"'
    elif clear and qn <= 0.3 and qn_hi <= 0.45: verdict = 'STRONG LOOKUP: the evidence that the late MLPs add paper-specific knowledge becomes strong'
    elif not_impr: verdict = 'UNINFORMATIVE: the nonlinear map does not fit clearly better; addendum 35 lookup reading keeps its linear-map caveat'
    else: verdict = 'shared / not decided'
    V = dict(Q_nl=dict(ratio=qn, ci=(qn_lo, qn_hi), R_G_nl=eGn, R_G_nl_ci=B.ci(bGn), R_M_nl=eMn, R_M_nl_ci=B.ci(bMn)),
             Q_lin=dict(ratio=ql, ci=B.ci(ql_b), R_G=eG, R_M=eM2), delta_Q=dict(diff=dq, ci=(dq_lo, dq_hi)),
             R_G_nl_minus_R_G=dict(diff=eGn - eG, ci=B.ci(bGn - bG)), R_G_nl_sh=dict(R=BT[('nl', 'G_nl_sh', t)][0], ci=B.ci(BT[('nl', 'G_nl_sh', t)][1])),
             r2_layers_clearly_improved=int(rr.clearly_improves.sum()), r2_layers_improved_0_05=int(rr.improves_005.sum()), r2_clearly_higher=clear, r2_not_improved=not_impr,
             precondition=pre, fit_artefact_flag=art, M_nl_minus_M_pass2=eMn - eM2, verdict=verdict, n_target=len(sel['target']))
    (E.SUM / 'verdict_nl.json').write_text(json.dumps(V, indent=1, default=float))
    md = E.md
    chk = [json.loads(str(x['z']['meta'])).get('check', {}).get('beta0', {}) for x in PN]
    L = ['# E2-ext nonlinear follow-up (addendum 36) — G_nl', '',
         f'Pre-registered (addendum 36, sha256 {sha(ADD36)[:12]}…; written after the addendum 35 result, before any nonlinear real-data result). '
         f'nl pass {len(PN)}/24 shards; {len(sel["target"])} target papers. Same readout / bootstrap draws as addendum 35 (paired).', '',
         '## Decision (target papers)', '',
         f'- R̄_G_nl = {f(eGn, bGn)}; R̄_M (nl pass) = {f(eMn, bMn)}; precondition (CI lower ≥ 0.2): {pre}',
         f'- **Q_nl = R̄_G_nl / R̄_M = {qn:+.3f} [{qn_lo:+.3f}, {qn_hi:+.3f}]**; Q_lin (addendum 35) = {ql:+.3f} [{B.ci(ql_b)[0]:+.3f}, {B.ci(ql_b)[1]:+.3f}]; '
         f'Δ_Q = {dq:+.3f} [{dq_lo:+.3f}, {dq_hi:+.3f}]',
         f'- R̄_G_nl − R̄_G = {f(eGn - eG, bGn - bG)}; G_nl-shuffled R̄ = {f(*BT[("nl", "G_nl_sh", t)])} (fit-artefact flag: {art})',
         f'- Held-out R²: layers clearly improved (R²_nl ≥ 2 × linear and ≥ 0.25) {int(rr.clearly_improves.sum())}/5 → clearly higher: {clear}; '
         f'layers with R²_nl ≥ linear + 0.05: {int(rr.improves_005.sum())}/5 → not improved: {not_impr}',
         f'- **Verdict (locked rule, addendum 36 §6): {verdict}**', '',
         '## Held-out R² per layer (pooled over both application folds)', '', md(R2), '',
         '## Recovery (five-title mean, primary lp readout)', '', md(RT), '',
         '## Nonlinear fit (chosen hyper-parameters per training fold)', '', md(FN.drop(columns=['cv_grid', 'sse_apply', 'yy_apply'])), '',
         '## Checks (WARN only)', '', f'- beta0_G = none: {pd.Series([c.get("status") for c in chk]).value_counts().to_dict()}, max |Δlp| {max([c.get("max_dlp", 0) for c in chk] + [0]):.3g}',
         f'- M (nl pass) − M (addendum 35 pass 2), target: {eMn - eM2:+.4f} (tol 0.02) → {"OK" if abs(eMn - eM2) <= 0.02 else "WARN"}',
         f'- g(0) max |value| over maps: {FN.g0_maxabs.max():.2e}']
    (E.SUM / 'e2ext_nl_report.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L)); return V


# ------------------------------------------------------------------ tiny
def tiny(a):
    import pandas as pd, shutil
    A.TINY = True; src = Path(a.root); E.ROOT = src / 'raw'; E.SUM = src / 'summary_nl'; ok, nums = {}, {}
    C = A.make_ctx(tiny=True); sm = A.sample(); E._SMP['m'] = pd.concat([sm[sm.shard == k].head(2) for k in range(E.NSH)])
    # (a) oracle predictor through the G_nl path reproduces M
    miss, C = work('0-1', 600, C, kind='pass_nl_oracle', oracle=True)
    z = np.load(E.out_path(('pass_nl_oracle', 0)))
    nums['(a) oracle G_nl vs M max|dlp|'] = max(float(np.abs(z[f'lp_{k}'][:, 1] - z[f'lp_{k}'][:, 3]).max()) for k in range(5))
    nums['(a) zero-shuffled vs none max|dlp|'] = max(float(np.abs(z[f'lp_{k}'][:, 2] - z[f'lp_{k}'][:, 0]).max()) for k in range(5))
    ok['(a) oracle G_nl reproduces M'] = nums['(a) oracle G_nl vs M max|dlp|'] <= 1e-4
    try: R_ = fit(); ok['fit ran'] = True
    except Exception: import traceback; traceback.print_exc(); ok['fit ran'] = False; R_ = None
    if R_ is not None:
        nums['(b) g(0) max'] = float(R_.g0_maxabs.max()); ok['(b) zero property'] = nums['(b) g(0) max'] == 0.0
        nums['(c) shuffled held-out R2 max'] = float(R_[R_.kind == 'shuf'].r2_heldout_applyfold.max())
        nums['real held-out R2 (nl) per layer/fold'] = R_[R_.kind == 'real'].r2_heldout_applyfold.round(3).tolist()
        if nums['(c) shuffled held-out R2 max'] > 0.05: print('WARN (c) shuffled held-out R2 > 0.05', flush=True)
    miss, C = work('all', 600, C); ok['nl pass all units'] = not miss
    z2 = np.load(E.out_path(('pass_nl', 0))); nums['beta0_G vs none'] = max(float(np.abs(z2[f'lp_{k}'][:, 4] - z2[f'lp_{k}'][:, 0]).max()) for k in range(5))
    nums['M nl vs M pass2'] = max(float(np.abs(z2[f'lp_{k}'][:, 3] - np.load(E.out_path(('pass2', 0)))[f'lp_{k}'][:, 3]).max()) for k in range(5))
    ok['beta0_G = none'] = nums['beta0_G vs none'] <= 1e-4; ok['M nl = M pass2'] = nums['M nl vs M pass2'] <= 1e-4
    mt = E.out_path(('pass_nl', 0)).stat().st_mtime; work('all', 600, C); ok['skip-if-done'] = E.out_path(('pass_nl', 0)).stat().st_mtime == mt
    try:
        # linear fit report of the tiny root is needed by analyze
        if not (E.SUM / 'fit_report.csv').exists(): shutil.copy(src / 'summary' / 'fit_report.csv', E.SUM / 'fit_report.csv')
        analyze(); ok['analysis ran'] = (E.SUM / 'e2ext_nl_report.md').exists()
    except Exception: import traceback; traceback.print_exc(); ok['analysis ran'] = False
    for k, v in nums.items(): print('E2NL TINY NUM', k, v, flush=True)
    for k, v in ok.items(): print('E2NL TINY CHECK', 'PASS' if v else 'FAIL', k, flush=True)
    r = all(ok.values()); print('E2NL TINY', 'PASS' if r else 'FAIL', flush=True)
    (src / 'tiny_nl_result.json').write_text(json.dumps(dict(ok=ok, nums=nums, result=r), indent=1, default=str)); return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['fit', 'work', 'analyze', 'tiny', 'remaining']); ap.add_argument('--shards'); ap.add_argument('--max-minutes', type=float, default=50)
    ap.add_argument('--root'); a = ap.parse_args()
    if a.cmd == 'tiny': sys.exit(0 if tiny(a) else 1)
    if a.cmd == 'remaining': print('missing', E.missing('pass_nl')); return
    check36(); E.check_addendum()
    if a.cmd == 'fit': fit(a)
    elif a.cmd == 'work': work(a.shards, a.max_minutes)
    else: analyze(a)


if __name__ == '__main__':
    main()
