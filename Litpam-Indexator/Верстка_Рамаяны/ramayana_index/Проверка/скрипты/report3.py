import json, sys, re, glob
OLDSTATS,NEWSTATS,OUTNAME,PREVLABEL,DATELABEL,BUILDLABEL=sys.argv[1:7]
from collections import Counter, defaultdict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
def jl(pat):
    out=[]
    for f in sorted(glob.glob(pat)):
        for l in open(f):
            l=l.strip()
            if l:
                try: out.append(json.loads(l))
                except: pass
    return out
KNOWN_HEAD=re.compile(r'^(юга|Джамадагни|Рама Джамадагнья|Ума|Марича)\b')
def known(entry,parent,zone,verdict='',kind=''):
    e=entry or ''; p=parent or ''
    if re.match(r'^(Притхиви|Сурья|Ашока|ашока|Бана|Гандхамадана)',e) or re.match(r'^(Притхиви|Сурья|Ашока|Бана|Гандхамадана)',p): return 'открыто: п. 29.12, ждёт решения'
    return ''
    if re.match(r'^юга',e) or re.match(r'^юга',p): return 'известно: правка «юга/юг»'
    if 'Джамадагн' in e or 'Джамадагн' in p: return 'известно: Джамадагни / Рама Джамадагнья'
    if kind=='miss' and zone=='словарь': return 'известно: тело словарных статей теперь индексируется'
    if verdict in('WRONG_PERSON',) and re.match(r'^(Ума|Марича|Рама,)',p or e): return 'возможно, одна из 4 правок п. 22 (Ума, Марича, Рама)'
    return ''
RULE={'WRONG_PERSON':'п. 8, 21.6, 22 (эпитет относится к лицу по эпизоду)','ABSENT':'21.5 (страница должна содержать упоминание)','SPELLING':'2 [П] «заглавные слова берутся только из перевода» / 19','RULE_EXCLUDED':'разд. 4 / п. по примечанию','EXCLUDED':'разд. 4 / п. по примечанию','UNSURE':'—'}
# reverse
rev={B:json.load(open(f'/tmp/chk/reverse{B}.json')) for B in ['I','II']}
jin={o['id']:o for o in json.load(open('/tmp/chk/judge_in.json'))}
jout=dict(json.load(open('/tmp/chk/judge_reuse.json')))
for o in jl('/tmp/chk/agent/judge2_out.jsonl'):
    if not o['id'].startswith('M'): jout[o['id']]=o
mv={int(o['id'][1:]):o for o in jl('/tmp/chk/agent/judge2_out.jsonl') if o['id'].startswith('M')}
try:
    for k,o in json.load(open('/tmp/chk/miss_reuse.json')).items(): mv.setdefault(int(k[1:]),o)
except FileNotFoundError: pass
# forward
fw=json.load(open('/tmp/chk/forward_rows.json'))
sample=json.load(open('/tmp/chk/agent/sample.json'))
szone={(b,p):z for b,p,z in sample}
ext=json.load(open('/tmp/chk/forward_extras.json'))
eout={int(k):v for k,v in json.load(open('/tmp/chk/extras_reuse.json')).items()}
for o in jl('/tmp/chk/agent/extras2_out.jsonl'): eout[int(o['id'][1:])]=o
formal=json.load(open('/tmp/chk/formal.json'))
wb=Workbook()
H=Font(bold=True); FILL=PatternFill('solid',fgColor='DDEBF7')
def sheet(title,cols,rows,widths=None):
    ws=wb.create_sheet(title)
    ws.append(cols)
    for c in ws[1]: c.font=H; c.fill=FILL; c.alignment=Alignment(wrap_text=True,vertical='top')
    for r in rows: ws.append(r)
    for i,c in enumerate(cols):
        ws.column_dimensions[get_column_letter(i+1)].width=(widths[i] if widths else 18)
    ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment=Alignment(wrap_text=True,vertical='top')
    return ws
# Sheet: reverse errors
rrows=[]; rcount=defaultdict(Counter)
for jid,o in jin.items():
    j=jout.get(jid,{})
    v=j.get('verdict','НЕ РАЗОБРАНО')
    rcount[o['book']][v]+=1
    if v=='OK': continue
    sev='ошибка' if v in('WRONG_PERSON','ABSENT','RULE_EXCLUDED') else ('проверить' if v=='UNSURE' else 'расхождение написания')
    if v=='ABSENT' and o['adj']: note_adj=f"слово есть на с. {', '.join(map(str,o['adj']))} — вероятен сдвиг"
    else: note_adj=''
    rrows.append([o['book'],o['index'],o['entry'],o['parent'],o['page'],o['zone'],v,sev,j.get('quote',''),(j.get('note','')+(' ; '+note_adj if note_adj else '')),RULE.get(v,''),known(o['entry'],o['parent'],o['zone'],v)])
rrows.sort(key=lambda r:(r[0],r[1],r[2],r[4]))
# Sheet: forward misses
frows=[]
for i,r in enumerate(fw):
    r['rej']=mv.get(i,{}).get('verdict','')
    r['rejnote']=mv.get(i,{}).get('note','')
for r in fw:
    if r['result']=='HIT': continue
    if r['rej']=='EXCLUDED': continue
    z=szone.get((r['book'],r['page']),'')
    kn=known(r['matched'] or r['heading'],'',z,kind='miss')
    rule='21.3б, 21.5, 3 [П] (все места, все формы)' if r['result']=='MISS' else 'нет статьи: п. 7/21.4 (санскритизмы), 26 (прописные), 21.2'
    frows.append([r['book'],r['page'],z,r['index'],r['heading'],r['sub'],r['matched'],'пропуск страницы' if r['result']=='MISS' else 'нет статьи','да' if r['certain'] else 'нет (спорно)',r['rej'],r['quote'],r['rejnote'] or rule,kn])
frows.sort(key=lambda r:(r[0],r[8],r[1]))
# Sheet: sample extras
xrows=[]
for i,x in enumerate(ext):
    o=eout.get(i,{}); v=o.get('verdict','НЕ РАЗОБРАНО')
    if v=='OK': continue
    kn=known(x['entry'],'',x['zone'])
    if re.search(r'«юг»|ложное совпадение «юг',o.get('note','')): kn='известно: правка «юга/юг»'
    xrows.append([x['book'],x['page'],x['zone'],x['index'],x['texts'],v,o.get('quote',''),o.get('note',''),RULE.get(v,''),kn])
# Stats
def stats(B):
    hits_c=sum(1 for r in fw if r['book']==B and r['result']=='HIT' and r['certain'])
    miss_c=sum(1 for r in fw if r['book']==B and r['result']!='HIT' and r['certain'])
    miss_conf=sum(1 for r in fw if r['book']==B and r['result']!='HIT' and r['certain'] and r.get('rej')!='EXCLUDED')
    miss_c_nk=sum(1 for r in fw if r['book']==B and r['result']!='HIT' and r['certain'] and not known(r['matched'] or r['heading'],'',szone.get((B,r['page']),''),kind='miss'))
    hits_all=sum(1 for r in fw if r['book']==B and r['result']=='HIT')
    all_=sum(1 for r in fw if r['book']==B)
    idx_pairs=sum(1 for b,p,z in sample if b==B)
    ext_b=[(i,x) for i,x in enumerate(ext) if x['book']==B]
    ev=Counter(eout.get(i,{}).get('verdict','?') for i,x in ext_b)
    ext_known=sum(1 for i,x in ext_b if eout.get(i,{}).get('verdict') not in('OK','UNSURE') and (known(x['entry'],'',x['zone']) or 'юг»' in eout.get(i,{}).get('note','')))
    total_ep=len({(r['book'],r['page'],r['matched']) for r in fw if r['book']==B and r['result']=='HIT'})+len(ext_b)
    bad=ev['EXCLUDED']+ev['WRONG_PERSON']+ev['ABSENT']
    return dict(hits_c=hits_c,miss_c=miss_c,miss_c_nk=miss_c_nk,hits_all=hits_all,all=all_,total_ep=total_ep,ev=ev,bad=bad,ext_known=ext_known,
                rec=hits_c/(hits_c+miss_c), rec_conf=hits_c/(hits_c+miss_conf), miss_conf=miss_conf, rec_nk=hits_c/(hits_c+miss_c_nk), rec_all=hits_all/all_, prec=1-bad/total_ep, prec_nk=1-(bad-ext_known)/total_ep,
                pairs=len(rev[B]), autofound=sum(1 for x in rev[B] if x['status'] in('FOUND','FOUND_LOWERCASE')), rc=rcount[B])
S={B:stats(B) for B in ['I','II']}
for B in S: S[B]['revbad']=sum(v for k,v in S[B]['rc'].items() if k in('WRONG_PERSON','ABSENT','RULE_EXCLUDED','SPELLING'))
O=json.load(open(OLDSTATS))
for B in O:
    O[B]['rec']=float(O[B]['rec']); O[B]['prec']=float(O[B]['prec'])
    rc=O[B]['rc'] if isinstance(O[B]['rc'],dict) else eval(O[B]['rc'])
    O[B]['revbad']=sum(v for k,v in rc.items() if k in('WRONG_PERSON','ABSENT','RULE_EXCLUDED','SPELLING'))
ws=wb.active; ws.title='Сводка'
L=[['Независимая проверка указателей «Рамаяны», книги I и II'],
['Дата проверки',DATELABEL],
['Что проверялось',''+BUILDLABEL+' Код сборки и таблицы сборщика не использовались; основание — Решения_по_указателю_11.12.26.md по разд. 35 включительно и текст PDF.'],
['Метод (дешёвый прогон)','Механика кодом (те же скрипты). Текст книг не изменился, поэтому разметка прежней выборки (те же 250 страниц) и вердикты прошлых прогонов по тем же парам переиспользованы; новыми были только 15 мест (2 пары указателя и 13 уверенных пропусков), их разбор сделан вручную по своду.'],
['Колонка «Известно»','Только открытые вопросы п. 29.12 (Притхиви, Сурья, Ашока, Бана, Гандхамадана).'],
['Оговорка','Вердикты прошлых прогонов вынесены по своду до п. 30–35; если место по новым пунктам стало исключённым, оно могло остаться «OK».'],
[],
['Показатель','Книга I','Книга II','Как считалось'],
['Пар «строка указателя + страница»',S['I']['pairs'],S['II']['pairs'],'все строки всех четырёх указателей, диапазоны развёрнуты'],
['  из них слово/форма найдены автоматически',S['I']['autofound'],S['II']['autofound'],'поиск форм по основе, с учётом регистра для именного и географического'],
['  разобрано вручную (не найдено автоматически)',sum(S['I']['rc'].values()),sum(S['II']['rc'].values()),'по каждой паре — вердикт по правилам'],
['    OK (синоним, эпитет, форма)',S['I']['rc']['OK'],S['II']['rc']['OK'],''],
['    WRONG_PERSON — эпитет не того лица',S['I']['rc']['WRONG_PERSON'],S['II']['rc']['WRONG_PERSON'],''],
['    ABSENT — упоминания нет',S['I']['rc']['ABSENT'],S['II']['rc']['ABSENT'],''],
['    RULE_EXCLUDED — правила исключают',S['I']['rc']['RULE_EXCLUDED'],S['II']['rc']['RULE_EXCLUDED'],''],
['    SPELLING — заглавие написано не как в тексте',S['I']['rc']['SPELLING'],S['II']['rc']['SPELLING'],''],
['    UNSURE',S['I']['rc']['UNSURE'],S['II']['rc']['UNSURE'],''],
[],
['Прямая выборка: страниц',sum(1 for s in sample if s[0]=='I'),sum(1 for s in sample if s[0]=='II'),'случайные страницы перевода, статьи, примечаний и словаря (seed 20261211)'],
['  упоминаний, размеченных по правилам',S['I']['all'],S['II']['all'],'разметка без доступа к страницам указателя'],
['  уверенных (certain)',S['I']['hits_c']+S['I']['miss_c'],S['II']['hits_c']+S['II']['miss_c'],''],
['  уверенные пропуски указателя',S['I']['miss_c'],S['II']['miss_c'],'лист «Пропуски (выборка)»'],
['  … без известных (словарь и т. п.)',S['I']['miss_c_nk'],S['II']['miss_c_nk'],''],
['Уверенные пропуски после перепроверки по разд. 29',S['I']['miss_conf'],S['II']['miss_conf'],'снято то, что правила 29 исключают'],
['Полнота (recall), уверенные упоминания — прежний способ',f"{S['I']['rec']:.1%}",f"{S['II']['rec']:.1%}",'найдено в указателе / все уверенные'],
['Полнота после перепроверки пропусков',f"{S['I']['rec_conf']:.1%}",f"{S['II']['rec_conf']:.1%}",'основная оценка'],
['Полнота, нижняя граница (включая спорные)',f"{S['I']['rec_all']:.1%}",f"{S['II']['rec_all']:.1%}",'спорные места (частые понятия, мимолётные) часто законно не берутся'],
[],
['Пар «статья + страница» указателя на страницах выборки',S['I']['total_ep'],S['II']['total_ep'],'на уровне статьи (с подстатьями)'],
['  не подтверждены разметкой, разобраны вручную',sum(S['I']['ev'].values()),sum(S['II']['ev'].values()),'лист «Лишние (выборка)»'],
['    EXCLUDED (сравнения, «X среди», собирательные и т. п.)',S['I']['ev']['EXCLUDED'],S['II']['ev']['EXCLUDED'],''],
['    WRONG_PERSON',S['I']['ev']['WRONG_PERSON'],S['II']['ev']['WRONG_PERSON'],''],
['    ABSENT',S['I']['ev']['ABSENT'],S['II']['ev']['ABSENT'],''],
['    OK / UNSURE',f"{S['I']['ev']['OK']} / {S['I']['ev']['UNSURE']}",f"{S['II']['ev']['OK']} / {S['II']['ev']['UNSURE']}",'OK — пропуск разметчика, не ошибка указателя'],
['Точность (precision)',f"{S['I']['prec']:.1%}",f"{S['II']['prec']:.1%}",'1 − ошибочные / все пары выборки; UNSURE считаются верными'],
[],
['СРАВНЕНИЕ С ПРОГОНОМ '+PREVLABEL,'Книга I','Книга II',''],
['Полнота: было → стало (тот же способ)',f"{O['I']['rec']:.1%} → {S['I']['rec']:.1%}",f"{O['II']['rec']:.1%} → {S['II']['rec']:.1%}",''],
['Точность: было → стало',f"{O['I']['prec']:.1%} → {S['I']['prec']:.1%}",f"{O['II']['prec']:.1%} → {S['II']['prec']:.1%}",''],
['Ручных ошибок обратной проверки: было → стало',f"{O['I']['revbad']} → {S['I']['revbad']}",f"{O['II']['revbad']} → {S['II']['revbad']}",'WRONG_PERSON + ABSENT + RULE_EXCLUDED + SPELLING'],
['Формальных замечаний: было → стало','7',f"{len(formal)} (обе книги)",''],
[],
['Формальные проверки (лист «Формальные»)','',"",'алфавит, диапазоны, жирный только для приложений, «см.» с целью, статьи без страниц, омонимы на одной странице'],
['  найдено',sum(1 for f in formal if f['book']=='I'),sum(1 for f in formal if f['book']=='II'),''],
[],
['Оговорки','','','Оценки по выборке 125 страниц на книгу: погрешность порядка ±2 п.п. Разметку и разбор делала модель по правилам; спорные места (частые понятия, мимолётные упоминания) правила оставляют на усмотрение, поэтому полнота дана и по уверенным, и по всем упоминаниям.'],
]
for r in L: ws.append(r)
ws['A1'].font=Font(bold=True,size=13)
for c in ws[6]: c.font=H; c.fill=FILL
ws.column_dimensions['A'].width=58; ws.column_dimensions['B'].width=14; ws.column_dimensions['C'].width=14; ws.column_dimensions['D'].width=80
for row in ws.iter_rows():
    for c in row: c.alignment=Alignment(wrap_text=True,vertical='top')
sheet('Ошибки (обратная)',['Книга','Указатель','Строка указателя','Статья-родитель','Стр.','Раздел','Вердикт','Тяжесть','Цитата','Пояснение','Правило','Известно'],rrows,[7,9,34,28,6,11,15,12,40,50,30,30])
sheet('Пропуски (выборка)',['Книга','Стр.','Раздел','Указатель','Заглавие (разметка)','Эпитет/подстатья','Статья указателя','Тип','Уверенно','Перепроверка','Цитата','Пояснение / правило','Известно'],frows,[7,6,11,9,24,24,22,16,10,12,45,40,30])
sheet('Лишние (выборка)',['Книга','Стр.','Раздел','Указатель','Статья указателя','Вердикт','Цитата','Пояснение','Правило','Известно'],xrows,[7,6,11,9,40,14,40,50,30,30])
sheet('Формальные',['Книга','Проверка','Указатель','Статья','Стр. указателя','Подробности','Правило'],[[f['book'],f['check'],f['index'],f['entry'],f['idxpage'],f['detail'],f['rule']] for f in formal],[7,24,9,45,10,55,40])
allrev=[]
for B in ['I','II']:
    for k,x in enumerate(rev[B]):
        v=jout.get(f'{B}-{k}',{}).get('verdict','')
        allrev.append([B,x['index'],x['entry'],x['parent'],x['page'],'ж' if x['bold'] else '',x['zone'],x['status'],v,x['ctx'][:150]])
sheet('Обратная (все пары)',['Книга','Указатель','Строка','Родитель','Стр.','Жирн.','Раздел','Автопоиск','Ручной вердикт','Контекст'],allrev,[7,9,34,26,6,6,11,14,14,70])
sheet('Выборка страниц',['Книга','Стр.','Раздел'],[list(s) for s in sorted(sample)],[7,7,14])
import os
os.makedirs('/mnt/project-files/ramayana_index/Проверка',exist_ok=True)
wb.save('/mnt/project-files/ramayana_index/Проверка/'+OUTNAME+'')
for B in S: S[B]['formal']=len(formal)
json.dump({B:{k:(v if not isinstance(v,Counter) else dict(v)) for k,v in S[B].items()} for B in S},open(NEWSTATS,'w'),ensure_ascii=False,indent=1,default=str)
print(json.dumps({B:{k:(round(v,3) if isinstance(v,float) else (dict(v) if isinstance(v,Counter) else v)) for k,v in S[B].items()} for B in S},ensure_ascii=False))
print(len(rrows),len(frows),len(xrows),len(formal))
