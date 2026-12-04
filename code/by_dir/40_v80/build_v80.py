"""HTML v79 -> v80 (2026-12-03; user-approved results + wording: 40_summary/summary_20261203.md, corrected section 二 / wording item 2).
1. Nine new pages after v79 slide 165 = v80 166-174 (first-token gate block) + one backup page at the end = v80 210 (still to explain).
2. Add-only notes on existing pages (v79 numbers -> v80): 131, 132 (Part 6 evidence matrix: rows from 27_v67/canonical_matrix.md),
   141, 159, 177->186, 178->187, 181->190, 186->195, 191->200 (glossary codes), 200->209. Inserted AFTER renumbering (texts carry v80 numbers).
3. Every "slide N" reference in old pages renumbered (v79 >= 166 -> +9); jump menu rebuilt. Nothing is deleted.
4. deck_v80_pptxvariant.html: same deck, new pages' slide refs in pptx v23e numbering (HTML N -> N + 8 for N >= 126; below via map).
usage: build_v80.py"""
import re, json, html, sys
W = '/home/zhang.zhiqi2/jlens_work/40_v80/'
sys.path.insert(0, W)
import content_v80 as C
t0 = open('/home/zhang.zhiqi2/jlens_work/39_v79/deck_v79.html', encoding='utf-8').read()
ms = list(re.finditer(r'<section class="slide[^"]*"[^>]*>.*?</section>', t0, flags=re.S))
NOLD = len(ms); assert NOLD == 200, NOLD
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
_renum0 = None
def _keep_unchanged(fn):
    """leave a reference untouched when none of its numbers changes (fmt() would rewrite '164–165' as '164, 165')"""
    def rep(txt):
        def one(m):
            nums = expand(m.group(3))
            if all(1 <= x <= NOLD and REN.get(x) == x for x in nums): return m.group(0)
            return fn(m.group(0))
        return REF.sub(one, txt)
    return rep
NEWK = list(range(166, 175))
order = [('old', n) for n in range(1, 166)] + [('new', x) for x in NEWK] + [('old', n) for n in range(166, NOLD + 1)] + [('new', 210)]
REN = {o[1]: i + 1 for i, o in enumerate(order) if o[0] == 'old'}
NEWP = {o[1]: i + 1 for i, o in enumerate(order) if o[0] == 'new'}
N = len(order); assert N == 210 and all(NEWP[x] == x for x in NEWP)
assert all(REN[n] == n for n in range(1, 166)) and all(REN[n] == n + 9 for n in range(166, 201))
NEWS = {p: C.NEW_PAGES[p]() for p in NEWP}
NEWT = {p: html.unescape(re.search(r'aria-label="([^"]*)"', NEWS[p]).group(1)) for p in NEWS}

# ---------------- 1. renumber "slide N" in all old sections (before any v80 insertion)
RENUM = _keep_unchanged(renum_text)
for n in SEC: SEC[n] = on_text(SEC[n], RENUM)
assert not any(re.search(r'>[^<]*\bs\. (16[6-9]|1[7-9]\d|20\d)\b', SEC[n]) for n in SEC), 's. refs >= 166 in old pages'

# ---------------- 2. add-only notes (v79 page numbers; texts use v80 numbers)
CNT = {}
def sub1(sl, old, new):
    assert SEC[sl].count(old) == 1, (sl, old[:60], SEC[sl].count(old))
    SEC[sl] = SEC[sl].replace(old, new); CNT[sl] = CNT.get(sl, 0) + 1
PGE = '<span class="pg"></span></section>'
UPD = ('<div class="note-h" data-v80="update" style="left:{l}px;top:{t}px;width:{w}px;font-size:{fs}px;line-height:1.25;z-index:8">'
       '<b>Update (2026-12-03):</b> {txt}</div>')
def note(sl, l, t_, w, txt, fs=12, anchor=PGE):
    sub1(sl, anchor, UPD.format(l=l, t=t_, w=w, fs=fs, txt=txt) + anchor)
note(131, 70, 380, 560, 'where the writing step loses the answer — the first name token: the late MLPs push the surname (<b>+2.2</b>) but not the initial (<b>≈ 0</b>) '
     'for every paper; recognised papers get a larger surname push (<b>+1.6</b>) (slides 166–174)')
note(141, 500, 4, 555, 'lost at the first name token — no title-specific push toward the initial (<b>≈ 0</b>, bounded), <b>+2.2</b> toward the surname (slides 170, 172)', fs=11)
note(159, 125, 440, 1000, 'the writing step one level further — <span class="mk">the answer is lost at the first name token</span>, a gate that is the same for every paper; '
     'recognition shows up at the surname step (slides 166–174)', fs=11.5)
note(177, 840, 415, 380, '“starting with the first name token” tested: the initial push is <b>≈ 0</b> for every paper (locked); after a wrong first token the true surname '
     'follows in <b>1.7%</b> (exploratory) (slides 169–171)', fs=11)
sub1(178, PGE, '<div data-v80="update" style="position:absolute;left:70px;top:510px;width:1140px;z-index:5;font-family:\'Noto Sans SC\',system-ui,sans-serif;font-size:12px;color:#22304A">'
     '<b>Added since (2026-12-03):</b> ⑧ the first-token gate — initial push ≈ 0, surname +2.2 <span class="tg lsup">locked</span> slide 170 · '
     'recognition shows up at the surname step (+1.6) <span class="tg lsup">locked</span> slide 171 · surname-first prompts do not help '
     '<span class="tg lnot">locked · not supported</span> slide 168 · two-stage relay <span class="tg expl">exploratory</span> slide 172</div>' + PGE)
note(181, 530, 470, 200, 'first-token forcing done (exploratory, slide 169); what is still open: slide 210', fs=10.5)
note(181, 758, 410, 200, 'the “a name comes next” signal forms only at L60–L62 (exploratory, slide 173)', fs=10.5)
note(186, 70, 400, 570, 'limits of the first-token tests (slides 166–174): <span class="ul">readable at the initial is not recognition-specific</span>; '
     '<span class="ul">the silent initial is carried by initial-first names (75%)</span>; push on a fixed scale (own scale lifts the initial by ~0.5: an artefact); '
     '<span class="ul">“recognised” = Stage 10/11 output</span>, few high-citation pairs (22 + 29); teacher forcing, one prompt format, direct effects only, weak probe (±0.03)',
     fs=11, anchor='<span class="pg"></span><div class="soln"')
sub1(191, PGE, '<div data-v80="update" style="position:absolute;left:70px;top:605px;width:1140px;z-index:5;font-family:var(--hand);font-size:14px;line-height:1.35;color:#22304A">'
     '<b>Added 2026-12-03 (first-token tests, slides 166–174):</b> surname-first prompt test · piece-unlock test (slide 168) → addendum 39 P1–P3, deviation note D39-1 · '
     'generation battery (slide 169) → G1–G6 · readable-but-not-written test (slide 170) → addendum 40 T1–T3, deviation note D40-1 · recognition-matched test (slide 171) → addendum 41 U1–U3, '
     'deviation note D41-1 · relay, mid-band and unknown-write analyses (slides 172–173) → exploratory</div>' + PGE)
note(200, 70, 265, 690, 'recall stalls at the first name token — initial push <b>≈ 0</b> for every paper, surname <b>+2.2</b>; recognised papers <b>+1.6</b> at the surname '
     '(locked, slides 170–171)', fs=11.5)
# Part 6 evidence matrix (slide 132): rows from 27_v67/canonical_matrix.md (Writing step rows + First-token gate group, 2026-12-03)
def mcell(sym, test, num, strength, ref):
    bg, fg = {'✓': ('#e7f1fb', '#2E5E8C'), '(✓)': ('#f9eeda', '#8A5A12'), '~': ('#f0efec', '#5A6170'), '✗': ('#fbe9e7', '#A63A2E')}[sym]
    sc = {'locked': ('#E6EFF8', '#3C78B4'), 'locked·not': ('#FBE9E7', '#C84A3E'), 'exploratory': ('#FCEBDD', '#B54708')}[strength]
    lab = {'locked': 'locked', 'locked·not': 'locked · not supp.', 'exploratory': 'exploratory'}[strength]
    return (f'<td style="width:22px;text-align:center;font-weight:700;font-size:11.5px;line-height:1;background:{bg};color:{fg};padding:0">{sym}</td>'
            f'<td style="padding:0 4px;font-size:10.5px;line-height:1;background:{bg}">{test}: <b>{num}</b></td>'
            f'<td style="padding:0 2px;white-space:nowrap"><span style="display:inline-block;padding:0 4px;border-radius:3px;background:{sc[0]};color:{sc[1]};border:1px solid {sc[1]};font-size:10px;line-height:1.1">{lab}</span></td>'
            f'<td style="padding:0 6px 0 2px;font-size:11px;line-height:1;color:#6A7385;white-space:nowrap">s. {ref}</td>')
CELLS = [mcell('✗', 'surname-first prompts help', '−0.022 / −0.027', 'locked·not', 168),
         mcell('✓', 'one name piece unlocks the other', '0.45 vs 0.10', 'locked', 168),
         mcell('✓', 'no push toward the initial', '+0.07 (±0.5); surname +2.2', 'locked', 170),
         mcell('✓', 'surname push larger if recognised', 'TC +1.56', 'locked', 171),
         mcell('✗', 'initial readable only if recognised', 'TC +0.008', 'locked·not', 171),
         mcell('(✓)', 'two-stage relay L52–56 → L57–61', 'path ≈ 1.07; general', 'exploratory', 172)]
MROWS = ''.join('<tr style="border-bottom:1px solid #fff">' + CELLS[i] + CELLS[i + 1] + '</tr>' for i in (0, 2, 4))
sub1(132, PGE, '<div data-v80="matrix-add" style="position:absolute;left:630px;top:552px;width:590px;z-index:6;border:2.5px solid #D9772B;border-radius:8px;background:rgba(255,255,255,.95);overflow:hidden;font-family:var(--hand)">'
     '<div style="font-weight:700;font-size:11px;line-height:1;padding:1px 6px;border-bottom:2px solid #22304A;background:rgba(255,228,94,.35);">First-token gate (new group, 2026-12-03)</div>'
     '<table style="border-collapse:collapse;width:100%;line-height:1;border-spacing:0">' + MROWS + '</table></div>' + PGE)
# group label in the summary card text (if present)
GL = {'old': 'Part 7 · Summary (133–181)', 'new': 'Part 7 · Summary (133–190)'}

CSS = '''
/* v80 (2026-12-03): first-token gate pages; update notes */
.note-h[data-v80]{background:#FFF6DC;border:1.5px dashed #D9772B}
'''
_li = head.rfind('</style>'); assert _li > 0
head2 = head[:_li] + CSS + head[_li:]
def assemble(news):
    out = []
    for i, o in enumerate(order):
        s = SEC[o[1]] if o[0] == 'old' else news[o[1]]
        if i > 0: s = re.sub(r'^(<section class="slide[^"]*?) on"', r'\1"', s)
        out.append(s)
    groups = []
    for i, o in enumerate(order):
        if o[0] == 'old': g = OLDG[o[1]]; title = html.escape(RENUM(OLDT[o[1]]))
        else: g = OLDG[165] if o[1] < 200 else OLDG[200]; title = html.escape(NEWT[o[1]])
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
    assert '<span class="toc-cnt">200 slides</span>' in tail2
    tail2 = tail2.replace('<span class="toc-cnt">200 slides</span>', f'<span class="toc-cnt">{N} slides</span>')
    h = head2 + '\n'.join(out) + tail2
    h = h.replace(GL['old'], GL['new'])
    return h, groups
REFLOG_OLD = list(REFLOG)
html_out, groups = assemble(NEWS)
open(W + 'deck_v80.html', 'w', encoding='utf-8').write(html_out)
# ---------------- pptx variant (new pages only: refs in pptx numbering)
PM = json.load(open('/home/zhang.zhiqi2/jlens_work/27_v67/pptx_map_v22x_v73.json')); H2P = {int(a): b for a, b in PM['v73_to_v22x_first'].items()}
def h2p_text(txt):
    def rep(m):
        nums = expand(m.group(3))
        if any(x < 1 or x > N for x in nums): return m.group(0)
        new = [x + 8 if x >= 126 else H2P[x] for x in nums]
        w = m.group(1)
        if len(set(new)) > 1 and not w.endswith('s'): w += 's'
        return w + m.group(2) + fmt(new)
    return REF.sub(rep, txt)
NEWS_P = {p: on_text(NEWS[p], h2p_text) for p in NEWS}
hp, _ = assemble(NEWS_P)
open(W + 'deck_v80_pptxvariant.html', 'w', encoding='utf-8').write(hp)
json.dump({'v79_to_v80': {str(k): v for k, v in REN.items()}, 'new': NEWP,
           'note': 'v80: nine first-token-gate pages after v79 165 (= v80 166-174); v79 166-200 -> +9 (175-209); backup "still to explain" = v80 210'},
          open(W + 'renumber_map_v79_v80.json', 'w'), indent=0)
json.dump({'slide_refs': REFLOG_OLD, 'edits': CNT}, open(W + 'refs_v80.json', 'w'), indent=0, ensure_ascii=False)
inv = {v: kk for kk, v in REN.items()}
md = ['# v80 table of contents (★ = new in v80; v79 page in brackets)', '']
for g, items in groups:
    md.append(f'## {html.unescape(g)} ({items[0][0]}–{items[-1][0]})')
    md += [f'{n}. {"★ " if n in NEWP.values() else ""}{html.unescape(ti)}' + (f'  (v79 p{inv[n]})' if n in inv else '') for n, ti in items]
    md.append('')
open(W + 'toc_v80.md', 'w').write('\n'.join(md))
print('pages', N, 'bytes', len(html_out.encode()), 'slide refs changed', len(REFLOG_OLD), 'edits', CNT, 'GL replaced', GL['new'] in html_out)
