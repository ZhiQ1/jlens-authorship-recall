"""2026-11-30 main pptx v23b -> v23c (same order as HTML v78; user-approved HANDOFF 63 + coordinator corrections).
- S141-S148 (HTML 133-140): new "Stages:" text box (our shape; story slides hold no upload shapes); S143-S148 story picture
  scaled to 93.3% (978 x 550.1 px at left 151), exactly as in HTML v78;
- S167/S168 (HTML 159/160): story-band image blob replaced by the rebuilt exp2story_a/b (v78 slide numbers);
- new native slides: N1 at S142, N2 at S168, backup timeline + evidence cards E-S1..E-S7 at S195-S202;
- "slide N" in our own text boxes renumbered v23b -> v23c (S142-S166 -> +1, >= S167 -> +2);
- stale evidence-matrix refs "s. N" (HTML v70 numbering) on S61, S91, S120, S140 corrected to v23c slide numbers;
- user shapes (upload "stage1-13 超长卷.pptx", same slide id) and Chinese boxes are never edited.
usage: build23c.py [DRY]"""
import sys, json, re, copy, uuid
from lxml import etree
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
sys.path.insert(0, '/home/zhang.zhiqi2/jlens_work/38_v78')
import content_v78 as C
DRY = len(sys.argv) > 1
D = '/scratch/zhang.zhiqi2/jlens/351_stage10/reports/gslides_20261112/'
W = '/home/zhang.zhiqi2/jlens_work/38_v78/'
IN_, OUT = D + 'jlens_1113_pre_v23b.pptx', D + 'jlens_1113_pre_v23c.pptx'
AN = 'http://schemas.openxmlformats.org/drawingml/2006/main'; CJK = re.compile('[一-鿿]')
PFX = '[2026-11-30 v23c] '
prs = Presentation(IN_); SL = list(prs.slides); SW, SH = prs.slide_width, prs.slide_height; NS = len(SL); assert NS == 192
K = SW / 1280.0; PT = 0.5625
def E(v): return Emu(int(round(v * K)))
UPLOAD = Presentation(D + 'stage1-13 超长卷.pptx'); UPS = {su.slide_id: {x.shape_id for x in su.shapes} for su in UPLOAD.slides}
def user_ids(s): return UPS.get(s.slide_id, set())
LOG = {'edited': [], 'added': [], 'notes': {}, 'renum': [], 'sfix': [], 'img': [], 'stale_user_refs': []}
def old2new(n): return n + 1 if 142 <= n <= 166 else (n + 2 if 167 <= n <= NS else n)
PM = json.load(open('/home/zhang.zhiqi2/jlens_work/27_v67/pptx_map_v22x_v73.json'))   # numbering unchanged v73..v77 / v22x..v23b
H2P = {int(a): b for a, b in PM['v73_to_v22x_first'].items()}

# ---------------- text helpers (fonts as on the deck's native pages: Patrick Hand body, Caveat title)
def tb(slide, x, y, w, h, paras, size=13, font='Patrick Hand', anchor='t', align='l', wrap=True):
    """paras: list of list of (text, style dict: b, color, size, strike, font, hl)"""
    sh = slide.shapes.add_textbox(E(x), E(y), E(w), E(h))
    tf = sh.text_frame; tf.word_wrap = wrap
    bp = tf._txBody.find('{%s}bodyPr' % AN)
    for a in ('lIns', 'rIns', 'tIns', 'bIns'): bp.set(a, '0')
    bp.set('anchor', {'t': 't', 'm': 'ctr', 'b': 'b'}[anchor])
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER}[align]
        for txt, st in runs:
            r = p.add_run(); r.text = txt; f = r.font
            f.size = Pt(st.get('size', size) * PT); f.bold = st.get('b', False); f.name = st.get('font', font)
            f.color.rgb = RGBColor.from_string(st.get('color', '22304A'))
            rpr = r._r.get_or_add_rPr()
            if st.get('strike'): rpr.set('strike', 'sngStrike')
            if st.get('hl'):
                hl = etree.SubElement(rpr, '{%s}highlight' % AN); c = etree.SubElement(hl, '{%s}srgbClr' % AN); c.set('val', st['hl'])
                rpr.remove(hl); rpr.insert(1 if rpr.find('{%s}solidFill' % AN) is not None else 0, hl)
    return sh
def rect(slide, x, y, w, h, fill, line=None, lw=1.0, rounded=False):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE, E(x), E(y), E(w), E(h))
    if fill: sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor.from_string(fill)
    else: sh.fill.background()
    if line: sh.line.color.rgb = RGBColor.from_string(line); sh.line.width = Pt(lw)
    else: sh.line.fill.background()
    st = sh._element.find('{http://schemas.openxmlformats.org/presentationml/2006/main}style')
    if st is not None: sh._element.remove(st)          # no theme line / shadow
    if rounded: sh.adjustments[0] = min(0.12, 8.0 / max(1.0, min(w, h)))
    return sh
CHIPC = {k: v[1][1:] for k, v in C.CH.items()}
def chip_runs(k, size=12): return [(' ' + C.CH[k][0] + ' ', {'b': True, 'color': CHIPC[k], 'size': size, 'font': 'Noto Sans SC'})]
def html_runs(txt, size, base='22304A'):
    """strip content markup: {c}{s}{o}{m} chips, <b>, <span class="ul">"""
    out = []
    for part in re.split(r'(\{[csom]\}|<b>.*?</b>|<span class="ul">.*?</span>)', txt):
        if not part: continue
        m = re.fullmatch(r'\{([csom])\}', part)
        if m: out += chip_runs(m.group(1), size - 1); continue
        m = re.fullmatch(r'<b>(.*?)</b>', part)
        if m: out.append((m.group(1), {'b': True, 'color': base, 'size': size})); continue
        m = re.fullmatch(r'<span class="ul">(.*?)</span>', part)
        if m: out.append((m.group(1), {'color': 'C84A3E', 'size': size})); continue
        out.append((part, {'color': base, 'size': size}))
    return out

# ---------------- 1) strips + picture scaling on S141-S148
for h in range(133, 141):
    k = H2P[h]; s = SL[k - 1]; ups = user_ids(s); assert not ups, k
    pic = next(sh for sh in s.shapes if sh.shape_type == 13 and sh.name.startswith('story figure '))
    if h >= 135:
        pic.left, pic.top, pic.width, pic.height = E(151), E(100), E(978), E(550.1); LOG['edited'].append([k, pic.shape_id])
    x, y, w, fs, lh = C.STRIP_BOX[h]
    txt = C.STRIPS[h]
    if h == 133: txt = txt.replace('slide 134', 'slide 142')        # pptx numbering: N1 = S142
    bar = rect(s, x, y, 3, 30 if h == 133 else 36, '9B7BD8')
    box = tb(s, x + 8, y + 1, w - 10, 30 if h == 133 else 36, [[('Stages: ', {'b': True, 'size': fs})] + html_runs(txt, fs)], size=fs)
    for sh in (bar, box):
        LOG['added'].append([k, sh.shape_id])
    LOG['notes'].setdefault(k, []).append('"Stages:" strip added (HTML v78): which stages feed this mechanism step, with status tags.')
# ---------------- 2) image swap on S167/S168
import hashlib
for h, f in ((159, 'exp2story_a.png'), (160, 'exp2story_b.png')):
    k = H2P[h]; s = SL[k - 1]
    pic = next(sh for sh in s.shapes if sh.shape_type == 13 and sh.name == 'story figure ' + f[:-4])
    rid = pic._element.blipFill.find('{%s}blip' % AN).get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
    part = s.part.related_part(rid)
    assert hashlib.sha256(part.blob).digest() == hashlib.sha256(open('/home/zhang.zhiqi2/jlens_work/33_v73/story16x9/' + f, 'rb').read()).digest(), f
    users = [x for x in SL for r in x.part.rels.values() if not r.is_external and r.target_part is part]; assert len(users) == 1
    part._blob = open(W + 'fig/' + f, 'rb').read()
    LOG['edited'].append([k, pic.shape_id]); LOG['img'].append([k, f])
    LOG['notes'].setdefault(k, []).append('Story-band figure rebuilt: printed slide numbers updated to HTML v78 (image only).')
# ---------------- 3) stale matrix refs "s. N" -> v23c numbers, and "slide N" renumber in our shapes
SMAP = {51: 53, 49: 51, 37: 38, 52: 55, 53: 56, 16: 17, 77: 81, 71: 74, 73: 76, 80: 84, 78: 82, 79: 83, 101: 105, 81: 85, 82: 86,
        94: 98, 93: 97, 99: 103, 100: 104, 105: 110, 107: 112, 122: 127, 123: 128, 33: 34, 124: 129, 125: 130, 126: 131}
def walk(shapes):
    for sh in shapes:
        yield sh
        if sh.shape_type == 6: yield from walk(sh.shapes)
REF = re.compile(r'(\b[Ss]lides? )(\d+(?:\s*(?:[,–-]|and|to|&)\s*\d+)*)')
def remap(text): return REF.sub(lambda m: m.group(1) + re.sub(r'\d+', lambda x: str(old2new(int(x.group(0)))), m.group(2)), text)
SREF = re.compile(r'\bs\. (\d{1,3})\b')
for k in range(1, NS + 1):
    s = SL[k - 1]; ups = user_ids(s)
    for sh in walk(s.shapes):
        if not sh.has_text_frame: continue
        if sh.shape_id in ups or CJK.search(sh.text_frame.text):
            if REF.search(sh.text_frame.text) or SREF.search(sh.text_frame.text): LOG['stale_user_refs'].append([k, sh.shape_id, sh.text_frame.text[:60]])
            continue
        if [k, sh.shape_id] in LOG['added']: continue
        ch = False
        for p_ in sh.text_frame.paragraphs:
            for r in p_.runs:
                nt = remap(r.text)
                if k in (61, 91, 120, 140):
                    def rep(m):
                        o = int(m.group(1)); nn = H2P[SMAP[o]]
                        LOG['sfix'].append([k, sh.shape_id, 's. %d' % o, 's. %d' % nn, 'HTML v78 %d' % SMAP[o]]); return 's. %d' % nn
                    nt = SREF.sub(rep, nt)
                if nt != r.text: r.text = nt; ch = True
        if ch:
            if [k, sh.shape_id] not in LOG['edited']: LOG['edited'].append([k, sh.shape_id])
            LOG['renum'].append([k, sh.shape_id])
            LOG['notes'].setdefault(k, []).append('Slide references updated to v23c numbering (HTML v78 order; stale matrix references corrected).')

# ---------------- 4) native new slides
exec(open('/home/zhang.zhiqi2/jlens_work/33_v73/pptx_helpers.py').read())       # BGREF (S16), shp, bg_and_number, clone, set_runs, TAGC
def base(title, ask, tagtxt):
    ns = prs.slides.add_slide(BGREF.slide_layout)
    for ph in list(ns.placeholders): ph._element.getparent().remove(ph._element)
    nb = bg_and_number(ns)
    clone(ns, shp(5)); tg = clone(ns, shp(6)); set_runs(tg, [(tagtxt, {})])
    ti = clone(ns, shp(7)); set_runs(ti, [(title, {'size': 24 * PT, 'bold': True})]); ti.left, ti.top, ti.width, ti.height = E(70), E(40), E(1110), E(32)
    ak = clone(ns, shp(8)); set_runs(ak, [('Now asking: ', {'size': 15 * PT, 'bold': True, 'color': '22304A'}), (ask, {'size': 15 * PT, 'bold': False, 'color': '22304A'})])
    ak.left, ak.top, ak.width, ak.height = E(70), E(76), E(1140), E(20)
    return ns, nb
def so_line(ns, nb, txt, tag, top, h=40):
    b1 = clone(ns, shp(21)); b2 = clone(ns, shp(22)); st_ = clone(ns, shp(23))
    for b in (b1, b2): b.top, b.height = E(top), E(h)
    b1.left, b1.width = E(70), E(1140); b2.left = E(70)
    fg, hl = TAGC[tag[0]]
    set_runs(st_, [('So (this slide): ', {'size': 14 * PT, 'bold': True, 'color': 'B54708'}), (txt + ' ', {'size': 14 * PT, 'bold': False, 'color': '22304A'}),
                   (' ' + tag[1] + ' ', {'size': 11 * PT, 'bold': True, 'color': fg, 'font': 'Noto Sans SC', 'hl': hl})])
    st_.left, st_.top, st_.width, st_.height = E(82), E(top + 3), E(1120), E(h - 6); st_.text_frame.word_wrap = True
    el_ = nb._element; el_.getparent().remove(el_); ns.shapes._spTree.append(el_)
NEWSL = {}
# N1
def n1():
    d = C.N1; ns, nb = base(d['title'], d['ask'], 'Summary · story figures')
    X0, Y0, LW, CW, HH, RH = 70, 102, 168, 139, 58, 39
    rect(ns, X0 + LW, Y0, 7 * CW, HH, 'F4F1FA')
    tb(ns, X0 + 4, Y0 + 4, LW - 8, HH - 8, [[('stage ↓ · step →', {'color': '6A7385', 'size': 13})]])
    for i, st in enumerate(C.STEPS):
        tb(ns, X0 + LW + i * CW + 4, Y0 + 3, CW - 8, HH - 6, [[(st, {'b': True, 'color': '3B2D63', 'size': 13})]])
    ln = ns.shapes.add_connector(1, E(X0), E(Y0 + HH), E(X0 + LW + 7 * CW), E(Y0 + HH)); ln.line.color.rgb = RGBColor.from_string('22304A'); ln.line.width = Pt(1.5)
    for r, (lab, sub, cells) in enumerate(C.ROWS):
        y = Y0 + HH + r * RH
        tb(ns, X0 + 4, y + 3, LW - 8, RH - 6, [[(lab, {'b': True, 'size': 14})], [(sub, {'color': '6A7385', 'size': 12})]], anchor='m')
        for col in range(1, 8):
            items = cells.get(col); x = X0 + LW + (col - 1) * CW
            if not items:
                tb(ns, x, y, CW, RH, [[('·', {'color': 'C9CED6', 'size': 14})]], anchor='m', align='c'); continue
            bg, fg = C.STC[items[0][2]]
            rect(ns, x, y + 0.5, CW - 1, RH - 1, bg[1:]); rect(ns, x, y + 0.5, 3, RH - 1, fg[1:])
            fs = 13 if len(items) > 1 else 14
            paras = []
            for sym, txt, st, struck in items:
                c2 = C.STC[st][1][1:]
                runs = ([(sym + ' ', {'b': True, 'color': c2, 'size': fs})] if sym else []) + [(txt, {'color': c2 if st == 'o' else '22304A', 'size': fs, 'strike': bool(struck)})]
                paras.append(runs)
            tb(ns, x + 6, y + 2, CW - 10, RH - 4, paras, anchor='m')
    for r1, col, r2, st in C.ARROWS:
        x = X0 + LW + (col - 1) * CW + CW - 9; y1 = Y0 + HH + r1 * RH + RH - 4; y2 = Y0 + HH + r2 * RH + 3
        cn = ns.shapes.add_connector(1, E(x), E(y1), E(x), E(y2)); cn.line.width = Pt(1.5)
        cn.line.color.rgb = RGBColor.from_string('C84A3E' if st == 'o' else '6A7385')
        if st != 'o': cn.line.dash_style = 4
        tail = etree.SubElement(cn.line._get_or_add_ln(), '{%s}tailEnd' % AN); tail.set('type', 'triangle')
    ly = Y0 + HH + len(C.ROWS) * RH + 4
    leg2 = [('Colour: ', {'b': True, 'size': 13})]
    for k_, n_ in [('f', 'full cohort / later test'), ('c', 'confirmed'), ('s', 'superseded'), ('o', 'overturned (struck; arrow → what replaced it)'), ('m', 'method lesson')]:
        leg2 += [(' ' + n_ + ' ', {'size': 12.5, 'color': C.STC[k_][1][1:], 'b': True}), ('  ', {'size': 12.5})]
    tb(ns, 70, ly, 1140, 34, [[('Symbol: ', {'b': True, 'size': 13}), ('✓ advances · ✗ overturned an earlier claim · ⊘ ruled out an alternative · ~ could not decide · ○ method only', {'size': 13})], leg2])
    so_line(ns, nb, d['so'], (d['tag'][0], d['tag'][1].replace('slides 135–162, 176, 177', 'slides 143–170, 184, 185')), ly + 38)
    return ns
def table(ns, x, y, w, colw, header, rows, fs=13, rowh=None):
    nr, nc = len(rows) + 1, len(header)
    gt = ns.shapes.add_table(nr, nc, E(x), E(y), E(w), E(24 * nr)).table
    for j, cw in enumerate(colw): gt.columns[j].width = E(cw)
    tblPr = gt._tbl.tblPr; tblPr.set('firstRow', '0'); tblPr.set('bandRow', '0')
    st = tblPr.find('{%s}tableStyleId' % AN)
    if st is not None: tblPr.remove(st)
    def fillcell(c, runs, bold=False, color='22304A', bg=None):
        c.fill.background() if not bg else (c.fill.solid(), setattr(c.fill.fore_color, 'rgb', RGBColor.from_string(bg)))
        c.margin_left = c.margin_right = E(3); c.margin_top = c.margin_bottom = E(2)
        tf = c.text_frame; tf.word_wrap = True; p = tf.paragraphs[0]
        for t, s_ in runs:
            r = p.add_run(); r.text = t; f = r.font; f.size = Pt(s_.get('size', fs) * PT); f.bold = s_.get('b', bold); f.name = s_.get('font', 'Patrick Hand')
            f.color.rgb = RGBColor.from_string(s_.get('color', color))
    for j, hd in enumerate(header): fillcell(gt.cell(0, j), [(hd, {'color': '6A7385'})])
    for i, row in enumerate(rows, 1):
        for j, cell in enumerate(row): fillcell(gt.cell(i, j), cell if isinstance(cell, list) else [(cell, {})])
    if rowh:
        for i in range(nr): gt.rows[i].height = E(rowh[i])
    return gt
def n2():
    d = C.N2; ns, nb = base(d['title'], d['ask'], 'Summary · story figures')
    rows = []
    for st, what, a, b, k_, les in C.N2ROWS:
        rows.append([[(st + ' ', {'b': True}), (what, {'color': '6A7385', 'size': 12})], a, b, chip_runs(k_), [(les, {'b': True, 'color': 'D9772B'})]])
    table(ns, 70, 100, 830, [100, 300, 290, 90, 50], ['step', 'small-sample finding (stage)', 'full cohort / intervention (stage)', 'status', 'lesson'], rows,
          rowh=[22] + [46] * len(rows))
    rect(ns, 915, 100, 295, 300, 'FFFFFF', 'D5D9E0', 1.0, rounded=True)
    paras = [[('What the small samples taught us (slide 184)', {'b': True, 'color': '3B2D63', 'size': 13})]]
    for q, hh, txt in C.N2LESSONS: paras.append([(q + ' ', {'b': True, 'color': 'D9772B'}), (hh + ': ', {'b': True})] + html_runs(txt, 13))
    tb(ns, 925, 106, 278, 290, paras)
    pic = ns.shapes.add_picture(W + 'lo/n2_charts.png', E(60), E(484), E(1210), E(1210 * 302 / 2420))
    pic.name = 'small-sample charts (as slide 184)'
    so_line(ns, nb, d['so'].replace('slides 176, 177', 'slides 184, 185'), (d['tag'][0], d['tag'][1].replace('176, 177', '184, 185')), 676)
    return ns
def tl():
    d = C.TL; ns, nb = base(d['title'], d['ask'], 'Backup · how we got here')
    def cards(items, y, h, lab, col):
        n = len(items); gap = 10; w = (1140 - gap * (n - 1)) / n
        tb(ns, 70, y - 24, 1140, 20, [[(lab, {'b': True, 'color': col, 'size': 13})]])
        for i, (st, sub, txt, chp) in enumerate(items):
            x = 70 + i * (w + gap)
            rect(ns, x, y, w, h, 'FFFFFF', 'D5D9E0', 1.0, rounded=True); rect(ns, x + 4, y, w - 8, 4, col)
            chips = C.TL_TOPCHIP.get(st, [chp] if chp else [])
            paras = [[(st, {'b': True, 'size': 15})], [(sub, {'color': '6A7385', 'size': 12})], [(txt.replace('slide 5', 'slide 5'), {'size': 13})]]
            tb(ns, x + 7, y + 8, w - 12, h - 50, paras)
            if chips: tb(ns, x + 6, y + h - 22 * len(chips) - 4, w - 10, 22 * len(chips), [chip_runs(c) for c in chips])
            if i < n - 1: tb(ns, x + w - 2, y + h / 2 - 10, 12, 20, [[('›', {'b': True, 'size': 22, 'color': col})]])
    cards(C.TL_TOP, 134, 190, 'Stages 1–9 · small samples (20–200 papers), 2026-10', '1B2230')
    tb(ns, 70, 330, 1140, 20, [[('↓ the small samples could not separate “small effect” from “no effect” in a given layer → new design ↓', {'color': 'B54708', 'size': 14})]], align='c')
    cards(C.TL_BOT, 384, 190, 'Stages 10–13 and the later locked tests · full cohort (9,108 papers), interventions, rules fixed first', '3C78B4')
    so_line(ns, nb, d['so'], (d['tag'][0], 'chronology; details on slides 5, 184, 185'), 612)
    return ns
TAGCOL = {'settled': ('2E7D46', 'FFFFFF'), 'solid': ('FFFFFF', '3C78B4'), 'expl': ('B54708', 'FFFFFF'), 'desc': ('6A7385', 'FFFFFF'),
          'lsup': ('3C78B4', 'FFFFFF'), 'lnot': ('C84A3E', 'FFFFFF')}
def h2p_refs(s):
    """card slide refs are HTML v78 numbers -> pptx v23c numbers (HTML N -> N + 8 for N >= 126; below 126 via the map)"""
    def one(n):
        n = int(n)
        if n >= 126: return str(n + 8)
        return str(H2P[n])
    return re.sub(r'\d+', lambda m: one(m.group(0)), s)
def card(c):
    ns, nb = base(c['title'], c['ask'], 'Backup · evidence card')
    runs = [('Strength: ', {'size': 13})]
    for k_, v in c['tags']:
        bgc, fgc = TAGCOL[k_]; runs += [(' ' + v + ' ', {'size': 11, 'b': True, 'font': 'Noto Sans SC', 'color': fgc if bgc != 'FFFFFF' else fgc, 'hl': bgc if bgc != 'FFFFFF' else None}), ('  ', {'size': 11})]
    tb(ns, 70, 104, 760, 20, [runs])
    for i in range(1, 8):
        on = i == c['step']; r_ = rect(ns, 850 + (i - 1) * 46, 103, 40, 20, '3C78B4' if on else 'FFFFFF', '3C78B4' if on else 'C9CED6', 0.75, rounded=True)
        tb(ns, 850 + (i - 1) * 46, 103, 40, 20, [[('S%d' % i, {'b': on, 'color': 'FFFFFF' if on else 'A9AEB6', 'size': 12})]], anchor='m', align='c')
    rows = [[a, [(b, {'b': True})], ci, n, h2p_refs(sl)] for a, b, ci, n, sl in c['rows']]
    table(ns, 70, 134, 690, [250, 170, 110, 100, 60], ['main evidence (test)', 'result', '95% CI', 'n', 'slide'], rows, rowh=[22] + [42] * len(rows))
    rect(ns, 780, 134, 430, 520, 'FFFFFF', 'D5D9E0', 1.0, rounded=True)
    paras = [[('Earlier stages', {'b': True, 'color': '3B2D63'})]]
    paras += [chip_runs(k_) + [(' ' + h2p_refs_text(x), {})] for k_, x in c['earlier']]
    paras.append([('Ruled out', {'b': True, 'color': '3B2D63'})])
    paras += [[('⊘ ' + h2p_refs_text(x), {})] for x in c['ruled']]
    paras.append([('Does not show', {'b': True, 'color': '3B2D63'})])
    paras += [[(x, {'color': 'C84A3E'})] for x in c['notshow']]
    tb(ns, 790, 140, 412, 508, paras, size=13)
    MB = ['S1 · recognised, not said', 'S2 · L0–L4 input words', 'S3 · L4–L24 read-in', 'S4 · L24–L40 meaning', 'S5 · L40–L52 delivery', 'S6 · L48–L56 held', 'S7 · L56–L63 writing']
    tb(ns, 70, 478, 700, 18, [[('Where this step sits in the mechanism', {'b': True, 'size': 13})]])
    for i, m in enumerate(MB, 1):
        on = i == c['step']; x = 70 + (i - 1) * 100
        rect(ns, x, 498, 88, 44, '3C78B4' if on else 'FFFFFF', '3C78B4' if on else 'C9CED6', 1.0, rounded=True)
        tb(ns, x + 3, 500, 82, 40, [[(m, {'b': on, 'color': 'FFFFFF' if on else '8A8F98', 'size': 12.5})]], anchor='m', align='c')
        if i < 7: tb(ns, x + 88, 510, 12, 20, [[('→', {'color': 'A9AEB6', 'size': 12})]], align='c')
    tb(ns, 70, 560, 700, 18, [[('Stages that feed this step (colour = status, as on slide 142)', {'b': True, 'size': 13})]])
    x, y = 70, 582
    for lab, sub, cells in C.ROWS:
        it = cells.get(c['step']); w = 9 + len(lab) * 6.6
        if x + w > 770: x, y = 70, y + 26
        if it:
            bg, fg = C.STC[it[0][2]]; rect(ns, x, y, w, 21, bg[1:], fg[1:], 0.75); col = '22304A'
        else: rect(ns, x, y, w, 21, 'FFFFFF', 'E2E5EA', 0.75); col = 'C2C6CD'
        tb(ns, x, y, w, 21, [[(lab, {'color': col, 'size': 12.5})]], anchor='m', align='c'); x += w + 5
    so_line(ns, nb, c['so'], ('desc', 'evidence card: numbers as on the cited slides'), 668, 36)
    return ns
def h2p_refs_text(x): return re.sub(r'(slides? )([\d, ]+\d)', lambda m: m.group(1) + h2p_refs(m.group(2)), x)
NEWSL['N1'] = n1(); NEWSL['N2'] = n2(); NEWSL['TL'] = tl()
for i, c in enumerate(C.CARDS, 1): NEWSL['E%d' % i] = card(c)
for key, ns in NEWSL.items():
    ns.notes_slide.notes_text_frame.text = PFX + 'Native page built from HTML deck v78 (%s).' % key
# ---------------- 5) order
lst = prs.slides._sldIdLst; ids = list(lst)
old_el = {k: ids[k - 1] for k in range(1, NS + 1)}; new_el = dict(zip(NEWSL.keys(), ids[NS:]))
SEQ = ([('old', k) for k in range(1, 142)] + [('new', 'N1')] + [('old', k) for k in range(142, 167)] + [('new', 'N2')] +
       [('old', k) for k in range(167, NS + 1)] + [('new', x) for x in ['TL'] + ['E%d' % i for i in range(1, 8)]])
for e in list(lst): lst.remove(e)
for t, k in SEQ: lst.append(old_el[k] if t == 'old' else new_el[k])
for k, segs in LOG['notes'].items():
    tf = SL[k - 1].notes_slide.notes_text_frame
    for z in dict.fromkeys(segs): tf.add_paragraph().add_run().text = PFX + z
order = [k if t == 'old' else 0 for t, k in SEQ]
newpos = [i for i, o in enumerate(order, 1) if o == 0]
print('slides', len(order), 'new at', newpos, 'img', LOG['img'], 'renum shapes', len(LOG['renum']), 'sfix', len(LOG['sfix']), 'stale user refs', len(LOG['stale_user_refs']))
if DRY: sys.exit(0)
prs.save(OUT)
json.dump({'edited': sorted({tuple(x) for x in LOG['edited']}), 'added': sorted({tuple(x) for x in LOG['added']}), 'deleted': [],
           'notes': sorted(LOG['notes']), 'notes_prefix': PFX, 'new_slides': newpos, 'deleted_slides': [], 'user_authorised': [], 'order': order},
          open(OUT + '.allow.json', 'w'), indent=0)
json.dump({'v23b_to_v23c': {str(k): old2new(k) for k in range(1, NS + 1)}, 'new': dict(zip(NEWSL.keys(), newpos)),
           'v78_to_v23c_first': {str(h): (H2P[h] if h < 126 else h + 8) for h in range(1, 195)},
           'note': 'v23c = HTML v78 order; N1 S142, N2 S168, backup timeline S195, cards S196-S202; HTML N -> pptx N + 8 for N >= 126'},
          open(W + 'pptx_map_v23b_v23c.json', 'w'), indent=0)
json.dump(LOG, open(W + 'build23c_log.json', 'w'), indent=0, ensure_ascii=False)
print('saved', OUT)
