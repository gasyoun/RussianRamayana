import json, sys, re, glob
sys.path.insert(0,'/tmp/chk/scr')
from common import *
def key(s): return norm(re.sub(r'[«»"\[\]]','',s)).lower().strip()
maps={}
for B in ['I','II']:
    E=json.load(open(f'/tmp/chk/entries{B}.json'))
    ent={}  # key -> dict(pages,index,entries)
    alias={}
    parent=None
    def pages_of(e):
        s=set()
        for p in e['pages']:
            for q in range(p['a'],(p['b'] or p['a'])+1): s.add(q)
        return s
    for e in E:
        if e['level']==1:
            parent=e
            heads=phrase_variants(e)
            k=key(heads[-1] if False else (e['ital'] or e['text'].split(',')[0]).split(',')[0])
            k=key(re.sub(r'\([^)]*\)','',k)).strip()
            ent.setdefault(k,dict(pages=set(),index=set(),texts=[]))
            ent[k]['pages']|=pages_of(e); ent[k]['index'].add(e['index']); ent[k]['texts'].append(e['text'])
            for h in heads: alias.setdefault(key(h),k)
            if e['see'] and not e['see']['also']:
                tgt=key(e['see']['target'].split(',')[0])
                alias[k]=tgt
            cur=k
        else:
            ent[cur]['pages']|=pages_of(e)
            for h in phrase_variants(e): alias.setdefault(key(h),cur)
    # resolve see-chains
    maps[B]=(ent,alias)
rows=[]
for f in sorted(glob.glob('/tmp/chk/agent/fwd_out*.jsonl')):
    for line in open(f):
        line=line.strip()
        if not line: continue
        try: o=json.loads(line)
        except: continue
        B=o.get('book'); ent,alias=maps[B]
        h=o.get('heading','')
        new=h.startswith('NEW:')
        hk=key(h[4:] if new else h)
        k=hk if hk in ent else alias.get(hk)
        if k in alias and alias[k]!=k and alias[k] in ent: k=alias[k]
        if k is None and o.get('sub'):
            k=alias.get(key(o['sub']))
        if k is None:
            # stem fallback
            st,_=stem(hk.split()[0]) if hk else ('',0)
            cands=[x for x in ent if x.split()[0].startswith(st) and len(x.split()[0])-len(st)<=3] if len(st)>=4 else []
            if len(cands)==1: k=cands[0]
        if k is None or k not in ent:
            res='NO_ENTRY'
        else:
            res='HIT' if o['page'] in ent[k]['pages'] else 'MISS'
        rows.append(dict(book=B,page=o['page'],index=o.get('index'),heading=h,sub=o.get('sub',''),quote=o.get('quote',''),certain=o.get('certain',True),matched=k or '',result=res))
json.dump(rows,open('/tmp/chk/forward_rows.json','w'),ensure_ascii=False)
from collections import Counter
print(len(rows),Counter(r['result'] for r in rows))
print(Counter((r['result'],r['certain']) for r in rows))
# extras: index pages within sampled pages not marked by agents
sample=json.load(open('/tmp/chk/agent/sample.json'))
marked={(r['book'],r['page'],r['matched']) for r in rows}
extras=[]; total_idx=0
for B,p,z in sample:
    ent,alias=maps[B]
    for k,v in ent.items():
        if p in v['pages']:
            total_idx+=1
            if (B,p,k) not in marked: extras.append(dict(book=B,page=p,zone=z,entry=k,texts=' / '.join(v['texts'])[:120],index='/'.join(sorted(v['index']))))
json.dump(extras,open('/tmp/chk/forward_extras.json','w'),ensure_ascii=False)
print('index entity-pages in sample',total_idx,'not marked by agents',len(extras))
