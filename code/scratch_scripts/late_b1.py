"""Late layers L50-L63, batch 1 (EXPLORATORY; user-approved 2026-12-03; new file). Q1 total / direct / indirect effect of the
title-specific output of every attention / MLP block L50-63 at P0 and PS (false_0 activation patching), Q2 layer x job matrix
(type / identity / competitor suppression / confidence) from the same patched runs, 3a key alignment of L57-61 writer-neuron
input weights with the mid-band (L52-56) title-specific writes (CPU).

Reading rules written before data: 381_stage13/summary_latelayers/rules_batch1_written_before_data.md (sha256 checked at start).
Read-only imports: a18b_common, a40_writeout (sample, candidate sets, chain via genbattery), midband_writeout (token classes).

Commands:
  prep                         CPU: token sets + PS competitor sets            -> raw/latelayers_b1/config/
  work --shards 99|0-11|all    GPU: per shard npz (skip if done)               -> raw/latelayers_b1/shard_KKK.npz
  align                        CPU: 3a                                         -> summary_latelayers/align_*.{csv,json}
  analyze [--root --out]       CPU: Q1/Q2 tables, heatmaps, report             -> summary_latelayers/batch1_report.md
  tiny --root DIR              random 64-layer model, whole pipeline (CPU)
Only code crashes exit non-zero; all numeric checks are WARN.
"""
import argparse, hashlib, json, os, sys, time
from pathlib import Path
import numpy as np

H = Path.home() / 'jlens_work'; sys.path.insert(0, str(H / '13_stage13'))
import a18b_common as A
import a40_writeout as A40

RULES = A.R13 / 'summary_latelayers/rules_batch1_written_before_data.md'
RULES_SHA = '75ef7b3fed0aeffbb9ae112b2ee0635111f4a30726572caf9448b5fe2fbf18f7'
P = dict(out=Path(os.environ.get('LB1_OUT', A.R13 / 'raw/latelayers_b1')), sum=Path(os.environ.get('LB1_SUM', A.R13 / 'summary_latelayers')))
CFGD = A.R13 / 'raw/latelayers_b1/config'
LAY = list(range(50, 64)); COMP = ['attn', 'mlp']; POS = ['P0', 'PS']; NB, BSEED = 2000, 47; PARITY = 99
NBLK = len(LAY) * 2                       # 28 blocks per position, index j = li*2 + ci
NROW = 1 + 2 * NBLK + 2                   # row 0 unpatched, 1..56 single patches, 57/58 joint
MET = ['gold_logit', 'm', 'type_mass', 'id_margin', 'm_id', 'top_wrong', 'prior20', 'entropy', 'rms']
TINY = {'on': False, 'npap': None}


def log(*x): print(time.strftime('%Y-%m-%dT%H:%M:%S'), 'late_b1', *x, flush=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check_rules():
    h = sha(RULES)
    if h != RULES_SHA: raise SystemExit(f'RULES CHANGED {h}')
    return h
def row_of(qi, li, ci): return 1 + qi * NBLK + li * 2 + ci


# ------------------------------------------------------------------ prep (CPU)
def prep(a=None):
    import midband_writeout as MB
    check_rules(); CFGD.mkdir(parents=True, exist_ok=True)
    cat, valid, txt, NP0, NPS, nname = MB.classify(151936)
    ini = np.where((cat == 1) & valid)[0]
    T0 = np.union1d(NP0, ini); TS = NPS
    s = A40.load_sample(); rule = A40._Rule()
    CA = A40.pp().cohort_first_authors(); glen = {}
    for t, g in CA.values(): glen.setdefault(t, len(g))
    comp = {}; fills = []
    for par in (False, True):
        m = s[s.parity == par]; pids = m.paper_id.to_numpy()
        a1 = [tuple(int(x) for x in rule.ctx[p][0][2]) for p in pids]
        sfi = np.array([[rule.role[r] for r in rule.ctx[p][0][1]].index('surname_first') for p in pids])
        _, cii, fill = A40.candidate_sets(pids, a1, sfi); fills.append(fill)
        for n, p in enumerate(pids):
            gold = a1[n][sfi[n]]
            sf = sorted({int(t[glen[t]]) for t in cii[n] if t in glen and len(t) > glen[t]} - {gold})
            comp[p] = sf
    np.savez(CFGD / 'tokens.npz', type_P0=T0, type_PS=TS, initials=ini, NP0=NP0, NPS=NPS)
    (CFGD / 'ps_comp.json').write_text(json.dumps(comp))
    nc = np.array([len(v) for v in comp.values()])
    rep = dict(type_P0=len(T0), type_PS=len(TS), initials=len(ini), NP0=len(NP0), NPS=len(NPS), ps_comp_min=int(nc.min()),
               ps_comp_median=float(np.median(nc)), ps_comp_lt10=int((nc < 10).sum()), n_papers=len(comp),
               initials_sample=[txt[i] for i in ini[:30]], rules_sha256=RULES_SHA, script_sha256=sha(__file__))
    (CFGD / 'prep.json').write_text(json.dumps(rep, indent=1)); log('PREP', json.dumps(rep)[:800])
    if nc.min() < 10: log('WARN some papers have < 10 PS competitor tokens', int((nc < 10).sum()))


# ------------------------------------------------------------------ GPU
def setup(C):
    if getattr(C, '_lb1', False): return
    torch = C.torch; m = C.model
    C.prompts['delete'] = C.s10.condition_prompts(A.R10, C.papers, 'delete')[0]
    C.WU = m._lm_head.weight; C.gam = m._final_norm.weight.float().to(C.WU.device)
    C.eps = float(getattr(m._final_norm, 'variance_epsilon', getattr(m._final_norm, 'eps', 1e-6)))
    C.WUf = C.WU.float()
    z = np.load(CFGD / 'tokens.npz'); dv = C.WU.device
    C.TYPE = [torch.tensor(z['type_P0'], device=dv), torch.tensor(z['type_PS'], device=dv)]
    C.PSCOMP = json.loads((CFGD / 'ps_comp.json').read_text())
    C.env['rules_sha256'] = RULES_SHA; C._lb1 = True


def metrics(C, lg, gold, qi, comp, tw, prior, rms):
    """lg [n, V] float32 (device of W_U) -> [n, len(MET)]."""
    torch = C.torch; g = lg[:, gold]
    rank = (lg > g[:, None]).sum(-1) + 1
    lse = torch.logsumexp(lg, -1); p = torch.exp(lg - lse[:, None])
    T = C.TYPE[qi]; tm = p[:, T].sum(-1)
    cm = lg[:, comp].max(-1).values if len(comp) else torch.full_like(g, float('nan'))
    Tw = T[T != gold]; rid = (lg[:, Tw] > g[:, None]).sum(-1) + 1
    ent = lse - (p * lg).sum(-1)
    out = torch.stack([g, -torch.log10(rank.double()).float(), tm, g - cm, -torch.log10(rid.double()).float(), lg[:, tw],
                       lg[:, prior].mean(-1), ent, rms.float().expand_as(g)], -1)
    return out.cpu().numpy()


def fwd(C, ids, Pv, batch, spec, record):
    """batched forward with patch spec {(li, ci): (rows, poss, vals[k, d])}; returns lg [B, 2, V] f32, h63 [B, 2, d] f32,
    recorded block outputs of row 0 at Pv: [14, 2, 2(q), d] f32."""
    torch = C.torch; m = C.model; Pt = torch.tensor(Pv); R = {}; hooks = []
    for li, l in enumerate(LAY):
        lay = m.layers[l]
        for ci, mod in enumerate((lay.self_attn, lay.mlp)):
            def h(mod_, i_, o, li=li, ci=ci):
                t = o if torch.is_tensor(o) else o[0]
                if record: R[(li, ci)] = t[0, Pt.to(t.device)].float().clone()
                sp = spec.get((li, ci))
                if sp is not None:
                    rows, poss, vals = sp; t[rows.to(t.device), poss.to(t.device)] = vals.to(t.device, t.dtype)
            hooks.append((mod, h))
    lg, acts = A.final_logits(C, ids, Pv, batch=batch, hooks=hooks, record_layers=[63])
    h63 = acts[63][:, Pt.to(acts[63].device)].float(); acts = None
    rec = torch.stack([torch.stack([R[(li, ci)] for ci in range(2)]) for li in range(len(LAY))]) if record else None
    return lg.to(C.WU.device), h63.to(C.WU.device), (rec.to(C.WU.device) if record else None)


def rms_of(C, h): return C.torch.rsqrt(h.pow(2).mean(-1) + C.eps)


def one(C, pid, G):
    torch = C.torch; dv = C.WU.device
    chs = {c: G.chain(C, pid, c) for c in ('true', 'false_0', 'delete')}
    if any(v is None for v in chs.values()): return None
    ch = chs['true']; Pv = [ch['pos'][q] for q in POS]; gold = [ch['gold'][q] for q in POS]
    lgF, hF, recF = fwd(C, chs['false_0']['ids'], [chs['false_0']['pos'][q] for q in POS], 1, {}, True)
    lgD, hD, _ = fwd(C, chs['delete']['ids'], [chs['delete']['pos'][q] for q in POS], 1, {}, False)
    spec = {}
    for li in range(len(LAY)):
        for ci in range(2):
            rows = [row_of(qi, li, ci) for qi in range(2)] + [1 + 2 * NBLK + qi for qi in range(2)]
            poss = [Pv[0], Pv[1], Pv[0], Pv[1]]
            vals = torch.stack([recF[li, ci, 0], recF[li, ci, 1], recF[li, ci, 0], recF[li, ci, 1]])
            spec[(li, ci)] = (torch.tensor(rows), torch.tensor(poss), vals)
    lg, h, rec = fwd(C, ch['ids'], Pv, NROW, spec, True)
    rms = rms_of(C, h)                                                     # [B, 2]
    comps = [C.TYPE[0][C.TYPE[0] != gold[0]], torch.tensor(C.PSCOMP.get(pid, []), device=dv, dtype=torch.long)]
    out = dict(rows=np.zeros((NROW, 2, len(MET)), np.float32), de=np.zeros((2, NBLK, len(MET)), np.float32),
               der=np.zeros((2, NBLK, len(MET)), np.float32), f0=np.zeros((2, len(MET)), np.float32), dl=np.zeros((2, len(MET)), np.float32),
               dla_t=np.zeros((2, NBLK), np.float32), dla_f=np.zeros((2, NBLK), np.float32), rank0=np.zeros(2), rankF=np.zeros(2),
               tw=np.zeros(2, np.int64), prior=np.zeros((2, 20), np.int64), ncomp=np.array([len(c) for c in comps]))
    for qi in range(2):
        g = gold[qi]; l0 = lg[0, qi]
        x = l0.clone(); x[g] = -float('inf'); tw = int(x.argmax())
        xd = lgD[0, qi].clone(); xd[g] = -float('inf'); prior = xd.topk(20).indices
        out['tw'][qi] = tw; out['prior'][qi] = prior.cpu().numpy()
        out['rows'][:, qi] = metrics(C, lg[:, qi], g, qi, comps[qi], tw, prior, rms[:, qi])
        out['f0'][qi] = metrics(C, lgF[:, qi], g, qi, comps[qi], tw, prior, rms_of(C, hF[:, qi]))[0]
        out['dl'][qi] = metrics(C, lgD[:, qi], g, qi, comps[qi], tw, prior, rms_of(C, hD[:, qi]))[0]
        Dt = (rec[:, :, qi] - recF[:, :, qi]).reshape(NBLK, -1)                # [28, d]
        corr = (Dt * C.gam[None]) @ C.WUf.T                                   # [28, V] unscaled
        r0 = rms[0, qi]
        out['de'][qi] = metrics(C, l0[None] - r0 * corr, g, qi, comps[qi], tw, prior, r0.expand(NBLK))
        hp = h[0, qi][None] - Dt; rp = rms_of(C, hp)                          # renormalised direct-only
        out['der'][qi] = metrics(C, l0[None] * (rp / r0)[:, None] - rp[:, None] * corr, g, qi, comps[qi], tw, prior, rp)
        u = C.WUf[g] * C.gam
        out['dla_t'][qi] = (rec[:, :, qi].reshape(NBLK, -1) @ u).cpu().numpy(); out['dla_f'][qi] = (recF[:, :, qi].reshape(NBLK, -1) @ u).cpu().numpy()
        out['rank0'][qi] = float((lg[0, qi] > lg[0, qi, g]).sum() + 1); out['rankF'][qi] = float((lgF[0, qi] > lgF[0, qi, g]).sum() + 1)
    return out


def papers_of(k):
    s = A40.load_sample(); x = s[s.shard == k].paper_id.tolist()
    return x[:TINY['npap']] if TINY['npap'] else x


def compute(C, k):
    setup(C); G = A40.gb(); keep = []; res = []; skipped = 0
    for pid in papers_of(k):
        r = one(C, pid, G)
        if r is None: skipped += 1; continue
        keep.append(pid); res.append(r)
    d = {x: np.stack([r[x] for r in res]) for x in res[0]}
    d.update(paper_id=np.array(keep), metrics=np.array(MET), layers=np.array(LAY), positions=np.array(POS))
    # in-run checks (WARN only)
    ck = dict(n_papers=len(keep), skipped=skipped)
    m63 = [LAY.index(63) * 2 + 1]
    te = (d['rows'][:, 0, :, 0] - np.stack([d['rows'][:, row_of(q, LAY.index(63), 1), q, 0] for q in range(2)], 1))[:, :, None]   # [n, 2, 1] (fixed 2026-12-03: was broadcast across q)
    der = d['rows'][:, 0, :, 0][:, :, None] - d['der'][:, :, m63, 0]
    x = np.abs(te - der) <= 0.25 + 0.02 * np.abs(te); ck['C3_mlp63_TE_eq_DEren_share'] = float(x.mean())
    if x.mean() < 0.95: log('WARN C3 mlp63 TE vs DE_renorm', ck)
    dg = d['rows'][:, 0, :, 0][:, :, None] - d['de'][:, :, :, 0]                  # DE gold vs DLA formula
    rf = d['rows'][:, 0, :, MET.index('rms')]
    dl = (d['dla_t'] - d['dla_f']) * rf[:, :, None]
    y = np.abs(dg - dl) <= 0.05 + 0.02 * np.abs(dl); ck['DE_gold_vs_dla_share'] = float(y.mean()); ck['DE_gold_vs_dla_maxabs'] = float(np.abs(dg - dl).max())
    if y.mean() < 0.95: log('WARN DE gold vs DLA formula', ck)
    return d, dict(check=ck, script_sha256=sha(__file__), shard=k)


def out_path(k): return P['out'] / f'shard_{k:03d}.npz'


def work(a, tiny=False):
    check_rules(); units = []
    for x in a.shards.replace('_', ',').split(','):
        x = x.strip()
        if x == str(PARITY): units.append(PARITY)
        elif x: units += A.parse_shards(None if x == 'all' else x, A40.n_shards())
    t0 = time.monotonic()
    miss, C = A.work(units, out_path, compute, max_minutes=a.max_minutes, tiny=tiny, tag='late_b1')
    log('TIMING total_s', round(time.monotonic() - t0, 1), 'units', units, 'missing', miss)
    return miss


# ------------------------------------------------------------------ analysis (CPU)
def load_raw(root, parity=False):
    fs = sorted(Path(root).glob('shard_*.npz'))
    fs = [f for f in fs if f.name.endswith(f'_{PARITY:03d}.npz') == parity]
    parts = [dict(np.load(f)) for f in fs]
    keys = [k for k in parts[0] if k not in ('meta', 'metrics', 'layers', 'positions')]
    d = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    d['metas'] = [json.loads(str(p['meta'])) for p in parts]; d['shards'] = [int(f.stem.split('_')[1]) for f in fs]
    return d


def a40_ref(pids):
    """stored a40 true / false_0 gold logit, rank, unscaled DLA (L50-63), rms per paper (for C1 / C2)."""
    ref = {}
    for f in sorted((A.R13 / 'raw/a40').glob('shard_*.npz')):
        z = np.load(f)
        for i, p in enumerate(z['paper_id']):
            ref[p] = dict(g=z['gold_logit'][i, :2], r=z['rank'][i, :2], mlp=z['mlp'][i, :2][:, LAY], attn=z['attn'][i, :2][:, LAY], rms=z['rms'][i, :2])
    return [ref.get(p) for p in pids]


def checks_vs_a40(d):
    R = a40_ref(d['paper_id']); ok = [i for i, r in enumerate(R) if r is not None]
    if not ok: return dict(n=0)
    gi = MET.index('gold_logit'); out = dict(n=len(ok))
    for nm, gl, rk, ci in (('true', d['rows'][:, 0, :, gi], d['rank0'], 0), ('false_0', d['f0'][:, :, gi], d['rankF'], 1)):
        a = np.array([np.abs(gl[i] - R[i]['g'][ci]) for i in ok]); e = np.array([rk[i] == R[i]['r'][ci] for i in ok])
        out[f'C1_{nm}_dlogit_max'] = float(a.max()); out[f'C1_{nm}_both_share'] = float(((a <= 0.5) & e).mean())
        if ((a <= 0.5) & e).mean() < 0.95: log(f'WARN C1 parity {nm} vs a40 below 0.95', out)
    rT = d['rows'][:, 0, :, MET.index('rms')]
    mine = d['rows'][:, 0, :, gi][:, :, None] - d['de'][:, :, :, gi]           # [n, 2, 28]
    ref = np.array([np.stack([(R[i]['attn'][0] - R[i]['attn'][1]), (R[i]['mlp'][0] - R[i]['mlp'][1])], -1).transpose(1, 0, 2).reshape(2, NBLK) for i in ok])
    ref = ref * rT[ok][:, :, None]
    x = np.abs(mine[ok] - ref); y = x <= 0.05 + 0.02 * np.abs(ref)
    out.update(C2_share=float(y.mean()), C2_maxabs=float(x.max()), C2_median=float(np.median(x)))
    if y.mean() < 0.95: log('WARN C2 DE vs stored a40 DLA difference', out)
    return out


def analyze(a):
    import pandas as pd
    root = Path(a.root) if a.root else P['out']; out = Path(a.out) if a.out else P['sum']; out.mkdir(parents=True, exist_ok=True)
    tiny = bool(getattr(a, 'tiny', False)); rh = check_rules(); t0 = time.monotonic()
    d = load_raw(root); pids = d['paper_id']; N = len(pids)
    s = A40.load_sample(); g = dict(zip(s.paper_id, s.group)); Gp = np.array([g[p] for p in pids]); T, Cn = Gp == 'target', Gp == 'control'
    B = A.Boot(nb=NB, seed=BSEED); grp_ok = bool((B.meta.group_tight.reindex(pids).to_numpy() == Gp).all())
    chk = dict(group_eq_tight=grp_ok, gpu=[m_.get('check') for m_ in d['metas']], vs_a40=checks_vs_a40(d))
    try: chk['parity_shard'] = checks_vs_a40(load_raw(root, parity=True))
    except Exception as e: chk['parity_shard'] = f'unavailable: {e}'
    rows, de, der = d['rows'].astype(float), d['de'].astype(float), d['der'].astype(float)
    base = rows[:, 0]                                                                         # [n, 2, M]
    TE = np.stack([base[:, q][:, None] - rows[:, [row_of(q, li, ci) for li in range(len(LAY)) for ci in range(2)], q] for q in range(2)], 1)  # [n, 2, 28, M]
    DE = base[:, :, None] - de; DEr = base[:, :, None] - der; IE = TE - DE
    JT = np.stack([base[:, q] - rows[:, 1 + 2 * NBLK + q, q] for q in range(2)], 1)            # [n, 2, M]
    full = base - d['f0'].astype(float)                                                       # true − false_0 whole run
    tg = pids[T]
    def ci(v, m_): e, b = B.mean(pids[m_], v[m_]); lo, hi = A.Boot.ci(b); return e, lo, hi, b
    # ---- Q1
    q1 = []
    for qi, q in enumerate(POS):
        for li, l in enumerate(LAY):
            for cn, js in (('attn', [li * 2]), ('mlp', [li * 2 + 1]), ('attn+mlp', [li * 2, li * 2 + 1])):
                for mi, mn in ((0, 'gold_logit'), (1, 'm')):
                    te, dd, dr = TE[:, qi, js, mi].sum(1), DE[:, qi, js, mi].sum(1), DEr[:, qi, js, mi].sum(1); ie = te - dd
                    r = dict(pos=q, layer=l, comp=cn, metric=mn)
                    for nm, v in (('TE', te), ('DE', dd), ('IE', ie), ('DEren', dr), ('IEpath', te - dr)):
                        for gn, gm in (('target', T), ('control', Cn)):
                            e, lo, hi, _ = ci(v, gm); r[f'{nm}_{gn}'] = e; r[f'{nm}_{gn}_lo'] = lo; r[f'{nm}_{gn}_hi'] = hi
                        e, b, nb_ = B.tc(pids, v, min_n=20); lo, hi = A.Boot.ci(b); r[f'{nm}_tc'] = e; r[f'{nm}_tc_lo'] = lo; r[f'{nm}_tc_hi'] = hi
                    _, lo, hi, _ = ci(ie - 0.5 * te, T); r['relay_lo'], r['relay_hi'] = lo, hi
                    _, lo, hi, _ = ci(dd - 0.5 * te, T); r['direct_lo'], r['direct_hi'] = lo, hi
                    q1.append(r)
    Q1 = pd.DataFrame(q1)
    def label(r):
        if not (r.TE_target_lo > 0 and r.TE_target >= (0.10 if r.metric == 'gold_logit' else 0)): return ''
        return 'relay' if r.relay_lo > 0 else ('direct writer' if r.direct_lo > 0 else 'mixed')
    Q1['carrier_label'] = [label(r) for r in Q1.itertuples()]
    Q1['recog_specific'] = Q1.TE_tc_lo > 0
    gm_ = Q1[Q1.metric == 'm'].set_index(['pos', 'layer', 'comp'])
    Q1['m_agrees'] = [bool(np.sign(r.TE_target) == np.sign(gm_.loc[(r.pos, r.layer, r.comp), 'TE_target'])) for r in Q1.itertuples()]
    Q1.to_csv(out / 'q1_te_de_ie.csv', index=False)
    add = {}
    for qi, q in enumerate(POS):
        for mi, mn in ((0, 'gold_logit'), (1, 'm')):
            e1, lo1, hi1, _ = ci(TE[:, qi, :, mi].sum(1), T); e2, lo2, hi2, _ = ci(JT[:, qi, mi], T); e3, lo3, hi3, _ = ci(full[:, qi, mi], T)
            e4, lo4, hi4, _ = ci(DE[:, qi, :, mi].sum(1), T)
            add[f'{q}_{mn}'] = dict(sum_TE=(e1, lo1, hi1), joint_TE=(e2, lo2, hi2), sum_DE=(e4, lo4, hi4), whole_run_true_minus_false0=(e3, lo3, hi3))
    # ---- Q2
    JOBS = [('type', 'type_mass', 1), ('identity', 'id_margin', 1), ('suppression', 'prior20', -1), ('confidence', 'entropy', -1)]
    SEC = [('identity_mid', 'm_id', 1), ('suppression_toptw', 'top_wrong', -1), ('rms', 'rms', 1)]
    sd = {q: {mn: float(np.nanstd(base[T, qi, MET.index(mn)])) for mn in MET} for qi, q in enumerate(POS)}
    q2 = []
    for qi, q in enumerate(POS):
        for li, l in list(enumerate(LAY)) + [(None, 'L50-63')]:
            for cn, cidx in (('attn', 0), ('mlp', 1), ('attn+mlp', None)):
                if li is None: js = [j for j in range(NBLK) if cidx is None or j % 2 == cidx]
                else: js = [li * 2] if cidx == 0 else ([li * 2 + 1] if cidx == 1 else [li * 2, li * 2 + 1])
                r = dict(pos=q, layer=l, comp=cn)
                for jn, mn, sg in JOBS + SEC:
                    v = sg * TE[:, qi, js, MET.index(mn)].sum(1) / (sd[q][mn] if mn != 'rms' else 1.0)
                    e, lo, hi, _ = ci(v, T); r[f'{jn}'] = e; r[f'{jn}_lo'] = lo; r[f'{jn}_hi'] = hi
                    e, lo, hi, _ = ci(v, Cn); r[f'{jn}_control'] = e
                    e, b, _ = B.tc(pids, v, min_n=20); lo, hi = A.Boot.ci(b); r[f'{jn}_tc'] = e; r[f'{jn}_tc_lo'] = lo; r[f'{jn}_tc_hi'] = hi
                tot = sum(abs(r[j]) for j, _, _ in JOBS); mj = 'none'
                anyci = any(r[f'{j}_lo'] > 0 or r[f'{j}_hi'] < 0 for j, _, _ in JOBS)
                carr = Q1[(Q1.pos == q) & (Q1.layer == l) & (Q1.comp == cn) & (Q1.metric == 'gold_logit')] if li is not None else None
                carries = bool(carr is not None and len(carr) and carr.carrier_label.iloc[0] != '')
                if anyci or carries or li is None:
                    mj = 'shared (no main job)'
                    for j, _, _ in JOBS:
                        if tot > 0 and abs(r[j]) > 0.5 * tot and (r[f'{j}_lo'] > 0 or r[f'{j}_hi'] < 0): mj = j
                r['main_job'] = mj; q2.append(r)
    Q2 = pd.DataFrame(q2); Q2.to_csv(out / 'q2_jobs.csv', index=False)
    # ---- P0 vs PS readings (sec. 4)
    S = Q2[(Q2.layer == 'L50-63') & (Q2.comp == 'attn+mlp')].set_index('pos')
    def sig(q, j): return S.loc[q, f'{j}_lo'] > 0 or S.loc[q, f'{j}_hi'] < 0
    rd = []
    p0id_small = (not (S.loc['P0', 'identity_lo'] > 0)) or S.loc['P0', 'identity'] < S.loc['PS', 'identity'] / 3
    if p0id_small and (S.loc['P0', 'type_lo'] > 0 or S.loc['P0', 'confidence_lo'] > 0): rd.append('"P0 does type / confidence but not identity"')
    if not any(sig('P0', j) for j, _, _ in JOBS): rd.append('"P0 does nothing title-specific"')
    if S.loc['PS', 'identity_lo'] > 0 and S.loc['PS', 'main_job'] == 'identity': rd.append('"PS does identity"')
    if S.loc['PS', 'identity_lo'] > 0 and S.loc['P0', 'identity_lo'] > 0 and S.loc['P0', 'identity'] >= S.loc['PS', 'identity'] / 3: rd.append('"both positions do identity"')
    for q in POS:
        if S.loc[q, 'main_job'] == 'suppression':
            a_ = add[f'{q}_gold_logit']
            if abs(a_['sum_DE'][0]) < abs(a_['sum_TE'][0]) / 3: rd.append(f'"suppression rather than boosting" at {q}')
    if not rd: rd.append('no pre-written P0-vs-PS label applies; pattern described in the tables')
    # ---- figures
    figs = plot(Q1, Q2, out, int(T.sum()), int(Cn.sum()), JOBS)
    al = json.loads((out / 'align_results.json').read_text()) if (out / 'align_results.json').exists() else None
    meta = dict(created=time.strftime('%Y-%m-%dT%H:%M:%S'), rules_sha256=rh, script_sha256=sha(__file__), n=N, n_target=int(T.sum()),
                n_control=int(Cn.sum()), shards=d['shards'], tiny=tiny, sd=sd, boot=dict(nb=NB, seed=BSEED))
    res = dict(meta=meta, checks=chk, additivity=add, readings_P0_PS=rd)
    (out / 'batch1_results.json').write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o)))
    report(out, meta, chk, Q1, Q2, add, rd, al, figs, JOBS)
    log('ANALYSIS DONE', round(time.monotonic() - t0), 's')


def plot(Q1, Q2, out, nt, nc, JOBS):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    grey = '#8a8f98'; col = {'TE': '#d9480f', 'DE': '#2a6fdb', 'IE': '#5f3dc4'}; figs = []
    fig, ax = plt.subplots(2, 2, figsize=(14, 9), sharex=True)
    for qi, q in enumerate(POS):
        for ci_, cn in enumerate(COMP):
            a = ax[qi, ci_]; x = Q1[(Q1.pos == q) & (Q1.comp == cn) & (Q1.metric == 'gold_logit')].sort_values('layer')
            for k in ('TE', 'DE', 'IE'):
                a.fill_between(x.layer, x[f'{k}_target_lo'], x[f'{k}_target_hi'], color=col[k], alpha=0.15, lw=0)
                a.plot(x.layer, x[f'{k}_target'], '-o', ms=3, color=col[k], lw=1.5)
                a.annotate(k, (x.layer.iloc[-1], x[f'{k}_target'].iloc[-1]), xytext=(5, 0), textcoords='offset points', color=col[k], weight='bold', fontsize=9, va='center')
            a.axhline(0, color=grey, lw=0.8)
            for r in x.itertuples():
                if r.carrier_label:
                    a.scatter([r.layer], [r.TE_target], s=110, facecolors='none', edgecolors='k', lw=1.2, zorder=5)
                    a.annotate(f'{r.TE_target:+.2f}\n{r.carrier_label}', (r.layer, r.TE_target), xytext=(0, 9), textcoords='offset points', ha='center', fontsize=7)
            a.set_title(f'{q} · {cn}: title-specific output patched to false_0 (target)', fontsize=10); a.set_ylabel('Δ gold logit')
            a.spines[['top', 'right']].set_visible(False)
    for a in ax[1]: a.set_xlabel('layer')
    fig.text(0.5, -0.01, r'$TE=\ell_{gold}(\mathrm{true})-\ell_{gold}(\mathrm{patched})$,  $DE=\mathrm{rms}^{true}\,\Delta_{l,c}\cdot(\gamma\odot W_U[gold])$,  $IE=TE-DE$', ha='center', color=grey, fontsize=10)
    fig.text(0.5, -0.04, rf'$n={nt}$ target papers; author-team bootstrap 2,000, 95% CI bands; circled = carries TE (CI > 0, ≥ 0.10)', ha='center', color=grey, fontsize=10)
    fig.text(0.5, -0.07, 'TE > 0: this block\'s title-specific output raises the right next token; IE > DE: mostly through later blocks', ha='center', color=grey, fontsize=9.5)
    fig.tight_layout(); f = out / 'q1_te_de_ie.png'; fig.savefig(f, dpi=140, bbox_inches='tight'); plt.close(fig); figs.append(f.name)
    jn = [j for j, _, _ in JOBS]
    fig, ax = plt.subplots(1, 4, figsize=(16, 7.5))
    for qi, q in enumerate(POS):
        for ci_, cn in enumerate(COMP):
            a = ax[qi * 2 + ci_]; x = Q2[(Q2.pos == q) & (Q2.comp == cn) & (Q2.layer != 'L50-63')].copy(); x['layer'] = x.layer.astype(int); x = x.sort_values('layer')
            M = x[jn].to_numpy(float); vm = max(np.nanmax(np.abs(Q2[(Q2.layer != 'L50-63') & (Q2.comp != 'attn+mlp')][jn].to_numpy(float))), 1e-6)
            im = a.imshow(M, cmap='RdBu_r', vmin=-vm, vmax=vm, aspect='auto')
            for i in range(M.shape[0]):
                for j in range(M.shape[1]):
                    s_ = (x[f'{jn[j]}_lo'].iloc[i] > 0) or (x[f'{jn[j]}_hi'].iloc[i] < 0)
                    a.text(j, i, f'{M[i, j]:+.2f}' + ('*' if s_ else ''), ha='center', va='center', fontsize=6.5, weight='bold' if s_ else 'normal')
                mj = x.main_job.iloc[i]
                if mj in jn: a.add_patch(plt.Rectangle((jn.index(mj) - 0.5, i - 0.5), 1, 1, fill=False, ec='k', lw=1.6))
            a.set_xticks(range(len(jn))); a.set_xticklabels(jn, rotation=30, fontsize=8); a.set_yticks(range(len(x))); a.set_yticklabels(x.layer, fontsize=7)
            a.set_title(f'{q} · {cn}', fontsize=10)
    fig.colorbar(im, ax=ax, fraction=0.015, label='z-effect (positive = helps the right answer)')
    fig.text(0.45, 0.0, r'$z_{job}=s_{job}\,[\mathrm{job}(\mathrm{true})-\mathrm{job}(\mathrm{patched})]/\mathrm{SD}_{papers}(\mathrm{job}^{true})$', ha='center', color=grey, fontsize=10)
    fig.text(0.45, -0.03, rf'$n={nt}$ target papers; * = 95% CI excludes 0; box = main job (> 50% of summed |z|, CI ≠ 0)', ha='center', color=grey, fontsize=10)
    fig.text(0.45, -0.06, 'z > 0: removing this block\'s title-specific write hurts that job', ha='center', color=grey, fontsize=9.5)
    f = out / 'q2_jobs_heatmap.png'; fig.savefig(f, dpi=140, bbox_inches='tight'); plt.close(fig); figs.append(f.name)
    return figs


def f3(x): return f'{x:+.3f}' if x is not None and np.isfinite(x) else 'nan'


def report(out, meta, chk, Q1, Q2, add, rd, al, figs, JOBS):
    L = ['# Late layers L50–L63, batch 1 (Q1, Q2, 3a) — EXPLORATORY', '',
         f'Run {meta["created"]}; rules sha256 {meta["rules_sha256"][:16]}… (verified); script sha256 {meta["script_sha256"][:16]}…; papers {meta["n"]} '
         f'(target {meta["n_target"]}, control {meta["n_control"]}); author-team bootstrap {NB} (seed {BSEED}), 95 % percentile CI.'
         + (' **TINY TEST — random model, numbers meaningless.**' if meta['tiny'] else ''), '',
         '## Q1 — total / direct / indirect effect (gold logit; target; L50–63, one block patched to its false_0 value at q)', '']
    for q in POS:
        L += [f'### {q}', '', '| layer | comp | TE [CI] | DE [CI] | IE [CI] | norm part (DEren−DE) | TE T−C (within bins) [CI] | label | m TE [CI] |', '|---|---|---|---|---|---|---|---|---|']
        x = Q1[(Q1.pos == q) & (Q1.metric == 'gold_logit') & (Q1.comp != 'attn+mlp')].sort_values(['layer', 'comp'])
        xm = Q1[(Q1.pos == q) & (Q1.metric == 'm')].set_index(['layer', 'comp'])
        for r in x.itertuples():
            mm = xm.loc[(r.layer, r.comp)]
            L.append(f'| {r.layer} | {r.comp} | {f3(r.TE_target)} [{f3(r.TE_target_lo)}, {f3(r.TE_target_hi)}] | {f3(r.DE_target)} [{f3(r.DE_target_lo)}, {f3(r.DE_target_hi)}] | '
                     f'{f3(r.IE_target)} [{f3(r.IE_target_lo)}, {f3(r.IE_target_hi)}] | {f3(r.DEren_target - r.DE_target)} | {f3(r.TE_tc)} [{f3(r.TE_tc_lo)}, {f3(r.TE_tc_hi)}] | '
                     f'{r.carrier_label}{" (T−C>0)" if (r.carrier_label and r.recog_specific) else ""}{"" if (not r.carrier_label or r.m_agrees) else " (gold-logit only)"} | '
                     f'{f3(mm.TE_target)} [{f3(mm.TE_target_lo)}, {f3(mm.TE_target_hi)}] |')
        L.append('')
        y = Q1[(Q1.pos == q) & (Q1.metric == 'gold_logit') & (Q1.comp == 'attn+mlp') & (Q1.carrier_label != '')]
        L.append(f'- Layers (attn+mlp summed) carrying TE at {q}: ' + (', '.join(f'L{r.layer} {f3(r.TE_target)} ({r.carrier_label})' for r in y.itertuples()) or 'none'))
        for mn in ('gold_logit', 'm'):
            a_ = add[f'{q}_{mn}']
            L.append(f'- {mn}: Σ single-block TE {f3(a_["sum_TE"][0])} [{f3(a_["sum_TE"][1])}, {f3(a_["sum_TE"][2])}]; joint patch of all 28 blocks {f3(a_["joint_TE"][0])} '
                     f'[{f3(a_["joint_TE"][1])}, {f3(a_["joint_TE"][2])}]; Σ DE {f3(a_["sum_DE"][0])}; whole-run true − false_0 {f3(a_["whole_run_true_minus_false0"][0])} '
                     f'[{f3(a_["whole_run_true_minus_false0"][1])}, {f3(a_["whole_run_true_minus_false0"][2])}]')
        L.append('')
    jn = [j for j, _, _ in JOBS]
    L += ['## Q2 — layer × job matrix (z units; positive = the title-specific write helps that job; target)', '',
          'Token sets / jobs: see rules §1, §4. SD used for z (target, unpatched true row): ' + json.dumps({q: {k: round(v, 4) for k, v in meta['sd'][q].items()} for q in POS}), '']
    for q in POS:
        L += [f'### {q}', '', '| layer | comp | ' + ' | '.join(jn) + ' | main job | (sec.) m_id | own-top-wrong | Δrms |', '|---|---|' + '---|' * (len(jn) + 4)]
        x = Q2[Q2.pos == q]
        for r in x.itertuples():
            rr = r._asdict()
            cells = [f'{f3(rr[j])}{"*" if (rr[j + "_lo"] > 0 or rr[j + "_hi"] < 0) else ""}' for j in jn]
            L.append(f'| {r.layer} | {r.comp} | ' + ' | '.join(cells) + f' | {r.main_job} | {f3(rr["identity_mid"])} | {f3(rr["suppression_toptw"])} | {f3(rr["rms"])} |')
        L.append('')
    L += ['Secondary columns (identity m_id in z, own-top-wrong in z, Δrms raw), control and T−C for every job: `q2_jobs.csv`.', '',
          '### P0 vs PS readings (rules §4, applied literally to the summed L50–63 attn+mlp row)', ''] + [f'- {r}' for r in rd] + ['']
    L += ['## 3a — key alignment of L57–61 writer neurons with the mid-band title-specific writes', '']
    if al is None: L.append('- not run yet')
    else:
        L.append(f'- {al["summary"]}')
        L += ['', '| key | weight | group | same paper | − random paper [CI] | − random neurons [CI] | reading |', '|---|---|---|---|---|---|---|']
        for r in al['rows']:
            L.append(f'| {r["key"]} | {r["w"]} | {r["group"]} | {r["same"]:.4f} | {f3(r["d_rp"])} [{f3(r["d_rp_lo"])}, {f3(r["d_rp_hi"])}] | '
                     f'{f3(r["d_rn"])} [{f3(r["d_rn_lo"])}, {f3(r["d_rn_hi"])}] | {r.get("reading", "")} |')
    L += ['', '## Checks (WARN only)', '', '- ' + json.dumps(chk, default=str)[:3000], '', 'Figures: ' + ', '.join(f'`{f}`' for f in figs), '',
          '## Limits', '', '- Patching swaps one block output at one position for its false_0 value (different earlier context): TE = effect of the title-specific '
          'part of that output, not the block\'s whole function. IE includes final-norm rescaling (separated as "norm part"). Teacher-forced chain prompt; '
          'one false title; exploratory, not a locked test.']
    (out / 'batch1_report.md').write_text('\n'.join(L) + '\n')


# ------------------------------------------------------------------ 3a (CPU)
SNAP = Path('/scratch/zhang.zhiqi2/hf/hub/models--Qwen--Qwen3-32B/snapshots/9216db5781bf21249d130ec9da846c4624c16137')
NEU_L = [57, 58, 59, 60, 61]; TOPK = 200
KEY_L = [int(x) for x in os.environ.get('LB1_KEYL', '52 53 54 55 56').replace(',', ' ').split()]   # env override = exploratory control keys (default = rules)


def align(a):
    import torch, pandas as pd
    from safetensors import safe_open
    check_rules(); torch.set_num_threads(int(os.environ.get('SLURM_CPUS_PER_TASK', 4))); t0 = time.monotonic()
    out = Path(a.out) if a.out else P['sum']; out.mkdir(parents=True, exist_ok=True)
    g1 = sorted((A.R13 / 'raw/genbattery/g1').glob('shard_*.npz')); rr = sorted((A.R13 / 'raw/p0ps_resid').glob('shard_*.npz'))
    if a.shards: keep = {int(x) for x in a.shards.split(',')}; g1 = [f for f in g1 if int(f.stem[-3:]) in keep]; rr = [f for f in rr if int(f.stem[-3:]) in keep]
    pids, top, keys = [], [], []
    for f1, f2 in zip(g1, rr):
        z = np.load(f1); y = np.load(f2); assert (z['paper_id'] == y['paper_id']).all()
        rt, rf = z['true__rms'][:, 1].astype(np.float32), z['false_0__rms'][:, 1].astype(np.float32)
        ts = z['true__neu_dla'][:, :, 1].astype(np.float32) - z['false_0__neu_dla'][:, :, 1].astype(np.float32) * (rt / rf)[:, None, None]   # [n, 5, I]
        ts = ts.reshape(len(ts), -1); top.append(np.argsort(-ts, 1)[:, :TOPK])
        Ly = list(y['layers']); ci_ = list(y['conds']); R = y['resid'][:, :, 1].astype(np.float32)          # [n, 3, 20, d] at PS
        w = lambda c, l: R[:, ci_.index(c), Ly.index(l)] - R[:, ci_.index(c), Ly.index(l - 1)]
        K = [w('true', l) - w('false_0', l) for l in KEY_L]
        K.append((R[:, ci_.index('true'), Ly.index(KEY_L[-1])] - R[:, ci_.index('true'), Ly.index(KEY_L[0] - 1)]) - (R[:, ci_.index('false_0'), Ly.index(KEY_L[-1])] - R[:, ci_.index('false_0'), Ly.index(KEY_L[0] - 1)]))
        keys.append(np.stack(K, 1)); pids += list(z['paper_id'])
    top = np.concatenate(top); keys = np.concatenate(keys); pids = np.array(pids); N = len(pids); I = 25600
    knames = [f'L{l}' for l in KEY_L] + ['band A (L52–56 sum)' if KEY_L == [52, 53, 54, 55, 56] else f'band L{KEY_L[0]}–{KEY_L[-1]} sum']
    log('3a loaded', N, 'papers', keys.shape, round(time.monotonic() - t0), 's')
    wm = json.loads((SNAP / 'model.safetensors.index.json').read_text())['weight_map']
    def get(n):
        with safe_open(str(SNAP / wm[n]), framework='pt') as f: return f.get_tensor(n).float()
    rng = np.random.default_rng(BSEED)
    lay_of = top // I
    # random neurons: same per-layer counts per paper
    rn = np.zeros_like(top)
    for n in range(N):
        for li in range(len(NEU_L)):
            k = int((lay_of[n] == li).sum())
            if k: rn[n, lay_of[n] == li] = li * I + rng.choice(I, k, replace=False)
    while True:
        perm = rng.permutation(N)
        if not (perm == np.arange(N)).any(): break
    Kn = keys / (np.linalg.norm(keys, axis=-1, keepdims=True) + 1e-12)          # [N, nk, d]
    res = {w: {'same': np.zeros((N, Kn.shape[1])), 'rp': np.zeros((N, Kn.shape[1])), 'rn': np.zeros((N, Kn.shape[1]))} for w in ('gate', 'up')}
    allcos = {w: [] for w in ('gate', 'up')}
    for w in ('gate', 'up'):
        acc = {k: np.zeros((N, Kn.shape[1])) for k in ('same', 'rp', 'rn')}
        for li, l in enumerate(NEU_L):
            Wt = get(f'model.layers.{l}.mlp.{w}_proj.weight') * get(f'model.layers.{l}.post_attention_layernorm.weight')[None]
            Wt = Wt / Wt.norm(dim=1, keepdim=True)
            C_all = (torch.from_numpy(Kn.reshape(-1, Kn.shape[-1])) @ Wt.T).reshape(N, Kn.shape[1], I).abs().numpy()   # [N, nk, I]
            Cp = C_all[perm]
            allcos[w].append(float(np.std((torch.from_numpy(Kn[:, -1]) @ Wt.T).numpy())))
            for n in range(N):
                ms = lay_of[n] == li; mr = (rn[n] // I) == li
                if ms.any():
                    idx = top[n, ms] - li * I
                    acc['same'][n] += C_all[n][:, idx].sum(1); acc['rp'][n] += Cp[n][:, idx].sum(1)
                if mr.any(): acc['rn'][n] += C_all[n][:, rn[n, mr] - li * I].sum(1)
            log('3a', w, l, round(time.monotonic() - t0), 's'); del C_all, Cp, Wt
        for k in acc: res[w][k] = acc[k] / TOPK
    B = A.Boot(nb=NB, seed=BSEED); grp = B.meta.group_tight.reindex(pids).to_numpy()
    rows = []
    for w in ('gate', 'up'):
        for ki, kn in enumerate(knames):
            for gn, gm in (('all', np.ones(N, bool)), ('target', grp == 'target'), ('control', grp == 'control')):
                sm = res[w]['same'][:, ki]; d1 = sm - res[w]['rp'][:, ki]; d2 = sm - res[w]['rn'][:, ki]
                e1, b1 = B.mean(pids[gm], d1[gm]); e2, b2 = B.mean(pids[gm], d2[gm]); l1, h1 = A.Boot.ci(b1); l2, h2 = A.Boot.ci(b2)
                r = dict(key=kn, w=w, group=gn, same=float(sm[gm].mean()), rp=float(res[w]['rp'][gm, ki].mean()), rn=float(res[w]['rn'][gm, ki].mean()),
                         d_rp=e1, d_rp_lo=l1, d_rp_hi=h1, d_rn=e2, d_rn_lo=l2, d_rn_hi=h2)
                if l1 > 0 and l2 > 0: r['reading'] = 'reads the paper-specific key' + (' (tiny)' if min(e1, e2) < 0.002 else '')
                elif l2 > 0: r['reading'] = 'generic title-present alignment only' + (' (tiny)' if e2 < 0.002 else '')
                else: r['reading'] = 'no key alignment'
                rows.append(r)
    df = pd.DataFrame(rows); df.to_csv(out / 'align_3a.csv', index=False)
    prim = [r for r in rows if r['key'].startswith('band') and r['w'] == 'gate' and r['group'] == 'all'][0]
    summ = (f'Primary (band-A key, gate rows, all {N} papers): mean |cos| same paper {prim["same"]:.4f}, random paper {prim["rp"]:.4f}, random neurons '
            f'{prim["rn"]:.4f}; same − random paper {f3(prim["d_rp"])} [{f3(prim["d_rp_lo"])}, {f3(prim["d_rp_hi"])}], same − random neurons {f3(prim["d_rn"])} '
            f'[{f3(prim["d_rn_lo"])}, {f3(prim["d_rn_hi"])}] → **{prim["reading"]}**. SD of cos over all neurons (gate, band-A key): '
            f'{np.mean(allcos["gate"]):.4f} (1/√5120 = {1 / np.sqrt(5120):.4f}).')
    (out / 'align_results.json').write_text(json.dumps(dict(summary=summ, rows=rows, n=N, sd_cos=allcos, rules_sha256=RULES_SHA, script_sha256=sha(__file__),
                                                            created=time.strftime('%Y-%m-%dT%H:%M:%S')), indent=1, default=float))
    log('3a DONE', summ, round(time.monotonic() - t0), 's')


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
    if a.cmd == 'prep': prep(a)
    elif a.cmd == 'work': work(a)
    elif a.cmd == 'analyze': analyze(a)
    elif a.cmd == 'align':
        if a.shards == '99': a.shards = None
        align(a)
    elif a.cmd == 'tiny': tiny(a)
    else: raise SystemExit('unknown command')


if __name__ == '__main__':
    main()
