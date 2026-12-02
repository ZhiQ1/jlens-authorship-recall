"""HTML v78 -> v79 (2026-12-02; user-approved results + wording: 39_v79/approved_wording_20261202.md).
1. Six new pages after v78 slide 159 (story map part 4 of 4, where gap ① is stated) = v79 160-165:
   160 gap ① side by side (all arms) + approved conclusion with caveats next to it; 161 meaning as the key (made-up-title donor,
   cross-paper maps); 162 author-level addition (same-first-author vs same-topic donor); 163 the ~28% of the state and its path
   (+ exploratory panel); 164 gap ② layer profile in the multiple-choice prompt; 165 gap ② option-line probe, T - C, timing vs writing.
2. Add-only updates on existing pages: 131 (verdict card, open questions), 132 (Part 6 evidence matrix: rows from
   27_v67/canonical_matrix.md), 156-159 + 162 (story map / exp2story: "update" notes; "not tested yet" struck through),
   172 (evidence ledger note), 175 (open questions note), 180 (limits note), 184 (glossary name-map rows), 194 (E-S7 card).
3. Every "slide N" reference renumbered (v78 >= 160 -> +6); jump menu rebuilt. Nothing is deleted.
usage: build_v79.py"""
import re, json, html, sys
W = '/home/zhang.zhiqi2/jlens_work/39_v79/'
sys.path.insert(0, W); sys.path.insert(0, '/home/zhang.zhiqi2/jlens_work/normalise_sample_20261122b')
from svgk import *
import content_v79 as C
from addonly_lib import tex, fxu
t0 = open('/home/zhang.zhiqi2/jlens_work/38_v78/deck_v78.html', encoding='utf-8').read()
ms = list(re.finditer(r'<section class="slide[^"]*"[^>]*>.*?</section>', t0, flags=re.S))
NOLD = len(ms); assert NOLD == 194, NOLD
SEC = {i + 1: m.group(0) for i, m in enumerate(ms)}
head, tail = t0[:ms[0].start()], t0[ms[-1].end():]
j = t0.find('<nav class="toc-list"'); k = t0.find('</nav>', j)
OLDT = {int(a): html.unescape(re.sub(r'<[^>]+>', '', b)) for a, b in re.findall(r'<span class="toc-n">(\d+)</span><span class="toc-t">(.*?)</span>', t0[j:k])}
OLDG = {}
for g in re.findall(r'<section class="toc-g".*?</section>', t0[j:k], flags=re.S):
    name = html.unescape(re.sub(r'<span class="toc-r">.*', '', re.search(r'<h3[^>]*>(.*?)</h3>', g).group(1)))
    for n in re.findall(r'<span class="toc-n">(\d+)</span>', g): OLDG[int(n)] = name
assert len(OLDT) == NOLD
exec(open('/home/zhang.zhiqi2/jlens_work/33_v73/helpers.py').read())      # on_text, REF, expand, fmt, renum_text, REFLOG
NEWK = ['GA', 'GB', 'GC', 'GD', 'GE', 'GF']
order = [('old', n) for n in range(1, 160)] + [('new', x) for x in NEWK] + [('old', n) for n in range(160, NOLD + 1)]
REN = {o[1]: i + 1 for i, o in enumerate(order) if o[0] == 'old'}
NEWP = {o[1]: i + 1 for i, o in enumerate(order) if o[0] == 'new'}
N = len(order); assert N == 200 and NEWP['GA'] == 160 and NEWP['GF'] == 165
assert all(REN[n] == n for n in range(1, 160)) and all(REN[n] == n + 6 for n in range(160, 195))

E = html.escape
def sec_open(title, tagtxt):
    return (f'<section class="slide lt" aria-label="{E(title)}"><span class="tag">{tagtxt}</span>'
            f'<h2 style="font-size:23px;margin:0;max-width:1060px;line-height:1.15">{E(title)}</h2>')
def ask(a): return f'<p class="askl" style="margin:3px 0 0;font-size:15px"><b>Now asking:</b> {E(a)}</p>'
def so(txt_html, tags, top, kind='So (this slide)', h=None):
    tg = ' '.join(f'<span class="tg {c}">{E(x)}</span>' for c, x in tags)
    return (f'<div class="soln" style="left:70px;top:{top}px;width:1140px;font-size:14px;line-height:1.2"><b>{kind}:</b> {txt_html} {tg}</div>')
def tagabs(c, x, left, top): return f'<span class="tg {c}" style="position:absolute;left:{left}px;top:{top}px;z-index:5">{E(x)}</span>'
def box(left, top, width, head_, body, col='#3C78B4', fs=13, bg='rgba(255,255,255,.92)'):
    return (f'<div style="position:absolute;z-index:4;left:{left}px;top:{top}px;width:{width}px;box-sizing:border-box;font-size:{fs}px;line-height:1.28;'
            f'font-family:var(--hand);color:#22304A;background:{bg};border:2px solid {col};border-radius:10px;padding:5px 11px">'
            f'<div style="font-size:16px;font-weight:700;color:{col};margin-bottom:2px">{head_}</div>{body}</div>')
N300 = r'$n=300\ \mathrm{recognised\ papers}\times 5\ \mathrm{false\ titles}$'
FX_R = r'$R=\sum_p(\ell_{\mathrm{arm}}-\ell_F)\,/\,\sum_p(\ell_T-\ell_F)$'
FX_L = r'$\ell=\log\,p(\mathrm{first\ author,\ surname\ 1st\ piece})$'
CAVEATS = ('<div class="it"><span class="ul">both maps from the state fit poorly</span> (held-out R² 0.06–0.13 linear, 0.055–0.100 nonlinear): '
           'a lookup is only weakly supported</div>'
           '<div class="it"><span class="ul">the state is not empty</span> (~28%)</div>'
           '<div class="it"><span class="ul">the same-author donor may be recalled together with its own author list</span>, which contains the shared first author; '
           'the topic donor alone gives <b>0.35</b> (meaning); same-author titles are dissimilar (cos 0.17), so homonyms are possible</div>'
           '<div class="it"><span class="ul">the same-author test uses 150 recipients from the full cohort</span>, not the 600-paper sample</div>')

# ================================================================== GA (160): gap ① side by side
def ga():
    T = 'Gap ①: the late MLPs use the title’s meaning as the key and add author-level information'
    o = [sec_open(T, 'Summary · gap ①'), ask('what do the L57–L61 MLPs add on top of what has already arrived at the names?')]
    rows = [dict(label=a, est=e, lo=l, hi=h, col=c, **x) for a, e, l, h, c, x in C.ARMS]
    s, pos, sx = hbar(70, 132, 640, rows, -0.05, 1.0, [0, 0.25, 0.5, 0.75, 1.0], 'Share of the true-title advantage restored (recognised papers, 95% CI)',
                      rowh=30, labw=258, refs=[(1.0, 'true title, whole run = 1', GREEN)])
    g, (tx0, nx0, nx1, yy) = C.grid(70, 512, 'M')
    o.append(svg_open('Gap 1 side by side: recovery by arm') + s + g +
             t(70, 486, 'Method: one false-title run; swap one thing at the name positions', 12.5, PEN) + '</svg>')
    o.append(fxu(70, 404, 640, [FX_R, FX_L], N300 + '', keys=['R ≈ 1: the swap restores the true title’s whole advantage']))
    o.append(box(740, 102, 470, 'Conclusion (gap ①)', E(C.EN_CONCL).replace('about 74%', '<span class="mk"><b>about 74%</b></span>')
                 .replace('author-level information', '<span class="mk">author-level information</span>').replace('~28%', '<b>~28%</b>'), '#3C78B4', 13.5))
    o.append(box(740, 292, 470, 'Caveats (next to the conclusion)', f'<div class="cats" style="position:static;font-size:13px;line-height:1.24">{CAVEATS}</div>', '#B54708', 13))
    o.append(C.cats(740, 516, 470, [('1', 'Result', 'swapping only the late-MLP outputs restores <b>0.674</b>; a same-meaning made-up title as donor <b>0.495</b> (= <b>0.735</b> of it)'),
                                    ('2', 'Control', 'a different paper as donor <b>0.012</b>; maps from the state <b>0.041</b> / <b>0.025</b>'),
                                    ('3', 'So', 'pages 161–163 take the three parts one by one')], 13))
    o.append(tagabs('lsup', 'locked · supported', 1090, 72))
    o.append(so('<span class="mk">the late MLPs use the title’s meaning as the key and add author-level information; the state carries another ~28%</span> — '
                '<span class="ul">not a lookup claim: both maps fit poorly</span>', [('lsup', 'locked · supported')], 668))
    o.append('<span class="pg"></span></section>')
    return ''.join(o)

# ================================================================== GB (161): meaning as the key
def gb():
    T = 'Gap ① · The key is the title’s meaning: a same-meaning made-up title makes the late MLPs supply about 74%'
    o = [sec_open(T, 'Summary · gap ①'), ask('does what the late MLPs add need the real title, or is the title’s meaning enough?')]
    g, (tx0, nx0, nx1, yy) = C.grid(70, 138, 'M')
    sv = [svg_open('Meaning as the key: method, donors, results'), g, t(70, 112, '① Method: swap the L57–L61 MLP outputs at the name positions', 14, INK, True)]
    # control schematic: three donors
    sv.append(t(735, 112, '② Control: three donor runs, same recipient', 14, INK, True))
    cards = [('① true title', '“Affect dynamics, bereavement', 'and resilience to loss”', BLUE, 'R_M'),
             ('② made-up title', 'same meaning, but no such', 'paper exists', ORANGE, 'R_made-up'),
             ('③ another paper', 'a different paper’s', 'true run', '#8A94A6', 'R_other')]
    for i, (h1, l1, l2, col, rr) in enumerate(cards):
        x = 735 + i * 160
        sv.append(rc(x, 124, 150, 78, '#fff', col, 2, 8)); sv.append(t(x + 8, 142, h1, 14, col, bold=True))
        sv.append(t(x + 8, 160, l1, 11.5, INK)); sv.append(t(x + 8, 174, l2, 11.5, INK)); sv.append(t(x + 8, 194, '→ ' + rr, 12.5, col, bold=True))
        sv.append(arrow(x + 75, 204, nx1 - 40 + (i - 1) * 30 if False else x + 75, 222, col))
    sv.append(rc(735, 224, 470, 46, '#FFF6DC', ORANGE, 1.5, 8))
    sv.append(t(745, 243, 'share = R_made-up / R_M  (how much of the true run meaning alone gives)', 12.5, INK))
    sv.append(t(745, 261, 'specific = R_made-up − R_other  (a different paper gives ≈ nothing)', 12.5, INK))
    rows = [dict(label='① true title (own paper)', est=0.674, lo=0.627, hi=0.722, col=BLUE),
            dict(label='② same-meaning made-up title', est=0.495, lo=0.430, hi=0.560, col=ORANGE, hl=True, note='  share 0.735 [0.654, 0.817]'),
            dict(label='③ a different paper', est=0.012, lo=-0.009, hi=0.032, col='#B8BFCA')]
    s, pos, sx = hbar(70, 330, 600, rows, -0.05, 1.0, [0, 0.25, 0.5, 0.75, 1.0], '③ Result: what the late-MLP swap restores, by donor', rowh=34, labw=200)
    sv.append(s); sv.append(qmark(pos['② same-meaning made-up title'][0] - 2, pos['② same-meaning made-up title'][1] - 20, 1))
    pts_l = [(l, C.R2[l][0], None, None) for l in range(57, 62)]; pts_n = [(l, C.R2[l][1], None, None) for l in range(57, 62)]
    pts_s = [(l, C.R2SH[l], None, None) for l in range(57, 62)]
    s2, sx2, sy2 = linechart(760, 336, 300, 92, 57, 61, -0.03, 0.15, [57, 59, 61], [0, 0.05, 0.1, 0.15],
                             [dict(name='linear map', pts=pts_l, col=BLUE, ci=False, label_at=(61, -6)),
                              dict(name='small nonlinear', pts=pts_n, col=PURPLE, ci=False, dash='5 3', label_at=(61, 12)),
                              dict(name='shuffled pairs', pts=pts_s, col='#8A94A6', ci=False, dash='2 3', label_at=(61, 4))],
                             '④ The maps from the state fit poorly (held-out R²)', yfmt='{:.2f}')
    sv.append(s2); sv.append(circ(sx2(57), sy2(0.129), 9, ORANGE, 2.5)); sv.append(t(sx2(57) + 10, sy2(0.129) - 6, '0.13', 12, ORANGE, bold=True))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 470, 600, [FX_R, r'$\mathrm{share}=R_{\mathrm{made\ up}}\,/\,R_M$'], N300, keys=['share ≈ 1: meaning alone makes the MLPs add as much as the true title']))
    o.append(fxu(730, 470, 480, [r'$R^2_{\mathrm{held\ out}}:\ \hat{o}_{57\ldots61}=G(\Delta s_{56}),\ G\ \mathrm{fitted\ on\ other\ papers}$'],
                 r'$n=300\ \mathrm{recognised\ papers},\ 2\ \mathrm{folds}$', keys=['R² ≈ 0: the map from the state does not predict what the MLPs add']))
    o.append(C.cats(70, 534, 600, [('', 'Method', 'false-title run; at the name positions only the <b>L57–L61 MLP outputs</b> are taken from a donor run; score the first author’s surname'),
                                   ('1', 'Result', 'a made-up title with the same meaning gives <b>0.495</b> [0.430, 0.560] = <span class="mk"><b>0.735</b> of the true title</span>'),
                                   ('', 'Control', 'a different paper as donor <b>0.012</b>: what is added is specific to the title’s meaning')], 13.5))
    o.append(C.cats(730, 534, 480, [('', 'Lookup?', 'a map from the state, fitted across papers, restores only <b>0.041</b> [0.021, 0.063] (linear) and <b>0.025</b> [0.006, 0.043] (small nonlinear)'),
                                    ('', 'Caveat', '<span class="ul">both maps fit poorly</span> (R² 0.06–0.13 and 0.055–0.100), so the low values are <span class="ul">only weak evidence for a lookup</span>; the nonlinear test is uninformative')], 13.5))
    o.append(tagabs('lsup', 'locked · supported', 1090, 72))
    o.append(so('<span class="mk">the title’s meaning is the key: a same-meaning made-up title makes the late MLPs supply about 74% of what the true title does</span>',
                [('lsup', 'locked · supported')], 668))
    o.append('<span class="pg"></span></section>')
    return ''.join(o)

# ================================================================== GC (162): author-level
def gc():
    T = 'Gap ① · What the late MLPs add carries author-level information: another paper by the same first author transfers'
    o = [sec_open(T, 'Summary · gap ①'), ask('is what the late MLPs add tied only to this paper, or also to its first author?')]
    g, (tx0, nx0, nx1, yy) = C.grid(70, 138, 'M')
    sv = [svg_open('Author-level transfer: method, donors, results'), g, t(70, 112, '① Method: recipient paper P, donor MLP outputs at L57–L61', 14, INK, True)]
    sv.append(t(735, 112, '② Control: who the donor paper is', 14, INK, True))
    dn = [('a', 'same first author, another paper', 'titles dissimilar (cos 0.17)', PURPLE),
          ('b', 'same topic, different author', 'titles similar (cos 0.55)', PEN),
          ('c', 'P itself (reference)', 'the ordinary swap', BLUE),
          ('d', 'unrelated different paper', 'nothing in common', '#B8BFCA')]
    for i, (q, l1, l2, col) in enumerate(dn):
        y = 124 + i * 36
        sv.append(rc(735, y, 300, 31, '#fff', col, 2, 7)); sv.append(t(745, y + 14, f'{q})  {l1}', 13, col if col != '#B8BFCA' else PEN, bold=True))
        sv.append(t(763, y + 27, l2, 11.5, INK))
        sv.append(arrow(1037, y + 15, 1065, 205, col if col != '#B8BFCA' else PEN, 1.4))
    sv.append(rc(1068, 180, 140, 50, '#FFF6DC', ORANGE, 1.5, 8)); sv.append(t(1076, 199, 'D = R(a) − R(b)', 13, INK, bold=True))
    sv.append(t(1076, 218, 'author beyond topic', 12, INK))
    rows = [dict(label='a) same first author', est=0.711, lo=0.621, hi=0.797, col=PURPLE, hl=True),
            dict(label='b) same topic, other author', est=0.345, lo=0.238, hi=0.443, col=PEN),
            dict(label='c) own paper (reference)', est=0.656, lo=0.567, hi=0.740, col=BLUE),
            dict(label='d) unrelated paper', est=0.020, lo=-0.006, hi=0.044, col='#B8BFCA')]
    s, pos, sx = hbar(70, 300, 600, rows, -0.05, 1.0, [0, 0.25, 0.5, 0.75, 1.0], '③ Result: first author’s surname restored, by donor (150 recipients)', rowh=33, labw=190)
    sv.append(s)
    ya, yb = pos['a) same first author'][1], pos['b) same topic, other author'][1]
    xb = sx(0.93)
    sv.append(ln(xb - 6, ya, xb, ya, ORANGE, 2)); sv.append(ln(xb, ya, xb, yb, ORANGE, 2)); sv.append(ln(xb - 6, yb, xb, yb, ORANGE, 2))
    sv.append(t(xb + 5, (ya + yb) / 2 + 4, 'D +0.366 [0.276, 0.473]', 13, ORANGE, bold=True)); sv.append(qmark(xb + 5, (ya + yb) / 2 - 14, 1))
    rows2 = [dict(label='a) same first author', est=0.465, lo=0.377, hi=0.558, col=PURPLE),
             dict(label='b) same topic, other author', est=0.484, lo=0.405, hi=0.557, col=PEN)]
    s2, pos2, sx2 = hbar(760, 330, 450, rows2, 0, 1.0, [0, 0.5, 1.0], '④ Co-author name tokens: no difference', rowh=34, labw=170)
    sv.append(s2); sv.append(t(760, 440, 'D −0.019 [−0.122, 0.086] · 114 recipients', 12.5, PEN))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 458, 600, [FX_R, r'$D=R_{\mathrm{same\ first\ author}}-R_{\mathrm{same\ topic}}$'],
                 r'$n=150\ \mathrm{guarded\ recipients\ (81\ recognised)\ from\ the\ full\ cohort}$', keys=['D > 0: the same author’s paper transfers more than a same-topic paper']))
    o.append(fxu(760, 458, 450, [FX_R + r'$\ \mathrm{(co\!-\!author\ tokens)}$'], r'$n=114\ \mathrm{recipients\ with\ a\ co\!-\!author}$',
                 keys=['R > 0: the donor restores part of the co-author advantage']))
    o.append(C.cats(70, 520, 600, [('1', 'Result', 'another paper by the same first author restores <b>0.711</b> [0.621, 0.797], a same-topic paper <b>0.345</b> [0.238, 0.443]: '
                                    '<span class="mk">D <b>+0.366</b>, Holm p 0.0015</span>'),
                                   ('', 'Control', 'unrelated paper <b>0.020</b>; own paper <b>0.656</b>; for the co-authors the two donors tie (<b>0.465</b> vs <b>0.484</b>)')], 13.5))
    o.append(C.cats(730, 520, 480, [('', 'Caveat', '<span class="ul">the same-author donor may be recalled together with its own author list</span> (it contains the shared first author); '
                                    'the topic donor alone gives <b>0.35</b> (meaning); <span class="ul">titles dissimilar (cos 0.17): homonyms possible</span>; '
                                    '<span class="ul">150 recipients from the full cohort</span>, not the 600-paper sample')], 13))
    o.append(tagabs('lsup', 'locked · supported', 1090, 72))
    o.append(so('<span class="mk">what the late MLPs add carries author-level information: another paper by the same first author transfers, clearly more than a same-topic paper</span>',
                [('lsup', 'locked · supported')], 668))
    o.append('<span class="pg"></span></section>')
    return ''.join(o)

# ================================================================== GD (163): the ~28% of the state and its path
def gd():
    T = 'Gap ① · The state carries another ~28%, mostly along the direct residual path to the output'
    o = [sec_open(T, 'Summary · gap ①'), ask('with the late MLPs frozen, how much does the swapped state still carry, and along which path?')]
    g, (tx0, nx0, nx1, yy) = C.grid(70, 138, 'SM')
    sv = [svg_open('State share and its path'), g, t(70, 112, '① Method: swap the state, freeze the late MLPs', 14, INK, True)]
    # path diagram
    sv.append(t(790, 112, '② Control: freeze more, one path at a time', 14, INK, True))
    sv.append(rc(790, 126, 130, 34, '#E8F0FA', BLUE, 2, 7)); sv.append(t(855, 148, 'state after L56', 13, BLUE, 'middle', True))
    sv.append(rc(1090, 126, 118, 34, '#fff', INK, 2, 7)); sv.append(t(1149, 148, 'output score', 13, INK, 'middle', True))
    for i, (lab, val, col) in enumerate([('direct residual path', '0.241', GREEN), ('L62–L63 MLPs', '+0.031 (n.s.)', '#8A94A6'), ('late attention', '+0.013', PURPLE)]):
        y = 143 + (i - 1) * 40 + 40 if i else 143
        y = [143, 190, 232][i]
        if i == 0: sv.append(arrow(920, 143, 1088, 143, col, 3))
        else:
            sv.append(f'<path d="M900 160 Q 940 {y} 1000 {y} T 1100 162" fill="none" stroke="{col}" stroke-width="2" stroke-dasharray="5 3" marker-end="url(#v79ak)"/>')
        sv.append(t(1004, y - 6 if i == 0 else y + 14, f'{lab}: {val}', 12.5, col, 'middle', True))
    rows = [dict(label='all free (full state swap)', est=0.999, lo=0.993, hi=1.003, col=BLUE),
            dict(label='late attention frozen, MLPs free', est=0.954, lo=0.930, hi=0.976, col='#7FA6CF'),
            dict(label='L57–L61 MLPs frozen', est=0.284, lo=0.238, hi=0.332, col=GREEN, hl=True),
            dict(label='+ L62–L63 MLPs frozen', est=0.253, lo=0.205, hi=0.301, col='#5E9F72'),
            dict(label='+ late attention frozen = direct path', est=0.241, lo=0.193, hi=0.286, col='#3F7F55')]
    s, pos, sx = hbar(70, 300, 620, rows, -0.05, 1.05, [0, 0.25, 0.5, 0.75, 1.0], '③ Result: share restored as more paths are frozen (recognised papers)', rowh=31, labw=230)
    sv.append(s); sv.append(qmark(pos['L57–L61 MLPs frozen'][0], pos['L57–L61 MLPs frozen'][1] - 19, 1))
    rows2 = [dict(label='given name / initial', est=0.844, lo=0.785, hi=0.904, col='#B54708'),
             dict(label='surname, rest', est=0.795, lo=0.762, hi=0.826, col='#B54708'),
             dict(label='surname, 1st piece', est=0.674, lo=0.627, hi=0.722, col='#D9A06B', hl=True)]
    s2, pos2, sx2 = hbar(790, 300, 420, rows2, 0, 1.0, [0, 0.5, 1.0], '④ Exploratory: late-MLP swap by name piece', rowh=31, labw=135)
    sv.append(s2)
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 484, 620, [r'$C=R_{S\oslash M}=\mathrm{direct}+\Delta_{\mathrm{MLP}\ 62,63}+\Delta_{\mathrm{attn}}$', FX_R], N300,
                 keys=['C > 0: the state helps even with the late MLPs frozen']))
    o.append(fxu(790, 484, 420, [FX_R + r'$\ \mathrm{per\ name\ piece}$'], r'$n=300\ \mathrm{recognised\ papers}$', keys=['R ≈ 1: this name piece is fully restored by the late-MLP swap']))
    o.append(C.cats(70, 548, 620, [('1', 'Result', 'with the L57–L61 MLPs frozen the swapped state still gives <b>0.284</b> [0.238, 0.332] '
                                    '(+<b>0.268</b> [0.219, 0.319] above a different paper)'),
                                   ('', 'Path', '<span class="mk">direct residual path <b>0.241</b> [0.193, 0.286]</span>; L62–L63 MLPs +0.031 [−0.001, 0.064] (n.s.); late attention +0.013 [0.002, 0.025]'),
                                   ('', 'Caveat', '<span class="ul">the state is not empty</span>: the late MLPs are not the only source')], 13))
    o.append(C.cats(790, 548, 420, [('', 'Exploratory', 'the late MLPs restore the first surname piece <b>less</b> than the other pieces: “stuck at the first piece” is <span class="ul">not a late-MLP effect</span>'),
                                    ('', 'Exploratory', 'what they add is spread out (participation ratio 337–388; top component 1–2%); probe-readable author information is already in the arriving state '
                                     '(+23.6 [17.1, 30.1]) and the late MLPs add more along it (+14.0 [9.9, 18.5])')], 12.5))
    o.append(tagabs('expl', 'exploratory', 1120, 262))
    o.append(tagabs('lsup', 'locked · supported', 1090, 72))
    o.append(so('<span class="mk">the state carries another ~28%, mostly along the direct residual path to the output</span>', [('lsup', 'locked · supported'), ('expl', 'panel ④ exploratory')], 668))
    o.append('<span class="pg"></span></section>')
    return ''.join(o)

# ================================================================== E1 data
import pandas as pd
_d = pd.read_csv('/scratch/zhang.zhiqi2/jlens/381_stage13/summary_e1mc/e1mc_layers.csv')
def _ser(an, metric='nlrv', ro='jlens', pos='ans', lmin=0):
    x = _d[(_d.analysis == an) & (_d.metric == metric) & (_d.readout == ro) & (_d.pos == pos)].sort_values('layer')
    return [(int(r.layer), float(r.est), float(r.lo) if r.lo == r.lo else None, float(r.hi) if r.hi == r.hi else None) for r in x.itertuples() if r.layer >= lmin]
E1T, E1C, E1N = _ser('P1 target', lmin=36), _ser('profile control', lmin=36), _ser('no-title target', lmin=36)
PRT, PRC, PRS = (_ser(a, 'acc-0.25', 'probe', 'option_end') for a in ('probe main target', 'probe main control', 'probe shuf target'))
MC_TOK = ["·'", 'A', 'ffect', '…', '·loss', "'", '…', '7', '?↵', 'A', ':', '·Kar', 'in', '…', 'anno', '↵', 'B', ':', '…', '↵', 'C', ':', '…', 'D', ':', '…', 'Answer', ':', '…', '</think>', '↵↵']

def mc_strip(x, y, hl_ans=True, hl_opt=False):
    fills = []
    for i, tk in enumerate(MC_TOK):
        if i < 6: fills.append(('#EEF0F3', '#B8BFCA'))
        elif tk == '↵↵' and hl_ans: fills.append((ORANGE, ORANGE))
        elif tk in ('anno',) or (hl_opt and i in (18, 22, 25)): fills.append(('#EFE8F8', PURPLE) if hl_opt else None)
        else: fills.append(None)
    s, xs, xe = tokrow(x, y, MC_TOK, None, 22, fills, 11)
    return s, xs, xe

# ================================================================== GE (164): gap ② layer profile
def ge():
    T = 'Gap ② · In the multiple-choice prompt the answer letter becomes readable at L50–L52, when the title is read in the open prompt'
    o = [sec_open(T, 'Summary · gap ②'), ask('inside the multiple-choice prompt, from which layer does the answer position prefer the true list’s letter?')]
    sv = [svg_open('Inside the multiple-choice prompt: method and layer profile'), t(70, 112, '① Method: the multiple-choice prompt, read at the answer position', 14, INK, True)]
    s, xs, xe = mc_strip(70, 124)
    sv.append(s)
    xa = xs[-1][0]
    sv.append(t((xs[0][0] + xs[5][0]) / 2, 162, 'title', 11.5, PEN, 'middle'))
    sv.append(t((xs[9][0] + xs[15][0]) / 2, 162, 'A: true list (this example)', 11.5, BLUE, 'middle'))
    sv.append(t((xs[16][0] + xs[25][0]) / 2, 162, 'B–D: other papers’ real teams', 11.5, PEN, 'middle'))
    sv.append(arrow(xa, 148, xa, 176, ORANGE)); sv.append(t(xa - 4, 190, 'answer position: lens at every layer l → letters A B C D', 12, ORANGE, 'end', True))
    sv.append(t(70, 210, 'D_l = nlr(true letter) − mean nlr(3 distractor letters), averaged over 4 option orders (each letter is true once)', 12.5, INK))
    sv.append(t(860, 112, '② Control', 14, INK, True))
    for i, (h1, l1, col) in enumerate([('recognised (T)', 'recognised papers', BLUE), ('not recognised (C)', 'control papers', PEN), ('no title', 'same lists, title removed', '#8A94A6')]):
        sv.append(rc(860 + i * 118, 124, 112, 44, '#fff', col, 2, 7)); sv.append(t(866 + i * 118, 141, h1, 12.5, col, bold=True)); sv.append(t(866 + i * 118, 158, l1, 9.5, INK))
    sv.append(t(860, 186, 'T − C within citation bins; title − no title', 12, INK))
    s2, sx2, sy2 = linechart(110, 260, 640, 210, 36, 63, -0.1, 1.8, [36, 40, 44, 48, 52, 56, 60, 63], [0, 0.5, 1.0, 1.5],
                             [dict(name='recognised (T)', pts=E1T, col=BLUE, label_at=(54, 14)),
                              dict(name='not recognised (C)', pts=E1C, col=PEN, ci=False, label_at=(63, -12)),
                              dict(name='no title (T)', pts=E1N, col='#8A94A6', ci=False, dash='4 3', label_at=(44, -8))],
                             '③ Result: D_l by layer (J-lens, answer position)', 'D_l (nlr)',
                             bands=[(50, 52, 'readable', BLUE, 0.16), (57, 61, 'names written (open prompt)', ORANGE, 0.12)],
                             vlines=[(48, 'L48', RED, 30)], hlines=[(0.02, 'δ 0.02', RED, '3 3')], yfmt='{:.1f}')
    sv.append(s2)
    sv.append(circ(sx2(52), sy2(0.536), 9, ORANGE, 3)); sv.append(t(sx2(52) - 10, sy2(0.536) - 8, 'L52 +0.536', 13, ORANGE, 'end', True))
    sv.append(circ(sx2(56), sy2(1.046), 9, ORANGE, 3)); sv.append(t(sx2(56) + 4, sy2(1.046) - 12, 'L56 +1.05', 13, ORANGE, 'start', True))
    sv.append(qmark(sx2(51), 252, 1))
    sv.append(rc(sx2(36) + 4, sy2(1.75), 300, 40, '#fff', RED, 1.2, 6)); sv.append(t(sx2(36) + 12, sy2(1.75) + 16, 'locked rule, literal: L* = 48 — but D_48 = +0.0005,', 12, RED))
    sv.append(t(sx2(36) + 12, sy2(1.75) + 32, '1/40 of δ = 0.02 → headline L50–L52 (“intermediate”)', 12, RED))
    sv.append(ln(sx2(48), sy2(1.75) + 40, sx2(48), sy2(0.0) - 2, RED, 1, '2 2'))
    # timing comparison schematic
    sv.append(t(800, 262, '④ Same timing in both prompts', 14, INK, True))
    def lx(l): return 820 + (l - 40) * 16
    for i, (lab, segs) in enumerate([('open prompt', [(40, 52, 'title read by L52', BLUE), (57, 61, 'name written', ORANGE)]),
                                     ('multiple choice', [(50, 52, 'letter readable', BLUE)])]):
        y = 290 + i * 62
        sv.append(t(800, y - 4, lab, 12.5, INK, bold=True)); sv.append(ln(lx(40), y + 14, lx(63), y + 14, GREYL, 2))
        for a, b, lb, col in segs:
            sv.append(rc(lx(a), y + 6, lx(b) - lx(a), 16, col, col, 1, 4, ' fill-opacity="0.75"')); sv.append(t((lx(a) + lx(b)) / 2, y + 36, lb, 11.5, col, 'middle', True))
    for l in (40, 48, 52, 56, 61):
        sv.append(t(lx(l), 430, f'L{l}', 11, PEN, 'middle'))
    sv.append(ln(lx(52), 296, lx(52), 418, BLUE, 1.4, '4 3')); sv.append(t(lx(52) + 3, 446, 'same point', 11.5, BLUE, bold=True))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 500, 680, [r'$D_l=\frac{1}{4}\sum_{o}\left[\mathrm{nlr}_l(\mathrm{true})-\overline{\mathrm{nlr}}_l(\mathrm{distractors})\right],\ \mathrm{nlr}=\log_{10}(1/\mathrm{rank})$'],
                 r'$n=600\ \mathrm{recognised}+600\ \mathrm{control\ papers}\times 4\ \mathrm{orders}\ (\mathrm{no\ title:}\ 200)$',
                 keys=['D_l > 0: the true option’s letter is readable at layer l']))
    o.append(C.cats(70, 558, 680, [('1', 'Result', 'the letter becomes readable at <span class="mk"><b>L50–L52</b></span>: L50 <b>+0.027</b>, L52 <b>+0.536</b> [0.522, 0.551], L56 <b>+1.05</b> [1.02, 1.07]; logit lens from L50'),
                                   ('', 'Control', 'not recognised and no-title prompts stay near 0 (lists alone give no separation); T − C at L56 <b>+1.03</b>, at L40 ≈ 0')], 13))
    o.append(C.cats(800, 470, 410, [('', 'Reading', 'recognition in the multiple-choice prompt is decodable at the time the title is read in the open prompt; '
                                     '<span class="mk">names are written only at L57–L61</span>'),
                                    ('', 'Caveat', '<span class="ul">“recognised” is defined by this same multiple-choice output</span> (late separation partly circular); '
                                     '<span class="ul">original multiple-choice code missing</span>: prompt rebuilt, 0.82 of rows match (same letter 0.924, r 0.98)')], 13))
    o.append(tagabs('lsup', 'locked · intermediate (literal rule: L48)', 470, 238))
    o.append(so('<span class="mk">in the multiple-choice prompt the answer letter becomes readable at L50–L52 — the same time the title is read in the open prompt</span>; '
                'names are written only at L57–L61', [('lsup', 'locked · intermediate')], 668))
    o.append('<span class="pg"></span></section>')
    return ''.join(o)

# ================================================================== GF (165): gap ② probe, T - C, recognition vs writing
def gf():
    T = 'Gap ② · Recognition is complete almost as soon as reading is; writing the name comes 5–9 layers later'
    o = [sec_open(T, 'Summary · gap ②'), ask('do the option lines carry a true-vs-distractor signal before the letter is readable, and how far is recognition from writing?')]
    sv = [svg_open('Option-line probe, target minus control, and timing'), t(70, 112, '① Method: a probe on the end of each option line', 14, INK, True)]
    s, xs, xe = mc_strip(70, 124, hl_ans=False, hl_opt=True)
    sv.append(s)
    for i in (14, 18, 22, 25):
        sv.append(arrow(xs[i][0], 170, xs[i][0], 150, PURPLE, 1.4))
    sv.append(t(70, 188, 'per layer: ridge probe on the option-end states → which of the 4 lines is the true list? held-out by author team (5 folds)', 12.5, INK))
    sv.append(t(70, 205, 'control: not-recognised papers; shuffled labels', 12.5, PEN))
    s2, sx2, sy2 = linechart(110, 262, 560, 190, 0, 63, -0.12, 0.75, [0, 16, 32, 40, 48, 56, 63], [0, 0.25, 0.5, 0.75],
                             [dict(name='recognised', pts=PRT, col=PURPLE, label_at=(24, -12)),
                              dict(name='not recognised', pts=PRC, col=PEN, ci=False, label_at=(56, -8)),
                              dict(name='shuffled labels', pts=PRS, col='#8A94A6', ci=False, dash='4 3', label_at=(32, 16))],
                             '② Descriptive: probe accuracy − chance on the option lines', 'acc − 0.25',
                             bands=[(16, 40, 'separable from L16–L40', PURPLE, 0.10)], hlines=[(0, 'chance', INK, '2 3')], yfmt='{:.2f}')
    sv.append(s2)
    sv.append(circ(sx2(48), sy2(0.669), 9, ORANGE, 3)); sv.append(t(sx2(48) + 8, sy2(0.669) - 10, 'L48 +0.67 · AUROC 0.96', 13, ORANGE, 'start', True))
    sv.append(circ(sx2(0), sy2(-0.067), 7, RED, 2)); sv.append(t(sx2(0) + 10, sy2(-0.067) + 16, 'L0 −0.07 (below chance)', 11.5, RED))
    rows = [dict(label='L40', est=-0.0004, lo=-0.0012, hi=0.0004, col='#8A94A6', note='  no difference'),
            dict(label='L48', est=0.0005, lo=0.0004, hi=0.0006, col='#7FA6CF', note='  (below δ)'),
            dict(label='L56', est=1.029, lo=1.002, hi=1.057, col=BLUE, hl=True, note='  T > C', fmt='{:+.3f}')]
    s3, pos3, sx3 = hbar(720, 272, 490, rows, -0.1, 1.2, [0, 0.5, 1.0], '③ Locked: T − C of D_l (Holm over 3 layers)', rowh=30, labw=50, fmt='{:+.4f}')
    sv.append(s3)
    sv.append(rc(sx3(-0.02), 270, sx3(0.02) - sx3(-0.02), 94, RED, 'none', 0, 0, ' fill-opacity="0.15"')); sv.append(t(sx3(0.02) + 3, 268, '±δ', 11.5, RED))
    # recognition vs writing timeline
    def lx(l): return 742 + (l - 40) * 20
    sv.append(t(720, 470, '④ Recognition vs writing', 14, INK, True))
    sv.append(ln(lx(40), 510, lx(63), 510, GREYL, 2))
    sv.append(rc(lx(50), 498, lx(52) - lx(50), 24, BLUE, BLUE, 1, 4, ' fill-opacity="0.8"')); sv.append(t(lx(51), 492, 'recognised (letter) L50–L52', 11.5, BLUE, 'middle', True))
    sv.append(rc(lx(57), 498, lx(61) - lx(57), 24, ORANGE, ORANGE, 1, 4, ' fill-opacity="0.8"')); sv.append(t(lx(59) + 12, 492, 'name written L57–L61', 11.5, ORANGE, 'middle', True))
    sv.append(f'<path d="M{lx(52):.1f} 530 L{lx(57):.1f} 530" stroke="{INK}" stroke-width="1.6" marker-end="url(#v79ak)" marker-start="url(#v79ak)"/>')
    sv.append(t((lx(52) + lx(57)) / 2, 546, '5–9 layers', 12.5, INK, 'middle', True))
    for l in (40, 48, 52, 57, 61):
        sv.append(t(lx(l), 564, f'L{l}', 11, PEN, 'middle'))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 488, 600, [r'$\mathrm{acc}-0.25,\ \mathrm{acc}=\mathrm{share\ of\ prompts\ whose\ true\ line\ scores\ highest}$'],
                 r'$n=1{,}200\ \mathrm{papers}\times 4\ \mathrm{orders}\times 4\ \mathrm{option\ lines},\ 5\ \mathrm{team\ folds}$',
                 keys=['acc − 0.25 > 0: the option lines separate true from distractor lists']))
    o.append(fxu(720, 390, 490, [r'$\mathrm{T}-\mathrm{C}=\sum_b w_b\,(\bar D_{l,T,b}-\bar D_{l,C,b})$'], r'$n=600+600\ \mathrm{papers},\ 10\ \mathrm{citation\ bins}$',
                 keys=['T − C > 0: the letter is more readable for recognised papers']))
    o.append(C.cats(70, 548, 620, [('', 'Result', 'for recognised papers the true list is separable on the option lines from <b>L16–L40</b> (L48 acc − chance <b>+0.67</b>, AUROC <b>0.96</b>); not recognised ≈ 0; shuffled ≈ 0'),
                                   ('', 'Caveat', '<span class="ul">probe below chance at L0 (−0.07)</span>: the distractor lists are other papers’ true lists; <span class="ul">“recognised” comes from the same multiple-choice output</span>')], 13))
    o.append(C.cats(720, 600, 490, [('', 'So', '<span class="mk">recognition is complete almost as soon as reading is</span>; writing the name comes <b>5–9 layers</b> later and needs the late MLPs (slides 160–163)')], 13.5))
    o.append(tagabs('desc', 'probe: descriptive', 560, 238))
    o.append(tagabs('lsup', 'locked', 1150, 250))
    o.append(so('<span class="mk">recognition is complete almost as soon as reading is; writing the name comes 5–9 layers later and needs the late MLPs</span>',
                [('lsup', 'T − C locked'), ('desc', 'probe descriptive')], 668))
    o.append('<span class="pg"></span></section>')
    return ''.join(o)

NEWS = {'GA': ga(), 'GB': gb(), 'GC': gc(), 'GD': gd(), 'GE': ge(), 'GF': gf()}
NEWT = {k: html.unescape(re.search(r'aria-label="([^"]*)"', v).group(1)) for k, v in NEWS.items()}

# ================================================================== add-only edits on existing pages (v78 numbers; texts already carry v79 numbers)
CNT = {}
def sub1(sl, old, new):
    assert SEC[sl].count(old) == 1, (sl, old[:60], SEC[sl].count(old))
    SEC[sl] = SEC[sl].replace(old, new); CNT[sl] = CNT.get(sl, 0) + 1
UPD = ('<div class="note-h" data-v79="update" style="left:{l}px;top:{t}px;width:{w}px;font-size:12px;line-height:1.25;z-index:8">'
       '<b>Update (2026-12):</b> {txt}</div>')
GAPTXT = 'gap ① tested — the late MLPs use the title’s meaning as the key and add author-level information (slides 160–163); gap ② tested — the answer letter is readable at L50–L52 in the multiple-choice prompt (slides 164–165)'
for sl in (156, 157, 158, 159, 162):
    sub1(sl, '<span class="pg"></span></section>', (UPD.format(l=630, t=4, w=450, txt=GAPTXT) if sl != 162 else UPD.format(l=760, t=100, w=390, txt=
         'gap ① tested — meaning as the key, author-level addition, the state carries ~28% (slides 160–163)')).replace('font-size:12px', 'font-size:11px') + '<span class="pg"></span></section>')
sub1(159, 'do the late MLPs hold this paper’s author knowledge? Not tested yet.', 'do the late MLPs hold this paper’s author knowledge? <s>Not tested yet.</s> <b>→ tested: slides 160–163.</b>')
sub1(162, 'gap ① is still open.', '<s>gap ① is still open.</s> <b>→ tested: slides 160–163.</b>')
sub1(131, 'a first-token causal test; a second model.</div>', 'a first-token causal test; a second model.<br><b>Update:</b> what the late MLPs add — meaning as the key, author-level information (slides 160–163).</div>')
sub1(172, '<span class="pg"></span></section>', '<div data-v79="update" style="position:absolute;left:70px;top:610px;width:1140px;z-index:5;font-family:\'Noto Sans SC\',system-ui,sans-serif;font-size:12px;color:#22304A">'
     '<b>Added since:</b> ⑦ what the late MLPs add — meaning as the key (made-up title ≈ 74%), author-level information, state ≈ 28% <span class="tg lsup">locked</span> slides 160–163 · '
     'recognition inside the multiple-choice prompt: letter readable at L50–L52 <span class="tg lsup">locked</span> slides 164–165</div><span class="pg"></span></section>')
sub1(175, '<span class="pg"></span></section>', UPD.format(l=640, t=86, w=570, txt='two story gaps are no longer open: <s>where “who wrote this paper” enters</s> → the late MLPs use the title’s meaning as the key and add author-level information (slides 160–163); '
     '<s>recognition never measured inside the multiple-choice prompt</s> → letter readable at L50–L52 (slides 164–165). Still open: which MLP units write the name.') + '<span class="pg"></span></section>')
sub1(180, '<span class="pg"></span><div class="soln"', UPD.format(l=330, t=22, w=740, txt='limits of the two gap tests (slides 160–165): <span class="ul">both maps from the state fit poorly</span>; '
     '<span class="ul">the state is not empty (~28%)</span>; <span class="ul">the same-author donor may be recalled with its own author list</span>; '
     '<span class="ul">“recognised” is defined by the same multiple-choice output</span>; the multiple-choice prompt was rebuilt (0.82 of rows match).') + '<span class="pg"></span><div class="soln"')
sub1(194, '<div class="v78li"><span class="ul">whether the late MLPs hold this paper’s author (gap ①, no direct test)</span></div>',
     '<div class="v78li"><s><span class="ul">whether the late MLPs hold this paper’s author (gap ①, no direct test)</span></s></div>'
     '<div class="v78li"><b>→ tested since (slides 160–163):</b> meaning as the key, author-level addition, state ≈ 28%</div>')
# glossary name map rows
GROW = ('<tr><td style="padding:1px 8px 1px 0;border-bottom:1px dashed rgba(170,180,197,.45)">{a}</td>'
        '<td style="padding:1px 0;border-bottom:1px dashed rgba(170,180,197,.45);color:#6A7385;white-space:nowrap">{b}</td></tr>')
_g = SEC[185]; _k = _g.rindex('</table>') if '</table>' in _g else None
GLOSS_ADD = ('<div data-v79="update" style="position:absolute;left:70px;top:560px;width:1140px;z-index:5;font-family:var(--hand);font-size:14px;line-height:1.35;color:#22304A">'
             '<b>Added 2026-12 (gap tests):</b> late-MLP swap · maps from the state (slides 160–161) → E2-ext, addenda 35, 36 · '
             'made-up-title · same-author · path tests (slides 161–163) → addendum 37 T2 · T1 · T3 · '
             'inside the multiple-choice prompt (slides 164–165) → E1, addendum 38, deviation note D38-1</div>')
sub1(185, '<span class="pg"></span></section>', GLOSS_ADD + '<span class="pg"></span></section>')
# Part 6 evidence matrix: rows from canonical_matrix.md (section "Writing step", rows added 2026-12-02)
def mrow(sym, test, num, strength, ref):
    bg, fg = {'✓': ('#e7f1fb', '#2E5E8C'), '(✓)': ('#f9eeda', '#8A5A12'), '~': ('#f0efec', '#5A6170')}[sym]
    sc = {'locked': ('#E6EFF8', '#3C78B4'), 'exploratory': ('#FCEBDD', '#B54708')}[strength.split(' ')[0]]
    return (f'<tr><td style="width:30px;text-align:center;font-weight:700;font-size:13.5px;background:{bg};color:{fg};border:1px solid #fff">{sym}</td>'
            f'<td style="padding:1px 5px;font-size:12px;line-height:1.1">{test}</td><td style="padding:1px 5px;font-size:12px;line-height:1.1;background:{bg}">{num}</td>'
            f'<td style="padding:1px 3px"><span style="display:inline-block;padding:0 5px;border-radius:4px;background:{sc[0]};color:{sc[1]};border:1px solid {sc[1]};font-size:11px;line-height:1.3;white-space:nowrap">{strength}</span></td>'
            f'<td style="padding:2px 4px;font-size:12px;color:#6A7385;white-space:nowrap">s. {ref}</td></tr>')
MROWS = ''.join([mrow('✓', 'meaning is the key', 'made-up title 74% of true', 'locked', 161),
                 mrow('✓', 'author-level addition', 'same author 0.711 vs topic 0.345', 'locked', 162),
                 mrow('(✓)', 'state alone, MLPs frozen', '≈ 0.28, mostly direct path', 'locked', 163),
                 mrow('~', 'cross-paper map (lookup?)', '0.041 / 0.025; fits poorly', 'locked', 161),
                 mrow('✓', 'multiple-choice letter readable', 'L50–L52; names at L57–L61', 'locked', 164)])
_s = SEC[132]; _i = _s.index('supported; small effect; correlational evidence'); _j = _s.index('</table></div>', _i) + len('</table></div>')
SEC[132] = (_s[:_j] + '<div data-v79="matrix-add" style="border:2.5px solid #D9772B;border-radius:8px;background:rgba(255,255,255,.92);overflow:hidden">'
            '<div style="font-weight:700;font-size:12.5px;line-height:1.2;padding:1px 6px;border-bottom:2px solid #22304A;background:rgba(255,228,94,.35);">Writing step, continued (gap ① late MLPs · gap ② multiple-choice prompt)</div>'
            '<table style="border-collapse:collapse;width:100%;line-height:1">' + MROWS.replace('font-size:12px;line-height:1.1', 'font-size:11.5px;line-height:1.0').replace('font-size:13.5px', 'font-size:12px').replace('padding:2px 4px', 'padding:0 4px').replace('line-height:1.3;white-space', 'line-height:1.15;white-space') + '</table></div>' + _s[_j:]); CNT[132] = 1

# renumber "slide N" in all old sections (texts inserted above already use v79 numbers: protect them)
PROT = {}
def protect(s):
    def keep(m): PROT[len(PROT)] = m.group(0); return f'\x01{len(PROT) - 1}\x01'
    return re.sub(r'<div class="note-h" data-v79="update".*?</div>|<div data-v79="update".*?</div>|<b>→ tested[^<]*</b>|<b>Update:</b>[^<]*|'
                  r'<b>→ tested since \(slides 160–163\):</b>|<tr><td[^>]*>[^<]*\(slides 16[0-5]–16[0-5]\)</td>.*?</tr>', keep, s, flags=re.S)
for n in SEC:
    s = protect(SEC[n]); s = on_text(s, renum_text)
    SEC[n] = re.sub(r'\x01(\d+)\x01', lambda m: PROT[int(m.group(1))], s)
# matrix "s. N" refs >= 160 in old pages (none expected)
assert not any(re.search(r'>[^<]*\bs\. 1[6-9]\d\b', SEC[n]) for n in SEC if n != 132), 's. refs >= 160'

CSS = '''
/* v79 (2026-12-02): gap pages; update notes */
.note-h[data-v79]{background:#FFF6DC;border:1.5px dashed #D9772B}
'''
_li = head.rfind('</style>'); assert _li > 0
head2 = head[:_li] + CSS + head[_li:]
out = []
for i, o in enumerate(order):
    s = SEC[o[1]] if o[0] == 'old' else NEWS[o[1]]
    if i > 0: s = re.sub(r'^(<section class="slide[^"]*?) on"', r'\1"', s)
    out.append(s)
groups = []
for i, o in enumerate(order):
    if o[0] == 'old': g = OLDG[o[1]]; title = html.escape(renum_text(OLDT[o[1]]))
    else: g = OLDG[159]; title = html.escape(NEWT[o[1]])
    if not groups or groups[-1][0] != g: groups.append([g, []])
    groups[-1][1].append((i + 1, title))
toc = ['<nav class="toc-list" aria-label="All slides">']
for gi, (g, items) in enumerate(groups):
    toc.append(f'<section class="toc-g" aria-labelledby="toc-h{gi}"><h3 class="toc-h" id="toc-h{gi}">{html.escape(g)}<span class="toc-r">{items[0][0]}–{items[-1][0]}</span></h3><ul>')
    toc += [f'<li><a class="toc-i" href="#s{n}" data-i="{n-1}"><span class="toc-n">{n}</span><span class="toc-t">{ti}</span></a></li>' for n, ti in items]
    toc.append('</ul></section>')
toc.append('</nav>')
tj = tail.find('<nav class="toc-list"'); tk = tail.find('</nav>', tj) + 6
tail2 = tail[:tj] + ''.join(toc) + tail[tk:]
assert '<span class="toc-cnt">194 slides</span>' in tail2
tail2 = tail2.replace('<span class="toc-cnt">194 slides</span>', f'<span class="toc-cnt">{N} slides</span>')
html_out = head2 + '\n'.join(out) + tail2
# group names: Part 7 range label in the old group heading (e.g. "Part 7 · Summary (133–175)") -> v79 range
html_out = html_out.replace('Part 7 · Summary (133–175)', 'Part 7 · Summary (133–181)') if 'Part 7 · Summary (133–175)' in html_out else html_out
open(W + 'deck_v79.html', 'w', encoding='utf-8').write(html_out)
json.dump({'v78_to_v79': {str(k): v for k, v in REN.items()}, 'new': NEWP,
           'note': 'v79: six gap pages after v78 159 (= v79 160-165); v78 160-194 -> +6'}, open(W + 'renumber_map_v78_v79.json', 'w'), indent=0)
json.dump({'slide_refs': REFLOG, 'edits': CNT}, open(W + 'refs_v79.json', 'w'), indent=0, ensure_ascii=False)
inv = {v: kk for kk, v in REN.items()}
md = ['# v79 table of contents (★ = new in v79; v78 page in brackets)', '']
for g, items in groups:
    md.append(f'## {html.unescape(g)} ({items[0][0]}–{items[-1][0]})')
    md += [f'{n}. {"★ " if n in NEWP.values() else ""}{html.unescape(ti)}' + (f'  (v78 p{inv[n]})' if n in inv else '') for n, ti in items]
    md.append('')
open(W + 'toc_v79.md', 'w').write('\n'.join(md))
print('pages', N, 'bytes', len(html_out.encode()), 'slide refs changed', len(REFLOG), 'edits', CNT, 'new', NEWP)
