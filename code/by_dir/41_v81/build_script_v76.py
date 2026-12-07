"""2026-12-06 build_script_v76.py (copy of 40_v80/build_script_v75.py): main script v75 (HTML v80 / pptx v23e) -> v76 (HTML v81 / pptx v23f).
- v80 pages >= 175 -> +6; pptx v23e >= 183 -> +6; eight new pages P175-P180, P217, P218 (first-token follow-ups); update pairs / 备查 on pages with add-only notes.
-- original docstring of build_script_v75: 2026-12-03: main script v74 (HTML v79 / pptx v23d) -> v75 (HTML v80 / pptx v23e).
- headings 'P{n} · HTML v80 p{n} · pptx S… (v23e)'; v79 pages >= 166 -> +9; Part headings re-ranged from toc_v80.md;
- every 'slide N' / '第 N 页' (v79 -> v80) and 'pptx S N' (v23d -> v23e, >= 174 -> +9) renumbered outside 【】;
- ten new pages P166-P174, P210 (first-token gate) with spoken EN/ZH lines and 备查; update pairs / 备查 notes on pages with add-only notes;
  P165 transition now points to P166 (old transition kept in 备查); 【】 notes verbatim and on the same slide's page (asserted)."""
import re, json
H = '/home/zhang.zhiqi2/jlens_work/'; W = H + '41_v81/'
SRC = H + 'script_stage1_13_v75.md'; OUT = H + 'script_stage1_13_v76.md'
V = {int(a): b for a, b in json.load(open(W + 'renumber_map_v80_v81.json'))['v80_to_v81'].items()}
def vp(n): return n + 6 if n >= 183 else n          # pptx v23e -> v23f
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
OLDV = '页码 = HTML v80 / 主 PPT v23e（2026-12-03 起；第 160–165 页为两个缺口页，第 166–174 页和备用页第 210 页为新加的首个 token 关口页，见各页讲稿 P166–P174、P210）。'
assert OLDV in pre[a:b]
talk = outside(pre[a:b].replace(OLDV, '\x02'), renum).replace('\x02', '页码 = HTML v81 / 主 PPT v23f（2026-12-06 起；第 160–165 页为两个缺口页，第 166–174 页和备用页第 216 页为首个 token 关口页，第 175–180 页和备用页第 217–218 页为新加的追加实验页，见各页讲稿 P175–P180、P217–P218）。')
talk = talk.replace('原讲稿（P1–P210）', '原讲稿（P1–P218）')
assert 'HTML v81 / 主 PPT v23f' in talk and '原讲稿（P1–P218）' in talk
pre = pre[:a] + talk + pre[b:]

segs = [s for s in re.split(r'(?m)^(?=#{1,2} )', body) if s.strip()]
pages, extras, last = {}, {}, None
for sg in segs:
    head, _, rest = sg.partition('\n')
    if head.startswith('# '): continue
    m = re.match(r'## P(\d+) · HTML v80 p\d+ · pptx (S[\dS–-]+) \(v23e\) — (.*)$', head)
    if m:
        n = int(m.group(1)); p = v(n); title = outside(m.group(3), renum)
        sp = re.sub(r'\d+', lambda x: str(vp(int(x.group(0)))), m.group(2))
        pages[p] = '## P%d · HTML v81 p%d · pptx %s (v23f) — %s\n' % (p, p, sp, title) + outside(rest, renum); last = p; continue
    m = re.match(r'## pptx S(\d+)（仅主 pptx，HTML deck 无对应页）— (.*)$', head)
    if m:
        extras.setdefault(last, []).append('## pptx S%d（仅主 pptx，HTML deck 无对应页）— %s\n' % (vp(int(m.group(1))), m.group(2)) + outside(rest, renum)); continue
    raise SystemExit('unexpected heading: ' + head)

def bnote(p, txt): pages[p] = pages[p].rstrip('\n') + '\n\n' + txt + '\n'
def ins_last(p, pair, bn=None, before=True):
    """insert an EN/ZH pair before (or after) the last EN/ZH pair of the spoken block of page p."""
    L = pages[p].split('\n'); i = L.index('**要说的话（一句英文一句中文）**'); j = i + 1
    while j < len(L) and L[j].strip(): j += 1
    k = j - 2 if before else j
    L[k:k] = [pair[0], pair[1]]; pages[p] = '\n'.join(L)
    if bn: bnote(p, bn)
OV = '**备查（不念）· 2026-12-06 新增的标注：** '
ins_last(38, ("Update: the writing step gained five exploratory follow-ups — the silence is the first answer slot, the relay hands on a key, first-token search gives 1.8 to 7.3 percent, and both locked results replicate on Qwen3-14B; slides 175 to 178. H1 to H3 are unchanged.",
              "更新：写出这一步又加了五个探索性的追加实验——不出声的是第一个答案位置，接力传的是钥匙，搜索第一个 token 从 1.8% 到 7.3%，两个锁定结果在 Qwen3-14B 上复现；在第 175 到 178 页。H1 到 H3 不变。"),
         OV + '页底加了更新框 “the writing step (not one of H1–H3) gained five follow-ups, all exploratory: the silence is mainly the first answer slot (slide 175); band A hands the late MLPs a key, not the written surname (slide 176); first-token search 1.8% → 7.3% (slide 177); both locked writing-step results replicate on Qwen3-14B (slide 178). Predictions and verdicts of H1–H3 unchanged”。')
ins_last(131, ("A third update: five exploratory follow-ups — the gate is mainly the first answer slot, the late MLPs read a key, searching the first token gives 1.8 to 7.3 percent, and it replicates on Qwen3-14B; slides 175 to 180.",
               "第三条更新：五个探索性的追加实验——关口主要是第一个答案位置，后期 MLP 读的是钥匙，搜索第一个 token 从 1.8% 到 7.3%，在 Qwen3-14B 上复现；在第 175 到 180 页。"),
         OV + '左栏加了更新框 “follow-ups (exploratory) — the gate is mainly the first answer slot (a surname placed first gets +0.3 to +0.5 vs +1.5); the late MLPs read a key, not a written surname; searching the first token 1.8% → 7.3%; replicates on Qwen3-14B (slides 175–180)”。')
bnote(132, OV + '右上加了指示框 “seven follow-up rows of the first-token gate group (all exploratory) are on slide 180”（矩阵行在第 180 页，来源 27_v67/canonical_matrix.md 2026-12-06 新增节）。')
ins_last(166, ("After the eight pages, six exploratory follow-up pages come; slides 175 to 180.",
               "这八页之后，还有六页探索性的追加实验；在第 175 到 180 页。"),
         OV + '右下加了更新框 “follow-ups (exploratory): gate type, relay key, first-token search, second model, given-first — slides 175–180”。', before=False)
s174 = pages[174]
OLD_T = ("What stays open — why the initial position's MLPs do not write — is on backup slide 216. Next, one page on what the small samples got right and what the full cohort changed, step by step.",
         '还没解决的——为什么首字母位置的 MLP 不写——放在备用页第 216 页。接下来用一页按步骤看：小样本哪些说对了，全队列又改了什么。')
if not (OLD_T[0] in s174 and OLD_T[1] in s174):
    L = s174.split('\n'); i = L.index('**要说的话（一句英文一句中文）**'); j = i + 1
    while j < len(L) and L[j].strip(): j += 1
    OLD_T = (L[j - 2], L[j - 1])
pages[174] = s174.replace(OLD_T[0] + '\n' + OLD_T[1], "What stays open — why the initial position's MLPs do not write — is on backup slide 216. Next, six new pages of follow-up tests on this gate.\n"
                          '还没解决的——为什么首字母位置的 MLP 不写——放在备用页第 216 页。接下来是新加的六页，是对这道关口的追加实验。', 1)
assert pages[174] != s174
bnote(174, OV + '页底加了更新框 “follow-ups (exploratory) (slides 175–180): the gate is mainly the first answer slot; band A hands on a key, not the written surname; searching the first token recovers 1.8% → 7.3%; both locked results replicate on Qwen3-14B; given-first pushes are author memory”。过渡句改为指向新加的第 175–180 页；原来的过渡句（念）：' + OLD_T[0] + ' / ' + OLD_T[1])
ins_last(187, ("Update: the exploratory follow-ups sharpen stalls at writing — the stall is at the first answer slot itself, and the late MLPs read a key, not a written surname; the one-sentence answer is unchanged.",
               "更新：探索性的追加实验让“卡在写出”更具体——卡在第一个答案位置本身，后期 MLP 读的是钥匙，不是写好的姓；一句话的答案不变。"),
         OV + '右上加了更新框 “exploratory follow-ups sharpen “stalls at writing”: the stall is at the first answer slot itself, the late MLPs read a key, not a written surname, and the writing-step results replicate on Qwen3-14B (slides 175–180); the one-sentence answer is unchanged”。', before=False)
ins_last(193, ("A second added line: gate equals first answer slot, the relay key, first-token search, Qwen3-14B and given-first — all exploratory, slides 175 to 179.",
               "又加了一行：关口就是第一个答案位置、接力的钥匙、第一个 token 搜索、Qwen3-14B、名在前——全部是探索性的，在第 175 到 179 页。"),
         OV + '表格下方加一行 “Added since (2026-12-06): ⑧ gate = first answer slot (exploratory) slide 175 · relay key, not the written surname (exploratory) slide 176 · first-token search 1.8% → 7.3% (exploratory) slide 177 · replication on Qwen3-14B (exploratory) slide 178 · given-first push = author memory (exploratory) slide 179”。')
ins_last(196, ("Two more updates: a second model of the same family, Qwen3-14B, replicates the two locked writing-step results, smaller, slide 178 — a model of another family is still to do; and first-token search is done, slide 177.",
               "再更新两点：同一家族的第二个模型 Qwen3-14B 复现了写出这一步的两个锁定结果，只是更小，第 178 页——另一个家族的模型还要做；第一个 token 的搜索也做了，第 177 页。"),
         OV + '加了两个更新框：“Qwen3-14B (same family) replicates the two locked writing-step results, smaller (exploratory, slide 178); a model of another family is still to do” 和 “first-token search done: 1.8% → 7.3% (exploratory, slide 177)”。')
ins_last(201, ("Limits of the follow-ups: the formats differ in more than the order, best 5 needs an oracle pick, Qwen3-14B is the same family, and the key is defined only as not the surname direction.",
               "追加实验的局限：两种格式不只是顺序不同；“前 5 个”需要知道答案的挑选；Qwen3-14B 是同一家族；钥匙只定义为“不是姓的方向”。"),
         OV + '加了局限框 “limits of the follow-ups (slides 175–180): formats differ in more than order; oracle pick for “best 5”; Qwen3-14B same family; key = only “not the surname direction””。')
bnote(206, OV + '页底加一行（只用白话，不放代号）：follow-up tests (slides 175–180, 217–218): gate-type test (175) · band-key and key-vs-surname tests (176) · first-token search (177) · second-model replication on Qwen3-14B (178) · given-first test (179) · after-surname check (218) → exploratory, rules written before the data. Plain terms: band A = MLPs L52–56, band B = MLPs L57–61; first answer slot = the position that predicts the first name token; key = the part of band A’s write that band B reads。代号对照（只在讲稿备查）：gate-type = X1，band key = X2，second model = X3，two-stage search = X4，given-first = X5；key-vs-surname、after-surname 无代号。')
ins_last(216, ("Update after the follow-ups: four and five are narrowed, two is narrowed, and a new seventh — a dip after Surname comma — is added and solved; slide 217, with the check on slide 218.",
               "追加实验之后的更新：第四、第五条收窄了，第二条也收窄了，新加的第七条——“姓,” 之后的下凹——已经解决；见第 217 页，检查在第 218 页。"),
         OV + '页底加了更新框 “④ and ⑤ narrowed, ② narrowed, ⑦ (a dip after “Surname,”) added and solved — slide 217; after-surname check: slide 218”。', before=False)
# ---------------- new pages
exec(open(W + 'script_new_pages_v76.py', encoding='utf-8').read())     # NEW = {p: (title, pptx, say [(en, zh)], beicha [str])}
for p, (title, sp, say, bl) in NEW.items():
    s = ['## P%d · HTML v81 p%d · pptx S%d (v23f) — %s\n' % (p, p, sp, title), '**要说的话（一句英文一句中文）**']
    for en, zz in say: s += [en, zz]
    pages[p] = '\n'.join(s + [''] + bl + ['']) + '\n'
N = max(pages); assert sorted(pages) == list(range(1, N + 1)) and N == 218, (N, sorted(set(range(1, 219)) - set(pages)))
parts = []
for ln in open(W + 'toc_v81.md', encoding='utf-8'):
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
