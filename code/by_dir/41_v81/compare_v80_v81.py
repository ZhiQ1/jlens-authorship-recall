"""page-by-page compare: live v80 (= 40_v80/deck_v80.html, sha-verified) vs deck_v81.html"""
import re, json
A = open('/home/zhang.zhiqi2/jlens_work/40_v80/deck_v80.html', encoding='utf-8').read()
B = open('/home/zhang.zhiqi2/jlens_work/41_v81/deck_v81.html', encoding='utf-8').read()
sa = re.findall(r'<section class="slide[^"]*"[^>]*>.*?</section>', A, flags=re.S)
sb = re.findall(r'<section class="slide[^"]*"[^>]*>.*?</section>', B, flags=re.S)
REN = {int(k): v for k, v in json.load(open('/home/zhang.zhiqi2/jlens_work/41_v81/renumber_map_v80_v81.json'))['v80_to_v81'].items()}
same = notes = digits = other = 0; rep = []
for n in range(1, len(sa) + 1):
    a, b = sa[n - 1], sb[REN[n] - 1]
    b0 = re.sub(r'<div[^>]*data-v81="update"[^>]*>.*?</div>(?=<span class="pg">|</section>|<div class="soln")', '', b, flags=re.S)
    b0 = re.sub(r'^(<section class="slide[^"]*?)"', r'\1"', b0)
    a0 = re.sub(r'^(<section class="slide[^"]*?) on"', r'\1"', a); b0 = re.sub(r'^(<section class="slide[^"]*?) on"', r'\1"', b0)
    if a0 == b0 and a == b: same += 1; continue
    kind = []
    if b0 != b: kind.append('note'); notes += 1
    if a0 != b0:
        if re.sub(r'\d+', '#', a0) == re.sub(r'\d+', '#', b0): kind.append('digits'); digits += 1
        else: kind.append('OTHER'); other += 1
    rep.append((n, REN[n], kind))
print('identical', same, 'with notes', notes, 'digit-only', digits, 'OTHER', other)
for r in rep: print(r)
