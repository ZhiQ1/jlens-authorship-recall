"""2026-11-30: main script v71 (pages = HTML v77 / pptx v23b; headings still 'HTML v75 / v22z') -> v72 (HTML v78 / pptx v23c).
- headings 'P{n} · HTML v78 p{n} · pptx S… (v23c)'; Part headings re-ranged;
- stale slide references in 备查 corrected (aligned with the deck text of the same page, or matched by content; ref_fixes.md);
  references to the deleted backup pages B13-B21 annotated; historical log notes left as written;
- every 'slide N' / '第 N 页' (v77 -> v78) and 'pptx S N' (v23b -> v23c) renumbered outside 【】 (A and B blocks);
- P133-P140: one spoken EN/ZH pair 'this step also rests on Stage …' + the strip text in 备查; P133 / P158 transitions point to the new pages;
- new pages N1 (P134), N2 (P160), timeline (P187), evidence cards E-S1..E-S7 (P188-P194);
- 【】 notes verbatim and on the same slide's page (asserted)."""
import re, json, sys, collections
H = '/home/zhang.zhiqi2/jlens_work/'; W = H + '38_v78/'
sys.path.insert(0, W)
import content_v78 as C
SRC = H + 'script_stage1_13_v71.md'; OUT = H + 'script_stage1_13_v72.md'
RM = json.load(open(W + 'renumber_map_v77_v78.json')); V = {int(a): b for a, b in RM['v77_to_v78'].items()}; NEWP = RM['new']
PM = json.load(open(W + 'pptx_map_v23b_v23c.json')); B2C = {int(a): b for a, b in PM['v23b_to_v23c'].items()}
V2P = {int(a): b for a, b in PM['v78_to_v23c_first'].items()}
t = open(SRC, encoding='utf-8').read()
NOTE = re.compile(r'【.*?】', re.S)
notes_before = NOTE.findall(t)
# ---------------- A) 备查 reference fixes on the v71 text (offsets from script_refs_v2.py, same segmentation)
segs = re.split(r'(?m)^(?=## )', t)
rows = json.load(open(W + 'script_refs_raw.json'))
DEAD = {3, 6, 7, 8, 16, 18, 23, 27, 29, 30, 43, 66, 67, 70, 71, 114, 117, 120, 121, 122, 163, 164, 165, 167, 168, 169, 170, 172, 224, 225, 226, 239, 334}
DEC = {0: '第 101 页', 1: '第 127 页', 2: '第 106 页',
       9: '第 20、25、32、34、37、46、75、78、79、98、99、100、102、103、106、124、125、181 页',
       15: '第 29 页', 26: '第 29 页', 222: '第 29 页', 17: '第 46 页', 19: '第 46 页', 68: '第 46 页', 69: '第 46 页', 72: 'slide 46', 73: '第 46 页',
       20: '第 51 页', 21: '第 73 页', 22: '第 73 页', 24: '第 175 页', 25: '第 175 页', 112: '第 175 页', 159: '第 175 页', 221: '第 175 页',
       32: 'slide 25', 33: '第 76 页', 34: '第 75 页', 35: '第 76 页', 36: '第 106 页', 37: '第 101 页', 38: '第 99 页', 39: '第 100 页', 40: '第 127 页',
       42: 'slide 54', 60: '第 127 页', 61: '第 101 页', 62: '第 99–100 页', 63: '第 61、63 页', 64: '第 49 页', 65: '第 44 页',
       75: '第 98–101、127 页', 76: '第 127 页', 77: '第 101 页', 78: '第 99–100 页', 84: '第 106 页', 85: '第 99 页', 86: '第 100 页', 87: '第 127 页',
       109: '第 25 页', 110: '第 61–64 页', 111: '第 69 页', 113: '第 98 页', 115: '第 74 页', 116: '第 74 页', 118: 'slide 78', 119: '第 78 页',
       123: '第 25 页', 124: '第 34、123 页', 158: '第 106 页', 161: '第 99 页', 162: '第 100 页', 166: '第 98–100 页', 174: '第 106 页',
       220: '第 34、123 页', 223: '第 123 页', 237: '第 34、123 页', 238: '第 49、101 页', 240: '第 127 页', 277: '第 7、25、27、42、71 页',
       278: '第 127 页', 279: '第 101 页', 280: '第 99 页', 281: '第 100 页', 282: '第 25 页', 283: '第 75 页', 284: '第 106 页', 285: '第 34、123 页',
       286: '第 125 页', 287: '第 124 页', 288: 'slide 163', 290: 'slide 164', 295: 'slide 165', 302: 'slide 166', 307: 'slide 167', 313: 'slide 168',
       320: 'slide 169', 322: 'slide 170', 328: 'slide 171', 330: 'slide 172', 332: 'slide 124', 333: '第 103 页', 335: '第 25 页'}
def restyle(old, hit):
    nums = re.findall(r'\d+', hit)
    if old.startswith('第'): return '第 ' + '、'.join(nums) + ' 页'
    if old.startswith('s.'): return 's. ' + nums[0]
    return hit[0].upper() + hit[1:] if old[0].isupper() else hit
edits = collections.defaultdict(list); FIXLOG = []
for k, r in enumerate(rows):
    if r['innote']: continue
    if r['hit']: new = restyle(r['old'], r['hit'])
    elif k in DEC: new = DEC[k]
    elif k in DEAD: new = r['old'] + '，该备用页已删除，内容并入 slide 16 和本讲稿备查'
    else: FIXLOG.append((r['head'], r['old'], r['old'], 'left as written (history note or already correct)')); continue
    if new != r['old']:
        edits[r['seg']].append((r['off'], r['old'], new)); FIXLOG.append((r['head'], r['old'], new, 'deck text of the same page' if r['hit'] else ('content match' if k in DEC else 'deleted backup page')))
for si, lst in edits.items():
    sg = segs[si]
    for off, old, new in sorted(lst, reverse=True):
        assert sg[off:off + len(old)] == old, (si, off, old, sg[off:off + 40])
        sg = sg[:off] + new + sg[off + len(old):]
    segs[si] = sg
t1 = ''.join(segs)
assert t1.count('the route is on slides 73 to 77') == 1
t1 = t1.replace('the route is on slides 73 to 77', 'the route is on slides 98 to 101 and 127')
FIXLOG.append(('P48', 'slides 73 to 77', 'slides 98 to 101 and 127', 'deck text of the same page'))
assert NOTE.findall(t1) == notes_before
# ---------------- B) renumber + headings
first_part = t1.index('\n# Part 0'); pre, body = t1[:first_part + 1], t1[first_part + 1:]
segs = [s for s in re.split(r'(?m)^(?=#{1,2} )', body) if s.strip()]
def outside(text, fn):
    out, last = [], 0
    for m in NOTE.finditer(text):
        out.append(fn(text[last:m.start()])); out.append(m.group(0)); last = m.end()
    out.append(fn(text[last:])); return ''.join(out)
def v(n): return V.get(n, n)
REF_EN = re.compile(r'(\b[Ss]lides? )(\d+(?:\s*(?:[,–-]|and|to|&)\s*\d+)*)')
REF_ZH = re.compile(r'(第 ?)(\d{1,3})((?:[、，,–-] ?\d{1,3})*)( ?页)')
LEADER = re.compile(r'leader 第 ?\d+ ?页')
def renum(s):
    keep = []
    s = LEADER.sub(lambda m: (keep.append(m.group(0)), '\x01%d\x01' % (len(keep) - 1))[1], s)
    s = REF_EN.sub(lambda m: m.group(1) + re.sub(r'\d+', lambda x: str(v(int(x.group(0)))), m.group(2)), s)
    s = REF_ZH.sub(lambda m: m.group(1) + str(v(int(m.group(2)))) + re.sub(r'\d+', lambda x: str(v(int(x.group(0)))), m.group(3)) + m.group(4), s)
    s = re.sub(r'(\bpptx S|主 PPT S|主 pptx S)(\d{1,3})\b', lambda m: m.group(1) + str(B2C.get(int(m.group(2)), int(m.group(2)))), s)
    s = re.sub(r'(主 pptx 当前页码：S)(\d{1,3})', lambda m: m.group(1) + str(B2C.get(int(m.group(2)), int(m.group(2)))), s)
    return re.sub(r'\x01(\d+)\x01', lambda m: keep[int(m.group(1))], s)
def pp(oldspec):
    ks = [B2C[int(x)] for x in re.findall(r'\d+', oldspec)]
    return 'S%d' % ks[0] if len(ks) == 1 else 'S%d–S%d' % (ks[0], ks[-1])
pages = {}; extras = {}; last = None; HEADMAP = []
for sg in segs:
    head, _, rest = sg.partition('\n')
    if head.startswith('# '): continue
    m = re.match(r'## P(\d+) · HTML v75 p\d+ · pptx (S[\dS–-]+) \(v22z\) — (.*)$', head)
    if m:
        n = int(m.group(1)); p = V[n]; title = outside(m.group(3), renum)
        nh = '## P%d · HTML v78 p%d · pptx %s (v23c) — %s' % (p, p, pp(m.group(2)), title)
        pages[p] = nh + '\n' + outside(rest, renum); last = p; HEADMAP.append((head, nh)); continue
    m = re.match(r'## pptx S(\d+)（仅主 pptx，HTML deck 无对应页）— (.*)$', head)
    if m:
        k = B2C[int(m.group(1))]; nh = '## pptx S%d（仅主 pptx，HTML deck 无对应页）— %s' % (k, m.group(2))
        extras.setdefault(last, []).append(nh + '\n' + outside(rest, renum)); HEADMAP.append((head, nh)); continue
    raise SystemExit('unexpected heading: ' + head)
# ---------------- C) transitions and strip pairs on P133-P140 (v78 numbers 133, 135-141)
def swap(p, old_en, old_zh, en, zh):
    assert pages[p].count(old_en + '\n' + old_zh) == 1, p
    pages[p] = pages[p].replace(old_en + '\n' + old_zh, en + '\n' + zh, 1)
swap(133, 'Next, one page on the phenomenon itself, then the same map six times, one stage lit at a time.', '接下来先用一页看现象本身，再把同一张图看六遍，每次只点亮一段。',
     'Next, one matrix of which stage feeds which step, then the phenomenon itself, then the same map six times, one stage lit at a time.',
     '接下来先用一张矩阵看每个阶段支撑哪一步，再看现象本身，然后把同一张图看六遍，每次只点亮一段。')
swap(159, 'Next, which experiments build each sentence of the story.', '接下来看故事的每一句由哪些实验搭起来。',
     'Next, one page on what the small samples got right and what the full cohort changed, step by step.', '接下来用一页按步骤看：小样本哪些说对了，全队列又改了什么。')
STRIP_SAY = {
 133: ("Under the map, a new strip names the stages behind it: the small samples of Stages 1 to 9 set up the questions, and Stages 10 to 13 plus the later locked tests put each finding on one step.",
       "地图下面新加了一条，写出它背后的阶段：Stage 1 到 9 的小样本提出了问题，Stage 10 到 13 和后面的锁定检验把每个发现放到其中一步。"),
 134: ("This step also rests on the early stages: the title effect seen in Stage 7.3 and Stage 8 was confirmed on the full cohort, while the early gap between recognised and other papers rested on a few pairs and was overturned.",
       "这一步也来自早期阶段：Stage 7.3 和 Stage 8 看到的标题效应在全队列上得到确认；而早期“认得 vs 认不得”的差距只靠少数几对撑着，被推翻了。"),
 135: ("No early stage reached these layers; the Stage 13 change-the-question test was first read as evidence for identity, and the ceiling audit overturned that.",
       "早期阶段没有测到这几层；Stage 13 的换问题检验起初被读成支持论文身份，天花板审计把它推翻了。"),
 136: ("This step rests on Stage 11's probe at the title and Stage 13's colon test, plus the layer-8 surname test confirmed on about six thousand new papers; the old claim that the format is fixed at layer 56 was overturned.",
       "这一步来自 Stage 11 标题位置的 probe 和 Stage 13 的冒号检验，再加上在约六千篇新论文上确认的第 8 层姓氏检验；“格式在第 56 层固定”这个旧说法被推翻了。"),
 137: ("No small-sample test could separate meaning from identity; this step splits the title effect that Stage 10 confirmed, and the general paper-identity reading was overturned.",
       "小样本阶段没有能分开意思和身份的检验；这一步拆开的是 Stage 10 确认的标题效应，“一般意义上的论文身份”这种读法被推翻了。"),
 138: ("This step also rests on Stage 11 and Stage 12; treating layer 56 as the key layer, picked after repeated looks in the small samples, is a method lesson, and the one-route idea was overturned.",
       "这一步也来自 Stage 11 和 Stage 12；小样本阶段反复看过之后把第 56 层当成关键层，是一条方法教训；“只有一条路线”的想法被推翻了。"),
 139: ("The lens results go back to Stages 3, 7.4, 8 and 9: a good lens fit is not a good author ranking, and the missing lens gain was confirmed on the full cohort.",
       "lens 的结果可以追溯到 Stage 3、7.4、8 和 9：lens 拟合得好不等于作者排得准，lens 没有增益这一点在全队列上得到确认。"),
 140: ("This step also rests on Stages 6 and 7.1, whose 'gap on the rest of the name' was superseded by initials versus full given names, and on Stages 10 and 11.",
       "这一步也来自 Stage 6 和 7.1，它们“差距在名字后半段”的说法被“首字母 vs 完整的名”取代；还来自 Stage 10 和 11。"),
}
def plain_strip(k):
    s = C.STRIPS[k].format(c='[confirmed]', s='[superseded]', o='[overturned]', m='[method lesson]')
    return re.sub(r'<[^>]+>', '', s)
for k in range(133, 141):
    p = V[k]; s = pages[p]; i = s.index('\n\n**备查'); a, b = s[:i], s[i:]
    assert not NOTE.search(a), p
    L = a.split('\n'); L[-2:-2] = list(STRIP_SAY[k])
    strip_txt = renum(plain_strip(k)) if k != 133 else plain_strip(k)          # slide 134 in the 133 strip is already a v78 number
    b = b.rstrip('\n') + '\n\n**备查（不念）· 图下新增的“Stages:”条（全文）：** Stages: ' + strip_txt + '\n'
    pages[p] = '\n'.join(L) + b
# ---------------- D) new pages
def sp(n): return 'S%d' % V2P[n]
A = {}; B = {}
A['N1'] = [
 ("This page answers one question: which stage feeds which step of the mechanism?", "这一页回答一个问题：每个阶段分别支撑机制里的哪一步？"),
 ("Rows are the stages in time order, columns are the seven steps; each cell has a symbol, one number, and a colour for its status.", "行是按时间排的阶段，列是七个步骤；每个格子有一个符号、一个数字，颜色表示它的状态。"),
 ("Read the first column: the true-title effect, plus 9.3 points in the pilot and plus 5.18 on two hundred new papers, was confirmed on the full cohort.", "先看第一列：真标题效应，小样本里加 9.3 个百分点，200 篇新论文上加 5.18，在全队列上得到确认。"),
 ("The struck-through cell is the early middle-layer gap between recognised and other papers; the red arrow points to Stage 10, where the gap appears only at the output, 0.207.", "划掉的格子是早期在中间层看到的“认得 vs 认不得”差距；红色箭头指向 Stage 10，那里差距只在输出端出现，0.207。"),
 ("Orange cells are method lessons: one paper carrying 71 percent of a mean, layer 56 chosen after repeated looks, and a lens fit that is not an author ranking.", "橙色格子是方法教训：一篇论文占了平均值的 71%，第 56 层是反复看过之后才选的，lens 拟合得好不等于作者排得准。"),
 ("So every stage has a place on the mechanism: the small samples found the effect and taught the method, the full cohort placed it. Next, the phenomenon itself.", "所以每个阶段在机制上都有位置：小样本发现了效应、教会了方法，全队列把它定位到具体步骤。接下来先看现象本身。")]
A['N2'] = [
 ("Before turning the experiments back into the story, one page on what the small samples got right and what the full cohort changed.", "在把实验变回故事之前，先用一页看小样本哪些说对了、全队列又改了什么。"),
 ("Each row is one finding, sorted by mechanism step: on the left what Stages 1 to 9 saw, in the middle what the full cohort or an intervention found, and the status on the right.", "每一行是一个发现，按机制步骤排：左边是 Stage 1 到 9 看到的，中间是全队列或干预得到的，右边是状态。"),
 ("The title effect and the missing lens gain were right; the key layer moved from 56 to 'read by 52', and the name-part gap was explained by initials versus full given names.", "标题效应和 lens 没有增益这两点是对的；关键层从第 56 层改成“第 52 层读完”，名字后半段的差距用首字母和完整名字的区别解释了。"),
 ("One finding was overturned: recognised papers did not gain more in the middle layers; in Stage 8 that gap disappeared after removing ten of a hundred pairs.", "有一个发现被推翻了：认得的论文在中间层并没有多得；在 Stage 8 里去掉一百对中的十对，这个差距就没了。"),
 ("The box on the right and the two small charts are the lessons behind each change: single-paper leverage, tail-driven contrasts, repeated layer picking, lens fit versus ranking, and the endpoint switch to layer 56.", "右边的框和下面两张小图是每次改变背后的教训：单篇论文的杠杆、靠尾部撑起的对比、反复挑层、lens 拟合和排名不一致，以及终点改成第 56 层。"),
 ("So the small samples set the questions, and the full cohort decided them. Next, which experiments build each sentence of the story.", "所以小样本提出了问题，全队列做出了判断。接下来看故事的每一句由哪些实验搭起来。")]
A['TL'] = [
 ("This backup page is the only one in time order: how we got from Stage 1 to Stage 13.", "这张备用页是唯一按时间顺序排的一页：我们怎么从 Stage 1 走到 Stage 13。"),
 ("The top row is the small-sample phase, twenty to two hundred papers; each card says what it found and what happened to it later.", "上面一行是小样本阶段，20 到 200 篇论文；每张卡写了它发现了什么、后来怎么样了。"),
 ("The orange line in the middle is the turning point: small samples could not tell a small effect from no effect in one layer, so the design changed.", "中间那行橙色的字是转折点：小样本在单独一层里分不清“效应小”和“没有效应”，所以换了设计。"),
 ("The bottom row is the full cohort of 9,108 papers, the interventions on 1,186 papers, and the locked tests that followed.", "下面一行是 9,108 篇的全队列、1,186 篇上的干预，以及后来的锁定检验。"),
 ("The story itself is told by mechanism step; this page is only for the question of how the project unfolded.", "故事本身按机制步骤讲；这一页只在有人问项目是怎么推进的时候才用。")]
CARD_SAY = {
 1: [("Evidence card for step one: recognised but not said is real, and more than guessable names.", "第一步的证据卡：认得但说不出是真的，而且不只是名字好猜。"),
     ("The recognised group pulls ahead only at the output, by 0.207, and writing needs about 276 times the exposure of recognising, though only 'more than one' is confirmed.", "认得的那组只在输出端领先，0.207；写出所需的曝光大约是认出的 276 倍，不过只确认了“大于 1”。"),
     ("The name prior is only about 19 percent of the gap, and papers with no author written give the same picture.", "名字先验只占差距的约 19%，一个作者都没写出的论文结果也一样。"),
     ("Earlier stages: the title effect was confirmed; the early middle-layer gap was overturned.", "早期阶段：标题效应得到确认；早期中间层的差距被推翻。"),
     ("So recognised but not said is real, late, and mainly an exposure gap.", "所以认得但说不出是真的、出现得晚，主要是曝光差距。")],
 2: [("Evidence card for step two: at layers 0 to 4 the input words decide almost everything.", "第二步的证据卡：第 0 到 4 层，输入的字决定了几乎一切。"),
     ("The same title under another question already has cosine 0.9976 at layer 4, and even a model that knows no papers finds the paper every time.", "同一个标题换个问题，第 4 层余弦已经是 0.9976；就连不认识论文的模型也每次都能找回这篇论文。"),
     ("So the first reading, that this supports paper identity, was overturned: it is a ceiling.", "所以最初“这支持论文身份”的读法被推翻了：这是天花板。"),
     ("So identical words give identical states; telling meaning from identity needs inputs that differ.", "所以一样的字给出一样的状态；要分开意思和身份，需要输入不一样。")],
 3: [("Evidence card for step three: early read-in, and the colon follows the question.", "第三步的证据卡：早期读入，冒号跟着问题走。"),
     ("A new question moves the colon state 4.7 times as far as a new paper at layer 4, and the probe transfers only 0.24 to 0.41.", "第 4 层上，换问题让冒号状态移动的距离是换论文的 4.7 倍，probe 迁移只有 0.24 到 0.41。"),
     ("The one locked exception is the layer-8 surname signal, plus 0.046 on about six thousand new papers.", "唯一锁定的例外是第 8 层的姓氏信号，在约六千篇新论文上是加 0.046。"),
     ("The old claim that the format is fixed at layer 56 was overturned; the format layer is not pinned down.", "“格式在第 56 层固定”的旧说法被推翻，格式固定在哪层定不下来。"),
     ("So the question is read at the colon, and the title is encoded beyond its words from layer 8.", "所以问题在冒号处读入，标题从第 8 层起被编码到超出字面。")],
 4: [("Evidence card for step four: what is read is meaning and specific words, not paper identity.", "第四步的证据卡：读到的是意思和具体用词，不是论文身份。"),
     ("A made-up title with the same meaning recovers 0.751 of the advantage; the real title adds only 0.106.", "意思相同的编造标题能找回 0.751 的优势；真标题只多出 0.106。"),
     ("What remains sits on rare words, 0.162 against 0.027 for common words, and identity adds about nothing.", "剩下的部分落在稀有词上，0.162 对比常见词 0.027；论文身份几乎没有额外贡献。"),
     ("So meaning carries about 75 percent; the rest is rare, specific words, not recognising the paper.", "所以意思占了大约 75%；剩下的是稀有、具体的词，不是认出了这篇论文。")],
 5: [("Evidence card for step five: the title reaches the names over several layers in parallel and is read by layer 52.", "第五步的证据卡：标题经过多层并行送到名字位置，第 52 层读完。"),
     ("Putting back the true-title states restores 0.995 at layer 52, and taking the title away from layer 52 on costs at most 0.05.", "把真标题的状态放回去，第 52 层恢复 0.995；从第 52 层起拿走标题，损失最多 0.05。"),
     ("No single layer is a bottleneck: any one cut costs at most 1.25 percent, so the one-route idea was overturned.", "没有单独一层是瓶颈：切掉任何一层最多损失 1.25%，所以“一条路线”的想法被推翻了。"),
     ("So the title is read and delivered to the name positions by layer 52.", "所以标题在第 52 层前读完并送到名字位置。")],
 6: [("Evidence card for step six: the author information is held at the names, but not as words.", "第六步的证据卡：作者信息存在名字位置，但不是以词的形式。"),
     ("A lens fitted on author prompts reads nothing, minus 0.058 at layer 48, while a probe on the same tokens beats the lens by 0.062.", "用作者提示拟合的 lens 读不出来，第 48 层是负 0.058；同一批 token 上的 probe 比 lens 多 0.062。"),
     ("The early lens results fit this: lens fit is not author ranking, and the missing lens gain was confirmed.", "早期 lens 的结果与此一致：lens 拟合得好不等于作者排得准，lens 没有增益也得到确认。"),
     ("So the information is readable at the names, spread out, as paper information rather than ready-made names.", "所以这些信息在名字位置能读出来，分散存放，是论文信息而不是现成的名字。")],
 7: [("Evidence card for step seven: the late MLPs write the name, and recall stalls at writing.", "第七步的证据卡：后期的 MLP 写出名字，回忆卡在写出这一步。"),
     ("Removing the MLPs at layers 57 to 61 hurts more than removing attention, by 0.040; strengthening the arrived signal does not help, 2.5 to 2.8 percent.", "在第 57 到 61 层去掉 MLP 比去掉注意力损失更大，多 0.040；加强已到达的信号没有用，2.5% 到 2.8%。"),
     ("Giving the first initial lifts recognised papers from 4.0 to 15.2 percent.", "给出名字首字母，认得的论文从 4.0% 升到 15.2%。"),
     ("The early 'gap on the rest of the name' was superseded by initials versus full given names; 'the signal is too weak' was overturned.", "早期“差距在名字后半段”的说法被“首字母 vs 完整的名”取代；“信号太弱”被推翻了。"),
     ("So: read early, said late; the bottleneck is the writing step.", "所以：读得早，说得晚；瓶颈在写出这一步。")],
}
def bslide_n1():
    cells = []
    for lab, sub, cs in C.ROWS:
        for col, items in sorted(cs.items()):
            cells.append('%s × S%d：' % (lab, col) + '；'.join(('（划掉）' if it[3] else '') + (it[0] + ' ' if it[0] else '') + it[1] + '〔' + {'f': 'full cohort', 'c': 'confirmed', 's': 'superseded', 'o': 'overturned', 'm': 'method lesson'}[it[2]] + '〕' for it in items))
    return ['**备查（不念）· 本页幻灯片全文：** %s Now asking: %s [matrix: rows = Stage 1–2 … later locked tests; columns = %s] So (this slide): %s %s' % (C.N1['title'], C.N1['ask'], ' | '.join(C.STEPS), C.N1['so'], C.N1['tag'][1]),
            '', '**备查（不念）· 证据强度：** descriptive（汇总页，没有新数字；页底标签“%s”）。矩阵是示意图，没有画数值，所以没有公式 / n 行。' % C.N1['tag'][1], '',
            '**备查（不念）· 每格内容（符号 + 数字 + 状态）：** ' + ' · '.join(cells),
            '', '**备查（不念）· 箭头：** Stage 7.2–7.4 × S1 的“A−B peak L48 +0.19”（划掉）→ Stage 10 × S1（+0.207 只在输出端）；Stage 6–7.1 × S7 → Stage 10 × S7（首字母 vs 完整的名，取代）；Stage 8 × S5（L56 反复看后定为主终点）→ Stage 11 × S5（第 52 层读完，细化）。',
            '', '**备查（不念）· 出处：** 37_story_integration/plan_zh.md §1、audit.md（90 条结论）；数字逐条取自第 7、25、42、61、62、64、67、68、91–93、97、98、103、105、109、117、118、121、122、127、142、144、153、155、176、177 页。']
def bslide_n2():
    rr = ['%s（%s）：小样本 %s → 全队列 %s → %s%s' % (st, w, a, b, C.CH[k][0], ('；教训 ' + les) if les else '') for st, w, a, b, k, les in C.N2ROWS]
    ll = ['%s %s：%s' % (q, h_, re.sub(r'<[^>]+>', '', x)) for q, h_, x in C.N2LESSONS]
    return ['**备查（不念）· 本页幻灯片全文：** %s Now asking: %s [table + lessons box + the two small-sample charts of slide 176] So (this slide): %s %s' % (C.N2['title'], C.N2['ask'], C.N2['so'], C.N2['tag'][1]),
            '', '**备查（不念）· 证据强度：** descriptive（页底标签“%s”）。下方两张小图与第 176 页相同，三行灰字照搬：share = x(1)/Σx；n = 20 papers · 100 pairs · 5,000 false names · 796 papers (0–2 bin)；share ≈ 1: one item carries the effect。' % C.N2['tag'][1], '',
            '**备查（不念）· 表格各行：** ' + ' · '.join(rr), '', '**备查（不念）· 教训（第 176 页）：** ' + ' · '.join(ll),
            '', '**备查（不念）· 出处：** 第 176 页（小样本教训）、第 177 页（小样本 vs 全队列表）、第 62–69、91–93、117–119 页。']
def bslide_tl():
    top = ' · '.join('%s（%s）：%s' % (a, b, c) for a, b, c, d in C.TL_TOP); bot = ' · '.join('%s（%s）：%s' % (a, b, c) for a, b, c, d in C.TL_BOT)
    return ['**备查（不念）· 本页幻灯片全文：** %s Now asking: %s 上排：%s 下排：%s So (this slide): %s %s' % (C.TL['title'], C.TL['ask'], top, bot, C.TL['so'], C.TL['tag'][1]),
            '', '**备查（不念）· 证据强度：** descriptive（时间线示意图，没有画数值，所以没有公式 / n 行）。', '', '**备查（不念）· 出处：** 第 5、176、177 页；37_story_integration/plan_zh.md §2 ⑤。']
def bslide_card(c):
    rows = ' · '.join('%s：%s；CI %s；n %s；第 %s 页' % r for r in c['rows'])
    return ['**备查（不念）· 本页幻灯片全文：** %s Strength: %s Now asking: %s' % (c['title'], ' / '.join(x[1] for x in c['tags']), c['ask']),
            '', '**备查（不念）· 主要证据（检验：结果；95% CI；n；页码）：** ' + rows,
            '', '**备查（不念）· 早期阶段：** ' + ' · '.join('[%s] %s' % (C.CH[k][0], x) for k, x in c['earlier']),
            '', '**备查（不念）· 排除：** ' + ' · '.join(c['ruled']), '', '**备查（不念）· 不能说明：** ' + ' · '.join(c['notshow']),
            '', '**备查（不念）· So (this slide)：** ' + c['so'],
            '', '**备查（不念）· 出处：** 37_story_integration/evidence_cards_draft.md（每个数字和页码已对照 deck 核对；查不到的 CI 已删去）。']
def newpage(key, title, say, bl):
    p = NEWP[key]
    s = ['## P%d · HTML v78 p%d · pptx %s (v23c) — %s\n' % (p, p, sp(p), title), '**要说的话（一句英文一句中文）**']
    for en, zz in say: s += [en, zz]
    s += [''] + bl + ['']
    return '\n'.join(s) + '\n'
pages[NEWP['N1']] = newpage('N1', C.N1['title'], A['N1'], bslide_n1())
pages[NEWP['N2']] = newpage('N2', C.N2['title'], A['N2'], bslide_n2())
pages[NEWP['TL']] = newpage('TL', C.TL['title'], A['TL'], bslide_tl())
for i, c in enumerate(C.CARDS, 1): pages[NEWP['E%d' % i]] = newpage('E%d' % i, c['title'], CARD_SAY[i], bslide_card(c))
N = max(pages); assert sorted(pages) == list(range(1, N + 1)) and N == 194
# ---------------- E) Part headings from toc_v78.md
parts = []
for ln in open(W + 'toc_v78.md', encoding='utf-8'):
    m = re.match(r'## (Part .*?|Glossary.*?) \((\d+)–(\d+)\)\s*$', ln.strip())
    if m: parts.append((int(m.group(2)), '# %s (%s–%s)\n\n' % (m.group(1), m.group(2), m.group(3))))
phead = dict(parts)
out = [pre]
for p in range(1, N + 1):
    if p in phead: out.append(phead[p])
    out.append(pages[p].rstrip('\n') + '\n\n')
    for e in extras.get(p, []): out.append(e.rstrip('\n') + '\n\n')
res = ''.join(out)
# ---------------- F) checks: 【】 verbatim, same slide's page
nb, na = NOTE.findall(t), NOTE.findall(res)
assert nb == na, ('notes changed', len(nb), len(na))
def page_notes(text, rx):
    d = {}
    for sg in re.split(r'(?m)^(?=## )', text):
        h = sg.split('\n', 1)[0]
        m = re.match(rx, h)
        if m: d[m.group(1)] = NOTE.findall(sg)
    return d
old_by = page_notes(t, r'## (P\d+|pptx S\d+)'); new_by = page_notes(res, r'## (P\d+|pptx S\d+)')
moved = []
for key, ns_ in old_by.items():
    if not ns_: continue
    if key.startswith('P'): nk = 'P%d' % V[int(key[1:])]
    else: nk = 'pptx S%d' % B2C[int(key.split('S')[1])]
    if new_by.get(nk) != ns_: moved.append((key, nk))
assert not moved, moved
open(OUT, 'w', encoding='utf-8').write(res)
json.dump({'headings': HEADMAP, 'ref_fixes': FIXLOG}, open(W + 'script_v72_log.json', 'w'), ensure_ascii=False, indent=0)
renamed = sorted({k for k, ns_ in old_by.items() if ns_ and k.startswith('P') and V[int(k[1:])] != int(k[1:])} |
                 {k for k, ns_ in old_by.items() if ns_ and k.startswith('pptx') and B2C[int(k.split('S')[1])] != int(k.split('S')[1])})
json.dump(renamed, open(W + 'script_pages_with_notes_renumbered.json', 'w'))
print('pages', N, 'notes', len(na), 'verbatim + same slide: OK; pages with notes renumbered:', renamed, '; ref fixes', sum(1 for x in FIXLOG if x[1] != x[2]))
