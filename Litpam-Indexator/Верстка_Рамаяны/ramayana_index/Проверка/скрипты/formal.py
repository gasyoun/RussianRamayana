import json, sys, re
sys.path.insert(0,'/tmp/chk/scr')
from common import *
AL='абвгдежзийклмнопрстуфхцчшщъыьэюя'
def skey(s):
    s=norm(s.lower())
    s=re.sub(r'[«»"\[\]()]','',s)
    return [AL.index(c)+10 if c in AL else (1 if c in ' ,-' else 0) for c in s if c in AL or c in ' ,-']
def akey(s):
    s=norm(s.lower()); s=re.sub(r'[«»"\[\]()]','',s)
    s=re.sub(r'[-–—]',' ',s)
    return re.sub(r' +',' ',''.join(c if c in AL else (' ' if c==' ' else '') for c in s)).strip().replace(' ','!')
out=[]
for B in ['I','II']:
    pages,zones,toc=load_book(B)
    app=[x[2] for x in toc if x[1]=='Приложения'][0]
    E=json.load(open(f'/tmp/chk/entries{B}.json'))
    E=[e for e in E if not e['text'].startswith('примечаниях и прил')]
    heads={}
    for e in E:
        if e['level']==1:
            h=akey((e['ital'] or e['text']).split(',')[0])
            heads.setdefault(e['index'],{}).setdefault(h,[]).append(e)
    allheads={akey((e['ital'] or e['text']).split(',')[0].split(' см.')[0]) for e in E if e['level']==1}
    allheads_full={akey(re.sub(r'\([^)]*\)','',e['text']).split(',')[0]) for e in E if e['level']==1}
    def add(kind,e,msg,rule):
        out.append(dict(book=B,check=kind,index=e['index'],entry=e['text'][:120],idxpage=e['idxpage'],detail=msg,rule=rule))
    # order
    prev={}; prevsub=None
    for i,e in enumerate(E):
        if e['level']==1:
            k=akey((e['ital'] or e['text']).split(' см.')[0].split(',')[0])
            p=prev.get(e['index'])
            if p and k<p[0]:
                add('Алфавит',e,f'стоит после «{p[1][:50]}»','10 [П] «Статьи… по русскому алфавиту»')
            prev[e['index']]=(k,e['text'])
            prevsub=None
            # children present?
            kids=[]
            j=i+1
            while j<len(E) and E[j]['level']==2: kids.append(E[j]); j+=1
            if not e['pages'] and not e['see'] and not kids:
                add('Статья без страниц',e,'нет ни страниц, ни отсылки, ни подстатей','11 «нет статей без страниц»; 2 [П]')
        else:
            k=akey(e['text'])
            if prevsub and k<prevsub[0] and not e['text'].startswith('в том числе') and not prevsub[1].startswith('в том числе'):
                add('Алфавит (2-й уровень)',e,f'стоит после «{prevsub[1][:50]}»','10 [П] «строки второго уровня по русскому алфавиту»')
            prevsub=(k,e['text'])
            if not e['pages'] and not e['see']:
                add('Подстатья без страниц',e,'','11')
        # pages
        flat=[]
        for pg in e['pages']:
            a,b=pg['a'],pg['b']
            if b is not None and b<=a: add('Диапазон',e,f"неверный диапазон {pg['raw'].strip()}",'10 [П] «12—15»')
            flat.append((a,b or a,pg['bold']))
        for (a1,b1,_),(a2,b2,_) in zip(flat,flat[1:]):
            if a2<=b1: add('Порядок страниц',e,f'{a2} после {b1} (повтор или нарушен порядок)','10 [П]')
            elif a2==b1+1 and (a2<app)==(b1<app): add('Не объединено в диапазон',e,f'{b1}, {a2} → {a1 if a1!=b1 else b1}–{b2}','10 [П] «Подряд идущие страницы объединяются в диапазон»')
        for a,b,bold in flat:
            for p in range(a,b+1):
                z=zones.get(p,'?')
                isapp=p>=app
                if bold and not isapp: add('Жирный не в приложении',e,f'с. {p} ({z}) набрана жирным','21.5 [П] «страницы приложений… полужирным»')
                if not bold and isapp: add('Приложение не жирным',e,f'с. {p} ({z}) набрана прямым','21.5 [П]')
                if z in ('front','литература','указатели','?'): add('Страница вне индексируемой части',e,f'с. {p} ({z})','21.5')
            if a<app<=b: add('Диапазон через границу приложений',e,f'{a}–{b}','21.5')
        # see
        if e['see']:
            tgt=e['see']['target']
            tg=re.sub(r'\((предм|указ)[^)]*\)','',tgt)
            for t in re.split(r';|\s+и\s+(?=[А-ЯA-Zа-я])',tg):
                t=t.strip().rstrip('.')
                if not t: continue
                k=akey(re.sub(r'\([^)]*\)','',t).split(',')[0])
                if k not in allheads and k not in allheads_full and not any(h.startswith(k) for h in allheads):
                    add('Отсылка без цели',e,f'«см. {t}» — нет такой статьи','6 [П], 9 (п.17)')
    # homonyms sharing pages
    for ix,d in heads.items():
        for h,es in d.items():
            if len(es)<2: continue
            # pages incl. subentries
            def allp(e0):
                s=set(); on=False
                for e in E:
                    if e is e0: on=True; 
                    elif on and e['level']==1: break
                    if on:
                        for pg in e['pages']:
                            s|=set(range(pg['a'],(pg['b'] or pg['a'])+1))
                return s
            ps=[allp(e) for e in es]
            for i in range(len(es)):
                for j in range(i+1,len(es)):
                    inter=sorted(ps[i]&ps[j])
                    if inter: add('Омонимы на одной странице',es[i],f'и «{es[j]["text"][:50]}»: общие с. {", ".join(map(str,inter))}','7 [П] «Тёзки и омонимы… Каждое упоминание относится к нужной статье»')
    # cross-index homonyms (same heading in two indices) sharing pages, info level
json.dump(out,open('/tmp/chk/formal.json','w'),ensure_ascii=False)
from collections import Counter
print(Counter((o['book'],o['check']) for o in out))
for o in out: print(o['book'],o['check'],'|',o['entry'][:50],'|',o['detail'][:90])
