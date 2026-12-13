import json,re,openpyxl
exec(open('/tmp/s2/build.py').read().split("if __name__=='__main__':")[0])
# словарь
D={}
for ln in open('/tmp/b2/dict.txt'):
    m=re.match(r'\[Приложения\]\s*(.+?)\s*\(([^)]*)\)\s*—\s*(.*)',ln.strip())
    if not m: continue
    names,_,d=m.groups()
    for nm in re.split(r',\s*или\s+|\s+или\s+|,\s*',names): D.setdefault(skey(nm.strip()),[]).append(d)
def short(d):
    d=re.sub(r'\([^)]*\)','',d); d=re.sub(r'\s+',' ',d).strip()
    s=re.split(r';|\.(?:\s|$)',d.replace('\xad',''))[0]
    parts=[p.strip() for p in s.split(',')]
    out=parts[0]
    for p in parts[1:]:
        if len(out)+len(p)<45: out+=', '+p
        else: break
    return out.strip(' ,.')
# примечания: текст страниц 312-383
import pymupdf
bk=pymupdf.open('/tmp/b2/II.pdf')
NOTES=re.sub(r'[\s\xa0]+',' ',re.sub(r'[\xad­]\s*','',' '.join(bk[p-1].get_text() for p in range(490,590))))
def from_notes(h):
    w=re.sub(r',.*|\(.*','',h).strip()
    if len(w)<3: return None
    st=re.escape(w[:max(3,len(w)-1)])
    m=re.search(r'(?<![а-яё])'+st+r'[а-яё]*\s*(?:\([^)]{1,60}\)\s*)?—\s*([^.;]{5,160})',NOTES,re.I)
    if m: return short(m.group(1)),'Примечания'
    return None
res={}
for s in SECS:
    for k,blk in NL[s]:
        if blk[0][0]!=1: continue
        h=blk[0][1]; l1=blk[0][3]; b=re.sub(r'_\d+$','',l1)
        key=skey(re.sub(r',\s.*','',h)) if s!='Флора и фауна' else None
        a=None; src=''
        cand=[skey(h),skey(re.sub(r',.*','',h)),skey(b),skey(re.sub(r'\s*\(.*','',h))]
        if s!='Флора и фауна':
            for c in cand:
                if c in D:
                    note=set(re.findall(r'[а-яё]{4,}',h.split(',',1)[1].lower())) if ',' in h else set()
                    best=max(D[c],key=lambda d:sum(1 for w in note if w[:5] in d.lower()))
                    a=short(best); src='Словарь'; break
            if not a:
                r=from_notes(h)
                if r: a,src=r
        res[(s,h)]=(a,src)
miss=[k for k,v in res.items() if not v[0]]
print(len(res),'missing',len(miss))
json.dump({f'{s}|||{h}':v for (s,h),v in res.items()},open('/tmp/b2/ann_auto.json','w'),ensure_ascii=False)
for k,v in list(res.items())[:40]: print(k[1],'|',v)
print([k[1] for k in miss])
