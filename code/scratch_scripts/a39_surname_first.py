"""Addendum 39 (LOCKED 2026-12-02): surname-first answer formats (Part 1) and which name piece unlocks the other (Part 2).

Plan: /scratch/zhang.zhiqi2/jlens/391_groups/config/prereg_addendum39.md (sha256 checked at every start; never edited).
Read-only imports: 14_groups/prereg16_a16.py (Data, allocate, pick_control, cohort_table, list_text, split_items, match_items,
match_surname, words, generate, tf_run, tf_frame, parity_check, load_model, EOS, COMMA) and 13_stage13/a18b_common.py (Boot).

Commands:
  freeze                      draw the sample (CPU; refuses to overwrite)
  precheck                    CPU: units, tokenisation checks (WARN only)
  tiny --root DIR             whole pipeline on a random 64-layer model (CPU) incl. analysis and skip-if-done
  work --shards 0,99|all [--max-minutes M]
  remaining
  analyze [--root DIR --out DIR]
Outputs: 381_stage13/raw/a39/{gen,samp,tf,meta}/shard_KKK.{parquet,json} (meta written last = done marker).
"""
import argparse, hashlib, json, os, re, sys, time
from pathlib import Path
import numpy as np

H = Path.home() / 'jlens_work'; J = Path('/scratch/zhang.zhiqi2/jlens')
sys.path.insert(0, str(H / '13_stage13'))
import a18b_common as A

CFG = J / '391_groups/config'
PREREG = CFG / 'prereg_addendum39.md'; PREREG_SHA = 'ebbde14317bb77cb1200d6898c51c080b8991c929bc1e00cc7f3f71d06b51815'
CFG_OUT = Path(os.environ.get('A39_CFG', CFG))
SAMPLE = CFG_OUT / 'prereg39_sample.parquet'
OUT = Path(os.environ.get('A39_OUT', J / '381_stage13/raw/a39'))
SUM = Path(os.environ.get('A39_SUM', J / '381_stage13/summary_a39'))
SEED, PER_SHARD, QUOTA = 1202, 50, {'A': 600, 'B': 600}
PARITY_SHARD = 99
TITLE_CONDS = ['true'] + [f'false_{k}' for k in range(5)] + ['delete']
GEN_CONDS = ['true', 'delete', 'false_0']
SUFFIX = {'S1': '\nIn-text citation: (', 'S2': "\nThe first author's surname, written out in full, is"}
MAX_NEW = {'F0': 80, 'S1': 20, 'S2': 20}; MAX_NEW_SAMP = {'F0': 48, 'S1': 20, 'S2': 20}
NSAMP, TEMP, SSEED = 10, 0.7, 20261202
DELTA, ALPHA, NB = 0.05, 0.05, 2000
HEAD_CUT = re.compile(r' et al|,|;|\(|\)| and |&')

_M = {}
def a16():
    if 'm' not in _M: _M['m'] = A.load_mod(H / '14_groups/prereg16_a16.py', 'a16_for_a39')
    return _M['m']
def log(*x): print(time.strftime('%Y-%m-%dT%H:%M:%S'), 'a39', *x, flush=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_prereg():
    h = sha(PREREG)
    if h != PREREG_SHA: raise SystemExit(f'PREREG 39 CHANGED {h}')
    return h


# ------------------------------------------------------------------ parsing of surname-first answers
def head_of(full):
    lines = [l for l in full.split('\n') if l.strip()]
    h = lines[0] if lines else ''
    m = HEAD_CUT.search(h)
    return (h[:m.start()] if m else h).strip()


def sur_ok(head, true_name):
    M = a16(); w = M.words(head); tw = M.words(true_name)
    return bool(w) and bool(tw) and tw[-1] in (w[-1], w[0])


def is_letter(head): return bool(re.fullmatch(r'[A-Z]\.?', head.strip()))


def f0_first_letter_or_empty(items):
    return (not items) or is_letter(items[0])


# ------------------------------------------------------------------ freeze
def freeze(a):
    import pandas as pd
    check_prereg(); M = a16()
    if SAMPLE.exists(): raise SystemExit(f'{SAMPLE} exists; refusing to overwrite')
    p = M.cohort_table(); rng = np.random.default_rng(SEED)
    excl = set(pd.read_parquet(CFG / 'prereg16_sample_B.parquet').paper_id) | set(pd.read_parquet(J / '381_stage13/a18b_config/sample600.parquet').paper_id)
    share = pd.read_parquet(J / '361_stage11/config/sample.parquet').citation_bin.value_counts().to_dict()
    rec = dict(created=time.strftime('%Y-%m-%dT%H:%M:%S'), script_sha256=sha(__file__), prereg_sha256=PREREG_SHA, seed=SEED,
               n_excluded_ids=len(excl), rng_order='A (bins) -> B (bins) -> controls per paper (paper_id order)')
    rows = []
    for g in ['A', 'B']:
        cand = p[(p.grp == g) & ~p.paper_id.isin(excl)]
        avail = {b: int((cand.citation_bin == b).sum()) for b in share}
        alloc, notes = M.allocate(share, avail, QUOTA[g])
        rec[f'alloc_{g}'] = dict(alloc=alloc, notes=notes, n=int(sum(alloc.values())), candidates=int(len(cand)))
        log(g, alloc, notes)
        for b, gg in cand.groupby('citation_bin'):
            if b not in alloc: continue
            k = alloc[b]; pick = gg.iloc[rng.choice(len(gg), k, replace=False)] if k < len(gg) else gg
            rows += [dict(paper_id=x, grp=g) for x in pick.paper_id]
    s = pd.DataFrame(rows).sort_values('paper_id').reset_index(drop=True)
    s['shard'] = np.arange(len(s)) // PER_SHARD
    P = p.set_index('paper_id', drop=False); out = []
    for r in s.itertuples():
        row = P.loc[r.paper_id]; c, _ = M.pick_control(p, row, rng)
        out.append(dict(paper_id=r.paper_id, grp=r.grp, shard=int(r.shard), citation_bin=row.citation_bin, field=row.field,
                        n_authors=int(row.n_authors_listed), team=str(row.team), fa_type=row.fa_type, ctrl_paper_id=c, parity=False))
    b16 = pd.read_parquet(CFG / 'prereg16_sample_B.parquet').sort_values('paper_id')
    par = pd.concat([b16[b16.grp == 'A'].head(25), b16[b16.grp == 'B'].head(25)])
    for r in par.itertuples():
        out.append(dict(paper_id=r.paper_id, grp=r.grp, shard=PARITY_SHARD, citation_bin=r.citation_bin, field=r.field, n_authors=int(r.n_authors),
                        team=str(r.team), fa_type=r.fa_type, ctrl_paper_id=r.ctrl_paper_id, parity=True))
    df = pd.DataFrame(out)
    CFG_OUT.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SAMPLE, index=False); h = sha(SAMPLE); Path(str(SAMPLE) + '.sha256').write_text(f'{h}  {SAMPLE.name}\n'); os.chmod(SAMPLE, 0o444)
    m = df[~df.parity]
    rec.update(n=len(m), shards=int(m.shard.max()) + 1, sha256=h, groups=m.grp.value_counts().to_dict(),
               bins={g: m[m.grp == g].citation_bin.value_counts().to_dict() for g in ['A', 'B']}, parity_n=int(df.parity.sum()),
               fa_type=pd.crosstab(m.grp, m.fa_type).to_dict())
    (CFG_OUT / 'prereg39_freeze.json').write_text(json.dumps(rec, indent=1, default=str)); log('frozen', json.dumps(rec, default=str)[:2000])


def load_sample():
    import pandas as pd
    ref = Path(str(SAMPLE) + '.sha256').read_text().split()[0]
    if sha(SAMPLE) != ref: raise SystemExit(f'SAMPLE CHANGED {SAMPLE}')
    return pd.read_parquet(SAMPLE)


# ------------------------------------------------------------------ units
class Data39:
    def __init__(self):
        import pandas as pd
        M = a16(); self.D = M.Data(); self.tok = self.D.tok
        nt = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'role'])
        nt = nt[nt.author_index == 0].sort_values(['paper_id', 'token_index'])
        self.roles0 = nt.groupby('paper_id').role.apply(list).to_dict()

    def authors(self, pid): return self.D.authors(pid)

    def prompt(self, pid, cond, fmt):
        text, ids = self.D.prompts[cond][pid]
        if fmt == 'F0': return list(ids), text
        assert text.endswith('\nAuthors:')
        t2 = text[:-len('\nAuthors:')] + SUFFIX[fmt]
        return self.tok(t2).input_ids, t2

    def enc(self, s): return self.tok(s, add_special_tokens=False).input_ids


def build_units(X, sk):
    """gen (greedy), samp (sampling) and tf units for shard rows sk."""
    M = a16(); gen, samp, tf = [], [], []
    for r in sk.itertuples():
        pid = r.paper_id; a0 = X.authors(pid)[0]; sur = a0.split()[-1]; giv = ' '.join(a0.split()[:-1])
        parity = bool(r.parity)
        ids, text = X.prompt(pid, 'true', 'F0'); gen.append(dict(paper_id=pid, fmt='F0', title_cond='true', ids=ids, prompt=text))
        if not parity:
            for fmt in ('S1', 'S2'):
                for c in GEN_CONDS:
                    ids, text = X.prompt(pid, c, fmt); gen.append(dict(paper_id=pid, fmt=fmt, title_cond=c, ids=ids, prompt=text))
            for fmt in ('F0', 'S1', 'S2'):
                ids, text = X.prompt(pid, 'true', fmt); samp.append(dict(paper_id=pid, fmt=fmt, title_cond='true', ids=ids, prompt=text))
        u0 = X.D.name_ids(pid, 0)
        for c in TITLE_CONDS:
            pf, _ = X.prompt(pid, c, 'F0')
            tf.append(dict(paper_id=pid, title_cond=c, cond='U0', author_index=0, prefix=list(pf), name=list(u0), rendered=' ' + a0))
            if parity: continue
            if giv:
                tf.append(dict(paper_id=pid, title_cond=c, cond='GS', author_index=0, prefix=list(pf) + X.enc(' ' + sur) + [M.COMMA],
                               name=X.enc(' ' + giv), rendered=f' {sur}, {giv}'))
            p1, _ = X.prompt(pid, c, 'S1'); tf.append(dict(paper_id=pid, title_cond=c, cond='S1TF', author_index=0, prefix=p1, name=X.enc(sur), rendered=sur))
            p2, _ = X.prompt(pid, c, 'S2'); tf.append(dict(paper_id=pid, title_cond=c, cond='S2TF', author_index=0, prefix=p2, name=X.enc(' ' + sur), rendered=' ' + sur))
    return gen, samp, tf


# ------------------------------------------------------------------ generation
def sample_gen(hf, tok, units, max_new, torch, bs=8, seed=0):
    M = a16(); dev = next(hf.parameters()).device; out = [None] * len(units)
    order = sorted(range(len(units)), key=lambda i: len(units[i]['ids']))
    torch.manual_seed(seed)
    for s0 in range(0, len(order), bs):
        b = order[s0:s0 + bs]; T = max(len(units[i]['ids']) for i in b)
        x = torch.full((len(b), T), tok.pad_token_id, dtype=torch.long); m = torch.zeros((len(b), T), dtype=torch.long)
        for j, i in enumerate(b): L = len(units[i]['ids']); x[j, T - L:] = torch.tensor(units[i]['ids']); m[j, T - L:] = 1
        with torch.inference_mode():
            g = hf.generate(input_ids=x.to(dev), attention_mask=m.to(dev), max_new_tokens=max_new, do_sample=True, temperature=TEMP,
                            top_k=0, top_p=1.0, num_return_sequences=NSAMP, eos_token_id=list(M.EOS), pad_token_id=tok.pad_token_id)
        g = g.view(len(b), NSAMP, -1)
        for j, i in enumerate(b):
            seqs = []
            for q in range(NSAMP):
                raw = g[j, q, T:].tolist(); e = next((k for k, t in enumerate(raw) if t in M.EOS), None)
                ids = raw if e is None else raw[:e]; seqs.append((ids, tok.decode(ids)))
            out[i] = seqs
    return out


def score_text(fmt, full, true, ctrl):
    """outcomes of one generated text; F0 uses the addendum 16 list parser, S1/S2 the head rule."""
    M = a16()
    if fmt == 'F0':
        items = M.split_items(M.list_text(full), 'F0')
        st, _ = M.match_surname(true, items); sc, _ = M.match_surname(ctrl, items)
        ht, _ = M.match_items(true, items)
        w0, wc = M.words(true[0]), M.words(ctrl[0])
        def pos1(w): return bool(items) and bool(M.words(items[0])) and bool(w) and w[-1] in (M.words(items[0])[-1], M.words(items[0])[0])
        return dict(y=bool(st[0]), c=bool(sc[0]), y_pos1=pos1(w0), c_pos1=pos1(wc), any_full=any(ht), letter_or_empty=f0_first_letter_or_empty(items),
                    head=items[0] if items else '', items=json.dumps(items))
    h = head_of(full)
    return dict(y=sur_ok(h, true[0]), c=sur_ok(h, ctrl[0]), y_pos1=sur_ok(h, true[0]), c_pos1=sur_ok(h, ctrl[0]), any_full=False,
                letter_or_empty=(is_letter(h) or not M.words(h)), head=h, items='')


# ------------------------------------------------------------------ paths / io
def paths(root, k):
    return {x: root / x / f'shard_{k:03d}.parquet' for x in ('gen', 'samp', 'tf')} | {'meta': root / 'meta' / f'shard_{k:03d}.json'}


def save_parquet(df, f):
    f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_name(f.stem + f'.tmp{os.getpid()}.parquet'); df.to_parquet(tmp, index=False); os.replace(tmp, f)


def save_json(o, f):
    f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_name(f.stem + f'.tmp{os.getpid()}.json'); tmp.write_text(json.dumps(o, indent=1, default=str)); os.replace(tmp, f)


def a16_f0_reference(pids):
    import pandas as pd, glob
    g = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(J / '391_groups/raw/a16_B/gen_v2/shard_*.parquet')))])
    return g[(g.cond == 'F0') & g.paper_id.isin(pids)].set_index('paper_id')


# ------------------------------------------------------------------ shard
def do_shard(k, s, X, hf, model, tok, torch, root, tiny=False):
    import pandas as pd
    M = a16(); t0 = time.monotonic(); P = paths(root, k); sk = s[s.shard == k]
    gen, samp, tf = build_units(X, sk)
    meta = dict(shard=k, n_papers=len(sk), parity_shard=(k == PARITY_SHARD), prereg_sha256=PREREG_SHA, script_sha256=sha(__file__),
                sample_sha256=sha(SAMPLE), tiny=tiny, torch=torch.__version__, job=os.environ.get('SLURM_JOB_ID'),
                gpu=(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'cpu'), warns=[])
    S = sk.set_index('paper_id')
    # ---- teacher forcing
    t1 = time.monotonic(); nb = M.tf_run(model, tf, torch); tfd = M.tf_frame(tf, ['paper_id', 'title_cond', 'cond', 'author_index', 'rendered'])
    roles = []
    for p_, c_, ti in zip(tfd.paper_id, tfd.cond, tfd.token_index):
        rl = X.roles0.get(p_, []) if c_ == 'U0' else []
        roles.append(rl[ti] if ti < len(rl) else '')
    tfd['role'] = roles
    t2 = time.monotonic()
    # ---- greedy generation (per max_new group)
    grows = []
    for fmt in ('F0', 'S1', 'S2'):
        us = [u for u in gen if u['fmt'] == fmt]
        if not us: continue
        g = M.generate(hf, tok, [u['ids'] for u in us], torch, max_new=MAX_NEW[fmt])
        single = [M.generate(hf, tok, [u['ids']], torch, bs=1, max_new=MAX_NEW[fmt])[0] for u in us[:2]]
        meta[f'gen_batch_vs_single_{fmt}'] = f'{sum(a_[0] == b_[0] for a_, b_ in zip(g[:2], single))}/{len(single)}'
        for u, (ids, full, reason) in zip(us, g):
            pid = u['paper_id']; row = S.loc[pid]
            sc = score_text(fmt, full, X.authors(pid), X.authors(row.ctrl_paper_id))
            grows.append(dict(paper_id=pid, grp=row.grp, fmt=fmt, title_cond=u['title_cond'], gen_ids=json.dumps(ids), full_text=full,
                              stop=reason, n_gen=len(ids), **sc))
    gd = pd.DataFrame(grows); t3 = time.monotonic()
    # ---- sampling
    srows = []
    for fmt in ('F0', 'S1', 'S2'):
        us = [u for u in samp if u['fmt'] == fmt]
        if not us: continue
        res = sample_gen(hf, tok, us, MAX_NEW_SAMP[fmt], torch, seed=SSEED + k)
        for u, seqs in zip(us, res):
            pid = u['paper_id']; row = S.loc[pid]; true = X.authors(pid); ctrl = X.authors(row.ctrl_paper_id)
            for q, (ids, full) in enumerate(seqs):
                sc = score_text(fmt, full, true, ctrl)
                srows.append(dict(paper_id=pid, grp=row.grp, fmt=fmt, seq=q, full_text=full, n_gen=len(ids), y=sc['y'], c=sc['c'],
                                  y_pos1=sc['y_pos1'], any_full=sc['any_full'], letter_or_empty=sc['letter_or_empty'], head=sc['head']))
    sd = pd.DataFrame(srows); t4 = time.monotonic()
    # ---- checks (WARN only)
    try:
        meta['parity_U0_vs_stage10'] = M.parity_check(X.D, tfd, 'U0', tiny)
        for c, v in meta['parity_U0_vs_stage10'].items():
            if not str(v.get('status', '')).startswith('OK'): meta['warns'].append(f'U0 parity {c}: {v}')
    except Exception as e: meta['parity_U0_vs_stage10'] = repr(e); meta['warns'].append(f'U0 parity error {e!r}')
    gs = tfd[(tfd.cond == 'GS') & (tfd.token_index == 0)].set_index(['paper_id', 'title_cond']).token_id
    u0 = tfd[(tfd.cond == 'U0') & (tfd.token_index == 0)].set_index(['paper_id', 'title_cond']).token_id
    if len(gs): meta['gs_first_eq_u0_first'] = float((gs == u0.reindex(gs.index)).mean())
    if k == PARITY_SHARD:
        try:
            ref = a16_f0_reference(sk.paper_id.tolist()); x = gd[gd.fmt == 'F0'].set_index('paper_id')
            j = x.join(ref[['gen_ids', 'first_sur', 'any_full']].rename(columns=lambda c: c + '_a16'), how='inner')
            meta['parity_F0_vs_a16'] = dict(n=int(len(j)), exact_ids=float((j.gen_ids == j.gen_ids_a16).mean()),
                                            first_sur_agree=float((j.y == j.first_sur_a16).mean()), any_full_agree=float((j.any_full == j.any_full_a16).mean()),
                                            first_sur_rate_new=float(j.y.mean()), first_sur_rate_a16=float(j.first_sur_a16.mean()))
            ok = min(meta['parity_F0_vs_a16']['first_sur_agree'], meta['parity_F0_vs_a16']['any_full_agree']) >= 0.90
            meta['parity_F0_vs_a16']['status'] = 'OK' if ok else 'WARN'
            if not ok: meta['warns'].append(f"F0 parity vs a16: {meta['parity_F0_vs_a16']}")
        except Exception as e: meta['parity_F0_vs_a16'] = repr(e); meta['warns'].append(f'F0 parity error {e!r}')
    for w in meta['warns']: log('WARN', w)
    meta.update(n_tf_seqs=len(tf), n_tf_tokens=int(len(tfd)), n_tf_batches=nb, n_gen=len(gen), n_samp_prompts=len(samp),
                seconds=dict(teacher_forcing=t2 - t1, greedy=t3 - t2, sampling=t4 - t3, total=time.monotonic() - t0))
    if torch.cuda.is_available(): meta['peak_mem_gib'] = torch.cuda.max_memory_allocated() / 2 ** 30
    if len(gd):
        meta['quick'] = {f'{f}_{c}_{g}': float(x.y.mean()) for (f, c, g), x in gd.groupby(['fmt', 'title_cond', 'grp'])}
        meta['quick_letter_or_empty'] = {f'{f}_{c}': float(x.letter_or_empty.mean()) for (f, c), x in gd.groupby(['fmt', 'title_cond'])}
    save_parquet(tfd, P['tf']); save_parquet(gd, P['gen'])
    if len(sd): save_parquet(sd, P['samp'])
    meta['seconds']['total'] = time.monotonic() - t0; save_json(meta, P['meta'])
    log(f'shard {k:03d} papers={len(sk)} tf_seqs={len(tf)} gen={len(gen)} samp={len(samp)} {json.dumps({a_: round(b_, 1) for a_, b_ in meta["seconds"].items()})}')
    log('  quick', json.dumps(meta.get('quick', {}))[:1500])
    return meta


def work(a, tiny=False):
    import torch
    check_prereg(); s = load_sample(); t_start = time.monotonic()
    shards = sorted(s.shard.unique()) if a.shards == 'all' else sorted(set(int(x) for x in a.shards.split(',')))
    todo = [k for k in shards if not paths(OUT, k)['meta'].exists()]
    for k in shards:
        if k not in todo: log(f'shard {k:03d}: skip (exists)')
    if not todo: return 0
    X = Data39(); hf, model, tok = a16().load_model(tiny=tiny); log(f'model loaded {time.monotonic() - t_start:.0f}s')
    for k in todo:
        t0 = time.monotonic(); do_shard(k, s, X, hf, model, tok, torch, OUT, tiny=tiny); el = time.monotonic() - t0
        if a.max_minutes and (time.monotonic() - t_start) / 60 + 1.3 * el / 60 > a.max_minutes:
            log('time budget reached; remaining shards left for the next job'); break
    return 0


def remaining(a):
    s = load_sample(); ks = sorted(s.shard.unique())
    miss = [int(k) for k in ks if not paths(OUT, k)['meta'].exists()]
    print(f'{len(ks) - len(miss)}/{len(ks)} shards done; REMAINING {len(miss)}', miss)


# ------------------------------------------------------------------ precheck (CPU)
def precheck(a):
    import pandas as pd
    check_prereg(); s = load_sample(); X = Data39(); rep = []
    assert head_of('Smith et al., 2014)') == 'Smith' and head_of(' Smith.\nSecond') == 'Smith.' and head_of('\n\nvan der Berg and Doe, 2010)') == 'van der Berg'
    assert sur_ok('Smith.', 'Kevin L. Smith') and not sur_ok('K', 'Kevin L. Smith') and is_letter('K.') and sur_ok('van der Berg', 'J. van der Berg')
    for k in sorted(s.shard.unique()):
        sk = s[s.shard == k]; gen, samp, tf = build_units(X, sk)
        f0 = [u for u in gen if u['fmt'] == 'F0']
        bad_f0 = sum(X.tok(u['prompt']).input_ids != u['ids'] for u in f0)
        nb1 = nb2 = 0; npap = 0
        for r in sk.itertuples():
            if r.parity: continue
            npap += 1; sur = X.authors(r.paper_id)[0].split()[-1]
            ids1, t1 = X.prompt(r.paper_id, 'true', 'S1'); ids2, t2 = X.prompt(r.paper_id, 'true', 'S2')
            nb1 += X.tok(t1 + sur).input_ids == ids1 + X.enc(sur); nb2 += X.tok(t2 + ' ' + sur).input_ids == ids2 + X.enc(' ' + sur)
        gsu = {(u['paper_id'], u['title_cond']): u['name'][0] for u in tf if u['cond'] == 'GS'}
        u0 = {(u['paper_id'], u['title_cond']): u['name'][0] for u in tf if u['cond'] == 'U0'}
        eq = np.mean([gsu[x] == u0[x] for x in gsu]) if gsu else np.nan
        L = [len(u['prefix']) + len(u['name']) for u in tf]
        rep.append(dict(shard=int(k), papers=len(sk), gen=len(gen), samp=len(samp), tf=len(tf), tf_max_len=max(L), f0_prompt_ids_differ=bad_f0,
                        s1_boundary_ok=nb1 / max(npap, 1), s2_boundary_ok=nb2 / max(npap, 1), gs_first_eq_u0=eq,
                        no_given=sum(1 for r in sk.itertuples() if len(X.authors(r.paper_id)[0].split()) < 2)))
    df = pd.DataFrame(rep); print(df.to_string()); print(df.drop(columns='shard').mean().round(4).to_string())
    m = s[~s.parity]; print('groups', m.grp.value_counts().to_dict()); print(pd.crosstab(m.citation_bin, m.grp)); print(pd.crosstab(m.grp, m.fa_type))
    OUT.mkdir(parents=True, exist_ok=True); df.to_csv(OUT / 'precheck_units.csv', index=False); print('PRECHECK DONE')


# ------------------------------------------------------------------ analysis
def holm(ps, alpha=ALPHA):
    order = np.argsort(ps); m = len(ps); lev = np.zeros(m); rej = np.zeros(m, bool); go = True
    for i, j in enumerate(order):
        lev[j] = alpha / (m - i)
        if go and ps[j] <= lev[j]: rej[j] = True
        else: go = False
    return lev, rej


def ci_at(b, level):
    b = np.asarray(b, float); b = b[np.isfinite(b)]
    if len(b) < 100: return (np.nan, np.nan)
    return tuple(np.percentile(b, [100 * level / 2, 100 * (1 - level / 2)]))


def verdict(est, rej, ci):
    ests = est if isinstance(est, (list, tuple)) else [est]
    if rej and all(e > 0 for e in ests): return 'supported' if all(e >= DELTA for e in ests) else 'positive but below delta (small)'
    if rej and all(e < 0 for e in ests): return 'reversed'
    cis = ci if isinstance(ci[0], (list, tuple)) else [ci]
    if any(np.isfinite(c[0]) and c[0] > -DELTA and c[1] < DELTA for c in cis): return 'no effect (bounded)'
    return 'not supported (inconclusive)'


def analyze(a):
    import pandas as pd, glob
    root = Path(a.root) if a.root else OUT; out = Path(a.out) if a.out else SUM; out.mkdir(parents=True, exist_ok=True)
    check_prereg(); s = load_sample(); main = s[~s.parity]
    ld = lambda kind: pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(root / kind / 'shard_*.parquet'))) if not f.endswith(f'_{PARITY_SHARD:03d}.parquet')], ignore_index=True)
    g = ld('gen'); t = ld('tf'); sm = ld('samp')
    done = sorted(int(Path(f).stem.split('_')[1]) for f in glob.glob(str(root / 'meta/shard_*.json')))
    main = main[main.shard.isin(done)]; pids_all = main.paper_id.to_numpy()
    B = A.Boot(nb=NB, seed=39)
    tight = B.meta.group_tight.reindex(pids_all)
    grp_ok = ((main.grp == 'A').to_numpy() == (tight == 'target').to_numpy()).all() and ((main.grp == 'B').to_numpy() == (tight == 'control').to_numpy()).all()
    lines = [f'# Addendum 39 (LOCKED) — surname-first formats and which name piece unlocks the other', '',
             f'Run {time.strftime("%Y-%m-%dT%H:%M:%S")}; prereg sha256 {PREREG_SHA[:12]}… (verified); sample sha256 {sha(SAMPLE)[:12]}…; shards done {len(done)} '
             f'(parity shard {"in" if PARITY_SHARD in done else "not in"}); papers analysed {len(main)} (A {int((main.grp == "A").sum())}, B {int((main.grp == "B").sum())}); '
             f'group labels = group_tight: {grp_ok}. Intervals: author-team cluster bootstrap {NB} draws (a18b_common.Boot, seed 39).', '']
    # ---- per-paper Part 1
    def wide(df, fmt, cond, col):
        x = df[(df.fmt == fmt) & (df.title_cond == cond)].set_index('paper_id')[col].astype(float)
        return x.reindex(pids_all).to_numpy()
    yF0, cF0 = wide(g, 'F0', 'true', 'y'), wide(g, 'F0', 'true', 'c')
    yF0p, cF0p = wide(g, 'F0', 'true', 'y_pos1'), wide(g, 'F0', 'true', 'c_pos1')
    isA = (main.grp == 'A').to_numpy(); pA = pids_all[isA]
    res = {}; tests = []
    for S in ('S1', 'S2'):
        yS, cS = wide(g, S, 'true', 'y'), wide(g, S, 'true', 'c')
        d = (yS - cS) - (yF0 - cF0); res[S] = d
        e, b = B.mean(pA, d[isA]); tests.append((f'P1-{S}', 'Delta_fmt (target)', e, b))
        e2, b2, nbins = B.tc(pids_all, d); tests.append((f'P2-{S}', f'DiD target-control ({nbins} bins)', e2, b2))
    # ---- per-paper Part 2
    r1 = t.assign(r1=(t['rank'] == 1).astype(float))
    def tfv(cond, tc, sel, col='r1'):
        x = r1[(r1.cond == cond) & (r1.title_cond == tc)]
        x = x[sel(x)].drop_duplicates('paper_id').set_index('paper_id')[col]
        return x.reindex(pids_all).to_numpy(dtype=float)
    first = lambda x: x.token_index == 0
    sfirst = lambda x: x.role == 'surname_first'
    elig = np.isfinite(tfv('GS', 'true', first))
    u0_ok = tfv('GS', 'true', first, 'token_id') == tfv('U0', 'true', first, 'token_id')
    elig &= u0_ok
    def p3_parts(cmp_cond):
        dt = tfv('GS', 'true', first) - tfv('U0', 'true', first)
        if cmp_cond == 'false_mean':
            dc = np.nanmean([tfv('GS', f'false_{k}', first) - tfv('U0', f'false_{k}', first) for k in range(5)], axis=0)
        else: dc = tfv('GS', cmp_cond, first) - tfv('U0', cmp_cond, first)
        return np.where(elig, dt, np.nan), np.where(elig, dt - dc, np.nan)
    da, db = p3_parts('delete')
    ea, ba = B.mean(pA, da[isA]); eb, bb = B.mean(pA, db[isA])
    tests.append(('P3', 'a: r1(GS->I,true) - r1(U0 tok0,true) | b: a - same with deleted title (target)', (ea, eb), (ba, bb)))
    # ---- Holm
    ps = []
    for name, q, e, b in tests:
        ps.append(max(A.Boot.p(b[0]), A.Boot.p(b[1])) if name == 'P3' else A.Boot.p(b))
    lev, rej = holm(np.array(ps)); rows = []
    lines += ['## 1. Confirmatory tests (Holm over 5, alpha 0.05, delta 0.05)', '',
              '| test | quantity | estimate | 95% CI | Holm level | Holm-adj. CI | p | rejected | verdict |', '|---|---|---|---|---|---|---|---|---|']
    verd = {}
    for (name, q, e, b), p, lv, rj in zip(tests, ps, lev, rej):
        if name == 'P3':
            cis = [A.Boot.ci(b[0]), A.Boot.ci(b[1])]; hcis = [ci_at(b[0], lv), ci_at(b[1], lv)]; v = verdict(list(e), rj, hcis)
            est_s = f'a {e[0]:+.3f} / b {e[1]:+.3f}'; ci_s = ' / '.join(f'[{c[0]:+.3f}, {c[1]:+.3f}]' for c in cis); h_s = ' / '.join(f'[{c[0]:+.3f}, {c[1]:+.3f}]' for c in hcis)
        else:
            c = A.Boot.ci(b); hc = ci_at(b, lv); v = verdict(e, rj, hc)
            est_s = f'{e:+.3f}'; ci_s = f'[{c[0]:+.3f}, {c[1]:+.3f}]'; h_s = f'[{hc[0]:+.3f}, {hc[1]:+.3f}]'
        verd[name] = v
        lines.append(f'| {name} | {q} | {est_s} | {ci_s} | {lv:.4f} | {h_s} | {p:.4f} | {bool(rj)} | {v} |')
        rows.append(dict(test=name, quantity=q, estimate=json.dumps(e if not isinstance(e, tuple) else list(e)), ci=ci_s, holm_level=lv, holm_ci=h_s, p=p, rejected=bool(rj), verdict=v))
    pd.DataFrame(rows).to_csv(out / 'confirmatory.csv', index=False)
    # ---- fabrication guard
    lines += ['', '## 2. Fabrication guard (target, greedy true title)', '']
    lfF0 = wide(g, 'F0', 'true', 'letter_or_empty'); guard = {}
    for S in ('S1', 'S2'):
        lf = wide(g, S, 'true', 'letter_or_empty'); dlf = float(np.nanmean(lf[isA]) - np.nanmean(lfF0[isA])); dfmt = float(np.nanmean(res[S][isA]))
        guard[S] = 'not interpretable' if (dlf > 0 and dlf > dfmt) else 'interpretable'
        lines.append(f'- {S}: letter/empty head share {np.nanmean(lf[isA]):.3f} vs F0 first item {np.nanmean(lfF0[isA]):.3f} (change {dlf:+.3f}); Delta_fmt {dfmt:+.3f} -> {guard[S]}')
    # ---- readings
    lines += ['', '## 3. Readings (rules fixed in the addendum)', '']
    ok = lambda n: verd[n] == 'supported'
    both = [S for S in ('S1', 'S2') if ok(f'P1-{S}') and ok(f'P2-{S}') and guard[S] == 'interpretable']
    gen_only = [S for S in ('S1', 'S2') if ok(f'P1-{S}') and not ok(f'P2-{S}') and guard[S] == 'interpretable']
    if both: lines.append(f'- Part 1: P1 and P2 supported for {both} -> "a surname-first format unlocks recognised papers specifically (knowledge keyed on the surname)".')
    elif gen_only: lines.append(f'- Part 1: P1 supported but P2 not for {gen_only} -> "the format helps generally, not knowledge-specifically".')
    else: lines.append('- Part 1: P1 not supported for either wording -> "a surname-first format does not unlock the author for recognised papers" (with the a16 F3 null: replicated with two new wordings).')
    if ok('P3'): lines.append('- Part 2: P3 supported -> "given the surname, the title makes the given name/initial predictable: the surname carries the paper-specific key and the initial is derived from it".')
    else: lines.append(f'- Part 2: P3 {verd["P3"]} -> "no evidence that the surname unlocks the initial" (rule: only "supported" counts).')
    # ---- rates table
    lines += ['', '## 4. Part 1 rates (greedy): true, chance, true - chance [95% CI], by group', '', '| fmt | title | group | n | true | chance | true - chance | letter/empty |', '|---|---|---|---|---|---|---|---|']
    rt = []
    for (fmt, tc) in [('F0', 'true')] + [(S, c) for S in ('S1', 'S2') for c in GEN_CONDS]:
        for G_, sel in (('A', isA), ('B', ~isA)):
            y, c = wide(g, fmt, tc, 'y'), wide(g, fmt, tc, 'c'); lf = wide(g, fmt, tc, 'letter_or_empty')
            e, b = B.mean(pids_all[sel], (y - c)[sel]); ci = A.Boot.ci(b)
            lines.append(f'| {fmt} | {tc} | {G_} | {int(np.isfinite(y[sel]).sum())} | {np.nanmean(y[sel]):.3f} | {np.nanmean(c[sel]):.3f} | {e:+.3f} [{ci[0]:+.3f}, {ci[1]:+.3f}] | {np.nanmean(lf[sel]):.3f} |')
            rt.append(dict(fmt=fmt, title=tc, group=G_, true=np.nanmean(y[sel]), chance=np.nanmean(c[sel]), corrected=e, lo=ci[0], hi=ci[1], letter_or_empty=np.nanmean(lf[sel])))
    pd.DataFrame(rt).to_csv(out / 'rates.csv', index=False)
    # ---- secondary
    lines += ['', '## 5. Secondary (descriptive, no adjustment)', '']
    sec = []
    def add(name, e, b):
        c = A.Boot.ci(b); sec.append(dict(quantity=name, estimate=e, lo=c[0], hi=c[1])); lines.append(f'- {name}: {e:+.3f} [{c[0]:+.3f}, {c[1]:+.3f}]')
    for S in ('S1', 'S2'):
        d = (wide(g, S, 'true', 'y') - wide(g, S, 'true', 'c')) - (yF0p - cF0p)
        add(f'{S} Delta_fmt vs F0 first position (target)', *B.mean(pA, d[isA])); add(f'{S} DiD vs F0 first position', *B.tc(pids_all, d)[:2])
        for c in ('delete', 'false_0'):
            d = wide(g, S, 'true', 'y') - wide(g, S, c, 'y')
            add(f'{S} title specificity true - {c} (target)', *B.mean(pA, d[isA])); add(f'{S} title specificity true - {c}, T-C', *B.tc(pids_all, d)[:2])
    # sampling
    if len(sm):
        agg = sm.groupby(['paper_id', 'fmt']).agg(pass_y=('y', 'max'), pass_c=('c', 'max'), mean_y=('y', 'mean'), mean_c=('c', 'mean'),
                                                  full_any=('any_full', 'max')).reset_index()
        def sv(fmt, col):
            return agg[agg.fmt == fmt].set_index('paper_id')[col].astype(float).reindex(pids_all).to_numpy()
        for fmt in ('F0', 'S1', 'S2'):
            for G_, sel in (('A', isA), ('B', ~isA)):
                v = sv(fmt, 'pass_y') - sv(fmt, 'pass_c'); add(f'sampling T0.7 pass@10 chance-corrected {fmt} group {G_} (raw {np.nanmean(sv(fmt, "pass_y")[sel]):.3f})', *B.mean(pids_all[sel], v[sel]))
                add(f'sampling T0.7 mean per-sample rate {fmt} group {G_}', *B.mean(pids_all[sel], sv(fmt, 'mean_y')[sel]))
        add('sampling F0 full name anywhere pass@10 (target)', *B.mean(pA, sv('F0', 'full_any')[isA]))
        for S in ('S1', 'S2'):
            d = (sv(S, 'pass_y') - sv(S, 'pass_c')) - (sv('F0', 'pass_y') - sv('F0', 'pass_c'))
            add(f'sampling pass@10 {S} - F0 (target)', *B.mean(pA, d[isA])); add(f'sampling pass@10 {S} - F0, T-C', *B.tc(pids_all, d)[:2])
    # Part 2 descriptives
    for tc in TITLE_CONDS[:2] + ['delete']:
        for G_, sel in (('A', isA), ('B', ~isA)):
            for nm, cond, f in (('U0 first token', 'U0', first), ('GS->I first given token', 'GS', first), ('GI->S surname first token', 'U0', sfirst),
                                ('S1-TF surname tok0', 'S1TF', first), ('S2-TF surname tok0', 'S2TF', first)):
                v = tfv(cond, tc, f)
                if cond in ('GS',) or nm.startswith('U0'): v = np.where(elig, v, np.nan)
                add(f'r1 {nm} | {tc} | group {G_}', *B.mean(pids_all[sel], v[sel]))
    for cmpc in ('false_0', 'false_mean'):
        a_, b_ = p3_parts(cmpc); add(f'P3b with {cmpc} instead of deleted (target)', *B.mean(pA, b_[isA]))
    add('P3a target - control (within bins)', *B.tc(pids_all, da)[:2]); add('P3b target - control (within bins)', *B.tc(pids_all, db)[:2])
    add('P3a in control group', *B.mean(pids_all[~isA], da[~isA]))
    lp = lambda cond, tc, f: tfv(cond, tc, f, 'logprob')
    d_lp = np.where(elig, lp('GS', 'true', first) - lp('U0', 'true', first), np.nan)
    d_lp_del = np.where(elig, lp('GS', 'delete', first) - lp('U0', 'delete', first), np.nan)
    add('logprob P3a analogue (nats, target)', *B.mean(pA, d_lp[isA])); add('logprob P3b analogue (nats, target)', *B.mean(pA, (d_lp - d_lp_del)[isA]))
    gis = tfv('U0', 'true', sfirst); s1t = tfv('S1TF', 'true', first); s2t = tfv('S2TF', 'true', first)
    add('r1 GI->S minus S1-TF surname tok0, true (target)', *B.mean(pA, (gis - s1t)[isA])); add('r1 GI->S minus S2-TF surname tok0, true (target)', *B.mean(pA, (gis - s2t)[isA]))
    # split by first-token type
    ft = main.fa_type.to_numpy()
    for typ in ('initial_first', 'given_first'):
        sel = isA & (ft == typ)
        if sel.sum() >= 30:
            for S in ('S1', 'S2'): add(f'split {typ}: Delta_fmt {S} (target, n={int(sel.sum())})', *B.mean(pids_all[sel], res[S][sel]))
            add(f'split {typ}: P3a (target)', *B.mean(pids_all[sel], da[sel])); add(f'split {typ}: P3b (target)', *B.mean(pids_all[sel], db[sel]))
    pd.DataFrame(sec).to_csv(out / 'secondary.csv', index=False)
    # ---- checks
    lines += ['', '## 6. Checks (WARN only)', '', f'- P3 eligible target papers: {int((elig & isA).sum())} of {int(isA.sum())}; GS first token = U0 first token share {np.nanmean(u0_ok[np.isfinite(tfv("GS", "true", first))]):.4f}']
    for f in sorted(glob.glob(str(root / 'meta/shard_*.json'))):
        m = json.loads(Path(f).read_text())
        par = m.get('parity_U0_vs_stage10', {}); pv = {c: (round(v.get('within_tol', np.nan), 3), v.get('status')) for c, v in par.items()} if isinstance(par, dict) else par
        lines.append(f"- shard {m['shard']}: {m['seconds']['total']:.0f}s; warns {len(m['warns'])}; U0 parity {json.dumps(pv)[:300]}; batch-vs-single "
                     f"{[m.get(f'gen_batch_vs_single_{x}') for x in ('F0', 'S1', 'S2')]}" + (f"; F0 vs a16 {json.dumps(m.get('parity_F0_vs_a16'))}" if m['shard'] == PARITY_SHARD else ''))
    (out / 'report.md').write_text('\n'.join(lines) + '\n'); json.dump(dict(verdicts=verd, guard=guard, done=done), open(out / 'verdicts.json', 'w'), indent=1)
    print('\n'.join(lines)); log('wrote', out / 'report.md')


# ------------------------------------------------------------------ tiny whole-pipeline test (CPU)
def tiny(a):
    import pandas as pd
    global SAMPLE, OUT, SUM
    root = Path(a.root); (root / 'config').mkdir(parents=True, exist_ok=True)
    s = load_sample()
    sk = pd.concat([s[(s.grp == g) & ~s.parity].head(2) for g in ['A', 'B']] + [s[s.parity].head(2)]).copy()
    sk.loc[~sk.parity, 'shard'] = [0, 0, 1, 1]
    SAMPLE = root / 'config/prereg39_sample.parquet'; sk.to_parquet(SAMPLE, index=False); Path(str(SAMPLE) + '.sha256').write_text(f'{sha(SAMPLE)}  x\n')
    OUT = root / 'raw'; SUM = root / 'summary'
    ns = argparse.Namespace(shards='0,1,99', max_minutes=None)
    work(ns, tiny=True); checks = {}
    for k in (0, 1, 99):
        P = paths(OUT, k); m = json.loads(P['meta'].read_text()); tfd = pd.read_parquet(P['tf']); gd = pd.read_parquet(P['gen'])
        checks[f'shard {k} written'] = P['tf'].exists() and P['gen'].exists()
        checks[f'shard {k} ranks >= 1'] = bool((tfd['rank'] >= 1).all())
        checks[f'shard {k} 7 title conds'] = set(tfd.title_cond) == set(TITLE_CONDS)
        checks[f'shard {k} U0 parity ran'] = isinstance(m['parity_U0_vs_stage10'], dict) and len(m['parity_U0_vs_stage10']) == 7
        if k == PARITY_SHARD:
            checks['parity shard F0 only'] = set(gd.fmt) == {'F0'} and set(tfd.cond) == {'U0'} and not P['samp'].exists()
            checks['parity shard compared with a16'] = isinstance(m.get('parity_F0_vs_a16'), dict) and m['parity_F0_vs_a16']['n'] == 2
        else:
            checks[f'shard {k} gen formats'] = len(gd) == 2 * (1 + 6) and set(gd.fmt) == {'F0', 'S1', 'S2'}
            sd = pd.read_parquet(P['samp']); checks[f'shard {k} samples'] = len(sd) == 2 * 3 * NSAMP
            checks[f'shard {k} tf conds'] = set(tfd.cond) == {'U0', 'GS', 'S1TF', 'S2TF'}
            checks[f'shard {k} surname_first role present'] = bool((tfd[tfd.cond == 'U0'].role == 'surname_first').any())
    t0 = time.monotonic(); work(ns, tiny=True); checks['skip-if-exists'] = time.monotonic() - t0 < 60
    try:
        analyze(argparse.Namespace(root=str(OUT), out=str(SUM))); checks['analysis ran'] = (SUM / 'report.md').exists()
    except Exception as e:
        import traceback; traceback.print_exc(); checks['analysis ran'] = False
    ok = all(checks.values())
    for k, v in checks.items(): print('TINY CHECK', 'PASS' if v else 'FAIL', k, flush=True)
    print('TINY', 'ALL PASS' if ok else 'SOME FAIL'); return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['freeze', 'precheck', 'tiny', 'work', 'remaining', 'analyze'])
    ap.add_argument('--root'); ap.add_argument('--out'); ap.add_argument('--shards', default='0'); ap.add_argument('--max-minutes', type=float, default=None)
    a = ap.parse_args()
    if a.cmd == 'freeze': freeze(a)
    elif a.cmd == 'precheck': precheck(a)
    elif a.cmd == 'tiny': sys.exit(tiny(a))
    elif a.cmd == 'work': sys.exit(work(a))
    elif a.cmd == 'analyze': analyze(a)
    else: remaining(a)


if __name__ == '__main__':
    main()
