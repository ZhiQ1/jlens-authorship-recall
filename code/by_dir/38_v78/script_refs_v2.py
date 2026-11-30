import re,sys,html
sys.path.insert(0,'/home/zhang.zhiqi2/jlens_work/38_v78')
import numcheck as N, eras as E
t=open('/home/zhang.zhiqi2/jlens_work/script_stage1_13_v71.md').read()
t2=re.sub(r'data:[^"]{100,}','',open('/home/zhang.zhiqi2/jlens_work/34_v75/deck_v77.html').read())
S=re.findall(r'<section class="slide[^"]*"[^>]*>.*?</section>',t2,re.S)
def title(i):
    s=S[i-1]; h=re.search(r'<h2[^>]*>(.*?)</h2>',s,re.S)
    if h: return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',h.group(1)))).strip()[:45]
    return N.TX[i][:45]
segs=re.split(r'(?m)^(?=## )',t)
REF=re.compile(r'(第 ?)(\d{1,3}(?:[、，,–-] ?\d{1,3})*)( ?页)|(\b[Ss]lides? |\bs\. ?)(\d{1,3}(?:\s*(?:[,–-]|and)\s*\d{1,3})*)')
DREF=re.compile(r'(\b[Ss]lides? |\bs\. )(\d{1,3}(?:\s*(?:–|,|and)\s*\d{1,3})*)')
def norm(s): return re.sub(r'[\d\s]+',' ',re.sub(r'[^\w]+',' ',s)).strip().lower()
rows=[]
for si,sg in enumerate(segs):
    h=sg.split('\n',1)[0]; m=re.match(r'## P(\d+)',h); p=int(m.group(1)) if m else None
    i=sg.find('**备查')
    if i<0: continue
    b=sg[i:]
    notes=[(x.start(),x.end()) for x in re.finditer(r'【.*?】',b,re.S)]
    drefs=[(dm.group(0),norm(N.TX[p][max(0,dm.start()-60):dm.start()])) for dm in DREF.finditer(N.TX[p])] if p else []
    for r in REF.finditer(b):
        innote=any(a<=r.start()<e for a,e in notes)
        ctx=b[max(0,r.start()-45):r.start()].replace('\n',' ')
        c=norm(ctx)[-18:]
        hit=next((d for d,dc in drefs if c and dc.endswith(c)),None)
        rows.append(dict(seg=si,head=h[:12],p=p,off=i+r.start(),old=r.group(0),ctx=ctx,hit=hit,innote=innote,
                         nums=[int(x) for x in re.findall(r'\d+',r.group(2) or r.group(5))]))
import json
json.dump(rows,open('/home/zhang.zhiqi2/jlens_work/38_v78/script_refs_raw.json','w'),ensure_ascii=False)
for k,r in enumerate(rows):
    if r['hit'] or r['innote']: continue
    cands=[]
    for e,f in E.ERAS.items():
        cands.append(e+':'+','.join(str(f(n)) for n in r['nums']))
    print(k,r['head'],'|',r['old'],'|',r['ctx'][-45:],'|',' '.join(cands))
