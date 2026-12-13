import json, re
WORD=re.compile(r"[А-Яа-яЁё][А-Яа-яЁёA-Za-z̀-ͯ]*(?:-[А-Яа-яЁё]+)*")
VOW='аяоеёиыуюйьэ'
def norm(s): return s.replace('ё','е').replace('Ё','Е')
def stem(w):
    w=norm(w.lower())
    if len(w)<=3: return w, True   # short: exact-ish
    s=w
    k=0
    while s and s[-1] in VOW and k<2 and len(s)>3:
        s=s[:-1]; k+=1
    return s, False
def word_match(tok_l, w):
    """tok_l lowercase normalised token; w heading word"""
    st,short=stem(w)
    if short:
        wl=norm(w.lower())
        return tok_l==wl or (tok_l.startswith(wl[:-1] if len(wl)>2 and wl[-1] in VOW else wl) and len(tok_l)-len(wl)<=3 and len(tok_l)>=len(wl)-1)
    return tok_l.startswith(st) and len(tok_l)-len(st)<=5
def load_book(B):
    pg=json.load(open(f'/tmp/chk/pages{B}.json'))
    pages={int(k):v for k,v in pg['pages'].items()}
    toc=pg['toc']
    def find(t): return [x[2] for x in toc if x[1]==t][0]
    tr_start=[x[2] for x in toc if x[0]==3][0]
    app=find('Приложения')
    lit=find('Список литературы')
    idx=find('Указатель имен эпических и мифологических персонажей')
    gl=find('Словарь имен и географических названий')
    notes=find('Примечания')
    zones={}
    for p in pages:
        if p<tr_start: z='front'
        elif p<app: z='перевод'
        elif p<notes: z='статья'
        elif p<gl: z='примечания'
        elif p<lit: z='словарь'
        elif p<idx: z='литература'
        else: z='указатели'
        zones[p]=z
    return pages,zones,toc
def tokens(text):
    out=[]
    for m in WORD.finditer(text):
        t=m.group(0)
        out.append((t,norm(t.lower()),m.start()))
    return out
def phrase_variants(e):
    """heading variants for an index entry"""
    txt=e['text']
    if e['see'] and not e['see']['also']:
        txt=txt.split(' см. ')[0]
    head=txt
    vs=[]
    if e['level']==1:
        if e['index']=='флора':
            h=re.split(r'\s+[—–]\s+',head)[0]
            par=re.findall(r'\(([^)]*)\)',h)
            base=re.sub(r'\([^)]*\)','',h).strip()
            vs.append(base)
            for p in par:
                p=re.sub(r'иное название|иначе|или','',p)
                vs+= [x.strip() for x in re.split(r',',p) if x.strip()]
        else:
            ital=e.get('ital') or ''
            h=ital if ital else head.split(',')[0]
            # "X, или Y"
            m=re.match(r'^(.*?),\s*или\s+([^,(]+)',head)
            if m: vs+= [m.group(1),m.group(2)]
            par=re.findall(r'\(([^)]*)\)',head)
            base=re.sub(r'\([^)]*\)','',h).strip().rstrip(',')
            vs.append(base)
            for p in par:
                vs+= [x.strip() for x in p.split(',') if x.strip() and len(x.strip())>2]
    else:
        t=re.sub(r'\([^)]*\)','',head).strip()
        m=re.match(r'^(.*?),\s*или\s+(.+)$',t)
        if m: vs+=[m.group(1),m.group(2)]
        vs.append(t)
        par=re.findall(r'\(([^)]*)\)',head)
        for p in par: vs+= [x.strip() for x in p.split(',') if len(x.strip())>2]
    # strip quotes
    vs2=[]
    for v in vs:
        vs2.append(v)
        for x in re.split(r',\s*(?:или\s+)?|\s+или\s+',v):
            if x.strip(): vs2.append(x.strip())
    vs=[re.sub(r'[«»"]','',v).strip() for v in vs2]
    if any(v.startswith('помазание на царство') for v in vs): vs.append('помазание')  # п. 29.10
    vs=[v for v in dict.fromkeys(vs) if v and not v.startswith('в том числе')]
    return vs
STOP={'и','в','на','с','о','к','по','из','от','для','или','а','же','не','том','числе'}
def find_phrase(toks, phrase, need_cap=False, window=3):
    ws=[w for w in WORD.findall(phrase) if norm(w.lower()) not in STOP]
    if not ws: return []
    hits=[]
    n=len(toks)
    for i,(t,tl,pos) in enumerate(toks):
        if not word_match(tl,ws[0]): continue
        if need_cap and ws[0][0].isupper() and not t[0].isupper(): continue
        j=i; ok=True
        for w in ws[1:]:
            found=False
            for k in range(j+1,min(n,j+1+window)):
                if word_match(toks[k][1],w): j=k; found=True; break
            if not found: ok=False; break
        if ok: hits.append((i,j))
    return hits
