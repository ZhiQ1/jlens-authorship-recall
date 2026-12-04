"""2026-12-03: main script v74 (HTML v79 / pptx v23d) -> v75 (HTML v80 / pptx v23e).
- headings 'P{n} · HTML v80 p{n} · pptx S… (v23e)'; v79 pages >= 166 -> +9; Part headings re-ranged from toc_v80.md;
- every 'slide N' / '第 N 页' (v79 -> v80) and 'pptx S N' (v23d -> v23e, >= 174 -> +9) renumbered outside 【】;
- ten new pages P166-P174, P210 (first-token gate) with spoken EN/ZH lines and 备查; update pairs / 备查 notes on pages with add-only notes;
  P165 transition now points to P166 (old transition kept in 备查); 【】 notes verbatim and on the same slide's page (asserted)."""
import re, json
H = '/home/zhang.zhiqi2/jlens_work/'; W = H + '40_v80/'
SRC = H + 'script_stage1_13_v74.md'; OUT = H + 'script_stage1_13_v75.md'
V = {int(a): b for a, b in json.load(open(W + 'renumber_map_v79_v80.json'))['v79_to_v80'].items()}
def vp(n): return n + 9 if n >= 174 else n          # pptx v23d -> v23e
def v(n): return V.get(n, n)
t = open(SRC, encoding='utf-8').read()
NOTE = re.compile(r'【.*?】', re.S)
notes_before = NOTE.findall(t)
def outside(text, fn):
    out, last = [], 0
    for m in NOTE.finditer(text):
        out.append(fn(text[last:m.start()])); out.append(m.group(0)); last = m.end()
    out.append(fn(text[last:])); return ''.join(out)
REF_EN = re.compile(r'(\b[Ss]lides? )(\d+(?:\s*(?:[,–-]|and|to|&)\s*\d+)*)')
REF_ZH = re.compile(r'(第 ?)(\d{1,3})((?:[、，,–-] ?\d{1,3})*)( ?页)')
LEADER = re.compile(r'leader 第 ?\d+ ?页|leader p\.? ?\d+')
def renum(s):
    keep = []
    s = LEADER.sub(lambda m: (keep.append(m.group(0)), '\x01%d\x01' % (len(keep) - 1))[1], s)
    s = REF_EN.sub(lambda m: m.group(1) + re.sub(r'\d+', lambda x: str(v(int(x.group(0)))), m.group(2)), s)
    s = REF_ZH.sub(lambda m: m.group(1) + str(v(int(m.group(2)))) + re.sub(r'\d+', lambda x: str(v(int(x.group(0)))), m.group(3)) + m.group(4), s)
    s = re.sub(r'(\bpptx S|主 PPT S|主 pptx S|（pptx S)(\d{1,3})\b', lambda m: m.group(1) + str(vp(int(m.group(2)))), s)
    s = re.sub(r'(主 pptx 当前页码：S)(\d{1,3})', lambda m: m.group(1) + str(vp(int(m.group(2)))), s)
    return re.sub(r'\x01(\d+)\x01', lambda m: keep[int(m.group(1))], s)

first_part = t.index('\n# Part 0'); pre, body = t[:first_part + 1], t[first_part + 1:]
# talk section of 2026-11-30 (inside pre): renumber + version line
a = pre.index('## 今天的汇报内容'); b = pre.index('## 总览')
OLDV = '页码 = HTML v79 / 主 PPT v23d（2026-12-02 起；第 160–165 页为新加的两个缺口页，见各页讲稿 P160–P165）。'
assert OLDV in pre[a:b]
talk = outside(pre[a:b].replace(OLDV, '\x02'), renum).replace('\x02', '页码 = HTML v80 / 主 PPT v23e（2026-12-03 起；第 160–165 页为两个缺口页，第 166–174 页和备用页第 210 页为新加的首个 token 关口页，见各页讲稿 P166–P174、P210）。')
talk = talk.replace('原讲稿（P1–P200）', '原讲稿（P1–P210）')
assert 'HTML v80 / 主 PPT v23e' in talk
pre = pre[:a] + talk + pre[b:]

segs = [s for s in re.split(r'(?m)^(?=#{1,2} )', body) if s.strip()]
pages, extras, last = {}, {}, None
for sg in segs:
    head, _, rest = sg.partition('\n')
    if head.startswith('# '): continue
    m = re.match(r'## P(\d+) · HTML v79 p\d+ · pptx (S[\dS–-]+) \(v23d\) — (.*)$', head)
    if m:
        n = int(m.group(1)); p = v(n); title = outside(m.group(3), renum)
        sp = re.sub(r'\d+', lambda x: str(vp(int(x.group(0)))), m.group(2))
        pages[p] = '## P%d · HTML v80 p%d · pptx %s (v23e) — %s\n' % (p, p, sp, title) + outside(rest, renum); last = p; continue
    m = re.match(r'## pptx S(\d+)（仅主 pptx，HTML deck 无对应页）— (.*)$', head)
    if m:
        extras.setdefault(last, []).append('## pptx S%d（仅主 pptx，HTML deck 无对应页）— %s\n' % (vp(int(m.group(1))), m.group(2)) + outside(rest, renum)); continue
    raise SystemExit('unexpected heading: ' + head)

def ins_after(p, en_sub, pair, bnote=None):
    """insert an EN/ZH pair after the ZH line that follows the EN line containing en_sub (spoken block of page p)."""
    s = pages[p]; i = s.index(en_sub); j = s.index('\n', i) + 1; k = s.index('\n', j) + 1
    s = s[:k] + pair[0] + '\n' + pair[1] + '\n' + s[k:]
    if bnote: s = s.rstrip('\n') + '\n\n' + bnote + '\n'
    pages[p] = s
def ins_before(p, en_sub, pair, bnote=None):
    s = pages[p]; i = s.index(en_sub); i = s.rindex('\n', 0, i) + 1
    s = s[:i] + pair[0] + '\n' + pair[1] + '\n' + s[i:]
    if bnote: s = s.rstrip('\n') + '\n\n' + bnote + '\n'
    pages[p] = s
def bnote(p, txt): pages[p] = pages[p].rstrip('\n') + '\n\n' + txt + '\n'
OV = '**备查（不念）· 2026-12-03 新增的标注：** '
ins_before(131, 'Next, the evidence matrix after Part 6.', ("A second update: where the writing step loses the answer was tested too — at the first name token; slides 166 to 174.",
                                                          "再补一句更新：写出这一步在哪里丢掉答案，也做了检验——丢在名字的第一个 token；在第 166 到 174 页。"),
           OV + '左栏下方加了更新框 “Update (2026-12-03): where the writing step loses the answer — the first name token: the late MLPs push the surname (+2.2) but not the initial (≈ 0) for every paper; recognised papers get a larger surname push (+1.6) (slides 166–174)”。')
bnote(132, OV + '右栏 Writing step 框下面加了 “First-token gate (new group, 2026-12-03)” 小表（来自 27_v67/canonical_matrix.md 2026-12-03 新增行）：✗ surname-first prompts help（−0.022 / −0.027, locked · not supported, s. 168）；✓ one name piece unlocks the other（0.45 vs 0.10, locked, s. 168）；✓ no push toward the initial（+0.07 (±0.5); surname +2.2, locked, s. 170）；✓ surname push larger if recognised（TC +1.56, locked, s. 171）；✗ initial readable only if recognised（TC +0.008, locked · not supported, s. 171）；(✓) two-stage relay L52–56 → L57–61（path ≈ 1.07; general, exploratory, s. 172）。')
bnote(141, OV + '页顶加了更新框：the gap is lost at the first name token: no title-specific push toward the initial (≈ 0, bounded), +2.2 toward the surname; L52–56 prepare, L57–61 MLPs write (slides 170, 172)。')
ins_after(159, 'Update: since this map was drawn, both gaps have been tested', ("And one level further: the answer is lost at the first name token, a gate that is the same for every paper; slides 166 to 174.",
                                                                              "再往下一层：答案丢在名字的第一个 token，这道关口对所有论文都一样；在第 166 到 174 页。"),
          OV + '底部加了更新框 “the writing step one level further — the answer is lost at the first name token, a gate that is the same for every paper; recognition shows up at the surname step (slides 166–174)”。')
s165 = pages[165]
OLD_T = ('That closes both gaps. Next, one page on what the small samples got right and what the full cohort changed, step by step.', '两个缺口到这里就补上了。接下来用一页按步骤看：小样本哪些说对了，全队列又改了什么。')
assert OLD_T[0] in s165 and OLD_T[1] in s165
pages[165] = s165.replace(OLD_T[0] + '\n' + OLD_T[1], 'That closes both gaps. Next, nine new pages on where exactly the writing step loses the answer: the first name token.\n两个缺口到这里就补上了。接下来是新加的九页，讲写出这一步究竟在哪里丢掉答案：名字的第一个 token。')
bnote(165, OV + '本页没有改动；只是过渡句改为指向新加的第 166–174 页。原来的过渡句（念）：' + OLD_T[0] + ' / ' + OLD_T[1])
ins_before(186, 'So recall stalls at the writing step.', ("Update: the first name token was tested: the initial push is about zero for every paper; after a wrong first token the true surname follows in 1.7 percent; slides 169 to 171.",
                                                      "更新：名字的第一个 token 做了检验：首字母的推力对所有论文都约等于 0；第一个 token 错了，真姓氏只在 1.7% 的情况下出现；在第 169 到 171 页。"),
           OV + '右下加了更新框 “‘starting with the first name token’ tested: the initial push is ≈ 0 for every paper (locked); after a wrong first token the true surname follows in 1.7% (exploratory) (slides 169–171)”。')
ins_before(187, 'Next, what the tests rule out.', ("Another line at the bottom: the first-token gate — initial push about zero, surname plus 2.2, locked; recognition shows up at the surname step, plus 1.6, locked; surname-first prompts do not help; the relay is exploratory.",
                                                   "底部又加了一行：首个 token 关口——首字母推力约 0、姓 +2.2，锁定；“认得”体现在姓这一步，+1.6，锁定；先问姓没有用；接力是探索性的。"),
           OV + '表格下方加一行 “Added since (2026-12-03): ⑧ the first-token gate — initial push ≈ 0, surname +2.2 (locked) slide 170 · recognition shows up at the surname step (+1.6) (locked) slide 171 · surname-first prompts do not help (locked · not supported) slide 168 · two-stage relay (exploratory) slide 172”。')
ins_before(190, 'That closes the summary.', ("Also updated: forcing the first token has been done, exploratory, on slide 169; and the signal that a name comes next forms only at layers 60 to 62. What is still open is on backup slide 210.",
                                             "另外更新：强制第一个 token 的实验已经做了，探索性，在第 169 页；“接下来是人名”的信号到第 60 到 62 层才形成。还没解决的问题放在备用页第 210 页。"),
           OV + '加了两个更新框：“first-token forcing done (exploratory, slide 169); what is still open: slide 210” 和 “the ‘a name comes next’ signal forms only at L60–L62 (exploratory, slide 173)”。')
bnote(195, OV + '加了局限框：limits of the first-token tests (slides 166–174): readable at the initial is not recognition-specific; the silent initial is carried by initial-first names (75%); push on a fixed scale (own scale lifts the initial by ~0.5: an artefact); “recognised” = Stage 10/11 output, few high-citation pairs (22 + 29); teacher forcing, one prompt format, direct effects only, weak probe (±0.03)。')
bnote(200, OV + '页底加一行代号对照：surname-first prompt test · piece-unlock test (slide 168) → addendum 39 P1–P3, deviation note D39-1 · generation battery (slide 169) → G1–G6 · readable-but-not-written test (slide 170) → addendum 40 T1–T3, deviation note D40-1 · recognition-matched test (slide 171) → addendum 41 U1–U3, deviation note D41-1 · relay, mid-band and unknown-write analyses (slides 172–173) → exploratory（C3 例外已登记：tools/prepublish_allow.txt 2026-12-03，只放行 D39-1、D40-1、D41-1）。')
ins_after(209, 'Update: whether those MLPs carry author information has since been tested', ("And where recall stalls was pinned down further: at the first name token — the initial push is about zero for every paper, the surname push plus 2.2; recognised papers get plus 1.6 at the surname; slides 170 and 171.",
                                                                                           "卡在哪里也进一步定位了：卡在名字的第一个 token——首字母推力对所有论文都约等于 0，姓的推力是 +2.2；认得的论文在姓这一步多 +1.6；在第 170 和 171 页。"),
          OV + '加了更新框 “recall stalls at the first name token — initial push ≈ 0 for every paper, surname +2.2; recognised papers +1.6 at the surname (locked, slides 170–171)”。')

# ---------------- new pages
exec(open(W + 'script_new_pages_v75.py', encoding='utf-8').read())     # NEW = {p: (title, pptx, say [(en, zh)], beicha [str])}
for p, (title, sp, say, bl) in NEW.items():
    s = ['## P%d · HTML v80 p%d · pptx S%d (v23e) — %s\n' % (p, p, sp, title), '**要说的话（一句英文一句中文）**']
    for en, zz in say: s += [en, zz]
    pages[p] = '\n'.join(s + [''] + bl + ['']) + '\n'
N = max(pages); assert sorted(pages) == list(range(1, N + 1)) and N == 210, (N, sorted(set(range(1, 211)) - set(pages)))
parts = []
for ln in open(W + 'toc_v80.md', encoding='utf-8'):
    m = re.match(r'## (Part .*?|Glossary.*?) \((\d+)–(\d+)\)\s*$', ln.strip())
    if m: parts.append((int(m.group(2)), '# %s (%s–%s)\n\n' % (m.group(1), m.group(2), m.group(3))))
phead = dict(parts)
out = [pre]
for p in range(1, N + 1):
    if p in phead: out.append(phead[p])
    out.append(pages[p].rstrip('\n') + '\n\n')
    for e in extras.get(p, []): out.append(e.rstrip('\n') + '\n\n')
res = ''.join(out)
nb, na = NOTE.findall(t), NOTE.findall(res)
assert nb == na, ('notes changed', len(nb), len(na))
def page_notes(text, rx):
    d = {}
    for sg in re.split(r'(?m)^(?=## )', text):
        h = sg.split('\n', 1)[0]; m = re.match(rx, h)
        if m: d[m.group(1)] = NOTE.findall(sg)
    return d
old_by = page_notes(t, r'## (P\d+|pptx S\d+)'); new_by = page_notes(res, r'## (P\d+|pptx S\d+)')
moved = [(k, ('P%d' % v(int(k[1:])) if k.startswith('P') else 'pptx S%d' % vp(int(k.split('S')[1]))))
         for k, ns_ in old_by.items() if ns_ and new_by.get('P%d' % v(int(k[1:])) if k.startswith('P') else 'pptx S%d' % vp(int(k.split('S')[1]))) != ns_]
assert not moved, moved
renamed = sorted(k for k, ns_ in old_by.items() if ns_ and ((k.startswith('P') and v(int(k[1:])) != int(k[1:])) or (k.startswith('pptx') and vp(int(k.split('S')[1])) != int(k.split('S')[1]))))
open(OUT, 'w', encoding='utf-8').write(res)
print('pages', N, 'notes', len(na), 'verbatim + same slide OK; pages with notes renumbered:', renamed)
