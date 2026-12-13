import json, sys, re
sys.path.insert(0,'/tmp/chk/scr')
from common import *
out=[]
for B in ['I','II']:
    pages,zones,toc=load_book(B)
    ptoks={p:tokens(t) for p,t in pages.items()}
    r=json.load(open(f'/tmp/chk/reverse{B}.json'))
    for k,x in enumerate(r):
        if x['status'] not in('NOT_FOUND','PARENT_ONLY'): continue
        p=x['page']; t=pages[p]
        # loose: any significant word prefix (first 5 letters or len-2)
        words=[w for v in x['variants'].split(' | ') for w in WORD.findall(v) if norm(w.lower()) not in STOP and len(w)>2]
        words=list(dict.fromkeys(words))
        snips=[]
        tl=norm(t).lower()
        for w in words:
            wl=norm(w.lower()); pre=wl[:max(3,min(5,len(wl)-2))]
            for m in re.finditer(r'(?<![а-я])'+re.escape(pre),tl):
                s=t[max(0,m.start()-70):m.start()+70].replace('\n',' ').replace('\t',' ')
                snips.append(re.sub(r'\s+',' ',s))
                if len(snips)>=3: break
            if len(snips)>=3: break
        adj=[]
        if x['status']=='NOT_FOUND':
            vs=x['variants'].split(' | ')
            for q in (p-1,p+1):
                if q in ptoks and any(find_phrase(ptoks[q],v) for v in vs): adj.append(q)
        out.append(dict(id=f'{B}-{k}',book=B,**{kk:x[kk] for kk in ('index','level','entry','parent','page','zone','status','bold')},adj=adj,snips=snips))
json.dump(out,open('/tmp/chk/judge_in.json','w'),ensure_ascii=False,indent=0)
with open('/tmp/chk/judge_in.txt','w') as f:
    for o in out:
        f.write(f"{o['id']} {o['index']} p{o['page']} {o['zone']} {o['status']} adj={o['adj']} [{o['entry'][:45]}] <{o['parent'][:25]}>\n")
        for s in o['snips']: f.write('    • '+s+'\n')
print(len(out))
