import re,sys
sys.path.insert(0,'/home/zhang.zhiqi2/jlens_work/38_v78')
import numcheck as N
t=open('/home/zhang.zhiqi2/jlens_work/script_stage1_13_v71.md').read()
segs=re.split(r'(?m)^(?=## )',t)
REF=re.compile(r'(第 ?)(\d{1,3}(?:[、，,–-] ?\d{1,3})*)( ?页)|(\b[Ss]lides? |\bs\. ?)(\d{1,3}(?:\s*(?:[,–-]|and)\s*\d{1,3})*)')
def norm(s): return re.sub(r'[\d\s]+',' ',re.sub(r'[^\w]+',' ',s)).strip().lower()
found=nf=0; out=[]
for sg in segs:
    h=sg.split('\n',1)[0]; m=re.match(r'## P(\d+)',h)
    p=int(m.group(1)) if m else None
    i=sg.find('**备查')
    if i<0: continue
    b=sg[i:]
    for r in REF.finditer(b):
        ctx=b[max(0,r.start()-40):r.start()]
        if '【' in ctx[-40:] : pass
        c=norm(ctx)[-25:]
        hit=None
        if p:
            for q in [p]:
                x=N.TX[q]; nx=norm(x)
                # search the raw deck text for the context words followed by a ref
                for dm in re.finditer(r'(\b[Ss]lides? |\bs\. )(\d{1,3}(?:\s*(?:–|,|and)\s*\d{1,3})*)',x):
                    dc=norm(x[max(0,dm.start()-60):dm.start()])
                    if c and dc.endswith(c[-18:]): hit=(q,dm.group(0)); break
        if hit: found+=1
        else: nf+=1
        out.append((h[:30],r.group(0),ctx[-40:].replace('\n',' '),hit))
print(found,nf)
for o in out: print(o)
