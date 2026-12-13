# Листы «Кандидаты из примечаний» (п. 25) и «Кандидаты: прописные» (п. 26)
def _cov():
    cov={}
    for r in A:
        for k in range(r['i'],r['i']+r['L']): cov[(r['p'],k)]=r
    return cov
_C=_cov()
def _ename(k): return E[k]['disp'] if k in E else k
_EPI=('лучш','знаток','хранитель','шея','мускулист','губител','великий','чуждая','правдив','чистый','сиятельн','многославн','добродетельн','сведущ','верный','знающий','искусн','справедлив','безгрешн','достопочтенн','невелик','смугл')
_KIN=('отец','отц','мать','матер','сын','жен','муж','брат','невестк','нянь','тест','внук','родич','соперниц','дед','господин','цар','герой','люд','народ','женщин','госуда')
_TIME=('лет','год','сутк','час','время','луна','ночь')
_WEAP=('диск','пик','оружи','мотыг','лук')
_OVR={'Мукхьи':'решено 11.12.26: «главные апсары», вопрос к переводу, в указатель не берется','дядей по матери':'устойчивое сочетание (п. 21.3а)',
 'Раса':'санскр. «раса» в переводе в разных значениях (нектар, эстетическое чувство); отдельной статьи нет','апсу':'санскритское слово, приведенное в переводе для игры слов; не термин',
 'Птицы':'собирательное слово вне тематики','Змеи':'собирательное слово вне тематики','Всевозможные обезьяны':'собирательное слово вне тематики',
 'Знание жертвы':'часть перечня знаний в просьбе; частое слово','Ворота':'названия ворот — статья «Знамя победы» (географический)'}
def _lemwhy(txt,ws):
    t=txt.strip('…/ ').replace('…','').strip()
    for k,v in _OVR.items():
        if t.startswith(k) or k in t: return v
    lw=[w.lower() for w in ws]
    if any(x in ('словно','как','подобно','подобны','похожий','похожие','похожая') for x in lw) or 'подоб' in t.lower(): return 'сравнение (п. 4)'
    if lw and any(lw[0].startswith(x) for x in _EPI): return 'эпитет или оборот речи (п. 25.2)'
    if any(w.startswith(_WEAP) for w in lw): return 'нарицательное оружие или орудие не индексируется (п. 12б)'
    if any(w.startswith(_TIME) for w in lw) and len(lw)<=3: return 'мера времени общего характера (п. 21.2)'
    if any(w.startswith(_KIN) for w in lw): return 'частое слово вне тематических разрядов: родство, люди, царь (п. 21.2)'
    return 'пояснение перевода, а не реалия обряда, мифа или быта (п. 25.2)'
rows=[]; _st=collections.Counter()
for p in sorted(P,key=int):
    v=P[p]
    if v['sec']!='notes': continue
    T=v['toks']; i=0
    while i<len(T):
        if T[i].get('it') and re.search(r'[а-яА-ЯёЁ]',T[i]['t']):
            j=i
            while j<len(T) and T[j].get('it'): j+=1
            txt=' '.join(T[k]['t'] for k in range(i,j))
            hit=[]; nin=[]
            for k in range(i,j):
                r=_C.get((int(p),k))
                if r and r['inc'] and _ename(r['ent'][0]) not in hit: hit.append(_ename(r['ent'][0]))
                elif r and not r['inc'] and r['why'] not in nin: nin.append(r['why'])
            ws=[w.strip('.,;:!?—-…/«»„“”"()[]') for w in txt.split()]; ws=[w for w in ws if re.search('[а-яё]',w,re.I)]
            if hit: dec,why='взято','статьи: '+'; '.join(hit)
            elif nin: dec,why='не взято',nin[0]
            elif not ws: dec,why='не взято','нет русского слова'
            else:
                tags=[M.parse(w.lower())[0].tag for w in ws]
                if len(ws)>4 or (len(ws)>1 and any(t.POS in ('VERB','INFN','GRND','PRTF','PRTS') for t in tags)):
                    dec,why='не взято','оборот речи (пояснение перевода, не реалия)'
                elif not any(t.POS=='NOUN' or 'UNKN' in t or 'LATN' in t for t in tags):
                    dec,why='не взято','нет существительного: эпитет или грамматическое пояснение'
                else:
                    dec,why='не взято',_lemwhy(txt,ws)
            _st[dec]+=1
            rows.append([int(p),txt,dec,why])
            i=j
        else: i+=1
ws_=sheet('Кандидаты из примечаний',['Стр.','Курсивная лемма примечания','Решение','Основание / статьи'],rows,[6,50,12,70])
for row in ws_.iter_rows(min_row=2):
    if row[2].value=='проверить': row[2].fill=YEL
LEMST=dict(_st)
# прописные
COLO={'кончаться','детство','о','рамаяна','книга','прославленный','здесь','айодхья'}
rows=[]
for p in sorted(P,key=int):
    v=P[p]
    if v['sec']!='tr': continue
    prev=None; prevt='.'
    for i,t in enumerate(v['toks']):
        raw0=t['t']; raw=raw0.lstrip('„«“(…[‘"').lstrip()
        tc=raw[:1].isupper(); ls=prev is None or abs(t['y']-prev)>3
        ss=prevt.rstrip('»“”")’').endswith(('.','!','?','…',':')) or prevt in ('—','–')
        q=raw0[:1] in '„«“(‘"['
        prev=t['y']; prevt=t['t']
        if not tc or ls or ss or q or t.get('it') or len(t['n'])<2: continue
        r=_C.get((int(p),i))
        if r and r['inc']: continue
        lem=M.parse(t['n'])[0].normal_form
        ctx=' '.join(x['t'] for x in v['toks'][max(0,i-6):i+6])
        if r: why=r['why']
        elif raw.isupper() and len(raw)>1: why='колофон прописными (п. 26.4, 28)'
        elif lem in ('пусть','да','вот','так','и'): why='служебное слово в начале цитаты (п. 26.4)'
        elif lem in ('великий','некий','благой','могучий'): why='определение при имени; само имя или эпитет взяты'
        else: why='проверить'
        rows.append([int(p),raw.strip(',.;:!?»“”’)'),lem,ctx,why])
ws_=sheet('Кандидаты — прописные',['Стр.','Слово','Лемма','Контекст','Основание невключения'],rows,[6,18,16,70,50])
for row in ws_.iter_rows(min_row=2):
    if row[4].value=='проверить': row[4].fill=YEL
CAPN=len(rows)
