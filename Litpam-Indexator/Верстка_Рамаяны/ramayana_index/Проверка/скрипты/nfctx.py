import json, sys, re
sys.path.insert(0,'/tmp/chk/scr')
from common import *
for B in ['I','II']:
    pages,zones,toc=load_book(B)
    r=json.load(open(f'/tmp/chk/reverse{B}.json'))
    for x in r:
        if x['status']!='NOT_FOUND': continue
        t=norm(pages[x['page']])
        words=[w for v in x['variants'].split(' | ') for w in WORD.findall(v) if len(w)>3]
        snips=[]
        for w in dict.fromkeys(words):
            pre=norm(w.lower())[:max(4,len(w)-3)]
            for m in re.finditer(re.escape(pre),t.lower()):
                snips.append(t[max(0,m.start()-50):m.start()+60].replace('\n',' '))
                if len(snips)>=2: break
        print(f"{B} {x['page']} [{x['entry'][:40]}] -> ", ' || '.join(snips[:2]) if snips else '---')
