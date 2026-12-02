"""Stage 13 first-token analysis (EXPLORATORY, post hoc, not pre-registered; new file 2026-12-02).

Question: at the FIRST generated name token (the position that predicts the first author's first name token, i.e. the
last prompt token ':' after "Authors"), is the true token retrieved but not ranked first?

GPU forward (prompt only, no name tokens): every cohort paper (9,108) x conditions true / delete / false_0.
Readout = Stage 10/11 'final' (block-63 output -> model.unembed), bf16 model, logits upcast to fp32.
Saved per (paper, condition): top-2000 ids + logits, logits at the candidate set C (all distinct first tokens of all
cohort author names, data-driven), gold id (first author's first token), gold logit, full-vocab gold rank (1 + # strictly
greater, Stage 10 rule), logsumexp over the full vocab.

Batches contain prompts of identical length only (no padding, no attention mask), so each row is an ordinary forward.
Self-check (WARN only): gold rank vs stored Stage 10 ranks (391_groups/summary_decode_gap_20261114/paper_first_token.parquet).

Commands
  run   [--shards S] [--max-minutes M]   GPU (or --tiny: random 64-layer Qwen-shaped model on CPU, temp root)
  remaining
"""
import argparse, json, os, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A

J = Path('/scratch/zhang.zhiqi2/jlens')
ROOT = Path(os.environ.get('FT_ROOT', J / '381_stage13/raw/firsttoken'))
CONDS = ['true', 'delete', 'false_0']
NSH = 6; TOPK = 2000; BMAX = 32


def log(*x): A.log('firsttoken', *x)


def inputs():
    import pandas as pd
    R = A.R10 / 'cohort'
    P = pd.read_parquet(R / 'papers.parquet', columns=['paper_id', 'prompt_ids']).reset_index(drop=True)
    pr = pd.read_parquet(R / 'conditions/prompts.parquet', columns=['paper_id', 'condition', 'prompt_ids'])
    nt = pd.read_parquet(R / 'name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'token_id'])
    f = nt[nt.token_index == 0]
    cand = np.array(sorted(f.token_id.unique()), dtype=np.int64)
    gold = f[f.author_index == 0].set_index('paper_id').token_id.to_dict()
    ids = {'true': dict(zip(P.paper_id, P.prompt_ids.map(json.loads)))}
    for c in CONDS[1:]:
        q = pr[pr.condition == c]; ids[c] = dict(zip(q.paper_id, q.prompt_ids.map(json.loads)))
    return list(P.paper_id), ids, gold, cand


def shard_papers(pids, k): return [p for i, p in enumerate(pids) if i % NSH == k]


def out_path(k): return ROOT / f'shard_{k:03d}.npz'


def forward_last(C, seqs):
    """seqs: list of equal-length id lists -> fp32 logits [B, V] at the last position (final readout)."""
    torch = C.torch; model = C.model
    from jlens.hooks import ActivationRecorder
    x = torch.tensor(seqs, device=model.input_device)
    with torch.inference_mode(), ActivationRecorder(model.layers, at=[63]) as rec:
        model.forward(x)
        h = rec.activations[63][:, -1]
        lg = model.unembed(h.float()).float()
    return lg


def compute(C, k, IN):
    torch = C.torch
    pids_all, ids, gold, cand = IN
    pids = shard_papers(pids_all, k)
    if C.tiny: pids = pids[:12]
    candt = torch.tensor(cand)
    rows = []  # (pid, cond, seq)
    for c in CONDS:
        for p in pids: rows.append((p, c, ids[c][p]))
    order = {}
    for i, (p, c, s) in enumerate(rows): order.setdefault(len(s), []).append(i)
    n = len(rows); kk = TOPK if not C.tiny else 50
    top_i = np.zeros((n, kk), np.int32); top_v = np.zeros((n, kk), np.float32); cv = np.zeros((n, len(cand)), np.float32)
    g_id = np.zeros(n, np.int64); g_v = np.zeros(n, np.float32); g_r = np.zeros(n, np.int64); lse = np.zeros(n, np.float32)
    nb = 0
    for L, idx in sorted(order.items()):
        for b0 in range(0, len(idx), BMAX):
            bi = idx[b0:b0 + BMAX]
            lg = forward_last(C, [rows[i][2] for i in bi]); nb += 1
            gt = torch.tensor([gold[rows[i][0]] for i in bi], device=lg.device)
            gv = lg.gather(-1, gt[:, None])[:, 0]
            rk = (lg > gv[:, None]).sum(-1) + 1
            tv, ti = torch.topk(lg, kk, dim=-1)
            top_i[bi] = ti.int().cpu().numpy(); top_v[bi] = tv.cpu().numpy()
            cv[bi] = lg[:, candt.to(lg.device)].cpu().numpy()
            g_id[bi] = gt.cpu().numpy(); g_v[bi] = gv.cpu().numpy(); g_r[bi] = rk.cpu().numpy()
            lse[bi] = torch.logsumexp(lg, -1).cpu().numpy()
    # in-job self-checks (WARN only)
    chk = {}
    pos = {int(t): j for j, t in enumerate(cand)}
    ok_c = np.array([abs(cv[i, pos[int(g_id[i])]] - g_v[i]) < 1e-6 for i in range(n)])
    chk['gold_in_C_logit_equal'] = float(ok_c.mean())
    chk['top1_ge_gold'] = float((top_v[:, 0] >= g_v - 1e-6).mean())
    chk['rank1_iff_top1_is_gold_or_tie'] = float(((g_r == 1) == (top_v[:, 0] <= g_v + 1e-6)).mean())
    chk['n_batches'] = nb; chk['n_rows'] = n
    try:
        import pandas as pd
        ref = pd.read_parquet(J / '391_groups/summary_decode_gap_20261114/paper_first_token.parquet')
        m = {'true': 'rank_true', 'delete': 'rank_delete', 'false_0': 'rank_false_0'}
        ex, dl = [], []
        for i, (p, c, s) in enumerate(rows):
            if p in ref.index:
                r0 = int(ref.at[p, m[c]]); ex.append(r0 == g_r[i]); dl.append(abs(np.log10(r0) - np.log10(g_r[i])))
        if ex:
            chk['parity_exact_share'] = float(np.mean(ex)); chk['parity_median_abs_dlog10'] = float(np.median(dl))
            chk['parity_mean_abs_dlog10'] = float(np.mean(dl)); chk['parity_n'] = len(ex)
            if not C.tiny and (np.mean(ex) < 0.75 or np.mean(dl) > 0.05): log('WARN parity below threshold', chk)
    except Exception as e:
        chk['parity_error'] = repr(e); log('WARN parity check failed', repr(e))
    for kx in ('gold_in_C_logit_equal', 'top1_ge_gold'):
        if chk[kx] < 0.999: log('WARN self-check', kx, chk[kx])
    d = dict(paper_id=np.array([r[0] for r in rows]), cond=np.array([r[1] for r in rows]), top_ids=top_i, top_logits=top_v,
             cand_logits=cv, cand_ids=cand, gold_id=g_id, gold_logit=g_v, gold_rank=g_r, lse=lse)
    return d, dict(check=chk, conds=CONDS, topk=kk, exploratory=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--shards', default='all')
    ap.add_argument('--max-minutes', type=float, default=50); ap.add_argument('--tiny', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'remaining':
        print('missing', [k for k in range(NSH) if not out_path(k).exists()]); return
    if a.tiny:
        assert 'FT_ROOT' in os.environ, 'tiny run needs FT_ROOT (temp root)'
    IN = inputs(); log('papers', len(IN[0]), '|C|', len(IN[3]))
    ks = A.parse_shards(None if a.shards == 'all' else a.shards.replace('_', ','), NSH)
    miss, _ = A.work(ks, out_path, lambda C, k: compute(C, k, IN), max_minutes=a.max_minutes, tiny=a.tiny, tag='firsttoken')
    sys.exit(0)


if __name__ == '__main__':
    main()
