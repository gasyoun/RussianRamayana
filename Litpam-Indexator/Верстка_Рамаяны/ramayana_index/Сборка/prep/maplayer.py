import json,re,sys
B=sys.argv[1]
P=json.load(open(f'/tmp/{B}/toks.json')); L=json.load(open(f'/tmp/{B}/layer.json'))
def nz(s): return re.sub(r'[^а-яёa-z0-9]','',s.lower().replace('\xad','').replace('ё','е'))
seq=[]
for p in sorted(P,key=int):
    if P[p]['sec']!='notes': continue
    for i,t in enumerate(P[p]['toks']):
        n=nz(t['t'])
        if n: seq.append((p,i,n))
S=[x[2] for x in seq]
found=0;miss=[];pos=0;spans=[]
for k,par in enumerate(L):
    W=[nz(w) for w in re.split(r'[\s  ]+',par['text'].replace('\xad','')) if nz(w)]
    if not W: continue
    # hyphenation in pdf merges tokens; match greedily allowing joined forms
    target=''.join(W)
    def tryat(st):
        acc='';e=st
        while e<len(S) and len(acc)<len(target):
            acc+=S[e]; e+=1
            if not target.startswith(acc): return None
        return e if acc==target else None
    best=None
    for rng in (range(pos,len(S)),range(0,len(S))):
        for st in rng:
            if not W[0].startswith(S[st][:3]) and not S[st].startswith(W[0][:3]): continue
            e=tryat(st)
            if e: best=st; break
        if best is not None: break
    if best is None: miss.append((k,par['text'][:80])); continue
    pos=e
    spans.append((k,seq[best][0],seq[best][1],seq[e-1][0],seq[e-1][1],True))
    found+=1
for k,p0,i0,p1,i1,ok in spans:
    for p in P:
        if P[p]['sec']!='notes': continue
        for i,t in enumerate(P[p]['toks']):
            if (int(p),i)>=(int(p0),i0) and (int(p),i)<=(int(p1),i1): t['par']=k+1
json.dump(P,open(f'/tmp/{B}/toks.json','w'),ensure_ascii=False)
json.dump(spans,open(f'/tmp/{B}/layer_spans.json','w'))
print(B,'found',found,'miss',len(miss),'exact',sum(s[5] for s in spans)); print(miss[:5]); print([s for s in spans if not s[5]][:5])
