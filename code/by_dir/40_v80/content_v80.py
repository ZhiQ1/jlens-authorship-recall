"""HTML v80 new pages (2026-12-03): the first-token gate block (v80 166-174) + backup "still to explain" (v80 210).
Wording: ~/jlens_work/40_summary/summary_20261203.md (user-approved 2026-12-03; section 二 / wording item 2 = corrected text).
Numbers: from the locked / exploratory reports and CSVs in /scratch/zhang.zhiqi2/jlens/381_stage13/summary_{a39,genbattery,p0why,
a40,a40_followup,a41,midband,unknown,bandAB,latelayers}/ (read at build time where a CSV exists; see numcheck in build_v80.py).
Each experiment page: conclusion title -> Now asking -> method schematic (real Qwen3 tokens) + control schematic -> result charts
with three grey lines -> category text -> So line; strength tags locked (blue / red) vs exploratory (orange) kept visually distinct.
Plain names only on slides (codes -> Glossary, slide 200; sources -> script 备查)."""
import sys, html, re
sys.path.insert(0, '/home/zhang.zhiqi2/jlens_work/39_v79'); sys.path.insert(0, '/home/zhang.zhiqi2/jlens_work/normalise_sample_20261122b')
from svgk import *                       # read-only import of the v79 kit (t, ln, rc, circ, qmark, arrow, svg_open, hbar, linechart, tokrow)
from content_v79 import cats             # read-only
from addonly_lib import fxu
import pandas as pd
E = html.escape
R = '/scratch/zhang.zhiqi2/jlens/381_stage13/'

# ------------------------------------------------------------------ page furniture (same as build_v79.py)
def sec_open(title, tagtxt):
    return (f'<section class="slide lt" aria-label="{E(title)}"><span class="tag">{tagtxt}</span>'
            f'<h2 style="font-size:22px;margin:0;max-width:1060px;line-height:1.15">{E(title)}</h2>')
def ask(a): return f'<p class="askl" style="margin:3px 0 0;font-size:15px"><b>Now asking:</b> {E(a)}</p>'
def so(txt_html, tags, top=668, kind='So (this slide)'):
    tg = ' '.join(f'<span class="tg {c}">{E(x)}</span>' for c, x in tags)
    return f'<div class="soln" style="left:70px;top:{top}px;width:1140px;font-size:14px;line-height:1.2"><b>{kind}:</b> {txt_html} {tg}</div>'
def tagabs(c, x, left, top): return f'<span class="tg {c}" style="position:absolute;left:{left}px;top:{top}px;z-index:5">{E(x)}</span>'
def box(left, top, width, head_, body, col='#3C78B4', fs=13, bg='rgba(255,255,255,.92)'):
    return (f'<div style="position:absolute;z-index:4;left:{left}px;top:{top}px;width:{width}px;box-sizing:border-box;font-size:{fs}px;line-height:1.26;'
            f'font-family:var(--hand);color:#22304A;background:{bg};border:2px solid {col};border-radius:10px;padding:4px 10px">'
            f'<div style="font-size:15.5px;font-weight:700;color:{col};margin-bottom:1px">{head_}</div>{body}</div>')
END = '<span class="pg"></span></section>'
LRED = '#C84A3E'

# ------------------------------------------------------------------ real Qwen3 tokens of the deck's running example (Coifman 2007)
CH = ['…', '·loss', '"', '·(', '2', '0', '0', '7', ')?↵', 'Authors', ':', '·Kar', 'in', '·G', '.', '·Co', 'if', 'man']
I_P0, I_PS = CH.index(':'), CH.index('.')                 # initial position = ':' (predicts ·Kar), surname position = '.' (predicts ·Co)
def chain(x, y, hl=(), size=11, h=22, extra=None):
    fills = []
    for i, tk in enumerate(CH):
        f = None
        if i <= 1: f = ('#EEF0F3', '#B8BFCA')
        if i == I_P0 and 'P0' in hl: f = ('#FCEBDD', ORANGE)
        if i == I_PS and 'PS' in hl: f = ('#E6EFF8', BLUE)
        if extra and i in extra: f = extra[i]
        fills.append(f)
    return tokrow(x, y, CH, None, h, fills, size)

# ------------------------------------------------------------------ data
A40 = pd.read_csv(R + 'summary_a40/curves.csv')
def a40_curve(kind, pos, l0=50, l1=63):
    x = A40[(A40.kind == kind) & (A40.pos == pos) & (A40.layer >= l0) & (A40.layer <= l1)].sort_values('layer')
    return [(int(r.layer), float(r.est), float(r.lo), float(r.hi)) for r in x.itertuples()]
G1 = pd.read_csv(R + 'summary_genbattery/g1_trajectory.csv')
def g1(pos, l0=40):
    x = G1[(G1.readout == 'logit') & (G1.pos == pos) & (G1.layer >= l0)].sort_values('layer')
    return [(int(r.layer), float(r.TS_false), float(r.TS_false_lo), float(r.TS_false_hi)) for r in x.itertuples()]
G5 = pd.read_csv(R + 'summary_genbattery/g5_rates.csv')
def g5(arm, grp):
    r = G5[(G5.arm == arm) & (G5.group == grp) & (G5.cat == 'true_surname')].iloc[0]; return float(r.rate), float(r.lo), float(r.hi), int(r.n)
G2 = pd.read_csv(R + 'summary_genbattery/g2_putback.csv')
def g2(pos, layer):
    r = G2[(G2.group == 'target') & (G2.variant == 'tail') & (G2.pos == pos) & (G2.layer == layer)].iloc[0]; return float(r.R)
A39R = pd.read_csv(R + 'summary_a39/rates.csv')
def a39r(fmt, title, grp='A'):
    r = A39R[(A39R.fmt == fmt) & (A39R.title == title) & (A39R.group == grp)].iloc[0]; return float(r.corrected), float(r.lo), float(r.hi)
A39S = pd.read_csv(R + 'summary_a39/secondary.csv').set_index('quantity')
def a39s(q): r = A39S.loc[q]; return float(r.estimate), float(r.lo), float(r.hi)
Q2 = pd.read_csv(R + 'summary_latelayers/q2_jobs.csv')
def q2(pos, comp='mlp'):
    x = Q2[(Q2.pos == pos) & (Q2.comp == comp) & (Q2.layer.astype(str).str.isdigit())].copy(); x['L'] = x.layer.astype(int)
    return [(int(r.L), float(r.identity), float(r.identity_lo), float(r.identity_hi)) for r in x.sort_values('L').itertuples()]
UNK = pd.read_csv(R + 'summary_unknown/unknown_stats.csv')
def unk(pos, metric='push_UNK', grp='target'):
    x = UNK[(UNK.pos == pos) & (UNK.metric == metric) & (UNK.group == grp) & (UNK.cond == 'true') & (UNK.unit.astype(str).str.isdigit())].copy()
    x['L'] = x.unit.astype(int)
    return [(int(r.L), float(r.est), float(r.lo), float(r.hi)) for r in x.sort_values('L').itertuples()]
MB = pd.read_csv(R + 'summary_midband/stats.csv')
def mb(q, pos='PS'):
    x = MB[(MB.quantity == q) & (MB.pos == pos) & (MB.cond == 'true') & (MB.group == 'target') & (MB.unit.astype(str).str.isdigit())].copy()
    x['L'] = x.unit.astype(int)
    return [(int(r.L), float(r.est), float(r.lo), float(r.hi)) for r in x.sort_values('L').itertuples()]
Q4 = pd.read_csv(R + 'summary_latelayers/b2_q4_transplant.csv').set_index('arm')
P3B = pd.read_csv(R + 'summary_latelayers/b2_3b_path.csv')
def p3b(sender, receiver='J', pos='PS'):
    r = P3B[(P3B.pos == pos) & (P3B.sender == sender) & (P3B.receiver == receiver)].iloc[0]; return r

FX_W = r'$W=\sum_{l=56}^{63}(\mathrm{MLP}_l^{\mathrm{true}}-\mathrm{MLP}_l^{\mathrm{false}_0})\cdot u_{\mathrm{next}}/\sigma_{\mathrm{true}}$'
N_GATE = r'$n=300\ \mathrm{recognised\ papers}\ (\mathrm{fixed\!-\!rule\ test}),\ 921+921\ (\mathrm{matched\ test})$'
# ================================================================== 166 GH: section card
def gh():
    T = 'Where the answer is lost: the first-token gate'
    o = [sec_open(T, 'Summary · first-token gate'), ask('the title is read and delivered to the names by L52 — at which step of writing the name is the answer lost?')]
    blocks = [('Question', '#3C78B4', 'the information reaches both name positions by L52 (slides 139, 160–163). <b>Which writing step loses it</b>: the first name token (an initial for 3 in 4 authors) or the surname?'),
              ('What we did', '#6A7385', 'at the two name positions: the late-MLP push toward the next true name token, and what a probe can read; '
                                         'a <b>citation-matched</b> recognised vs not-recognised comparison; a surname-first prompt test; '
                                         'exploratory follow-ups (generation, relay and late-layer tests)'),
              ('What we found', '#2E7D46', 'surname position: title-specific push <b>+2.2</b> logits, <span class="mk">larger for recognised papers (+1.6)</span>; '
                                           'initial position: <b>≈ 0</b> for every paper (bounded); after a wrong first token the true surname follows in only <b>1.7%</b>'),
              ('What it means', '#B54708', '<span class="mk">the name is lost at a gate that is the same for every paper — the first token</span> — '
                                           'not because recognition is suppressed'),
              ('Open', '#7B5EA7', '<span class="ul">why the initial position’s MLPs do not write</span>; what the “key” of the relay is (backup slide 210)')]
    y = 104
    for i, (h, c, b) in enumerate(blocks):
        o.append(box(70, y, 640, h, b, c, 13.5)); y += 98 if i < 2 else 92
        if i < 4: o.append(f'<div style="position:absolute;left:380px;top:{y - 15}px;z-index:5;font-size:16px;color:#6A7385">↓</div>')
    # schematic: the gate
    sv = [svg_open('First-token gate: schematic'), t(750, 120, 'The two name positions (real tokens; chain prompt)', 14, INK, True)]
    s, xs, xe = chain(750, 132, hl=('P0', 'PS'), size=10.5)
    sv.append(s)
    x0, x1 = xs[I_P0][0], xs[I_PS][0]
    bx0, bx1 = 760, 1040
    sv.append(ln(x0, 158, bx0 + 75, 196, ORANGE, 1.6)); sv.append(ln(x1, 158, bx1 + 75, 196, BLUE, 1.6))
    sv.append(rc(bx0, 198, 150, 64, '#FCEBDD', ORANGE, 2, 8)); sv.append(t(bx0 + 75, 216, 'initial position', 13, ORANGE, 'middle', True))
    sv.append(t(bx0 + 75, 234, 'next token: ·Kar', 12, INK, 'middle')); sv.append(t(bx0 + 75, 253, 'late-MLP push ≈ 0', 13, LRED, 'middle', True))
    sv.append(rc(bx1, 198, 150, 64, '#E6EFF8', BLUE, 2, 8)); sv.append(t(bx1 + 75, 216, 'surname position', 13, BLUE, 'middle', True))
    sv.append(t(bx1 + 75, 234, 'next token: ·Co', 12, INK, 'middle')); sv.append(t(bx1 + 75, 253, 'late-MLP push +2.2', 13, GREEN, 'middle', True))
    sv.append(arrow(bx0 + 152, 230, bx1 - 4, 230, INK, 1.6, dash='5 3')); sv.append(t((bx0 + bx1 + 150) / 2, 222, 'then', 11.5, INK, 'middle'))
    # padlock at the initial
    px, py = bx0 + 18, 288
    sv.append(f'<path d="M{px - 9} {py - 4} v-8 a9 9 0 0 1 18 0 v8" fill="none" stroke="{LRED}" stroke-width="3"/>')
    sv.append(rc(px - 13, py - 4, 26, 20, LRED, LRED, 1, 3)); sv.append(t(px + 20, py + 11, 'the gate: same for every paper; the surname needs the initial', 12.5, LRED, 'start', True))
    # pages of the block
    sv.append(t(750, 414, 'In this block', 14, INK, True))
    pg = [('167', 'layer by layer: where it happens'), ('168', 'surname-first prompts; pieces unlock each other'), ('169', 'generation: the first token is the gate'),
          ('170', 'readable but not written at the initial'), ('171', 'recognised vs citation-matched papers'), ('172', 'two-stage relay L52–56 → L57–61'),
          ('173', '“unknown” component; late name-type signal'), ('174', 'So (section) + limits')]
    for i, (n, lab) in enumerate(pg):
        yy = 436 + i * 27
        sv.append(rc(750, yy - 14, 58, 22, '#fff', PEN, 1.2, 6)); sv.append(t(779, yy + 2, 'slide ' + n, 11.5, PEN, 'middle'))
        sv.append(t(818, yy + 2, lab, 13, INK))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(750, 312, 460, [FX_W], N_GATE, keys=['W > 0: the late MLPs push the next true name token']))
    o.append(tagabs('lsup', 'locked', 1060, 72)); o.append(tagabs('expl', 'exploratory', 1120, 72))
    o.append(so('<span class="mk">the answer is lost at the first name token</span>: the late MLPs push the surname (+2.2) but not the initial (≈ 0); '
                'slides 167–174 show the evidence step by step', [('lsup', 'locked'), ('expl', 'follow-ups exploratory')]))
    o.append(END)
    return ''.join(o)

# ================================================================== 167 GI: layer-by-layer process
def gi():
    T = 'Layer by layer: delivered to both name positions by L52, turned into a surname push in L57–L61 — never into an initial'
    o = [sec_open(T, 'Summary · first-token gate'), ask('what happens to the title’s information at the two name positions, layer by layer?')]
    def lx(l): return 300 + (l - 24) * 14.0 if l <= 52 else 692 + (l - 52) * 46.5
    sv = [svg_open('Layer timeline at the two name positions')]
    sv.append(t(70, 116, 'Layer timeline (real positions: surname position “.” → ·Co; initial position “:” → ·Kar)', 14, INK, True))
    for l in (24, 32, 40, 48, 52, 56, 57, 61, 63):
        sv.append(ln(lx(l), 128, lx(l), 352, '#E3E6EB', 1, '3 4')); sv.append(t(lx(l), 366, f'L{l}', 11.5, PEN, 'middle'))
    lanes = [('surname position', '“.” → ·Co', 150, BLUE), ('initial position', '“:” → ·Kar', 262, ORANGE)]
    for lab, sub, y, col in lanes:
        sv.append(rc(70, y - 4, 210, 70, '#fff', col, 2, 8)); sv.append(t(80, y + 18, lab, 14, col, bold=True)); sv.append(t(80, y + 38, sub, 12.5, INK))
        sv.append(ln(lx(24), y + 34, lx(63), y + 34, GREYL, 2))
    def seg(a, b, y, h, col, lab, q, op=0.75, tc='#fff', dash=None):
        ex = ' fill-opacity="%s"' % op + (f' stroke-dasharray="{dash}"' if dash else '')
        sv.append(rc(lx(a), y, lx(b) - lx(a), h, col, col, 1, 4, ex))
        sv.append(t((lx(a) + lx(b)) / 2, y + h / 2 + 4, lab, 11.5, tc, 'middle', True))
        sv.append(qmark(lx(a) + 2, y - 7, q))
    seg(24, 52, 162, 24, '#7FA6CF', 'title read and delivered', 1)
    seg(24, 52, 274, 24, '#E8B48A', 'title read and delivered', 1)
    seg(52, 56.6, 162, 24, '#5E8FC2', 'prepare', 2)
    seg(56.8, 61, 162, 24, BLUE, 'MLPs write surname', 3, 0.9)
    seg(60, 63, 196, 18, PURPLE, 'name comes next', 4, 0.8)
    seg(56, 63, 306, 24, '#F3D2D0', 'no title push toward the initial', 5, 1.0, LRED)
    seg(52, 56, 274, 24, '#C9CED6', '“unknown”', 6, 0.9, INK)
    seg(60, 63, 244, 18, PURPLE, 'name comes next', 4, 0.8)
    # relay arrow 2 -> 3
    sv.append(arrow(lx(54), 188, lx(58.5), 188, INK, 1.4))
    # initial -> surname dependency
    sv.append(f'<path d="M{lx(63) + 6:.1f} 318 C {lx(63) + 34:.1f} 280, {lx(63) + 34:.1f} 210, {lx(63) + 6:.1f} 176" fill="none" stroke="{INK}" stroke-width="1.8" stroke-dasharray="5 3" marker-end="url(#v79ak)"/>')
    sv.append(qmark(lx(63) + 30, 248, 7))
    sv.append(t(lx(63) - 4, 140, 'output', 11.5, PEN, 'end'))
    sv.append('</svg>')
    o.append(''.join(sv))
    items = [('1', 'Delivery', 'the title state arrives at <b>both</b> positions on time: put back at L52 restores <b>0.97</b> (surname) and <b>0.98</b> (initial) <span class="tg expl">exploratory</span>'),
             ('2', 'Prepare (L52–L56)', 'writes the title’s <b>topic</b> (cancer, atmosphere …), not names; at the surname position a push of <b>+0.54</b>, mostly MLP, largest at L54–L55 <span class="tg expl">exploratory</span>'),
             ('3', 'Write (L57–L61)', 'the MLPs read ② and turn it into the surname push: that path alone ≈ <b>100%</b>; without ②’s title part <b>−86%</b> <span class="tg expl">exploratory</span>'),
             ('4', 'Name type (L60–L62)', '“a person name comes next” forms only now: at L62 <b>0.53</b> of the top words are names, <b>0.30</b> initials <span class="tg expl">exploratory</span>')]
    items2 = [('5', 'Initial: not written', '<span class="mk">no title-specific late-MLP push toward the initial: <b>+0.07</b>, bounded within ±0.5</span>; surname <b>+2.2</b>; the title only lifts all logits <span class="tg lsup">locked</span>'),
              ('6', 'Initial: “unknown”', 'a small, stable push toward “Unknown / 未知”-type words (<b>+0.56</b>), the same for recognised and not; never said (0.36%) <span class="tg expl">exploratory</span>'),
              ('7', 'Initial → surname', '<span class="ul">a wrong first token ends it</span>: true surname <b>1.7%</b>; forced right one <b>17%</b> (control 3%); given the surname, the initial becomes predictable (<b>0.45</b>) <span class="tg expl">exploratory</span> <span class="tg lsup">locked</span>')]
    o.append(fxu(70, 376, 1140, [FX_W], N_GATE, keys=['W > 0: the late MLPs push the next true name token (⑤: W ≈ 0 at the initial)']))
    o.append(cats(70, 446, 560, items, 12.6)); o.append(cats(650, 446, 560, items2, 12.6))
    o.append(tagabs('lsup', 'locked ⑤ ⑦', 1000, 72)); o.append(tagabs('expl', 'exploratory ①–④ ⑥ ⑦', 1000, 96))
    o.append(so('<span class="mk">the information arrives at both positions, but only the surname position turns it into a push; the first token gets none</span>',
                [('lsup', 'locked ⑤'), ('expl', 'exploratory ①–④ ⑥')]))
    o.append(END)
    return ''.join(o)

# ================================================================== 168 GJ: surname-first formats (not supported) + pieces unlock each other (supported)
FMT_TOK = {'open': [')?↵', 'Authors', ':'], 'citation': [')?↵', 'In', '-text', '·citation', ':', '·('],
           'explicit': [')?↵', 'The', '·first', '·author', "'s", '·surname', ',', '·written', '·out', '·in', '·full', ',', '·is']}   # Qwen3 tokenizer, 40_v80/tok/tok_v80.json
def gj():
    T = 'A surname-first prompt does not unlock the author; once one name piece is given, the title makes the other predictable'
    o = [sec_open(T, 'Summary · first-token gate'), ask('if the first token is the problem, does asking for the surname first help — and does one name piece unlock the other?')]
    sv = [svg_open('Surname-first formats and piece unlocking: method, control, results'), t(70, 112, '① Method: three prompt endings after the same title (real tokens)', 14, INK, True)]
    rows = [('open (as before)', FMT_TOK['open'], PEN), ('citation', FMT_TOK['citation'], BLUE), ('explicit surname', FMT_TOK['explicit'], PURPLE)]
    for i, (lab, toks, col) in enumerate(rows):
        y = 124 + i * 29
        sv.append(t(70, y + 15, lab, 12.5, col, bold=True))
        s, xs, xe = tokrow(190, y, ['…', '0', '7'] + toks, None, 22, [('#EEF0F3', '#B8BFCA')] + [None] * (2 + len(toks)), 10.5)
        sv.append(s)
    sv.append(t(190, 218, 'same title before “…”; then greedy decoding: is the true first author’s surname written?', 11.5, INK))
    sv.append(t(780, 112, '② Control', 14, INK, True))
    for i, (h1, l1, col) in enumerate([('deleted / false_0 title', 'title-specific part', PEN), ('not recognised', 'difference-in-differences', '#8A94A6'),
                                       ('nothing given', 'first token, no hint', ORANGE)]):
        sv.append(rc(780 + i * 146, 124, 140, 44, '#fff', col, 2, 7)); sv.append(t(786 + i * 146, 141, h1, 12, col, bold=True)); sv.append(t(786 + i * 146, 159, l1, 10.5, INK))
    sv.append(t(780, 190, 'pieces test: teacher-force one name piece, read the rank of the next one', 12, INK))
    # ③ format bars
    r_open, r_cit, r_exp = a39r('F0', 'true'), a39r('S1', 'true'), a39r('S2', 'true')
    rows3 = [dict(label='open “Authors:”', est=r_open[0], lo=r_open[1], hi=r_open[2], col=PEN),
             dict(label='citation “(”', est=r_cit[0], lo=r_cit[1], hi=r_cit[2], col=BLUE, hl=True),
             dict(label='explicit surname', est=r_exp[0], lo=r_exp[1], hi=r_exp[2], col=PURPLE)]
    s3, pos3, sx3 = hbar(70, 262, 560, rows3, -0.01, 0.07, [0, 0.02, 0.04, 0.06], '③ Locked: true surname written − chance (recognised, greedy)', rowh=32, labw=150)
    sv.append(s3)
    sv.append(t(70, 392, 'change vs open: citation −0.022, explicit −0.027 (both below 0)', 12.5, LRED, bold=True))
    sv.append(qmark(pos3['citation “(”'][0] - 18, pos3['citation “(”'][1] - 17, 1))
    # ④ pieces
    u0, gs, gsd, gi_, gid, u0d = (a39s('r1 U0 first token | true | group A'), a39s('r1 GS->I first given token | true | group A'),
                                  a39s('r1 GS->I first given token | delete | group A'), a39s('r1 GI->S surname first token | true | group A'),
                                  a39s('r1 GI->S surname first token | delete | group A'), a39s('r1 U0 first token | delete | group A'))
    rows4 = [dict(label='initial, nothing given', est=u0[0], lo=u0[1], hi=u0[2], col='#E8B48A'),
             dict(label='initial, surname given', est=gs[0], lo=gs[1], hi=gs[2], col=ORANGE, hl=True),
             dict(label='  … same, no title', est=gsd[0], lo=gsd[1], hi=gsd[2], col='#C9CED6'),
             dict(label='surname, initial given', est=gi_[0], lo=gi_[1], hi=gi_[2], col=BLUE),
             dict(label='  … same, no title', est=gid[0], lo=gid[1], hi=gid[2], col='#C9CED6')]
    s4, pos4, sx4 = hbar(690, 262, 520, rows4, 0, 0.66, [0, 0.25, 0.5], '④ Locked: the next piece ranked first (recognised)', rowh=27, labw=160, fmt='{:.3f}')
    sv.append(s4)
    ya, yb = pos4['initial, nothing given'][1], pos4['initial, surname given'][1]; xb = sx4(0.60)
    sv.append(ln(xb - 6, ya, xb, ya, ORANGE, 2)); sv.append(ln(xb, ya, xb, yb, ORANGE, 2)); sv.append(ln(xb - 6, yb, xb, yb, ORANGE, 2))
    sv.append(t(xb + 4, (ya + yb) / 2 + 4, 'a +0.36', 13, ORANGE, bold=True)); sv.append(qmark(xb + 12, (ya + yb) / 2 - 14, 2))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 408, 560, [r'$\Delta_{\mathrm{fmt}}=\overline{(y_S-c_S)}-\overline{(y_{\mathrm{open}}-c_{\mathrm{open}})}$'],
                 r'$n=600\ \mathrm{recognised}+600\ \mathrm{not\ recognised\ papers}$', keys=['Δ_fmt > 0: the surname-first ending helps recognised papers']))
    o.append(fxu(690, 418, 520, [r'$a=r_1(\mathrm{initial}\,|\,\mathrm{surname})-r_1(\mathrm{initial}\,|\,\varnothing),\ b=a-a_{\mathrm{no\ title}}$'],
                 r'$n=596\ \mathrm{recognised\ papers}$', keys=['a > 0: knowing the surname makes the initial predictable']))
    o.append(cats(70, 486, 560, [('1', 'Result', 'neither surname-first ending helps: <b>−0.022</b> (citation, Holm CI [−0.047, +0.003], no effect) and <b>−0.027</b> (explicit, worse); same against not-recognised papers'),
                                 ('', 'Control', 'with a deleted or false title the rates fall to ≈ 0: the little that is written is title-specific'),
                                 ('', 'Caveat', '<span class="ul">the explicit ending often yields a single letter or a sentence (32%)</span> — by the locked guard not interpretable')], 12.8))
    o.append(cats(690, 486, 520, [('2', 'Result', 'given the surname, the initial is ranked first in <b>0.451</b> vs <b>0.096</b> with nothing given: <span class="mk">a <b>+0.356</b> [0.313, 0.398]</span>; '
                                  'title-specific part b <b>+0.247</b> [0.195, 0.299]'),
                                  ('', 'Other way', 'given the initial, the surname <b>0.185</b> (no title <b>0.030</b>)'),
                                  ('', 'So', 'the pieces unlock each other once one is given; <span class="ul">neither comes out on its own</span>')], 12.8))
    o.append(tagabs('lnot', 'locked · not supported', 470, 238)); o.append(tagabs('lsup', 'locked · supported', 1065, 238))
    o.append(so('<span class="mk">a surname-first prompt does not unlock the author; once one name piece is given, the title makes the other predictable — the bottleneck is producing the first piece</span>',
                [('lnot', 'formats: locked · not supported'), ('lsup', 'pieces: locked · supported')]))
    o.append(END)
    return ''.join(o)

# ================================================================== 169 GK: generation battery (exploratory)
def gk():
    T = 'Exploratory: the title reaches the first-token position on time, but the first token is the gate — a wrong initial ends the retrieval'
    o = [sec_open(T, 'Summary · first-token gate'), ask('in generation, where is a recognised paper’s author lost: in delivery, at the first token, or at the surname?')]
    sv = [svg_open('Generation battery: method, trajectory, commitment'), t(70, 112, '① Method: chain prompt, read at both name positions; then force the first token', 14, INK, True)]
    s, xs, xe = chain(70, 124, hl=('P0', 'PS'))
    sv.append(s)
    x0, x1 = xs[I_P0][0], xs[I_PS][0]
    sv.append(t(x0, 162, 'initial position', 11.5, ORANGE, 'middle', True)); sv.append(t(x1 + 10, 162, 'surname position', 11.5, BLUE, 'middle', True))
    sv.append(t(70, 184, 'then: put the right (or the model’s own wrong) first token at ·Kar and let the model continue greedily', 11.5, PURPLE, bold=True))
    sv.append(t(70, 202, 'title-specific signal TS = m(true title) − m(false_0), m = log10(1/rank) of the true next name token', 12, INK))
    sv.append(t(790, 112, '② Control', 14, INK, True))
    for i, (h1, l1, col) in enumerate([('false_0 / no title', 'same chain', PEN), ('not recognised', 'control papers', '#8A94A6'), ('wrong first token', 'model’s own top pick', PURPLE)]):
        sv.append(rc(790 + i * 142, 124, 136, 44, '#fff', col, 2, 7)); sv.append(t(796 + i * 142, 141, h1, 12, col, bold=True)); sv.append(t(796 + i * 142, 159, l1, 10.5, INK))
    ps, p0 = g1('PS'), g1('P0')
    s2, sx2, sy2 = linechart(110, 236, 520, 170, 40, 63, -0.05, 1.15, [40, 44, 48, 52, 56, 60, 63], [0, 0.5, 1.0],
                             [dict(name='surname position', pts=ps, col=BLUE, label_at=(53, -16)),
                              dict(name='initial position', pts=p0, col=ORANGE, label_at=(59, -14))],
                             '③ Trajectory: TS by layer (logit lens, recognised)', 'TS (m)',
                             bands=[(48, 52, 'delivered: put-back 0.97 / 0.98 at L52', GREEN, 0.10)], vlines=[(57, 'L57', PURPLE, 30)], yfmt='{:.1f}')
    sv.append(s2)
    sv.append(circ(sx2(63), sy2(ps[-1][1]), 9, BLUE, 3)); sv.append(t(sx2(63) + 10, sy2(ps[-1][1]) + 4, f'{ps[-1][1]:.2f}', 13, BLUE, bold=True))
    sv.append(circ(sx2(63), sy2(p0[-1][1]), 9, ORANGE, 3)); sv.append(t(sx2(63) + 10, sy2(p0[-1][1]) + 4, f'{p0[-1][1]:.2f}', 13, ORANGE, bold=True))
    sv.append(qmark(sx2(63) - 20, sy2(p0[-1][1]) - 18, 1))
    tt, tc, wt, wc, tf, td = g5('true_tok', 'target'), g5('true_tok', 'control'), g5('wrong_tok', 'target'), g5('wrong_tok', 'control'), g5('true_tok@false_0', 'target'), g5('true_tok@delete', 'target')
    rows = [dict(label='right first token, true title', est=tt[0], lo=tt[1], hi=tt[2], col=BLUE, hl=True, fmt='{:.3f}'),
            dict(label='  … not recognised', est=tc[0], lo=tc[1], hi=tc[2], col='#B8BFCA', fmt='{:.3f}'),
            dict(label='wrong first token, true title', est=wt[0], lo=wt[1], hi=wt[2], col=PURPLE, fmt='{:.3f}'),
            dict(label='right first token, false_0 title', est=tf[0], lo=tf[1], hi=tf[2], col='#8A94A6', fmt='{:.3f}'),
            dict(label='right first token, no title', est=td[0], lo=td[1], hi=td[2], col='#8A94A6', fmt='{:.3f}')]
    s3, pos3, sx3 = hbar(700, 246, 510, rows, 0, 0.25, [0, 0.1, 0.2], '④ Commitment: true surname written next', rowh=29, labw=200, fmt='{:.3f}')
    sv.append(s3); sv.append(qmark(pos3['wrong first token, true title'][0] + 70, pos3['wrong first token, true title'][1] - 14, 2))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 440, 560, [r'$\mathrm{TS}_l=m_l(\mathrm{true})-m_l(\mathrm{false}_0),\ m=\log_{10}(1/\mathrm{rank})$'],
                 r'$n=300\ \mathrm{recognised\ papers}\ (600\mathrm{-paper\ sample})$', keys=['TS > 0: the true title helps the true next name token']))
    o.append(fxu(700, 410, 510, [r'$\mathrm{rate}=P(\mathrm{first\ written\ surname}=\mathrm{true}\,|\,\mathrm{forced\ first\ token})$'],
                 r'$n=299\ \mathrm{recognised}+300\ \mathrm{not\ recognised\ papers}$', keys=['rate > 0: the surname follows from that first token']))
    o.append(cats(70, 500, 600, [('1', 'Result', 'the title-specific signal reaches the surname position strongly (<b>0.79</b> at the output) and the initial position only weakly (<b>0.20</b>); '
                                 'both get the title state on time (put-back <b>0.97 / 0.98</b> at L52)'),
                                 ('', 'Routing', 'the initial position is not starved of the title: it attends to it as much (0.076 vs 0.053)'),
                                 ('', 'Correction', '<span class="ul">an earlier “initial push ≈ 1/4 of the surname push” used each run’s own output scale</span>; '
                                  'on the fixed scale the initial gets <b>+0.09</b> (n.s.), the surname <b>+2.75</b> — locked on slide 170; the late-MLP neurons are distributed, not “sparse”')], 12.6))
    o.append(cats(700, 500, 510, [('2', 'Result', '<span class="mk">a wrong first token ends the retrieval: true surname <b>1.7%</b> vs <b>17.1%</b> after the right one</span> (not recognised 3.0%)'),
                                  ('', 'Control', 'right first token but a false or no title: <b>0.3%</b> — the surname also needs the true title'),
                                  ('', 'Caveat', '<span class="ul">600-paper sample, post hoc, one prompt, teacher-forced chain</span>; the model’s own first token is right in only 6.7%')], 12.6))
    o.append(tagabs('expl', 'exploratory', 1130, 72))
    o.append(so('<span class="mk">the title state reaches the first-token position on time, but the first token is the gate: after a wrong initial the surname is almost never written</span>',
                [('expl', 'exploratory (rules written before the data)')]))
    o.append(END)
    return ''.join(o)

# ================================================================== 170 GL: addendum 40, readable but not written (locked)
def gl():
    T = 'Readable but not written: at the initial position the late MLPs write no title-specific push; at the surname position they write +2.2'
    o = [sec_open(T, 'Summary · first-token gate'), ask('at the first name token, is the author information missing, or present but not written into the token?')]
    sv = [svg_open('Readable but not written: method, per-layer push, test values'), t(70, 112, '① Method: two read-outs at both positions (fresh 600 papers)', 14, INK, True)]
    s, xs, xe = chain(70, 150, hl=('P0', 'PS'))
    sv.append(s)
    x0, x1 = xs[I_P0][0], xs[I_PS][0]
    sv.append(rc(xs[2][0] - 14, 124, x1 + 20 - xs[2][0] + 14, 20, ORANGE, ORANGE, 1, 4, ' fill-opacity="0.18"')); sv.append(t(xs[2][0] - 8, 138, 'L56–L63 MLP outputs', 11.5, ORANGE, bold=True))
    sv.append(arrow(x0, 144, x0, 150, ORANGE, 1.4)); sv.append(arrow(x1, 144, x1, 150, BLUE, 1.4))
    sv.append(t(x0, 190, 'push on ·Kar', 11.5, ORANGE, 'middle', True)); sv.append(t(x1 + 16, 190, 'push on ·Co', 11.5, BLUE, 'middle', True))
    sv.append(t(70, 210, 'push W = late-MLP output · true next token’s output direction; probe P = can the first author be read out (vs same-given-name decoys)', 11.5, INK))
    sv.append(t(790, 112, '② Control', 14, INK, True))
    for i, (h1, l1, col) in enumerate([('true − false_0 title', 'title-specific part', PEN), ('fixed output scale', 'the true run’s final norm', GREEN), ('own scale (check)', 'each run its own', '#8A94A6')]):
        sv.append(rc(790 + i * 142, 124, 136, 44, '#fff', col, 2, 7)); sv.append(t(796 + i * 142, 141, h1, 12, col, bold=True)); sv.append(t(796 + i * 142, 159, l1, 10.5, INK))
    ps, p0 = a40_curve('D_fixed', 'PS'), a40_curve('D_fixed', 'P0')
    s2, sx2, sy2 = linechart(110, 250, 520, 160, 50, 63, -0.35, 0.7, [50, 52, 54, 56, 58, 60, 63], [-0.2, 0, 0.2, 0.4, 0.6],
                             [dict(name='surname position', pts=ps, col=BLUE, label_at=(58, -16)),
                              dict(name='initial position', pts=p0, col=ORANGE, label_at=(54, 24))],
                             '③ Push per MLP layer (true − false_0, fixed scale)', 'logit', bands=[(56, 63, 'summed: W (L56–L63)', ORANGE, 0.09)],
                             hlines=[(0, '0', INK, '2 3')], yfmt='{:.1f}')
    sv.append(s2); sv.append(circ(sx2(60), sy2(ps[10][1]), 9, BLUE, 3)); sv.append(t(sx2(60) + 10, sy2(ps[10][1]) - 6, 'L60 +0.51', 12.5, BLUE, bold=True))
    rows = [dict(label='surname − initial', est=2.163, lo=1.674, hi=2.666, col=PURPLE, hl=True),
            dict(label='surname position', est=2.234, lo=1.777, hi=2.713, col=BLUE),
            dict(label='initial position', est=0.072, lo=-0.247, hi=0.387, col=ORANGE, hl=True),
            dict(label='initial, own scale', est=0.567, lo=0.317, hi=0.798, col='#B8BFCA', hatch=True, note='  scale artefact')]
    s3, pos3, sx3 = hbar(700, 258, 510, rows, -0.6, 3.0, [0, 1, 2, 3], '④ Locked: summed push W (recognised)', rowh=31, labw=130, fmt='{:+.3f}')
    sv.append(s3)
    sv.append(rc(sx3(-0.5), 254, sx3(0.5) - sx3(-0.5), 128, RED, 'none', 0, 0, ' fill-opacity="0.12"')); sv.append(t(sx3(0), 410, 'shaded ±0.5 = “no push” bound', 11.5, RED, 'middle'))
    sv.append(qmark(pos3['initial position'][0] - 22, pos3['initial position'][1] - 14, 1))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 436, 560, [r'$D_l=(\mathrm{MLP}_l^{\mathrm{true}}-\mathrm{MLP}_l^{\mathrm{false}_0})\cdot u_{\mathrm{next}}/\sigma_{\mathrm{true}},\ W=\sum_{l=56}^{63}D_l$'],
                 r'$n=300\ \mathrm{recognised\ papers}\ (\mathrm{fresh\ sample})$', keys=['W > 0: the late MLPs push the true next name token']))
    o.append(fxu(700, 420, 510, [r'$\mathrm{test}_1=W_{\mathrm{sur}}-W_{\mathrm{init}},\ \mathrm{test}_2:\ |W_{\mathrm{init}}|<0.5,\ \mathrm{test}_3:\ P_{\mathrm{init}}>0$'],
                 r'$n=300\ \mathrm{recognised\ papers},\ \mathrm{Holm\ over\ 3}$', keys=['W_init ≈ 0: no title-specific push toward the initial']))
    o.append(cats(70, 530, 600, [('1', 'Result', '<span class="mk">initial position <b>+0.072</b> [−0.247, +0.387], inside ±0.5</span>; surname position <b>+2.234</b>; difference <b>+2.163</b> [1.674, 2.666]'),
                                 ('', 'Readable', 'the probe still reads the first author at the initial position: <b>+0.031</b> [0.009, 0.055] — readable, but not written'),
                                 ('', 'Control', 'not-recognised papers: initial +0.158, surname +0.789 (compared properly on slide 171)')], 12.6))
    o.append(cats(700, 530, 510, [('', 'Caveat', '<span class="ul">the push must be scored on one fixed scale</span>: each run’s own scale lifts the initial to +0.57 (artefact); '
                                   'true vs no title cannot be compared on the fixed scale (norm ratio 1.29)'),
                                  ('', 'Caveat', '<span class="ul">“readable” comes mostly from given-name-first authors</span> (+0.096, n 74) and is not specific to recognition (slide 171); '
                                   'weak probe (±0.03); direct effects only; teacher forcing')], 12.6))
    o.append(tagabs('lsup', 'locked · supported (all three)', 1010, 72))
    o.append(so('<span class="mk">readable but not written: at the initial position the late MLPs write no title-specific push; at the surname position they write +2.2</span>',
                [('lsup', 'locked · supported')]))
    o.append(END)
    return ''.join(o)

# ================================================================== 171 GM: addendum 41, citation-matched recognised vs not (locked)
BINS = [('0–2', '100'), ('3–4', '100'), ('5–8', '100'), ('9–16', '100'), ('17–32', '100'), ('33–64', '100'), ('65–128', '100'),
        ('129–256', '95'), ('257–512', '75'), ('513–1k', '22'), ('1k–2k', '29')]
def gm():
    T = 'Recognition shows up at the surname step (larger push than citation-matched papers); the initial step is silent for both'
    o = [sec_open(T, 'Summary · first-token gate'), ask('is “readable but not written” specific to recognised papers, once citations are matched?')]
    sv = [svg_open('Citation-matched recognised vs not: method, push by group, name type'), t(70, 112, '① Method: same read-outs as slide 170; 11 citation bins, equal counts', 14, INK, True)]
    for i, (lab, n) in enumerate(BINS):
        x = 70 + i * 57
        sv.append(rc(x, 124, 53, 22, '#E6EFF8', BLUE, 1.2, 3)); sv.append(rc(x, 148, 53, 22, '#F0F1F4', PEN, 1.2, 3))
        sv.append(t(x + 26.5, 139, 'T ' + n, 10.5, BLUE, 'middle')); sv.append(t(x + 26.5, 163, 'C ' + n, 10.5, PEN, 'middle'))
        sv.append(t(x + 26.5, 184, lab, 10, INK, 'middle'))
    sv.append(t(70, 204, 'T = recognised, C = not recognised; within each bin papers are paired by citations (921 + 921 papers)', 11.5, INK))
    sv.append(t(730, 112, '② Control: the difference within each bin', 14, INK, True))
    sv.append(rc(730, 124, 480, 46, '#FFF6DC', ORANGE, 1.5, 8))
    sv.append(t(740, 142, 'TC = mean over bins of (T − C), equal bin weights', 12.5, INK, bold=True))
    sv.append(t(740, 161, 'surname − initial push · initial push · probe at the initial', 12, INK))
    rows = [dict(label='surname − initial, recognised', est=2.214, lo=1.915, hi=2.509, col=BLUE, hl=True),
            dict(label='surname − initial, not recognised', est=0.804, lo=0.556, hi=1.051, col='#9DB8D6'),
            dict(label='initial push, recognised', est=0.246, lo=0.068, hi=0.442, col=ORANGE),
            dict(label='initial push, not recognised', est=0.169, lo=0.005, hi=0.332, col='#E8B48A')]
    s3, pos3, sx3 = hbar(70, 250, 590, rows, -0.6, 3.0, [0, 1, 2, 3], '③ Locked: summed late-MLP push by group', rowh=31, labw=215)
    sv.append(s3)
    xb = sx3(2.75)
    for (a, b, lab, col, q) in [('surname − initial, recognised', 'surname − initial, not recognised', 'TC +1.56', PURPLE, 1),
                                ('initial push, recognised', 'initial push, not recognised', 'TC −0.07 (±0.5)', RED, 2)]:
        ya, yb = pos3[a][1], pos3[b][1]
        sv.append(ln(xb - 6, ya, xb, ya, col, 2)); sv.append(ln(xb, ya, xb, yb, col, 2)); sv.append(ln(xb - 6, yb, xb, yb, col, 2))
        sv.append(t(xb + 4, (ya + yb) / 2 + 4, lab, 12.5, col, bold=True)); sv.append(qmark(xb - 14, (ya + yb) / 2 - 1, q))
    rows4 = [dict(label='initial-first, recognised', est=-0.140, lo=-0.353, hi=0.077, col=ORANGE, sub='n 688 (75%)'),
             dict(label='initial-first, not recognised', est=0.014, lo=-0.186, hi=0.217, col='#E8B48A', sub='n 622'),
             dict(label='given-first, recognised', est=1.385, lo=1.000, hi=1.785, col=PURPLE, hl=True, sub='n 233'),
             dict(label='given-first, not recognised', est=0.470, lo=0.159, hi=0.764, col='#B9A6D6', sub='n 294')]
    s4, pos4, sx4 = hbar(730, 250, 480, rows4, -0.5, 2.0, [0, 1, 2], '④ Initial push by first-token type', rowh=31, labw=180)
    sv.append(s4); sv.append(qmark(pos4['given-first, recognised'][0] + 74, pos4['given-first, recognised'][1] - 14, 3))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 386, 590, [r'$\mathrm{TC}=\frac{1}{11}\sum_{b}\left(\bar W_{T,b}-\bar W_{C,b}\right),\ W=\sum_{l=56}^{63}D_l$'],
                 r'$n=921\ \mathrm{recognised}+921\ \mathrm{not\ recognised\ papers},\ 11\ \mathrm{bins}$', keys=['TC > 0: the push is larger for recognised papers']))
    o.append(fxu(730, 386, 480, [r'$W_{\mathrm{init}}\ \mathrm{by\ type\ of\ the\ first\ name\ token}$'],
                 r'$n=688+233\ \mathrm{recognised},\ 622+294\ \mathrm{not}$', keys=['W_init > 0: the initial position does get a push']))
    o.append(cats(70, 468, 600, [('1', 'Result', '<span class="mk">recognised papers get a larger surname push: TC <b>+1.56</b> [Holm 0.98, 2.13]</span> (2.21 vs 0.80); larger the more cited (+0.33 per doubling)'),
                                 ('2', 'Result', 'the initial push does not differ: TC <b>−0.07</b> [Holm −0.44, +0.32], inside ±0.5 — silent for both groups'),
                                 ('', 'Readable', '<span class="ul">readability at the initial is not recognition-specific</span>: probe <b>+0.036</b> vs <b>+0.022</b>, TC <b>+0.008</b> [−0.014, 0.031] (not supported)')], 12.6))
    o.append(cats(730, 468, 480, [('3', 'Name type', 'the silent initial is carried by initial-first names (75%); given-name-first authors do get an initial push '
                                  '(<b>+1.39</b> vs <b>+0.47</b>, TC +0.90)'),
                                  ('', 'Caveat', '<span class="ul">“recognised” = Stage 10/11 output</span>; few high-citation pairs (22 + 29); teacher forcing; direct effects only')], 12.6))
    o.append(tagabs('lsup', 'locked · supported ① ②', 470, 238)); o.append(tagabs('lnot', 'locked · not supported (readable)', 1000, 72))
    o.append(tagabs('desc', 'name type: pre-specified, descriptive', 960, 238))
    o.append(so('<span class="mk">recognition shows up at the surname step; the initial step is silent for recognised and citation-matched papers alike</span>',
                [('lsup', 'surname push, silent initial: locked · supported'), ('lnot', 'readable initial: not supported')]))
    o.append(END)
    return ''.join(o)

# ================================================================== 172 GN: two-stage relay + late layers' jobs (exploratory)
def gn():
    T = 'Exploratory: a two-stage relay — L52–56 prepare from the title, the L57–61 MLPs read that write and turn it into the surname'
    o = [sec_open(T, 'Summary · first-token gate'), ask('what happens at the surname position between “title read” (L52) and “name written” (L57–L61)?')]
    sv = [svg_open('Two-stage relay: method, path shares, identity job by layer'), t(70, 112, '① Method: swap band A’s title write only on its way into band B', 14, INK, True)]
    s, xs, xe = chain(160, 124, hl=('PS',))
    sv.append(s); sv.append(t(70, 139, 'tokens', 12, PEN))
    x1 = xs[I_PS][0]
    for i, (lab, col, txt) in enumerate([('L57–L61', BLUE, 'band B: MLPs (receivers)'), ('L52–L56', '#7FA6CF', 'band A: attention + MLP writes (sender)')]):
        y = 152 + i * 26
        sv.append(t(70, y + 15, lab, 12, INK, bold=True)); sv.append(rc(160, y, xe - 160, 22, '#FBFAF5', '#D5D9E0', 1, 3))
        sv.append(rc(x1 - 14, y + 2, 28, 18, col, col, 1, 3, ' fill-opacity="0.85"')); sv.append(t(x1 + 22, y + 15, txt, 11.5, col, bold=True))
    sv.append(f'<path d="M{x1 - 18:.1f} 189 C {x1 - 60:.1f} 182, {x1 - 60:.1f} 170, {x1 - 18:.1f} 164" fill="none" stroke="{ORANGE}" stroke-width="2" marker-end="url(#v79ak)"/>')
    sv.append(t(x1 - 64, 210, 'only band B’s MLP inputs see the false_0 write', 11.5, ORANGE, 'end', True))
    sv.append(t(790, 112, '② Control', 14, INK, True))
    for i, (h1, l1, col) in enumerate([('remove band A’s title part', 'band-B push left?', PEN), ('transplant true outputs', 'into the false_0 run', GREEN), ('not recognised', 'same tests', '#8A94A6')]):
        sv.append(rc(790 + i * 142, 124, 136, 44, '#fff', col, 2, 7)); sv.append(t(796 + i * 142, 141, h1, 11.5, col, bold=True)); sv.append(t(796 + i * 142, 159, l1, 10.5, INK))
    ja, jm, jt = p3b('A_all'), p3b('A_mlp'), p3b('A_attn')
    def shr(r): return float(r.PE_push) / float(r.TS_r)
    q4 = Q4
    rows = [dict(label='path: band A → band-B MLP inputs', est=shr(ja), lo=None, hi=None, col=BLUE, hl=True, note='  [1.00, 1.16]'),
            dict(label='  … band A’s MLPs only', est=shr(jm), lo=None, hi=None, col='#5E8FC2', note='  [0.89, 1.06]'),
            dict(label='  … band A’s attention only', est=shr(jt), lo=None, hi=None, col='#9DB8D6', note='  [0.22, 0.30]'),
            dict(label='band-B push lost without band A’s title part', est=1.402 / 1.632, lo=None, hi=None, col=ORANGE),
            dict(label='transplant band A alone', est=float(q4.loc['A', 'R_gold']), lo=float(q4.loc['A', 'R_gold_lo']), hi=float(q4.loc['A', 'R_gold_hi']), col=GREEN),
            dict(label='transplant band B alone', est=float(q4.loc['B', 'R_gold']), lo=float(q4.loc['B', 'R_gold_lo']), hi=float(q4.loc['B', 'R_gold_hi']), col='#7DB38E'),
            dict(label='transplant A + B', est=float(q4.loc['A+B', 'R_gold']), lo=float(q4.loc['A+B', 'R_gold_lo']), hi=float(q4.loc['A+B', 'R_gold_hi']), col='#3F7F55')]
    s3, pos3, sx3 = hbar(70, 248, 620, rows, 0, 1.25, [0, 0.5, 1.0], '③ Surname position, recognised: share explained / restored', rowh=24, labw=270, fmt='{:.2f}')
    sv.append(s3); sv.append(qmark(pos3['path: band A → band-B MLP inputs'][0] + 96, pos3['path: band A → band-B MLP inputs'][1] - 12, 1))
    idp, id0 = q2('PS'), q2('P0')
    s4, sx4, sy4 = linechart(780, 258, 410, 150, 50, 63, -0.1, 0.3, [50, 52, 54, 56, 58, 60, 63], [0, 0.1, 0.2, 0.3],
                             [dict(name='surname position', pts=idp, col=BLUE, label_at=(52, -18)),
                              dict(name='initial position', pts=id0, col=ORANGE, label_at=(58, 16))],
                             '④ Each MLP’s job: “identity” (z)', 'z', bands=[(57, 61, 'band B', BLUE, 0.08), (52, 56, 'band A', '#7FA6CF', 0.06)],
                             hlines=[(0, '0', INK, '2 3')], yfmt='{:.1f}')
    sv.append(s4); sv.append(circ(sx4(56), sy4(idp[6][1]), 8, BLUE, 3)); sv.append(qmark(sx4(56) - 4, sy4(idp[6][1]) - 18, 2))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 432, 620, [r'$\mathrm{share}=\Delta\mathrm{push}_{B}(\mathrm{path})\,/\,\mathrm{TS}_{B},\ R=\sum(\ell_{\mathrm{arm}}-\ell_F)/\sum(\ell_T-\ell_F)$'],
                 r'$n=300\ \mathrm{recognised}+300\ \mathrm{not\ recognised\ papers}$', keys=['share ≈ 1: band B’s push runs through band A’s write']))
    o.append(fxu(780, 432, 430, [r'$z=\Delta(\mathrm{true\ name\ vs\ others})\,/\,\mathrm{SD},\ \mathrm{true}-\mathrm{false}_0$'],
                 r'$n=300\ \mathrm{recognised\ papers}$', keys=['z > 0: the layer’s title write favours the true name']))
    o.append(cats(70, 494, 620, [('1', 'Result', '<span class="mk">band B’s surname push runs through band A’s write: the path alone explains <b>1.07</b> of it</span> (band A’s MLPs <b>0.97</b>, attention <b>0.26</b>); '
                                 'without band A’s title part band B loses <b>86%</b>; it never rises → transformation, not cancellation'),
                                 ('', 'Control', '<span class="ul">general, not recognition-specific</span>: not-recognised papers depend on band A as well (T − C −0.33, n.s.); transplants T ≈ C'),
                                 ('', 'Caveat', '<span class="ul">blocks overlap</span> (single blocks add up to more than the joint effect); one position, one false title; what the “key” is stays open')], 12.4))
    o.append(cats(780, 494, 430, [('2', 'Jobs', 'at the surname position every MLP from L52 to L63 favours the true name (largest L55–L56, L60); '
                                  'at the initial position the title write mainly <b>lifts all logits</b> (confidence), not the true initial'),
                                  ('', 'Note', 'all tokens converge in the last layers in any transformer — the finding is the relay, not “late work”')], 12.4))
    o.append(tagabs('expl', 'exploratory', 1130, 72))
    o.append(so('<span class="mk">two-stage relay: L52–56 process the title content; the L57–61 MLPs read that write and turn it into the surname</span> — general, not recognition-specific',
                [('expl', 'exploratory (rules written before the data)')]))
    o.append(END)
    return ''.join(o)

# ================================================================== 173 GO: "unknown" component at the initial + late name-type signal (exploratory)
def go():
    T = 'Exploratory: the initial position carries a small, stable “unknown” component; the “a name comes next” signal forms only at L60–L62'
    o = [sec_open(T, 'Summary · first-token gate'), ask('what do the layers write at the two name positions, read as words?')]
    sv = [svg_open('Writes read as words: method, unknown push, word categories'), t(70, 112, '① Method: read each layer’s write through the output word list', 14, INK, True)]
    s, xs, xe = chain(70, 124, hl=('P0', 'PS'))
    sv.append(s)
    x0, x1 = xs[I_P0][0], xs[I_PS][0]
    sv.append(arrow(x0, 148, x0, 168, ORANGE)); sv.append(arrow(x1, 148, x1, 168, BLUE))
    cat = [('name', BLUE), ('initial', PURPLE), ('format', GREEN), ('“unknown”', ORANGE), ('other', '#8A94A6')]
    for i, (c, col) in enumerate(cat):
        sv.append(rc(70 + i * 92, 176, 86, 22, '#fff', col, 1.6, 6)); sv.append(t(113 + i * 92, 191, c, 12, col, 'middle', True))
    sv.append(t(540, 191, '← top-50 words of w_l = resid_l − resid_l−1', 11.5, INK))
    sv.append(t(790, 112, '② Control', 14, INK, True))
    for i, (h1, l1, col) in enumerate([('random directions', '200, same norm', '#8A94A6'), ('not recognised', 'same reads', PEN), ('true vs false_0', 'title-specific part', ORANGE)]):
        sv.append(rc(790 + i * 142, 124, 136, 44, '#fff', col, 2, 7)); sv.append(t(796 + i * 142, 141, h1, 12, col, bold=True)); sv.append(t(796 + i * 142, 159, l1, 10.5, INK))
    u0, us = unk('P0'), unk('PS')
    s3, sx3, sy3 = linechart(110, 252, 520, 150, 50, 62, -0.2, 1.6, [50, 52, 54, 56, 58, 60, 62], [0, 0.5, 1.0, 1.5],
                             [dict(name='initial position', pts=u0, col=ORANGE, label_at=(57, -12)),
                              dict(name='surname position', pts=us, col=BLUE, label_at=(56, 16))],
                             '③ Push toward “unknown”-type words, by layer', 'logit', bands=[(52, 56, 'band L52–L56, summed: +0.56', ORANGE, 0.10)],
                             hlines=[(0, '0', INK, '2 3')], yfmt='{:.1f}')
    sv.append(s3); sv.append(circ(sx3(54), sy3(u0[4][1]), 8, ORANGE, 3)); sv.append(qmark(sx3(54) - 2, sy3(u0[4][1]) - 18, 1))
    sv.append(t(sx3(61) - 6, sy3(1.25), 'both rise at L61–L62', 11.5, INK, 'end'))
    nm, ini, fm = mb('share_name'), mb('share_initial'), mb('share_format')
    s4, sx4, sy4 = linechart(760, 252, 430, 150, 50, 62, 0, 0.6, [50, 52, 54, 56, 58, 60, 62], [0, 0.2, 0.4, 0.6],
                             [dict(name='names', pts=nm, col=BLUE, ci=True, label_at=(58, -10)),
                              dict(name='initials', pts=ini, col=PURPLE, ci=True, label_at=(59, -12)),
                              dict(name='format', pts=fm, col=GREEN, ci=True, label_at=(56, -6))],
                             '④ Surname position: word types in the top 50', 'share', bands=[(60, 62, '', PURPLE, 0.10)],
                             hlines=[(0.117, 'random', '#8A94A6', '4 3')], yfmt='{:.1f}')
    sv.append(s4)
    sv.append(circ(sx4(62), sy4(nm[-1][1]), 8, BLUE, 3)); sv.append(t(sx4(62) - 10, sy4(nm[-1][1]) - 8, f'{nm[-1][1]:.2f}', 12.5, BLUE, 'end', True))
    sv.append(circ(sx4(62), sy4(ini[-1][1]), 8, PURPLE, 3)); sv.append(t(sx4(62) - 10, sy4(ini[-1][1]) + 4, f'{ini[-1][1]:.2f}', 12.5, PURPLE, 'end', True))
    sv.append(qmark(sx4(62) + 14, sy4(nm[-1][1]) + 2, 2)); sv.append(t(sx4(61), sy4(0.45), 'L60–L62', 11.5, PURPLE, 'middle', True))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 428, 560, [r'$\mathrm{push}_{\mathrm{unk}}=\overline{w_l\cdot u_{w}}\ \mathrm{over\ 34\ unknown\!-\!type\ words}$'],
                 r'$n=300\ \mathrm{recognised\ papers},\ \mathrm{true\ title}$', keys=['push > 0: the layer writes toward “unknown”-type words']))
    o.append(fxu(760, 428, 450, [r'$\mathrm{share}_c=\#\{\mathrm{top}\ 50\ \mathrm{words\ of}\ w_l\ \mathrm{in}\ c\}/50$'],
                 r'$n=300\ \mathrm{recognised\ papers},\ \mathrm{true\ title}$', keys=['share > random: the write already looks like a name']))
    o.append(cats(70, 492, 620, [('1', 'Result', 'at the initial position band L52–L56 pushes toward “Unknown / 未知 / None”-type words: <b>+0.56</b> [0.52, 0.60] (surname position +0.09)'),
                                 ('', 'Control', 'recognised ≈ not recognised (T − C <b>−0.05</b> [−0.10, +0.004]): not a sign of recognition'),
                                 ('', 'Caveat', '<span class="ul">the model does not actually say “unknown”</span>: these words get <b>0.36%</b> of the output; heuristic word sets')], 12.5))
    o.append(cats(760, 492, 450, [('2', 'Result', 'L52–L56 writes look like random directions in word space; names and initials take over only at <b>L60–L62</b> '
                                  '(L62: names <b>0.53</b>, initials <b>0.30</b>, format 0.08)'),
                                  ('', 'So', 'from the content side the “format layer” is late — the cutting tests could not locate it (slide 55); <span class="ul">exploratory, heuristic categories</span>')], 12.5))
    o.append(tagabs('expl', 'exploratory', 1130, 72))
    o.append(so('<span class="mk">the initial position carries a small “unknown” component, the same for every paper; the “a name comes next” signal forms only at L60–L62</span>',
                [('expl', 'exploratory (rules written before the data)')]))
    o.append(END)
    return ''.join(o)

# ================================================================== 174 GP: So (section)
def gp():
    T = 'So (section): the name is lost at a first-token gate that is the same for every paper'
    o = [sec_open(T, 'Summary · first-token gate'), ask('putting slides 166–173 together, what do “recognised but not said” and the gate mean?')]
    blocks = [('Gate (main result)', '#3C78B4', '<span class="mk">the answer is lost at the first name token</span>: the late MLPs write a title-specific push toward the surname '
                                                '(<b>+2.2</b> logits) but none toward the initial (<b>≈ 0</b>, bounded)', 'lsup', 'locked · supported'),
              ('Recognition', '#2E7D46', 'recognised papers get a larger surname push than citation-matched ones (<b>+1.6</b>); the initial step is silent for both; '
                                         'the surname depends on the initial → <span class="mk">a gate that is the same for every paper, not suppressed recognition</span>', 'lsup', 'locked · supported'),
              ('Relay', '#B54708', 'L52–56 process the title content; the L57–61 MLPs read that write and turn it into the surname (path alone <b>≈ 100%</b> of their push); '
                                   'general, not recognition-specific', 'expl', 'exploratory'),
              ('Pieces', '#7B5EA7', 'once one name piece is given the title makes the other predictable (surname → initial <b>0.45</b>; initial → surname <b>0.17</b>), '
                                    'but <span class="ul">neither comes out on its own</span>', 'lsup', 'locked (0.45) · exploratory (0.17)')]
    y = 104
    for i, (h, c, b, tc, tx) in enumerate(blocks):
        o.append(box(70, y, 610, h, b + f' <span class="tg {tc}">{E(tx)}</span>', c, 13.2)); y += 104
        if i < 3: o.append(f'<div style="position:absolute;left:370px;top:{y - 16}px;z-index:5;font-size:16px;color:#6A7385">↓</div>')
    # two-column schematic: recognised vs citation-matched, at the two steps
    sv = [svg_open('So (section): two-column schematic'), t(720, 118, 'Two steps of writing the name, two groups (matched test, slide 171)', 14, INK, True)]
    sv.append(t(860, 146, 'recognised', 13.5, BLUE, 'middle', True)); sv.append(t(1080, 146, 'citation-matched', 13.5, PEN, 'middle', True))
    sv.append(t(720, 190, 'initial', 13, ORANGE, bold=True)); sv.append(t(720, 206, '(first token)', 11, INK))
    sv.append(t(720, 262, 'surname', 13, BLUE, bold=True))
    for cx, w0, ws in [(860, '+0.25', '+2.21'), (1080, '+0.17', '+0.80')]:
        sv.append(rc(cx - 90, 170, 180, 44, '#FCEBDD', ORANGE, 2, 8)); sv.append(t(cx, 198, 'initial push ' + w0, 13, LRED, 'middle', True))
        sv.append(rc(cx - 90, 240, 180, 44, '#E6EFF8', BLUE, 2, 8)); sv.append(t(cx, 268, 'surname − initial ' + ws, 13, GREEN if ws == '+2.21' else INK, 'middle', True))
        sv.append(arrow(cx, 215, cx, 238, INK))
    sv.append(t(970, 304, 'TC +1.56: recognition shows up here (surname step)', 12.5, PURPLE, 'middle', True))
    sv.append(t(970, 326, 'TC −0.07 at the initial: the same gate for both — the name is lost here', 12.5, LRED, 'middle', True))
    # limits
    sv.append(t(720, 368, 'Limits (must stay next to the result)', 14, INK, True))
    lim = ['“readable” at the initial is not recognition-specific', 'the silent initial is carried by initial-first names (75%)',
           'push on a fixed scale; true vs deleted title not comparable on it', '“recognised” = Stage 10/11 output; few high-citation pairs',
           'teacher forcing, one prompt format, direct effects only; weak probe']
    for i, s_ in enumerate(lim):
        yy = 392 + i * 27
        sv.append(rc(720, yy - 13, 18, 18, '#FFF0EE', LRED, 1.5, 9)); sv.append(t(729, yy + 1, '!', 12, LRED, 'middle', True)); sv.append(t(746, yy + 1, s_, 12.3, INK))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(cats(70, 530, 1140, [('', 'So', 'for recognised papers the model enters the name-writing step with more author information, but it sits in the surname step; '
                                  'the <span class="mk">first-token step does not push for any paper</span>, so the name is not said'),
                                  ('', 'Open', 'why the initial position’s MLPs do not write; what the “key” of the relay is — backup slide 210')], 13))
    o.append(so('<span class="mk">“recognised but not said” = more author information at the surname step + a first-token gate that is the same for every paper</span>',
                [('lsup', 'gate + recognition: locked'), ('expl', 'relay: exploratory')], kind='So (section)'))
    o.append(END)
    return ''.join(o)

# ================================================================== 210 GQ: backup, still to explain
def gq():
    T = 'Backup: still to explain after the first-token tests'
    o = [sec_open(T, 'Backup · open questions'), ask('which puzzles from the first-token tests are solved, narrowed or still open?')]
    P = [('1', 'Probe timing (surname early, initial late)', 'not replicated on the new sample', 'downgraded', '#8A94A6'),
         ('2', 'Opposite effects of name format', 'initial push depends on name type (given-first yes, initial-first no); readable in both (slide 171)', 'narrowed', ORANGE),
         ('3', 'True vs deleted title: −0.82 at the initial', 'mostly a scale effect (slide 170)', 'mostly solved', GREEN),
         ('4', 'The layers between “read” and “write”', 'two-stage relay (slide 172); what the “key” is stays unknown', 'partly open', ORANGE),
         ('5', 'Why the initial position’s MLPs do not write', 'the effect is locked (slide 170); the cause is unknown', 'open', LRED),
         ('6', '“A name comes next” forms only at L60–L62', 'supports a late format step from the content side; the cutting tests could not locate it (slide 173)', 'narrowed', ORANGE)]
    sv = [svg_open('Still to explain: icons and status labels')]
    for i, (n, h, d, st, col) in enumerate(P):
        y = 110 + i * 78
        sv.append(rc(70, y, 1140, 68, '#fff', '#D5D9E0', 1.2, 8))
        sv.append(t(100, y + 44, '①②③④⑤⑥'[int(n) - 1], 30, col, 'middle', True))
        sv.append(t(130, y + 27, h, 15, INK, bold=True)); sv.append(t(130, y + 51, d, 13, INK))
        sv.append(rc(1060, y + 20, 136, 28, col, col, 1, 14, ' fill-opacity="0.15"')); sv.append(t(1128, y + 39, st, 13, col, 'middle', True))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(cats(70, 586, 1140, [('', 'Note', 'all tokens converge in the last few layers in any transformer — <span class="ul">we do not write this as “all the work happens in the last layers”</span>; '
                                  'the findings are the relay and the silent first-token step')], 13))
    o.append(tagabs('expl', 'exploratory', 1130, 72))
    o.append(so('one locked effect has no cause yet (5), one mechanism has no “key” yet (4); the rest are narrowed or explained',
                [('expl', 'status: exploratory follow-ups')]))
    o.append(END)
    return ''.join(o)

NEW_PAGES = {166: gh, 167: gi, 168: gj, 169: gk, 170: gl, 171: gm, 172: gn, 173: go, 174: gp, 210: gq}
