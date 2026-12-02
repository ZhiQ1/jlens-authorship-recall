"""HTML v79 new pages: gap ① (what the late MLPs add) and gap ② (inside the multiple-choice prompt).
Wording and numbers: ~/jlens_work/39_v79/approved_wording_20261202.md (user-approved 2026-12-02), chart data from the locked
reports in /scratch/zhang.zhiqi2/jlens/381_stage13/summary_e2ext/ and summary_e1mc/ (CSV values, not re-rounded on slides).
Each page: conclusion title -> Now asking -> method + control schematic -> result chart(s) with three grey lines -> category text -> So."""
import re
from svgk import *

# ------------------------------------------------------------------ data (from the CSVs; see numcheck in build_v79.py)
ARMS = [  # label, est, lo, hi, colour, extra
    ('① swap the late-MLP outputs (true title)', 0.674, 0.627, 0.722, BLUE, {}),
    ('② same-meaning made-up title as donor', 0.495, 0.430, 0.560, ORANGE, {'note': '  = 74% of ①', 'hl': True}),
    ('③ same first author, another paper', 0.711, 0.621, 0.797, PURPLE, {'hatch': True, 'sub': 'other sample · 150 recipients · own paper here 0.656'}),
    ('④ same topic, different author', 0.345, 0.238, 0.443, PEN, {'hatch': True, 'sub': 'other sample · 150 recipients'}),
    ('⑤ state only, late MLPs frozen', 0.284, 0.238, 0.332, GREEN, {'note': '  ≈ 28%'}),
    ('⑥ map from the state, linear', 0.041, 0.021, 0.063, '#8A94A6', {}),
    ('⑦ map from the state, small nonlinear', 0.025, 0.006, 0.043, '#8A94A6', {}),
    ('⑧ a different paper as donor', 0.012, -0.009, 0.032, '#B8BFCA', {}),
]
R2 = {57: (0.129, 0.100), 58: (0.105, 0.084), 59: (0.062, 0.055), 60: (0.057, 0.055), 61: (0.062, 0.057)}   # held-out R2 linear, nonlinear
R2SH = {57: -0.020, 58: -0.017, 59: -0.014, 60: -0.013, 61: -0.012}                                   # shuffled-pair map, linear
# E1 (multiple-choice prompt): D_l, J-lens, answer position, nlrv; target (P1, with CI), control, no-title target
E1T = [(32, 0.0006, 0.0002, 0.001), (36, None, None, None)]
EN_CONCL = ('The late MLPs do not just write out what has arrived: they use the title’s meaning as the key (a same-meaning made-up title makes '
            'them supply about 74% of what the true title does), and what they add carries author-level information (another paper by the '
            'same first author transfers, clearly more than a same-topic paper); the state carries another ~28%, mostly along the direct '
            'residual path to the output.')
EN_GAP2 = ('In the multiple-choice prompt the answer letter becomes readable at L50–L52 (“intermediate”; the locked rule literally gives L48, '
           'but that point is +0.0005, 1/40 of δ = 0.02) — the same time the title is read in the open prompt; names are written only at '
           'L57–L61. Recognition is complete almost as soon as reading is; writing the name comes 5–9 layers later and needs the late MLPs.')

TITLE_TOK = ['…', '·to', '·loss']
TAIL_TOK = ['"', '·(', '2', '0', '0', '7', ')?↵', 'Authors', ':']
NAME_TOK = ['·Kar', 'in', '·G', '.']


def grid(x, y, mode, w_lab=92):
    """token x layer schematic with the real tokens of the deck's running example (false title k in the title cells).
    mode 'M': L57–L61 MLP outputs at the name positions <- donor run; 'SM': state after L56 <- true run, L57–L61 MLP outputs frozen."""
    o = []
    toks = TITLE_TOK + TAIL_TOK + NAME_TOK
    fills = [('#EEF0F3', '#B8BFCA')] * len(TITLE_TOK) + [('#FFFFFF', GREYL)] * (len(TAIL_TOK) + len(NAME_TOK))
    s, xs, xend = tokrow(x + w_lab, y, toks, None, 22, fills, 11.5)
    o.append(s)
    o.append(t(x, y + 15, 'tokens', 12, PEN))
    tx0 = xs[0][0] - xs[0][1] / 2; tx1 = xs[len(TITLE_TOK) - 1][0] + xs[len(TITLE_TOK) - 1][1] / 2
    nx0 = xs[len(TITLE_TOK)][0] - xs[len(TITLE_TOK)][1] / 2; nx1 = xs[-1][0] + xs[-1][1] / 2
    o.append(t((tx0 + tx1) / 2, y - 5, 'false_k title (kept)', 11.5, PEN, 'middle'))
    o.append(t((nx0 + nx1) / 2, y - 5, 'name positions: prompt tail + name inputs', 11.5, ORANGE, 'middle', True))
    rows = [('L0–L56', 26), ('L57–L61', 26), ('L62–L63', 20)]
    yy = y + 30
    for lab, h in rows:
        o.append(t(x, yy + h / 2 + 4, lab, 12, INK, bold=lab == 'L57–L61'))
        o.append(rc(tx0, yy, nx1 - tx0, h, '#FBFAF5', '#D5D9E0', 1, 3))
        if lab == 'L57–L61':
            if mode == 'M':
                o.append(rc(nx0, yy + 2, nx1 - nx0, h - 4, ORANGE, ORANGE, 1, 3, ' fill-opacity="0.85"'))
                o.append(t((nx0 + nx1) / 2, yy + h / 2 + 4, 'MLP outputs ← donor run', 12, '#fff', 'middle', True))
            else:
                o.append(rc(nx0, yy + 2, nx1 - nx0, h - 4, 'url(#v79hatch)', PEN, 1, 3))
                o.append(rc((nx0 + nx1) / 2 - 92, yy + 5, 184, h - 10, '#fff', 'none', 0, 3, ' fill-opacity="0.9"'))
                o.append(t((nx0 + nx1) / 2, yy + h / 2 + 4, 'MLP outputs frozen (false run)', 12, INK, 'middle', True))
        if lab == 'L0–L56':
            o.append(t((tx0 + nx0) / 2 + 30, yy + h / 2 + 4, 'false-title run', 11.5, PEN, 'middle'))
            if mode == 'SM':
                o.append(rc(nx0, yy + h - 7, nx1 - nx0, 7, BLUE, BLUE, 1, 2))
                o.append(t(nx1 + 6, yy + h, 'state after L56 ← true run', 11.5, BLUE, bold=True))
        yy += h + 3
    o.append(arrow(nx1 + 4, yy - 6, nx1 + 26, yy + 8, INK))
    o.append(t(nx1 + 28, yy + 14, 'score “·Co”', 12, INK, bold=True))
    o.append(t(nx1 + 28, yy + 28, '(surname, 1st piece)', 11, PEN))
    return ''.join(o), (tx0, nx0, nx1, yy)


def cats(x, y, w, items, fs=13.5, extra=''):
    """items: list of (q or '', key, html)"""
    o = [f'<div class="cats" style="left:{x}px;top:{y}px;width:{w}px;font-size:{fs}px;line-height:1.24{extra}">']
    for q, k, h in items:
        qq = f'<span class="q">{q}</span> ' if q else ''
        o.append(f'<div class="it"><span class="k">{qq}{k}:</span> {h}</div>')
    o.append('</div>')
    return ''.join(o)
