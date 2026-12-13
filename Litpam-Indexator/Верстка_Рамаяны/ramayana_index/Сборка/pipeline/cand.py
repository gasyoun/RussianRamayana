import json,re,collections,sys,pymorphy3
B=sys.argv[1]; P=json.load(open(f'/tmp/{B}/toks.json'))
M=pymorphy3.MorphAnalyzer()
def nz(s): return re.sub(r'[^а-яё]','',s.lower().replace('\xad','').replace('ё','е'))
END=['ами','ями','ого','его','ому','ему','ыми','ими','ою','ею','ой','ей','ом','ем','ам','ям','ах','ях','ов','ев','ью','ия','ии','ию','ие','ья','ьи','ий','ый','ая','ое','ые','ых','их','ым','им','ую','а','я','ы','и','е','у','ю','о','ь','й']
def ustem(w):
    for e in END:
        if w.endswith(e) and len(w)-len(e)>=3: return w[:-len(e)]
    return w
G=collections.defaultdict(lambda:{'forms':collections.Counter(),'mid':0,'ls':0,'low':0,'pages':set(),'known':None,'pos':None,'lem':None})
for p in sorted(P,key=int):
    if P[p]['sec']!='tr': continue
    prev=None; prevt=''
    for t in P[p]['toks']:
        ls= prev is None or abs(t['y']-prev)>3; prev=t['y']
        raw=t['t'].strip('„«“”"(…[‘’)]!?.,;:—-'); n=nz(raw)
        ss= prevt.rstrip('»“”")').endswith(('.','!','?','…'))
        prevt=t['t']
        if len(n)<2 or t.get('it'): continue
        cap=raw[:1].isupper()
        pr=M.parse(n)[0]; known=M.word_is_known(n)
        key=pr.normal_form if known else ustem(n)
        g=G[key]; g['forms'][raw if cap else n]+=1; g['pages'].add(int(p)); g['known']=known; g['pos']=str(pr.tag.POS); g['lem']=pr.normal_form
        if not cap: g['low']+=1
        elif ls or ss: g['ls']+=1
        else: g['mid']+=1
out=[]
for k,g in G.items():
    out.append({'k':k,'forms':dict(g['forms'].most_common(6)),'n':sum(g['forms'].values()),'mid':g['mid'],'ls':g['ls'],'low':g['low'],'known':g['known'],'pos':g['pos'],'p1':min(g['pages'])})
json.dump(out,open(f'/tmp/{B}/cand_all.json','w'),ensure_ascii=False)
A=[o for o in out if o['mid']>0 or (not o['known'] and o['ls']>0)]
S=[o for o in out if not o['known'] and o['mid']==0 and o['ls']==0]
print(len(out),'proper-like',len(A),'unknown-lower',len(S))
