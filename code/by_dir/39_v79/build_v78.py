"""HTML v77 -> v78 (user-approved 2026-11-30, HANDOFF 63; coordinator corrections same day).
1. "Stages:" strip on v77 slides 133-140 (133/134: in free space of the figure; 135-140: picture scaled to 93.3%, strip below it).
2. New N1 (stage x step matrix) after v77 133 -> v78 134.
3. New N2 (small samples vs full cohort, by step) before v77 159 -> v78 160.
4. Backup: timeline + evidence cards E-S1..E-S7 after v77 184 -> v78 187-194.
5. exp2story_a/b PNGs rebuilt with v78 slide numbers (build_fig_v78.py) -> 38_v78/story16x9/.
6. Every "slide N" reference renumbered (v77 134-158 -> +1, >=159 -> +2) as in 33_v73/build_v73.py; jump menu rebuilt.
7. Stale evidence-matrix references "s. N" on v77 57, 87, 113, 132 (v70 numbering) corrected to v78 (ref_fixes.md).
Nothing is deleted. usage: build_v78.py"""
import re, json, html, shutil, sys
W = '/home/zhang.zhiqi2/jlens_work/38_v78/'
sys.path.insert(0, W)
import content_v78 as C
t = open('/home/zhang.zhiqi2/jlens_work/34_v75/deck_v77.html', encoding='utf-8').read()
ms = list(re.finditer(r'<section class="slide[^"]*"[^>]*>.*?</section>', t, flags=re.S))
NOLD = len(ms); assert NOLD == 184, NOLD
SEC = {i + 1: m.group(0) for i, m in enumerate(ms)}
head, tail = t[:ms[0].start()], t[ms[-1].end():]
j = t.find('<nav class="toc-list"'); k = t.find('</nav>', j)
OLDT = {int(a): html.unescape(re.sub(r'<[^>]+>', '', b)) for a, b in re.findall(r'<span class="toc-n">(\d+)</span><span class="toc-t">(.*?)</span>', t[j:k])}
OLDG = {}
for g in re.findall(r'<section class="toc-g".*?</section>', t[j:k], flags=re.S):
    name = html.unescape(re.sub(r'<span class="toc-r">.*', '', re.search(r'<h3[^>]*>(.*?)</h3>', g).group(1)))
    for n in re.findall(r'<span class="toc-n">(\d+)</span>', g): OLDG[int(n)] = name
assert len(OLDT) == NOLD
exec(open('/home/zhang.zhiqi2/jlens_work/33_v73/helpers.py').read())      # on_text, REF, expand, fmt, renum_text, REFLOG

# ---------------- order and renumber map
order = [('old', n) for n in range(1, 134)] + [('new', 'N1')] + [('old', n) for n in range(134, 159)] + [('new', 'N2')] + \
        [('old', n) for n in range(159, NOLD + 1)] + [('new', x) for x in ['TL'] + ['E%d' % i for i in range(1, 8)]]
REN = {o[1]: i + 1 for i, o in enumerate(order) if o[0] == 'old'}
NEWP = {o[1]: i + 1 for i, o in enumerate(order) if o[0] == 'new'}
N = len(order); assert N == 194 and NEWP['N1'] == 134 and NEWP['N2'] == 160 and NEWP['TL'] == 187, NEWP
assert all(REN[n] == n for n in range(1, 134)) and all(REN[n] == n + 1 for n in range(134, 159)) and all(REN[n] == n + 2 for n in range(159, 185))

# ---------------- 7) stale matrix refs "s. N" (v70 numbering -> v77 by title match; all < 134 so v78 = v77)
SMAP = {51: 53, 49: 51, 37: 38, 52: 55, 53: 56, 16: 17, 77: 81, 71: 74, 73: 76, 80: 84, 78: 82, 79: 83, 101: 105, 81: 85, 82: 86,
        94: 98, 93: 97, 99: 103, 100: 104, 105: 110, 107: 112, 122: 127, 123: 128, 33: 34, 124: 129, 125: 130, 126: 131}
FIXES = []
def fix_s(sec, sl):
    def fn(txt):
        def rep(m):
            o = int(m.group(1)); nn = SMAP[o]
            ctx = txt[max(0, m.start() - 70):m.start()].strip()
            FIXES.append((sl, 's. %d' % o, 's. %d' % nn, ctx)); return 's. %d' % nn
        return re.sub(r'\bs\. (\d{1,3})\b', rep, txt)
    return on_text(sec, fn)
for sl in (57, 87, 113, 132):
    n0 = len(re.findall(r'\bs\. \d', SEC[sl]))
    SEC[sl] = fix_s(SEC[sl], sl)
    assert n0 > 0
assert all(not re.search(r'>[^<]*\bs\. \d', SEC[n]) for n in SEC if n not in (57, 87, 113, 132))

# ---------------- 1) strips
for sl in range(133, 141):
    s = SEC[sl]
    if sl >= 135:
        old = 'style="position:absolute;left:116px;top:100px;width:1048px;height:589.5px"'
        assert s.count(old) == 1, sl
        s = s.replace(old, 'style="position:absolute;left:151px;top:100px;width:978px;height:550.1px"')
    assert s.count('<span class="pg"></span></section>') == 1
    s = s.replace('<span class="pg"></span></section>', C.strip_html(sl) + '<span class="pg"></span></section>')
    SEC[sl] = s

# ---------------- 6) renumber "slide N" in all old sections
for n in SEC: SEC[n] = on_text(SEC[n], renum_text)

# ---------------- new slides
E = html.escape
def sec_open(title, tagtxt='Summary · story figures', ov=False):
    return (f'<section class="slide lt" aria-label="{E(title)}"><span class="tag{" ov" if ov else ""}">{tagtxt}</span>'
            f'<h2 style="font-size:24px;margin:0;max-width:1110px;line-height:1.15">{E(title)}</h2>')
def ask(a): return f'<p class="askl" style="margin:3px 0 0;font-size:15px"><b>Now asking:</b> {E(a)}</p>'
def so(txt, tag, top, kind='So (this slide)'):
    return (f'<div class="soln" style="left:70px;top:{top}px;width:1140px;font-size:14px;line-height:1.2"><b>{kind}:</b> {E(txt)} '
            f'<span class="tg {tag[0]}">{E(tag[1])}</span></div>')

def n1():
    d = C.N1; X0, Y0, LW, CW, HH, RH = 70, 102, 168, 139, 58, 39
    o = [sec_open(d['title']), ask(d['ask']),
         f'<div class="v78grid" style="left:{X0}px;top:{Y0}px;grid-template-columns:{LW}px repeat(7,{CW}px);grid-template-rows:{HH}px repeat({len(C.ROWS)},{RH}px)">',
         '<div class="v78h v78corner">stage ↓ · step →</div>']
    o += [f'<div class="v78h">{E(s)}</div>' for s in C.STEPS]
    for lab, sub, cells in C.ROWS:
        o.append(f'<div class="v78rl"><b>{E(lab)}</b><span>{E(sub)}</span></div>')
        for col in range(1, 8):
            items = cells.get(col)
            if not items: o.append('<div class="v78cell v78empty">·</div>'); continue
            bg, fg = C.STC[items[0][2]]
            parts = []
            for sym, txt, st, struck in items:
                c2 = C.STC[st][1]
                sy = f'<span class="v78sym" style="color:{c2}">{sym}</span> ' if sym else ''
                body = f'<s style="text-decoration-color:{c2};color:{c2}">{E(txt)}</s>' if struck else E(txt)
                parts.append(f'<span class="v78it" style="color:{c2 if st == "o" else "#22304A"}">{sy}{body}</span>')
            fs = ';font-size:13px' if len(items) > 1 else ''
            o.append(f'<div class="v78cell" style="background:{bg};border-left-color:{fg}{fs}">{"".join(parts)}</div>')
    o.append('</div>')
    # arrows from a struck / superseded cell to the cell that replaced it (same column, left edge)
    sv = ['<svg viewBox="0 0 1280 720" width="1280" height="720" style="position:absolute;left:0;top:0;z-index:6;pointer-events:none;overflow:visible" aria-hidden="true">',
          '<defs><marker id="v78ao" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#C84A3E"/></marker>'
          '<marker id="v78as" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#6A7385"/></marker></defs>']
    for r1, col, r2, st in C.ARROWS:
        x = X0 + LW + (col - 1) * CW + CW - 9; y1 = Y0 + HH + r1 * RH + RH - 4; y2 = Y0 + HH + r2 * RH + 3
        c2 = '#C84A3E' if st == 'o' else '#6A7385'; dash = '' if st == 'o' else ' stroke-dasharray="4 3"'
        sv.append(f'<path d="M{x} {y1} L{x} {y2}" fill="none" stroke="{c2}" stroke-width="2"{dash} marker-end="url(#v78a{st})"/>')
    sv.append('</svg>')
    o.append(''.join(sv))
    ly = Y0 + HH + len(C.ROWS) * RH + 4
    leg = ('<b>Symbol:</b> ✓ advances · ✗ overturned an earlier claim · ⊘ ruled out an alternative · ~ could not decide · ○ method only<br><b>Colour:</b> '
           + ' '.join(f'<span class="v78sw" style="background:{C.STC[k][0]};border-color:{C.STC[k][1]}">{n}</span>' for k, n in
                      [('f', 'full cohort / later test'), ('c', 'confirmed'), ('s', 'superseded'), ('o', 'overturned (struck; arrow → what replaced it)'), ('m', 'method lesson')]))
    o.append(f'<div class="v78leg" style="left:70px;top:{ly}px;width:1140px">{leg}</div>')
    o.append(so(d['so'], d['tag'], ly + 38))
    o.append('<span class="pg"></span></section>')
    return ''.join(o)

def n2():
    d = C.N2
    o = [sec_open(d['title']), ask(d['ask'])]
    rows = ['<tr><th>step</th><th>small-sample finding (stage)</th><th>full cohort / intervention (stage)</th><th>status</th><th>lesson</th></tr>']
    for st, what, a, b, k, les in C.N2ROWS:
        rows.append(f'<tr><td><b>{st}</b><br><span class="v78sub">{E(what)}</span></td><td>{E(a)}</td><td>{E(b)}</td><td>{C.chip(k)}</td><td class="v78les">{les}</td></tr>')
    o.append(f'<table class="tb v78tb" style="position:absolute;left:70px;top:100px;width:830px">{"".join(rows)}</table>')
    L = ['<div class="v78box" style="left:915px;top:100px;width:295px"><div class="v78bh">What the small samples taught us (slide 176)</div>']
    L += [f'<div class="v78li"><span class="v78n">{q}</span> <b>{E(h)}</b>: {txt}</div>' for q, h, txt in C.N2LESSONS]
    L.append('</div>')
    o.append(''.join(L))
    # the two small-sample charts of slide 174 (v78 176), copied unchanged with their three grey lines, moved up
    s174 = SEC[174]
    sv = re.search(r'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 140" role="img" aria-label="Two small-sample traps".*?</svg>', s174, flags=re.S).group(0)
    fx = re.search(r'<div class="fxu" style="left:930px;top:578px;width:290px">.*?<div class="fxkey">.*?</div></div>', s174, flags=re.S).group(0)
    o.append(sv.replace('left:70px;top:552px', 'left:70px;top:490px'))
    o.append(fx.replace('left:930px;top:578px', 'left:930px;top:514px'))
    o.append(so(d['so'], d['tag'], 676))
    o.append('<span class="pg"></span></section>')
    return ''.join(o)

def tl():
    d = C.TL
    o = [sec_open(d['title'], 'Backup · how we got here', ov=True), ask(d['ask'])]
    def cards(items, y, h, lab, col):
        n = len(items); gap = 10; w = (1140 - gap * (n - 1)) / n
        out = [f'<div class="v78rowlab" style="left:70px;top:{y - 24}px;color:{col}">{lab}</div>']
        for i, (st, sub, txt, ch) in enumerate(items):
            x = 70 + i * (w + gap)
            chips = ''.join(C.chip(c) for c in C.TL_TOPCHIP.get(st, [ch] if ch else []))
            out.append(f'<div class="v78tc" style="left:{x:.1f}px;top:{y}px;width:{w:.1f}px;height:{h}px;border-top-color:{col}">'
                       f'<div class="v78tch">{E(st)}</div><div class="v78sub">{E(sub)}</div><div class="v78tct">{E(txt)}</div><div class="v78tcc">{chips}</div></div>')
            if i < n - 1:
                out.append(f'<div class="v78arr" style="left:{x + w - 2:.1f}px;top:{y + h / 2 - 9:.1f}px;color:{col}">›</div>')
        return out
    o += cards(C.TL_TOP, 134, 190, 'Stages 1–9 · small samples (20–200 papers), 2026-10', '#1B2230')
    o.append('<div class="v78down">↓ the small samples could not separate “small effect” from “no effect” in a given layer → new design ↓</div>')
    o += cards(C.TL_BOT, 384, 190, 'Stages 10–13 and the later locked tests · full cohort (9,108 papers), interventions, rules fixed first', '#3C78B4')
    o.append(so(d['so'], d['tag'], 612))
    o.append('<span class="pg"></span></section>')
    return ''.join(o)

TAGCL = {'settled': 'settled', 'solid': 'solid', 'expl': 'expl', 'desc': 'desc', 'lsup': 'lsup', 'lnot': 'lnot'}
def card(c):
    o = [sec_open(c['title'], 'Backup · evidence card', ov=True), ask(c['ask'])]
    o.append('<div class="v78tags" style="left:70px;top:104px">Strength: ' + ' '.join(f'<span class="tg {TAGCL[k]}">{E(v)}</span>' for k, v in c['tags']) + '</div>')
    loc = ''.join(f'<span class="v78loc{" on" if i == c["step"] else ""}">S{i}</span>' for i in range(1, 8))
    o.append(f'<div class="v78locw" style="left:850px;top:102px">step: {loc}</div>')
    rows = ['<tr><th>main evidence (test)</th><th>result</th><th>95% CI</th><th>n</th><th>slide</th></tr>']
    rows += [f'<tr><td>{E(a)}</td><td><b>{E(b)}</b></td><td>{E(ci)}</td><td>{E(n)}</td><td>{E(sl)}</td></tr>' for a, b, ci, n, sl in c['rows']]
    o.append(f'<table class="tb v78tb v78ct" style="position:absolute;left:70px;top:134px;width:690px">{"".join(rows)}</table>')
    box = ['<div class="v78box" style="left:780px;top:134px;width:430px"><div class="v78bh">Earlier stages</div>']
    box += [f'<div class="v78li">{C.chip(k)} {E(x)}</div>' for k, x in c['earlier']]
    box.append('<div class="v78bh" style="margin-top:6px">Ruled out</div>')
    box += [f'<div class="v78li">⊘ {E(x)}</div>' for x in c['ruled']]
    box.append('<div class="v78bh" style="margin-top:6px">Does not show</div>')
    box += [f'<div class="v78li"><span class="ul">{E(x)}</span></div>' for x in c['notshow']]
    box.append('</div>')
    o.append(''.join(box))
    MB = ['S1 · recognised, not said', 'S2 · L0–L4 input words', 'S3 · L4–L24 read-in', 'S4 · L24–L40 meaning', 'S5 · L40–L52 delivery', 'S6 · L48–L56 held', 'S7 · L56–L63 writing']
    mech = '<span class="v78ma">→</span>'.join(f'<span class="v78mb{" on" if i == c["step"] else ""}">{E(m)}</span>' for i, m in enumerate(MB, 1))
    o.append(f'<div class="v78mech" style="left:70px;top:478px;width:700px"><div style="font-size:13px;font-weight:700;margin-bottom:3px">Where this step sits in the mechanism</div>{mech}</div>')
    chs = []
    for lab, sub, cells in C.ROWS:
        it = cells.get(c['step'])
        if it:
            bg, fg = C.STC[it[0][2]]; chs.append(f'<span class="v78sc" style="background:{bg};border-color:{fg}">{E(lab)}</span>')
        else: chs.append(f'<span class="v78sc off">{E(lab)}</span>')
    o.append(f'<div class="v78mech" style="left:70px;top:560px;width:700px;font-size:13px"><div style="font-weight:700;margin-bottom:3px">Stages that feed this step (colour = status, as on slide 134)</div>{"".join(chs)}</div>')
    o.append(so(c['so'], ('desc', 'evidence card: numbers as on the cited slides'), 668))
    o.append('<span class="pg"></span></section>')
    return ''.join(o)

NEWS = {'N1': n1(), 'N2': n2(), 'TL': tl()}
for i, c in enumerate(C.CARDS, 1): NEWS['E%d' % i] = card(c)
NEWT = {'N1': C.N1['title'], 'N2': C.N2['title'], 'TL': C.TL['title']}
for i, c in enumerate(C.CARDS, 1): NEWT['E%d' % i] = c['title']

CSS = '''
/* v78 (2026-11-30): stages strip, stage x step matrix, small vs large by step, timeline, evidence cards */
.v78c{display:inline-block;font-family:"Noto Sans SC",system-ui,sans-serif;font-size:12px;line-height:1.2;padding:0 5px;border:1px solid;border-radius:5px;white-space:nowrap;vertical-align:1px;background:#fff;font-weight:400}
.v78strip{background:rgba(251,250,245,.97);border-left:3px solid #9B7BD8;border-radius:4px;padding:1px 8px;box-sizing:border-box}
.v78strip .it{margin:0}
.v78strip .v78c{line-height:1.05;padding:0 4px}
.v78mech{position:absolute;z-index:4;font-family:var(--hand);color:#22304A}
.v78mb{display:inline-block;box-sizing:border-box;width:88px;height:44px;vertical-align:middle;border:1.5px solid #C9CED6;border-radius:6px;background:#fff;color:#8A8F98;font-size:12.5px;line-height:1.1;padding:3px 4px;text-align:center}
.v78mb.on{background:#3C78B4;border-color:#3C78B4;color:#fff;font-weight:700}
.v78ma{display:inline-block;width:12px;text-align:center;color:#A9AEB6;vertical-align:middle}
.v78sc{display:inline-block;border:1px solid;border-left-width:3px;border-radius:4px;padding:1px 5px;margin:0 4px 4px 0;font-size:12.5px}
.v78sc.off{color:#C2C6CD;border-color:#E2E5EA;background:#fff}
.v78grid{position:absolute;z-index:4;display:grid;gap:0;font-family:var(--hand);color:#22304A}
.v78h{font-size:13px;line-height:1.08;font-weight:700;padding:3px 4px;border-bottom:2px solid #22304A;background:#F4F1FA;color:#3B2D63}
.v78corner{background:none;color:#6A7385;font-weight:400}
.v78rl{font-size:14px;line-height:1.05;padding:3px 4px;border-bottom:1px dashed rgba(170,180,197,.6);display:flex;flex-direction:column;justify-content:center}
.v78rl span{font-size:12px;color:#6A7385}
.v78cell{font-size:14px;line-height:1.04;padding:2px 4px 2px 5px;border-left:3px solid transparent;border-bottom:1px solid #FBFAF5;border-right:1px solid #FBFAF5;overflow:hidden;display:flex;flex-direction:column;justify-content:center}
.v78empty{color:#C9CED6;text-align:center;border-bottom:1px dashed rgba(170,180,197,.35)}
.v78it{display:block}
.v78sym{font-weight:700}
.v78leg,.v78tags,.v78locw,.v78rowlab,.v78down{position:absolute;z-index:4;font-family:var(--hand);font-size:13px;line-height:1.3;color:#22304A}
.v78sw{display:inline-block;border:1px solid;border-left-width:3px;border-radius:3px;padding:0 5px;margin-right:3px;font-size:12.5px}
.v78tb{font-size:13px !important;line-height:1.2 !important;font-family:var(--hand)}
.v78tb th{font-size:13px !important;padding:3px 8px 3px 0 !important}
.v78tb td{padding:4px 8px 4px 0 !important}
.v78sub{font-size:12px;color:#6A7385}
.v78les{color:#D9772B;font-weight:700;white-space:nowrap}
.v78box{position:absolute;z-index:4;font-family:var(--hand);font-size:13px;line-height:1.22;color:#22304A;background:#fff;border:1.5px solid #D5D9E0;border-radius:8px;padding:6px 10px;box-sizing:border-box}
.v78bh{font-weight:700;color:#3B2D63;border-bottom:1px solid #E2E5EA;margin-bottom:3px}
.v78li{margin:2px 0}
.v78n{display:inline-block;width:18px;height:18px;border-radius:50%;background:#D9772B;color:#fff;text-align:center;font-size:12px;line-height:18px;font-family:"Noto Sans SC",sans-serif}
.v78loc{display:inline-block;width:34px;text-align:center;border:1px solid #C9CED6;border-radius:4px;margin-left:3px;color:#A9AEB6;background:#fff}
.v78loc.on{background:#3C78B4;color:#fff;border-color:#3C78B4;font-weight:700}
.v78rowlab{font-weight:700}
.v78tc{position:absolute;z-index:4;box-sizing:border-box;background:#fff;border:1.5px solid #D5D9E0;border-top-width:4px;border-radius:8px;padding:5px 7px;font-family:var(--hand);color:#22304A;overflow:hidden}
.v78tch{font-weight:700;font-size:15px;line-height:1.1}
.v78tct{font-size:13px;line-height:1.2;margin-top:3px}
.v78tcc{position:absolute;left:6px;bottom:5px;right:4px}
.v78tcc .v78c{margin:1px 2px 0 0}
.v78arr{position:absolute;z-index:5;font-size:22px;font-weight:700;line-height:18px}
.v78down{left:70px;top:330px;width:1140px;text-align:center;color:#B54708;font-size:14px}
'''
_li = head.rfind('</style>'); assert _li > 0
head2 = head[:_li] + CSS + head[_li:]

out = []
for i, o in enumerate(order):
    s = SEC[o[1]] if o[0] == 'old' else NEWS[o[1]]
    if i > 0: s = re.sub(r'^(<section class="slide[^"]*?) on"', r'\1"', s)
    out.append(s)
# jump menu
groups = []
for i, o in enumerate(order):
    if o[0] == 'old': g = OLDG[o[1]]; title = html.escape(renum_text(OLDT[o[1]]))
    else:
        g = OLDG[133] if o[1] in ('N1', 'N2') else OLDG[184]; title = html.escape(NEWT[o[1]])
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
assert '<span class="toc-cnt">184 slides</span>' in tail2
tail2 = tail2.replace('<span class="toc-cnt">184 slides</span>', f'<span class="toc-cnt">{N} slides</span>')
open(W + 'deck_v78.html', 'w', encoding='utf-8').write(head2 + '\n'.join(out) + tail2)
# images: rebuilt story-band figures replace the copies in 38_v78/story16x9/ (originals in 31_figures/ and 33_v73/ untouched)
for f in ('exp2story_a.png', 'exp2story_b.png'): shutil.copyfile(W + 'fig/' + f, W + 'story16x9/' + f)
json.dump({'v77_to_v78': {str(k): v for k, v in REN.items()}, 'new': NEWP,
           'note': 'v78: N1 after v77 133 (=134), N2 before v77 159 (=160), backup timeline 187, evidence cards E-S1..E-S7 188-194; v77 134-158 -> +1, 159-184 -> +2'},
          open(W + 'renumber_map_v77_v78.json', 'w'), indent=0)
json.dump({'slide_refs': REFLOG, 'matrix_s_refs': FIXES}, open(W + 'refs_v78.json', 'w'), indent=0, ensure_ascii=False)
inv = {v: kk for kk, v in REN.items()}
md = ['# v78 table of contents (★ = new in v78; v77 page in brackets)', '']
for g, items in groups:
    md.append(f'## {html.unescape(g)} ({items[0][0]}–{items[-1][0]})')
    md += [f'{n}. {"★ " if n in NEWP.values() else ""}{html.unescape(ti)}' + (f'  (v77 p{inv[n]})' if n in inv else '') for n, ti in items]
    md.append('')
open(W + 'toc_v78.md', 'w').write('\n'.join(md))
print('pages', N, 'slide refs changed', len(REFLOG), 'matrix refs fixed', len(FIXES), 'new', NEWP)
