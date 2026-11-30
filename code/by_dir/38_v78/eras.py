import re,json
P='/home/zhang.zhiqi2/jlens_work/27_v67/'
def toc(f):
    d={}
    for l in open(P+f):
        m=re.match(r'(\d+)\. (★ )?(.*?)(?:\s+\((v\d+) p(\d+)\))?\s*$',l.strip())
        if m and m.group(5): d[int(m.group(5))]=int(m.group(1))
    return d
m67_68={int(k):v for k,v in json.load(open(P+'renumber_map_v68.json'))['v67_to_v68'].items()}
m70_71=toc('toc_v71.md')
m71_72={int(k):v for k,v in json.load(open(P+'renumber_map_v72.json'))['v71_to_v72'].items()}
m72_73={int(k):v for k,v in json.load(open(P+'renumber_map_v73.json'))['v72_to_v73'].items()}
def c(n,*ms):
    for m in ms:
        if n is None: return None
        n=m.get(n)
    return n
ERAS={'v77':lambda n:n,'v72':lambda n:c(n,m72_73),'v71':lambda n:c(n,m71_72,m72_73),'v70':lambda n:c(n,m70_71,m71_72,m72_73),
      'v67':lambda n:c(n,m67_68,m70_71,m71_72,m72_73)}
