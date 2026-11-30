"""Every numeric token in the v78 additions must appear in deck v77 slide text or a story-figure source (numcheck.py)."""
import re, sys
sys.path.insert(0, '/home/zhang.zhiqi2/jlens_work/38_v78')
import numcheck as N, content_v78 as C
ALL = ' '.join(N.TX.values()) + ' ' + ' '.join(N.FIG.values())
ALLn = ALL.replace('−', '-')
texts = []
for k, v in C.STRIPS.items(): texts.append(('strip %d' % k, re.sub(r'slide \d+', '', v)))
for lab, sub, cells in C.ROWS:
    for col, items in cells.items():
        for it in items: texts.append(('N1 ' + lab, it[1]))
for r in C.N2ROWS: texts += [('N2', r[2]), ('N2', r[3])]
for q, h, t in C.N2LESSONS: texts.append(('N2 lesson', t))
for x in C.TL_TOP + C.TL_BOT: texts.append(('TL ' + x[0], x[2] + ' ' + x[1]))
for c in C.CARDS:
    nm = c['title'][:4]
    for r in c['rows']: texts.append((nm, ' '.join(r[:4])))
    for k, x in c['earlier']: texts.append((nm + ' earlier', re.sub(r'slide \d+', '', x)))
    for x in c['ruled'] + c['notshow']: texts.append((nm, re.sub(r'slides? \d+(, \d+)*', '', x)))
    texts.append((nm, c['so']))
bad = 0
for where, t in texts:
    t2 = re.sub(r'Stages? \d+(\.\d)?(–\d+(\.\d)?)?', '', t)
    t2 = re.sub(r'\b[LS]\d+\b', '', t2)
    for tok in re.findall(r'[−+]?\d[\d,]*(?:\.\d+)?%?', t2):
        tk = tok.rstrip(',')
        if tk in ('1', '2', '3', '4', '5', '0', '10', '100', '7', '6'): continue
        if tk not in ALL and tk.replace('−', '-') not in ALLn:
            print('NOT FOUND', where, '|', tk, '|', t[:90]); bad += 1
print('tokens not found:', bad)
