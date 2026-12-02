"""2026-12-02 main pptx v23c -> v23d (same order as HTML v79; user-approved results + wording 39_v79/approved_wording_20261202.md).
- six new pages S168-S173 (= HTML v79 160-165): native title, Now asking, So line + evidence tags; body = picture of the HTML page body
  (schematics, charts, three grey lines, category text) rendered from 39_v79/deck_v79_pptxvariant.html (slide numbers in pptx numbering);
- add-only notes on S139, S140 (matrix rows from canonical_matrix.md), S164-S167, S170, S180, S183, S188, S193 (glossary), S202;
- "slide N" in our own text boxes renumbered v23c -> v23d (>= S168 -> +6);
- user shapes (upload "stage1-13 超长卷.pptx", same slide id) and Chinese boxes are never edited.
usage: build23d.py [DRY]"""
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
W = '/home/zhang.zhiqi2/jlens_work/39_v79/'
IN_, OUT = D + 'jlens_1113_pre_v23c.pptx', D + 'jlens_1113_pre_v23d.pptx'
AN = 'http://schemas.openxmlformats.org/drawingml/2006/main'; CJK = re.compile('[一-鿿]')
PFX = '[2026-12-02 v23d] '
prs = Presentation(IN_); SL = list(prs.slides); SW, SH = prs.slide_width, prs.slide_height; NS = len(SL); assert NS == 202
K = SW / 1280.0; PT = 0.5625
def E(v): return Emu(int(round(v * K)))
UPLOAD = Presentation(D + 'stage1-13 超长卷.pptx'); UPS = {su.slide_id: {x.shape_id for x in su.shapes} for su in UPLOAD.slides}
def user_ids(s): return UPS.get(s.slide_id, set())
LOG = {'edited': [], 'added': [], 'notes': {}, 'renum': [], 'stale_user_refs': []}
def old2new(n): return n + 6 if n >= 168 else n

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
    LOG['notes'].setdefault(k, []).append('Update note added (HTML v79): the two story gaps are now tested (slides S168-S173).')

B = {'b': True}
G1 = 'gap ① tested — the late MLPs use the title’s meaning as the key and add author-level information (slides 168–171); '
G2 = 'gap ② tested — the answer letter is readable at L50–L52 in the multiple-choice prompt (slides 172–173)'
for k in (164, 165, 166, 167):
    note(k, 630, 4, 450, 54, [('Update (2026-12): ', B), (G1 + G2 + (' — so “not tested yet” on the So line no longer holds.' if k == 167 else ''), {})])
note(170, 760, 100, 390, 30, [('Update (2026-12): ', B), ('gap ① tested — meaning as the key, author-level addition, the state carries ~28% (slides 168–171); “gap ① is still open” no longer holds.', {})])
note(139, 670, 560, 550, 34, [('Update: ', B), ('what the late MLPs add — meaning as the key, author-level information (slides 168–171).', {})], 12)
note(180, 70, 602, 1140, 18, [('Added since: ', B), ('⑦ what the late MLPs add — meaning as the key (made-up title ≈ 74%), author-level information, state ≈ 28% (locked) slides 168–171 · '
                                                   'recognition inside the multiple-choice prompt: letter readable at L50–L52 (locked) slides 172–173', {})], 11.5)
note(183, 640, 86, 570, 52, [('Update (2026-12): ', B), ('two story gaps are no longer open: ', {}), ('where “who wrote this paper” enters', {'strike': True}),
                             (' → the late MLPs use the title’s meaning as the key and add author-level information (slides 168–171); ', {}),
                             ('recognition never measured inside the multiple-choice prompt', {'strike': True}), (' → letter readable at L50–L52 (slides 172–173). Still open: which MLP units write the name.', {})])
note(188, 330, 22, 740, 40, [('Update (2026-12): ', B), ('limits of the two gap tests (slides 168–173): both maps from the state fit poorly; the state is not empty (~28%); '
                             'the same-author donor may be recalled with its own author list; “recognised” is defined by the same multiple-choice output; the multiple-choice prompt was rebuilt (0.82 of rows match).', {})])
note(193, 70, 560, 1140, 40, [('Added 2026-12 (gap tests): ', B), ('late-MLP swap · maps from the state (slides 168–169) → E2-ext, addenda 35, 36 · made-up-title · same-author · path tests '
                              '(slides 169–171) → addendum 37 T2 · T1 · T3 · inside the multiple-choice prompt (slides 172–173) → E1, addendum 38, deviation note D38-1', {})], 13)
note(202, 790, 600, 412, 36, [('Does not show — ', {}), ('whether the late MLPs hold this paper’s author (gap ①, no direct test)', {'strike': True}),
                              (' → tested since (slides 168–171): meaning as the key, author-level addition, state ≈ 28%', B)], 11.5)
# S140: matrix rows (canonical_matrix.md, 2026-12-02) in the free space under the H3 box
mrows = [('✓', 'meaning is the key', 'made-up title 74% of true', 'locked', 's. 169'),
         ('✓', 'author-level addition', 'same author 0.711 vs topic 0.345', 'locked', 's. 170'),
         ('(✓)', 'state alone, MLPs frozen', '≈ 0.28, mostly direct path', 'locked', 's. 171'),
         ('~', 'cross-paper map (lookup?)', '0.041 / 0.025; fits poorly', 'locked', 's. 169'),
         ('✓', 'multiple-choice letter readable', 'L50–L52; names at L57–L61', 'locked', 's. 172')]
def rowruns(sym, a, b, c, d):
    return [(f'{sym}  ', {'b': True, 'color': '2E5E8C' if sym == '✓' else ('8A5A12' if sym == '(✓)' else '5A6170')}), (f'{a} · ', {}), (b, {'b': True}), (f' · {c} · {d}', {'color': '6A7385'})]
n0 = len(LOG['added'])
tb(SL[139], 76, 574, 1128, 14, [[('Writing step, continued · what the late MLPs add (gap ①) and the multiple-choice prompt (gap ②) — rows added 2026-12-02', {'b': True, 'size': 12.5})]], size=12, font='Noto Sans SC', fill='FFFFFF', line='D9772B')
tb(SL[139], 76, 592, 560, 48, [rowruns(*r) for r in mrows[:3]], size=12, font='Noto Sans SC')
tb(SL[139], 646, 592, 560, 48, [rowruns(*r) for r in mrows[3:]], size=12, font='Noto Sans SC')
for it in LOG['added'][n0:]: it[0] = 140
LOG['notes'].setdefault(140, []).append('Matrix rows added (canonical_matrix.md 2026-12-02): gap ① and gap ② tests.')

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
            LOG['notes'].setdefault(k, []).append('Slide references updated to v23d numbering (HTML v79 order).')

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
def so_line(ns, nb, txt, tags, top, h=40):
    b1 = clone(ns, shp(21)); b2 = clone(ns, shp(22)); st_ = clone(ns, shp(23))
    for b in (b1, b2): b.top, b.height = E(top), E(h)
    b1.left, b1.width = E(70), E(1140); b2.left = E(70)
    runs = [('So (this slide): ', {'size': 14 * PT, 'bold': True, 'color': 'B54708'}), (txt + ' ', {'size': 14 * PT, 'bold': False, 'color': '22304A'})]
    for tg_, lab in tags:
        fg, hl = TAGC[tg_]; runs.append((' ' + lab + ' ', {'size': 11 * PT, 'bold': True, 'color': fg, 'font': 'Noto Sans SC', 'hl': hl}))
    set_runs(st_, runs)
    st_.left, st_.top, st_.width, st_.height = E(82), E(top + 3), E(1120), E(h - 6); st_.text_frame.word_wrap = True
    el_ = nb._element; el_.getparent().remove(el_); ns.shapes._spTree.append(el_)
import html as H
src = open(W + 'deck_v79_pptxvariant.html', encoding='utf-8').read()
secs = re.findall(r'<section class="slide[^"]*"[^>]*>.*?</section>', src, flags=re.S)
def vis(x): return H.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', x))).strip()
NEWSL = []
for n in range(160, 166):
    s = secs[n - 1]
    title = H.unescape(re.search(r'aria-label="([^"]*)"', s).group(1))
    tagtxt = vis(re.search(r'<span class="tag">(.*?)</span>', s).group(1))
    ask_ = vis(re.search(r'<p class="askl"[^>]*>(.*?)</p>', s, flags=re.S).group(1)).replace('Now asking: ', '', 1)
    so_ = re.search(r'<div class="soln"[^>]*>(.*?)</div>', s, flags=re.S).group(1)
    tags = re.findall(r'<span class="tg (\w+)">(.*?)</span>', so_)
    so_txt = vis(re.sub(r'<span class="tg \w+">.*?</span>', '', so_)).replace('So (this slide): ', '', 1)
    ns, nb = base(title, ask_, tagtxt)
    im = Image.open(W + f'shots_pptx/s{n}.png'); sc = im.size[0] / 1280.0
    crop = im.crop((0, int(98 * sc), im.size[0], int(662 * sc))); fn = W + f'shots_pptx/body_s{n}.png'; crop.save(fn)
    pic = ns.shapes.add_picture(fn, E(0), E(98), E(1280), E(564)); pic.name = f'gap page body (HTML v79 slide {n})'
    so_line(ns, nb, so_txt, [(c, H.unescape(x)) for c, x in tags], 668, 40)
    ns.notes_slide.notes_text_frame.text = PFX + f'Native page built from HTML deck v79 slide {n} (body = picture of the HTML page: schematics, charts, three grey lines, category text).'
    NEWSL.append(ns)
# ---------------- order
lst = prs.slides._sldIdLst; ids = list(lst)
old_el = {k: ids[k - 1] for k in range(1, NS + 1)}; new_el = ids[NS:]
SEQ = [('old', k) for k in range(1, 168)] + [('new', i) for i in range(6)] + [('old', k) for k in range(168, NS + 1)]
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
json.dump({'v23c_to_v23d': {str(k): old2new(k) for k in range(1, NS + 1)}, 'new': newpos,
           'v79_to_v23d_first': {str(h): (h + 8 if h >= 126 else None) for h in range(126, 201)},
           'note': 'v23d = HTML v79 order; gap pages S168-S173 (HTML 160-165); HTML N -> pptx N + 8 for N >= 126'}, open(W + 'pptx_map_v23c_v23d.json', 'w'), indent=0)
json.dump({k: v for k, v in LOG.items() if k != 'added'} | {'added': added}, open(W + 'build23d_log.json', 'w'), indent=0, ensure_ascii=False, default=str)
print('saved', OUT)
