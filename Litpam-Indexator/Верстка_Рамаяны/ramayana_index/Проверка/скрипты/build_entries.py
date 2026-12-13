import json, re, sys
BOOK=sys.argv[1]
it=json.load(open(f'/tmp/chk/idxlines{BOOK}.json'))
order=['имен','геогр','предм','флора']
cur='имен'
seen=set()
entries=[]  # dict(index, level, head, annot, text, pages:[(p,bold)], see, src_page)
logical=[]  # logical lines
for name,pno,ls in it:
    if (pno) in seen: continue
    seen.add(pno)
    for L in ls:
        txt=''.join(s[0] for s in L['spans']).strip()
        if L['y']<40: continue  # running head
        if not txt: continue
        sz=L['spans'][0][2]
        if txt.isupper() and len(txt)>3:
            if 'ГЕОГРАФ' in txt: cur='геогр'
            elif 'ПРЕДМЕТ' in txt: cur='предм'
            elif 'ФЛОР' in txt: cur='флора'
            elif 'ИМЕН' in txt: cur='имен'
            continue
        if sz<9 and not re.fullmatch(r'[\d,–— ]+',txt):
            continue  # footnote
        if re.fullmatch(r'\d',txt): continue  # footnote mark
        if txt.startswith('примечаниях и приложениях') or 'Во всех указателях' in txt: continue
        base=48 if L['col']==0 else 248
        off=round(L['x'])-base
        if off<=3: kind='E'
        elif 14<=off<=20: kind='S'
        elif 30<=off<=36: kind='C1'
        elif 37<=off<=44: kind='C2'
        else: kind='?'
        logical.append(dict(index=cur,page=pno,kind=kind,off=off,spans=L['spans'],txt=txt))
# merge continuations
recs=[]
for L in logical:
    if L['kind'] in ('C1','C2','?') and recs:
        recs[-1]['spans']+= [[' ', 'x', 0]] + L['spans']
        recs[-1]['cont']+=1
    else:
        recs.append(dict(index=L['index'],level=1 if L['kind']=='E' else 2,spans=list(L['spans']),page=L['page'],cont=0))
PG=re.compile(r'(\d+)(?:\s*[–—-]\s*(\d+))?')
out=[]
parent=None
for r in recs:
    # rebuild text with bold markers on digits
    full=''; boldmask=[]
    for t,f,s in r['spans']:
        full+=t; boldmask+= [('Bold' in f)]*len(t)
    full_s=full
    # hyphenated line breaks in text: '- ' joins
    # split tail of pages: find the maximal suffix consisting of page tokens, commas, spaces
    seealso=None
    sa=re.search(r'\.?\s*См\. также (.+)$',full)
    if sa:
        seealso=sa.group(1).strip(); full=full[:sa.start()]
    m=re.search(r'(\s*\d+(?:\s*[–—]\s*\d+)?(?:(?:\s*,\s*|\s+)\d+(?:\s*[–—]\s*\d+)?)*\s*,?)\s*$',full)
    pages=[]; head_part=full
    if m and not re.search(r'см\.',full[m.start()-6:m.start()] if m.start()>6 else ''):
        head_part=full[:m.start()]
        for pm in PG.finditer(full,m.start()):
            a=int(pm.group(1)); b=int(pm.group(2)) if pm.group(2) else None
            bold=boldmask[pm.start(1)]
            pages.append(dict(a=a,b=b,bold=bold,raw=pm.group(0)))
    head_part=re.sub(r'\s+',' ',head_part).strip()
    # italic headword
    ital=''.join(t for t,f,s in r['spans'] if 'Italic' in f or (r['level']==1 and 'Bold' in f and not re.search(r'\d',t) and t.strip()))
    see=None
    sm=re.search(r'\bсм\. (также )?(.+)$',head_part)
    if sm:
        see=dict(also=bool(sm.group(1)),target=sm.group(2).strip())
    if seealso: see=dict(also=True,target=seealso)
    o=dict(index=r['index'],level=r['level'],text=head_part,ital=re.sub(r'\s+',' ',ital).strip(),pages=pages,see=see,idxpage=r['page'])
    if r['level']==1: parent=o
    else: o['parent']=parent['text'] if parent else None
    out.append(o)
json.dump(out,open(f'/tmp/chk/entries{BOOK}.json','w'),ensure_ascii=False,indent=0)
from collections import Counter
print(BOOK,len(out),Counter((o['index'],o['level']) for o in out))
print('unknown-offset lines',sum(1 for L in logical if L['kind']=='?'))
for L in logical:
    if L['kind']=='?': print('  ?',L['page'],L['off'],L['txt'][:60])
