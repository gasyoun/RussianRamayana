import json,re,bisect
P=json.load(open('/tmp/b1/toks.json')); mk=json.load(open('/tmp/b1/mk.json'))
def nz(s): return re.sub(r'[^а-яёa-z̀-ͯ]','',s.lower().replace('\xad','').replace('ё','е'))
big='';idx=[]  # char -> (page,tokidx)
starts=[]
for p in sorted(P,key=int):
    for k,t in enumerate(P[p]['toks']):
        starts.append(len(big)); idx.append((int(p),k)); big+=t['n']
ok=0;res=[]
for x in mk:
    a=nz(x['after']); b=nz(x['before'])
    pos=-1
    for kb,ka in ((25,25),(15,20),(0,30),(30,0),(10,12)):
        key=b[len(b)-kb:] if kb else ''
        key2=key+a[:ka]
        if len(key2)<10: continue
        hs=[m.start() for m in re.finditer(re.escape(key2),big)]
        if len(hs)==1: pos=hs[0]+len(key); break
    if pos<0: res.append(None); continue
    i=bisect.bisect_right(starts,pos)-1
    # if pos falls mid-token (marker before word), move to token starting at/after pos
    if starts[i]!=pos and i+1<len(starts) and starts[i+1]-pos<=2: i+=1
    res.append(idx[i]); ok+=1
for x,r in zip(mk,res): x['loc']=r
json.dump(mk,open('/tmp/b1/mkloc.json','w'),ensure_ascii=False)
print(ok,len(mk))
import collections
print(collections.Counter(P[str(r[0])]['sec'] for r in res if r))
