import json,re,collections,unicodedata
A=json.load(open('/tmp/b2/assigned.json'))
B=json.load(open('/tmp/b2/base0.json')); E=B['entries']
src=open('/tmp/s2/assign.py').read()
ns={}
exec(src[src.index('MERGE='):src.index('def canon')],ns)
MERGE,DISPLAY=ns['MERGE'],ns['DISPLAY']
APP=490   # с этой страницы — приложения (жирный)
SECS=['Имена','География','Предметный','Флора и фауна']
TITLE={'Имена':'Указатель имен эпических и мифологических персонажей','География':'Указатель географических названий',
       'Предметный':'Предметно-терминологический указатель','Флора и фауна':'Указатель флоры и фауны'}
def secof(l1):
    if l1.endswith(', река'): return 'География'
    if l1 in E: return E[l1]['sec']
    for k,v in MERGE.items():
        t=v[0] if isinstance(v,tuple) else v
        if t==l1 and k in E: return E[k]['sec']
    b=re.sub(r'_\d+$','',l1)
    for k in E:
        if re.sub(r'_\d+$','',k)==b: return E[k]['sec']
    return 'Предметный'
def clean(s): return re.sub(r'[=_]\d+','',s).strip()
def head(l1): return DISPLAY.get(l1,clean(l1))
def skey(s):
    s=unicodedata.normalize('NFD',s.lower().replace('ё','е'))
    s=''.join(c for c in s if not unicodedata.combining(c))
    s=re.sub(r'[«»„“"()\[\]]','',s)
    return re.sub(r'[^а-яa-z0-9 ,]','',s)

def build(recs):
    """recs: iterable of (l1,l2,page) -> {sec:{l1:{'main':set,'l2':{name:set}}}}"""
    D={s:collections.defaultdict(lambda:{'main':set(),'l2':collections.defaultdict(set)}) for s in SECS}
    for l1,l2,p in recs:
        e=D[secof(l1)][l1]
        if l2: e['l2'][l2].add(p)
        else: e['main'].add(p)
    return D
def ranges(pages):
    ps=sorted(pages); out=[]; i=0
    while i<len(ps):
        j=i
        while j+1<len(ps) and ps[j+1]==ps[j]+1 and (ps[j+1]>=APP)==(ps[i]>=APP): j+=1
        out.append((ps[i],ps[j])); i=j+1
    return out

new=[(r['ent'][0],r['ent'][1],r['p']) for r in A if r['inc']]
ND=build(new)
FLAGP=collections.defaultdict(set)   # (l1,l2)->pages with flagged decisions
for r in A:
    if r['inc'] and r['flag']: FLAGP[(r['ent'][0],r['ent'][1])].add(r['p'])

CONTAINER={'оружие','заклинание','риши','варны','веды','обитель','раса'}
def lines(D):
    """-> {sec:[(sortkey, kind, text, pages, l1, l2)]} kind: 1 / 2 / see"""
    out={}
    for s in SECS:
        items=[]; seeto=collections.defaultdict(set)
        heads=set(skey(head(l1)) for l1 in D[s])
        for l1,e in D[s].items():
            h=head(l1)
            blk=[(1,h,e['main'],l1,None)]
            for l2 in sorted(e['l2'],key=lambda x:skey(clean(x))):
                if re.match(r'(равн|подобн)',l2): continue
                if ',' in h and skey(clean(l2)) in skey(h.split(',',1)[1]): continue
                blk.append((2,clean(l2),e['l2'][l2],l1,l2))
                n2=clean(l2)
                if l1 not in CONTAINER and skey(n2) not in heads and skey(h)[:5] not in skey(n2):
                    seeto[n2].add(re.sub(r',.*','',h))
            items.append((skey(h),blk))
        for n2,tg in seeto.items():
            items.append((skey(n2),[('see',n2,'; '.join(sorted(tg,key=skey)),None,None)]))
        items.sort(key=lambda x:x[0])
        out[s]=items
    return out
NL=lines(ND)
json.dump({s:[[k,[list(map(lambda v: sorted(v) if isinstance(v,set) else v,b)) for b in blk]] for k,blk in NL[s]] for s in SECS},
          open('/tmp/b2/new_index.json','w'),ensure_ascii=False)
for s in SECS:
    n1=sum(1 for k,b in NL[s] if b[0][0]==1); n2=sum(len(b)-1 for k,b in NL[s] if b[0][0]==1); ns_=sum(1 for k,b in NL[s] if b[0][0]=='see')
    print(s,'статей',n1,'подстатей',n2,'см.',ns_)

def fmt(pages,flags=set()):
    return ', '.join((f'{a}' if a==b else f'{a}–{b}')+('*' if a>=APP else '') for a,b in ranges(pages))
if __name__=='__main__':
    with open('/tmp/b2/new_index.txt','w') as f:
        for s in SECS:
            f.write('\n## '+TITLE[s]+'\n')
            for k,blk in NL[s]:
                for kind,t,p,l1,l2 in blk:
                    if kind=='see': f.write(f'{t}  см. {p}\n')
                    elif kind==1: f.write(f'{t}  {fmt(p)}\n')
                    else: f.write(f'    {t}  {fmt(p)}\n')
