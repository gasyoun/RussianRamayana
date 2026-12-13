import json,re,collections,bisect,statistics
d=json.load(open('/tmp/w/chk_II.json'))
pairs=[]
for o in d:
    reg=[p for p in o['pages'] if p<=454]
    fnd=[p for p in o['found'] if p<=488]
    if not reg or not fnd or len(fnd)>8: continue
    for p in reg:
        c=[f-p for f in fnd if 0<=f-p<=45]
        if len(c)==1: pairs.append((p,c[0]))
pairs.sort()
# bucket by 20 pages
off={}
for b0 in range(0,460,10):
    v=[o for p,o in pairs if b0-10<=p<b0+20]
    if v: off[b0]=statistics.median(v)
print(off)
def mp(p):
    k=max(x for x in off if x<=p) if any(x<=p for x in off) else min(off)
    return p+off[k]
res=[]
tot=collections.Counter()
for o in d:
    reg=[p for p in o['pages'] if p<=454]
    fnd=set(p for p in o['found'] if 7<=p<=488)
    if o['lvl']!=1: continue
    m=[mp(p) for p in reg]
    ok=[p for p in m if any(abs(p-f)<=2 for f in fnd)]
    missing=[f for f in fnd if not any(abs(f-p)<=2 for p in m)]
    tot['listed']+=len(m); tot['ok']+=len(ok); tot['found']+=len(fnd); tot['missing']+=len(missing)
    res.append((o['term'],len(m),len(ok),len(fnd),len(missing)))
print(tot)
res.sort(key=lambda r:-r[4])
for r in res[:30]: print(r)
