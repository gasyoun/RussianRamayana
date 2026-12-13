# Собирает вердикты прошлых прогонов и готовит к разбору только новые спорные места
import json, glob, sys
sys.path.insert(0,'/tmp/chk/scr')
def jl(pat):
    o={}
    for f in glob.glob(pat):
        for l in open(f):
            if l.strip():
                try: x=json.loads(l); o[x['id']]=x
                except: pass
    return o
RUNS=sys.argv[1:]  # e.g. /tmp/chk_old /tmp/chk_r2
rev={}; ext={}; mis={}
for R in RUNS:
    jin={o['id']:o for o in json.load(open(f'{R}/judge_in.json'))}
    out=jl(f'{R}/agent/judge_out*.jsonl'); out.update(jl(f'{R}/agent/judge2_out.jsonl'))
    try: out.update(json.load(open(f'{R}/judge_reuse.json')))
    except FileNotFoundError: pass
    for i,o in jin.items():
        if out.get(i): rev[(o['book'],o['entry'],o['parent'],o['page'])]=out[i]
    X=json.load(open(f'{R}/forward_extras.json'))
    eo={}
    for k,v in jl(f'{R}/agent/extras*_out*.jsonl').items(): eo[int(k[1:])]=v
    try:
        for k,v in json.load(open(f'{R}/extras_reuse.json')).items(): eo[int(k)]=v
    except FileNotFoundError: pass
    for i,x in enumerate(X):
        if eo.get(i): ext[(x['book'],x['page'],x['entry'])]=eo[i]
    FR=json.load(open(f'{R}/forward_rows.json'))
    for k,v in jl(f'{R}/agent/judge2_out.jsonl').items():
        if k.startswith('M'):
            r=FR[int(k[1:])]; mis[(r['book'],r['page'],r['heading'],r['sub'],r['quote'])]=v
# reverse
new=json.load(open('/tmp/chk/judge_in.json'))
reuse={};todo=[]
for o in new:
    k=(o['book'],o['entry'],o['parent'],o['page'])
    if k in rev: reuse[o['id']]=dict(rev[k],id=o['id'])
    else: todo.append(o)
json.dump(reuse,open('/tmp/chk/judge_reuse.json','w'),ensure_ascii=False)
with open('/tmp/chk/agent/judge2_batch.txt','w') as f:
    for o in todo:
        f.write(f"ID {o['id']} | книга {o['book']} | указатель: {o['index']} | уровень {o['level']} | строка: «{o['entry']}» | родитель: «{o['parent']}» | стр. {o['page']} ({o['zone']}) | файл: /tmp/chk/agent/pages/{o['book']}_{o['page']}.txt | соседние стр.: {o['adj']}\n")
print('reverse suspects',len(new),'reused',len(reuse),'new',len(todo))
# extras
X=json.load(open('/tmp/chk/forward_extras.json'))
er={};et=[]
for i,x in enumerate(X):
    k=(x['book'],x['page'],x['entry'])
    if k in ext: er[str(i)]=ext[k]
    else: et.append((i,x))
json.dump(er,open('/tmp/chk/extras_reuse.json','w'),ensure_ascii=False)
with open('/tmp/chk/agent/extras2_batch.txt','w') as f:
    for i,x in et:
        f.write(f"ID X{i} | книга {x['book']} | стр. {x['page']} ({x['zone']}) | указатель: {x['index']} | статья: «{x['texts']}» | файл: /tmp/chk/agent/pages/{x['book']}_{x['page']}.txt\n")
print('extras',len(X),'reused',len(er),'new',len(et))
# misses
FR=json.load(open('/tmp/chk/forward_rows.json'))
mr={};mt=[]
for i,r in enumerate(FR):
    if r['result']=='HIT' or not r['certain']: continue
    k=(r['book'],r['page'],r['heading'],r['sub'],r['quote'])
    if k in mis: mr[f'M{i}']=dict(mis[k],id=f'M{i}')
    else: mt.append((i,r))
json.dump(mr,open('/tmp/chk/miss_reuse.json','w'),ensure_ascii=False)
with open('/tmp/chk/agent/miss_batch.txt','w') as f:
    for i,r in mt:
        f.write(f"ID M{i} | книга {r['book']} | стр. {r['page']} | указатель: {r['index']} | разметка: «{r['heading']}» {('/ '+r['sub']) if r['sub'] else ''} | цитата: «{r['quote']}» | статья указателя: «{r['matched']}» | файл: /tmp/chk/agent/pages/{r['book']}_{r['page']}.txt\n")
print('certain misses reused',len(mr),'new',len(mt))
