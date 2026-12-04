"""Symmetric selection control for step 1b (new file 2026-12-02): writers chosen at P0 (by P0 TS-DLA), activation ratio PS/P0.
If this ratio is also well below 1, the 0.43 is partly selection (regression to the mean) + position-specific neuron sets."""
import sys; from pathlib import Path; import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A, genbattery_analyze as G
X = G.Ctx(); d = G.load('g1'); pids = d['paper_id']; tg = G.grp_mask(X, pids, 'target')
At = d['true__neu_act'].astype(np.float32); Dt = d['true__neu_dla'].astype(np.float32); Df = d['false_0__neu_dla'].astype(np.float32)
def topk(x, k=200): return np.argpartition(-x, k, axis=-1)[..., :k]
n = len(pids); out = {}
for sel, oth, nm in [(0, 1, 'writers@P0: |a| PS/P0'), (1, 0, 'writers@PS: |a| P0/PS')]:
    num = np.zeros(n); den = np.zeros(n)
    for li in range(5):
        w = topk(Dt[:, li, sel] - Df[:, li, sel])
        num += np.take_along_axis(np.abs(At[:, li, oth]), w, -1).mean(-1); den += np.take_along_axis(np.abs(At[:, li, sel]), w, -1).mean(-1)
    e, b = X.B.ratio(pids[tg], num[tg], den[tg]); lo, hi = A.Boot.ci(b); out[nm] = (e, lo, hi); print(nm, f'{e:.2f} [{lo:.2f}, {hi:.2f}]')
# split-half (by paper-independent neuron selection): select writers on false_0 runs, evaluate true-run activation
with open(A.R13 / 'summary_p0why/step1_report.md', 'a') as f:
    f.write('\n\n## 1b symmetric selection control (added after seeing 1b; not in the pre-written rules)\n')
    for k, (e, lo, hi) in out.items(): f.write(f'- {k}: {e:.2f} [{lo:.2f}, {hi:.2f}]\n')
