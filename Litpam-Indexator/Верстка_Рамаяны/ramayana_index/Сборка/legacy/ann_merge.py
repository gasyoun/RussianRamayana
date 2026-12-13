import json,re
exec(open('/tmp/s/ann_manual.py').read()); exec(open('/tmp/s2/ann_manual2.py').read())
M2.update({'Калинди, река':'одно из названий реки Ямуны'})
a=json.load(open('/tmp/b2/ann_auto.json')); ff=json.load(open('/tmp/b2/ff_ann.json'))
out={}; src={}
for k,(v,s) in a.items():
    sec,h=k.split('|||')
    if h in M2: out[h]=M2[h]; src[h]=(s+', отредактировано') if s else 'составлено'
    elif h in M: out[h]=M[h]; src[h]=(s+', отредактировано') if s else 'составлено'
    elif sec=='Флора и фауна': out[h]=ff.get(h) or 'животное'; src[h]='Флора и фауна отдельно.xlsx'
    else: out[h]=v; src[h]=s
print('empty',[h for h,v in out.items() if not v])
json.dump(out,open('/tmp/b2/annotations_all.json','w'),ensure_ascii=False); json.dump(src,open('/tmp/b2/annotations_src.json','w'),ensure_ascii=False)
