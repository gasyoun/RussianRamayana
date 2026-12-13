import json,re,collections,unicodedata
A=json.load(open(f'/tmp/{B}/assigned3.json')); E=json.load(open(f'/tmp/{B}/E3.json'))
APP={'b1':260,'b2':490}[B]
SECS=['Имена','География','Предметный','Флора и фауна']
TITLE={'Имена':'Указатель имен эпических и мифологических персонажей','География':'Указатель географических названий',
       'Предметный':'Предметно-терминологический указатель','Флора и фауна':'Аннотированный указатель флоры и фауны'}
exec(open('/tmp/s3/ff_vas.py').read())
NOSEE={'Хранитель мира','великий риши','царственный риши','владыка богов','владыка миров','Вечный','Благой','брат Рамы','сын Брахмы','сын Кашьяпы','Праджапати','царь обезьян','Творец','бог смерти','царь птиц','царь богов'}
def skey(s):
    s=unicodedata.normalize('NFD',s.lower().replace('ё','е').replace('й','\x01'))
    s=''.join(c for c in s if not unicodedata.combining(c))
    s=re.sub(r'[«»„“"()\[\]]','',s)
    return re.sub(r'[^а-яa-z0-9 ,\x01]','',s).replace('\x01','и\u04ff')
def ranges(pages):
    ps=sorted(pages); out=[]; i=0
    while i<len(ps):
        j=i
        while j+1<len(ps) and ps[j+1]==ps[j]+1 and (ps[j+1]>=APP)==(ps[i]>=APP): j+=1
        out.append((ps[i],ps[j])); i=j+1
    return out
_ACC=globals().get('ACCENT',False)
if _ACC:
    import sys as _s; _s.path.insert(0,'/tmp/s3'); from accent import accent_head as _ah
else: _ah=lambda x:x
def disp(key):
    e=E[key]; d=e['disp']
    if e['sec']=='Флора и фауна':
        hd,tail=ff_line(key,d); hd=_ah(hd)
        return hd+('\x02'+tail if tail else '')
    d=_ah(d)
    if e.get('ann'): return d+'\t'+e['ann']
    return d
def head(key): return E[key]['disp']
# owners
own=collections.defaultdict(lambda:collections.defaultdict(set))
for r in A:
    if r['inc'] and r.get('owner'): own[r['ent'][0]][r['owner'][0]].add(r['owner'][1])
OWNL2={}
for k,o in own.items():
    if len(o)>=2:
        for ok,surf in o.items():
            s=collections.Counter(surf).most_common(1)[0][0]
            OWNL2[(k,ok)]=f"{re.sub(r' \(.*','',E[k]['disp']).split(',')[0]} {s}"
recs=[]
for r in A:
    if not r['inc']: continue
    k,l2=r['ent']
    if l2 is None and r.get('owner') and (k,r['owner'][0]) in OWNL2: l2=OWNL2[(k,r['owner'][0])]
    recs.append((k,l2,r['p']))
DIRK='направления света, или стороны света (диши)'
HRK='Хранитель мира, или локапала'
def _dir_l2(r):
    c=r.get('ctx','')
    i=c.find('['); w=c[max(0,i-45):i+60].lower()
    return 'слоны направлений (диггаджи)' if ('слон' in w or 'diśāgaj' in w) else 'хранители направлений (локапалы)'
if DIRK in E and HRK in E:
    _hr={(r['p'],r['i']):_dir_l2(r) for r in A if r['inc'] and r['ent'][0]==HRK}
    _pr=[]
    for k,l2,p in recs:
        _pr.append((k,l2,p))
    recs=[]
    _byp=collections.Counter()
    for r in A:
        if not r['inc']: continue
    recs=[]
    for r in A:
        if not r['inc']: continue
        k,l2=r['ent']
        if k==HRK: k,l2=DIRK,_hr[(r['p'],r['i'])]
        elif l2 is None and r.get('owner') and (k,r['owner'][0]) in OWNL2: l2=OWNL2[(k,r['owner'][0])]
        recs.append((k,l2,r['p']))
# «см. также» между указателями (п. 17, 26.8)
XREF={'Направления света, или Направления (диши)':'направления света (предм. указ.)',
      DIRK:'Направления света (указ. имен)'}
FFSEE_N={'коршун':['Джатаюс','Сампати']}  # п. 32: коршуны в поэме — только два персонажа
SEEX={'лук Шивы':'Пинака','Хранитель мира':'направления света, или стороны света','локапала':'направления света, или стороны света'}
ND={s:collections.defaultdict(lambda:{'main':set(),'l2':collections.defaultdict(set)}) for s in SECS}
for k,l2,p in recs:
    e=ND[E[k]['sec']][k]
    if l2: e['l2'][l2].add(p)
    else: e['main'].add(p)
FLAGP={}
def lines(D):
    out={}
    for s in SECS:
        items=[]; seeto=collections.defaultdict(set)
        heads=set(skey(head(k)) for k in D[s])
        for k,e in D[s].items():
            blk=[(1,disp(k),e['main'],k,None)]
            if k in XREF and any(E[x]['disp'].lower().startswith(XREF[k].split(' (')[0].lower()) for s2 in SECS for x in D[s2] if x!=k): blk[0]=(1,disp(k)+'\x03'+XREF[k],e['main'],k,None)
            for l2 in sorted(e['l2'],key=skey):
                if re.match(r'(равн|подобн)',l2): continue
                blk.append((2,l2,e['l2'][l2],k,l2))
                if s=='Имена' and l2 not in NOSEE and skey(l2) not in heads and not (l2[:1].islower() and len(l2.split())==1):
                    seeto[l2].add(head(k).split(',')[0])
            items.append((skey(head(k)),blk))
        if s=='Флора и фауна':
            for a_,bs_ in FFSEE_N.items():
                tg_=[b_ for b_ in bs_ if any(E[k]['disp']==b_ or E[k]['disp'].startswith(b_+',') for k in D.get('Имена',{}))]
                if tg_ and skey(a_) not in heads: seeto[a_].update(tg_)
            for a_,b_ in FFSEE.items():
                tk=[k for k in D[s] if E[k]['disp']==b_ or E[k]['disp'].startswith(b_+',')]
                if tk and skey(a_) not in heads: seeto[a_].add(b_)
        if s=='Предметный':
            for a_,b_ in SEEX.items():
                if skey(b_.split(',')[0]) in heads or any(skey(head(k_)).startswith(skey(b_.split(',')[0])) for k_ in D[s]): seeto[a_].add(b_)
        for n2,tg in seeto.items():
            items.append((skey(n2),[('see',n2,'; '.join(sorted(tg,key=skey)),None,None)]))
        items.sort(key=lambda x:x[0])
        out[s]=items
    return out
NL=lines(ND)
def fmt(pages):
    return ', '.join((f'{a}' if a==b else f'{a}–{b}')+('*' if a>=APP else '') for a,b in ranges(pages))
def dump():
    json.dump({s:[[k,[list(map(lambda v: sorted(v) if isinstance(v,set) else v,b)) for b in blk]] for k,blk in NL[s]] for s in SECS},
          open(f'/tmp/{B}/new_index3.json','w'),ensure_ascii=False)
    with open(f'/tmp/{B}/new_index3.txt','w') as f:
        for s in SECS:
            n1=sum(1 for k,b in NL[s] if b[0][0]==1); n2=sum(len(b)-1 for k,b in NL[s] if b[0][0]==1); ns_=sum(1 for k,b in NL[s] if b[0][0]=='see')
            print(s,'статей',n1,'подстатей',n2,'см.',ns_)
            f.write('\n## '+TITLE[s]+'\n')
            for k,blk in NL[s]:
                for kind,t,p,l1,l2 in blk:
                    t=t.replace('\t',', ').replace('\x02',' — ')
                    t,_,xr=t.partition('\x03')
                    if kind=='see': f.write(f'{t}  см. {p}\n')
                    elif kind==1: f.write(f'{t}  {fmt(p)}'+(f'. См. также {xr}' if xr else '')+'\n')
                    else: f.write(f'    {t}  {fmt(p)}\n')

def secof(k): return E[k]['sec'] if k in E else ''
def clean(s): return s
