"""dump visible text of slides of a deck: slidetext.py DECK n1,n2,..."""
import re, sys, html
t = open(sys.argv[1], encoding='utf-8').read()
ms = re.findall(r'<section class="slide[^"]*"[^>]*>.*?</section>', t, flags=re.S)
for n in [int(x) for x in sys.argv[2].split(',')]:
    s = re.sub(r'<img[^>]*>', '[IMG]', ms[n-1]); s = re.sub(r'<svg.*?</svg>', lambda m: '[SVG:' + ' | '.join(html.unescape(x) for x in re.findall(r'>([^<>]{2,})</text>', m.group(0)))[:3000] + ']', s, flags=re.S)
    s = re.sub(r'<[^>]+>', ' ', s); s = html.unescape(re.sub(r'\s+', ' ', s))
    print(f'===== {n} ({len(ms[n-1])} bytes)\n{s[:6000]}\n')
