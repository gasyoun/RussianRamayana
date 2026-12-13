import json, sys, re
sys.path.insert(0,'/tmp/chk/scr')
from common import *
B=sys.argv[1]
pages,zones,toc=load_book(B)
E=json.load(open(f'/tmp/chk/entries{B}.json'))
ptoks={p:tokens(t) for p,t in pages.items()}
res=[]
parent=None
for e in E:
    if e['level']==1: parent=e
    vs=phrase_variants(e)
    pvs=phrase_variants(parent) if (e['level']==2 and parent) else []
    for pg in e['pages']:
        a=pg['a']; b=pg['b'] or pg['a']
        for p in range(a,b+1):
            z=zones.get(p,'?')
            st='NOT_FOUND'; ctx=''
            toks=ptoks.get(p,[])
            for v in vs:
                h=find_phrase(toks,v,need_cap=(e['index'] in('имен','геогр') and v[:1].isupper()))
                if h:
                    st='FOUND'; i=h[0][0]; pos=toks[i][2]; ctx=pages[p][max(0,pos-60):pos+80].replace('\n',' '); break
            if st=='NOT_FOUND' and e['level']==2:
                for v in pvs:
                    h=find_phrase(toks,v)
                    if h:
                        st='PARENT_ONLY'; i=h[0][0]; pos=toks[i][2]; ctx=pages[p][max(0,pos-60):pos+80].replace('\n',' '); break
            if st=='NOT_FOUND':
                # case-insensitive fallback
                for v in vs:
                    h=find_phrase(toks,v)
                    if h: st='FOUND_LOWERCASE'; i=h[0][0]; pos=toks[i][2]; ctx=pages[p][max(0,pos-60):pos+80].replace('\n',' '); break
            res.append(dict(index=e['index'],level=e['level'],entry=e['text'],parent=parent['text'] if e['level']==2 else '',page=p,bold=pg['bold'],range=pg['raw'].strip().rstrip(','),zone=z,status=st,variants=' | '.join(vs),ctx=ctx))
json.dump(res,open(f'/tmp/chk/reverse{B}.json','w'),ensure_ascii=False)
from collections import Counter
print(B,len(res),Counter(r['status'] for r in res))
print(Counter((r['index'],r['status']) for r in res))
