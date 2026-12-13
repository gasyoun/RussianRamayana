import json,re,collections,sys,math
sys.path.insert(0,'/tmp/s3')
from kb import load_kb
B=sys.argv[1]; APP={'b1':260,'b2':490}[B]
P=json.load(open(f'/tmp/{B}/toks.json'))
E,SH=load_kb()
def nz(s): return re.sub(r'[^а-яёa-z]','',s.lower().replace('\xad','').replace('ё','е'))
END=set(['','а','я','ы','и','е','у','ю','о','ь','й','ой','ей','ою','ею','ом','ем','ам','ям','ах','ях','ами','ями','ов','ев','ью','ия','ии','ию','ие','ье','ья','ьи','ьей','ией','ий','ый','ая','ое','ые','ого','его','ому','ему','ым','им','ую','юю','ых','их','ыми','ими','яя','ее'])
END_SHORT=set(['','а','ы','и','е','у','ой','ою','ам','ами','ах','я','ю','ей','ом','ем','ям','ями','ях','ов'])
def stemw(w):
    w=nz(w); s=w
    for _ in range(2):
        if len(s)>3 and s[-1] in 'аяыиеуюоьй': s=s[:-1]
    return w,s
# --- auto entries from dictionary (book text) not covered by KB
D=json.load(open(f'/tmp/{B}/dkb.json'))
kbnames=set()
for s_ in SH:
    kbnames.add(nz(s_['disp'])); kbnames.update(nz(x) for x in s_['pats'])
for k,e in E.items():
    for n in [e['disp']]+e['aliases']: kbnames.add(nz(re.split(r',',n)[0]))
    for d,pp in e['l2'].items():
        kbnames.add(nz(d)); kbnames.update(nz(x) for x in pp)
        for part in re.split(r',\s*или\s+|\s+или\s+|,\s*',d): kbnames.add(nz(part))
AUTO=[]
for k,v in D.items():
    names=[p for p in re.split(r',\s*или\s+|\s+или\s+|,\s*',k) if p and not re.search(r'\d',p)]
    if not names or any(nz(n) in kbnames for n in names): continue
    if any(len(nz(n))<4 or '.' in n or '\xad' in n or '-' in n for n in names) or re.search(r'\d|пурана|сутра|самхита|Авеста|Гильгамеш|Алпамыш|Джатаки|Хариванша',k): continue
    if v['ref']:
        # epithet/alias of a referent
        rst=stemw(v['ref'].split('/')[0])[1]
        tgt=[kk for kk,e in E.items() if e['sec']=='Имена' and stemw(e['disp'].split()[0].strip(','))[1]==rst]
        if tgt: E[tgt[0]]['l2'][names[0]]=names; AUTO.append((names[0],'эпитет → '+tgt[0])); continue
    ann=v['ann'].rstrip('.'); ann=re.sub(r'^(один|одна|одно) из ','',ann)
    E[k]={'key':k,'sec':'География' if v['sec']=='G' else 'Имена','disp':k,'ann':ann,'aliases':names[1:],'l2':{},'opts':[],'cue':[],'auto':True}
    AUTO.append((k,'из словаря'))
# --- patterns
COMMON_MIDONLY=set()
def words_of(name):
    name=re.sub(r'[«»"]','',name); name=re.sub(r'\([^)]*\)|\[[^\]]*\]','',name).strip()
    return [w for w in name.split() if w]
class W:
    def __init__(s,word,lowerok):
        s.raw=word; s.full,s.st=stemw(word); s.cap=word[:1].isupper(); s.lowerok=lowerok
    def m(s,tok):
        n=tok['n']; tc=tok['tc']
        if s.cap and not tc: return False
        pass  # п. 26: прописная в середине строки не мешает совпадению со строчным образцом
        if n==s.full: return True
        for st in (s.st, s.full[:-1] if len(s.full)>=3 and s.full[-1] in 'яаиыоеуюь' else None):
            if not st or not n.startswith(st) or len(st)<2: continue
            # мягкий знак основы сохраняется во всех формах: «Джамадагнья» ≠ «Джамадагни»
            if re.match(r'ь[яеиюё]',s.full[len(st):len(st)+2]) and n[len(st):len(st)+1]!='ь': continue
            if n[len(st):] in (END_SHORT if len(st)<=3 else END): return True
        return False
PATS=[]
def addpat(name,key,l2,kind,opts):
    ws=words_of(name)
    if not ws: return
    lower='lower' in ' '.join(opts)
    PATS.append({'ws':[W(w,lower) for w in ws],'key':key,'l2':l2,'kind':kind,'opts':opts,'name':name})
for k,e in E.items():
    if 'container' in e['opts']: pass
    else:
        heads=[h for h in re.split(r',\s*или\s+|\s+или\s+|,\s*|\s+и\s+',re.sub(r'\([^)]*\)','',e['disp'])) if h.strip()]
        if e['sec']!='Имена' and ',' in e['disp'] and len(heads)>1 and not re.search(r'или',e['disp']):
            pass
        for h in heads+e['aliases']: addpat(h,k,None,'head',e['opts'])
    for d,pats in e['l2'].items():
        for p in pats: addpat(p,k,d,'l2',e['opts'])
for i,s in enumerate(SH):
    for p in s['pats']: addpat(p,'@'+str(i),s['disp'],'shared',[])
first=collections.defaultdict(list)
for p in PATS: first[p['ws'][0].st[:2]].append(p)
# --- token flags + global stream
pages=sorted(P,key=int)
STREAM=[]
for p in pages:
    prev=None; prevt='.'
    for i,t in enumerate(P[p]['toks']):
        raw=t['t'].lstrip('„«“(…[‘"').lstrip()
        t['tc']=raw[:1].isupper()
        t['ls']= prev is None or abs(t['y']-prev)>3
        t['ss']= prevt.rstrip('»“”")').endswith(('.','!','?','…',':')) or prevt in ('—','–')
        prev=t['y']; prevt=t['t']
        t['g']=len(STREAM); STREAM.append((int(p),i,t['n'],t['t']))
def matches_at(toks,i):
    res=[]
    for p in first.get(toks[i]['n'][:2],[]):
        ws=p['ws']; j=i; ok=True
        for k,w in enumerate(ws):
            if j>=len(toks): ok=False;break
            if w.m(toks[j]): j+=1; continue
            if k>0 and j+1<len(toks) and toks[j]['n']=='' and toks[j]['t'] in ('—','–','-') and w.m(toks[j+1]):
                j+=2; continue
            if k>0 and j+1<len(toks) and w.m(toks[j+1]) and toks[j]['n'] in ('рода','царя','великого','великой','славного','могучего','мудрого','своего','своей'):
                j+=2; continue
            ok=False;break
        if ok: res.append((j-i,p))
    return res
COMP={'словно','подобно','подобный','подобная','подобное','подобные','подобного','подобной','подобному','подобным','подобен','подобна','подобны','точно','будто','равный','равная','равного','равному','равным','равен','равна','как','чем','сходный','схожий','наравне','наподобие','похожая','похожий','похожее','похожие','похож','похожа','похожи','похожую','похожего','похожей'}
REL={'сын','сына','сыну','сыном','сыне','сыновья','сыновей','сыновьям','сынов','сыны','дочь','дочери','дочерью','жена','жены','жене','жену','женой','супруга','супруги','супруге','супругу','супругой','мать','матери','матерью','отец','отца','отцу','отцом','брат','брата','брату','братом','братья','сестра','сестры','сестру','потомок','потомка','потомку','потомком','потомки','потомков','внук','внука','внуку','внуком','правнук','род','рода','роду','родом','роде','наследник','наследника','любимец','услада','слуга','колесничий','супругом','царство','обитель','обители','ученик','ученика','ученики','учеников'}
SRED={'среди','меж'}
def ctx(toks,i,L): return ' '.join(t['t'] for t in toks[max(0,i-10):i])+' ['+' '.join(t['t'] for t in toks[i:i+L])+'] '+' '.join(t['t'] for t in toks[i+L:i+L+10])
def gen_form(n,name):
    nom=nz(name.split()[0])
    if nom[-1:] in 'иуоеэю': return True
    if nom[-1:] in 'ая': return n in (nom[:-1]+'ы',nom[:-1]+'и')
    return n in (nom+'а',nom+'я')
# name stems for episode scoring
def namestems(key):
    e=E[key]; out=set()
    for n in [e['disp']]+e['aliases']:
        w=words_of(re.split(r',',n)[0])
        if w and w[0][:1].isupper(): out.add(stemw(w[0])[1][:max(4,len(stemw(w[0])[1]))])
    return out
NS={k:namestems(k) for k in E}
def score(gpos,cands,win=220):
    sc={}; ev={}
    lo=max(0,gpos-win); hi=min(len(STREAM),gpos+win)
    for c in cands:
        st=NS.get(c,set()); s=0; n=0
        if not st: sc[c]=0; ev[c]=0; continue
        for g in range(lo,hi):
            if g==gpos: continue
            tn=STREAM[g][2]; tt=STREAM[g][3]
            if tt.lstrip('„«“(…[‘"')[:1].isupper() and any(tn.startswith(x) for x in st):
                s+=math.exp(-abs(g-gpos)/70); n+=1
        sc[c]=s; ev[c]=n
    return sc,ev
def cuescore(toks,i,e,win=15):
    cs=e.get('cue') or []
    if not cs: return 0
    w=[(t['n'],t['t'].lstrip('„«“(…[‘"')[:1].isupper()) for t in toks[max(0,i-win):i+win]]
    # признак с прописной буквы («Ними», «Митхи») — только это имя целиком и с прописной: «с ними», «Митхила» не признак
    return sum(1 for x,up in w for c in cs if ((x==c.lower() and up) if c[:1].isupper() else x.startswith(c.replace(' ',''))))
PRON={'вас','нас','вам','нам','ими','ним','ними','меня','мене','тебя','ему','ей','ею','им','их','вами','нами'}
# п. 22: грамматическая проверка эпитетов
import pymorphy3
_M=pymorphy3.MorphAnalyzer()
def _pp(w): return _M.parse(w) if w else []
def name_key_at(toks,j):
    for L2,pp in sorted(matches_at(toks,j),key=lambda x:-x[0]):
        if pp['kind']=='head' and E[pp['key']]['sec']=='Имена': return pp['key']
    return None
def name_cases(n,name):
    """падежи формы имени по окончанию (pymorphy не знает многих санскритских имен)"""
    nom=nz(name.split(',')[0].split(' (')[0].split()[0]); out=set()
    if n==nom: out.add('nomn')
    if nom[-1:] in 'ая':
        b=nom[:-1]
        for e_,c in (('ой','ablt'),('ою','ablt'),('ей','ablt'),('ею','ablt'),('е','datv'),('у','accs'),('ю','accs'),('ы','gent'),('и','gent')):
            if n==b+e_: out.add(c)
        if n in (b+'е',b+'и'): out.add('loct')
    elif nom[-1:] not in 'иуоеэю':
        for e_,c in (('ом','ablt'),('ем','ablt'),('у','datv'),('ю','datv'),('е','loct'),('а','gent'),('я','gent')):
            if n==nom+e_: out.add(c)
        if n in (nom+'а',nom+'я'): out.add('accs')
    return out
def gram22(toks,i0,L,disp,cands):
    """Возвращает (решение, пояснение, ключ): решение 'ok' | 'excl' | 'redir' | 'drop' (cands — оставшиеся)"""
    ep=toks[i0:i0+L]; h=ep[0]
    dw=nz(disp.split(',')[0].split()[0]) if disp else ''
    # 1. падеж имени внутри эпитета
    if L>=2 and not h['tc'] and ep[-1]['tc']:
        nm=ep[-1]; np_=_pp(nm['n']); hp=_pp(h['n'])
        k=name_key_at(toks,i0+L-1)
        if k and not gen_form(nm['n'],E[k]['disp']) and not any(p.tag.case=='gent' for p in np_ if 'Name' in p.tag or 'Geox' in p.tag):
            hc={p.tag.case for p in hp if p.tag.case}
            ncn=name_cases(nm['n'],E[k]['disp'])
            nc={p.tag.case for p in np_ if p.tag.case and 'NOUN' in p.tag} | ncn
            if 'gent' not in ncn and ((hc & nc) or (ncn - {'nomn'})):
                return 'redir','П. 22: имя согласовано с опорным словом («'+' '.join(t['t'] for t in ep)+'») — это приложение к самому имени',k
    # 2. число и род опорного слова
    if dw and not h['tc']:
        hp=_pp(h['n']); dp=_pp(dw)
        if hp and dp and dp[0].tag.number=='sing' and all(p.tag.number=='plur' for p in hp if p.tag.number):
            if any(p.tag.number for p in hp):
                return 'excl','П. 22: эпитет во множественном числе («'+h['t']+'») не обозначает одно лицо',None
        dl={p.normal_form for p in dp}; hl={p.normal_form for p in hp}
        if dl and hl and not (dl & hl) and h['n'][:3]==dw[:3] and _M.word_is_known(h['n']) and _M.word_is_known(dw):
            return 'excl','П. 22: род опорного слова не совпадает с эпитетом («'+h['t']+'» ≠ «'+dw+'»)',None
        # тот же лемма, но другой род (pymorphy: «супругой» = супруг, femn)
        g0=dp[0].tag.gender if 'NOUN' in dp[0].tag else None
        hg={p.tag.gender for p in hp if 'NOUN' in p.tag and p.tag.gender}
        if g0 in ('masc','femn') and hg and g0 not in hg and (dl & hl):
            return 'excl','П. 22: род опорного слова не совпадает с эпитетом («'+h['t']+'» — другой род, чем «'+dw+'»)',None
    # 3. само имя рядом через «и»
    if cands:
        near=[]
        for j in (i0-2,i0+L+1):
            if 0<=j<len(toks):
                andj = i0-1 if j<i0 else i0+L
                if toks[andj]['n']=='и':
                    k=name_key_at(toks,j)
                    hc={p.tag.case for p in _pp(h['n']) if p.tag.case}; nc={p.tag.case for p in _pp(toks[j]['n']) if p.tag.case}
                    if k and (hc & nc): near.append(k)
        if near:
            rest=[c for c in cands if c not in near]
            if not rest: return 'excl','П. 22: имя ('+', '.join(E[k]['disp'] for k in near)+') названо рядом через «и» — эпитет относится к другому лицу',None
            if len(rest)<len(cands): return 'drop','П. 22: исключено как названное рядом через «и»: '+', '.join(E[k]['disp'] for k in near),rest
    return 'ok','',None
CMPX=('подобн','похож','схож','сходн','уподоб','равн')
CMPS={'словно','точно','будто','наподобие','наравне','подобен','подобна','подобно','подобны','равен','равна','равны','сходен','сходна'}
def _verb(t):
    try: return any('VERB' in p.tag for p in _M.parse(t['n'])[:1])
    except Exception: return False
def _isadjf(t):
    try: return any(('ADJF' in p.tag or 'PRTF' in p.tag) for p in _M.parse(t['n'])[:1])
    except Exception: return False
CONJ={'как','словно','будто','точно','подобно'}
CMPX2=CMPX+('походи','уступа')
def _sent_start(toks,i0,lim=30):
    for j in range(i0-1,max(-1,i0-lim),-1):
        if toks[j]['t'].rstrip('»“”")’…').endswith(('.','!','?',';')): return j+1
    return max(0,i0-lim)
MAINP=('Рама#1','Лакшмана','Сита#1','Бхарата#1','Шатругхна','Дашаратха','Каусалья','Сумитра','Кайкейи')
def _is_comp(toks,i0,nom='',key=''):
    t0=toks[i0]
    # «глазами-лотосами»: образное сложение
    if i0>0 and toks[i0-1]['t'].endswith('-') and toks[i0-1]['n'].startswith(('глаз','лиц','очи','очам','рук','бедр','брови','пуп')): return True
    dash=False
    for j in range(i0-1,max(-1,i0-7),-1):
        tt=toks[j]['t']; n=toks[j]['n']; d=i0-j-sum(1 for q in range(j+1,i0) if toks[q]['t']=='/')
        if tt=='/': continue
        if tt.rstrip('»“”")’…').endswith(('.','!','?',';',':')): break
        if tt in ('—','–') or tt.endswith(('—','–')): dash=True
        if tt.endswith(',') and j<i0-1 and not (_isadjf(toks[j+1]) and not toks[j+1]['tc']): break
        if tt.endswith(',') and j==i0-1: break
        if j<i0-1 and not dash and _verb(toks[j+1]) and not toks[j+1]['n'].startswith(CMPX2): break
        if n in ('как','чем') and (d<=3 or (d<=4 and any(_isadjf(toks[q]) for q in range(j+1,i0))) or (dash and d<=6) or (j+2<len(toks) and toks[j+1]['n']=='если' and toks[j+2]['n']=='бы' and d<=6)):
            pv=toks[j-1]['n'] if j>0 else ''
            nx=toks[j+1]['n'] if j+1<len(toks) else ''
            if pv in ('том','так','тех','того','знаю','знаешь','сказать','расскажи','рассказал','поведал','глядя','смотри','смотрите','видя','увидев','видел','видела','видели','слыша','услышав','узнав','знал','помнишь','помни'): continue
            if key.startswith(MAINP) and (pv=='же' or nx=='и'): continue
            if nx in ('вдруг','только','же','следует','было','сказано','говорят','известно','долго','давно','должно','положено','предписано','установлено','подобает','велит','велено'): continue
            if j+1<i0 and not dash and nx!='если' and (_verb(toks[j+1]) or any('INFN' in p.tag for p in _M.parse(nx)[:1])): continue
            return True
        if dash and n not in CONJ and not n.startswith(CMPX2): 
            if d>4: break
            continue
        if n in CMPS or n.startswith('походи') or (n.startswith(CMPX) and n!='равно' and not n.startswith(('равнин','равнодуш','равновес','равномер','похоро'))):
            if nom and t0['tc'] and _isadjf(toks[j]):
                try:
                    mc={p.tag.case for p in _M.parse(n)[:3] if p.tag.case}
                    if mc & name_cases(t0['n'],nom): return False
                except Exception: pass
            return True
    # цепочка сравнений: «Мудростью — на Брихаспати, Мужеством — на супруга Шачи»
    ss=_sent_start(toks,i0)
    seg=[k for k in range(ss,i0) if toks[k]['t'].endswith(',')]
    segst=(seg[-1]+1) if seg else ss
    _dk=[k for k in range(segst,i0) if toks[k]['t'] in ('—','–')]
    if _dk and seg and _dk[-1]>segst and i0-_dk[-1]<=3 and not any(_verb(toks[k]) for k in range(segst,i0)):
        if any(toks[k]['n'].startswith(CMPX2) or toks[k]['n'] in CMPS for k in range(ss,segst)): return True
    return False
WEAPW=('диск','стрел','пик','дротик','сет','посох','оружи','лук','дубин','копь','копье','копья','булав','петл','трезуб','меч','палиц','аркан','ваджр','молни')
RELL={'помощник','дед','прадед','бабка','мачеха','вождь','сын','дочь','жена','супруга','супруг','муж','мать','отец','брат','сестра','потомок','внук','правнук','род','наследник','любимец','услада','слуга','служанка','колесничий','ученик','царевна','невестка','сноха','тесть','дядя','племянник','предок','обитель','отпрыск','дитя','наставник','советник','министр','посланец','жрец','возлюбленная','супружница'}
def _rel_before(toks,i0):
    for k in range(1,5):
        j=i0-k
        if j<0: return None
        tk=toks[j]
        if re.search(r'[.,;:!?)»—–]$',tk['t']) or tk['t'] in ('—','–'): return None
        if _is_rel(tk): return j
        if not (tk['n'] in TITLEG or tk['n'] in ('и','или','(или') or (not tk['tc'] and _isadjf(tk)) or (not tk['tc'] and not tk['t'].endswith('-') and _isgent(tk)) or (tk['tc'] and toks[j+1]['n'] in ('и','или'))): return None
    return None
def _isgent(t):
    try: return any('gent' in p.tag and 'NOUN' in p.tag for p in _M.parse(t['n'])[:1])
    except Exception: return False
TITLEG={'вождя','прародителя','владыки','повелителя','людей','демонов','царя','царю','царем','царей','мудреца','мудрецу','риши','бога','богу','богом','богини','богине','царицы','царице','асура','асуров','ракшаса','ракшасов','ракшасы','солнца','ветра','огня','гор','обезьян','птиц','змей','гандхарвов','апсары','апсар'}
def _is_rel(t):
    if t['tc'] and not (t['ls'] or t['ss']): return False
    if t['n'] in REL: return True
    return any(p.normal_form in RELL for p in _M.parse(t['n'])[:2])
GENRE=('пуран','брахман','джатак','упанишад','сутр','самхит','шастр')
TITLEW={'закон','род','сказание','книга','поэма','повесть','гимн','песнь','деяние','рождение','наставление','хождение','похищение','сказ','драма'}
def _in_title(toks,i0,L,sec):
    t=toks[i0]['t']
    if t.rstrip(')»').endswith('-') and i0+1<len(toks) and (toks[i0+1]['n'].startswith(GENRE) or toks[i0+1]['n'].startswith('ланк')): return True
    if i0>0 and toks[i0-1]['t'].rstrip(')»').endswith('-') and (toks[i0]['n'].startswith(GENRE) and not toks[i0]['n'].startswith('пуран') or (toks[i0-1]['n'].endswith('шри') and toks[i0]['n'].startswith('ланк'))): return True
    if sec=='tr': return False
    for j in range(i0,max(-1,i0-6),-1):
        tt=toks[j]['t']
        if j<i0 and ('»' in tt or '“' in tt): return False
        if tt.lstrip('(').startswith('«'):
            fw=toks[j]['n']
            if j==i0 and L==1 and re.search(r'[»“]',toks[i0+L-1]['t']): return False  # «Рамаяна» целиком — само название
            return any(p.normal_form in TITLEW for p in _M.parse(fw)[:2])
    return False
def _risi_title(toks,i0):
    t=toks[i0]['t']
    if not re.search(r'[.,;:!?)»“”—/]$',t) and i0+1<len(toks) and toks[i0+1]['tc'] and not toks[i0+1]['t'].startswith('('): return True
    if i0>0 and toks[i0-1]['n'] in ('лучший','лучшего','лучшему','лучшим','бык','тигр','сонмы','сонм','все','всех'): return True
    return False
SHORTW={'владыка мира','царь Айодхьи','владыка Митхилы','владыка Видехи'}
_NALI={'Рама#1':('рагхав',),'Индра':('шакр','васав','пурандар','махендр'),'Брахма':('праджапат',),'Вишну':('нараян','хари'),'Шива':('рудр','махадев','шанкар')}
_NSO={'Джамадагни':('джамадагни',),'Рама#2 Джамадагнья':('джамадагнь','парашурам')}
def _nstem(k):
    if k in _NSO: return _NSO[k]
    w=nz(E[k]['disp'].split(',')[0].split(' (')[0].split()[0])
    return (w[:-1] if w[-1:] in 'аяуиоеы' and len(w)>=4 else w,)+_NALI.get(k,())
def _reign(pg):
    if B=='b1': return 'Дашаратха'
    if B=='b2': return 'Дашаратха' if pg<=350 else 'Рама#1'
def _nearest(toks,i0,cands,win=8,L=1):
    best=None;bd=99
    for k in cands:
        st=_nstem(k)
        for j in range(max(0,i0-win),min(len(toks),i0+win+2)):
            if i0<=j<i0+L: continue
            t=toks[j]
            if t['tc'] and t['n'].startswith(st) and not t['n'].startswith(('брахман','рамай','индрадж')) and not (j+1<len(toks) and toks[j+1]['n'] in ('среди','меж')):
                d=(j-(i0+L-1)) if j>i0 else (i0-j)+1.5
                rng=range(i0+L-1,j) if j>i0 else range(j,i0)
                if any(toks[q]['t'].rstrip('»“”")’…').endswith(('.','!','?')) for q in rng): d+=8
                if d<bd: bd=d;best=k
    return best
out=[]; _DH={}; _DHK={}
for p in pages:
    sec=P[p]['sec']; toks=P[p]['toks']; pg=int(p); i=0
    while i<len(toks):
        ms=matches_at(toks,i)
        if not ms: i+=1; continue
        L=max(m[0] for m in ms); C=[m[1] for m in ms if m[0]==L]
        t0=toks[i]
        if re.match(r'^[А-ЯЁа-яё]{2,4}\.$',t0['t'].strip('(),;')) and t0['n'] in ('рам','мбх','рв','ав','бр','уп','ил','од'):
            i+=1; continue
        rec={'p':pg,'i':i,'L':L,'sec':sec,'text':' '.join(t['t'] for t in toks[i:i+L]),'ctx':ctx(toks,i,L),'flag':'','why':'','basis':'','src':''}
        i0=i; i+=L
        if i0>0 and toks[i0-1]['n']=='о':
            rec['o_prev']=True
        if sec=='tr' and t0.get('it'):
            rec.update(inc=False,ent=[C[0]['key'],C[0]['l2']],why='Колофон или курсивная вставка: не индексируется'); out.append(rec); continue
        if sec=='dict':
            is_head=t0['ls'] and (i0+L<len(toks) and toks[i0+L]['t'].startswith('(')) and t0['b'][0][0]>min(t['b'][0][0] for t in toks)+3
            if is_head:
                _DH[pg]=C[0]['key']; _DHK[(pg,i0)]=[c['key'] for c in C]
            else:
                # п. 21.5 (ред. 11.12.26): тело словарной статьи индексируется как примечания;
                # кроме статей-отсылок «X — см. Y», оборотов «см. …» и повторов собственного заглавия
                js=i0
                while js>0 and not (toks[js].get('it') and toks[js]['ls']): js-=1
                head_zone=[x['n'] for x in toks[js:js+4]]
                if 'см' in head_zone: continue
                if any(x['n']=='см' for x in toks[max(0,i0-3):i0]): continue
                if toks[i0].get('it') and toks[i0]['ls']: continue
                rec['_dictbody']=True
                rec['_dhead']=_DHK.get((pg,js))
                C=[c for c in C if c['kind']=='head']   # эпитеты в теле словарной статьи описывают ее заглавие
                if not C: continue
        # filter by options
        C2=[]
        for c in C:
            o=' '.join(c['opts']); single=len(c['ws'])==1
            if single and c['ws'][0].cap and (t0['ls'] or t0['ss']) and t0['n'] in PRON:
                rec.setdefault('rej',[]).append(f"{c['name']}: начало строки, это местоимение «{t0['n']}», а не имя"); continue
            _lst=(t0['ls'] and not t0['ss'] and out and out[-1]['p']==pg and out[-1]['i']+out[-1]['L']==i0 and out[-1].get('inc') and toks[i0-1]['t'].endswith(',') and E.get(out[-1]['ent'][0],{}).get('sec')=='Имена' and toks[out[-1]['i']]['tc'])
            if 'midonly' in o and single and c['ws'][0].cap and (t0['ls'] or t0['ss']) and c['kind']=='head' and not _lst and not (sec!='tr' and t0['ls'] and not t0['ss']) and not (sec!='tr' and i0+1<len(toks) and toks[i0+1]['t'].startswith('(')):
                rec.setdefault('rej',[]).append(f"{c['name']}: начало строки, слово совпадает с обычным русским словом"); continue
            if ('lower-only' in o) and t0['tc'] and not (t0['ls'] or t0['ss']): continue
            if 'exact-lc' in o and t0['tc'] and not (t0['ls'] or t0['ss']): continue
            _nf=[w[9:] for w in o.split() if w.startswith('neg-form:')]
            if _nf and any(t0['n'].startswith(x) for x in ','.join(_nf).split(',')): continue
            if t0['n'] in ('цари','царицы','царей') and i0>0 and toks[i0-1]['n'] in ('в','во'): continue
            _tf=[w[8:] for w in o.split() if w.startswith('tr-form:')]
            if _tf and sec!='tr' and any(t0['n'].startswith(x) for x in ','.join(_tf).split(',')): continue
            _rf=[w[9:] for w in o.split() if w.startswith('req-form:')]
            if _rf and not any(t0['n'].startswith(x) for x in ','.join(_rf).split(',')): continue
            if 'exactplural' in o and not t0['n'].endswith(('и','ы','ов','ей','ам','ами','ах','ям','ями','ях')): continue
            if 'exact' in o.split() and t0['n']!=nz(c['name']): continue
            C2.append(c)
        if not C2:
            if rec.get('rej'): rec.update(inc=False,ent=[C[0]['key'],C[0]['l2']],why=rec['rej'][0]); out.append(rec)
            continue
        C=C2
        # shared epithet
        if any(c['kind']=='shared' for c in C):
            c=[c for c in C if c['kind']=='shared'][0]; s=SH[int(c['key'][1:])]
            rec['mk']='shared'; rec['mname']=c['name']
            if s['disp'] in ('Благой','Вечный') and ((t0['ls'] or t0['ss']) or t0['n'] not in ('благой','благого','благому','благим','вечный','вечного','вечному','вечным')):
                continue
            cands=s['cands']
            g,gw,gk=gram22(toks,i0,L,s['disp'],list(cands))
            if g=='excl': rec.update(inc=False,ent=[cands[0],s['disp']],why=gw); out.append(rec); continue
            if g=='redir': rec.update(inc=True,ent=[gk,None],why=gw); out.append(rec); continue
            if g=='drop': cands=gk; rec['basis']=gw+'; '
            if t0['n'] in ('сыновья','сыновей','сынов','сыны','потомки','потомков','потомками','потомкам','братья','братьев'):
                rec.update(inc=False,ent=[cands[0],s['disp']],why='Собирательное обозначение (множественное число): не индексируется'); out.append(rec); continue
            if i0>0 and toks[i0-1]['n'] in ('оба','обоих','обоим','обеих','два','двух','двум','двое','двоих','трое','четверо') or (i0>1 and toks[i0-2]['n'] in ('оба','обоих','два','двух') and _isadjf(toks[i0-1])):
                rec.update(inc=False,ent=[cands[0],s['disp']],why='П. 22: эпитет относится к нескольким лицам («оба потомка Рагху»): не индексируется'); out.append(rec); continue
            if len(cands)>1:
                _ap=None
                for k_ in cands:
                    st_=_nstem(k_)
                    for j_ in (i0+L,i0+L+1):
                        if 0<=j_<len(toks) and toks[j_]['tc'] and toks[j_]['n'].startswith(st_) and not toks[j_]['n'].startswith(('брахман','рамай')):
                            if j_==i0+L+1 and not _isadjf(toks[i0+L]): continue
                            if j_>=i0+L and re.search(r'[.;:!?—]$',toks[i0+L-1]['t']): continue
                            if j_==i0-1 and re.search(r'[.;:!?,—]$',toks[j_]['t']): continue
                            _ap=k_; break
                    if _ap: break
                if not _ap:
                    # «потомка Какутстхи как Бхарату»; в примечаниях: «Потомку Бхригу (bhārgavam)… — Раме Джамадагнье»
                    _rng=[]
                    if i0+L+1<len(toks) and toks[i0+L]['n']=='как': _rng=[i0+L+1]
                    if sec=='notes':
                        for q in range(i0+L,min(len(toks),i0+L+6)):
                            if toks[q]['t'].endswith(('—','–')) or toks[q]['t'] in ('—','–','…—'):
                                _rng+=[q+1,q+2]; break
                    for k_ in cands:
                        st_=_nstem(k_)
                        if any(0<=q<len(toks) and toks[q]['tc'] and toks[q]['n'].startswith(st_) for q in _rng): _ap=k_; break
                    # примечания: «…и потомком Какутстхи. … идентифицировать … потомка Какутстхи как Бхарату» — то же слово ниже с «как Имя»
                    if not _ap and sec=='notes':
                        _s0=t0['n'][:5]; _sl=toks[i0+L-1]['n'][:5]
                        for q in range(i0+L,min(len(toks)-L-1,i0+L+40)):
                            if toks[q]['n'].startswith(_s0) and toks[q+L-1]['n'].startswith(_sl) and toks[q+L]['n']=='как':
                                for k_ in cands:
                                    if toks[q+L+1]['tc'] and toks[q+L+1]['n'].startswith(_nstem(k_)): _ap=k_; break
                                if _ap: break
                _cs={'царя':('а','я','и'),'государя':('а','я','и'),'царю':('у','ю'),'царем':('ом','ем'),'царь':('к','а','ь'),'государь':('к','а','ь')}
                # обращение «О великий царь, Рагхава…»: за ним часто новое подлежащее, приложение не берется
                _voc=toks[i0-1]['n'] in ('царь','государь') and any(toks[q]['n']=='о' for q in range(max(0,i0-4),i0-1))
                if not _ap and not _voc and i0>0 and toks[i0-1]['n'] in _cs and toks[i0-1]['t'].endswith(',') and t0['n'].endswith(_cs[toks[i0-1]['n']]):
                    _rk=_reign(pg)
                    if _rk in cands: _ap=_rk
                if _ap:
                    rec['basis']=f'Приложение: рядом названо имя ({E[_ap]["disp"]})'
                    rec.update(inc=True,ent=[_ap,s['disp']],why=f'Эпитет нескольких лиц, отнесен к {E[_ap]["disp"]}'); out.append(rec); continue
            if len(cands)==1:
                rec.update(inc=True,ent=[cands[0],s['disp']],why=f'Эпитет одного лица: {E[cands[0]]["disp"]}'); out.append(rec); continue
            if s['disp'] in SHORTW:
                _nb=_nearest(toks,i0,cands,L=L)
                _rk=_reign(pg)
                if not _nb and _rk and _rk in cands and sec=='tr': _nb=_rk; _why=f'в этой части поэмы правит {E[_rk]["disp"]}, другие носители рядом не названы'
                else: _why='ближайшее имя носителя в контексте'
                if _nb:
                    rec['basis']=f'Общий эпитет: {_why} ({E[_nb]["disp"]})'
                    rec.update(inc=True,ent=[_nb,s['disp']],why=f'Эпитет нескольких лиц, отнесен к {E[_nb]["disp"]}'); out.append(rec); continue
            sc,ev=score(t0['g'],cands)
            best=sorted(cands,key=lambda x:-sc[x])
            b0=best[0]; v0=sc[b0]; v1=sc[best[1]] if len(best)>1 else 0
            evs=', '.join(f'{E[x]["disp"]} — {ev[x]}' for x in best if ev[x])
            if v0==0:
                if s['disp'] in ('великий риши','царственный риши'):
                    rec.update(inc=False,ent=[b0,s['disp']],why='Мудрец в эпизоде не назван по имени: собирательное или неясное упоминание, не индексируется'); out.append(rec); continue
                b0=cands[0]; rec['basis']=f'В эпизоде никто из носителей эпитета не назван; отнесено к основному носителю ({E[b0]["disp"]})'; rec['flag']='слабое основание'
            else:
                rec['basis']=rec.get('basis','')+f'По эпизоду (±220 слов) речь идет о {E[b0]["disp"]}: упоминаний {evs}'
                if v1>0 and v0/v1<1.6: rec['flag']='близкие варианты'
            rec.update(inc=True,ent=[b0,s['disp']],why=f'Эпитет нескольких лиц, отнесен к {E[b0]["disp"]}'); out.append(rec); continue
        # homonyms / choose candidate
        if len(set(c['key'] for c in C))>1:
            keys=sorted(set(c['key'] for c in C),key=lambda k:list(E).index(k))
            cs={k:cuescore(toks,i0,E[k]) for k in keys}
            neg=[k for k in keys if E[k].get('cueneg') and any(t['n'].startswith(x) for t in toks[max(0,i0-8):i0+8] for x in E[k]['cueneg'])]
            keys=[k for k in keys if k not in neg] or keys
            cued=[k for k in keys if E[k].get('cue')]; plain=[k for k in keys if not E[k].get('cue')]
            best=max(keys,key=lambda k:cs.get(k,0))
            if cs.get(best,0)>0: ch=best; rec['basis']='Омоним: по словам контекста ('+', '.join(f'{E[k]["disp"]} — {cs.get(k,0)}' for k in keys)+')'
            else: ch=(plain or keys)[0]; rec['basis']=f'Омоним: контекстных признаков других значений нет, взято основное значение ({E[ch]["disp"]}{", "+E[ch]["ann"] if E[ch]["ann"] else ""})'
            c=[c for c in C if c['key']==ch]; c=[x for x in c if x['kind']=='head'] or c; c=c[0]
        else:
            c=[x for x in C if x['kind']=='head'] or C; c=c[0]
            if E[c['key']].get('cueneg') and any(t['n'].startswith(x) for t in toks[max(0,i0-8):i0+8] for x in E[c['key']]['cueneg']):
                rec.update(inc=False,ent=[c['key'],None],why='По контексту другое значение слова'); out.append(rec); continue
            na=[w[10:] for w in E[c['key']].get('opts',[]) if w.startswith('not-after:')]
            if na and i0>0 and toks[i0-1]['n'] in na:
                rec.update(inc=False,ent=[c['key'],c['l2']],why=f'Оборот «{toks[i0-1]["t"]} {t0["t"]}»: другое значение слова'); out.append(rec); continue
            if 'need-cue' in ' '.join(E[c['key']].get('opts',[])) and cuescore(toks,i0,E[c['key']],win=5)==0:
                rec.update(inc=False,ent=[c['key'],c['l2']],why='По контексту другое значение слова (нет признаков: '+', '.join(E[c['key']]['cue'])+')'); out.append(rec); continue
        key=c['key']; l2=c['l2']; rec['mk']=c['kind']; rec['mname']=c['name']
        if l2 is not None and sec=='tr' and E[c['key']]['sec']=='Имена':
            g,gw,gk=gram22(toks,i0,L,l2,[c['key']])
            if g=='excl': rec.update(inc=False,ent=[c['key'],l2],why=gw); out.append(rec); continue
            if g=='redir': rec.update(inc=True,ent=[gk,None],why=gw); out.append(rec); continue
        rec['ent']=[key,l2]; inc=True
        if rec.get('_dictbody') and key in (rec.get('_dhead') or []): continue
        e=E[key]
        nxt=toks[i0+L]['n'] if i0+L<len(toks) else ''
        prv=[t['n'] for t in toks[max(0,i0-2):i0]]
        _cmp=_is_comp(toks,i0,E[key]['disp'] or '',key)
        if (sec=='tr' or t0.get('it')) and _cmp and not (l2 is None):
            inc=False; rec['why']='Сравнение: не индексируется'
        if l2 is None and sec=='tr':
            if nxt in SRED:
                inc=False; rec['why']='Оборот «X среди …»: не индексируется'
            elif _cmp:
                inc=False; rec['why']='Сравнение: не индексируется'
            elif e['sec'] in ('Имена','География') and prv and _is_rel(toks[i0-1]) and gen_form(t0['n'],e['disp']):
                inc=False; rec['why']=f'Имя внутри эпитета другого лица («{toks[i0-1]["t"]} {t0["t"]}»): не индексируется'
        if inc and (l2 is None or (rec.get('mk')=='l2' and l2[:1].isupper())) and sec in ('dict','notes') and e['sec'] in ('Имена','География') and gen_form(t0['n'],l2 or e['disp']):
            _rb=_rel_before(toks,i0)
            if _rb is not None:
                inc=False; rec['why']=('Словарь' if sec=='dict' else 'Примечания')+f': имя внутри эпитета другого лица («{" ".join(t["t"] for t in toks[_rb:i0+1])}»): не индексируется (п. 21.5, 29.2)'
        if inc and e['sec']=='Имена' and rec.get('mk')!='shared' and sec in ('tr','notes') and i0>0 and toks[i0-1]['n'].startswith(WEAPW) and not re.search(r'[.,;:!?—)»]$',toks[i0-1]['t']) and (gen_form(t0['n'],(l2 or e['disp'])) or t0['n'].endswith(('ов','ев','ей'))):
            inc=False; rec['why']=f'Имя владельца в названии оружия («{toks[i0-1]["t"]} {t0["t"]}»): не индексируется (п. 34)'
        if inc and l2 and rec.get('mk')=='l2' and l2[:1].isupper() and sec=='tr' and e['sec'] in ('Имена','География') and prv and _is_rel(toks[i0-1]) and gen_form(t0['n'],l2):
            inc=False; rec['why']=f'Имя внутри эпитета другого лица («{toks[i0-1]["t"]} {t0["t"]}»): не индексируется'
        if inc and t0['n'].startswith('ашрам') and i0>0 and toks[i0-1]['t'].endswith('-'):
            inc=False; rec['why']='«-ашрама» в составном слове — стадия жизни, а не обитель (п. 36)'
        if inc and _in_title(toks,i0,L,sec):
            inc=False; rec['why']='Слово внутри названия текста или топонима («Законы Ману», «-пурана», «Шри-Ланка»): не индексируется'
        if inc and key=='риши' and l2 is None and (sec=='tr' or _risi_title(toks,i0)):
            inc=False; rec['why']='П. 8: собирательное «риши» или титул при имени — не индексируется'
        _nn=[w[9:] for w in e.get('opts',[]) for w in w.split() if w.startswith('neg-near:')]
        if inc and _nn and any(toks[j]['n'].startswith(tuple(','.join(_nn).split(','))) for j in range(max(0,i0-3),i0)):
            inc=False; rec['why']='Постоянный эпитет («верный обету»): мимолетное упоминание (п. 21.3б)' if 'верн' in ','.join(_nn) else 'Слово в обороте, где оно не обозначает понятие статьи (рядом «'+toks[max(0,i0-3)]['t']+' … '+toks[i0]['t']+'»; п. 36)'
        # owner sub-entry for subject terms
        if inc and 'owner' in e['opts'] and l2 is None and i0+L<len(toks):
            nx=toks[i0+L]
            if nx['tc'] and not nx['ls']:
                for L2,pp in sorted(matches_at(toks,i0+L),key=lambda x:-x[0]):
                    if pp['kind']=='head' and E[pp['key']]['sec']=='Имена':
                        rec['owner']=[pp['key'],nx['t'].strip(',.;:!?»“”')]; break
        if inc and 'owneronly' in e['opts'] and not rec.get('owner') and l2 is None:
            inc=False; rec['why']='Частое слово: берутся только места с владельцем'
        rec['inc']=inc
        out.append(rec)
# курсивная лемма примечания наследует решение по тому же месту перевода
_trdec=collections.defaultdict(list)
for r in out:
    if r['sec']=='tr' and r.get('ent') and r['ent'][1] and r.get('basis'):
        _trdec[(r['ent'][1],nz(r['text']))].append(r)
for r in out:
    if r['sec']!='notes' or not r.get('ent') or not r['ent'][1] or not r.get('basis'): continue
    T=P[str(r['p'])]['toks']
    if not T[r['i']].get('it'): continue
    a=r['i']
    while a>0 and T[a-1].get('it'): a-=1
    z=r['i']
    while z+1<len(T) and T[z+1].get('it'): z+=1
    lw={nz(T[k]['t']) for k in range(a,z+1) if not (r['i']<=k<r['i']+r['L'])}
    lw={w for w in lw if len(w)>2}
    best=None;bs=0
    for t in _trdec.get((r['ent'][1],nz(r['text'])),[]):
        cw={nz(x) for x in t['ctx'].replace('[',' ').replace(']',' ').split()}
        sc=len(lw & cw)
        if sc>bs: best,bs=t,sc
    if best and bs>=2 and best['ent']!=r['ent']:
        r['ent']=list(best['ent']); r['basis']=f"Лемма примечания: решение как в переводе (с. {best['p']}): {best['basis']}"; r['flag']=best.get('flag','')
# ручные основания (сверка по санскриту)
import os
_MB=json.load(open('/tmp/s3/manual_basis.json')) if os.path.exists('/tmp/s3/manual_basis.json') else {}
for r in out:
    k=f"{B}|{r['p']}|{r['text'].strip(',.;:!?…«»„“ ')}"
    if k in _MB: r['basis']=_MB[k]; r['flag']=''
_ME=json.load(open('/tmp/s3/manual_ent.json')) if os.path.exists('/tmp/s3/manual_ent.json') else {}
for r in out:
    k=f"{B}|{r['p']}|{r['i']}"
    if k in _ME:
        if _ME[k][0] is None: r['inc']=False; r['why']=_ME[k][2]; r['flag']=''
        else: r['ent']=[_ME[k][0],_ME[k][1]]; r['basis']=_ME[k][2]; r['flag']=''; r['inc']=True
# п. 40: в слое «Параллели» отсылки к текстам («в других книгах „Рамаяны“», «в „Ригведе“») — по настройке LAYER_TEXTREF
LAYER_TEXTREF=True  # п. 40.6: тексты в слое — по общим правилам
if not LAYER_TEXTREF:
    for r in out:
        tk=P[str(r['p'])]['toks'][r['i']]
        if r.get('inc') and tk.get('par') and (tk['t'].lstrip('(').startswith('«') or (r['ent'][0] in E and E[r['ent'][0]]['disp'].startswith('«'))):
            r['inc']=False; r['why']='Слой «Параллели»: отсылка к тексту-источнику параллели — в указатель не берется (п. 40)'
# п. 23: обращения к главным героям не индексируются
_cnt=collections.Counter(r['ent'][0] for r in out if r.get('inc') and r['sec']=='tr')
MAIN=set()  # п. 23 (ред. 11.12.26): все обращения индексируются
def _is_addr(r):
    if not r.get('o_prev'): return False
    k,l2=r['ent']; d=(l2 or E[k]['disp'])
    alts=[a.strip() for a in re.split(r',\s*или\s+|\s+или\s+|,',d) if a.strip()]
    hw=nz(r['text'].split()[0])
    return any(hw==nz(a.split()[0]) for a in alts)
for r in out:
    a=_is_addr(r); r.pop('o_prev',None)
    if a and r.get('inc') and r['ent'][0] in MAIN:
        r['inc']=False; r['why']=f'П. 23: обращение к главному герою («о {r["text"]}»): не индексируется'
# headword filter: needs included occurrence in translation
tr=collections.Counter(r['ent'][0] for r in out if r['inc'] and r['sec']=='tr')
for r in out:
    if r['inc'] and r['ent'][0] not in tr:
        r['inc']=False; r['why']='Слово есть только в приложениях: статьи нет'
json.dump(out,open(f'/tmp/{B}/assigned3.json','w'),ensure_ascii=False)
json.dump({k:{kk:vv for kk,vv in e.items() if kk!='key'} for k,e in E.items()},open(f'/tmp/{B}/E3.json','w'),ensure_ascii=False)
json.dump(AUTO,open(f'/tmp/{B}/auto3.json','w'),ensure_ascii=False)
print('records',len(out),collections.Counter((r['sec'],r['inc']) for r in out))
print('entries used',len(tr),'auto from dict',len(AUTO))
print('flags',collections.Counter(r['flag'] for r in out if r['flag']))
