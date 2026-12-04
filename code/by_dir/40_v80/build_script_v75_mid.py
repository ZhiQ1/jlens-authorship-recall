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

