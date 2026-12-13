import pymupdf, json, re, sys
from collections import defaultdict
BOOK=sys.argv[1]
d=pymupdf.open(f'/tmp/chk/book{BOOK}.pdf')
toc=d.get_toc()
idx_titles=['Указатель имен эпических и мифологических персонажей','Указатель географических названий','Предметно-терминологический указатель','Аннотированный указатель флоры и фауны']
short={'Указатель имен эпических и мифологических персонажей':'имен','Указатель географических названий':'геогр','Предметно-терминологический указатель':'предм','Аннотированный указатель флоры и фауны':'флора'}
starts=[(t[1],t[2]) for t in toc if t[1] in idx_titles]
end=[t[2] for t in toc if t[1]=='Содержание'][0]
ranges=[]
for i,(n,s) in enumerate(starts):
    e=starts[i+1][1] if i+1<len(starts) else end
    ranges.append((short[n],s,e))  # pages s..e-1 (maybe shared at boundary)
print(ranges,file=sys.stderr)
# collect lines per page with spans
def page_lines(pno):
    p=d[pno-1]; W=p.rect.width
    out=[]
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            sp=[(s['text'],s['font'],s['size']) for s in l['spans'] if s['text']!='']
            if not sp: continue
            out.append(dict(x=l['bbox'][0],y=l['bbox'][1],x1=l['bbox'][2],spans=sp,col=0 if l['bbox'][0]<W/2-10 else 1))
    return out
raw=[]
for name,s,e in ranges:
    for pno in range(s,e+1):
        for L in page_lines(pno):
            raw.append((name,pno,L))
# figure out which index each line belongs to: a page can contain the end of one and start of the next (title line in caps)
items=[]
for name,s,e in ranges:
    for pno in range(s,min(e+1,end)):
        ls=page_lines(pno)
        ls.sort(key=lambda L:(L['col'],L['y']))
        items.append((name,pno,ls))
json.dump([(n,p,ls) for n,p,ls in items],open(f'/tmp/chk/idxlines{BOOK}.json','w'),ensure_ascii=False)
