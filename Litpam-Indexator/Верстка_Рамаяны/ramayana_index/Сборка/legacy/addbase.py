import json,re
B=json.load(open('/tmp/b1/base0.json')); E=B['entries']
for k in list(E):
    E[k]['cnt']=0
def b(k): return re.sub(r'_\d+$','',k).split(',')[0].split(' (')[0].strip().lower()
eng=open('/tmp/s2/engine.py').read(); REMOVE=eval(re.search(r'REMOVE\s*=\s*(\{[^}]*\})',eng).group(1))
l2s=set()
for k,e in E.items():
    for l in e['l2']:
        for a in re.split(r',\s*или\s+|\s+или\s+',re.sub(r'[=_]\d+','',l)): l2s.add(a.strip().lower())
alln=set()
for k in E:
    for a in re.split(r',\s*или\s+|\s+или\s+|,\s*',re.sub(r'_\d+','',k)): alln.add(a.split(' (')[0].strip().lower())
have={b(k) for k in E}|alln
add={}; SEE=[]
FN={'Имена':'old_names','География':'old_geo','Предметный':'old_subj','Флора и фауна':'old_ff'}
for s,f in FN.items():
    for ln in open(f'/tmp/b2/{f}.txt'):
        m=re.match(r'\[#IndexStyles%3a#Level1\]\s*(.*)',ln.strip())
        if not m: continue
        name=re.split(r'\s{2,}',m.group(1).replace('**',''),maxsplit=1)[0].strip()
        name=re.sub(r'(\S)\s+или\s+',r'\1, или ',name).replace(',,',',')
        if ' см. ' in name:
            ep,tg=[x.strip() for x in name.split(' см. ',1)]
            tk=[k for k in E if b(k)==b(tg)]
            if tk and b(ep) not in have and ep.lower() not in l2s and ep[:1].isupper():
                E[tk[0]]['l2'].setdefault(ep,0); l2s.add(ep.lower()); SEE.append((ep,tk[0]))
            continue
        name=name.split(' — ')[0].strip(' —')
        if not name or b(name) in have or name.lower() in l2s or name in REMOVE: continue
        add[name]=s; have.add(b(name))
GEO=r'\b(гора|горы|горный|река|реки|город|столица|страна|страны|царство|лес|озеро|область|народ|племя|обитель|роща|море|океан)\b'
FF=r'\b(дерево|растение|трава|птица|животное|змея|рыба|цветок|кустарник)\b'
for ln in open('/tmp/b2/dict.txt'):
    m=re.match(r'\[Приложения\]\s*([^(—]+?)\s*\(([^)]*)\)\s*—\s*(.*)',ln.strip())
    if not m: continue
    name,lat,d=m.groups()
    nms=[x.strip() for x in re.split(r',\s*или\s+|\s+или\s+',name.strip()) if x.strip()]
    if any(b(x) in have or x.lower() in l2s for x in nms): continue
    nm=nms[0]; first=' '.join(d.split()[:6])
    s='География' if re.search(GEO,first) else 'Флора и фауна' if re.search(FF,first) else ('Имена' if nm[:1].isupper() else 'Предметный')
    add[name.strip()]=s; have.add(b(nm))
import openpyxl
ws=openpyxl.load_workbook('/tmp/mb/ff.xlsx').active
for r in ws.iter_rows(min_row=2,values_only=True):
    n=r[0]
    if not n or b(n) in have or n.startswith('сома') or n in ('алоэ','ветра','сандал','нимба'): continue
    add[n]='Флора и фауна'; have.add(b(n))
for n,s in add.items(): E[n]={'sec':s,'l2':{},'cnt':0,'added':2}
json.dump(B,open('/tmp/b2/base0.json','w'),ensure_ascii=False)
print(len(E),len(add)); print(add); print('see->l2',SEE)
