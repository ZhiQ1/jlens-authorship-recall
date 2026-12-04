"""Addendum 39, deviation D39-1 (secondary sensitivity): 'strict head' parsing of the S1/S2 answers, CPU only, from stored text.
Primary results stay those of a39_surname_first.py analyze. Writes summary_a39/strict_head.md + strict_head.csv.
Usage: python a39_strict_head.py [--root RAW] [--out DIR]
"""
import argparse, glob, json, re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a39_surname_first as Z
A = Z.A


def strict_head(full):
    h = Z.head_of(full).strip().lstrip('"“').strip()
    m = re.search(r'(?<=[A-Za-z]{2})\.', h)
    if m: h = h[:m.start()]
    q = re.search(r'["”“]', h)
    if q: h = h[:q.start()]
    return h.strip()


def strict_ok(h, name):
    M = Z.a16(); w = M.words(h); tw = M.words(name)
    if not w or not tw: return False
    return w[0] == tw[-1] or (len(w) <= 3 and w[-1] == tw[-1])


def main():
    import pandas as pd
    ap = argparse.ArgumentParser(); ap.add_argument('--root'); ap.add_argument('--out'); a = ap.parse_args()
    root = Path(a.root) if a.root else Z.OUT; out = Path(a.out) if a.out else Z.SUM; out.mkdir(parents=True, exist_ok=True)
    assert strict_head(' "Maier". The second author\'s surname is "von Luxburg"') == 'Maier'
    assert strict_head('Chen et al., 2004)') == 'Chen' and strict_head(' K. Smith.') == 'K. Smith'
    assert strict_ok('Maier', 'U. von Maier') and not strict_ok('Hagoort. The second author s surname is also Smith', 'J. Smith')
    s = Z.load_sample(); main_ = s[~s.parity]
    g = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(root / 'gen/shard_*.parquet'))) if not f.endswith('_099.parquet')], ignore_index=True)
    main_ = main_[main_.paper_id.isin(g.paper_id)]; pids = main_.paper_id.to_numpy(); isA = (main_.grp == 'A').to_numpy()
    X = Z.a16(); P = X.Data().papers if False else None
    import pandas as pd
    papers = pd.read_parquet(A.R10 / 'cohort/papers.parquet', columns=['paper_id', 'authors']).set_index('paper_id').authors
    first = lambda pid: X.authors_of(papers[pid])[0]
    ctrl = main_.set_index('paper_id').ctrl_paper_id
    sg = g[g.fmt != 'F0'].copy()
    sg['sh'] = sg.full_text.map(strict_head)
    sg['ys'] = [strict_ok(h, first(p)) for h, p in zip(sg.sh, sg.paper_id)]
    sg['cs'] = [strict_ok(h, first(ctrl[p])) for h, p in zip(sg.sh, sg.paper_id)]
    def wide(df, fmt, tc, col): return df[(df.fmt == fmt) & (df.title_cond == tc)].set_index('paper_id')[col].astype(float).reindex(pids).to_numpy()
    yF0, cF0 = wide(g, 'F0', 'true', 'y'), wide(g, 'F0', 'true', 'c')
    B = A.Boot(nb=Z.NB, seed=39); L = ['# Addendum 39 — D39-1 strict-head sensitivity (SECONDARY; primary = locked head rule)', '']
    rows = []
    def add(n, e, b):
        c = A.Boot.ci(b); rows.append(dict(quantity=n, estimate=e, lo=c[0], hi=c[1])); L.append(f'- {n}: {e:+.3f} [{c[0]:+.3f}, {c[1]:+.3f}]')
    for S in ('S1', 'S2'):
        d = (wide(sg, S, 'true', 'ys') - wide(sg, S, 'true', 'cs')) - (yF0 - cF0)
        add(f'{S} strict Delta_fmt (target)', *B.mean(pids[isA], d[isA])); add(f'{S} strict DiD T-C', *B.tc(pids, d)[:2])
        for tc in Z.GEN_CONDS:
            for G, sel in (('A', isA), ('B', ~isA)):
                y = wide(sg, S, tc, 'ys'); prim = wide(sg, S, tc, 'y')
                L.append(f'  - {S} {tc} group {G}: strict {np.nanmean(y[sel]):.3f} vs locked {np.nanmean(prim[sel]):.3f}; agreement {np.nanmean((y == prim)[sel]):.3f}')
    pd.DataFrame(rows).to_csv(out / 'strict_head.csv', index=False); (out / 'strict_head.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
