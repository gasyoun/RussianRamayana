import sys,re,json,bisect
b=sys.argv[1]; mk=json.load(open(sys.argv[2]))
pages=open(f'/tmp/w/{b}.txt').read().split('\f')
def norm(s):
    s=s.replace('\xad','').replace('\xa0',' ')
    s=re.sub(r'[^\wа-яёА-ЯЁ]+','',s.lower())
    return s
# strip header line per page
starts=[];big=''
for p in pages:
    ls=p.split('\n')
    starts.append(len(big))
    big+=norm('\n'.join(ls[1:]) if len(ls)>1 else p)
cache={}
ok=0
for x in mk:
    a=norm(x['after'])[:30]; bb=norm(x['before'])[-30:]
    key=bb+a
    pos=-1
    for k in (bb[-20:]+a[:20], a[:30], bb[-30:]):
        if len(k)<12: continue
        hits=[m.start() for m in re.finditer(re.escape(k),big)]
        if len(hits)==1: pos=hits[0]+ (len(bb[-20:]) if k==bb[-20:]+a[:20] else (0 if k==a[:30] else 30)); break
        if len(hits)>1 and pos==-1: pos=-2
    if pos>=0:
        x['page']=bisect.bisect_right(starts,pos); ok+=1
    else: x['page']=None
json.dump(mk,open(sys.argv[3],'w'),ensure_ascii=False)
print(ok,len(mk))
