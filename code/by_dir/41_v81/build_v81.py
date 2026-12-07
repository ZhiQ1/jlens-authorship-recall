"""HTML v80 -> v81 (2026-12-06; user-approved wording + full sync: 40_summary/summary_20261204.md incl. the 2026-12-06 additions).
1. Six new pages after v80 slide 174 = v81 175-180 (first-token follow-ups: gate type, band key + key vs surname, first-token search,
   second model, given-first, So (section)) + two backups at the end = v81 217 (still to explain, update) and 218 (after-surname check).
2. Add-only notes on existing pages (v80 numbers -> v81): 38, 131, 132 (pointer to the new matrix rows), 166, 174, 181 (one-sentence answer),
   187 -> 193 (evidence ledger), 190 -> 196 (open questions), 195 -> 201 (limits), 200 -> 206 (glossary), 210 -> 216 (still to explain).
   Inserted AFTER renumbering (texts carry v81 numbers).
3. Every "slide N" reference in old pages renumbered (v80 >= 175 -> +6); jump menu rebuilt. Nothing is deleted.
4. deck_v81_pptxvariant.html: same deck, new pages' slide refs in pptx v23f numbering (HTML N -> N + 8 for N >= 126; below via map).
usage: build_v81.py"""
import re, json, html, sys
W = '/home/zhang.zhiqi2/jlens_work/41_v81/'
sys.path.insert(0, W)
import content_v81 as C
assert C.numcheck()
t0 = open('/home/zhang.zhiqi2/jlens_work/40_v80/deck_v80.html', encoding='utf-8').read()
ms = list(re.finditer(r'<section class="slide[^"]*"[^>]*>.*?</section>', t0, flags=re.S))
NOLD = len(ms); assert NOLD == 210, NOLD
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
def _keep_unchanged(fn):
    def rep(txt):
        def one(m):
            nums = expand(m.group(3))
            if all(1 <= x <= NOLD and REN.get(x) == x for x in nums): return m.group(0)
            return fn(m.group(0))
        return REF.sub(one, txt)
    return rep
NEWK = list(range(175, 181))
order = [('old', n) for n in range(1, 175)] + [('new', x) for x in NEWK] + [('old', n) for n in range(175, NOLD + 1)] + [('new', 217), ('new', 218)]
REN = {o[1]: i + 1 for i, o in enumerate(order) if o[0] == 'old'}
NEWP = {o[1]: i + 1 for i, o in enumerate(order) if o[0] == 'new'}
N = len(order); assert N == 218 and all(NEWP[x] == x for x in NEWP)
assert all(REN[n] == n for n in range(1, 175)) and all(REN[n] == n + 6 for n in range(175, 211))
NEWS = {p: C.NEW_PAGES[p]() for p in NEWP}
NEWT = {p: html.unescape(re.search(r'aria-label="([^"]*)"', NEWS[p]).group(1)) for p in NEWS}

# ---------------- 1. renumber "slide N" in all old sections (before any v81 insertion)
RENUM = _keep_unchanged(renum_text)
for n in SEC: SEC[n] = on_text(SEC[n], RENUM)
assert not any(re.search(r'>[^<]*\bs\. (17[5-9]|1[89]\d|20\d|210)\b', SEC[n]) for n in SEC), 's. refs >= 175 in old pages'

# ---------------- 2. add-only notes (v80 page numbers; texts use v81 numbers)
CNT = {}
def sub1(sl, old, new):
    assert SEC[sl].count(old) == 1, (sl, old[:60], SEC[sl].count(old))
    SEC[sl] = SEC[sl].replace(old, new); CNT[sl] = CNT.get(sl, 0) + 1
PGE = '<span class="pg"></span></section>'
UPD = ('<div class="note-h" data-v81="update" style="left:{l}px;top:{t}px;width:{w}px;font-size:{fs}px;line-height:1.25;z-index:8">'
       '<b>Update (2026-12-06):</b> {txt}</div>')
def note(sl, l, t_, w, txt, fs=12, anchor=PGE):
    sub1(sl, anchor, UPD.format(l=l, t=t_, w=w, fs=fs, txt=txt) + anchor)
EX = '<span class="tg expl">exploratory</span>'
note(38, 70, 500, 1140, 'the writing step (not one of H1–H3) gained five follow-ups, all exploratory: the silence is mainly the <b>first answer slot</b> (slide 175); '
     'band A hands the late MLPs a <b>key, not the written surname</b> (slide 176); first-token search <b>1.8% → 7.3%</b> (slide 177); both locked writing-step results '
     '<b>replicate on Qwen3-14B</b> (slide 178). Predictions and verdicts of H1–H3 unchanged ' + EX, fs=11.5, anchor='</section>')
note(131, 70, 448, 560, 'follow-ups ' + EX + ' — the gate is mainly the <b>first answer slot</b> (a surname placed first gets +0.3 to +0.5 vs +1.5); the late MLPs read a '
     '<b>key, not a written surname</b>; searching the first token <b>1.8% → 7.3%</b>; replicates on Qwen3-14B (slides 175–180)', fs=11.5)
sub1(132, PGE, '<div data-v81="update" class="note-h" style="left:640px;top:62px;width:440px;font-size:11px;line-height:1.25;z-index:8">'
     '<b>Update (2026-12-06):</b> seven follow-up rows of the first-token gate group (all exploratory) are on slide 180</div>' + PGE)
note(166, 750, 632, 460, 'follow-ups ' + EX + ': gate type, relay key, first-token search, second model, given-first — slides 175–180', fs=11)
note(174, 70, 582, 1140, 'follow-ups ' + EX + ' (slides 175–180): the gate is mainly the <b>first answer slot</b>; band A hands on a <b>key, not the written surname</b>; '
     'searching the first token recovers <b>1.8% → 7.3%</b>; both locked results <b>replicate on Qwen3-14B</b>; given-first pushes are author memory', fs=11.5)
note(181, 580, 62, 545, 'exploratory follow-ups sharpen “stalls at writing”: the stall is at the <b>first answer slot</b> itself, the late MLPs read a <b>key, not a written surname</b>, '
     'and the writing-step results replicate on Qwen3-14B (slides 175–180); the one-sentence answer is unchanged', fs=10.5)
sub1(187, PGE, '<div data-v81="update" style="position:absolute;left:70px;top:548px;width:1140px;z-index:5;font-family:\'Noto Sans SC\',system-ui,sans-serif;font-size:12px;color:#22304A">'
     '<b>Added since (2026-12-06):</b> ⑧ gate = first answer slot ' + EX + ' slide 175 · relay key, not the written surname ' + EX + ' slide 176 · '
     'first-token search 1.8% → 7.3% ' + EX + ' slide 177 · replication on Qwen3-14B ' + EX + ' slide 178 · given-first push = author memory ' + EX + ' slide 179</div>' + PGE)
note(190, 80, 428, 196, 'Qwen3-14B (same family) replicates the two locked writing-step results, smaller (exploratory, slide 178); a model of another family is still to do', fs=10)
note(190, 532, 532, 200, 'first-token search done: 1.8% → 7.3% (exploratory, slide 177)', fs=10)
note(195, 660, 424, 550, 'limits of the follow-ups (slides 175–180): formats differ in more than order; oracle pick for “best 5”; Qwen3-14B same family; key = only “not the surname direction”', fs=10, anchor='<span class="pg"></span><div class="soln"')
note(200, 70, 655, 1140, '<b>follow-up tests (slides 175–180, 217–218):</b> gate-type test (175) · band-key and key-vs-surname tests (176) · first-token search (177) · '
     'second-model replication on Qwen3-14B (178) · given-first test (179) · after-surname check (218) → exploratory, rules written before the data. '
     'Plain terms: band A = MLPs L52–56, band B = MLPs L57–61; first answer slot = the position that predicts the first name token; key = the part of band A’s write that band B reads', fs=11)
note(210, 70, 612, 1140, '④ and ⑤ narrowed, ② narrowed, ⑦ (a dip after “Surname,”) added and solved — slide 217; after-surname check: slide 218', fs=12)
GL = {'old': 'Part 7 · Summary (133–190)', 'new': 'Part 7 · Summary (133–196)'}
CSS = '''
/* v81 (2026-12-06): first-token follow-up pages; update notes */
.note-h[data-v81]{background:#FFF6DC;border:1.5px dashed #D9772B}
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
        else: g = OLDG[174] if o[1] < 200 else OLDG[210]; title = html.escape(NEWT[o[1]])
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
    assert f'<span class="toc-cnt">{NOLD} slides</span>' in tail2
    tail2 = tail2.replace(f'<span class="toc-cnt">{NOLD} slides</span>', f'<span class="toc-cnt">{N} slides</span>')
    h = head2 + '\n'.join(out) + tail2
    h = h.replace(GL['old'], GL['new'])
    return h, groups
REFLOG_OLD = list(REFLOG)
html_out, groups = assemble(NEWS)
open(W + 'deck_v81.html', 'w', encoding='utf-8').write(html_out)
# ---------------- pptx variant (new pages only: refs in pptx numbering, v23f = HTML v81 order)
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
def h2p_s(txt):   # "s. N" in the new pages' matrix rows
    return re.sub(r'\bs\. (\d{3})\b', lambda m: ('s. ' + str(int(m.group(1)) + 8)) if int(m.group(1)) >= 126 else m.group(0), txt)
NEWS_P = {p: on_text(NEWS[p], lambda x: h2p_s(h2p_text(x))) for p in NEWS}
hp, _ = assemble(NEWS_P)
open(W + 'deck_v81_pptxvariant.html', 'w', encoding='utf-8').write(hp)
json.dump({'v80_to_v81': {str(k): v for k, v in REN.items()}, 'new': NEWP,
           'note': 'v81: six follow-up pages after v80 174 (= v81 175-180); v80 175-210 -> +6 (181-216); backups 217 (still to explain, update), 218 (after-surname)'},
          open(W + 'renumber_map_v80_v81.json', 'w'), indent=0)
json.dump({'slide_refs': REFLOG_OLD, 'edits': CNT}, open(W + 'refs_v81.json', 'w'), indent=0, ensure_ascii=False)
inv = {v: kk for kk, v in REN.items()}
md = ['# v81 table of contents (★ = new in v81; v80 page in brackets)', '']
for g, items in groups:
    md.append(f'## {html.unescape(g)} ({items[0][0]}–{items[-1][0]})')
    md += [f'{n}. {"★ " if n in NEWP.values() else ""}{html.unescape(ti)}' + (f'  (v80 p{inv[n]})' if n in inv else '') for n, ti in items]
    md.append('')
open(W + 'toc_v81.md', 'w').write('\n'.join(md))
print('pages', N, 'bytes', len(html_out.encode()), 'slide refs changed', len(REFLOG_OLD), 'edits', CNT, 'GL replaced', GL['new'] in html_out)
