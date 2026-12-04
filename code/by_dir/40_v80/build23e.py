"""2026-12-03 main pptx v23d -> v23e (same order as HTML v80; user-approved results + wording 40_summary/summary_20261203.md).
- nine new pages S174-S182 (= HTML v80 166-174, first-token gate) + backup S218 (= HTML v80 210, still to explain): native title, Now asking,
  So line + evidence tags; body = picture of the HTML page body (schematics, charts, three grey lines, category text) rendered from
  40_v80/deck_v80_pptxvariant.html (slide numbers in pptx numbering);
- add-only notes on S139, S140 (matrix rows from canonical_matrix.md), S149, S167, S185, S186, S189, S194, S199 (glossary), S208 (v23d numbers);
- "slide N" in our own text boxes renumbered v23d -> v23e (>= S174 -> +9);
- user shapes (upload "stage1-13 超长卷.pptx", same slide id) and Chinese boxes are never edited.
usage: build23e.py [DRY]"""
import sys, json, re, copy, uuid
from lxml import etree
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from PIL import Image
DRY = len(sys.argv) > 1
D = '/scratch/zhang.zhiqi2/jlens/351_stage10/reports/gslides_20261112/'
W = '/home/zhang.zhiqi2/jlens_work/40_v80/'
IN_, OUT = D + 'jlens_1113_pre_v23d.pptx', D + 'jlens_1113_pre_v23e.pptx'
AN = 'http://schemas.openxmlformats.org/drawingml/2006/main'; CJK = re.compile('[一-鿿]')
PFX = '[2026-12-03 v23e] '
prs = Presentation(IN_); SL = list(prs.slides); SW, SH = prs.slide_width, prs.slide_height; NS = len(SL); assert NS == 208
K = SW / 1280.0; PT = 0.5625
def E(v): return Emu(int(round(v * K)))
UPLOAD = Presentation(D + 'stage1-13 超长卷.pptx'); UPS = {su.slide_id: {x.shape_id for x in su.shapes} for su in UPLOAD.slides}
def user_ids(s): return UPS.get(s.slide_id, set())
LOG = {'edited': [], 'added': [], 'notes': {}, 'renum': [], 'stale_user_refs': []}
def old2new(n): return n + 9 if n >= 174 else n

def tb(slide, x, y, w, h, paras, size=13, font='Patrick Hand', fill=None, line=None):
    if fill or line:
        r = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, E(x - 6), E(y - 4), E(w + 12), E(h + 8))
        if fill: r.fill.solid(); r.fill.fore_color.rgb = RGBColor.from_string(fill)
        else: r.fill.background()
        if line: r.line.color.rgb = RGBColor.from_string(line); r.line.width = Pt(1.2); r.line.dash_style = 4
        st = r._element.find('{http://schemas.openxmlformats.org/presentationml/2006/main}style')
        if st is not None: r._element.remove(st)
        r.adjustments[0] = 0.08
        LOG['added'].append([None, r])
    sh = slide.shapes.add_textbox(E(x), E(y), E(w), E(h))
    tf = sh.text_frame; tf.word_wrap = True
    bp = tf._txBody.find('{%s}bodyPr' % AN)
    for a in ('lIns', 'rIns', 'tIns', 'bIns'): bp.set(a, '0')
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        for txt, st in runs:
            r = p.add_run(); r.text = txt; f = r.font
            f.size = Pt(st.get('size', size) * PT); f.bold = st.get('b', False); f.name = st.get('font', font)
            f.color.rgb = RGBColor.from_string(st.get('color', '22304A'))
            if st.get('strike'): r._r.get_or_add_rPr().set('strike', 'sngStrike')
    LOG['added'].append([None, sh])
    return sh

def note(k, x, y, w, h, runs, size=12):
    s = SL[k - 1]
    n0 = len(LOG['added'])
    tb(s, x, y, w, h, [runs], size=size, font='Noto Sans SC', fill='FFF6DC', line='D9772B')
    for it in LOG['added'][n0:]: it[0] = k
    LOG['notes'].setdefault(k, []).append('Update note added (HTML v80): the first-token gate block (slides S174-S182; backup S218).')

B = {'b': True}
U = ('Update (2026-12-03): ', B)
note(139, 70, 380, 560, 50, [U, ('where the writing step loses the answer — the first name token: the late MLPs push the surname (', {}), ('+2.2', B),
                             (') but not the initial (', {}), ('≈ 0', B), (') for every paper; recognised papers get a larger surname push (', {}), ('+1.6', B), (') (slides 174–182)', {})])
note(149, 830, 78, 400, 20, [U, ('lost at the first name token — initial push ≈ 0 (bounded), surname +2.2 (slides 178, 180)', {})], 10)
note(167, 130, 445, 1000, 30, [U, ('the writing step one level further — the answer is lost at the first name token, a gate that is the same for every paper; '
                               'recognition shows up at the surname step (slides 174–182)', {})], 12)
note(185, 836, 414, 380, 60, [U, ('“starting with the first name token” tested: the initial push is ≈ 0 for every paper (locked); after a wrong first token the true surname follows in 1.7% (exploratory) (slides 177–179)', {})], 11)
note(186, 70, 520, 1140, 30, [('Added since (2026-12-03): ', B), ('⑧ the first-token gate — initial push ≈ 0, surname +2.2 (locked) slide 178 · recognition shows up at the surname step (+1.6) (locked) slide 179 · '
                                                       'surname-first prompts do not help (locked · not supported) slide 176 · two-stage relay (exploratory) slide 180', {})], 11.5)
note(189, 535, 455, 195, 60, [U, ('first-token forcing done (exploratory, slide 177); what is still open: slide 218', {})], 10.5)
note(189, 762, 410, 195, 50, [U, ('the “a name comes next” signal forms only at L60–L62 (exploratory, slide 181)', {})], 10.5)
note(194, 70, 388, 580, 52, [U, ('limits of the first-token tests (slides 174–182): readable at the initial is not recognition-specific; the silent initial is carried by initial-first names (75%); '
                             'push on a fixed scale (own scale lifts the initial by ~0.5: an artefact); “recognised” = Stage 10/11 output, few high-citation pairs (22 + 29); '
                             'teacher forcing, one prompt format, direct effects only, weak probe (±0.03)', {})], 10)
note(199, 70, 610, 1140, 40, [('Added 2026-12-03 (first-token tests, slides 174–182): ', B), ('surname-first prompt test · piece-unlock test (slide 176) → addendum 39 P1–P3, deviation note D39-1 · '
                              'generation battery (slide 177) → G1–G6 · readable-but-not-written test (slide 178) → addendum 40 T1–T3, deviation note D40-1 · recognition-matched test (slide 179) → '
                              'addendum 41 U1–U3, deviation note D41-1 · relay, mid-band and unknown-write analyses (slides 180–181) → exploratory', {})], 12)
note(208, 70, 315, 690, 34, [U, ('recall stalls at the first name token — initial push ≈ 0 for every paper, surname +2.2; recognised papers +1.6 at the surname (locked, slides 178–179)', {})], 11.5)
# S140: matrix rows (canonical_matrix.md, 2026-12-03) in the free band right of "Now asking"
mrows = [('✗', 'surname-first prompts help', '−0.022 / −0.027', 'locked · not supported', 's. 176'),
         ('✓', 'one name piece unlocks the other', '0.45 vs 0.10', 'locked', 's. 176'),
         ('✓', 'no push toward the initial', '+0.07 (±0.5); surname +2.2', 'locked', 's. 178'),
         ('✓', 'surname push larger if recognised', 'TC +1.56', 'locked', 's. 179'),
         ('✗', 'initial readable only if recognised', 'TC +0.008', 'locked · not supported', 's. 179'),
         ('(✓)', 'two-stage relay L52–56 → L57–61', 'path ≈ 1.07; general', 'exploratory', 's. 180')]
SYC = {'✓': '2E5E8C', '(✓)': '8A5A12', '~': '5A6170', '✗': 'A63A2E'}
def rowruns(sym, a, b, c, d):
    return [(f'{sym} ', {'b': True, 'color': SYC[sym]}), (f'{a}: ', {}), (b, {'b': True}), (f' · {c} · {d}', {'color': 'B54708' if c == 'exploratory' else ('C84A3E' if 'not' in c else '3C78B4')})]
n0 = len(LOG['added'])
tb(SL[139], 66, 677, 1110, 37, [[('', {})]], size=9, font='Noto Sans SC', fill='FFFFFF', line='D9772B')
tb(SL[139], 66, 677, 1110, 11, [[('First-token gate (new group, 2026-12-03) — rows from the evidence matrix', {'b': True, 'color': 'B54708'})]], size=9.5, font='Noto Sans SC')
for i, r in enumerate(mrows):
    tb(SL[139], 66 + (i % 3) * 372, 690 + (i // 3) * 13, 368, 12, [rowruns(*r)], size=9, font='Noto Sans SC')
for it in LOG['added'][n0:]: it[0] = 140
LOG['notes'].setdefault(140, []).append('Matrix rows added (canonical_matrix.md 2026-12-03): first-token gate group.')

# ---------------- renumber "slide N" in our own text boxes
def walk(shapes):
    for sh in shapes:
        yield sh
        if sh.shape_type == 6: yield from walk(sh.shapes)
REF = re.compile(r'(\b[Ss]lides? )(\d+(?:\s*(?:[,–-]|and|to|&)\s*\d+)*)')
def remap(text): return REF.sub(lambda m: m.group(1) + re.sub(r'\d+', lambda x: str(old2new(int(x.group(0)))), m.group(2)), text)
ADDED_IDS = {(k, sh.shape_id) for k, sh in LOG['added']}
for k in range(1, NS + 1):
    s = SL[k - 1]; ups = user_ids(s)
    for sh in walk(s.shapes):
        if not sh.has_text_frame or (k, sh.shape_id) in ADDED_IDS: continue
        if sh.shape_id in ups or CJK.search(sh.text_frame.text):
            if REF.search(sh.text_frame.text): LOG['stale_user_refs'].append([k, sh.shape_id, sh.text_frame.text[:60]])
            continue
        ch = False
        for p_ in sh.text_frame.paragraphs:
            for r in p_.runs:
                nt = remap(r.text)
                if nt != r.text: r.text = nt; ch = True
        if ch:
            LOG['edited'].append([k, sh.shape_id]); LOG['renum'].append([k, sh.shape_id])
            LOG['notes'].setdefault(k, []).append('Slide references updated to v23e numbering (HTML v80 order).')

# ---------------- native new slides
exec(open('/home/zhang.zhiqi2/jlens_work/33_v73/pptx_helpers.py').read())       # BGREF (S16), shp, bg_and_number, clone, set_runs, TAGC
def base(title, ask, tagtxt):
    ns = prs.slides.add_slide(BGREF.slide_layout)
    for ph in list(ns.placeholders): ph._element.getparent().remove(ph._element)
    nb = bg_and_number(ns)
    clone(ns, shp(5)); tg = clone(ns, shp(6)); set_runs(tg, [(tagtxt, {})])
    ti = clone(ns, shp(7)); set_runs(ti, [(title, {'size': 22 * PT, 'bold': True})]); ti.left, ti.top, ti.width, ti.height = E(70), E(38), E(1080), E(34)
    ak = clone(ns, shp(8)); set_runs(ak, [('Now asking: ', {'size': 15 * PT, 'bold': True, 'color': '22304A'}), (ask, {'size': 15 * PT, 'bold': False, 'color': '22304A'})])
    ak.left, ak.top, ak.width, ak.height = E(70), E(76), E(1140), E(20)
    return ns, nb
def so_line(ns, nb, txt, tags, top, h=40, kind='So (this slide): '):
    b1 = clone(ns, shp(21)); b2 = clone(ns, shp(22)); st_ = clone(ns, shp(23))
    for b in (b1, b2): b.top, b.height = E(top), E(h)
    b1.left, b1.width = E(70), E(1140); b2.left = E(70)
    runs = [(kind, {'size': 14 * PT, 'bold': True, 'color': 'B54708'}), (txt + ' ', {'size': 14 * PT, 'bold': False, 'color': '22304A'})]
    for tg_, lab in tags:
        fg, hl = TAGC[tg_]; runs.append((' ' + lab + ' ', {'size': 11 * PT, 'bold': True, 'color': fg, 'font': 'Noto Sans SC', 'hl': hl}))
    set_runs(st_, runs)
    st_.left, st_.top, st_.width, st_.height = E(82), E(top + 3), E(1120), E(h - 6); st_.text_frame.word_wrap = True
    el_ = nb._element; el_.getparent().remove(el_); ns.shapes._spTree.append(el_)
import html as H
src = open(W + 'deck_v80_pptxvariant.html', encoding='utf-8').read()
secs = re.findall(r'<section class="slide[^"]*"[^>]*>.*?</section>', src, flags=re.S)
def vis(x): return H.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', x))).strip()
NEWSL = []
for n in list(range(166, 175)) + [210]:
    s = secs[n - 1]
    title = H.unescape(re.search(r'aria-label="([^"]*)"', s).group(1))
    tagtxt = vis(re.search(r'<span class="tag">(.*?)</span>', s).group(1))
    ask_ = vis(re.search(r'<p class="askl"[^>]*>(.*?)</p>', s, flags=re.S).group(1)).replace('Now asking: ', '', 1)
    so_ = re.search(r'<div class="soln"[^>]*>(.*?)</div>', s, flags=re.S).group(1)
    tags = re.findall(r'<span class="tg (\w+)">(.*?)</span>', so_)
    so_txt = vis(re.sub(r'<span class="tg \w+">.*?</span>', '', so_)); SOK = 'So (section): ' if so_txt.startswith('So (section): ') else 'So (this slide): '
    so_txt = so_txt.replace(SOK, '', 1)
    ns, nb = base(title, ask_, tagtxt)
    im = Image.open(W + f'shots_pptx/s{n}.png'); sc = im.size[0] / 1280.0
    crop = im.crop((0, int(98 * sc), im.size[0], int(662 * sc))); fn = W + f'shots_pptx/body_s{n}.png'; crop.save(fn)
    pic = ns.shapes.add_picture(fn, E(0), E(98), E(1280), E(564)); pic.name = f'first-token page body (HTML v80 slide {n})'
    so_line(ns, nb, so_txt, [(c, H.unescape(x)) for c, x in tags], 668, 40, SOK)
    ns.notes_slide.notes_text_frame.text = PFX + f'Native page built from HTML deck v80 slide {n} (body = picture of the HTML page: schematics, charts, three grey lines, category text).'
    NEWSL.append(ns)
# ---------------- order
lst = prs.slides._sldIdLst; ids = list(lst)
old_el = {k: ids[k - 1] for k in range(1, NS + 1)}; new_el = ids[NS:]
SEQ = [('old', k) for k in range(1, 174)] + [('new', i) for i in range(9)] + [('old', k) for k in range(174, NS + 1)] + [('new', 9)]
for e in list(lst): lst.remove(e)
for t, k in SEQ: lst.append(old_el[k] if t == 'old' else new_el[k])
for k, segs in LOG['notes'].items():
    tf = SL[k - 1].notes_slide.notes_text_frame
    for z in dict.fromkeys(segs): tf.add_paragraph().add_run().text = PFX + z
order = [k if t == 'old' else 0 for t, k in SEQ]
newpos = [i for i, o in enumerate(order, 1) if o == 0]
print('slides', len(order), 'new at', newpos, 'renum shapes', len(LOG['renum']), 'stale user refs', len(LOG['stale_user_refs']), LOG['stale_user_refs'][:5])
if DRY: sys.exit(0)
prs.save(OUT)
added = sorted({(k, sh.shape_id) for k, sh in LOG['added']})
json.dump({'edited': sorted({tuple(x) for x in LOG['edited']}), 'added': added, 'deleted': [],
           'notes': sorted(LOG['notes']), 'notes_prefix': PFX, 'new_slides': newpos, 'deleted_slides': [], 'user_authorised': [], 'order': order},
          open(OUT + '.allow.json', 'w'), indent=0)
json.dump({'v23d_to_v23e': {str(k): old2new(k) for k in range(1, NS + 1)}, 'new': newpos,
           'v80_to_v23e_first': {str(h): (h + 8 if h >= 126 else None) for h in range(126, 211)},
           'note': 'v23e = HTML v80 order; first-token pages S174-S182 (HTML 166-174), backup S218 (HTML 210); HTML N -> pptx N + 8 for N >= 126'}, open(W + 'pptx_map_v23d_v23e.json', 'w'), indent=0)
json.dump({k: v for k, v in LOG.items() if k != 'added'} | {'added': added}, open(W + 'build23e_log.json', 'w'), indent=0, ensure_ascii=False, default=str)
print('saved', OUT)
