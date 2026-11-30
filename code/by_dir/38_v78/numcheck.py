import re,html,glob,sys
t=open('/home/zhang.zhiqi2/jlens_work/34_v75/deck_v77.html').read()
t=re.sub(r'data:[a-z/+]+;base64,[A-Za-z0-9+/=]+','',t)
S=re.findall(r'<section class="slide[^"]*"[^>]*>.*?</section>',t,re.S)
def txt(s): 
    s=re.sub(r'<svg class="tx".*?</svg>',' ',s,flags=re.S)
    return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s)))
TX={i+1:txt(s) for i,s in enumerate(S)}
FIG={}
import os
order=[l.split()[1] for l in open('/home/zhang.zhiqi2/jlens_work/31_figures/deck16x9/ORDER.txt') if l.strip()]
for k,f in enumerate(order):
    sv=open('/home/zhang.zhiqi2/jlens_work/31_figures/deck16x9/'+f[:-4]+'.svg').read()
    FIG[133+k]=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',sv)))
def find(q):
    a=[i for i,x in TX.items() if q in x]; b=[i for i,x in FIG.items() if q in x]
    return a,b
if __name__=='__main__':
    for q in sys.argv[1:]:
        a,b=find(q); print(repr(q),'deck:',a[:15],'fig:',b[:15])
