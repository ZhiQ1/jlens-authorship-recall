"""Step 1a re-check with the final-norm scale held at the true run's value (new file 2026-12-02, after step 3 caveat)."""
import sys; from pathlib import Path; import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A, genbattery_analyze as G
X = G.Ctx(); d = G.load('g1'); pids = d['paper_id']; tg = G.grp_mask(X, pids, 'target'); ct = G.grp_mask(X, pids, 'control')
L = list(range(56, 64)); out = []
rt = d['true__rms'].astype(float); rf = d['false_0__rms'].astype(float)       # [n,3]
for pi, p in enumerate(['P0', 'PS']):
    T = d['true__dla_mlp'][:, L, pi].astype(float).sum(1); F = d['false_0__dla_mlp'][:, L, pi].astype(float).sum(1)
    own = T - F
    fixed = T - F / rf[:, pi] * rt[:, pi]          # false_0 MLP output scored with the true run's norm
    for nm, v in [('own-norm (step 1a)', own), ('fixed true-run norm', fixed)]:
        for g, m in [('target', tg), ('control', ct)]:
            e, b = X.B.mean(pids[m], v[m]); lo, hi = A.Boot.ci(b); out.append(f'{p} {nm} {g}: {e:+.3f} [{lo:+.3f}, {hi:+.3f}]')
    print('rms ratio false/true', p, np.median(rf[tg, pi] / rt[tg, pi]))
num = lambda pi: d['true__dla_mlp'][:, L, pi].astype(float).sum(1) - d['false_0__dla_mlp'][:, L, pi].astype(float).sum(1) / rf[:, pi] * rt[:, pi]
e, b = X.B.ratio(pids[tg], num(0)[tg], num(1)[tg]); lo, hi = A.Boot.ci(b); out.append(f'ratio P0/PS fixed norm (target): {e:.2f} [{lo:.2f}, {hi:.2f}]')
txt = '\n'.join(out); print(txt)
with open(A.R13 / 'summary_p0why/step1_report.md', 'a') as f:
    f.write('\n\n## 1a re-check with final-norm scale fixed at the true run (added after the step 3 caveat)\n' + '\n'.join('- ' + l for l in out) + '\n')
