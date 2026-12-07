"""X3 second-model replication on Qwen/Qwen3-14B (EXPLORATORY; new file 2026-12-04).

Rules (written before any 14B data, read-only, sha256 checked at every start and recorded in every output):
  /scratch/zhang.zhiqi2/jlens/381_stage13/summary_secondmodel/rules_written_before_data.md
Design = a40/a41 recording (genbattery chain prompt, teacher forcing, unscaled DLA of every MLP / attention block on the gold
token at P0 and PS, final-norm scale, gold logit / rank), on the a41 frozen sample, title conditions true + false_0..4, for a
40-layer model. Read-only imports (never edited): a18b_common (Ctx, work, Boot), a41_tc (load_sample, tc_eq) -> a40_writeout
(gb = genbattery.chain). The Qwen3-32B model name / 64-layer constants in those files are NOT used: this file loads its own
model and has its own 40-layer recording (one()).

Commands:
  precheck                    CPU: rules + sample sha, chains, tokenizer equality 14B vs 32B on the stored prompts (WARN only)
  tiny --root DIR             whole pipeline on a random 40-layer Qwen3-14B-shaped model (CPU) incl. skip-if-done + analysis
  work --shards 0|all|a-b [--max-minutes M]                                  -> 381_stage13/raw/secondmodel/shard_KKK.npz
  remaining
Only code crashes exit non-zero; every numeric check is a WARN (numbers and thresholds kept).
"""
import argparse, hashlib, json, os, sys, time
from pathlib import Path
import numpy as np

H = Path.home() / 'jlens_work'; J = Path('/scratch/zhang.zhiqi2/jlens')
sys.path.insert(0, str(H / '13_stage13'))
import a18b_common as A
import a41_tc as A41
W40 = A41.W40

MODEL = 'Qwen/Qwen3-14B'; REV = '40c069824f4251a91eefaf281ebe4c544efd3e18'
SUMD = A.R13 / 'summary_secondmodel'; RULES = SUMD / 'rules_written_before_data.md'
P = dict(out=Path(os.environ.get('SM_OUT', A.R13 / 'raw/secondmodel')), sum=Path(os.environ.get('SM_SUM', SUMD)))
NL = 40; LAST = NL - 1; W_L = list(range(32, 40)); W8_L = list(range(35, 40))
CONDS = ['true', 'false_0', 'false_1', 'false_2', 'false_3', 'false_4']; FALSES = CONDS[1:]; POS = ['P0', 'PS']
TINY = {'npap': None}


def log(*x): print(time.strftime('%Y-%m-%dT%H:%M:%S'), 'secondmodel', *x, flush=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_rules():
    h = sha(RULES); ref = Path(str(RULES) + '.sha256').read_text().split()[0]
    if h != ref: raise SystemExit(f'RULES CHANGED {h} != {ref}')
    return h


def sample():
    s = A41.load_sample()                    # sha256 verified inside
    return s[~s.parity].reset_index(drop=True)


def papers_of(k):
    s = sample(); x = s[s.shard == k].paper_id.tolist()
    return x[:TINY['npap']] if TINY['npap'] else x


def n_shards(): return int(sample().shard.max()) + 1


# ------------------------------------------------------------------ model
def snapshot(): return Path(os.environ.get('HF_HOME', '/scratch/zhang.zhiqi2/hf')) / 'hub/models--Qwen--Qwen3-14B/snapshots' / REV


def prefetch():
    """sequential read of the weight files first (page cache), as 351_stage10_fix1.prefetch_weights; errors skip it."""
    from concurrent.futures import ThreadPoolExecutor
    try:
        files = sorted(snapshot().glob('*.safetensors')); t = time.monotonic()
        def rd(f):
            with open(f, 'rb') as h:
                while h.read(64 << 20): pass
        with ThreadPoolExecutor(4) as ex: list(ex.map(rd, files))
        log(f'prefetched {len(files)} weight files in {time.monotonic() - t:.0f}s')
    except Exception as e: log('prefetch skipped:', e)


def tokenizer():
    import transformers
    return transformers.AutoTokenizer.from_pretrained(MODEL, revision=REV)


def load_model():
    import torch, transformers, jlens
    n = torch.cuda.device_count()
    if n == 0: raise RuntimeError('no GPU visible')
    prefetch(); tok = tokenizer()
    gib = [torch.cuda.get_device_properties(i).total_memory / 2**30 for i in range(n)]
    mm = {i: f'{int(g - (6 if i in (0, n - 1) else 3))}GiB' for i, g in enumerate(gib)}; mm['cpu'] = '0GiB'
    hf = transformers.AutoModelForCausalLM.from_pretrained(MODEL, revision=REV, dtype=torch.bfloat16, device_map='auto',
                                                           max_memory=mm, low_cpu_mem_usage=True).eval()
    dm = getattr(hf, 'hf_device_map', None)
    pl = sorted({str(v) for v in dm.values()}) if dm else sorted({str(t.device) for t in [*hf.parameters(), *hf.buffers()]})
    if any(p.startswith(('cpu', 'disk', 'meta')) for p in pl): raise RuntimeError(f'model offloaded to CPU/disk: {pl}')
    log('model placement', pl, [torch.cuda.get_device_name(i) for i in range(n)])
    return jlens.from_hf(hf, tok), tok


def tiny_model():
    """random Qwen3-14B-shaped model (40 layers, real config otherwise shrunk), fp32 on CPU, real tokenizer."""
    import torch, transformers, jlens
    cfg = transformers.AutoConfig.from_pretrained(MODEL, revision=REV)
    if cfg.num_hidden_layers != NL: raise SystemExit(f'14B config has {cfg.num_hidden_layers} layers, expected {NL}')
    cfg.hidden_size = 64; cfg.intermediate_size = 128; cfg.num_attention_heads = 4; cfg.num_key_value_heads = 2; cfg.head_dim = 16
    torch.manual_seed(0); hf = transformers.AutoModelForCausalLM.from_config(cfg, dtype=torch.float32).eval()
    tok = tokenizer(); return jlens.from_hf(hf, tok), tok


def make_ctx(tiny=False):
    C = A.Ctx(tiny_model() if tiny else load_model()); C.tiny = tiny; m = C.model
    if len(m.layers) != NL: raise SystemExit(f'model has {len(m.layers)} layers, expected {NL}')
    C.WU = m._lm_head.weight; C.gam = m._final_norm.weight.float()
    C.eps = float(getattr(m._final_norm, 'variance_epsilon', getattr(m._final_norm, 'eps', 1e-6)))
    C.env.update(tiny=tiny, model=MODEL, revision=REV, n_layers=NL, rules_sha256=check_rules(), script_sha256=sha(__file__))
    return C


# ------------------------------------------------------------------ one forward (a40 one() for a 40-layer model)
def one(C, ch):
    """unscaled DLA of every attention / MLP block and the embedding on gamma*W_U[gold] at P0, PS; final-norm scale
    (rsqrt mean square of the layer-39 block output); final gold logit / rank (Stage 10 rule: 1 + # strictly greater)."""
    torch = C.torch; m = C.model
    from jlens.hooks import ActivationRecorder
    Pv = [ch['pos'][q] for q in POS]; gold = torch.tensor([ch['gold'][q] for q in POS])
    dev_u = C.WU.device; U = C.WU[gold.to(dev_u)].float() * C.gam.to(dev_u)[None]
    rec = {'attn': {}, 'mlp': {}}; Pt = torch.tensor(Pv); hooks = []
    for l in range(NL):
        lay = m.layers[l]
        def ha(mod, i_, o, l=l):
            t = o if torch.is_tensor(o) else o[0]; v = t[0, Pt.to(t.device)].float(); rec['attn'][l] = (v * U.to(v.device)).sum(-1)
        def hm(mod, i_, o, l=l):
            t = o if torch.is_tensor(o) else o[0]; v = t[0, Pt.to(t.device)].float(); rec['mlp'][l] = (v * U.to(v.device)).sum(-1)
        hooks += [(lay.self_attn, ha), (lay.mlp, hm)]
    def he(mod, i_, o): rec['emb'] = (o[0, Pt.to(o.device)].float() * U.to(o.device)).sum(-1)
    hooks.append((m._embed_tokens, he))
    x = torch.tensor([ch['ids']], device=m.input_device); hs = []
    try:
        for mod, fn in hooks: hs.append(mod.register_forward_hook(fn))
        with torch.inference_mode(), ActivationRecorder(m.layers, at=[LAST]) as R:
            m.forward(x)
            h = R.activations[LAST][0, Pt.to(R.activations[LAST].device)]
            lg = m.unembed(h.float()).float()
            h = h.float()
    finally:
        for hd in hs: hd.remove()
    gv = lg.gather(-1, gold.to(lg.device)[:, None])[:, 0]
    rk = ((lg > gv[:, None]).sum(-1) + 1).cpu().numpy().astype(np.float64)
    rms = torch.rsqrt(h.pow(2).mean(-1) + C.eps)
    return dict(mlp=torch.stack([rec['mlp'][l].to(dev_u) for l in range(NL)]).cpu().numpy(),
                attn=torch.stack([rec['attn'][l].to(dev_u) for l in range(NL)]).cpu().numpy(),
                emb=rec['emb'].to(dev_u).cpu().numpy(), rms=rms.cpu().numpy(), gold_logit=gv.float().cpu().numpy(), rank=rk)


def compute(C, k):
    G = W40.gb(); pids = papers_of(k)
    out = {x: [] for x in ('mlp', 'attn', 'emb', 'rms', 'gold_logit', 'rank')}; keep, A1, SFI, POSA, GOLD = [], [], [], [], []
    dla = []; skipped = 0
    for pid in pids:
        chs = {c: G.chain(C, pid, c) for c in CONDS}
        if any(v is None for v in chs.values()): skipped += 1; continue
        res = {c: one(C, chs[c]) for c in CONDS}
        for x in out: out[x].append(np.stack([res[c][x] for c in CONDS]))
        ch = chs['true']; keep.append(pid); A1.append(json.dumps(ch['a1'])); SFI.append(ch['sfi'])
        POSA.append([[chs[c]['pos'][q] for q in POS] for c in CONDS]); GOLD.append([ch['gold'][q] for q in POS])
        for c in CONDS:
            r = res[c]; tot = (r['mlp'].sum(0) + r['attn'].sum(0) + r['emb']) * r['rms']
            dla += list(np.abs(tot - r['gold_logit']) / (0.5 + 0.02 * np.abs(r['gold_logit'])))
    d = {x: np.stack(v) for x, v in out.items()}
    for x in ('mlp', 'attn', 'emb', 'rms', 'gold_logit'): d[x] = d[x].astype(np.float32)
    d.update(paper_id=np.array(keep), a1=np.array(A1), sfi=np.array(SFI), pos=np.array(POSA), gold=np.array(GOLD),
             conds=np.array(CONDS), positions=np.array(POS))
    x = np.array(dla); rk = d['rank'][:, 0]
    ck = dict(n_papers=len(keep), skipped=skipped, dla_sum_within_tol_share=float((x <= 1).mean()) if len(x) else None,
              dla_ratio_max=float(x.max()) if len(x) else None,
              true_P0_rank_le10_share=float((rk[:, 0] <= 10).mean()), true_PS_rank_le10_share=float((rk[:, 1] <= 10).mean()))
    if len(x) and (x <= 1).mean() < 0.99: log('WARN check 1: DLA sum vs gold logit outside tolerance (0.5 + 0.02|logit|), share', 1 - (x <= 1).mean())
    if skipped: log('WARN check 2: chain None for', skipped, 'papers in shard', k)
    return d, dict(check=ck, sample_sha256=sha(A41.sample_path()), shard=k)


def out_path(k): return P['out'] / f'shard_{k:03d}.npz'


def work(a, tiny=False, C=None):
    check_rules(); units = []
    for x in a.shards.replace('_', ',').split(','):
        x = x.strip()
        if x: units += A.parse_shards(None if x == 'all' else x, n_shards())
    todo = [u for u in units if not out_path(u).exists()]
    t0 = time.monotonic()
    if todo and C is None: C = make_ctx(tiny); log('TIMING model load + ctx s', round(time.monotonic() - t0, 1))
    miss, C = A.work(units, out_path, compute, max_minutes=a.max_minutes, C=C, tiny=tiny, tag='secondmodel')
    log('TIMING total_s', round(time.monotonic() - t0, 1), 'units', units, 'missing', miss)
    return miss, C


# ------------------------------------------------------------------ precheck (CPU)
def precheck(a=None):
    import pandas as pd, transformers
    hr = check_rules(); s = sample(); G = W40.gb(); C = make_ctx(tiny=True)
    tok32 = A.s11().s10.tokenizer(); tok14 = C.tok
    rows, bad = [], []; tok_eq = []; tok_eq_stored = []
    for r in s.itertuples():
        chs = {c: G.chain(C, r.paper_id, c) for c in CONDS}
        if any(v is None for v in chs.values()): bad.append(r.paper_id); continue
        t = chs['true']
        rows.append(dict(paper_id=r.paper_id, shard=r.shard, group=r.group, len_true=len(t['ids']), len_max=max(len(v['ids']) for v in chs.values()),
                         sfi=t['sfi'], gold_same=all(v['gold'] == t['gold'] for v in chs.values()),
                         ps_after_p0=all(v['pos']['PS'] > v['pos']['P0'] for v in chs.values())))
        for c in ('true', 'false_0'):
            text, ids = C.prompts[c][r.paper_id]
            e14 = tok14(text, add_special_tokens=False).input_ids; e32 = tok32(text, add_special_tokens=False).input_ids
            tok_eq.append(e14 == e32); tok_eq_stored.append(list(e14) == list(ids))
    df = pd.DataFrame(rows)
    nt = pd.read_parquet(A.R10 / 'cohort/name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'role'])
    t0 = nt[(nt.author_index == 0) & (nt.token_index == 0)].set_index('paper_id').role
    vocab_eq = tok14.get_vocab() == tok32.get_vocab()
    rep = dict(rules_sha256=hr, n=len(s), chain_none=len(bad), groups=s.group.value_counts().to_dict(),
               bins=pd.crosstab(s.citation_bin, s.group).to_dict(), shards=int(s.shard.max()) + 1,
               gold_same_all_conds=float(df.gold_same.mean()), ps_after_p0=float(df.ps_after_p0.mean()),
               len_true_mean=float(df.len_true.mean()), len_max=int(df.len_max.max()),
               tok14_eq_tok32_share=float(np.mean(tok_eq)), tok14_eq_stored_ids_share=float(np.mean(tok_eq_stored)), vocab_equal=bool(vocab_eq),
               fa_type_by_group=pd.crosstab(s.paper_id.map(t0), s.group).to_dict(), model_layers=len(C.model.layers),
               W_layers=W_L, W8_layers=W8_L)
    for k, v in rep.items(): log('precheck', k, v)
    if bad: log('WARN check 2: chain None for', len(bad), bad[:5])
    if rep['tok14_eq_tok32_share'] < 1 or not vocab_eq: log('WARN check 3: 14B tokenizer differs from 32B on some prompts')
    if rep['tok14_eq_stored_ids_share'] < 1: log('NOTE: re-encoding without special tokens differs from stored ids on share', 1 - rep['tok14_eq_stored_ids_share'],
                                                 '(stored ids are reused unchanged; 14B == 32B tokenizer is the relevant check)')
    P['out'].mkdir(parents=True, exist_ok=True); df.to_csv(P['out'] / 'precheck_units.csv', index=False)
    (P['out'] / 'precheck.json').write_text(json.dumps(rep, indent=1, default=str)); log('PRECHECK DONE')


# ------------------------------------------------------------------ tiny
def tiny(a):
    import secondmodel_analyze as SA
    root = Path(a.root); P['out'] = root / 'raw'; P['sum'] = root / 'summary'; TINY['npap'] = a.npap
    class X: pass
    w = X(); w.shards = '0-5'; w.max_minutes = a.max_minutes
    miss, C = work(w, tiny=True)
    n_before = len(list(P['out'].glob('shard_*.npz'))); w.shards = '0'; work(w, tiny=True, C=C)
    log('tiny skip-if-done: files before/after', n_before, len(list(P['out'].glob('shard_*.npz'))))
    SA.analyze(root=P['out'], out=P['sum'], tiny=True, a41_raw=None)
    log('TINY DONE', 'missing', miss)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--shards', default='0')
    ap.add_argument('--max-minutes', type=float, default=50); ap.add_argument('--root'); ap.add_argument('--npap', type=int, default=5)
    a = ap.parse_args()
    if a.cmd == 'precheck': precheck(a)
    elif a.cmd == 'work': work(a)
    elif a.cmd == 'remaining': check_rules(); print('missing', [k for k in range(n_shards()) if not out_path(k).exists()])
    elif a.cmd == 'tiny': tiny(a)
    else: raise SystemExit('unknown command')


if __name__ == '__main__':
    main()
