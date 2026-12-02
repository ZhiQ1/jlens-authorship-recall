"""2026-12-02: main script v73 (HTML v78 / pptx v23c) -> v74 (HTML v79 / pptx v23d).
- headings 'P{n} · HTML v79 p{n} · pptx S… (v23d)'; v78 pages >= 160 -> +6; Part headings re-ranged from toc_v79.md;
- every 'slide N' / '第 N 页' (v78 -> v79) and 'pptx S N' (v23c -> v23d) renumbered outside 【】 (page blocks and the 2026-11-30 talk section);
- six new pages P160-P165 (gap ① and gap ②) with spoken EN/ZH lines and 备查 (numbers, CIs, n, formulas, strength, addenda, files);
- update pairs on P131, P132, P159, P168 (v78 162), P178 (v78 172), P181 (v78 175), P200 (v78 194); P159 transition now points to P160
  (old transition kept in 备查); 备查 notes on the other pages that got overlays;
- 【】 notes verbatim and on the same slide's page (asserted)."""
import re, json
H = '/home/zhang.zhiqi2/jlens_work/'; W = H + '39_v79/'
SRC = H + 'script_stage1_13_v73.md'; OUT = H + 'script_stage1_13_v74.md'
V = {int(a): b for a, b in json.load(open(W + 'renumber_map_v78_v79.json'))['v78_to_v79'].items()}
def vp(n): return n + 6 if n >= 168 else n          # pptx v23c -> v23d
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
talk = outside(pre[a:b], renum).replace('页码 = HTML v78 / 主 PPT v23c。', '页码 = HTML v79 / 主 PPT v23d（2026-12-02 起；第 160–165 页为新加的两个缺口页，见各页讲稿 P160–P165）。')
talk = talk.replace('原讲稿（P1–P194）', '原讲稿（P1–P200）')
assert 'HTML v79 / 主 PPT v23d' in talk
pre = pre[:a] + talk + pre[b:]

segs = [s for s in re.split(r'(?m)^(?=#{1,2} )', body) if s.strip()]
pages, extras, last = {}, {}, None
for sg in segs:
    head, _, rest = sg.partition('\n')
    if head.startswith('# '): continue
    m = re.match(r'## P(\d+) · HTML v78 p\d+ · pptx (S[\dS–-]+) \(v23c\) — (.*)$', head)
    if m:
        n = int(m.group(1)); p = v(n); title = outside(m.group(3), renum)
        sp = re.sub(r'\d+', lambda x: str(vp(int(x.group(0)))), m.group(2))
        pages[p] = '## P%d · HTML v79 p%d · pptx %s (v23d) — %s\n' % (p, p, sp, title) + outside(rest, renum); last = p; continue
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
OV = '**备查（不念）· 2026-12-02 新增的标注：** '
ins_before(131, 'Next, the evidence matrix', ("One update: what the late MLPs add was tested later; the result is on slides 160 to 163.",
                                              "补一句更新：后期 MLP 到底加了什么，后来做了检验，结果在第 160 到 163 页。"),
           OV + 'Open questions 框末尾加了一行 “Update: what the late MLPs add — meaning as the key, author-level information (slides 160–163).”')
bnote(132, OV + '左栏 H3 框下面加了一个 “Writing step, continued” 小表（来自 27_v67/canonical_matrix.md 2026-12-02 新增行）：✓ meaning is the key（made-up title 74% of true, locked, s. 161）；✓ author-level addition（same author 0.711 vs topic 0.345, locked, s. 162）；(✓) state alone, MLPs frozen（≈ 0.28, mostly direct path, locked, s. 163）；~ cross-paper map (lookup?)（0.041 / 0.025; fits poorly, locked, s. 161）；✓ multiple-choice letter readable（L50–L52; names at L57–L61, locked, s. 164）。')
s159 = pages[159]
OLD_T = ('Next, one page on what the small samples got right and what the full cohort changed, step by step.', '接下来用一页按步骤看：小样本哪些说对了，全队列又改了什么。')
assert OLD_T[0] in s159 and OLD_T[1] in s159
pages[159] = s159.replace(OLD_T[0] + '\n' + OLD_T[1], 'Next, six new pages on the two gaps: first what the late MLPs add, then what happens inside the multiple-choice prompt.\n接下来是新加的六页，讲这两个缺口：先看后期 MLP 加了什么，再看选择题的提示里面发生了什么。')
ins_after(159, 'That is not tested yet.', ("Update: since this map was drawn, both gaps have been tested; the next six pages show the results.",
                                          "更新：这张图画好以后，两个缺口都做了检验；接下来六页就是结果。"),
          OV + '右上角加了更新框（gap ① tested → slides 160–163；gap ② tested → slides 164–165）；页底 So 行里的 “Not tested yet.” 加了删除线，后面加 “→ tested: slides 160–163.”。原来的过渡句（念）：' + OLD_T[0] + ' / ' + OLD_T[1])
for p in (156, 157, 158): bnote(p, OV + '右上角加了更新框：gap ① tested — the late MLPs use the title’s meaning as the key and add author-level information (slides 160–163); gap ② tested — the answer letter is readable at L50–L52 in the multiple-choice prompt (slides 164–165)。')
ins_after(168, 'Under sentence seven, gap one is still open', ("Update: gap one has since been tested, on slides 160 to 163: the late MLPs use the title's meaning as the key, and what they add carries author-level information.",
                                                             "更新：缺口一后来做了检验，在第 160 到 163 页：后期 MLP 拿标题的意思当钥匙，加进去的东西带有作者层面的信息。"),
          OV + '页顶加了更新框；页底 So 行 “gap ① is still open.” 加删除线，后面加 “→ tested: slides 160–163.”。')
ins_before(178, 'Next, what the tests rule out.', ("A line added at the bottom: what the late MLPs add, and recognition inside the multiple-choice prompt, are now locked results too, on slides 160 to 165.",
                                                   "底部加了一行：后期 MLP 加了什么、选择题提示里面的“认得”，现在也是锁定的结果，在第 160 到 165 页。"),
           OV + '表格下方加一行 “Added since: ⑦ what the late MLPs add — meaning as the key (made-up title ≈ 74%), author-level information, state ≈ 28% [locked] slides 160–163 · recognition inside the multiple-choice prompt: letter readable at L50–L52 [locked] slides 164–165”。')
ins_before(181, 'That closes the summary.', ("Two story gaps are no longer open: where the knowledge of who wrote the paper enters, and recognition inside the multiple-choice prompt; slides 160 to 165 answer them. Still open: which MLP units write the name.",
                                             "故事里的两个缺口已经不再是开放问题：“谁写的这篇论文”从哪里进来，以及选择题提示里面的“认得”；第 160 到 165 页回答了它们。还开着的是：具体哪些 MLP 单元写出名字。"),
           OV + '右上角加了更新框（两个缺口划掉 → 新页；Still open: which MLP units write the name）。')
bnote(186, OV + '标题右边加了更新框：limits of the two gap tests (slides 160–165): both maps from the state fit poorly; the state is not empty (~28%); the same-author donor may be recalled with its own author list; “recognised” is defined by the same multiple-choice output; the multiple-choice prompt was rebuilt (0.82 of rows match)。')
bnote(191, OV + '页底加一行代号对照：late-MLP swap · maps from the state (slides 160–161) → E2-ext, addenda 35, 36 · made-up-title · same-author · path tests (slides 161–163) → addendum 37 T2 · T1 · T3 · inside the multiple-choice prompt (slides 164–165) → E1, addendum 38, deviation note D38-1（C3 例外已登记：tools/prepublish_allow.txt 2026-12-02）。')
ins_after(200, 'That is the next experiment.', ("Update: whether those MLPs carry author information has since been tested, on slides 160 to 163: they do, at the author level, with the caveats shown there.",
                                                "更新：这些 MLP 有没有作者信息，后来在第 160 到 163 页做了检验：有，是作者层面的信息，附带那几页上写的前提。"),
          OV + '“Does not show” 里的 “whether the late MLPs hold this paper’s author (gap ①, no direct test)” 加删除线，下面加一行 “→ tested since (slides 160–163): meaning as the key, author-level addition, state ≈ 28%”。')

# ---------------- new pages
exec(open(W + 'script_new_pages_v74.py', encoding='utf-8').read())     # NEW = {p: (title, pptx, say [(en, zh)], beicha [str])}
for p, (title, sp, say, bl) in NEW.items():
    s = ['## P%d · HTML v79 p%d · pptx S%d (v23d) — %s\n' % (p, p, sp, title), '**要说的话（一句英文一句中文）**']
    for en, zz in say: s += [en, zz]
    pages[p] = '\n'.join(s + [''] + bl + ['']) + '\n'
N = max(pages); assert sorted(pages) == list(range(1, N + 1)) and N == 200, (N, sorted(set(range(1, 201)) - set(pages)))
parts = []
for ln in open(W + 'toc_v79.md', encoding='utf-8'):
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
