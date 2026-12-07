"""Two-stage decoding ("X4", folder twostage; EXPLORATORY, post hoc, not pre-registered; new file 2026-12-03).

Question: once the first-token gate is bypassed by search, how much of the true first author is retrievable?
Rules (written before any data, read-only): 381_stage13/summary_twostage/rules_written_before_data.md (+ clarification C1).
Sample = addendum-41 frozen sample (a41_tc.load_sample, sha-checked), shards of 25 papers; conditions true / false_0; Stage 10
plain prompt from the a18b Ctx. Per paper x condition: one prompt forward -> top-10 first tokens; force each and greedy-complete
15 more tokens with a shared, repeated KV cache (16 tokens incl. the forced one). Name extraction / scoring / matching is done
on CPU (name_of, score_rows below; used by twostage_analyze.py).
Read-only imports: a18b_common (Ctx, work), a41_tc (sample), a40_writeout -> genbattery.chain (gold first token),
14_groups/prereg16_a16.py (generate, matcher).
Commands:
  precheck                         CPU: sample, prompts, gold tokens, prompt lengths (WARN only)
  tiny --root DIR [--npap N]       whole pipeline on a random 64-layer Qwen3-shaped model (CPU) incl. analysis + skip-if-done
  work --shards 0|all|a-b [--max-minutes M]                    -> 381_stage13/raw/twostage/shard_KKK.npz
  remaining
Only code crashes exit non-zero; every numeric check is a WARN.
"""
import argparse, hashlib, json, os, re, sys, time
from pathlib import Path
import numpy as np

H = Path.home() / 'jlens_work'
sys.path.insert(0, str(H / '13_stage13'))
import a18b_common as A
import a41_tc as A41

RULES = A.R13 / 'summary_twostage/rules_written_before_data.md'
RULES_SHA = 'a9308a107ddace8bca21fa2af8a8c300c67f865c063a42de5a4e7fc2722a66f0'
CLAR = A.R13 / 'summary_twostage/clarification_C1_before_data.md'
CLAR_SHA = '18d086aaf51abb25ff01793fa4157ff0e0422350139b0e79a274d7721279d32e'
P = dict(out=Path(os.environ.get('TS_OUT', A.R13 / 'raw/twostage')), sum=Path(os.environ.get('TS_SUM', A.R13 / 'summary_twostage')))
K, NTOK = 10, 16                 # candidates; tokens per name incl. the forced one
CONDS = ['true', 'false_0']
STOP = re.compile(r'[,;\n&]|\band\b')
TINY = {'npap': None}
_M = {}


def log(*x): print(time.strftime('%Y-%m-%dT%H:%M:%S'), 'twostage', *x, flush=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_rules():
    for f, h in ((RULES, RULES_SHA), (CLAR, CLAR_SHA)):
        if sha(f) != h: raise SystemExit(f'RULES CHANGED {f}')
    return RULES_SHA


def a16():
    if 'a16' not in _M: _M['a16'] = A.load_mod(H / '14_groups/prereg16_a16.py', 'a16_twostage')
    return _M['a16']


def gb():
    if 'gb' not in _M:
        import genbattery; _M['gb'] = genbattery
    return _M['gb']


def papers_of(k):
    s = A41.load_sample(); x = s[(s.shard == k) & (~s.parity)].paper_id.tolist()
    return x[:TINY['npap']] if TINY['npap'] else x


def n_shards():
    s = A41.load_sample(); return int(s[~s.parity].shard.max()) + 1


# ------------------------------------------------------------------ name extraction (CPU)
def name_of(tok, ids, lps, eos=(151643, 151645)):
    """ids/lps: NTOK tokens (forced first) and their log-probs. Returns (name, score, stop_index or -1).
    Name = text up to the first stop (',' ';' newline '&' word 'and' / EOS) after the first non-space character; score = sum of
    log-probs of the tokens wholly before the stop token (C1: no letter -> score -inf)."""
    stop_i = -1; name = None
    for i in range(len(ids)):
        if int(ids[i]) in eos: stop_i = i; name = tok.decode([int(t) for t in ids[:i]]).strip(); break
        core = tok.decode([int(t) for t in ids[:i + 1]]).lstrip()
        m = STOP.search(core)
        if m: stop_i = i; name = core[:m.start()].strip(); break
    if name is None: name = tok.decode([int(t) for t in ids]).strip()
    n_in = stop_i if stop_i >= 0 else len(ids)
    sc = float(np.sum(lps[:n_in])) if n_in > 0 else 0.0
    if not re.search(r'[A-Za-z]', name) or not a16().words(name): sc = -np.inf
    return name, sc, stop_i


def hits(true_a1, name):
    M = a16(); w0 = M.words(true_a1); g = M.words(name)
    full = bool(g) and (M.same(w0, g, False) or M.same(w0, g, True))
    sur = bool(g) and bool(w0) and w0[-1] in (g[-1], g[0])
    return bool(full), bool(sur)


# ------------------------------------------------------------------ GPU: two-stage decoding
def two_stage(C, prompts):
    """left-padded batch of prompts -> cand [n,K], cand_lp [n,K], gen [n,K,NTOK-1], gen_lp [n,K,NTOK-1], first-step logits."""
    torch = C.torch; hf = C.model._hf_model; tok = C.tok; dev = next(hf.parameters()).device
    n = len(prompts); T = max(len(p) for p in prompts)
    x = torch.full((n, T), tok.pad_token_id, dtype=torch.long); m = torch.zeros((n, T), dtype=torch.long)
    for j, p in enumerate(prompts): x[j, T - len(p):] = torch.tensor(p); m[j, T - len(p):] = 1
    x, m = x.to(dev), m.to(dev); pos = (m.cumsum(-1) - 1).clamp(min=0)
    with torch.inference_mode():
        o = hf(input_ids=x, attention_mask=m, position_ids=pos, use_cache=True, logits_to_keep=1)
        lg = o.logits[:, -1].float(); lsm = lg.log_softmax(-1)
        cv, ci = lsm.topk(K, dim=-1)
        cache = o.past_key_values; cache.batch_repeat_interleave(K)
        mask = m.repeat_interleave(K, 0); last = pos[:, -1].repeat_interleave(K); cur = ci.reshape(-1)
        G, GL = [], []
        for s in range(NTOK - 1):
            mask = torch.cat([mask, torch.ones((mask.shape[0], 1), dtype=mask.dtype, device=dev)], 1); last = last + 1
            o = hf(input_ids=cur[:, None], attention_mask=mask, position_ids=last[:, None], past_key_values=cache, use_cache=True)
            l = o.logits[:, -1].float().log_softmax(-1); nx = l.argmax(-1)
            G.append(nx); GL.append(l.gather(-1, nx[:, None])[:, 0]); cache = o.past_key_values; cur = nx
        gen = torch.stack(G, 1).view(n, K, -1).cpu().numpy(); glp = torch.stack(GL, 1).view(n, K, -1).cpu().numpy()
    return ci.cpu().numpy(), cv.cpu().numpy(), gen, glp, lg


def compute(C, k):
    torch = C.torch; G = gb(); M = a16(); tok = C.tok; pids = papers_of(k)
    keep, gold0 = [], []; skipped = 0
    for pid in pids:
        ch = G.chain(C, pid, 'true')
        if ch is None: skipped += 1; continue
        keep.append(pid); gold0.append(int(ch['gold']['P0']))
    gold = torch.tensor(gold0)
    d = dict(paper_id=np.array(keep), gold0=np.array(gold0), conds=np.array(CONDS))
    cand, clp, gen, glp, grank, glp0 = [], [], [], [], [], []
    bs = 25 if not C.tiny else 4
    for c in CONDS:
        prom = [list(C.layout(pid, c)['ids']) for pid in keep]
        parts = [two_stage(C, prom[s:s + bs]) for s in range(0, len(prom), bs)]
        cand.append(np.concatenate([p[0] for p in parts])); clp.append(np.concatenate([p[1] for p in parts]))
        gen.append(np.concatenate([p[2] for p in parts])); glp.append(np.concatenate([p[3] for p in parts]))
        rk, lp = [], []
        for s, p in zip(range(0, len(prom), bs), parts):
            g = gold[s:s + bs].to(p[4].device); gv = p[4].gather(-1, g[:, None])
            rk.append(((p[4] > gv).sum(-1) + 1).cpu().numpy()); lp.append((gv[:, 0] - torch.logsumexp(p[4], -1)).cpu().numpy())
        grank.append(np.concatenate(rk)); glp0.append(np.concatenate(lp))
    d.update(cand=np.stack(cand, 1), cand_lp=np.stack(clp, 1).astype(np.float32), gen=np.stack(gen, 1),
             gen_lp=np.stack(glp, 1).astype(np.float32), gold_rank=np.stack(grank, 1), gold_lp=np.stack(glp0, 1).astype(np.float32))
    # ---- checks (WARN only): batch-1 plain greedy (a16 generate) and batch-1 argmax vs the batched cached run, first 2 papers
    ck = dict(n_papers=len(keep), skipped=skipped, distinct10=float(np.mean([len(set(r)) == K for r in d['cand'].reshape(-1, K)])))
    eq_name, eq_tok, eq_arg = [], [], []
    for i, pid in enumerate(keep[:2]):
        pr = list(C.layout(pid, 'true')['ids'])
        ids, _, _ = M.generate(C.model._hf_model, tok, [pr], torch, bs=1, max_new=NTOK)[0]
        mine = [int(d['cand'][i, 0, 0])] + [int(t) for t in d['gen'][i, 0, 0]]
        ids = list(ids) + [M.EOS[0]] * (NTOK - len(ids))
        eq_tok.append(ids[:NTOK] == mine)
        eq_name.append(name_of(tok, ids[:NTOK], np.zeros(NTOK))[0] == name_of(tok, mine, np.zeros(NTOK))[0])
        lg1 = A.final_logits(C, pr, [len(pr) - 1])[0, 0]; eq_arg.append(int(lg1.argmax()) == int(d['cand'][i, 0, 0]))
    ck.update(single_tok_equal=float(np.mean(eq_tok)) if eq_tok else None, single_name_equal=float(np.mean(eq_name)) if eq_name else None,
              single_argmax_equal=float(np.mean(eq_arg)) if eq_arg else None,
              gold_in_top10_true=float((d['gold_rank'][:, 0] <= K).mean()) if len(keep) else None)
    for kk in ('single_name_equal', 'single_argmax_equal'):
        if ck[kk] is not None and ck[kk] < 1: log(f'WARN check {kk} = {ck[kk]} (threshold 1; bf16 batch numerics)')
    if ck['distinct10'] < 1: log('WARN check: candidates not distinct', ck['distinct10'])
    return d, dict(check=ck, script_sha256=sha(__file__), rules_sha256=check_rules(), sample_sha256=sha(A41.sample_path()), shard=k,
                   exploratory=True)


def out_path(k): return P['out'] / f'shard_{k:03d}.npz'


def work(a, tiny=False):
    check_rules(); units = A.parse_shards(None if a.shards == 'all' else a.shards.replace('_', ','), n_shards())
    t0 = time.monotonic()
    miss, C = A.work(units, out_path, compute, max_minutes=a.max_minutes, tiny=tiny, tag='twostage')
    log('TIMING total_s', round(time.monotonic() - t0, 1), 'units', len(units), 'missing', miss)
    return miss


def precheck(a=None):
    check_rules(); s = A41.load_sample(); m = s[~s.parity]; C = A.make_ctx(tiny=True); G = gb()
    bad = []; L = {c: [] for c in CONDS}; same_tail = []
    for pid in m.paper_id:
        if G.chain(C, pid, 'true') is None: bad.append(pid); continue
        for c in CONDS: L[c].append(len(C.layout(pid, c)['ids']))
        same_tail.append(C.tok.decode(C.layout(pid, 'true')['ids'][-3:]) == C.tok.decode(C.layout(pid, 'false_0')['ids'][-3:]))
    t = C.tok.decode(C.layout(m.paper_id.iloc[0], 'true')['ids'])
    rep = dict(n=len(m), groups=m.group.value_counts().to_dict(), shards=n_shards(), chain_none=len(bad),
               len_true_mean=float(np.mean(L['true'])), len_false0_mean=float(np.mean(L['false_0'])), len_max=int(max(max(v) for v in L.values())),
               prompt_tail_same=float(np.mean(same_tail)), example_tail=repr(t[-80:]), ends_with_authors=t.endswith('\nAuthors:'))
    for k_, v in rep.items(): log('precheck', k_, v)
    # name_of / hits unit tests on hand-made strings (real tokenizer)
    tok = C.tok; tests = [(' John A. Smith, Mary Jones', 'John A. Smith'), (' J. Smith and K. Lee', 'J. Smith'), ('\n Smith J; Lee K', 'Smith J'),
                          (',', ''), (' Wei Zhang\nAbstract', 'Wei Zhang')]
    for txt, want in tests:
        ids = tok.encode(txt)[:NTOK]; ids = ids + [151643] * (NTOK - len(ids))
        nm, sc, st = name_of(tok, ids, np.full(NTOK, -1.0)); log('unit name_of', repr(txt), '->', repr(nm), sc, st, 'OK' if nm == want else 'WARN mismatch')
    for ta, nm, want in (('John A. Smith', 'J. Smith', (True, True)), ('John A. Smith', 'Smith J', (True, True)), ('John Smith', 'Mary Smith', (False, True)),
                         ('John Smith', 'J. Smyth', (False, False))):
        r = hits(ta, nm); log('unit hits', ta, '|', nm, r, 'OK' if r == want else 'WARN mismatch')
    P['out'].mkdir(parents=True, exist_ok=True); (P['out'] / 'precheck.json').write_text(json.dumps(rep, indent=1, default=str)); log('PRECHECK DONE')


def tiny(a):
    root = Path(a.root); P['out'] = root / 'raw'; P['sum'] = root / 'summary'; TINY['npap'] = a.npap
    class X: pass
    w = X(); w.shards = '0,1'; w.max_minutes = a.max_minutes
    miss = work(w, tiny=True)
    n_before = len(list(P['out'].glob('shard_*.npz'))); w.shards = '0'; work(w, tiny=True)
    log('tiny skip-if-done: files before/after', n_before, len(list(P['out'].glob('shard_*.npz'))))
    import twostage_analyze as TA
    TA.analyze(P['out'], P['sum'], tiny=True); log('TINY DONE', 'missing', miss)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--shards', default='0')
    ap.add_argument('--max-minutes', type=float, default=50); ap.add_argument('--root'); ap.add_argument('--npap', type=int, default=4)
    a = ap.parse_args()
    if a.cmd == 'precheck': precheck(a)
    elif a.cmd == 'work': work(a)
    elif a.cmd == 'remaining': check_rules(); print('missing', [k for k in range(n_shards()) if not out_path(k).exists()])
    elif a.cmd == 'tiny': tiny(a)
    else: raise SystemExit('unknown command')


if __name__ == '__main__':
    main()
