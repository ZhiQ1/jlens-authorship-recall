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
