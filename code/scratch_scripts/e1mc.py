"""E1 - inside the multiple-choice prompt (prereg addendum NN, see ADDENDUM below) - gap 2: "recognised" is defined by the
multiple-choice (MC) card only; when the model answers the MC question, from which layer does the answer position already
separate the true author list from the three distractor lists? New file 2026-12-01.

The original MC label code (elm.stages.filter.measure, run 2026-10-15_qwen3-32b_v3-measure-a100) and its run.json are NOT on
the cluster. The prompt is rebuilt from the recorded template (label package step1_README.md, sample prompt reproduced byte
for byte), options and orders from mc_team.jsonl; parity against the stored letter probabilities (mc_results.jsonl) is a
WARN-only check.

Commands
  build                  (CPU) sample (prereg16 sample B: 600 target A + 600 control B, R0), prompts of the variants
                         mc / mcT (enable_thinking True, diagnostic) / nt / ntT (no-title, 200-paper subset), positions,
                         team folds; checks (README sample byte for byte, letter ids, positions) -> raw/e1mc/config/
  run    [--shards S]    (GPU) letter readouts (logit lens L0-L63, public J-lens L0-L62) at the answer position and the
                         final "Answer:" colon; option-end residuals at the probe layers -> raw/e1mc/{read,res}/
  trial  [--shards 0]    (GPU) run on shard 0 + timing + parity (WARN) + enable_thinking diagnostic (10 papers) -> trial.json
  gate   --round R       (CPU) written rule: missing shards -> resubmit (<= 4 rounds, then stop); complete -> probe -> analyze
  launch                 submit 2 GPU jobs over the missing shards + gate
  probe                  (CPU) ridge option probes (team folds) per probe layer -> raw/e1mc/probe/
  analyze                (CPU) decision rules -> summary_e1mc/
  tiny   --root DIR      (CPU) whole pipeline on a random 64-layer model
Checks are WARN only; only code crashes stop (exit != 0).
"""
import argparse, hashlib, json, os, re, subprocess, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A

HERE = Path(__file__).resolve().parent
ADDENDUM = Path(os.environ.get('E1MC_ADDENDUM', A.R391 / 'config/prereg_addendum38.md'))
ROOT = Path(os.environ.get('E1MC_ROOT', A.R13 / 'raw/e1mc')); SUM = Path(os.environ.get('E1MC_SUM', A.R13 / 'summary_e1mc'))
LOGS = A.R13 / 'logs/e1mc'
LAB = A.J / 'labels_20261015/zhiqi_qwen3-32b_labels_2026-10-15'
SAMPLE_B = A.R391 / 'config/prereg16_sample_B.parquet'
NSH = 24; PPS = 50; NT_N = 100; NT_SEED = 1201; SHUF_SEED = 37
NL = 64; FINAL = 63
PROBE_LAYERS = list(range(0, 61, 4)) + [62, 63]           # 18 layers
P2_LAYERS = [40, 48, 56]; DELTA = 0.02; MIDDLE_MAX = 48; LATE_MIN = 56
LETTERS = 'ABCD'
READOUTS = ['jlens', 'logit']; POSN = ['ans', 'colon']
ALPHAS = [1e1, 1e2, 1e3, 1e4, 1e5]
MAX_SHOW = 8                                               # > 8 names -> first 8 + ", et al." (README sample)
TRIAL_THINK_PAPERS = 10
_S = {}


def log(*x): A.log('e1mc', *x)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_addendum():
    f = Path(str(ADDENDUM) + '.sha256')
    if not ADDENDUM.exists() or not f.exists(): raise SystemExit(f'ADDENDUM {ADDENDUM.name} NOT LOCKED (no .sha256): real-model runs are not allowed')
    h = sha(ADDENDUM)
    if f.read_text().split()[0] != h: raise SystemExit(f'ADDENDUM CHANGED: {h}')
    return h


# ------------------------------------------------------------------ prompt template (rebuilt from step1_README.md)
def readme_block():
    t = (LAB / 'step1_README.md').read_text()
    m = re.search(r'### Kind `team`, order 0 -- one user message\n\n```text\n(.*?)\n```', t, re.S)
    return m.group(1)


def template():
    """(prefix, question_fmt); prefix = everything up to and incl. 'Now, answer the following question:\\n'."""
    if 'tpl' not in _S:
        b = readme_block(); cut = b.index('Now, answer the following question:\n') + len('Now, answer the following question:\n')
        _S['tpl'] = b[:cut]
    return _S['tpl']


def fmt_option(names):
    return ', '.join(names[:MAX_SHOW]) + (', et al.' if len(names) > MAX_SHOW else '')


def mc_text(title, year, options, order, with_title=True):
    q = (f"Question: Which of the following is the author list of the paper titled '{title}' which was published in {year}?"
         if with_title else 'Question: Which of the following is the author list of the paper?')
    lines = [f'{LETTERS[i]}: {fmt_option(options[order[i]])}' for i in range(4)]
    return template() + q + '\n' + '\n'.join(lines) + '\nAnswer:'


def encode(tok, text, think):
    full = tok.apply_chat_template([{'role': 'user', 'content': text}], tokenize=False, add_generation_prompt=True, enable_thinking=think)
    enc = tok(full, add_special_tokens=False, return_offsets_mapping=True)
    ids, off = enc['input_ids'], enc['offset_mapping']
    c0 = full.index(text)
    def tok_at(ch):
        for i, (a, b) in enumerate(off):
            if a <= ch < b: return i
        raise RuntimeError(f'no token covers char {ch}')
    # option lines: the 4 lines that follow the last 'Question:' line
    qs = text.rindex('\nQuestion: ') + 1; body = text[qs:]
    starts, ends = [], []
    pos = qs
    for ln in body.split('\n'):
        if re.match(r'^[ABCD]: ', ln): starts.append(pos); ends.append(pos + len(ln) - 1)
        pos += len(ln) + 1
    assert len(ends) == 4, ends
    opt_end = [tok_at(c0 + e) for e in ends]
    colon = tok_at(c0 + len(text) - 1)
    return dict(ids=list(ids), full=full, ans_pos=len(ids) - 1, colon_pos=colon, opt_end=opt_end,
                opt_end_text=[full[off[i][0]:off[i][1]] for i in opt_end], colon_text=full[off[colon][0]:off[colon][1]])


# ------------------------------------------------------------------ sample / build
def letter_ids(tok):
    nos = [tok.encode(L, add_special_tokens=False) for L in LETTERS]; sp = [tok.encode(' ' + L, add_special_tokens=False) for L in LETTERS]
    assert all(len(x) == 1 for x in nos + sp), (nos, sp)
    return [x[0] for x in nos] + [x[0] for x in sp]


def build(a=None, tok=None, limit=None):
    import pandas as pd
    cfg = ROOT / 'config'; cfg.mkdir(parents=True, exist_ok=True)
    s = pd.read_parquet(SAMPLE_B); s['file_row'] = np.arange(len(s))
    s = s[s.grp.isin(['A', 'B'])].sort_values(['shard', 'file_row'], kind='stable').reset_index(drop=True)
    s['group'] = np.where(s.grp == 'A', 'target', 'control'); s['src_shard'] = s['shard']; s['shard'] = np.arange(len(s)) // PPS
    rng = np.random.default_rng(NT_SEED); s['nt'] = False
    for g in ('A', 'B'):
        idx = np.flatnonzero(s.grp.to_numpy() == g); s.loc[np.sort(rng.choice(idx, NT_N, replace=False)), 'nt'] = True
    if limit is not None:                                   # tiny: first `limit` papers per shard
        s = pd.concat([x.head(limit) for _, x in s.groupby('shard', sort=True)]).reset_index(drop=True)
    P = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'title', 'year', 'group_tight', 'recall_level', 'citation_bin']).set_index('paper_id')
    lab = P.reindex(s.paper_id)
    chk = {'sample groups = cohort group_tight': bool((lab.group_tight.to_numpy() == s.group.to_numpy()).all()),
           'sample all R0': bool((lab.recall_level == 'R0').all())}
    mc = {}
    for l in open(LAB / 'mc_team.jsonl'):
        r = json.loads(l)
        if r['kind'] == 'team': mc[r['paper_id']] = r
    if tok is None: tok = A.s11().s10.tokenizer()
    # README sample byte for byte
    ex = mc['e7f41e22fa4b626ed9a0a3f4a97cb7874aa2993e']; Pe = P.loc[ex['paper_id']]
    rebuilt = mc_text(Pe.title, int(Pe.year), ex['options'], ex['orders'][0])
    chk['README sample prompt reproduced byte for byte'] = rebuilt == readme_block()
    lid = letter_ids(tok); chk['letter ids A-D / " A"-" D"'] = lid
    rows = []
    for p in s.itertuples():
        r = mc[p.paper_id]; t, y = P.loc[p.paper_id, 'title'], int(P.loc[p.paper_id, 'year'])
        for var, think, wt in (('mc', False, True), ('mcT', True, True), ('nt', False, False), ('ntT', True, False)):
            if var.startswith('nt') and not p.nt: continue
            for oi, order in enumerate(r['orders']):
                txt = mc_text(t, y, r['options'], order, with_title=wt); e = encode(tok, txt, think)
                rows.append(dict(paper_id=p.paper_id, shard=p.shard, group=p.group, variant=var, order_index=oi, order=json.dumps(order),
                                 correct_label=LETTERS[order.index(r['correct_index'])], n_tok=len(e['ids']), ids=json.dumps(e['ids']),
                                 ans_pos=e['ans_pos'], colon_pos=e['colon_pos'], opt_end=json.dumps(e['opt_end']),
                                 opt_end_text=json.dumps(e['opt_end_text']), colon_text=e['colon_text'],
                                 true_truncated=len(r['options'][r['correct_index']]) > MAX_SHOW))
    pr = pd.DataFrame(rows)
    m = pr[pr.variant == 'mc']
    chk['colon token text contains ":"'] = bool(pr.colon_text.str.contains(':').all())
    chk['option-end tokens are inside their line (no "\\n" at token start)'] = bool(pr.opt_end_text.map(lambda x: all(not t.startswith('\n') for t in json.loads(x))).all())
    chk['4 orders same length per paper (mc)'] = float((m.groupby('paper_id').n_tok.nunique() == 1).mean())
    chk['mc prompts'] = int(len(m)); chk['nt prompts'] = int((pr.variant == 'nt').sum())
    chk['mc n_tok min/median/max'] = [int(m.n_tok.min()), float(m.n_tok.median()), int(m.n_tok.max())]
    chk['nothink prompts end with "</think>\\n\\n"'] = bool(pr[~pr.variant.str.endswith('T')].ids.map(lambda x: tok.decode(json.loads(x)[-4:]).endswith('</think>\n\n')).all())
    s.to_parquet(cfg / 'sample.parquet', index=False); pr.to_parquet(cfg / 'prompts.parquet', index=False)
    # team folds (stage13_cpu.group_folds, k = 5, seed 13; archived-author-team groups)
    c13 = A.load_mod(A.H / '13_stage13/stage13_cpu.py', 'c13_e1mc')
    fold, team = c13.group_folds(s.paper_id.to_numpy(), k=5)
    fd = dict(zip(s.paper_id, map(int, fold))); (cfg / 'folds.json').write_text(json.dumps(fd))
    chk['fold sizes'] = np.bincount(np.asarray(fold)).tolist()
    info = dict(created=time.strftime('%F %T'), n=len(s), n_target=int((s.group == 'target').sum()), n_control=int((s.group == 'control').sum()),
                n_nt=int(s.nt.sum()), sha256_sample=sha(cfg / 'sample.parquet'), sha256_prompts=sha(cfg / 'prompts.parquet'),
                sha256_folds=sha(cfg / 'folds.json'), sample_B_sha256=sha(SAMPLE_B), mc_team_sha256=sha(LAB / 'mc_team.jsonl'),
                mc_results_sha256=sha(LAB / 'mc_results.jsonl'), readme_sha256=sha(LAB / 'step1_README.md'), checks=chk)
    (cfg / 'build.json').write_text(json.dumps(info, indent=1, default=str))
    if not (cfg / 'variant.json').exists(): (cfg / 'variant.json').write_text(json.dumps(dict(mc='mc', nt='nt', reason='pre-registered default (enable_thinking False)')))
    for k, v in chk.items(): print('E1MC BUILD', k, v, flush=True)
    return info


def cfgload():
    import pandas as pd
    if 'cfg' not in _S:
        c = ROOT / 'config'; _S['cfg'] = dict(sample=pd.read_parquet(c / 'sample.parquet'), prompts=pd.read_parquet(c / 'prompts.parquet'),
                                             variant=json.loads((c / 'variant.json').read_text()), folds=json.loads((c / 'folds.json').read_text()))
    return _S['cfg']


def stored_mc(pids):
    pids = set(pids); out = {}
    for l in open(LAB / 'mc_results.jsonl'):
        r = json.loads(l)
        if r['kind'] == 'team' and r['paper_id'] in pids: out[(r['paper_id'], r['order_index'])] = r
    return out


# ------------------------------------------------------------------ GPU context
class TinyLens:
    def __init__(self, d):
        import torch; g = torch.Generator().manual_seed(1)
        self.jacobians = {l: torch.eye(d) + 0.1 * torch.randn(d, d, generator=g) for l in range(FINAL)}
    def transport(self, h, l): return h @ self.jacobians[l].to(h.device, h.dtype).T


class Ctx:
    def __init__(self, tiny=False):
        import torch; self.torch = torch; s10 = A.s11().s10; self.s10 = s10; self.tiny = tiny
        if tiny: self.model, self.tok = A.tiny_model()
        else: self.model, self.tok = s10.load_model()
        if tiny: self.lens = TinyLens(self.model.d_model)
        else:
            m, lenses = s10.verify(A.R10)
            self.lens = s10.open_lenses(lenses, [('jlens_public', l) for l in range(FINAL)], self.model)['public']
        self.lid = letter_ids(self.tok); self.lid_t = torch.tensor(self.lid)
        self.env = dict(torch=torch.__version__, tiny=tiny, gpu=[torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())] if torch.cuda.is_available() else [],
                        frozen_sha256={k: sha(v) for k, v in A.FROZEN.items()}, addendum=ADDENDUM.name)


def forward_rows(C, rows, want_res):
    """rows: list of prompt dicts with equal n_tok (one batch). Returns lp/rank [B, 2 readouts, 64 layers, 2 pos, 8], p8 final,
    residuals [18, B, 4, d] fp16 (if want_res)."""
    torch = C.torch; model = C.model; B = len(rows)
    ids = [json.loads(r['ids']) for r in rows]; assert len({len(x) for x in ids}) == 1
    x = torch.tensor(ids, device=model.input_device)
    from jlens.hooks import ActivationRecorder
    lp = np.full((B, 2, NL, 2, 8), np.nan, np.float32); rk = np.full((B, 2, NL, 2, 8), -1, np.int64)
    pos = torch.tensor([[int(r['ans_pos']), int(r['colon_pos'])] for r in rows])
    res = None
    with torch.inference_mode(), ActivationRecorder(model.layers, at=list(range(NL))) as rec:
        model.forward(x)
        acts = {l: rec.activations[l] for l in range(NL)}
        bi = torch.arange(B)[:, None].expand(B, 2)
        for l in range(NL):
            h = acts[l][bi.to(acts[l].device), pos.to(acts[l].device)].reshape(B * 2, -1).float()
            for ri, rd in enumerate(READOUTS):
                if rd == 'jlens' and l == FINAL: continue
                hh = (h @ C.lens.jacobians[l].to(h.device, torch.float32).T) if rd == 'jlens' else h     # transport in fp32 (as a18b item 1)
                lg = model.unembed(hh).float()
                g = C.lid_t.to(lg.device)
                lsm = torch.log_softmax(lg, -1)[:, g]
                gv = lg[:, g]
                r_ = (lg[:, None, :] > gv[:, :, None]).sum(-1) + 1
                lp[:, ri, l] = lsm.reshape(B, 2, 8).cpu().numpy(); rk[:, ri, l] = r_.reshape(B, 2, 8).cpu().numpy()
        lp[:, 0, FINAL] = lp[:, 1, FINAL]; rk[:, 0, FINAL] = rk[:, 1, FINAL]          # J-lens L63 := final output
        if want_res:
            oe = torch.tensor([json.loads(r['opt_end']) for r in rows])
            bi4 = torch.arange(B)[:, None].expand(B, 4)
            res = np.stack([acts[l][bi4.to(acts[l].device), oe.to(acts[l].device)].to(torch.float16).cpu().numpy() for l in PROBE_LAYERS])
    return lp, rk, res


def compute_shard(C, u):
    cf = cfgload(); k = u[1]; pr = cf['prompts']; var = cf['variant']
    sm = cf['sample']; pids = sm[sm.shard == k].paper_id.tolist(); st = stored_mc(pids)
    out = dict(lp=[], rank=[], pid=[], variant=[], order_index=[], correct=[], n_tok=[], st_probs=[], batched=[])
    RES = []; warn = []
    for pid in pids:
        for v in (var['mc'], var['nt']):
            rows = pr[(pr.paper_id == pid) & (pr.variant == v)].sort_values('order_index').to_dict('records')
            if not rows: continue
            groups = [rows] if len({r['n_tok'] for r in rows}) == 1 else [[r] for r in rows]
            for g in groups:
                lp, rk, res = forward_rows(C, g, want_res=v.startswith('mc'))
                for i, r in enumerate(g):
                    out['lp'].append(lp[i]); out['rank'].append(rk[i]); out['pid'].append(pid); out['variant'].append(v[:2])
                    out['order_index'].append(r['order_index']); out['correct'].append(LETTERS.index(r['correct_label'])); out['n_tok'].append(r['n_tok'])
                    out['batched'].append(len(g) > 1)
                    s_ = st.get((pid, r['order_index'])); out['st_probs'].append([s_['probs'][L] for L in LETTERS] if (s_ and v.startswith('mc')) else [np.nan] * 4)
                if res is not None: RES.append(res)
    d = {kk: np.array(vv) for kk, vv in out.items()}
    # checks (WARN only)
    p8 = np.exp(d['lp'][:, 1, FINAL, 0]); p4 = p8[:, :4] + p8[:, 4:]; mass = p4.sum(1)
    mcm = d['variant'] == 'mc'
    pt = p4[np.arange(len(p4)), d['correct']]; spt = d['st_probs'][np.arange(len(p4)), d['correct']]
    agree = (np.argmax(p4, 1) == np.nanargmax(np.nan_to_num(d['st_probs'], nan=-1), 1)) & (np.abs(pt - spt) <= 0.10)
    chk = dict(rows=int(len(p4)), mass_min=float(mass.min()), mass_mean=float(mass.mean()), nan_lp=int(np.isnan(d['lp'][:, 1]).sum()),
               parity_share=float(agree[mcm].mean()) if mcm.any() else None, parity_threshold=0.75,
               p_true_absdiff_median=float(np.nanmedian(np.abs(pt - spt)[mcm])) if mcm.any() else None,
               unbatched_rows=int((~d['batched']).sum()))
    if chk['parity_share'] is not None and chk['parity_share'] < 0.75: warn.append(f"WARN parity {chk['parity_share']:.3f} < 0.75")
    if chk['mass_min'] < 0.5: warn.append(f"WARN letter mass min {chk['mass_min']:.3f} < 0.5")
    chk['warn'] = warn
    for w in warn: log(f'shard {k}', w)
    if RES:
        R = np.concatenate(RES, axis=1)                                        # [18, rows_mc, 4, d]
        f = ROOT / 'res' / f'shard_{k:03d}.npy'; f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_name(f.stem + f'.tmp{os.getpid()}.npy'); np.save(tmp, R); os.replace(tmp, f)
    d['pid'] = d['pid'].astype('U40'); d['variant'] = d['variant'].astype('U2')
    return d, dict(check=chk, variant=var, probe_layers=PROBE_LAYERS, readouts=READOUTS, positions=POSN, letter_ids=C.lid)


def out_path(u): return ROOT / 'read' / f'shard_{u[1]:03d}.npz'
def units(shards=None): return [('read', k) for k in A.parse_shards(None if shards is None else str(shards).replace('_', ','), NSH)]
def missing(): return [u[1] for u in units() if not out_path(u).exists()]


def work(shards, max_minutes, C=None, tiny=False):
    if C is None and any(not out_path(u).exists() for u in units(shards)): C = Ctx(tiny)     # never the a18b Ctx
    miss, C = A.work(units(shards), out_path, compute_shard, max_minutes, C=C, tiny=tiny, tag='e1mc_run')
    return miss, C


def make_ctx(tiny=False): return Ctx(tiny)


def trial(a):
    check_addendum(); t0 = time.time(); C = Ctx(False); tl = time.time() - t0; log(f'model+lens load {tl:.0f}s')
    res = dict(load_s=tl, shards=a.shards)
    t1 = time.time(); miss, C = work(a.shards, a.max_minutes, C); res['run_s'] = time.time() - t1; res['missing'] = len(miss)
    us = units(a.shards); res['checks'] = {u[1]: json.loads(str(np.load(out_path(u))['meta'])).get('check') for u in us if out_path(u).exists()}
    # enable_thinking diagnostic: first TRIAL_THINK_PAPERS papers of the first trial shard, variant mcT
    cf = cfgload(); sm = cf['sample']; pids = sm[sm.shard == us[0][1]].paper_id.tolist()[:TRIAL_THINK_PAPERS]; st = stored_mc(pids)
    agT, agF = [], []; t2 = time.time()
    z = np.load(out_path(us[0]))
    for pid in pids:
        for v, ag in (('mcT', agT),):
            rows = cf['prompts'][(cf['prompts'].paper_id == pid) & (cf['prompts'].variant == v)].sort_values('order_index').to_dict('records')
            groups = [rows] if len({r['n_tok'] for r in rows}) == 1 else [[r] for r in rows]
            for g in groups:
                lp, rk, _ = forward_rows(C, g, False)
                for i, r in enumerate(g):
                    p8 = np.exp(lp[i, 1, FINAL, 0]); p4 = p8[:4] + p8[4:]; s_ = st[(pid, r['order_index'])]; sp = np.array([s_['probs'][L] for L in LETTERS])
                    c = LETTERS.index(r['correct_label']); ag.append(bool(np.argmax(p4) == np.argmax(sp) and abs(p4[c] - sp[c]) <= 0.10))
        m = (z['pid'] == pid) & (z['variant'] == 'mc')
        for i in np.flatnonzero(m):
            p8 = np.exp(z['lp'][i, 1, FINAL, 0]); p4 = p8[:4] + p8[4:]; sp = z['st_probs'][i]; c = z['correct'][i]
            agF.append(bool(np.argmax(p4) == np.argmax(sp) and abs(p4[c] - sp[c]) <= 0.10))
    res['think_diag'] = dict(papers=len(pids), parity_nothink=float(np.mean(agF)), parity_think=float(np.mean(agT)), seconds=time.time() - t2)
    sw = res['think_diag']['parity_nothink'] < 0.75 and res['think_diag']['parity_think'] >= res['think_diag']['parity_nothink'] + 0.10
    res['think_switch'] = bool(sw)
    if sw:   # pre-registered switch rule (addendum section 3): later shards use enable_thinking True; trial shard is rerun
        (ROOT / 'config/variant.json').write_text(json.dumps(dict(mc='mcT', nt='ntT', reason=f"switch rule: {res['think_diag']}")))
        for u in us:
            if out_path(u).exists(): os.replace(out_path(u), out_path(u).with_name(out_path(u).stem + '.nothink_trial.npz'))
    n1 = len(us); per = res['run_s'] / max(1, n1)
    res['projection_gpu_h'] = dict(per_shard_s=per, run=per * NSH / 3600, loads=2 * tl / 3600, total=per * NSH / 3600 + 2 * tl / 3600, threshold=2.5)
    LOGS.mkdir(parents=True, exist_ok=True); (ROOT / 'trial.json').write_text(json.dumps(res, indent=1, default=str)); print('TRIAL', json.dumps(res, default=str))


# ------------------------------------------------------------------ slurm chain (as e2ext.py)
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
        e = subprocess.run([str(Path.home() / 'conda-envs/jlens/bin/python'), str(A.H / 'killguard.py'), 'exclude', '--name', name or f'e1mc_{cmd}', '--minutes', '60'],
                           capture_output=True, text=True, timeout=120).stdout.strip().splitlines()
        if e and e[-1].startswith('--exclude='): ex = [e[-1]]
    except Exception: pass
    args = ex + ([f'--dependency={dep}'] if dep else []) + [f'--export=ALL,CMD={cmd},SHARDS={shards},MAXMIN={minutes}', str(HERE / 'e1mc_gpu.sbatch')]
    return sbatch(args, name or f'e1mc_{cmd}')


def cpu_job(cmd, extra='', dep=None, name=None):
    args = ([f'--dependency={dep}'] if dep else []) + [f'--export=ALL,CMD={cmd},EXTRA={extra}', str(HERE / 'e1mc_cpu.sbatch')]
    return sbatch(args, name or f'e1mc_{cmd}')


def shard_str(ks): return '_'.join(str(k) for k in ks)
def chunks(ks, nj): nj = max(1, min(nj, len(ks))); return [ks[i::nj] for i in range(nj)]


def launch(a):
    check_addendum(); m = missing(); ids = [gpu_job('run', shard_str(ch), name=f'e1mc_run_{i}') for i, ch in enumerate(chunks(m, 2))]
    g = cpu_job('gate', '--round 1', dep='afterany:' + ':'.join(ids) if ids else None, name='e1mc_gate1')
    J = dict(launch=dict(gpu=ids, gate1=g), at=time.strftime('%F %T')); (ROOT / 'chain.json').write_text(json.dumps(J, indent=1)); print('LAUNCH', json.dumps(J)); return J


def gate(a):
    """written rule: missing shards -> resubmit only those (<= 4 rounds, then stop exit 1); complete -> probe -> analyze."""
    rd = a.round; rec = ROOT / 'chain.json'; J = json.loads(rec.read_text()) if rec.exists() else {}
    m = missing(); log('gate round', rd, 'missing', m)
    if m:
        if rd >= 4: print('GATE STOP: still missing after 4 rounds', m); sys.exit(1)
        ids = [gpu_job('run', shard_str(ch), name=f'e1mc_runr{rd}_{i}') for i, ch in enumerate(chunks(m, 2))]
        g = cpu_job('gate', f'--round {rd + 1}', dep='afterany:' + ':'.join(ids), name=f'e1mc_gater{rd + 1}'); J[f'round{rd}'] = dict(resubmit=ids, gate=g)
    else:
        p = cpu_job('probe', name='e1mc_probe'); an = cpu_job('analyze', dep=f'afterok:{p}', name='e1mc_analyze'); J['done'] = dict(probe=p, analyze=an)
    rec.write_text(json.dumps(J, indent=1)); print('GATE', rd, json.dumps(J))
    try: A.write_daily(f'{time.strftime("%F %T")} e1mc gate round {rd}: ' + json.dumps(J)[-300:])
    except Exception: pass


# ------------------------------------------------------------------ probe (CPU)
def probe_rows():
    """option rows of variant mc in shard order: (paper, order, display pos), label, matching the residual files."""
    rows = []
    for u in units():
        z = np.load(out_path(u)); m = z['variant'] == 'mc'
        for pid, oi, c in zip(z['pid'][m], z['order_index'][m], z['correct'][m]):
            for pos in range(4): rows.append((u[1], str(pid), int(oi), pos, int(pos == c)))
    import pandas as pd
    return pd.DataFrame(rows, columns=['shard', 'paper_id', 'order_index', 'pos', 'y'])


def ridge_fit(X, y, alphas):
    mu = X.mean(0); sd = X.std(0) + 1e-6; Z = (X - mu) / sd; yc = y - y.mean()
    G = Z.T @ Z; b = Z.T @ yc; ws = {}
    for al in alphas:
        ws[al] = np.linalg.solve(G + al * np.eye(G.shape[0]), b)
    return mu, sd, ws


def row_acc(score, df_idx):
    """share of (paper, order) rows whose true option has the max score; per-row array."""
    s = score.reshape(-1, 4); y = df_idx.reshape(-1, 4); return (np.argmax(s, 1) == np.argmax(y, 1)).astype(float)


def probe(a=None):
    import pandas as pd
    cf = cfgload(); D = probe_rows(); out = ROOT / 'probe'; out.mkdir(parents=True, exist_ok=True)
    grp = cf['sample'].set_index('paper_id').group; D['group'] = grp.reindex(D.paper_id).to_numpy(); D['fold'] = D.paper_id.map(cf['folds']).to_numpy()
    rng = np.random.default_rng(SHUF_SEED); ysh = np.zeros(len(D)); nrow = len(D) // 4
    for i in range(nrow): ysh[4 * i + rng.integers(4)] = 1
    D.to_parquet(out / 'rows.parquet', index=False)
    y = D.y.to_numpy().astype(float); fold = D.fold.to_numpy(); ctrl = (D.group == 'control').to_numpy(); nf = int(fold.max()) + 1
    for li, l in enumerate(PROBE_LAYERS):
        f = out / f'L{l:02d}.npz'
        if f.exists(): continue
        t0 = time.time()
        Xs = []
        for u in units():
            r_ = np.load(ROOT / 'res' / f'shard_{u[1]:03d}.npy', mmap_mode='r'); Xs.append(np.asarray(r_[li], np.float32).reshape(-1, r_.shape[-1]))
        X = np.concatenate(Xs); del Xs
        assert len(X) == len(D), (len(X), len(D))
        S = np.full((3, len(D)), np.nan, np.float32); AL = np.zeros((3, nf))
        for vi, (vn, yy, trmask) in enumerate((('main', y, np.ones(len(D), bool)), ('shuf', ysh, np.ones(len(D), bool)), ('ctrl', y, ctrl))):
            for fo in range(nf):
                te = fold == fo; tr = (~te) & trmask; iv = tr & (fold == (fo + 1) % nf); it = tr & ~iv
                if iv.sum() >= 8 and it.sum() >= 8:
                    mu, sd, ws = ridge_fit(X[it], yy[it], ALPHAS); Zv = (X[iv] - mu) / sd
                    accs = [row_acc(Zv @ ws[al], y[iv]).mean() for al in ALPHAS]; best = ALPHAS[int(np.argmax(accs))]
                else: best = 1e3
                mu, sd, ws = ridge_fit(X[tr], yy[tr], [best]); S[vi, te] = ((X[te] - mu) / sd) @ ws[best]; AL[vi, fo] = best
        np.savez(f.with_name(f.stem + '.tmp.npz'), score=S, alpha=AL, variants=np.array(['main', 'shuf', 'ctrl'])); os.replace(f.with_name(f.stem + '.tmp.npz'), f)
        log(f'probe L{l} {time.time() - t0:.0f}s alpha {AL[0].tolist()}')


# ------------------------------------------------------------------ analysis
def holm(ps, alpha=0.05):
    o = np.argsort(ps); m = len(ps); rej = np.zeros(m, bool); adj = np.zeros(m); run = 0.0
    for i, j in enumerate(o): run = max(run, min(1.0, (m - i) * ps[j])); adj[j] = run
    stop = False
    for i, j in enumerate(o):
        if not stop and ps[j] <= alpha / (m - i): rej[j] = True
        else: stop = True
    return rej, adj


def load_read():
    Z = [np.load(out_path(u)) for u in units() if out_path(u).exists()]
    keys = ['lp', 'rank', 'pid', 'variant', 'order_index', 'correct', 'st_probs', 'n_tok']
    return {k: np.concatenate([z[k] for z in Z]) for k in keys}


def seps(d):
    """per row, per readout/layer/pos: separation metrics (true - mean of the 3 distractor letters), no-space letter tokens.
    nlrv: -log10 full-vocab rank; nlr4: -log10 rank among the 4 letters; lpm: log p (letter mass "X" + " X")."""
    n = len(d['pid']); c = d['correct']; rk = d['rank'][..., :4].astype(float); lp = d['lp']
    nlrv = -np.log10(rk)
    lg4 = lp[..., :4]
    r4 = 1 + (lg4[..., None, :] > lg4[..., :, None]).sum(-1)                       # rank of each letter among the 4
    nlr4 = -np.log10(r4.astype(float))
    lpm = np.logaddexp(lp[..., :4], lp[..., 4:])
    out = {}
    oh = np.zeros((n, 4), bool); oh[np.arange(n), c] = True
    for nm, v in (('nlrv', nlrv), ('nlr4', nlr4), ('lpm', lpm)):
        t = np.take_along_axis(v, c[:, None, None, None, None].repeat(2, 1).repeat(NL, 2).repeat(2, 3), -1)[..., 0]
        dmean = (v.sum(-1) - t) / 3
        out[nm] = t - dmean                                                         # [n, 2, 64, 2]
    return out


def paper_means(d, S, var='mc'):
    import pandas as pd
    m = d['variant'] == var; pids = d['pid'][m]; res = {}
    for nm, v in S.items():
        vv = v[m].reshape(m.sum(), -1); df = pd.DataFrame(vv); df['pid'] = pids
        g = df.groupby('pid').mean(); res[nm] = (g.index.to_numpy(), g.to_numpy().reshape(len(g), 2, NL, 2))
    return res


def lstar(lo):
    """earliest layer index with lo > 0 there and at every later layer (None if lo[-1] <= 0)."""
    ok = np.asarray(lo) > 0
    if not ok[-1]: return None
    i = len(ok) - 1
    while i > 0 and ok[i - 1]: i -= 1
    return int(i)


def reading(L):
    if L is None: return 'no stable separation'
    return 'middle (MC answer available in the middle layers)' if L <= MIDDLE_MAX else ('late (as in the open prompt)' if L >= LATE_MIN else 'intermediate')


def md(df):
    try: return df.to_markdown(index=False)
    except Exception: return '```\n' + df.to_string(index=False) + '\n```'


def analyze(a=None):
    import pandas as pd
    SUM.mkdir(parents=True, exist_ok=True); cf = cfgload(); B = A.Boot(); d = load_read(); S = seps(d)
    PM = paper_means(d, S, 'mc'); grp = cf['sample'].set_index('paper_id').group
    rep = [f'# E1 - inside the multiple-choice prompt ({ADDENDUM.name})', '', f'created {time.strftime("%F %T")}; variant {cf["variant"]}', '']
    V = {}; rows = []
    def prof(metric, ri, pi, sel):
        pids, X = PM[metric]; g = grp.reindex(pids).to_numpy(); m = (g == sel) if sel != 'all' else np.ones(len(pids), bool)
        est, lo, hi, draws = [], [], [], []
        for l in range(NL):
            e, b = B.mean(pids[m], X[m, ri, l, pi]); c = B.ci(b); est.append(e); lo.append(c[0]); hi.append(c[1]); draws.append(b)
        return np.array(est), np.array(lo), np.array(hi), np.array(draws)
    # ---- P1 primary: J-lens, answer position, nlrv, target papers
    est, lo, hi, dr = prof('nlrv', 0, 0, 'target'); Ls = lstar(lo)
    # bootstrap distribution of L*: per draw, earliest layer with draw > 0 here and at all later layers (descriptive)
    Lb = []
    for j in range(dr.shape[1]):
        v = dr[:, j]; Lb.append(lstar(v) if np.isfinite(v).all() else None)
    Lb = np.array([x if x is not None else NL for x in Lb], float)
    # magnitude-qualified timing (secondary): lo > DELTA
    Ls_d = lstar(lo - DELTA)
    V['P1'] = dict(metric='J-lens, answer position, nlr(full vocab), true - mean(distractors), target papers', L_star=Ls, reading=reading(Ls),
                   L_star_boot_median=float(np.median(Lb)), L_star_boot_ci=[float(np.percentile(Lb, 2.5)), float(np.percentile(Lb, 97.5))],
                   L_star_delta=Ls_d, reading_delta=reading(Ls_d),
                   D_at={l: [float(est[l]), float(lo[l]), float(hi[l])] for l in (32, 40, 44, 48, 52, 56, 60, 62, 63)},
                   share_of_final={l: float(est[l] / est[FINAL]) if est[FINAL] else None for l in (40, 48, 56, 60)})
    for l in range(NL): rows.append(dict(analysis='P1 target', metric='nlrv', readout='jlens', pos='ans', layer=l, est=est[l], lo=lo[l], hi=hi[l]))
    # ---- secondary profiles
    sec = {}
    for metric in ('nlrv', 'nlr4', 'lpm'):
        for ri, rd in enumerate(READOUTS):
            for pi, ps in enumerate(POSN):
                for sel in ('target', 'control'):
                    if (metric, ri, pi, sel) == ('nlrv', 0, 0, 'target'): e_, l_, h_ = est, lo, hi
                    else: e_, l_, h_, _ = prof(metric, ri, pi, sel)
                    sec[f'{metric}/{rd}/{ps}/{sel}'] = dict(L_star=lstar(l_), D63=float(e_[FINAL]), D48=float(e_[48]), D56=float(e_[56]))
                    for l in range(NL): rows.append(dict(analysis=f'profile {sel}', metric=metric, readout=rd, pos=ps, layer=l, est=e_[l], lo=l_[l], hi=h_[l]))
    V['secondary_profiles'] = sec
    # ---- P2: target - control within bins, J-lens nlrv answer position, L40/48/56, Holm over 3
    pids, X = PM['nlrv']; p2 = []
    for l in P2_LAYERS:
        e, b, nb = B.tc(pids, X[:, 0, l, 0]); c = B.ci(b); p2.append(dict(layer=l, est=e, lo=c[0], hi=c[1], p=B.p(b), nbins=nb))
    rej, adj = holm(np.array([x['p'] for x in p2]))
    for x, r_, a_ in zip(p2, rej, adj):
        x['p_holm'] = float(a_); x['holm_reject'] = bool(r_)
        x['reading'] = ('T > C' if (r_ and x['est'] > 0) else ('T < C' if (r_ and x['est'] < 0) else
                        ('no difference (CI within +/-delta)' if (x['lo'] > -DELTA and x['hi'] < DELTA) else 'inconclusive')))
    V['P2'] = p2
    tcrows = []
    for l in range(NL):
        e, b, nb = B.tc(pids, X[:, 0, l, 0]); c = B.ci(b); tcrows.append(dict(analysis='T-C', metric='nlrv', readout='jlens', pos='ans', layer=l, est=e, lo=c[0], hi=c[1]))
    rows += tcrows
    # ---- no-title variant (200 papers), paired title - no-title
    if (d['variant'] == 'nt').any():
        PN = paper_means(d, S, 'nt'); pn, Xn = PN['nlrv']; pt_, Xt = PM['nlrv']; it = pd.Index(pt_).get_indexer(pn)
        nt = {}
        for sel in ('target', 'control'):
            g = grp.reindex(pn).to_numpy() == sel
            for l in range(NL):
                e, b = B.mean(pn[g], Xn[g, 0, l, 0]); c = B.ci(b); rows.append(dict(analysis=f'no-title {sel}', metric='nlrv', readout='jlens', pos='ans', layer=l, est=e, lo=c[0], hi=c[1]))
                e2, b2 = B.mean(pn[g], Xt[it][g, 0, l, 0] - Xn[g, 0, l, 0]); c2 = B.ci(b2)
                rows.append(dict(analysis=f'title - no-title {sel}', metric='nlrv', readout='jlens', pos='ans', layer=l, est=e2, lo=c2[0], hi=c2[1]))
                if l in (40, 48, 56, 63): nt[f'{sel} L{l}'] = dict(no_title=[e, *c], title_minus_no_title=[e2, *c2])
        V['no_title'] = nt
    # ---- truncated vs not (distractor-matching descriptive)
    pr = cf['prompts']; trunc = pr[pr.variant == 'mc'].groupby('paper_id').true_truncated.first()
    tt = {}
    for flag in (False, True):
        g = (grp.reindex(pids).to_numpy() == 'target') & (trunc.reindex(pids).to_numpy() == flag)
        tt[f'true list truncated={flag}'] = dict(n=int(g.sum()), **{f'L{l}': (lambda e_b: [e_b[0], *B.ci(e_b[1])])(B.mean(pids[g], X[g, 0, l, 0])) for l in (40, 48, 56, 63)}) if g.sum() >= 5 else dict(n=int(g.sum()))
    V['truncation'] = tt
    # ---- parity (WARN only)
    m = d['variant'] == 'mc'; p8 = np.exp(d['lp'][m, 1, FINAL, 0]); p4 = p8[:, :4] + p8[:, 4:]; sp = d['st_probs'][m]; c = d['correct'][m]; ii = np.arange(m.sum())
    agree = (np.argmax(p4, 1) == np.argmax(sp, 1)) & (np.abs(p4[ii, c] - sp[ii, c]) <= 0.10)
    dfp = pd.DataFrame(dict(pid=d['pid'][m], correct=(np.argmax(p4, 1) == c), pt=p4[ii, c])); pp = dfp.groupby('pid').agg(a=('correct', 'sum'), pt=('pt', 'mean'))
    rec = (pp.a == 4) & (pp.pt >= 0.5); ctl = pp.a <= 1; g = grp.reindex(pp.index)
    V['parity'] = dict(row_share=float(agree.mean()), threshold=0.75, status='OK' if agree.mean() >= 0.75 else 'WARN',
                       chosen_same=float((np.argmax(p4, 1) == np.argmax(sp, 1)).mean()), p_true_absdiff_median=float(np.median(np.abs(p4[ii, c] - sp[ii, c]))),
                       p_true_corr=float(np.corrcoef(p4[ii, c], sp[ii, c])[0, 1]) if m.sum() > 2 else None,
                       label_reproduced_target=float(rec[g == 'target'].mean()), label_reproduced_control=float(ctl[g == 'control'].mean()))
    # ---- probe (secondary)
    pf = ROOT / 'probe'
    if (pf / 'rows.parquet').exists():
        from sklearn.metrics import roc_auc_score
        D = pd.read_parquet(pf / 'rows.parquet'); y = D.y.to_numpy(); pr_ = {}
        for l in PROBE_LAYERS:
            f = pf / f'L{l:02d}.npz'
            if not f.exists(): continue
            z = np.load(f)
            for vi, vn in enumerate(z['variants']):
                sc = z['score'][vi]; acc = row_acc(sc, y); rp = D.paper_id.to_numpy()[::4]
                dfa = pd.DataFrame(dict(pid=rp, acc=acc)).groupby('pid').acc.mean()
                for sel in ('target', 'control'):
                    gm = grp.reindex(dfa.index).to_numpy() == sel; e, b = B.mean(dfa.index.to_numpy()[gm], dfa.to_numpy()[gm] - 0.25); cc = B.ci(b)
                    rm = (D.group == sel).to_numpy(); au = roc_auc_score(y[rm], sc[rm]) if len(set(y[rm])) == 2 else np.nan
                    pr_[(str(vn), sel, l)] = dict(acc_minus_chance=e, lo=cc[0], hi=cc[1], auroc=au)
                    rows.append(dict(analysis=f'probe {vn} {sel}', metric='acc-0.25', readout='probe', pos='option_end', layer=l, est=e, lo=cc[0], hi=cc[1], auroc=au))
        lo_main = [pr_.get(('main', 'target', l), {}).get('lo', np.nan) for l in PROBE_LAYERS]
        Lp = lstar(np.nan_to_num(lo_main, nan=-1)); V['probe'] = dict(L_star_probe=None if Lp is None else PROBE_LAYERS[Lp], reading=reading(None if Lp is None else PROBE_LAYERS[Lp]),
                                                                   table={f'{k[0]}/{k[1]}/L{k[2]}': v for k, v in pr_.items() if k[2] in (0, 16, 32, 40, 48, 56, 63)})
    T = pd.DataFrame(rows); T.to_csv(SUM / 'e1mc_layers.csv', index=False)
    (SUM / 'verdict.json').write_text(json.dumps(V, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o)))
    rep += ['## P1 (primary, timing)', json.dumps(V['P1'], indent=1, default=str), '', '## P2 (target - control within bins, Holm over L40/L48/L56)', md(pd.DataFrame(V['P2'])), '',
            '## Parity (WARN only)', json.dumps(V['parity'], indent=1), '', '## Secondary profiles (L*, D at L48/L56/L63)',
            md(pd.DataFrame([dict(profile=k, **v) for k, v in sec.items()])), '']
    if 'no_title' in V: rep += ['## No-title variant (200 papers)', json.dumps(V['no_title'], indent=1, default=str), '']
    rep += ['## Truncated true list (descriptive)', json.dumps(V['truncation'], indent=1, default=str), '']
    if 'probe' in V: rep += ['## Option-end probe (secondary)', json.dumps(V['probe'], indent=1, default=str), '']
    (SUM / 'e1mc_report.md').write_text('\n'.join(rep))
    try:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(8, 4.5))
        for an, col in (('P1 target', 'C0'), ('profile control', 'C3')):
            t = T[(T.analysis == an) & (T.metric == 'nlrv') & (T.readout == 'jlens') & (T.pos == 'ans')].sort_values('layer')
            ax.plot(t.layer, t.est, color=col, label=an.replace('P1 ', '').replace('profile ', '')); ax.fill_between(t.layer, t.lo, t.hi, color=col, alpha=0.2)
        ax.axhline(0, color='k', lw=0.5); ax.axvline(48, ls=':', color='grey'); ax.axvline(56, ls=':', color='grey')
        if Ls is not None: ax.axvline(Ls, color='C0', ls='--', label=f'L* = {Ls}')
        ax.set_xlabel('layer'); ax.set_ylabel('true - mean(distractor) letter nlr (J-lens)'); ax.legend(); fig.tight_layout(); fig.savefig(SUM / 'e1mc_profile.png', dpi=130)
    except Exception as ex: log('figure failed', repr(ex))
    print('E1MC VERDICT', json.dumps(dict(P1=V['P1']['L_star'], reading=V['P1']['reading'], P2=[(x['layer'], round(x['est'], 4), x['reading']) for x in V['P2']], parity=V['parity']['row_share']), default=str))
    return V


# ------------------------------------------------------------------ tiny
def tiny(a):
    global ROOT, SUM
    root = Path(a.root); ROOT = root / 'raw'; SUM = root / 'summary'; ok = {}; nums = {}; _S.clear()
    C = Ctx(tiny=True)
    info = build(tok=C.tok, limit=2); ch = info['checks']
    ok['README sample byte for byte'] = ch['README sample prompt reproduced byte for byte'] is True
    ok['letter ids'] = ch['letter ids A-D / " A"-" D"'] == [32, 33, 34, 35, 362, 425, 356, 422]
    ok['colon / option-end positions'] = ch['colon token text contains ":"'] and ch['option-end tokens are inside their line (no "\\n" at token start)']
    nums['n_tok'] = ch['mc n_tok min/median/max']; nums['same length share'] = ch['4 orders same length per paper (mc)']
    _S.pop('cfg', None)
    miss, C = work('all', 600, C, tiny=True); ok['all shards written'] = not miss
    z = np.load(out_path(('read', 0)))
    # self-check: batched readout == single-row readout (fp32 tiny: tight) ; J-lens L63 == logit L63
    cf = cfgload(); r = cf['prompts'][(cf['prompts'].variant == 'mc')].iloc[:4].to_dict('records')
    if len({x['n_tok'] for x in r}) == 1:
        lpB, _, _ = forward_rows(C, r, False); lp1 = np.stack([forward_rows(C, [x], False)[0][0] for x in r])
        nums['batched vs single max|dlp|'] = float(np.nanmax(np.abs(lpB - lp1))); ok['batched = single (fp32)'] = nums['batched vs single max|dlp|'] < 1e-3
    ok['jlens L63 = logit L63'] = bool(np.array_equal(z['lp'][:, 0, FINAL], z['lp'][:, 1, FINAL]))
    ok['readouts finite'] = bool(np.isfinite(z['lp']).all())
    R = np.load(ROOT / 'res/shard_000.npy'); nums['res shape'] = list(R.shape); ok['res shape'] = R.shape[0] == len(PROBE_LAYERS) and R.shape[2] == 4
    # residual at option end equals block output at that position (independent forward)
    torch = C.torch; ids = json.loads(r[0]['ids']); oe = json.loads(r[0]['opt_end'])
    from jlens.hooks import ActivationRecorder
    with torch.inference_mode(), ActivationRecorder(C.model.layers, at=[PROBE_LAYERS[3]]) as rec:
        C.model.forward(torch.tensor([ids])); h = rec.activations[PROBE_LAYERS[3]][0, oe].float().numpy()
    nums['res vs direct max|d|'] = float(np.abs(R[3, 0] - h).max()); ok['res = direct block output (fp16 tol)'] = nums['res vs direct max|d|'] < 1e-2 * max(1, np.abs(h).max())
    mt = out_path(('read', 0)).stat().st_mtime; work('all', 600, C, tiny=True); ok['skip-if-done'] = out_path(('read', 0)).stat().st_mtime == mt
    nums['parity (random model, WARN expected)'] = json.loads(str(z['meta']))['check']['parity_share']
    try: probe(); ok['probe ran'] = all((ROOT / 'probe' / f'L{l:02d}.npz').exists() for l in PROBE_LAYERS)
    except Exception: import traceback; traceback.print_exc(); ok['probe ran'] = False
    try: V = analyze(); ok['analysis ran'] = (SUM / 'e1mc_report.md').exists(); nums['P1 L* (random)'] = V['P1']['L_star']
    except Exception: import traceback; traceback.print_exc(); ok['analysis ran'] = False
    for k, v in nums.items(): print('E1MC TINY NUM', k, v, flush=True)
    for k, v in ok.items(): print('E1MC TINY CHECK', 'PASS' if v else 'FAIL', k, flush=True)
    res = all(ok.values()); print('E1MC TINY', 'PASS' if res else 'FAIL', flush=True)
    (root / 'tiny_result.json').write_text(json.dumps(dict(ok=ok, nums=nums, result=res), indent=1, default=str)); return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['build', 'run', 'trial', 'gate', 'launch', 'probe', 'analyze', 'tiny', 'remaining'])
    ap.add_argument('--shards'); ap.add_argument('--max-minutes', type=float, default=50); ap.add_argument('--root'); ap.add_argument('--round', type=int, default=1)
    a = ap.parse_args()
    if a.cmd == 'tiny': sys.exit(0 if tiny(a) else 1)
    if a.cmd == 'remaining': print('missing', missing()); return
    if a.cmd == 'build': build(a); return
    check_addendum()
    if a.cmd == 'run': work(a.shards, a.max_minutes); return
    {'trial': trial, 'gate': gate, 'launch': launch, 'probe': probe, 'analyze': analyze}[a.cmd](a)


if __name__ == '__main__':
    main()
