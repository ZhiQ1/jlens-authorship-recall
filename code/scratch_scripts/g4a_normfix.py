"""Re-check G4a (DLA L50-63, TS = true - false_0) with the final-norm scale fixed at the true run (new file 2026-12-02)."""
import sys; from pathlib import Path; import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A, genbattery_analyze as G
X = G.Ctx(); d = G.load('g1'); pids = d['paper_id']; tg = G.grp_mask(X, pids, 'target')
rt = d['true__rms'].astype(float); rf = d['false_0__rms'].astype(float); out = []
for comp in ['mlp', 'attn', 'both']:
    for pi, p in enumerate(['P0', 'PS']):
        def s(c): 
            if comp == 'both': return d[f'{c}__dla_mlp'][:, 50:64, pi].astype(float).sum(1) + d[f'{c}__dla_attn'][:, 50:64, pi].astype(float).sum(1)
            return d[f'{c}__dla_{comp}'][:, 50:64, pi].astype(float).sum(1)
        T, F = s('true'), s('false_0')
        for nm, v in [('own-norm', T - F), ('fixed', T - F / rf[:, pi] * rt[:, pi])]:
            e, b = X.B.mean(pids[tg], v[tg]); lo, hi = A.Boot.ci(b); out.append(f'{comp} {p} {nm}: {e:+.3f} [{lo:+.3f}, {hi:+.3f}]')
print('\n'.join(out))
with open(A.R13 / 'summary_genbattery/g4a_normfix.md', 'w') as f:
    f.write('# G4a re-check: L50–63 DLA TS (target), own-norm vs final-norm fixed at the true run (2026-12-02)\n\n' + '\n'.join('- ' + l for l in out) + '\n')
