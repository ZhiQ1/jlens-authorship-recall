B = {'b': True}
U = ('Update (2026-12-06): ', B)
EXr = ('exploratory', {'b': True, 'color': 'B54708'})
def chip(ns, s):
    for c, l, t, x in re.findall(r'<span class="tg (\w+)" style="position:absolute;left:(\d+)px;top:(\d+)px[^"]*">(.*?)</span>', s):
        if int(t) >= 98: continue
        x = vis(x); fg, hl = TAGC[c]
        tb(ns, int(l) + 6, int(t) + 3, 7.2 * len(x), 14, [[(x, {'b': True, 'color': fg, 'size': 11})]], size=11, font='Noto Sans SC', fill=hl)
        for sh in ns.shapes:
            if sh.has_text_frame and sh.text_frame.text.startswith('Now asking'): sh.width = E(int(l) - 80)
# mirrors HTML v81 notes (v80 page -> v23e slide: 38->46, 131->139, 132->140, 166->174, 174->182, 181->189, 187->195, 190->198, 195->203, 200->208, 210->218); refs in v23f numbering
note(46, 880, 62, 360, 40, [U, ('the writing step gained five follow-ups, all ', {}), EXr, (': silence = the ', {}), ('first answer slot', B), (' (slide 183); a ', {}), ('key, not the written surname', B),
                            (' (184); search 1.8% → 7.3% (185); replicates on Qwen3-14B (186); H1–H3 verdicts unchanged', {})], 9)
note(139, 70, 445, 560, 64, [U, ('follow-ups (', {}), EXr, (') — the gate is mainly the ', {}), ('first answer slot', B), (' (a surname placed first gets +0.3 to +0.5 vs +1.5); the late MLPs read a ', {}),
                             ('key, not a written surname', B), ('; searching the first token ', {}), ('1.8% → 7.3%', B), ('; replicates on Qwen3-14B (slides 183–188)', {})], 11)
note(140, 585, 54, 430, 26, [U, ('seven follow-up rows of the first-token gate group (all exploratory) are on slide 188', {})], 10)
note(174, 75, 560, 600, 44, [U, ('follow-ups (', {}), EXr, ('): gate type, relay key, first-token search, second model, given-first — slides 183–188', {})], 11)
note(182, 70, 588, 1140, 36, [U, ('follow-ups (', {}), EXr, (', slides 183–188): the gate is mainly the ', {}), ('first answer slot', B), ('; band A hands on a ', {}), ('key, not the written surname', B),
                              ('; searching the first token recovers ', {}), ('1.8% → 7.3%', B), ('; both locked results ', {}), ('replicate on Qwen3-14B', B), ('; given-first pushes are author memory', {})], 11.5)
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
