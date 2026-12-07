"""2026-12-06 build23f.py (copy of 40_v80/build23e.py): main pptx v23e -> v23f (same order as HTML v81). New native pages S183-S188 (= HTML v81 175-180, first-token follow-ups), backups S225, S226 (= HTML 217, 218); add-only notes mirror the HTML v81 notes; refs v23e -> v23f (>= 183 -> +6).
-- original docstring of build23e: 2026-12-03 main pptx v23d -> v23e (same order as HTML v80; user-approved results + wording 40_summary/summary_20261203.md).
- nine new pages S174-S182 (= HTML v80 166-174, first-token gate) + backup S218 (= HTML v80 210, still to explain): native title, Now asking,
  So line + evidence tags; body = picture of the HTML page body (schematics, charts, three grey lines, category text) rendered from
  40_v80/deck_v81_pptxvariant.html (slide numbers in pptx numbering);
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
W = '/home/zhang.zhiqi2/jlens_work/41_v81/'
IN_, OUT = D + 'jlens_1113_pre_v23e.pptx', D + 'jlens_1113_pre_v23f.pptx'
AN = 'http://schemas.openxmlformats.org/drawingml/2006/main'; CJK = re.compile('[一-鿿]')
PFX = '[2026-12-06 v23f] '
prs = Presentation(IN_); SL = list(prs.slides); SW, SH = prs.slide_width, prs.slide_height; NS = len(SL); assert NS == 218
K = SW / 1280.0; PT = 0.5625
def E(v): return Emu(int(round(v * K)))
UPLOAD = Presentation(D + 'stage1-13 超长卷.pptx'); UPS = {su.slide_id: {x.shape_id for x in su.shapes} for su in UPLOAD.slides}
def user_ids(s): return UPS.get(s.slide_id, set())
LOG = {'edited': [], 'added': [], 'notes': {}, 'renum': [], 'stale_user_refs': []}
def old2new(n): return n + 6 if n >= 183 else n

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
    LOG['notes'].setdefault(k, []).append('Update note added (HTML v81): first-token follow-ups (slides S183-S188; backups S225, S226).')

B = {'b': True}
U = ('Update (2026-12-06): ', B)
EXr = ('exploratory', {'b': True, 'color': 'B54708'})
def chip(ns, s):
    for c, l, t, x in re.findall(r'<span class="tg (\w+)" style="position:absolute;left:(\d+)px;top:(\d+)px[^"]*">(.*?)</span>', s):
        if int(t) >= 98: continue
        x = vis(x); fg, hl = TAGC[c]; n0 = len(LOG['added'])
        tb(ns, int(l) + 6, int(t) + 3, 7.2 * len(x), 14, [[(x, {'b': True, 'color': fg, 'size': 11})]], size=11, font='Noto Sans SC', fill=hl)
        del LOG['added'][n0:]
        for sh in ns.shapes:
            if sh.has_text_frame and sh.text_frame.text.startswith('Now asking'): sh.width = E(int(l) - 80)
# mirrors HTML v81 notes (v80 page -> v23e slide: 38->46, 131->139, 132->140, 166->174, 174->182, 181->189, 187->195, 190->198, 195->203, 200->208, 210->218); refs in v23f numbering
note(46, 880, 62, 360, 40, [U, ('the writing step gained five follow-ups, all ', {}), EXr, (': silence = the ', {}), ('first answer slot', B), (' (slide 183); a ', {}), ('key, not the written surname', B),
                            (' (184); search 1.8% → 7.3% (185); replicates on Qwen3-14B (186); H1–H3 verdicts unchanged', {})], 9)
note(139, 70, 445, 560, 64, [U, ('follow-ups (', {}), EXr, (') — the gate is mainly the ', {}), ('first answer slot', B), (' (a surname placed first gets +0.3 to +0.5 vs +1.5); the late MLPs read a ', {}),
                             ('key, not a written surname', B), ('; searching the first token ', {}), ('1.8% → 7.3%', B), ('; replicates on Qwen3-14B (slides 183–188)', {})], 11)
note(140, 585, 54, 430, 26, [U, ('seven follow-up rows of the first-token gate group (all exploratory) are on slide 188', {})], 10)
note(174, 75, 556, 600, 48, [U, ('follow-ups (', {}), EXr, ('): gate type, relay key, first-token search, second model, given-first — slides 183–188. Backup “still to explain” is now slide 224 (update: slide 225)', {})], 11)
note(182, 70, 584, 1140, 40, [U, ('follow-ups (', {}), EXr, (', slides 183–188): the gate is mainly the ', {}), ('first answer slot', B), ('; band A hands on a ', {}), ('key, not the written surname', B),
                              ('; searching the first token recovers ', {}), ('1.8% → 7.3%', B), ('; both locked results ', {}), ('replicate on Qwen3-14B', B), ('; given-first pushes are author memory. Backup “still to explain” is now slide 224 (update: slide 225)', {})], 11.5)
note(189, 805, 88, 400, 50, [U, ('exploratory follow-ups sharpen “stalls at writing”: the stall is at the ', {}), ('first answer slot', B), (' itself, the late MLPs read a ', {}), ('key, not a written surname', B),
                             (', and the writing-step results replicate on Qwen3-14B (slides 183–188); the one-sentence answer is unchanged', {})], 9.5)
note(195, 520, 96, 700, 42, [('Added since (2026-12-06): ', B), ('⑧ gate = first answer slot (exploratory) slide 183 · relay key, not the written surname (exploratory) slide 184 · '
                             'first-token search 1.8% → 7.3% (exploratory) slide 185 · replication on Qwen3-14B (exploratory) slide 186 · given-first push = author memory (exploratory) slide 187', {})], 10)
note(198, 80, 400, 196, 66, [U, ('Qwen3-14B (same family) replicates the two locked writing-step results, smaller (exploratory, slide 186); a model of another family is still to do', {})], 9.5)
note(198, 535, 526, 195, 34, [U, ('first-token search done: 1.8% → 7.3% (exploratory, slide 185)', {})], 9.5)
note(203, 70, 604, 590, 50, [U, ('limits of the follow-ups (slides 183–188): formats differ in more than order; oracle pick for “best 5”; Qwen3-14B same family; key = only “not the surname direction”', {})], 10)
note(208, 70, 494, 1140, 50, [U, ('follow-up tests (slides 183–188, 225–226): ', B), ('gate-type test (183) · band-key and key-vs-surname tests (184) · first-token search (185) · second-model replication on Qwen3-14B (186) · '
                             'given-first test (187) · after-surname check (226) → exploratory, rules written before the data. Plain terms: band A = MLPs L52–56, band B = MLPs L57–61; '
                             'first answer slot = the position that predicts the first name token; key = the part of band A’s write that band B reads', {})], 10.5)
note(218, 70, 610, 1140, 26, [U, ('④ and ⑤ narrowed, ② narrowed, ⑦ (a dip after “Surname,”) added and solved — slide 225; after-surname check: slide 226', {})], 11.5)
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
            LOG['notes'].setdefault(k, []).append('Slide references updated to v23f numbering (HTML v81 order).')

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
src = open(W + 'deck_v81_pptxvariant.html', encoding='utf-8').read()
secs = re.findall(r'<section class="slide[^"]*"[^>]*>.*?</section>', src, flags=re.S)
def vis(x): return H.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', x))).strip()
NEWSL = []
for n in list(range(175, 181)) + [217, 218]:
    s = secs[n - 1]
    title = H.unescape(re.search(r'aria-label="([^"]*)"', s).group(1))
    tagtxt = vis(re.search(r'<span class="tag">(.*?)</span>', s).group(1))
    ask_ = vis(re.search(r'<p class="askl"[^>]*>(.*?)</p>', s, flags=re.S).group(1)).replace('Now asking: ', '', 1)
    so_ = re.search(r'<div class="soln"[^>]*>(.*?)</div>', s, flags=re.S).group(1)
    tags = re.findall(r'<span class="tg (\w+)">(.*?)</span>', so_)
    so_txt = vis(re.sub(r'<span class="tg \w+">.*?</span>', '', so_)); SOK = 'So (section): ' if so_txt.startswith('So (section): ') else 'So (this slide): '
    so_txt = so_txt.replace(SOK, '', 1)
    ns, nb = base(title, ask_, tagtxt)
    chip(ns, s)
    im = Image.open(W + f'shots_pptx/s{n}.png'); sc = im.size[0] / 1280.0
    crop = im.crop((0, int(98 * sc), im.size[0], int(662 * sc))); fn = W + f'shots_pptx/body_s{n}.png'; crop.save(fn)
    pic = ns.shapes.add_picture(fn, E(0), E(98), E(1280), E(564)); pic.name = f'first-token follow-up page body (HTML v81 slide {n})'
    so_line(ns, nb, so_txt, [(c, H.unescape(x)) for c, x in tags], 668, 40, SOK)
    ns.notes_slide.notes_text_frame.text = PFX + f'Native page built from HTML deck v81 slide {n} (body = picture of the HTML page: schematics, charts, three grey lines, category text).'
    NEWSL.append(ns)
# ---------------- order
lst = prs.slides._sldIdLst; ids = list(lst)
old_el = {k: ids[k - 1] for k in range(1, NS + 1)}; new_el = ids[NS:]
SEQ = [('old', k) for k in range(1, 183)] + [('new', i) for i in range(6)] + [('old', k) for k in range(183, NS + 1)] + [('new', 6), ('new', 7)]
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
json.dump({'v23e_to_v23f': {str(k): old2new(k) for k in range(1, NS + 1)}, 'new': newpos,
           'v81_to_v23f_first': {str(h): h + 8 for h in range(126, 219)},
           'note': 'v23f = HTML v81 order; follow-up pages S183-S188 (HTML 175-180), backups S225, S226 (HTML 217, 218); HTML N -> pptx N + 8 for N >= 126'}, open(W + 'pptx_map_v23e_v23f.json', 'w'), indent=0)
json.dump({k: v for k, v in LOG.items() if k != 'added'} | {'added': added}, open(W + 'build23f_log.json', 'w'), indent=0, ensure_ascii=False, default=str)
print('saved', OUT)
