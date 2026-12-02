"""Content of the HTML v78 additions (user-approved 2026-11-30, HANDOFF 63). Every number is copied from a deck v77 slide
(text or figure source); numcheck.py verifies each numeric token. Slide references are v78 numbers.
Status chips: confirmed / superseded / overturned / method lesson (user's four tags)."""

CH = {'c': ('confirmed', '#2E7D46'), 's': ('superseded', '#6A7385'), 'o': ('overturned', '#C84A3E'), 'm': ('method lesson', '#B54708')}


def chip(k):
    t, c = CH[k]
    return f'<span class="v78c" style="color:{c};border-color:{c}">{t}</span>'


# ---------------------------------------------------------------- 1) "Stages:" strips, slides v77 133-140
# {placeholders} {c} {s} {o} {m} are replaced by chips
STRIPS = {
 133: ('Stages 1–9 small samples (20–200 papers) set up the questions: the true title helps {c} · a recognised-vs-not gap in the middle layers {o} · '
       'L56 picked after repeated looks {m} — Stages 10–13 and the later locked tests (full cohort, 9,108 papers; interventions on 1,186) put each finding on one step; '
       'stage × step matrix: slide 134'),
 134: ('Stage 1 multiple-choice test defines the groups (A: 4,110) · Stage 7.3 → Stage 8 title effect +9.3 → +5.18 pp → ≈ 0.44 title-specific at L62 in Stage 10 {c} · '
       'Stage 8 A−B gap rests on a few pairs (−0.4 pp without the top 10) {o} → Stage 10: +0.207 only at the output · Stage 12 name prior ≈ 19% of the gap · '
       'exposure test ρ 276 (only ρ > 1 confirmed)'),
 135: ('no Stage 1–9 test reached L0–L4 · Stage 13 change-the-question test: same title, cos 0.9976 at L4 — first read as “supports identity” {o} by the ceiling audit '
       '(a model that knows no papers also finds the paper) · attribute probe at the title: year R² 0.38, inferable from the words'),
 136: ('Stage 11 probe at the title: +0.052 at L24 · Stage 13 “:” new question vs new paper 4.7× at L4, probe transfer 0.24–0.41, meaning beyond the words from L8 · '
       'L8 surname test: confirmatory +0.046 on 6,048 new papers {c} (one small locked exception) · format layer “fixed at L56” {o} → not pinned down'),
 137: ('no small-sample test could separate meaning from identity; this step splits the Stage 10 title effect (≈ 0.44 at L62) {c} · later locked tests: '
       'made-up title 0.751 · rare vs common words 0.162 vs 0.027 · identity adds ≈ 0 · Stage 13 paper-facts subspace swap 0.004 · '
       '“paper identity” as a general code {o}, one small exception (L8 surname)'),
 138: ('Stages 4–8 took L56 as the key layer after repeated looks {m} → refined · Stage 11 put back R(L52) 0.995, take away ≤ 0.05 from L52 (1,186 papers) · '
       'Stage 12 position by position: names 0.841 at L52 · later locked tests: steepest step L47→L48 +0.26; any single-layer cut ≤ 1.25% → “one route, one layer” {o} · '
       '“recognised papers are read earlier”: ruled out'),
 139: ('Stage 3 lens fit ≠ author rank (lower KL, worse top 10) {m} · Stage 7.4 / 8 J-Lens over Vanilla +0.002 / −1.38 pp {c}: no gain on the full cohort either · '
       'Stage 9 only Fit A fitted {m} · Stage 10 Jacobian lenses read name shape, not the paper · Stage 12 author-prompt lens −0.058 at L48 · '
       'later locked test: probe − lens +0.062 on the same scale'),
 140: ('Stage 6 A > B only with the correct prefix (+0.097) {s} · Stage 7.1 “gap on the rest of the name” (+0.021) {s} → Stage 10 initials vs full given names '
       '(surname first token +0.68, initial +0.13; full given name +0.22) · Stage 11 co-authors help (+0.17 to +0.23) · later locked tests: late MLPs +0.040; '
       'first initial 4.0% → 15.2%; “signal too weak” {o} (2.5% → 2.8%)'),
}
# placement (v77 slide -> css box). 135-140: picture scaled to 93.3% (978 x 550.1 at left 151) so the strip sits below the figure.
STRIP_BOX = {133: (120, 663, 1040, 12, 1.05), 134: (135, 592, 1010, 13, 1.25)}
for _k in range(135, 141): STRIP_BOX[_k] = (70, 655, 1140, 13, 1.2)


def strip_html(k):
    t = STRIPS[k].format(c=chip('c'), s=chip('s'), o=chip('o'), m=chip('m'))
    x, y, w, fs, lh = STRIP_BOX[k]
    return (f'<div class="cats v78strip" data-v78="stages" style="left:{x}px;top:{y}px;width:{w}px;font-size:{fs}px;line-height:{lh}">'
            f'<div class="it"><span class="k">Stages:</span> {t}</div></div>')


# ---------------------------------------------------------------- 2) N1 matrix (after v77 133 -> v78 134)
N1 = dict(
 title='Every stage feeds the mechanism: Stages 1–13 × the seven steps',
 ask='which stage feeds which step of the mechanism, and what happened to the early small-sample findings?',
 so='the small samples found the title effect and taught the method lessons; the full cohort and the interventions put every finding on a step and overturned the early middle-layer A−B gap.',
 tag=('desc', 'summary of slides 135–162, 176, 177; no new numbers'),
)
STEPS = ['S1 · Recognised but not said', 'S2 · L0–L4: the input words decide', 'S3 · L4–L24: early read-in; “:” follows the question',
         'S4 · L24–L40: meaning and specific words, not identity', 'S5 · L40–L52: parallel delivery to the names; read by L52',
         'S6 · L48–L56: held at the names, not as words', 'S7 · L56–L63: late MLPs write; stuck at writing']
# status: f = full-cohort / later result, c confirmed, s superseded, o overturned, m method lesson
STC = {'f': ('#E8F0FA', '#3C78B4'), 'c': ('#E6F2E9', '#2E7D46'), 's': ('#EEEFF2', '#6A7385'), 'o': ('#FBE7E4', '#C84A3E'), 'm': ('#FCEBDD', '#B54708')}
# rows: (label, sub, {col: [(symbol, text, status, struck)]})
ROWS = [
 ('Stage 1–2', 'groups, score', {1: [('✓', 'groups fixed: A 4,110', 'f', 0)]}),
 ('Stage 3', 'two lenses', {6: [('○', 'lens fit ≠ author rank', 'm', 0)]}),
 ('Stage 4–5', '20–50 papers', {1: [('~', 'title +1.17 at L56; A>B not shown', 's', 0)], 5: [('○', 'one paper = 71% of the L56 mean', 'm', 0)]}),
 ('Stage 6–7.1', 'which token, 20 pairs', {7: [('✓', 'gap on the rest of the name +0.021', 's', 0)]}),
 ('Stage 7.2–7.4', 'pilot, 50 papers', {1: [('✓', 'true title +9.3 pp', 'c', 0), ('', 'A−B peak L48 +0.19', 'o', 1)], 6: [('~', 'J-Lens +0.002 over Vanilla', 'c', 0)]}),
 ('Stage 8', '200 new papers', {1: [('✓', 'title +5.18 pp', 'c', 0), ('✗', 'A−B −0.4 pp, top 10 out', 'o', 0)],
                               5: [('○', 'L56 made primary after looks', 'm', 0)], 6: [('~', 'J-Lens −1.38 pp', 'c', 0)]}),
 ('Stage 9', 'lens stability', {6: [('○', 'only Fit A fitted', 'm', 0)]}),
 ('Stage 10', 'readout, 9,108 papers', {1: [('✓', '+0.207 at the output only; title ≈ 0.44 (L62)', 'f', 0)], 6: [('✓', 'lenses read name shape, not paper', 'f', 0)],
                                        7: [('✓', 'surname 1st token +0.68, initial +0.13', 'f', 0)]}),
 ('Stage 11', 'put back / take away, 1,186', {3: [('✓', 'title probe +0.052 (L24)', 'f', 0)], 5: [('✓', 'R(L52) 0.995; loss ≤ 0.05', 'f', 0)],
                                              7: [('✓', 'co-authors help +0.17 to +0.23', 'f', 0)]}),
 ('Stage 12', 'positions, priors', {1: [('⊘', 'name prior ≈ 19% of the gap', 'f', 0)], 5: [('✓', 'names 0.841 at L52', 'f', 0)],
                                    6: [('✓', 'author-prompt lens −0.058 (L48)', 'f', 0)]}),
 ('Stage 13', 'middle layers', {2: [('~', 'ceiling: cos 0.9976', 'f', 0), ('', '“supports identity”', 'o', 1)], 3: [('✓', '“:” 4.7×; transfer 0.24–0.41', 'f', 0)],
                                4: [('✓', 'facts subspace swap 0.004', 'f', 0)], 6: [('✓', 'name probe +0.031 at L40', 'f', 0)], 7: [('~', 'written names +0.05–0.06', 'f', 0)]}),
 ('Later locked tests', 'after Stage 13', {1: [('✓', 'exposure ρ 276 (only ρ > 1)', 'f', 0)], 3: [('✓', 'L8 surname +0.046', 'f', 0)],
                                           4: [('✓', 'made-up 0.751; rare 0.162 vs 0.027', 'f', 0)], 5: [('✓', '1-layer cut ≤ 1.25%', 'f', 0), ('', '“one route”', 'o', 1)],
                                           6: [('✓', 'probe − lens +0.062', 'f', 0)], 7: [('✓', 'MLP − attn +0.040', 'f', 0), ('', '“signal too weak”', 'o', 1)]}),
]
# arrows: (row index from, col, row index to)  struck / superseded cell -> the cell that overturned or replaced it
ARROWS = [(4, 1, 7, 'o'), (3, 7, 7, 's'), (5, 5, 8, 's')]

# ---------------------------------------------------------------- 3) N2 (before v77 159 -> v78 160)
N2 = dict(
 title='What the small samples got right, and what the full cohort changed — step by step',
 ask='for each step with small-sample evidence, did the full cohort confirm, refine or overturn it?',
 so='the small samples got the title effect and the lens null right; the full cohort moved the key layer, explained the name-part gap and overturned the middle-layer A−B gap, and each change came with a method lesson.',
 tag=('desc', 'summary; numbers from slides 176, 177'),
)
N2ROWS = [
 ('S1', 'title effect', 'true title helps: +9.3 pp (Stage 7.3, 50 papers) → +5.18 pp (Stage 8, 200 new papers)', '≈ 0.44 title-specific at L62 (Stage 10, 9,108 papers)', 'c', ''),
 ('S1', 'recognised vs not', 'recognised gain more in the middle layers, L48 +0.19 (Stage 7.2, 20 pairs); Stage 8 A−B rests on a few pairs', '+0.207 only at the output; ≈ 0 at L24–L40 (Stage 10)', 'o', '②'),
 ('S1', 'citations', 'low − high inconclusive (Stages 1–9)', 'monotonic, ρ = 0.451 (Stage 10)', 's', ''),
 ('S5', 'key layer', 'L56, chosen after repeated looks (Stages 4–8)', 'read L24–L50, by L52: put back 0.995 (Stage 11); the name is written at L57–L61', 's', '① ③ ⑤'),
 ('S6', 'lenses', 'J-Lens adds nothing: +0.002 (Stage 7.4), −1.38 pp (Stage 8); lens fit ≠ author rank (Stage 3)', 'Jacobian lenses read name shape, not the paper (Stage 10); author-prompt lens ≤ 0 (Stage 12)', 'c', '④'),
 ('S6', 'lens stability', 'split-half one split; Stage 9 only Fit A', 'three Jacobian lenses fitted on different text agree; stability rests on Fit A only', 'm', ''),
 ('S7', 'which part of the name', 'A > B only with the correct prefix, +0.097 (Stage 6); gap on the rest of the name, +0.021 (Stage 7.1)', 'initial first: first token ≈ 0.1 vs later ≈ 0.45; full given name about equal (Stage 10)', 's', ''),
]
N2LESSONS = [
 ('①', 'Single-paper leverage', 'one paper = <b>71%</b> of the Stage 4 L56 mean → full cohort'),
 ('②', 'Tail-driven contrasts', 'Stage 8 A−B disappears after removing 10 of 100 pairs (<b>−0.4 pp</b>) → locked rules first'),
 ('③', 'Repeated layer picking', 'L56 inspected repeatedly, then made primary → all layers reported'),
 ('④', 'Lens fit ≠ author rank', 'KL fidelity and author ranking disagree → full-vocabulary ranks'),
 ('⑤', 'Endpoint changed to L56', 'the locked 7-layer integral was switched to L56 before scoring; <span class="ul">who and why remain open</span>'),
]

# ---------------------------------------------------------------- 4) backup: timeline + evidence cards
TL = dict(
 title='How we got here: Stage 1 → 13 (the only chronological view)',
 ask='in what order were the tests run, and what did each phase hand on to the next?',
 so='the small samples set the questions and the method lessons; from Stage 10 on, the full cohort, interventions and locked rules answered them, step by step.',
 tag=('desc', 'chronology; details on slides 5, 176, 177'),
)
TL_TOP = [
 ('Stage 1–2', 'pilot design', 'groups fixed before any model reading (A 4,110); one model, prompt and rank score', None),
 ('Stage 3', 'two lenses', 'lower KL but worse top 10: lens fit ≠ author rank', 'm'),
 ('Stage 4–5', '20–50 papers', 'one paper = 71% of the L56 mean; title +1.17 at L56', 'm'),
 ('Stage 6–7.1', 'which token, 20 pairs', 'A > B only with the correct prefix (+0.097); gap on the rest of the name', 's'),
 ('Stage 7.2–7.4', 'pilot 50 papers', 'A−B peak L48 +0.19; true title +9.3 pp; J-Lens +0.002', 'c'),
 ('Stage 8', '200 new papers', 'title +5.18 pp; A−B −0.4 pp without the top 10; L56 made primary', 'o'),
 ('Stage 9', 'lens stability', 'only Fit A fitted: stability untested', 'm'),
]
TL_BOT = [
 ('What changed', 'design (slide 5)', 'all 9,108 papers, every author and token, all layers, full-vocabulary ranks, within-bin comparison, five false titles', None),
 ('Stage 10', 'readout, 9,108 papers', '+0.207 only at the output; title ≈ 0.44 at L62; names readable only late', None),
 ('Stage 11', 'put back / take away', 'read by L52: R(L52) 0.995; loss ≤ 0.05 from L52 (1,186 papers)', None),
 ('Stage 12', 'positions, priors', 'names 0.841 at L52; name prior ≈ 19%; author-prompt lens ≤ 0', None),
 ('Stage 13', 'middle layers', 'ceiling cos 0.9976 at L4; “:” 4.7×; facts subspace swap 0.004', None),
 ('Later locked tests', 'after Stage 13', 'made-up title 0.751; exposure ρ 276; probe − lens +0.062; late MLPs +0.040', None),
]
TL_TOPCHIP = {'Stage 7.2–7.4': ['c', 'o'], 'Stage 8': ['c', 'o', 'm']}

CARDS = [
 dict(step=1, title='E-S1 · Recognised but not said: a large exposure gap, not just guessable names',
      tags=[('settled', 'settled (group gap)'), ('solid', 'locked after the data were seen: only ρ > 1')],
      ask='is “recognised but not said” real, and is it more than easy names?',
      rows=[('Group comparison at the output (recognised − not, within citation bins)', '+0.207', '[0.195, 0.220]', '9,108 papers', '42, 153'),
            ('Exposure threshold: half-way points, recognise vs write', '40 vs 11,038 citations; ρ 276', '[203, 390]', '9,108 papers', '25, 135'),
            ('Name prior vs the true-title gap', '+0.047 vs +0.247 (≈ 19%)', '[0.031, 0.062]', 'full cohort', '98, 135'),
            ('Papers with no author written (R0)', '+0.199 vs +0.207', '—', 'R0 3,423 vs 2,151', '5, 27')],
      earlier=[('m', 'Stage 1: groups fixed before any model reading (A 4,110); strict pass 25.5% in the 0–2-citation bin'),
               ('c', 'Stage 5 → 7.3 → 8: the true title helps: +1.17 [0.53, 1.84] → +9.3 pp [4.8, 14.0] → +5.18 pp [2.93, 7.48]; ≈ 0.44 at L62 (slide 177)'),
               ('o', 'Stage 7.2 / 8: “recognised papers gain more” (L48 +0.19, 20 pairs) rests on a few pairs (−0.4 pp without the top 10) → a late-only gap')],
      ruled=['guessable names: about 19% of the gap', 'partly written papers driving it: R0 gives the same shape',
             'multiple-choice success from name plausibility: true list looks most real in 0.26 of papers, chance 0.25'],
      notshow=['the size 276× (only ρ > 1 is confirmed)', 'that a pass is stored knowledge (strict pass 25.5% in the 0–2-citation bin)',
               'what recognition looks like inside the multiple-choice prompt (gap ②)'],
      so='recognised but not said is real, late, and mainly an exposure gap.'),
 dict(step=2, title='E-S2 · L0–L4: the input words decide almost everything',
      tags=[('expl', 'exploratory audit (ceiling)'), ('desc', 'cannot decide identity here')],
      ask='can a test that changes only the question show paper identity?',
      rows=[('Same title under another question', 'cos 0.9976 at L4', '—', 'see slide', '51, 81, 142'),
            ('Retrieval across questions', '1.000 at L4, 0.9999 at L44; never above L4', '—', '9,108 papers', '142, 178'),
            ('A model that knows no papers (BERT)', 'retrieval 1.000 from its first layer', '—', 'see slide', '142, 178'),
            ('Word embedding only (no forward pass)', 'identity index 0.998', '[0.998, 0.999]', 'see slide', '142')],
      earlier=[('o', 'Stage 13 change-the-question test, first read as “supports identity”, overturned by the ceiling audit'),
               ('m', 'Stages 1–12: no test addressed this layer range')],
      ruled=['“the same state across questions = paper identity”'],
      notshow=['anything about meaning vs identity in L0–L4', 'L4 is the literal baseline that later “beyond the words” tests are measured above'],
      so='identical words give identical states; telling meaning from identity needs inputs that differ.'),
 dict(step=3, title='E-S3 · L4–L24: early read-in; “:” follows the question',
      tags=[('desc', 'descriptive (“:” ratio, transfer, layer order)'), ('lsup', 'locked · supported (L8 surname: one test robust, two marginal)')],
      ask='what is read before the main title-reading phase?',
      rows=[('“:” new question vs new paper', '0.443 vs 0.094 at L4 (4.7×); 2.2× at L48', '—', '9,108 papers', '53, 54, 142'),
            ('Probe transfer at “:”', '0.24–0.41', '—', 'see slide', '51, 144'),
            ('L8 surname test, beyond a topic partner', '+0.046', '[0.035, 0.056]', '6,048 new papers', '85, 145'),
            ('Probe at the title, recognised vs not (L24)', '+0.052', '—', 'see slide', '97, 145')],
      earlier=[('c', 'Stage 11 probe at the title token: 0.05 → 0.08, paper-specific (other-paper controls ≈ 0)'),
               ('c', 'Stage 13 paraphrase and patchscope: meaning beyond the words from L8; first author from L8, year from L40'),
               ('o', 'format layer “fixed at L56” (locked): distorted by cutting the attention sink → not pinned down')],
      ruled=['the surname simply appearing in the title (source check ≈ 0)', 'only the field’s common surnames (topic test)'],
      notshow=['at which layer the answer format is fixed', 'that the L8 exception beats a good text baseline (about half is topic, 0.44)'],
      so='the question is read at “:”; the title is encoded beyond its words from L8, with one small locked surname exception.'),
 dict(step=4, title='E-S4 · L24–L40: what is read is meaning and specific words, not paper identity',
      tags=[('lnot', 'locked · not supported (identity, general form)'), ('lsup', 'one small locked exception (from step S3)')],
      ask='is what the model reads from the title this exact paper, or its meaning?',
      rows=[('Made-up title with the same meaning: share recovered φ', '0.751', '[0.723, 0.778]', '566 papers', '76, 77, 146'),
            ('Real-title extra R̄', '+0.106', '[+0.094, +0.118]', '566 papers', '76, 78, 146'),
            ('Rare vs common words blacked out', '0.162 vs 0.027', '—', 'see slide', '84, 147'),
            ('Variance split: identity beyond the text', '≈ 0', '—', 'see slide', '83, 147')],
      earlier=[('m', 'Stages 1–9: no small-sample test separated meaning from identity'),
               ('c', 'this step splits the Stage 10 title effect (≈ 0.44 at L62) into meaning and specific words')],
      ruled=['paper identity as a general code (overturned)', 'literal word overlap',
             'supporting: paper-facts subspace swap 0.004 vs whole 0.932 (slide 105); random words 0.374 vs synonyms 0.087 of S = 0.328 (slide 75)'],
      notshow=['that the extra is purely wording: made-up titles are a little more likely to the model (+0.12 log-prob)',
               'rare/common swaps replace 3.4 vs 2.1 words; common words are frequency-matched, not synonyms'],
      so='meaning carries about 75%; the rest sits on rare, specific words, not on recognising the paper.'),
 dict(step=5, title='E-S5 · L40–L52: delivered to the names over several layers in parallel; read by L52',
      tags=[('settled', 'settled (put back ⇄ take away)'), ('lsup', 'locked · supported (edge blocking, single-layer sweep)')],
      ask='when is the title read, and by which route does it reach the names?',
      rows=[('Put back: true-title states copied into the false-title run', 'R(L48) 0.821; R(L52) 0.995', 'L52 [0.990, 1.001]', '1,186 papers, 5 false titles', '46, 48, 148'),
            ('Take away: block the title from a layer on', 'loss ≤ 0.05 from L52', '—', '1,186 papers', '45, 148'),
            ('Position by position, names only', '0.176 (L40) → 0.605 (L48) → 0.835 (L52)', '—', '600 papers', '99, 149'),
            ('Windowed edge blocking, name ← title', 'L48–51 +0.0112', '[+0.0084, +0.0138]', '600 papers', '100, 149')],
      earlier=[('m', 'Stages 4–8 took L56 as the key layer after repeated looks → refined: the title is read by L52'),
               ('c', 'Stage 10 readout: readable only in the last layers; the interventions time the reading itself')],
      ruled=['a lucky false title: R(L52) 0.994–0.997 for all five', '“recognised papers are read earlier”: recognition changes size, not timing',
             '“one route, one layer” (overturned): any single-layer cut ≤ 1.25% (slide 109); half-way L45, steepest step L47→L48 +0.26'],
      notshow=['“fully read” is a description', 'a single-layer cut is only a lower bound', 'route tests use a 600-paper subsample',
               'group ratios need their denominators shown'],
      so='the title is read and delivered to the name positions by L52, through several layers in parallel.'),
 dict(step=6, title='E-S6 · L48–L56: held at the names, but not as words',
      tags=[('lsup', 'locked · supported (same-scale test)'), ('desc', 'correlational; small effect')],
      ask='once the information has arrived, is the author already there, and in what form?',
      rows=[('Lens fitted on author prompts, target − control', '−0.058 at L48 (≤ 0 at L24–L56)', '—', 'see slide', '98, 150'),
            ('Same scale: probe − lens on the same name tokens', 'L40 +0.021; L48 +0.062', '[0.008, 0.034]; [0.041, 0.081]', '4,654 papers, 9,137 tokens', '103, 150'),
            ('What the L52–L56 MLPs carry', 'whole 0.158–0.275 vs name directions 0.022–0.042', '—', '600 papers', '101, 152'),
            ('Author-direction injection', '2.5% → 9.7% correct surnames', '—', 'see slide', '110, 152')],
      earlier=[('m', 'Stage 3: lens fit ≠ author rank (lower KL, worse top 10)'),
               ('c', 'Stage 7.4 / 8: J-Lens adds nothing over Vanilla (+0.002 [−0.008, +0.012]; −1.38 pp)'),
               ('m', 'Stage 9: only Fit A fitted, so lens stability is untested'),
               ('c', 'Stage 10: Jacobian lenses read name shape (top 10 15–18% at L48), not paper knowledge')],
      ruled=['an earlier shelf before the names: faint traces only, 60 of 672 cells, uncorrected (slides 106, 165)', 'one clean author direction: no component above 7%'],
      notshow=['that the model holds the author without using it: the injection works mainly as a write channel',
               'why the lens is negative while the probe is positive at L48', 'causal use of the probed information'],
      so='the author information is linearly readable at the names, spread out, as paper information rather than ready-made names.'),
 dict(step=7, title='E-S7 · L56–L63: the late MLPs write the name; recall stalls at writing',
      tags=[('settled', 'settled (mean ablation)'), ('lsup', 'locked (strengthening, first initial, reversal; late suppression just past the bound)')],
      ask='who writes the name, and where do recognised-but-unsaid papers fail?',
      rows=[('L57–L61 mean ablation, MLP − attention', '+0.040 (each MLP layer removes 11–14%)', '[0.036, 0.045]', '600 papers', '127, 153'),
            ('Strengthening the arrived signal', '2.5% → 2.8%: does not help', '—', 'see slide', '128, 155'),
            ('Giving the first initial (recognised papers)', '4.0% → 15.2%; A − B +0.085', '[0.047, 0.124]', '600 A + 600 B papers', '34, 154'),
            ('Late suppression (rise after L56, then fall)', '12.8% vs 9.1%: about 1 in 8 papers', '—', 'see slide', '129, 155')],
      earlier=[('s', 'Stage 6: A > B only with the correct prefix (L62 +0.097 [0.028, 0.163], 20 pairs)'),
               ('s', 'Stage 7.1: “the gap sits on the rest of the name” (+0.021 [+0.002, +0.039]) → initials vs full given names'),
               ('c', 'Stage 10: the gap builds over the last dozen layers, steepest at L57–L61; surname first token +0.68, initial +0.13')],
      ruled=['“the signal is too weak” (overturned)', 'the reversal curse: −0.032 [−0.047, −0.016]', 'made-up names as confused neighbours',
             'co-author help as memory of this paper: title-specific +0.012 [−0.001, 0.025]'],
      notshow=['which MLP units write the name', 'whether the late MLPs hold this paper’s author (gap ①, no direct test)',
               'late suppression is only a clue (just past the bound)', 'one model only'],
      so='read early, said late: the bottleneck is the late writing step, not reading.'),
]
