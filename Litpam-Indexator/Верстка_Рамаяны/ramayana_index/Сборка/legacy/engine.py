import json,re,collections,itertools
P=json.load(open('/tmp/b2/toks.json')); mk=json.load(open('/tmp/b2/mkloc.json'))
B=json.load(open('/tmp/b2/base0.json')); E=B['entries']; SURF=B['surf']
def nz(s): return re.sub(r'[^а-яёa-z̀-ͯ]','',s.lower().replace('\xad','').replace('ё','е'))
END=set(['','а','я','ы','и','е','у','ю','о','ь','й','ой','ей','ою','ею','ом','ем','ам','ям','ах','ях','ами','ями','ов','ев','ью','ия','ии','ию','ие','ье','ья','ьи','ьей','ией','ий','ый','ая','ое','ые','ого','его','ому','ему','ым','им','ую','юю','ых','их','ыми','ими','яя','ее'])
END_SHORT=set(['','а','ы','и','е','у','ой','ою','ам','ами','ах','я','ю','ей','ом','ем','ям','ями','ях'])
def stemw(w):
    w=nz(w); s=w
    for _ in range(2):
        if len(s)>3 and s[-1] in 'аяыиеуюоьй': s=s[:-1]
    return w,s
COMMONCAP={'рыбы','рак','смерть','шила','торана','рикша','грихи'}
EXACTW={'виная','каша','рак','рыбы'}
class W:
    def __init__(s,word):
        s.raw=word; s.full,s.st=stemw(word); s.cap=word[:1].isupper()
    def m(s,tok):
        n=tok['n']
        tc=tok['t'].lstrip('„«“(…[‘').lstrip()[:1].isupper()
        if s.cap and not tc: return False
        if (not s.cap) and tc and not tok.get('ls'): return False
        if s.full in COMMONCAP and s.cap and tok.get('ls'): return False
        if s.full in EXACTW: return n==s.full
        if n==s.full: return True
        for st in (s.st, s.full[:-1] if len(s.full)>4 and s.full[-1] in 'яа' else None):
            if not st or not n.startswith(st) or len(st)<2: continue
            if n[len(st):] in (END_SHORT if len(st)<=3 else END): return True
        return False
REMOVE={'бытие','вера','ветер','время','высшее','долг','духи','качества','матери','мудрец','небытие','предание','призраки','учения','планета','вина','боги','разум','судьба','певец, певцы','собрание','советник, советники','сандалии','барабан','тамбурин','гетеры','отшельник, отшельники','подвижник, подвижники','раковина','чаша','дыхание','династия','лотосоокий, лотосоокая'}
def alts(term, level2=False):
    t=re.sub(r'[_=]\d+','',term); t=re.sub(r'\(\?\)','',t)
    out=set()
    # parentheses lists like "царь (владыка, бык) тридцатки богов"
    m=re.match(r'^(\S+) \(([^)]*)\)(.*)$',t)
    if m and ',' in m.group(2):
        for h in [m.group(1)]+[x.strip() for x in m.group(2).split(',')]:
            out.add((h+m.group(3)).strip())
        t2=None
    t=re.sub(r'\([^)]*\)|\[[^\]]*\]','',t)
    parts=re.split(r',\s*или\s+|\s+или\s+',t)
    for p in parts:
        for k,q in enumerate(re.split(r',\s*',p)):
            q=q.strip(' ,.«»')
            if not q: continue
            if k>0 and len(q.split())==1 and q[:1].islower(): continue   # 'Хаяширас, стрела' -> drop 'стрела'
            out.add(q)
    return out
pats=[]  # (words tuple, l1, l2 or None, src)
for l1,e in E.items():
    if l1 in REMOVE: continue
    for a in alts(l1): pats.append((tuple(a.split()),l1,None))
    for l2 in e['l2']:
        for a in alts(l2,True): pats.append((tuple(a.split()),l1,l2))
for k,c in SURF.items():
    l1,term=k.split('|||')
    if l1 in REMOVE: continue
    l2=None if term==l1 else term
    lastst=[stemw(a.split()[-1])[1] for a in alts(term)]
    for s in c:
        ws=s.split()
        if not ws: continue
        if term[:1].isupper() and ws[0][:1].islower() and len(ws)==1: continue
        # trim to the word that contains one of the alt last stems
        altkeys=set(tuple(stemw(x)[1] for x in a.split()) for a in alts(term))
        for j in range(len(ws),0,-1):
            if any(nz(ws[j-1]).startswith(ls) for ls in lastst):
                cand=tuple(ws[:j])
                if len(cand)>=2 or tuple(stemw(x)[1] for x in cand) in altkeys: pats.append((cand,l1,l2))
                break
# dedupe by normalized key
seen=set(); PATS=[]
for ws,l1,l2 in pats:
    ws=tuple(w.strip('„“«»…—-') for w in ws if w.strip('„“«»…—-'))
    if not ws: continue
    key=(tuple(stemw(w)[1]+('^' if w[:1].isupper() else '') for w in ws),l1,l2)
    if key in seen: continue
    seen.add(key); PATS.append(([W(w) for w in ws],l1,l2))
for p in P.values():
    prev=None
    for t in p['toks']:
        t['ls']= prev is None or abs(t['y']-prev)>3
        prev=t['y']
first=collections.defaultdict(list)
for p in PATS: first[p[0][0].st[:2]].append(p)
print('patterns',len(PATS))
def matches_at(toks,i):
    res=[]
    n=toks[i]['n']
    for p in first.get(n[:2],[]):
        ws=p[0]
        if len(ws)==1:
            if ws[0].m(toks[i]): res.append((1,p))
            continue
        j=i; ok=True
        for k,w in enumerate(ws):
            if j>=len(toks): ok=False;break
            if w.m(toks[j]): j+=1; continue
            # allow one filler token
            if k>0 and j+1<len(toks) and w.m(toks[j+1]) and toks[j]['n'] in ('рода','царя','великого','великой','славного','могучего','мудрого'):
                j+=2; continue
            ok=False;break
        if ok: res.append((j-i,p))
    return res
# prior markers by location
prior=collections.defaultdict(list)
for x in mk:
    if x['loc']: prior[tuple(x['loc'])].append(tuple(t[2:] for t in x['topic']))
occ=[]
for p in sorted(P,key=int):
    toks=P[p]['toks']; i=0; pg=int(p)
    while i<len(toks):
        ms=matches_at(toks,i)
        if not ms: i+=1; continue
        L=max(m[0] for m in ms)
        cands=sorted(set((m[1][1],m[1][2]) for m in ms if m[0]==L))
        pr=[t for k in range(i,i+L) for t in prior.get((pg,k),[])]
        occ.append({'p':pg,'i':i,'L':L,'text':' '.join(t['t'] for t in toks[i:i+L]),'cands':cands,'prior':pr})
        i+=L
json.dump(occ,open('/tmp/b2/occ.json','w'),ensure_ascii=False)
print('occurrences',len(occ))
print(collections.Counter(P[str(o['p'])]['sec'] for o in occ))
print('ambiguous',sum(1 for o in occ if len(o['cands'])>1))
