"""EXPLORATORY (new file 2026-12-03) X1: is the silent first answer position a POSITION gate or a TOKEN-TYPE gate?
Rules: 381_stage13/summary_gatetype/rules_written_before_data.md (sha 1f4177f5...). Reuses a40_writeout.py / genbattery.py read-only.
Formats whose first answer token is the surname: SF (" Surname, Given") after the Stage-10 '\nAuthors:' prompt, and CIT
(a39 S1 '\nIn-text citation: (' + 'Surname'). Records exactly as a40 (a40_writeout.one) at two positions F (first) and G."""
import os, sys, json, time, argparse
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A
import a40_writeout as W

RULES = A.R13 / 'summary_gatetype/rules_written_before_data.md'; RULES_SHA = '1f4177f5f7eece689c41e04c56425e3085959527bda021640a0be1d0d009d5a1'
OUT = Path(os.environ.get('X1_OUT', A.R13 / 'raw/gatetype')); SUM = Path(os.environ.get('X1_SUM', A.R13 / 'summary_gatetype'))
CONDS = ['true', 'false_0', 'false_1']; FMTS = ['SF', 'CIT']; WL = W.W_L
CIT_SUFFIX = '\nIn-text citation: ('                        # = a39_surname_first.SUFFIX['S1']
NPAP = {'n': None}


def log(*x): print(time.strftime('%Y-%m-%dT%H:%M:%S'), 'x1', *x, flush=True)
def check_rules():
    if W.sha(RULES) != RULES_SHA: raise SystemExit('X1 RULES CHANGED')


def enc(C, s): return C.tok(s, add_special_tokens=False).input_ids


def build(C, pid, cond):
    """dict fmt -> ch (ids, pos{P0,PS}, gold{P0,PS}) with P0 := F (first answer position), PS := G (after ', ' in SF; = F in CIT)."""
    G = W.gb(); base = G.chain(C, pid, cond)                 # chain rule (same eligibility as a40)
    if base is None: return None, None
    names = [x.strip() for x in str(C.P.loc[pid, 'authors']).split(';') if x.strip()]
    if not names or len(names[0].split()) < 2: return None, None
    a0 = names[0]; sur = a0.split()[-1]; giv = ' '.join(a0.split()[:-1])
    L = C.layout(pid, cond); text = L['text']; ids = list(L['ids'])
    es, eg = enc(C, ' ' + sur), enc(C, ' ' + giv); lp = len(ids)
    sf = dict(ids=ids + es + [G.COMMA] + eg[:1], pos=dict(P0=lp - 1, PS=lp - 1 + len(es) + 1), gold=dict(P0=es[0], PS=eg[0]))
    assert text.endswith('\nAuthors:')
    t2 = text[:-len('\nAuthors:')] + CIT_SUFFIX; i2 = list(C.tok(t2).input_ids); ec = enc(C, sur)
    cit = dict(ids=i2 + ec[:1], pos=dict(P0=len(i2) - 1, PS=len(i2) - 1), gold=dict(P0=ec[0], PS=ec[0]))
    tokchk = dict(sf=C.tok(text + ' ' + sur + ', ' + giv).input_ids[:lp + len(es) + 1 + len(eg)] == ids + es + [G.COMMA] + eg,
                  cit=C.tok(t2 + sur).input_ids == i2 + ec)
    roles = [C.role[r] for r in C.ctx[pid][0][1]]
    return dict(SF=sf, CIT=cit), dict(tok=tokchk, role0=roles[0], sur=sur, giv=giv, n_sur=len(es))


def compute(C, k):
    W.setup(C); pids = W.papers_of(k)
    if NPAP['n']: pids = pids[:NPAP['n']]
    keys = ('mlp', 'attn', 'emb', 'rms', 'gold_logit', 'rank'); out = {f'{f}__{x}': [] for f in FMTS for x in keys}
    keep, role0, nsur, tok_sf, tok_cit = [], [], [], [], []; dla = []; skipped = 0
    for pid in pids:
        chs = {}; info = None
        for c in CONDS:
            chs[c], inf = build(C, pid, c)
            if c == 'true': info = inf
        if any(v is None for v in chs.values()): skipped += 1; continue
        for f in FMTS:
            res = {c: W.one(C, chs[c][f]) for c in CONDS}
            for x in keys: out[f'{f}__{x}'].append(np.stack([res[c][x] for c in CONDS]))
            for c in CONDS:
                r = res[c]; tot = (r['mlp'].sum(0) + r['attn'].sum(0) + r['emb']) * r['rms']
                dla += list(np.abs(tot - r['gold_logit']) / (0.5 + 0.02 * np.abs(r['gold_logit'])))
        keep.append(pid); role0.append(info['role0']); nsur.append(info['n_sur']); tok_sf.append(info['tok']['sf']); tok_cit.append(info['tok']['cit'])
    d = {x: np.stack(v) if v else np.zeros(0) for x, v in out.items()}
    d.update(paper_id=np.array(keep), role0=np.array(role0), n_sur=np.array(nsur), tok_sf=np.array(tok_sf), tok_cit=np.array(tok_cit))
    dmax = float(max(dla)) if dla else 0.0
    chk = dict(dla_max_ratio=dmax, dla_warn=dmax > 1.0, skipped=skipped, tok_sf_ok=int(np.sum(tok_sf)), tok_cit_ok=int(np.sum(tok_cit)), n=len(keep))
    if chk['dla_warn']: log('WARN DLA sum vs gold logit ratio', dmax)
    return d, dict(check=chk, rules_sha=RULES_SHA)


def out_path(k): return OUT / f'shard_{k:03d}.npz'


def work(a, tiny=False):
    check_rules(); OUT.mkdir(parents=True, exist_ok=True)
    units = A.parse_shards(None if a.shards == 'all' else a.shards.replace('_', ','), W.n_shards())
    t0 = time.monotonic(); miss, C = A.work(units, out_path, compute, max_minutes=a.max_minutes, tiny=tiny, tag='x1')
    log('TIMING total_s', round(time.monotonic() - t0, 1), 'units', units, 'missing', miss); return miss


# ------------------------------------------------------------------ analysis (CPU)
def load(root):
    fs = sorted(Path(root).glob('shard_*.npz')); parts = [dict(np.load(f, allow_pickle=False)) for f in fs]
    d = {k: np.concatenate([p[k] for p in parts]) for k in parts[0] if k != 'meta'}
    d['metas'] = [json.loads(str(p['meta'])) for p in parts]; return d


def wfix(mlp, rms, q, alt=False):
    """mlp [n,3,64,2], rms [n,3,2] -> fixed-scale W at position q (true − false_0, or − mean(false_0,false_1))."""
    s = mlp[:, :, WL, q].astype(float).sum(2)
    ref = s[:, 1] if not alt else s[:, 1:3].mean(1)
    return (s[:, 0] - ref) * rms[:, 0, q].astype(float)


def analyze(a):
    import pandas as pd
    check_rules(); root = Path(a.root) if a.root else OUT; out = Path(a.out) if a.out else SUM; out.mkdir(parents=True, exist_ok=True)
    D = load(root); pids = D['paper_id']; n = len(pids)
    q = {}
    for f in FMTS:
        q[f'W_{f}(F)'] = wfix(D[f'{f}__mlp'], D[f'{f}__rms'], 0); q[f'W_{f}(F) alt'] = wfix(D[f'{f}__mlp'], D[f'{f}__rms'], 0, True)
        q[f'gold_logit_{f}(F) true'] = D[f'{f}__gold_logit'][:, 0, 0].astype(float)
        q[f'log10rank_{f}(F) true'] = np.log10(D[f'{f}__rank'][:, 0, 0].astype(float))
    q['W_SF(G)'] = wfix(D['SF__mlp'], D['SF__rms'], 1)
    have_ref = not a.tiny
    if have_ref:
        R = W.load_raw(A.R13 / 'raw/a40'); ix = {p: i for i, p in enumerate(R['paper_id'])}; j = np.array([ix.get(p, -1) for p in pids])
        ok = j >= 0
        for qi, nm in [(0, 'P0'), (1, 'PS')]:
            s = R['mlp'][:, :, W.W_L, qi].astype(float).sum(2); v = (s[:, 0] - s[:, 1]) * R['rms'][:, 0, qi].astype(float)
            q[f'W_chain({nm})'] = np.where(ok, v[np.clip(j, 0, None)], np.nan)
        q['W_SF(F) − W_chain(PS)'] = q['W_SF(F)'] - q['W_chain(PS)']; q['W_SF(F) − W_chain(P0)'] = q['W_SF(F)'] - q['W_chain(P0)']
        q['W_CIT(F) − W_chain(PS)'] = q['W_CIT(F)'] - q['W_chain(PS)']; q['W_CIT(F) − W_chain(P0)'] = q['W_CIT(F)'] - q['W_chain(P0)']
    B = A.Boot(nb=2000 if not a.tiny else 50, seed=51)
    grp = B.meta.group_tight.reindex(pids).to_numpy() if not a.tiny else np.array(['target', 'control'] * n)[:n]
    role = D['role0']; rows = []
    strata = [('all', np.ones(n, bool)), ('target', grp == 'target'), ('control', grp == 'control'),
              ('initial_first', role == 'initial_first'), ('given_first', role == 'given_first')]
    for nm, v in q.items():
        for sn, m in strata:
            m = m & np.isfinite(v)
            if m.sum() < 3: continue
            e, b = B.mean(pids[m], v[m]); lo, hi = A.Boot.ci(b); rows.append(dict(quantity=nm, stratum=sn, n=int(m.sum()), est=e, lo=lo, hi=hi))
        if not a.tiny and nm.startswith('W_'):
            e, b, nb = B.tc(pids[np.isfinite(v)], v[np.isfinite(v)], min_n=20); lo, hi = A.Boot.ci(b)
            rows.append(dict(quantity=nm, stratum='target − control (within bins)', n=int(np.isfinite(v).sum()), est=e, lo=lo, hi=hi))
    df = pd.DataFrame(rows); df.to_csv(out / 'x1_stats.csv', index=False)
    g = lambda nm, s='all': df[(df.quantity == nm) & (df.stratum == s)].iloc[0]

    def reading(nm):
        r = g(nm)
        if r.est >= 1.0 and r.lo > 0: return 'R1', 'gate = token type: the late MLPs push the surname at the first answer position'
        if r.lo > -0.5 and r.hi < 0.5: return 'R2', 'gate = position: the first answer position is silent even for a surname'
        return 'R3', 'partial / inconclusive'
    r_sf, r_cit = reading('W_SF(F)'), reading('W_CIT(F)')
    cons = 'format-dependent (do not generalise)' if {r_sf[0], r_cit[0]} == {'R1', 'R2'} else 'consistent' if r_sf[0] == r_cit[0] else 'partly consistent'
    chk = [m['check'] for m in D['metas']]
    L = ['# X1 — position gate or token-type gate? (EXPLORATORY; rules sha 1f4177f5…)\n',
         f'n = {n} papers (a40 sample); conditions true / false_0 / false_1; W = Σ L56–63 MLP push, true − false_0, fixed true-run scale.\n',
         f'**Primary (SF, surname first): {r_sf[0]} — {r_sf[1]}.**', f'**Replication (CIT): {r_cit[0]} — {r_cit[1]}.** SF vs CIT: {cons}.\n',
         '| quantity | stratum | n | est | 95% CI |', '|---|---|---|---|---|']
    L += [f'| {r.quantity} | {r.stratum} | {r.n} | {r.est:+.3f} | [{r.lo:+.3f}, {r.hi:+.3f}] |' for r in df.itertuples()]
    L += ['', f'Checks (WARN only): DLA max ratio {max(c["dla_max_ratio"] for c in chk):.3f} (> 1 = WARN); skipped {sum(c["skipped"] for c in chk)};'
          f' tokenisation equal to full-text re-tokenisation: SF {sum(c["tok_sf_ok"] for c in chk)}/{n}, CIT {sum(c["tok_cit_ok"] for c in chk)}/{n}.',
          f'Name types (token 0 role): {pd.Series(role).value_counts().to_dict()}.',
          'Limits: teacher forcing; formats differ from the chain prompt in more than token order; direct effects only; exploratory.']
    (out / 'report.md').write_text('\n'.join(L)); print('\n'.join(L))


def tiny(a):
    global OUT, SUM
    root = Path(a.root); OUT = root / 'raw'; SUM = root / 'summary'; NPAP['n'] = a.npap
    class X: pass
    w = X(); w.shards = '0'; w.max_minutes = a.max_minutes; miss = work(w, tiny=True)
    n0 = len(list(OUT.glob('*.npz'))); work(w, tiny=True); log('tiny skip-if-done files', n0, len(list(OUT.glob('*.npz'))))
    y = X(); y.root = str(OUT); y.out = str(SUM); y.tiny = True; analyze(y); log('TINY DONE missing', miss)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--shards', default='0')
    ap.add_argument('--max-minutes', type=float, default=50); ap.add_argument('--root'); ap.add_argument('--out')
    ap.add_argument('--npap', type=int, default=3); ap.add_argument('--tiny', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'work': work(a)
    elif a.cmd == 'analyze': analyze(a)
    elif a.cmd == 'tiny': tiny(a)
    elif a.cmd == 'remaining': print('missing', [k for k in range(W.n_shards()) if not out_path(k).exists()])
    else: raise SystemExit('unknown command')


if __name__ == '__main__':
    main()
