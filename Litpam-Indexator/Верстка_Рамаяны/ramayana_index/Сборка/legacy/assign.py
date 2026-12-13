import json,re,collections
P=json.load(open('/tmp/b2/toks.json')); occ=json.load(open('/tmp/b2/occ.json'))
B=json.load(open('/tmp/b2/base0.json')); E=B['entries']
for pp in P.values():
    prev=None
    for t in pp['toks']:
        t['ls']= prev is None or abs(t['y']-prev)>3
        prev=t['y']
def nz(s): return re.sub(r'[^а-яёa-z̀-ͯ]','',s.lower().replace('\xad','').replace('ё','е'))
MERGE={'Ямуна':'Джамна, или Ямуна','Сусандха':'Сусандхи','киннари':'киннары, киннари','киннары':'киннары, киннари','Ганга_1':'Ганга, Ганг','брахманы_1':('варны','брахманы'),'пураны':'пурана','суты':'сута','Магадхи':'Магадхи, или Сумагадхи','Рагхава':('Рама_1','Рагхава, или потомок Рагху')}
DISPLAY={'Калинди_1':'Калинди, мать Сагары','Рама_1':'Рама','Сита_1':'Сита','Сита_2':'Сита, река','Джанака_1':'Джанака, царь Митхилы, отец Ситы','Джанака_2':'Джанака, предок царя Митхилы',
 'Бхарата_1':'Бхарата, предок Рамы','Бхарата_2':'Бхарата, брат Рамы','Кашьяпа_1':'Кашьяпа, сын Маричи','Кашьяпа_2':'Кашьяпа, отец Вибхандаки',
 'Вишала_1':'Вишала, город','Вишала_2':'Вишала','Вишала_3':'Вишала, река','Куша_1':'Куша, мудрец, прадед Вишвамитры','Куша_2':'Куша, сын Рамы','куша_3':'куша',
 'Бхарадваджа_1':'Бхарадваджа, риши, сын Брихаспати','Бхарадваджа_2':'Бхарадваджа, ученик Вальмики','Вамана_1':'Вамана, аватара Вишну','Вамана_2':'Вамана, слон — хранитель мира',
 'Тара_1':'Тара, вождь обезьян','Тара_2':'Тара, жена Валина','Сукету_1':'Сукету, якша, отец Тараки','Сукету_2':'Сукету, царь Митхилы',
 'Мантхара_1':'Мантхара, дочь Вирочаны','Мантхара_2':'Мантхара, служанка Кайкейи','Аламбуша_1':'Аламбуша','раса':'раса, напиток','раса_2':'раса, эстетическая категория','Ганга, Ганг':'Ганга, Ганг','гуру_1':'гуру',
 'Сома_1':'Сома','Бали_1':'Бали','Урмила_2':'Урмила','Ашвапати_1':'Ашвапати','краунча_2':'краунча','патала_2':'патала','Сатьяван_1':'Сатьяван'}
DEFAULT={'Мантхара':'Мантхара_2','Сита':'Сита_1','Джанака':'Джанака_1','Бхарата':'Бхарата_2','Кашьяпа':'Кашьяпа_1','Куша':'Куша_2','Бхарадваджа':'Бхарадваджа_1','Вамана':'Вамана_1','Тара':'Тара_2','Сукету':'Сукету_2','Вишала':'Вишала_1'}
def canon(c):
    l1,l2=c
    if l1 in MERGE:
        m=MERGE[l1]
        if isinstance(m,tuple): return m
        l1=m
    return (l1,l2)
COMP={'словно','подобно','подобный','подобная','подобное','подобные','подобного','подобной','подобному','подобным','подобен','подобна','подобны','точно','будто','равный','равная','равного','равному','равным','равен','равна','как','чем','сходный','схожий','наравне'}
REL={'сын','сына','сыну','сыном','сыне','сыновья','сыновей','сыновьям','сынов','сыны','дочь','дочери','дочерью','жена','жены','жене','жену','женой','супруга','супруги','супруге','супругу','супругой','мать','матери','матерью','отец','отца','отцу','отцом','брат','брата','брату','братом','братья','сестра','сестры','сестру','потомок','потомка','потомку','потомком','потомки','потомков','внук','внука','внуку','внуком','правнук','род','рода','роду','родом','роде','наследник','наследника','любимец','услада','радость','слуга','колесничий','супругом','царство','обитель','обители'}
SRED={'среди','меж'}
def ctxwin(toks,i,L,n=40):
    return ' '.join(t['t'] for t in toks[max(0,i-12):i])+' ['+' '.join(t['t'] for t in toks[i:i+L])+'] '+' '.join(t['t'] for t in toks[i+L:i+L+12])
def genitive(tok,l1):
    nom=nz(re.sub(r'[_=]\d+|,.*|\(.*','',l1).split()[0])
    if nom[-1:] in 'иуоеэю': return PRV1 in DEP     # несклоняемое: только «рода Икшваку», «потомок Рагху»
    if nom[-1:] in 'ая': return tok in (nom[:-1]+'ы',nom[:-1]+'и')
    return tok in (nom+'а',nom+'я')
PRIORONLY={'великий духом','Благой=1','Благой=2','Хари','Хара','хранитель мира'}
DEP={'рода','род','роду','родом','потомок','потомка','потомку','потомком','потомки','потомков','потомкам','потомками','потомице','внук','внука','внуком'}
PRV1=''
IGNOREPRIOR={('Бхарадваджа_1','великий риши=2')}
out=[]
for o in occ:
    p=o['p']; sec=P[str(p)]['sec']; toks=P[str(p)]['toks']; i=o['i']; L=o['L']
    cands=sorted(set(canon(tuple(c)) for c in o['cands']))
    if len(cands)>1:
        cc=[c for c in cands if c[0] not in ('заклинание','оружие')]
        if cc: cands=cc
    prior=[canon(tuple(x[:2])) if len(x)>1 else canon((x[0],None)) for x in o['prior']]
    rec={'p':p,'i':i,'L':L,'sec':sec,'text':o['text'],'ctx':ctxwin(toks,i,L),'flag':'','why':'','src':''}
    first=toks[i]
    # colophon / italic in translation
    if sec=='tr' and first.get('it'):
        rec.update(inc=False,why='Колофон или курсивная вставка, не индексируется',ent=cands[0]); out.append(rec); continue
    # dictionary: headings only
    if sec=='dict':
        prevt=toks[i-1] if i>0 else None
        is_head = first['ls'] and (i+L<len(toks) and toks[i+L]['t'].startswith('(')) and first['b'][0][0]>min(t['b'][0][0] for t in toks)+3
        if not is_head:
            continue
    chosen=None
    prior=[c for c in prior if c not in IGNOREPRIOR]
    if re.match(r'великие|великих|великим|великими',nz(o['text'])) and 'риши' in nz(o['text']):
        rec['ent']=('риши','махариши, или великие риши'); rec['inc']=True; rec['why']='Множественное число «великие риши» — предметный указатель (махариши)'; out.append(rec); continue
    pr=[c for c in prior if c in cands] or ([c for c in prior if c[0] in E or c[0] in DISPLAY] if prior else [])
    if pr:
        chosen=pr[0]; rec['src']='совпадает с меткой редакторов' if prior and prior[0] in cands else 'по метке редакторов'
    elif all(c[1] in PRIORONLY for c in cands):
        continue
    elif len(cands)==1:
        chosen=cands[0]
    elif L==1 and sum(1 for c in cands if c[1] is None and nz(re.sub(r'[_=]\d+|,.*|\(.*','',c[0]))==toks[i]['n'])==1:
        chosen=[c for c in cands if c[1] is None and nz(re.sub(r'[_=]\d+|,.*|\(.*','',c[0]))==toks[i]['n']][0]
    elif sum(1 for c in cands if c[1] is None)==1 and any(c[1] for c in cands) and not any(c==('Рама_1',None) for c in cands):
        chosen=[c for c in cands if c[1] is None][0]
    else:
        # homonym defaults by base name
        bases=set(re.sub(r'_\d+$','',c[0]) for c in cands)
        if len(bases)==1 and all(c[1] is None for c in cands) and list(bases)[0] in DEFAULT:
            bn=list(bases)[0]; chosen=(DEFAULT[bn],None)
            CUE={'Сита':('рек','ганг','поток','вод'),'Бхарата':('дхрувасандх','асит','сагар','потомств'),'Джанака':('ними','митхи','предок'),'Кашьяпа':('вибхандак','ришьяшринг'),'Тара':('валин','обезьян')}
            win=[t['n'] for t in toks[max(0,i-12):i+12]]
            if bn in ('Мантхара','Бхарадваджа') or (bn in CUE and not any(w.startswith(c) for w in win for c in CUE[bn])):
                rec['why']=f'Омоним: {DISPLAY.get(chosen[0],chosen[0])} (по контексту)'
            else:
                rec['flag']='омоним'; rec['why']=f'Омоним: выбран основной смысл ({DISPLAY.get(chosen[0],chosen[0])}); проверить'
        elif any(c==('Рама_1',None) for c in cands):
            chosen=('Рама_1',None)
            if False: rec['flag']='Рама/Рама Джамадагнья'; rec['why']='Эпизод с Рамой Джамадагньей: проверить, о котором Раме речь'
        else:
            # shared epithet: pick referent named nearest in window
            win=toks[max(0,i-60):i+60]
            score={}
            for c in cands:
                nm=re.sub(r'[_=]\d+|,.*','',c[0]); st=nz(nm)[:max(3,len(nz(nm))-1)]
                d=[abs(k-min(60,i)) for k,t in enumerate(win) if t['n'].startswith(st)]
                score[c]=min(d) if d else 999
            chosen=min(cands,key=lambda c:score[c])
            sc=sorted(score.values())
            if len(sc)>1 and sc[1]-sc[0]>=25 and sc[0]<40:
                rec['why']=f'Эпитет нескольких лиц; по ближайшему упоминанию — {DISPLAY.get(chosen[0],chosen[0])}'
            else:
              rec['flag']='общий эпитет'; rec['why']=f'Эпитет носят несколько лиц ({", ".join(sorted(set(DISPLAY.get(c[0],c[0]) for c in cands)))}); выбрано по ближайшему упоминанию'
    if chosen[0].startswith('Калинди') and chosen[1] is None and any(t['n'].startswith(c) for t in toks[max(0,i-10):i+10] for c in ('рек','ямун','джамн','берег','вод','переправ')):
        chosen=('Калинди, река',None); rec['why']='Калинди — здесь река (Ямуна), а не царица'
    rec['ent']=chosen
    l1,l2=chosen
    inc=True
    # exclusions for plain names (not epithets) in all sections
    if l2 is None and E.get(l1,{}).get('sec') in ('Имена','География') or l2 is None and l1 in DISPLAY:
        nxt=toks[i+L]['n'] if i+L<len(toks) else ''
        prv=[t['n'] for t in toks[max(0,i-2):i]]
        if nxt in SRED and sec=='tr':
            inc=False; rec['why']='Оборот «X среди …» (как «Индра среди царей»): не индексируется'
        elif prv and prv[-1] in COMP and sec=='tr':
            inc=False; rec['why']='Сравнение: не индексируется'
            if 'как' in prv or 'чем' in prv: rec['flag']=rec['flag'] or 'сравнение?'
        elif prv and (globals().__setitem__('PRV1',prv[-1]) or True) and prv[-1] in REL|DEP and sec=='tr' and not toks[i-1]['t'][:1].isupper() and genitive(toks[i]['n'],l1):
            inc=False; rec['why']=f'Имя внутри эпитета другого лица («{toks[i-1]["t"]} {toks[i]["t"]}»): не индексируется'
            rec['flag']=rec['flag'] or 'эпитет без статьи'
    if l1 in ('Рама_1',) and l2 is None and False and not rec['flag'] and not rec['src']:
        rec['flag']='Рама/Рама Джамадагнья'; rec['why']='Эпизод с Рамой Джамадагньей: проверить'
    rec['inc']=inc
    out.append(rec)
# headword filter: entries with included translation occurrences
trent=collections.Counter(r['ent'][0] for r in out if r['inc'] and r['sec']=='tr')
for r in out:
    if r['inc'] and r['ent'][0] not in trent:
        r['inc']=False; r['why']='Слово есть только в приложениях: в указатель не берётся'
json.dump(out,open('/tmp/b2/assigned.json','w'),ensure_ascii=False)
c=collections.Counter((r['sec'],r['inc']) for r in out); print(c)
print('flags',collections.Counter(r['flag'] for r in out if r['flag']))
print('headwords',len(trent))
