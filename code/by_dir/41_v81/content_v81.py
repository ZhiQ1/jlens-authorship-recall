"""HTML v81 new pages (2026-12-06): exploratory follow-ups of the first-token gate (v81 175-180) + two backups (v81 217, 218).
Wording: ~/jlens_work/40_summary/summary_20261204.md (user-approved 2026-12-06 incl. the 2026-12-06 additions).
Numbers: /scratch/zhang.zhiqi2/jlens/381_stage13/summary_{gatetype,bandkey,twostage,secondmodel,givenfirst,aftersurname,keyvsname}/
(report.md / findings.md / CSVs); numcheck() below asserts every plotted number against the CSVs where a CSV exists.
Real Qwen3 tokens of the deck's running example (Coifman 2007), tokenised 2026-12-06 with the Qwen3-32B tokenizer (= Qwen3-14B tokenizer):
  chain  ')?↵ Authors : ·Kar in ·G . ·Co if man'     surname-first  ')?↵ Authors : ·Co if man , ·Kar in ·G .'
  citation ')?↵ In -text ·citation : ·( Co if man'  given-first example ')?↵ Authors : ·David ·Smith'
Plain names only on slides (sources -> script 备查)."""
import sys, html
sys.path.insert(0, '/home/zhang.zhiqi2/jlens_work/40_v80'); sys.path.insert(0, '/home/zhang.zhiqi2/jlens_work/39_v79')
sys.path.insert(0, '/home/zhang.zhiqi2/jlens_work/normalise_sample_20261122b')
from svgk import *                                   # read-only (v79 kit)
from content_v79 import cats                         # read-only
from addonly_lib import fxu                          # read-only
from content_v80 import sec_open, ask, so, tagabs, box, END, LRED   # read-only (v80 page furniture)
import pandas as pd
E = html.escape
R = '/scratch/zhang.zhiqi2/jlens/381_stage13/'
TAGTXT = 'Summary · first-token follow-ups'

# ------------------------------------------------------------------ number check against the CSVs
def numcheck():
    g = pd.read_csv(R + 'summary_gatetype/x1_stats.csv')
    def gv(q, s='all'): r = g[(g.quantity == q) & (g.stratum == s)].iloc[0]; return round(r.est, 3), round(r.lo, 3), round(r.hi, 3)
    assert gv('W_SF(F)') == (0.502, 0.274, 0.731); assert gv('W_CIT(F)') == (0.274, 0.051, 0.487)
    assert gv('W_chain(PS)') == (1.512, 1.182, 1.828); assert gv('W_chain(P0)') == (0.115, -0.104, 0.32)
    assert gv('W_SF(F) − W_chain(PS)') == (-1.01, -1.303, -0.705); assert gv('W_SF(F) − W_chain(P0)') == (0.387, 0.231, 0.542)
    assert gv('W_CIT(F) − W_chain(PS)') == (-1.238, -1.552, -0.909); assert gv('W_CIT(F) − W_chain(P0)') == (0.159, -0.062, 0.39)
    assert gv('W_SF(F)', 'target') == (0.788, 0.455, 1.119); assert gv('W_SF(F)', 'control') == (0.216, -0.073, 0.494)
    k = pd.read_csv(R + 'summary_bandkey/x2key_recovery.csv')
    def kv(st, d, q='R_Bp'): r = k[(k.set == st) & (k.donor == d) & (k.quantity == q)].iloc[0]; return round(r.estimate, 3), round(r.lo, 3), round(r.hi, 3)
    assert kv('b600 target (primary)', 'fict') == (0.714, 0.626, 0.795); assert kv('b600 target (primary)', 'tp6') == (0.433, 0.291, 0.549)
    assert kv('b600 target (primary)', 'f1') == (0.036, -0.112, 0.162); assert kv('bsa guarded (primary)', 'sa') == (0.934, 0.879, 0.985)
    assert kv('bsa guarded (primary)', 'tp') == (0.517, 0.406, 0.617)
    s = pd.read_csv(R + 'summary_aftersurname/stats.csv')
    def sv(q, st='all'): r = s[(s.quantity == q) & (s.stratum == st)].iloc[0]; return round(r.est, 3), round(r.lo, 3), round(r.hi, 3)
    assert sv('Δgold logit (true − false_0)') == (2.357, 2.071, 2.648); assert sv('attn L56–63 fixed scale') == (1.424, 1.215, 1.642)
    assert sv('MLP L56–63 fixed scale') == (-1.054, -1.399, -0.733); assert sv('MLP L56–63 own scale') == (0.204, 0.021, 0.38)
    assert sv('Δgold logit (true − false_0)', 'target') == (3.725, 3.242, 4.19); assert sv('Δgold logit (true − false_0)', 'control') == (0.99, 0.727, 1.27)
    assert sv('rms ratio true/false_0') == (1.157, 1.129, 1.187); assert sv('Δlog10 rank (true − false_0)') == (-0.248, -0.288, -0.212)
    return True

# ------------------------------------------------------------------ token rows (real Qwen3 tokens)
TK_CHAIN = ['…', ')?↵', 'Authors', ':', '·Kar', 'in', '·G', '.', '·Co', 'if', 'man']
TK_SF = ['…', ')?↵', 'Authors', ':', '·Co', 'if', 'man', ',', '·Kar', 'in', '·G', '.']
TK_CIT = ['…', ')?↵', 'In', '-text', '·citation', ':', '·(', 'Co', 'if', 'man']
TK_GF = ['…', ')?↵', 'Authors', ':', '·David', '·Smith']
OR_ = ('#FCEBDD', ORANGE); BL_ = ('#E6EFF8', BLUE); PU_ = ('#EFE8F7', PURPLE); GR_ = ('#EEF0F3', '#B8BFCA'); GN_ = ('#E8F3EC', GREEN)
def row(x, y, toks, hl, size=11, h=22):
    fills = [hl.get(i) for i in range(len(toks))]
    return tokrow(x, y, toks, None, h, fills, size)
def chip(x, y, w, h1, l1, col, fs1=12):
    return rc(x, y, w, 44, '#fff', col, 2, 7) + t(x + 6, y + 17, h1, fs1, col, bold=True) + t(x + 6, y + 35, l1, 10.5, INK)
def bound(sx, y0, h, lab='shaded ±0.5 = “no push” bound', ytxt=None):
    return (rc(sx(-0.5), y0 - 4, sx(0.5) - sx(-0.5), h + 8, RED, 'none', 0, 0, ' fill-opacity="0.10"') +
            t(sx(0), (ytxt or y0 + h + 30), lab, 11, RED, 'middle'))

FX_W = r'$W=\sum_{l=56}^{63}(\mathrm{MLP}_l^{\mathrm{true}}-\mathrm{MLP}_l^{\mathrm{false}_0})\cdot u_{\mathrm{gold}}/\sigma_{\mathrm{true}}$'

# ================================================================== 175 HA: gate type (position vs token type)
def ha():
    T = 'Exploratory: the silence belongs to the first answer slot — even a surname placed first gets little push'
    o = [sec_open(T, TAGTXT), ask('is the missing push at the first name token a property of the position (the first answer slot) or of the token type (an initial)?')]
    sv = [svg_open('Gate type: method with three prompt formats, push by format, paired differences'),
          t(70, 112, '① Method: the same 600 papers in three answer formats (real tokens)', 14, INK, True)]
    rows_ = [('chain (reference)', TK_CHAIN, {3: OR_, 7: BL_}, [(3, 'first slot → ·Kar (initial)', ORANGE), (7, 'not first → ·Co', BLUE)]),
             ('surname first, list', TK_SF, {3: PU_, 7: GR_}, [(3, 'first slot → ·Co (surname)', PURPLE)]),
             ('surname first, citation', TK_CIT, {6: PU_}, [(6, 'first slot → Co (surname)', PURPLE)])]
    for i, (lab, tk, hl, marks) in enumerate(rows_):
        y = 124 + i * 34
        sv.append(t(70, y + 15, lab, 12, INK, bold=True))
        s, xs, xe = row(225, y, tk, hl, 10.5, 22); sv.append(s)
        for mi, (j, txt, col) in enumerate(marks):
            sv.append(t(xe + 8, y + (15 if len(marks) == 1 else 9 + mi * 14), txt, 10.5, col, 'start', True))
    sv.append(t(790, 112, '② Control', 14, INK, True))
    for i, (h1, l1, col) in enumerate([('true − false_0 title', 'title-specific part', PEN), ('fixed output scale', 'the true run’s final norm', GREEN),
                                       ('same papers, paired', 'format A − format B', ORANGE)]):
        sv.append(chip(790 + i * 142, 124, 136, h1, l1, col))
    sv.append(t(790, 196, 'reading rule fixed first: first-slot push inside ±0.5 = position gate;', 11.5, INK))
    sv.append(t(790, 212, '≥ 1.0 with CI > 0 = token-type gate; otherwise partial', 11.5, INK))
    rows = [dict(label='surname, not first (chain)', est=1.512, lo=1.182, hi=1.828, col=BLUE),
            dict(label='surname in first slot (list)', est=0.502, lo=0.274, hi=0.731, col=PURPLE, hl=True),
            dict(label='surname in first slot (citation)', est=0.274, lo=0.051, hi=0.487, col='#A58BC9', hl=True),
            dict(label='initial in first slot (chain)', est=0.115, lo=-0.104, hi=0.320, col=ORANGE)]
    s3, pos3, sx3 = hbar(70, 250, 620, rows, -0.7, 2.0, [-0.5, 0, 0.5, 1.0, 1.5, 2.0], '③ Summed late-MLP push W by format (600 papers)', rowh=30, labw=215)
    sv.append(bound(sx3, 250, 120, ytxt=398)); sv.append(s3)
    sv.append(qmark(pos3['surname in first slot (list)'][0] - 24, pos3['surname in first slot (list)'][1] - 12, 1))
    rows4 = [dict(label='list first − surname not first', est=-1.010, lo=-1.303, hi=-0.705, col=PURPLE, hl=True),
             dict(label='citation first − surname not first', est=-1.238, lo=-1.552, hi=-0.909, col='#A58BC9'),
             dict(label='list first − initial first', est=0.387, lo=0.231, hi=0.542, col=GREEN, hl=True),
             dict(label='citation first − initial first', est=0.159, lo=-0.062, hi=0.390, col='#7DB38E')]
    s4, pos4, sx4 = hbar(740, 250, 470, rows4, -1.7, 0.8, [-1.5, -1.0, -0.5, 0, 0.5], '④ Paired differences (same papers)', rowh=30, labw=215)
    sv.append(s4)
    sv.append(qmark(pos4['list first − surname not first'][0] - 20, pos4['list first − surname not first'][1] - 13, 2))
    sv.append(qmark(pos4['list first − initial first'][0] + 50, pos4['list first − initial first'][1] - 13, 3))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 404, 620, [FX_W], r'$n=600\ \mathrm{papers}\ (300\ \mathrm{recognised}+300\ \mathrm{not})$',
                 keys=['W > 0: the late MLPs push the true next name token']))
    o.append(fxu(740, 404, 470, [r'$\Delta=W_{\mathrm{first\ slot}}-W_{\mathrm{chain\ position}}$'], r'$n=600\ \mathrm{papers,\ paired}$',
                 keys=['Δ < 0: the first-slot surname gets less push']))
    o.append(cats(70, 500, 640, [('1', 'Result', '<span class="mk">a surname placed in the first slot gets only <b>+0.50</b> (list) and <b>+0.27</b> (citation)</span>, '
                                  'against <b>+1.51</b> for the same surname when it is not first'),
                                 ('2', 'Paired', 'first-slot surname − surname not first <b>−1.01</b> [−1.30, −0.71]: it sits much closer to the silent initial than to the surname position'),
                                 ('', 'Rule reading', 'citation format: position gate (inside ±0.5); list format: partial')], 12.4))
    o.append(cats(740, 500, 470, [('3', 'Token type', 'a small part: first-slot surname <b>+0.39</b> [0.23, 0.54] above the initial in the first slot'),
                                  ('', 'Control', 'recognised a little more (list +0.79 vs +0.22), T − C +0.38 [−0.09, +0.88] n.s.'),
                                  ('', 'Caveat', '<span class="ul">the formats differ in more than the order</span> (ending, comma); teacher forcing; direct effects only')], 12.4))
    o.append(tagabs('expl', 'exploratory', 1130, 72))
    o.append(so('<span class="mk">the silence belongs to the first answer slot: even a surname placed first gets little push (+0.3 to +0.5 vs +1.5 when not first)</span>; '
                'a small token-type part (+0.4)', [('expl', 'exploratory (rules written before the data)')]))
    o.append(END)
    return ''.join(o)

# ================================================================== 176 HB: band key + key vs written surname
def hb():
    T = 'Exploratory: what L52–56 hand on is meaning-based and already author-level — a key, not the written surname'
    o = [sec_open(T, TAGTXT), ask('what does band A (MLPs L52–56) hand to band B (MLPs L57–61) at the surname position: meaning, author, or the surname itself?')]
    sv = [svg_open('Band key: donor swap and surname-direction removal; recovery and kept share'),
          t(70, 112, '① Method: replace band A’s write at the surname position by a donor’s write', 14, INK, True)]
    s, xs, xe = row(160, 124, TK_CHAIN, {7: BL_}, 10.5, 22); sv.append(s); sv.append(t(70, 139, 'tokens', 12, PEN))
    x1 = xs[7][0]
    for i, (lab, col, txt) in enumerate([('L57–L61', BLUE, 'band B: measured (push on ·Co)'), ('L52–L56', '#7FA6CF', 'band A: write := donor’s write')]):
        y = 152 + i * 26
        sv.append(t(70, y + 15, lab, 12, INK, bold=True)); sv.append(rc(160, y, xe - 160, 22, '#FBFAF5', '#D5D9E0', 1, 3))
        sv.append(rc(x1 - 14, y + 2, 28, 18, col, col, 1, 3, ' fill-opacity="0.85"')); sv.append(t(xe + 8, y + 15, txt, 11.5, col, 'start', True))
    sv.append(t(70, 222, 'donors: same-meaning made-up title · same first author’s other paper · same-topic paper · different paper', 11.5, INK))
    sv.append(t(790, 112, '② Control: key or written surname?', 14, INK, True))
    for i, (h1, l1, col) in enumerate([('remove surname dir.', '≈ 10 output rows', ORANGE), ('random subspace', 'same size', '#8A94A6'),
                                       ('surname part only', 'into false_0 write', LRED)]):
        sv.append(chip(790 + i * 142, 124, 136, h1, l1, col, 11.5))
    sv.append(t(790, 196, 'if band B only amplified a written surname, removing that', 11.5, INK))
    sv.append(t(790, 212, 'direction would remove band B’s push', 11.5, INK))
    rows = [dict(label='same first author', est=0.934, lo=0.879, hi=0.985, col=GREEN, hl=True, sub='n 150'),
            dict(label='same-meaning made-up title', est=0.714, lo=0.626, hi=0.795, col=BLUE, hl=True, sub='n 288'),
            dict(label='same-topic paper', est=0.517, lo=0.406, hi=0.617, col='#9DB8D6', sub='n 150; 0.43 in the 600 set'),
            dict(label='different paper', est=0.036, lo=-0.112, hi=0.162, col='#B8BFCA', sub='n 299')]
    s3, pos3, sx3 = hbar(70, 250, 620, rows, -0.2, 1.1, [0, 0.25, 0.5, 0.75, 1.0], '③ Band-B push restored by a donor’s band-A write (R)', rowh=30, labw=215, fmt='{:.2f}')
    sv.append(s3); sv.append(qmark(pos3['same first author'][0] + 60, pos3['same first author'][1] - 13, 1))
    rows4 = [dict(label='full write', est=1.0, lo=None, hi=None, col='#B8BFCA'),
             dict(label='surname direction removed', est=1.153, lo=1.120, hi=1.198, col=ORANGE, hl=True, note='  (1.08–1.31)'),
             dict(label='random subspace removed', est=0.999, lo=0.992, hi=1.007, col='#8A94A6'),
             dict(label='surname part only', est=-0.053, lo=-0.078, hi=-0.033, col=LRED, hl=True)]
    s4, pos4, sx4 = hbar(740, 250, 470, rows4, -0.2, 1.4, [0, 0.5, 1.0], '④ Share of band-B push kept', rowh=30, labw=175, fmt='{:.2f}')
    sv.append(s4); sv.append(qmark(pos4['surname direction removed'][0] - 20, pos4['surname direction removed'][1] - 13, 2))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 404, 620, [r'$R=\sum(B_{\mathrm{donor}}-B_{\mathrm{false}_0})/\sum(B_{\mathrm{true}}-B_{\mathrm{false}_0}),\ B=\sum_{l=57}^{61}\mathrm{MLP}_l\cdot u_{\mathrm{gold}}$'],
                 r'$n=299\ \mathrm{recognised}\ (600\ \mathrm{set})+150\ \mathrm{same\!-\!author\ set}$', keys=['R ≈ 1: the donor’s write fully restores band B’s push']))
    o.append(fxu(740, 404, 470, [r'$\mathrm{share}=\Delta B(\mathrm{edited\ write})/\Delta B(\mathrm{full\ write})$'],
                 r'$n=299+150\ \mathrm{recipients}$', keys=['share ≈ 1 after removal: band B reads a key, not the surname']))
    o.append(cats(70, 500, 640, [('1', 'Result', '<span class="mk">same first author <b>0.93</b>, same-meaning made-up title <b>0.71</b>, same topic <b>0.43–0.52</b>, different paper <b>0.04</b></span> '
                                  '→ meaning-based and already author-level (made-up − topic +0.28 [0.15, 0.42])'),
                                 ('', 'Caveat', '<span class="ul">band A’s own direct push recovers about as much</span>, so ③ alone cannot tell a key from an already-written surname')], 12.4))
    o.append(cats(740, 500, 470, [('2', 'Result', '<span class="mk">removing the surname direction (≈ 0.2% of the write) keeps band B’s push (1.08–1.31×)</span>; random 1.00×; '
                                   'the surname part alone gives ≈ 0'),
                                  ('', 'Caveat', '<span class="ul">only the output-row surname direction is ruled out</span>; the final logit keeps ≈ 0.57 (band A also writes the surname directly); '
                                   'what the key is stays open; one position, teacher forcing')], 12.4))
    o.append(tagabs('expl', 'exploratory', 1130, 72))
    o.append(so('<span class="mk">what band A hands on is a key, not the surname itself</span>: meaning-based and already author-level (0.71 / 0.93 / 0.5); '
                'removing the surname direction leaves band B’s push intact', [('expl', 'exploratory')]))
    o.append(END)
    return ''.join(o)

# ================================================================== 177 HC: two-stage search of the first token
def hc():
    T = 'Exploratory: searching the first name token recovers about 4× more true first authors — still a minority'
    o = [sec_open(T, TAGTXT), ask('if the first name token is not left to the greedy choice, how much of the author comes out?')]
    sv = [svg_open('Two-stage search: method, recovery by decoding depth, first token found vs name out'),
          t(70, 112, '① Method: try the 10 most likely first tokens, continue each greedily', 14, INK, True)]
    s, xs, xe = row(70, 124, ['…', ')?↵', 'Authors', ':'], {3: OR_}, 11, 22); sv.append(s)
    cand = ['·Kar', 'cand. 2', 'cand. 3', '…', 'cand. 10']
    for i, c in enumerate(cand):
        y = 121 + i * 19
        sv.append(arrow(xe + 2, 135, xe + 34, y + 9, PEN, 1.2))
        f = GN_ if i == 0 else ('#fff', GREYL)
        sv.append(rc(xe + 38, y, 66, 18, f[0], f[1], 1.2, 3)); sv.append(t(xe + 71, y + 13, c, 10.5, INK, 'middle', font=SANS))
        sv.append(ln(xe + 106, y + 9, xe + 128, y + 9, PEN, 1.2, '3 2')); sv.append(t(xe + 132, y + 13, 'greedy name → match?', 10.5, PEN))
    sv.append(t(70, 166, 'match = true first author', 11.5, INK)); sv.append(t(70, 182, '(surname + first initial)', 11.5, INK))
    sv.append(t(790, 196, 'pick among the 10: greedy · the model’s own best (log-prob)', 11.5, INK)); sv.append(t(790, 212, '· any of the 5 best · any of 10 (oracle)', 11.5, INK))
    sv.append(t(790, 112, '② Control', 14, INK, True))
    for i, (h1, l1, col) in enumerate([('citation-matched', 'not recognised, 921', PEN), ('false_0 title', 'same search', ORANGE), ('T − C, per bin', 'equal bin weights', GREEN)]):
        sv.append(chip(790 + i * 142, 124, 136, h1, l1, col))
    rows = [dict(label='greedy', est=1.8, lo=1.0, hi=2.7, col='#9DB8D6', sub='control 0.1% · false_0 0%'),
            dict(label='model’s own best of 10', est=3.0, lo=1.9, hi=4.2, col='#5E8FC2', sub='control 0.1%'),
            dict(label='any of the 5 best', est=7.3, lo=5.6, hi=8.9, col=BLUE, hl=True, sub='control 0.5%'),
            dict(label='any of 10', est=8.7, lo=6.8, hi=10.5, col='#2E5E8C', sub='control 1.5%')]
    s3, pos3, sx3 = hbar(70, 250, 620, rows, 0, 12, [0, 2, 4, 6, 8, 10, 12], '③ True first author recovered, recognised papers (%)', rowh=30, labw=185, fmt='{:.1f}%')
    sv.append(s3); sv.append(qmark(pos3['any of the 5 best'][0] + 64, pos3['any of the 5 best'][1] - 13, 1))
    rows4 = [dict(label='true first token in top 10', est=46.8, lo=43.6, hi=50.2, col=GREEN, hl=True),
             dict(label='… with false_0 title', est=36.5, lo=33.2, hi=39.7, col='#7DB38E'),
             dict(label='… not recognised', est=38.7, lo=35.6, hi=41.8, col='#B8BFCA'),
             dict(label='name out (any of 10)', est=8.7, lo=6.8, hi=10.5, col='#2E5E8C', hl=True)]
    s4, pos4, sx4 = hbar(740, 250, 470, rows4, 0, 60, [0, 20, 40, 60], '④ Right first token found vs name out (%)', rowh=30, labw=180, fmt='{:.1f}%')
    sv.append(s4); sv.append(qmark(pos4['name out (any of 10)'][0] + 64, pos4['name out (any of 10)'][1] - 13, 2))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 404, 620, [r'$\mathrm{rec}=\frac{1}{n}\sum_i \mathbf{1}[\mathrm{decoded\ first\ author}_i=\mathrm{true}_i]$'],
                 r'$n=921\ \mathrm{recognised}+921\ \mathrm{citation\!-\!matched\ papers}$', keys=['rec > control: searching the first token finds the true author']))
    o.append(fxu(740, 404, 470, [r'$\mathrm{top}_{10}=\frac{1}{n}\sum_i \mathbf{1}[\mathrm{true\ first\ token}\in\mathrm{10\ searched}]$'],
                 r'$n=921+921\ \mathrm{papers}$', keys=['top10 > rec: the right first token is not enough']))
    o.append(cats(70, 500, 640, [('1', 'Result', '<span class="mk">greedy <b>1.8%</b> → own pick <b>3.0%</b> → among the best 5 <b>7.3%</b> → any of 10 <b>8.7%</b></span>; '
                                  'gain best 5 − greedy <b>+5.4</b> points [4.0, 6.9]; recognised − matched at best 5 <b>+9.0</b> points [6.3, 11.6]'),
                                 ('', 'Rule reading', 'retrievable when the first token is searched, but small; the gain is title-specific (false_0: 0%)')], 12.4))
    o.append(cats(740, 500, 470, [('2', 'Result', 'the true first token is among the 10 for <b>46.8%</b> of recognised papers, yet the name comes out in about 1 in 5 of those'),
                                  ('', 'Caveat', '<span class="ul">“best 5” and “any of 10” need an oracle pick</span>; log-prob favours short names; chance matches (control 1.5%); '
                                   'one prompt; decoding agreement 0.85 (bf16 batching)')], 12.4))
    o.append(tagabs('expl', 'exploratory', 1130, 72))
    o.append(so('<span class="mk">searching the first token recovers about 4× more true first authors (1.8% → 7.3% among the best 5), still a minority</span>',
                [('expl', 'exploratory (rules written before the data)')]))
    o.append(END)
    return ''.join(o)

# ================================================================== 178 HD: second model (Qwen3-14B)
def hd():
    T = 'Exploratory: both locked writing-step results replicate on Qwen3-14B (same family; smaller effects)'
    o = [sec_open(T, TAGTXT), ask('do the silent first token and the recognition-specific surname push also hold in a second model?')]
    sv = [svg_open('Second model: method, push by model, paired difference'), t(70, 112, '① Method: same prompt, same tokenizer, same 921 + 921 papers; last 8 MLPs', 14, INK, True)]
    s, xs, xe = row(70, 124, TK_CHAIN, {3: OR_, 7: BL_}, 10.5, 22); sv.append(s)
    sv.append(t(xs[3][0], 160, 'initial', 11, ORANGE, 'middle', True)); sv.append(t(xs[7][0], 160, 'surname', 11, BLUE, 'middle', True))
    for i, (lab, nl, l0, col) in enumerate([('Qwen3-32B', 64, 56, PEN), ('Qwen3-14B', 40, 32, PURPLE)]):
        y = 176 + i * 22; W0 = 340
        sv.append(t(70, y + 13, lab, 11.5, col, bold=True)); sv.append(rc(150, y, W0, 16, '#FBFAF5', '#D5D9E0', 1, 3))
        sv.append(rc(150 + W0 * l0 / nl, y, W0 * (nl - l0) / nl, 16, col, col, 1, 3, ' fill-opacity="0.5"'))
        sv.append(t(150 + W0 + 6, y + 13, f'{nl} layers · summed L{l0}–L{nl - 1}', 11, col))
    sv.append(t(790, 112, '② Control', 14, INK, True))
    for i, (h1, l1, col) in enumerate([('citation-matched', 'groups from the 32B', PEN), ('true − false_0', 'title-specific part', ORANGE), ('fixed scale', 'true run’s final norm', GREEN)]):
        sv.append(chip(790 + i * 142, 124, 136, h1, l1, col))
    sv.append(t(790, 196, 'readings fixed first: initial push inside ±0.5; T − C of', 11.5, INK)); sv.append(t(790, 212, '(surname − initial) with CI > 0', 11.5, INK))
    rows = [dict(label='initial push · 14B', est=0.111, lo=-0.056, hi=0.274, col=PURPLE, hl=True),
            dict(label='initial push · 32B', est=0.246, lo=0.068, hi=0.442, col='#B8BFCA'),
            dict(label='surname push · 14B', est=1.632, lo=1.350, hi=1.913, col=PURPLE),
            dict(label='surname push · 32B', est=2.460, lo=2.200, hi=2.736, col='#B8BFCA'),
            dict(label='T − C (surname − initial) · 14B', est=1.220, lo=0.794, hi=1.616, col=PURPLE, hl=True),
            dict(label='T − C (surname − initial) · 32B', est=1.558, lo=1.082, hi=2.033, col='#B8BFCA')]
    s3, pos3, sx3 = hbar(70, 254, 620, rows, -0.7, 3.0, [0, 1, 2, 3], '③ Summed late-MLP push, recognised papers', rowh=24, labw=225)
    sv.append(bound(sx3, 254, 48, ytxt=426)); sv.append(s3)
    sv.append(qmark(pos3['initial push · 14B'][0] - 24, pos3['initial push · 14B'][1] - 10, 1))
    sv.append(qmark(pos3['T − C (surname − initial) · 14B'][0] - 24, pos3['T − C (surname − initial) · 14B'][1] - 10, 2))
    rows4 = [dict(label='initial push', est=-0.135, lo=-0.279, hi=0.011, col=ORANGE),
             dict(label='surname push', est=-0.829, lo=-1.052, hi=-0.623, col=BLUE, hl=True),
             dict(label='T − C (surname − initial)', est=-0.338, lo=-0.755, hi=0.102, col=PURPLE)]
    s4, pos4, sx4 = hbar(740, 262, 470, rows4, -1.2, 0.4, [-1.0, -0.5, 0], '④ 14B − 32B, same papers', rowh=32, labw=175)
    sv.append(s4); sv.append(qmark(pos4['surname push'][0] - 20, pos4['surname push'][1] - 13, 3))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 438, 620, [r'$W=\sum_{l=32}^{39}(\mathrm{MLP}_l^{\mathrm{true}}-\mathrm{MLP}_l^{\mathrm{false}_0})\cdot u_{\mathrm{gold}}/\sigma_{\mathrm{true}}\ (14\mathrm{B})$'],
                 r'$n=921\ \mathrm{recognised}+921\ \mathrm{citation\!-\!matched}$', keys=['W_init ≈ 0 and T − C > 0: both locked results hold']))
    o.append(fxu(740, 420, 470, [r'$\Delta=W_{14\mathrm{B}}-W_{32\mathrm{B}}$'], r'$n=921\ \mathrm{papers,\ paired}$', keys=['Δ < 0: the effect is smaller in the 14B']))
    o.append(cats(70, 516, 640, [('1', 'Result', '<span class="mk">initial push <b>+0.11</b> [−0.06, +0.27], inside ±0.5: the silent first token replicates</span>; surname push <b>+1.63</b>'),
                                 ('2', 'Result', '<span class="mk">recognised − matched <b>+1.22</b> [0.79, 1.62]: the recognition-specific surname push replicates</span>'),
                                 ('', 'Name type', 'given-name-first authors again get an initial push (+1.25 vs −0.28 for initial-first), as in the 32B')], 12.4))
    o.append(cats(740, 516, 470, [('3', 'Smaller', 'surname push <b>−0.83</b> [−1.05, −0.62] below the 32B'),
                                  ('', 'Caveat', '<span class="ul">same family and tokenizer</span> (weak independence); groups from the 32B; ±0.5 not rescaled; '
                                   'last 8 = 20% of the depth (last 1/8, L35–39: same picture); teacher forcing')], 12.4))
    o.append(tagabs('expl', 'exploratory', 1130, 72))
    o.append(so('<span class="mk">both locked results replicate on Qwen3-14B</span> (same family; smaller effects)', [('expl', 'exploratory (rules written before the data)')]))
    o.append(END)
    return ''.join(o)

# ================================================================== 179 HE: given-first push = author memory
def he():
    T = 'Exploratory: where the first token is a given name, recognised papers do get a push — author memory, not a field habit'
    o = [sec_open(T, TAGTXT), ask('for given-name-first authors, is the first-token push the model remembering this author, or a common first name of the field?')]
    sv = [svg_open('Given-first push: method, adjusted and matched contrasts, field-prior slope'),
          t(70, 112, '① Method: given-name-first authors only (example tokens)', 14, INK, True)]
    s, xs, xe = row(70, 124, TK_GF, {3: PU_}, 11, 22); sv.append(s)
    sv.append(t(xs[3][0], 162, 'first slot → ·David (a given name)', 11, PURPLE, 'start', True))
    sv.append(t(70, 186, 'field prior = share of first authors in the same field whose first name token is the same', 11.5, INK))
    sv.append(t(70, 204, '(leave-one-out, from the cohort); push W as on slide 171', 11.5, INK))
    sv.append(t(790, 112, '② Control', 14, INK, True))
    for i, (h1, l1, col) in enumerate([('adjust for the prior', '+ citation bin', ORANGE), ('same first token', 'control papers', GREEN), ('not recognised', '294 papers', PEN)]):
        sv.append(chip(790 + i * 142, 124, 136, h1, l1, col))
    sv.append(t(790, 196, 'rule fixed first: author memory = recognised effect > 0 after', 11.5, INK))
    sv.append(t(790, 212, 'the prior AND same-token contrast > 0', 11.5, INK))
    rows = [dict(label='recognised, raw', est=1.385, lo=1.000, hi=1.785, col='#B9A6D6', sub='n 233'),
            dict(label='not recognised, raw', est=0.470, lo=0.159, hi=0.764, col='#B8BFCA', sub='n 294'),
            dict(label='recognised effect, prior-adjusted', est=0.964, lo=0.466, hi=1.468, col=PURPLE, hl=True),
            dict(label='same-token matched contrast', est=1.644, lo=0.873, hi=2.495, col=GREEN, hl=True, sub='87 matched')]
    s3, pos3, sx3 = hbar(70, 250, 620, rows, -0.3, 2.8, [0, 1, 2], '③ First-token push, given-name-first authors', rowh=30, labw=230)
    sv.append(s3); sv.append(qmark(pos3['recognised effect, prior-adjusted'][0] - 22, pos3['recognised effect, prior-adjusted'][1] - 13, 1))
    rows4 = [dict(label='field-prior slope (per SD)', est=-0.365, lo=-0.599, hi=-0.108, col=ORANGE, hl=True)]
    s4, pos4, sx4 = hbar(740, 250, 470, rows4, -0.8, 0.6, [-0.5, 0, 0.5], '④ Does a common field name get more push?', rowh=40, labw=170)
    sv.append(s4); sv.append(qmark(pos4['field-prior slope (per SD)'][0] - 20, pos4['field-prior slope (per SD)'][1] - 16, 2))
    sv.append(t(sx4(0.3), 330, 'a field habit would give', 11.5, LRED, 'middle')); sv.append(t(sx4(0.3), 346, 'a slope > 0', 11.5, LRED, 'middle'))
    sv.append(t(740, 372, 'field priors are tiny: median 0.08% (whole cohort 0.04%)', 11.5, INK))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 404, 620, [r'$W_{P0}=\beta\cdot\mathrm{recognised}+\gamma\cdot z(\log\mathrm{prior})+\mathrm{bin}$'],
                 r'$n=527\ \mathrm{given\!-\!first\ papers}\ (233\ \mathrm{recognised}+294\ \mathrm{not})$', keys=['β > 0 after adjustment: the push follows the author']))
    o.append(fxu(740, 404, 470, [r'$\gamma=\partial W_{P0}/\partial z(\log\mathrm{prior})$'], r'$n=527\ \mathrm{papers}$', keys=['γ > 0: a field → first-name habit (not seen)']))
    o.append(cats(70, 500, 640, [('1', 'Result', '<span class="mk">recognised effect <b>+0.96</b> [0.47, 1.47] after the field prior; same-token matched <b>+1.64</b> [0.87, 2.50]</span> '
                                  '→ rule reading: author memory'),
                                 ('', 'Context', 'given-name-first authors are about 1 in 4; the silent first token (slides 170–171) is carried by the 3 in 4 initial-first authors')], 12.4))
    o.append(cats(740, 500, 470, [('2', 'Control', 'prior slope <b>−0.37</b> [−0.60, −0.11]: a common field name does not get more push'),
                                  ('', 'Caveat', '<span class="ul">only 87 recognised papers have a same-token control</span>; “recognised” = Stage 10/11 output; teacher forcing')], 12.4))
    o.append(tagabs('expl', 'exploratory', 1130, 72))
    o.append(so('<span class="mk">where the first token is a given name, recognised papers get a first-token push from author memory</span>; '
                'for the 3 in 4 initial-first authors the gate stays', [('expl', 'exploratory (rules written before the data)')]))
    o.append(END)
    return ''.join(o)

# ================================================================== 180 HF: So (section) for the follow-ups + matrix rows
def hf():
    T = 'So (section): the gate is the first answer slot; behind it a key-based relay; it holds on Qwen3-14B'
    o = [sec_open(T, TAGTXT), ask('putting slides 175–179 together, what do the follow-ups add to the first-token gate?')]
    blocks = [('Gate', '#3C78B4', 'the silence belongs to the <b>first answer slot</b>: a surname placed first gets <b>+0.3 to +0.5</b> vs <b>+1.5</b> when not first (s. 175)'),
              ('Relay key', '#B54708', 'band A hands on <span class="mk">a key, not the written surname</span>: meaning-based, author-level (0.71 / 0.93 / 0.5); '
                                       'surname direction removed → push kept (s. 176)'),
              ('Search', '#2E7D46', 'searching the first token: <b>1.8% → 7.3%</b> among the best 5 — <span class="ul">still a minority</span> (s. 177)'),
              ('Second model', '#7B5EA7', 'silent first token and recognition-specific surname push <b>replicate on Qwen3-14B</b>, smaller (s. 178)'),
              ('Given-first', '#6A7385', 'given-name-first authors: the first-token push is <b>author memory</b> (+0.96 after the field prior) (s. 179)')]
    y = 104
    for i, (h, c, b) in enumerate(blocks):
        o.append(box(70, y, 600, h, b + ' <span class="tg expl">exploratory</span>', c, 12.6)); y += 80
        if i < 4: o.append(f'<div style="position:absolute;left:360px;top:{y - 15}px;z-index:5;font-size:15px;color:#6A7385">↓</div>')
    sv = [svg_open('So (section) follow-ups: route schematic and matrix rows'), t(710, 116, 'Where the follow-ups sit on the writing route (surname position)', 13.5, INK, True)]
    # route schematic
    sv.append(rc(710, 130, 120, 54, '#FFF6DC', ORANGE, 2, 8)); sv.append(t(770, 152, 'title read', 12.5, INK, 'middle', True)); sv.append(t(770, 170, 'by L52', 11.5, INK, 'middle'))
    sv.append(arrow(832, 157, 868, 157, INK))
    sv.append(rc(870, 130, 150, 54, '#E6EFF8', '#7FA6CF', 2, 8)); sv.append(t(945, 150, 'band A L52–56', 12.5, BLUE, 'middle', True)); sv.append(t(945, 168, 'writes a key', 11.5, INK, 'middle'))
    sv.append(arrow(1022, 157, 1058, 157, INK)); sv.append(t(1040, 148, 'key', 11, ORANGE, 'middle', True))
    sv.append(rc(1060, 130, 150, 54, '#E6EFF8', BLUE, 2, 8)); sv.append(t(1135, 150, 'band B L57–61', 12.5, BLUE, 'middle', True)); sv.append(t(1135, 168, 'pushes the surname', 11.5, INK, 'middle'))
    sv.append(rc(870, 200, 340, 44, '#FFF0EE', LRED, 2, 8))
    px, py = 892, 222
    sv.append(f'<path d="M{px - 7} {py - 3} v-6 a7 7 0 0 1 14 0 v6" fill="none" stroke="{LRED}" stroke-width="2.5"/>'); sv.append(rc(px - 10, py - 3, 20, 15, LRED, LRED, 1, 3))
    sv.append(t(910, 218, 'first answer slot: silent for any token', 12, LRED, 'start', True)); sv.append(t(910, 236, 'search 10 first tokens → 7.3%', 11.5, INK))
    sv.append(t(710, 222, 'gate', 12.5, LRED, bold=True)); sv.append(t(710, 238, '(s. 175, 177)', 11, PEN))
    # matrix rows (canonical_matrix.md, 2026-12-06)
    sv.append(t(710, 272, 'Evidence-matrix rows added (first-token gate, follow-ups)', 13.5, INK, True))
    MR = [('(✓)', 'gate = first answer slot', '+0.27 to +0.50 vs +1.51', '175'), ('(✓)', 'relay key: meaning, author-level', '0.71 / 0.93 / 0.43–0.52', '176'),
          ('(✓)', 'key, not the written surname', 'kept 1.08–1.31×; alone ≈ 0', '176'), ('(✓)', 'first-token search', '1.8% → 7.3% (best 5)', '177'),
          ('(✓)', 'replication on Qwen3-14B', '+0.11 · TC +1.22', '178'), ('(✓)', 'given-first push = author memory', '+0.96 adjusted', '179'),
          ('✓', 'after the surname: title helps', '+2.36; MLP dip = scale', '218')]
    for i, (sym, a, b, sl) in enumerate(MR):
        yy = 282 + i * 24
        bg = '#f9eeda' if sym == '(✓)' else '#e7f1fb'
        sv.append(rc(710, yy, 500, 22, bg, 'none', 0, 2)); sv.append(t(722, yy + 16, sym, 12, '#8A5A12' if sym == '(✓)' else '#2E5E8C', 'middle', True, font=SANS))
        sv.append(t(742, yy + 16, a, 11.5, INK)); sv.append(t(985, yy + 16, b, 11, INK, bold=True)); sv.append(t(1206, yy + 16, 's. ' + sl, 11, PEN, 'end'))
    sv.append(t(710, 466, 'all rows exploratory; locked verdicts of slides 170–171 unchanged', 11.5, '#B54708'))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(cats(70, 512, 1140, [('', 'So', 'the locked picture stands — <span class="mk">the name is lost at the first answer slot itself, and the late MLPs are triggered by a key, not by a written surname</span>; '
                                  'searching past the gate recovers only a few more authors'),
                                  ('', 'Caveat', '<span class="ul">formats differ in more than order</span>; <span class="ul">oracle pick for best 5</span>; '
                                   '<span class="ul">Qwen3-14B is the same family</span>; the key is defined only as “not the output-row surname direction”; teacher forcing, one prompt'),
                                  ('', 'Open', 'what the key consists of; why the first slot’s MLPs do not write — backup slide 217')], 12.6))
    o.append(so('<span class="mk">the name is lost at the first answer slot; behind it the late MLPs read a key, not a written surname; the locked writing-step results replicate on Qwen3-14B</span>',
                [('expl', 'exploratory'), ('lsup', 'gate: locked')], kind='So (section)'))
    o.append(END)
    return ''.join(o)

# ================================================================== 217 HG: backup, still to explain (update 2026-12-06)
def hg():
    T = 'Backup: still to explain — update after the follow-up tests'
    o = [sec_open(T, 'Backup · open questions'), ask('which puzzles of slide 216 did the follow-ups solve, narrow or leave open?')]
    P = [('2', 'Opposite effects of name format', 'given-name-first authors: the first-token push is author memory (slide 179)', 'narrowed', ORANGE),
         ('4', 'The layers between “read” and “write”', 'band A hands band B a key, not the written surname; meaning-based, author-level (slide 176); what the key is: open', 'narrowed', ORANGE),
         ('5', 'Why the initial position’s MLPs do not write', 'it is mainly the first answer slot, not the initial token (slide 175); why that slot is silent: open', 'narrowed', ORANGE),
         ('7', 'New: a dip after “Surname,” (−1.05)', 'the title helps that token (+2.36, via late attention); the late-MLP dip flips sign with the scale (slide 218)', 'solved', GREEN),
         ('+', 'Does it hold on another model?', 'Qwen3-14B replicates both locked results, smaller; a different family is still to do (slide 178)', 'partly done', ORANGE)]
    sv = [svg_open('Still to explain, update: icons and status labels')]
    for i, (n, h, d, st, col) in enumerate(P):
        y = 110 + i * 82
        sv.append(rc(70, y, 1140, 72, '#fff', '#D5D9E0', 1.2, 8))
        sv.append(t(100, y + 46, {'2': '②', '4': '④', '5': '⑤', '7': '⑦', '+': '+'}[n], 30, col, 'middle', True))
        sv.append(t(130, y + 28, h, 15, INK, bold=True)); sv.append(t(130, y + 53, d, 13, INK))
        sv.append(rc(1060, y + 22, 136, 28, col, col, 1, 14, ' fill-opacity="0.15"')); sv.append(t(1128, y + 41, st, 13, col, 'middle', True))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(cats(70, 530, 1140, [('', 'Unchanged', '① probe timing (downgraded), ③ true vs deleted title (mostly a scale effect), ⑥ late “a name comes next” signal (narrowed) — slide 216'),
                                  ('', 'Note', '<span class="ul">two causes are still open</span>: what the key consists of (④) and why the first answer slot is silent (⑤)')], 13))
    o.append(tagabs('expl', 'exploratory', 1130, 72))
    o.append(so('one puzzle solved (⑦), three narrowed (②, ④, ⑤); the two open causes are the content of the key and the silent first slot',
                [('expl', 'status: exploratory follow-ups')]))
    o.append(END)
    return ''.join(o)

# ================================================================== 218 HH: backup, after-surname check
def hh():
    T = 'Backup: after the surname the title helps the next name token; the earlier “negative push” there was a scale effect'
    o = [sec_open(T, 'Backup · after-surname check'), ask('in the surname-first list, does the title hurt the token after “Surname,” (the given name or initial)?')]
    sv = [svg_open('After-surname check: method, behaviour, components by scale'), t(70, 112, '① Method: surname-first list, the position after “Surname,” (real tokens)', 14, INK, True)]
    s, xs, xe = row(70, 124, TK_SF, {7: GN_}, 11, 22); sv.append(s)
    sv.append(t(xs[7][0], 162, '“,” → ·Kar (given name / initial)', 11, GREEN, 'start', True))
    sv.append(t(70, 190, 'behaviour: gold logit and rank of ·Kar; components: late MLPs and late attention (L56–63)', 11.5, INK))
    sv.append(t(790, 112, '② Control', 14, INK, True))
    for i, (h1, l1, col) in enumerate([('true − false_0', 'and − false_1', PEN), ('fixed scale', 'true run’s final norm', ORANGE), ('own scale', 'each run its own', GREEN)]):
        sv.append(chip(790 + i * 142, 124, 136, h1, l1, col))
    rows = [dict(label='all papers', est=2.357, lo=2.071, hi=2.648, col=GREEN, hl=True),
            dict(label='recognised', est=3.725, lo=3.242, hi=4.190, col='#2E7D46'),
            dict(label='not recognised', est=0.990, lo=0.727, hi=1.270, col='#7DB38E')]
    s3, pos3, sx3 = hbar(70, 250, 620, rows, -0.5, 4.5, [0, 1, 2, 3, 4], '③ Title effect on the next name token (gold logit)', rowh=34, labw=170)
    sv.append(s3); sv.append(qmark(pos3['all papers'][0] - 22, pos3['all papers'][1] - 13, 1))
    rows4 = [dict(label='late attention (fixed)', est=1.424, lo=1.215, hi=1.642, col=BLUE, hl=True),
             dict(label='late MLPs (fixed scale)', est=-1.054, lo=-1.399, hi=-0.733, col=ORANGE),
             dict(label='late MLPs (own scale)', est=0.204, lo=0.021, hi=0.380, col=GREEN, hl=True)]
    s4, pos4, sx4 = hbar(740, 250, 470, rows4, -1.6, 2.0, [-1, 0, 1, 2], '④ Components (L56–63)', rowh=34, labw=165)
    sv.append(s4); sv.append(qmark(pos4['late MLPs (own scale)'][0] - 22, pos4['late MLPs (own scale)'][1] - 13, 2))
    sv.append('</svg>')
    o.append(''.join(sv))
    o.append(fxu(70, 404, 620, [r'$\Delta\ell=\ell_{\mathrm{gold}}^{\mathrm{true}}-\ell_{\mathrm{gold}}^{\mathrm{false}_0}$'], r'$n=600\ \mathrm{papers}\ (300+300)$',
                 keys=['Δℓ > 0: the true title helps the next name token']))
    o.append(fxu(740, 404, 470, [r'$c=\sum_{l=56}^{63}(\mathrm{comp}_l^{\mathrm{true}}-\mathrm{comp}_l^{\mathrm{false}_0})\cdot u_{\mathrm{gold}}/\sigma$'], r'$n=600\ \mathrm{papers}$',
                 keys=['c > 0: that component pushes the next name token']))
    o.append(cats(70, 500, 640, [('1', 'Result', '<span class="mk">the title helps the token after “Surname,”: <b>+2.36</b> [2.07, 2.65] logits</span> (rank better by 0.25 log10); '
                                  'recognised +3.72, not recognised +0.99 — agrees with the piece-unlock test (slide 168)')], 12.6))
    o.append(cats(740, 500, 470, [('2', 'Result', 'the help comes mainly through late attention (<b>+1.42</b>); the late-MLP term is <b>−1.05</b> on the fixed scale but <b>+0.20</b> on its own scale'),
                                  ('', 'Caveat', '<span class="ul">final-norm scale differs between runs here</span> (ratio 1.16): fixed-scale W is safe only where the ratio stays near 1; '
                                   'teacher forcing; one format')], 12.4))
    o.append(tagabs('expl', 'exploratory', 1130, 72))
    o.append(so('<span class="mk">after the surname the title helps the next name token, mainly via late attention</span>; the “negative push” was scale-dependent',
                [('expl', 'exploratory (rules written before the data)')]))
    o.append(END)
    return ''.join(o)

NEW_PAGES = {175: ha, 176: hb, 177: hc, 178: hd, 179: he, 180: hf, 217: hg, 218: hh}
