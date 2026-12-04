"""Stage 13 p0why-probe step 2 (EXPLORATORY, post hoc, not pre-registered; new file 2026-12-02).

Dump the residual stream (block-l output, fp16) at P0 and PS for layers L44-L63 on the a18b 600-paper sample (24 shards x 25),
conditions true / false_0 / delete, using genbattery.py's chain construction (imported, not edited). Output:
  raw/p0ps_resid/shard_XXX.npz : paper_id [n], resid [n, 3 cond, 2 pos (P0, PS), 20 layers (44..63), d] fp16,
                                 gold_logit / rank_final [n, 3, 2], a1 (json token ids), sfi, pos [n, 3, 2]
Self-checks (WARN only): final logit/rank at P0/PS vs the stored G1 (raw/genbattery/g1) values; unembed(stored L63 fp16) vs the
live final logits. Only code crashes exit non-zero. Reading rules for the probe analysis (written before any data):
  381_stage13/summary_p0why/probe_rules_written_before_data.md
  python p0ps_resid.py run --shards all [--max-minutes 40]       (real model)
  P0PS_ROOT=DIR python p0ps_resid.py tiny --shards all --npap 5   (random tiny model, CPU)
"""
import argparse, json, os, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A
import genbattery as G

ROOT = Path(os.environ.get('P0PS_ROOT', A.R13 / 'raw/p0ps_resid'))
LAYERS = list(range(44, 64)); CONDS = ['true', 'false_0', 'delete']; PP = ['P0', 'PS']; NPAP = None


def log(*x): A.log('p0ps_resid', *x)


def setup(C):
    if getattr(C, '_p0ps', False): return
    C.prompts['delete'] = C.s10.condition_prompts(A.R10, C.papers, 'delete')[0]   # same as genbattery.setup, without the lens
    C._p0ps = True
    C.g1ref = {}
    if not C.tiny:
        for f in sorted((A.R13 / 'raw/genbattery/g1').glob('shard_*.npz')):
            z = np.load(f)
            for i, p in enumerate(z['paper_id']):
                C.g1ref[p] = {c: (z[f'{c}__gold_logit'][i, :2], z[f'{c}__rank_final'][i, :2]) for c in CONDS}


def compute(C, u):
    setup(C); torch = C.torch; m = C.model
    pids = G.papers_of('g1', u)
    if NPAP: pids = pids[:NPAP]
    R, GL, RK, POSA, A1, SFI, keep = [], [], [], [], [], [], []
    chk = dict(dlogit=[], dlog10rank=[], l63_dlogit=[]); skipped = 0
    for pid in pids:
        chs = {c: G.chain(C, pid, c) for c in CONDS}
        if any(v is None for v in chs.values()): skipped += 1; continue
        rr, gg, kk, pp = [], [], [], []
        for c in CONDS:
            ch = chs[c]; P = [ch['pos'][q] for q in PP]
            gold = torch.tensor([ch['gold'][q] for q in PP], device=m.input_device)
            lg, acts = A.final_logits(C, ch['ids'], P, record_layers=LAYERS)
            lg = lg[0]
            gv = lg.gather(-1, gold.to(lg.device)[:, None])[:, 0]
            rk = ((lg > gv[:, None]).sum(-1) + 1).cpu().numpy().astype(np.float64)
            H = torch.stack([acts[l][0, torch.tensor(P, device=acts[l].device)].float().cpu() for l in LAYERS], 1)   # [2, nL, d]
            acts = None
            # check: unembed of the stored fp16 L63 residual reproduces the live final logit of the gold token
            lg2 = m.unembed(H[:, -1].half().float().to(m._lm_head.weight.device)).float()
            chk['l63_dlogit'] += list(np.abs(lg2.gather(-1, gold.to(lg2.device)[:, None])[:, 0].cpu().numpy() - gv.cpu().numpy()))
            if pid in C.g1ref:
                g0, r0 = C.g1ref[pid][c]
                chk['dlogit'] += list(np.abs(gv.cpu().numpy() - g0)); chk['dlog10rank'] += list(np.abs(np.log10(rk) - np.log10(r0)))
            rr.append(H.half().numpy()); gg.append(gv.cpu().numpy()); kk.append(rk); pp.append(P)
        ch = chs['true']
        R.append(np.stack(rr)); GL.append(np.stack(gg)); RK.append(np.stack(kk)); POSA.append(np.array(pp))
        A1.append(json.dumps(ch['a1'])); SFI.append(ch['sfi']); keep.append(pid)
    d = dict(paper_id=np.array(keep), resid=np.stack(R), gold_logit=np.stack(GL).astype(np.float32), rank_final=np.stack(RK),
             pos=np.stack(POSA), a1=np.array(A1), sfi=np.array(SFI), layers=np.array(LAYERS), conds=np.array(CONDS), positions=np.array(PP))
    ck = dict(n_papers=len(keep), skipped=skipped)
    x = np.array(chk['l63_dlogit']); ck['l63_fp16_dlogit_max'] = float(x.max()) if len(x) else None
    if len(x) and x.max() > 0.5: log('WARN unembed(fp16 L63) vs live final logit', x.max())
    if chk['dlogit']:
        a = np.array(chk['dlogit']); b = np.array(chk['dlog10rank'])
        ck.update(g1_n=len(a), g1_dlogit_max=float(a.max()), g1_dlogit_share_le_0p5=float((a <= 0.5).mean()),
                  g1_rank_exact=float((b == 0).mean()), g1_mean_abs_dlog10rank=float(b.mean()))
        # bf16: |logit| 32-64 -> spacing 0.25; tolerance 0.5 (2 units) on >= 95% of rows, rank mean |dlog10| <= 0.05 (WARN only)
        if (a <= 0.5).mean() < 0.95 or b.mean() > 0.05: log('WARN parity vs G1', json.dumps(ck))
    elif not C.tiny: log('WARN no G1 reference rows for shard', u)
    return d, dict(check=ck, exploratory=True)


def main():
    global NPAP
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--shards', default='all')
    ap.add_argument('--max-minutes', type=float, default=40); ap.add_argument('--npap', type=int)
    a = ap.parse_args()
    tiny = a.cmd == 'tiny'
    if tiny: assert 'P0PS_ROOT' in os.environ, 'tiny needs P0PS_ROOT'
    NPAP = a.npap
    units = A.parse_shards(None if a.shards == 'all' else a.shards, G.NSH)
    t0 = time.monotonic()
    miss, C = A.work(units, lambda k: ROOT / f'shard_{k:03d}.npz', compute, max_minutes=a.max_minutes, tiny=tiny, tag='p0ps')
    log('TIMING total_s', round(time.monotonic() - t0, 1), 'missing', miss)


if __name__ == '__main__':
    main()
