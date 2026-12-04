"""Stage 13 first-token follow-up E3-decode (EXPLORATORY, post hoc, not pre-registered; new file 2026-12-02).

Behavioural test of "ranked but not first": on the 600-paper a18b sample (300 target / 300 control), true title, Stage 10
plain prompt ("...\\nAuthors:", no chat template), does the true first author appear if decoding does not take only the
greedy top-1?  Configs: greedy; beam 5 and beam 10 (all beams returned); sampling n = 10 at T = 0.7 and T = 1.0 (top_k/top_p
off). max_new_tokens 48, left-padded batches. Parse/match with the addendum-16 functions (list_text, split_items F0,
match_items = Stage 10 full matcher surname + first initial, match_surname), imported read-only from prereg16_a16.py.
Outputs raw/firsttoken_decode/shard_KKK.parquet (one row per paper x config x returned sequence).
  run [--shards S] [--max-minutes M] [--tiny]     remaining
"""
import argparse, json, os, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A

J = Path('/scratch/zhang.zhiqi2/jlens')
ROOT = Path(os.environ.get('FD_ROOT', J / '381_stage13/raw/firsttoken_decode'))
NSH = 4; MAX_NEW = 48; SEED = 20261202
CONFIGS = [('greedy', dict(do_sample=False, num_beams=1, num_return_sequences=1), 16),
           ('beam5', dict(do_sample=False, num_beams=5, num_return_sequences=5), 8),
           ('beam10', dict(do_sample=False, num_beams=10, num_return_sequences=10), 4),
           ('sample_T0.7', dict(do_sample=True, temperature=0.7, top_k=0, top_p=1.0, num_return_sequences=10), 8),
           ('sample_T1.0', dict(do_sample=True, temperature=1.0, top_k=0, top_p=1.0, num_return_sequences=10), 8)]
_A16 = {}


def a16():
    if 'm' not in _A16: _A16['m'] = A.load_mod(A.H / '14_groups/prereg16_a16.py', 'a16_ftdec')
    return _A16['m']


def log(*x): A.log('firsttoken_decode', *x)
def out_path(k): return ROOT / f'shard_{k:03d}.parquet'


def inputs():
    import pandas as pd
    P = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'prompt_ids', 'authors', 'group_tight']).set_index('paper_id')
    s = pd.read_parquet(A.CFG / 'sample600.parquet').sort_values('paper_id').paper_id.tolist()
    return s, P


def gen(hf, tok, prompts, cfg, bs, torch):
    M = a16(); out = []; dev = next(hf.parameters()).device
    for s0 in range(0, len(prompts), bs):
        b = prompts[s0:s0 + bs]; T = max(len(p) for p in b)
        x = torch.full((len(b), T), tok.pad_token_id, dtype=torch.long); m = torch.zeros((len(b), T), dtype=torch.long)
        for j, p in enumerate(b): x[j, T - len(p):] = torch.tensor(p); m[j, T - len(p):] = 1
        kw = dict(cfg); nr = kw['num_return_sequences']
        if not kw.get('do_sample'): kw.update(temperature=None, top_p=None, top_k=None)
        with torch.inference_mode():
            g = hf.generate(input_ids=x.to(dev), attention_mask=m.to(dev), max_new_tokens=MAX_NEW, eos_token_id=list(M.EOS),
                            pad_token_id=tok.pad_token_id, **kw)
        g = g.view(len(b), nr, -1)
        for j in range(len(b)):
            seqs = []
            for r in range(nr):
                raw = g[j, r, T:].tolist(); e = next((q for q, t in enumerate(raw) if t in M.EOS), None)
                ids = raw if e is None else raw[:e]; seqs.append((ids, tok.decode(ids)))
            out.append(seqs)
    return out


def compute(C, k, IN):
    import pandas as pd
    torch = C.torch; M = a16(); smp, P = IN
    pids = [p for i, p in enumerate(smp) if i % NSH == k]
    if C.tiny: pids = pids[:4]
    hf = C.model._hf_model; tok = C.tok
    prompts = [json.loads(P.at[p, 'prompt_ids']) for p in pids]
    rows = []; tim = {}
    for name, cfg, bs in CONFIGS:
        torch.manual_seed(SEED + k); t0 = time.monotonic()
        res = gen(hf, tok, prompts, cfg, bs, torch); tim[name] = round(time.monotonic() - t0, 1)
        for p, seqs in zip(pids, res):
            true = M.authors_of(P.at[p, 'authors'])
            for r, (ids, txt) in enumerate(seqs):
                items = M.split_items(M.list_text(txt), 'F0')
                ht, _ = M.match_items(true, items); st, _ = M.match_surname(true, items)
                w0 = M.words(true[0])
                pos1_full = bool(items) and (M.same(w0, M.words(items[0]), False) or M.same(w0, M.words(items[0]), True))
                pos1_sur = bool(items) and bool(M.words(items[0])) and bool(w0) and w0[-1] in (M.words(items[0])[-1], M.words(items[0])[0])
                rows.append(dict(paper_id=p, group=P.at[p, 'group_tight'], config=name, seq=r, text=txt, gen_ids=json.dumps(ids),
                                 items=json.dumps(items), n_items=len(items), first_full=bool(ht[0]), first_sur=bool(st[0]),
                                 first_full_pos1=bool(pos1_full), first_sur_pos1=bool(pos1_sur), any_full=any(ht), any_sur=any(st)))
    df = pd.DataFrame(rows)
    # self-check (WARN only): greedy == beam1-equivalent? compare greedy batched vs batch-1 for the first 3 prompts
    chk = dict(seconds=tim)
    try:
        single = [gen(hf, tok, [pp], CONFIGS[0][1], 1, torch)[0][0][1] for pp in prompts[:3]]
        g0 = df[(df.config == 'greedy')].text.tolist()[:3]
        chk['greedy_batch_vs_single_equal'] = float(np.mean([a == b for a, b in zip(single, g0)]))
    except Exception as e: chk['single_error'] = repr(e)
    chk['greedy_first_full_rate'] = float(df[df.config == 'greedy'].first_full.mean())
    f = out_path(k); f.parent.mkdir(parents=True, exist_ok=True); df.to_parquet(f.with_suffix('.tmp.parquet')); os.replace(f.with_suffix('.tmp.parquet'), f)
    (ROOT / f'shard_{k:03d}.json').write_text(json.dumps(dict(check=chk, env=C.env, exploratory=True), default=str))
    return None, chk


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--shards', default='all')
    ap.add_argument('--max-minutes', type=float, default=50); ap.add_argument('--tiny', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'remaining': print('missing', [k for k in range(NSH) if not out_path(k).exists()]); return
    if a.tiny: assert 'FD_ROOT' in os.environ
    IN = inputs(); ks = A.parse_shards(None if a.shards == 'all' else a.shards.replace('_', ','), NSH)
    C = None; t0 = time.monotonic()
    for k in ks:
        if out_path(k).exists(): continue
        if C is None: C = A.make_ctx(a.tiny)
        t1 = time.monotonic(); _, chk = compute(C, k, IN); log('shard', k, f'{time.monotonic() - t1:.0f}s', json.dumps(chk))
        if (time.monotonic() - t0) / 60 > a.max_minutes: log('time budget reached'); break
    print('REMAINING', [k for k in range(NSH) if not out_path(k).exists()])


if __name__ == '__main__':
    main()
