import json,re
def nz(s): return re.sub(r'[^а-яё]','',s.lower().replace('ё','е'))
END=['ами','ями','ого','его','ому','ему','ыми','ими','ою','ею','ой','ей','ом','ем','ам','ям','ах','ях','ов','ев','ью','ия','ии','ию','ие','ья','ьи','ий','ый','ая','ое','ые','ых','их','ым','им','ую','а','я','ы','и','е','у','ю','о','ь','й']
def ustem(w):
    for e in END:
        if w.endswith(e) and len(w)-len(e)>=3: return w[:-len(e)]
    return w
D={}
for b in ('b1','b2'):
    for k,v in json.load(open(f'/tmp/{b}/dkb.json')).items(): D.setdefault(k,v)
C={}
for b in ('b1','b2'):
    for x in json.load(open(f'/tmp/{b}/cand_all.json')):
        if x['mid']+x['ls']>0: C.setdefault(x['k'].rstrip('ь'),{})[b]=x['mid']+x['ls']
rows=[]
for k,v in D.items():
    names=[p for p in re.split(r',\s*или\s+|\s+или\s+|,\s*',k) if p]
    occ={}
    for n in names:
        for b,c in C.get(ustem(nz(n)).rstrip('ь'),{}).items(): occ[b]=occ.get(b,0)+c
    rows.append((k,v['sec'],v['ann'],v['ref'],occ))
json.dump(rows,open('/tmp/s3/dictrows.json','w'),ensure_ascii=False)
print(len(rows),sum(1 for r in rows if r[4]))
print('\n'.join(f"{k}|{s}|{a[:70]}|{ref or ''}|{o.get('b1',0)}/{o.get('b2',0)}" for k,s,a,ref,o in rows if o))
