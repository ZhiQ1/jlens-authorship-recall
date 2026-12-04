"""EXPLORATORY report for midband_writeout.py output (new file 2026-12-03): applies the pre-written reading rules literally,
writes report.md and figures.   python midband_report.py [--dir DIR]"""
import argparse, json
from pathlib import Path
import numpy as np, pandas as pd

GREY = '#8a8f98'; CATS = ['name', 'initial', 'format', 'other']; LAY = list(range(50, 63))
COL = {'name': '#d9480f', 'initial': '#2a6fdb', 'format': '#2b8a3e', 'other': '#868e96', 'name+initial': '#7048e8'}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--dir', default='/scratch/zhang.zhiqi2/jlens/381_stage13/summary_midband'); a = ap.parse_args()
    d = Path(a.dir); S = pd.read_csv(d / 'stats.csv'); S['unit'] = S.unit.astype(str); M = json.loads((d / 'meta.json').read_text())
    CM = np.load(d / 'cosine_matrix.npz')['CM']; TT = json.loads((d / 'top_tokens.json').read_text())
    br = M['base_random']; brNI = br['name'] + br['initial']

    def g(q, u, p, c, grp='target'):
        r = S[(S.quantity == q) & (S.unit == str(u)) & (S.pos == p) & (S.cond == c) & (S.group == grp)]
        assert len(r) == 1, (q, u, p, c, grp, len(r)); r = r.iloc[0]; return r.est, r.lo, r.hi
    TC = 'target−control (within bins)'
    f = lambda t: f'{t[0]:+.3f} [{t[1]:+.3f}, {t[2]:+.3f}]'
    fs = lambda t: f'{t[0]:.3f} [{t[1]:.3f}, {t[2]:.3f}]'
    inc0 = lambda t: t[1] <= 0 <= t[2]
    # ---------------- rules
    R = {}
    for p in ('PS', 'P0'):
        ni = g('share_name+initial', 'A', p, 'true'); fm = g('share_format', 'A', p, 'true')
        F1 = ni[0] >= 2 * brNI or fm[0] >= 2 * br['format']
        dif = {f'{k} true−{c}': g(f'share_{k}_diff_true_minus_{c}', 'A', p, 'true')[0] for k in ('name', 'initial', 'format') for c in ('false_0', 'delete')}
        tcs = {k: g(q, 'A', p, 'true', TC) for k, q in (('name+initial', 'share_name+initial'), ('format', 'share_format'))}
        F2 = all(abs(v) < 0.05 for v in dif.values()) and all(abs(t[0]) < 0.05 or inc0(t) for t in tcs.values())
        gp = g('gold_push', 'A', p, 'delta'); gptc = g('gold_push', 'A', p, 'delta', TC)
        F3 = inc0(gp) or abs(gp[0]) < 0.5
        L1 = gp[1] > 0 and gp[0] >= 0.5; L2 = gptc[1] > 0
        dni = g('share_name+initial', 'A', p, 'delta'); ndp = g('name_dir_proj', 'A', p, 'delta')
        L3 = dni[0] >= 1.5 * brNI or ndp[1] > 0
        R[p] = dict(F1=F1, F2=F2, F3=F3, L1=L1, L2=L2, L3=L3, ni=ni, fm=fm, dif=dif, tcs=tcs, gp=gp, gptc=gptc, dni=dni, ndp=ndp)
    def reading(r, L1any):
        fmt = r['F1'] and r['F2'] and r['F3']; look = r['L1'] and r['L3']
        if r['F1'] and r['F2'] and r['L1']: return 'both: format-type write plus a title-specific component'
        if fmt: return 'H-format supported'
        if look and r['L2']: return 'H-lookup supported'
        if look: return 'lookup-like, weak (title-specific but not recognition-specific)'
        if not r['F1'] and not L1any: return 'H-other supported'
        return 'not determined by these rules'
    L1any = R['PS']['L1'] or R['P0']['L1']
    for p in R: R[p]['reading'] = reading(R[p], L1any)
    O = {}
    for p in ('PS', 'P0'):
        O[p] = {grp: g('cos_DA_DB_same_minus_cross', 'A·B', p, 'delta', grp) for grp in ('all', 'target', 'control', TC)}
        O[p]['same'] = g('cos_DA_DB_same', 'A·B', p, 'delta', 'all'); O[p]['cross'] = g('cos_DA_DB_cross', 'A·B', p, 'delta', 'all')
        O[p]['Oplus'] = O[p]['all'][1] > 0
    gpu = L1any and any(O[p]['Oplus'] for p in O)
    # ---------------- figures
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    conds = [('true', 'true-title write w_l'), ('false_0', 'false_0 write'), ('delete', 'deleted-title write'), ('delta', 'title-specific Δ = true − false_0')]
    fig, ax = plt.subplots(2, 4, figsize=(19, 8.4), sharey=True)
    for i, p in enumerate(('P0', 'PS')):
        for j, (c, tl) in enumerate(conds):
            x = ax[i, j]; x.axvspan(51.5, 56.5, color='#fff4e6', zorder=0); x.axvspan(56.5, 61.5, color='#e7f5ff', zorder=0)
            for k in ('name+initial', 'format', 'other'):
                for grp, ls in (('target', '-'), ('control', '--')):
                    r = S[(S.quantity == f'share_{k}') & (S.pos == p) & (S.cond == c) & (S.group == grp) & S.unit.isin([str(l) for l in LAY])].copy()
                    r['l'] = r.unit.astype(int); r = r.sort_values('l')
                    if grp == 'target': x.fill_between(r.l, r.lo, r.hi, color=COL[k], alpha=0.15, lw=0)
                    x.plot(r.l, r.est, ls, color=COL[k], lw=1.6, marker='o' if grp == 'target' else None, ms=3)
                    if grp == 'target': x.annotate(k, (r.l.iloc[-1], r.est.iloc[-1]), xytext=(4, 0), textcoords='offset points', color=COL[k], fontsize=8, va='center')
                b = brNI if k == 'name+initial' else br[k]; x.axhline(b, color=COL[k], lw=0.7, ls=':')
            x.text(54, 0.97, 'A L52–56', ha='center', fontsize=8, color='#d9480f'); x.text(59, 0.97, 'B L57–61', ha='center', fontsize=8, color='#1971c2')
            x.set_title(f'{p}: {tl}', fontsize=10); x.set_ylim(0, 1); x.spines[['top', 'right']].set_visible(False)
            if j == 0: x.set_ylabel('share of top-50 tokens')
            if i == 1: x.set_xlabel('layer l (block write, attn+MLP)')
    fig.suptitle('What the block writes L50–L62 project onto: token categories among the top-50 (solid target ±95% CI, dashed control, dotted = random-direction baseline)', fontsize=11)
    fig.text(0.5, -0.01, r'$\mathrm{share}_k=\frac{1}{50}\#\{t\in\mathrm{top50}(\mathrm{rms}^{true}\,(\gamma\odot(h_l-h_{l-1}))W_U^\top): \mathrm{cat}(t)=k\}$', ha='center', color=GREY, fontsize=11)
    fig.text(0.5, -0.045, rf'$n={M["n_target"]}$ target, ${M["n_control"]}$ control papers; author-team bootstrap {M["nb"]}', ha='center', color=GREY, fontsize=11)
    fig.text(0.5, -0.08, 'share far above the dotted line: this layer writes mostly that kind of token', ha='center', color=GREY, fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.96)); fig.savefig(d / 'fig_category_shares.png', dpi=140, bbox_inches='tight'); plt.close(fig)
    fig, ax = plt.subplots(2, 3, figsize=(15, 9.4))
    for i, p in enumerate(('P0', 'PS')):
        for j, (si, gi, tl) in enumerate(((0, 0, 'same paper'), (1, 0, 'cross paper (baseline)'), (None, None, 'same − cross'))):
            m = CM[i, 0, 0] - CM[i, 1, 0] if si is None else CM[i, si, gi]
            x = ax[i, j]; im = x.imshow(m, cmap='RdBu_r', vmin=-1, vmax=1, origin='lower')
            for a_ in range(len(LAY)):
                for b_ in range(len(LAY)): x.text(b_, a_, f'{m[a_, b_]:.2f}', ha='center', va='center', fontsize=5.5)
            x.set_xticks(range(len(LAY))); x.set_xticklabels(LAY, fontsize=7); x.set_yticks(range(len(LAY))); x.set_yticklabels(LAY, fontsize=7)
            for e in (1.5, 6.5, 11.5): x.axvline(e, color='k', lw=0.6); x.axhline(e, color='k', lw=0.6)
            x.set_title(f'{p}: cos(Δ_l, Δ_m), {tl}', fontsize=10)
    fig.colorbar(im, ax=ax, shrink=0.6)
    fig.text(0.45, 0.02, r'$\cos(\Delta_l,\Delta_m),\ \Delta_l=w_l^{true}-w_l^{false_0},\ w_l=h_l-h_{l-1}$', ha='center', color=GREY, fontsize=11)
    fig.text(0.45, -0.01, rf'$n={M["n"]}$ papers (all), mean over papers; cross = paper i vs a deranged paper of the same group', ha='center', color=GREY, fontsize=11)
    fig.text(0.45, -0.04, 'same − cross > 0: the two layers write a shared paper-specific direction', ha='center', color=GREY, fontsize=10)
    fig.savefig(d / 'fig_layer_cosine.png', dpi=140, bbox_inches='tight'); plt.close(fig)
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    for i, p in enumerate(('P0', 'PS')):
        x = ax[i]; x.axvspan(51.5, 56.5, color='#fff4e6', zorder=0); x.axvspan(56.5, 61.5, color='#e7f5ff', zorder=0)
        for grp, cl in (('target', '#d9480f'), ('control', '#2a6fdb')):
            r = S[(S.quantity == 'gold_push') & (S.pos == p) & (S.cond == 'delta') & (S.group == grp) & S.unit.isin([str(l) for l in LAY])].copy()
            r['l'] = r.unit.astype(int); r = r.sort_values('l'); x.fill_between(r.l, r.lo, r.hi, color=cl, alpha=0.15, lw=0); x.plot(r.l, r.est, '-o', ms=3, color=cl)
            x.annotate(grp, (r.l.iloc[-1], r.est.iloc[-1]), xytext=(4, 0), textcoords='offset points', color=cl, fontsize=9)
        x.axhline(0, color=GREY, lw=0.8); x.set_title(f'{p}: title-specific gold push per layer (attn+MLP, fixed true-run scale)', fontsize=10); x.set_xlabel('layer'); x.set_ylabel('logit')
        x.spines[['top', 'right']].set_visible(False)
    fig.text(0.5, -0.02, r'$D_l=((\mathrm{attn}+\mathrm{mlp})^{true}_l-(\mathrm{attn}+\mathrm{mlp})^{false_0}_l)\cdot\gamma\odot W_U[gold]\times\mathrm{rms}^{true}$', ha='center', color=GREY, fontsize=11)
    fig.text(0.5, -0.07, rf'$n={M["n_target"]}$ target, ${M["n_control"]}$ control; 95% team-bootstrap CI', ha='center', color=GREY, fontsize=11)
    fig.text(0.5, -0.11, 'D > 0: this layer pushes the right next token more with the true title than with false_0', ha='center', color=GREY, fontsize=10)
    fig.tight_layout(); fig.savefig(d / 'fig_gold_push_by_layer.png', dpi=140, bbox_inches='tight'); plt.close(fig)
    # ---------------- report
    L = ['# Mid-band (L50–L62) write-out — EXPLORATORY', '',
         f'Run {M["created"]}; rules `rules_written_before_data.md` sha256 {M["rules_sha256"][:16]}… (verified before computing); script sha256 '
         f'{M["script_sha256"][:16]}…; addendum 40 raw, {len(M["files"])} shards, {M["n"]} papers ({M["n_target"]} target / {M["n_control"]} control); '
         f'author-team bootstrap {M["nb"]} (seed {M["seed"]}); runtime {M["runtime_s"]} s CPU. **Block write = attention + MLP combined** '
         '(w_l = resid_l − resid_{l−1}; only residuals are stored); L63 not available. Not a locked test.', '',
         '## Checks (WARN only)', '', f'- {json.dumps(M["checks"], default=str)}',
         f'- Baselines (top-50 category shares): whole vocabulary {json.dumps({k: round(v, 4) for k, v in M["base_vocab"].items()})}; '
         f'200 random directions {json.dumps({k: round(v, 4) for k, v in br.items()})} (name+initial {brNI:.3f}).', '']
    L += ['## Task 1 — token categories of the writes (target, mean share among top-50, 95% CI)', '',
          '| pos | unit | cond | name | initial | format | other | name+initial T−C |', '|---|---|---|---|---|---|---|---|']
    for p in ('P0', 'PS'):
        for u in ['A', 'B'] + [str(l) for l in (52, 54, 56, 57, 59, 61, 62)]:
            for c in ('true', 'false_0', 'delete', 'delta'):
                if u not in ('A', 'B') and c in ('false_0', 'delete'): continue
                L.append(f'| {p} | {u} | {c} | ' + ' | '.join(fs(g(f'share_{k}', u, p, c)) for k in CATS) + f' | {f(g("share_name+initial", u, p, c, TC))} |')
    L += ['', 'Full per-layer table in `stats.csv`; figure `fig_category_shares.png`. Most frequent top-50 tokens (share of target papers):', '']
    for t in TT:
        if t['group'] == 'target': L.append(f'- {t["pos"]} band {t["unit"]} {t["cond"]}: ' + ', '.join(f'`{s.strip() or repr(s)}`({c[0]}) {v}' for s, c, v in t['top'][:15]))
    L += ['', '## Task 2 — title-specific write (Δ = true − false_0), bands A = L52–56 vs B = L57–61', '',
          '| pos | band | quantity | target | control | target − control (within bins) |', '|---|---|---|---|---|---|']
    for p in ('P0', 'PS'):
        for u in ('A', 'B'):
            for q, c, lab in (('norm', 'delta', '‖Δ‖ (resid units)'), ('rel_norm_delta', 'delta', '‖Δ‖ / ‖w_true‖'), ('gold_push', 'delta', 'gold push of Δ (logit, attn+MLP)'),
                              ('gold_push_mlp_only', 'delta', '  … MLP only'), ('gold_push_attn_only', 'delta', '  … attention only'),
                              ('gold_push', 'delta_del', 'gold push true − deleted'), ('name_dir_proj', 'delta', 'name-direction proj. of Δ (logit)'),
                              ('name_dir_proj', 'true', 'name-direction proj. of w_true (logit)'), ('gold_rank_log10', 'delta', 'log10 rank of gold in Δ projection'),
                              ('gold_in_top50', 'delta', 'gold in top-50 of Δ (share)'), ('gold_push', 'true', 'gold push of w_true (logit)')):
                L.append(f'| {p} | {u} | {lab} | {f(g(q, u, p, c))} | {f(g(q, u, p, c, "control"))} | {f(g(q, u, p, c, TC))} |')
    L += ['', 'Name direction: centred mean of γ⊙W_U rows of cohort first-author first tokens (P0) / surname-first tokens (PS). Figure `fig_gold_push_by_layer.png`.', '',
          '## Task 3 — overlap of the two stages', '', '| pos | cos(Δ_A, Δ_B) same paper (all) | cross paper (all) | same − cross: all | target | control | T−C |', '|---|---|---|---|---|---|---|']
    for p in ('P0', 'PS'):
        L.append(f'| {p} | {f(O[p]["same"])} | {f(O[p]["cross"])} | {f(O[p]["all"])} | {f(O[p]["target"])} | {f(O[p]["control"])} | {f(O[p][TC])} |')
    for p in ('P0', 'PS'):
        L.append(f'- {p}: cos(w_A, w_B) true writes same paper {f(g("cos_wA_wB_true_same", "A·B", p, "true", "all"))}, cross {f(g("cos_wA_wB_true_cross", "A·B", p, "true", "all"))}')
    L += ['', 'Layer × layer matrix: `cosine_matrix.csv` / `fig_layer_cosine.png` (descriptive).', '',
          '## Reading by the pre-written rules (applied literally)', '']
    for p in ('PS', 'P0'):
        r = R[p]
        L.append(f'- **{p}**: F1 {r["F1"]} (band-A true write name+initial {r["ni"][0]:.3f} vs 2×random {2*brNI:.3f}; format {r["fm"][0]:.3f} vs 2×random {2*br["format"]:.3f}); '
                 f'F2 {r["F2"]} (max |condition diff| {max(abs(v) for v in r["dif"].values()):.3f}; T−C name+initial {f(r["tcs"]["name+initial"])}, format {f(r["tcs"]["format"])}); '
                 f'F3 {r["F3"]}; L1 {r["L1"]} (band-A Δ gold push target {f(r["gp"])}); L2 {r["L2"]} (T−C {f(r["gptc"])}); '
                 f'L3 {r["L3"]} (Δ_A name+initial {r["dni"][0]:.3f} vs 1.5×random {1.5*brNI:.3f}; name-dir {f(r["ndp"])}) → **{r["reading"]}**.')
    for p in ('PS', 'P0'):
        L.append(f'- Overlap {p}: same − cross {f(O[p]["all"])} → **{"O+ (shared paper-specific direction)" if O[p]["Oplus"] else ("same < cross (CI < 0): not covered by the rules (rules define only O+ and O0)" if O[p]["all"][2] < 0 else "O0 (no paper-specific overlap detectable)")}**.')
    L.append(f'- GPU neuron dump: {"rule triggers it (L1 and O+)" if gpu else "not triggered (rule requires L1 and O+) → not run"}.')
    L += ['', '## Caveats', '', '- Attention + MLP combined (block writes from residual differences); the gold-push rows split MLP/attention from the stored DLA.',
          '- Direct (logit-lens) reading only: a write that later layers transform (e.g. a key used by L57–61) need not project onto any token; '
          'H-lookup in its "builds an internal key" form is therefore not excluded by a null direct projection.',
          '- Token categories come from a heuristic classifier (capitalised pieces count as name-like); teacher forcing, one prompt format; exploratory, post hoc.']
    (d / 'report.md').write_text('\n'.join(L) + '\n')
    (d / 'readings.json').write_text(json.dumps(dict(R={p: {k: v for k, v in r.items()} for p, r in R.items()}, O=O, gpu=gpu), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o)))
    print('\n'.join(L[-12:]))


if __name__ == '__main__':
    main()
