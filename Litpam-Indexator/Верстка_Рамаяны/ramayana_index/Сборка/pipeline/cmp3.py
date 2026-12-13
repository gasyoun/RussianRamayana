import json,re,collections,sys,glob,pymorphy3
sys.argv=[sys.argv[0]]+sys.argv[1:]
exec(open('/tmp/s3/cfg.py').read())
BB=B
exec(open(f'/tmp/s3/{BB}/build.py').read().split("if __name__=='__main__':")[0])
B=BB
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
P=json.load(open(f'/tmp/{B}/toks.json'))
D=json.load(open(f'/tmp/{B}/dkb.json'))
M=pymorphy3.MorphAnalyzer()
F=Font(name='Arial',size=10); FB_=Font(name='Arial',size=10,bold=True)
HDR=PatternFill('solid',fgColor='DDDDDD'); YEL=PatternFill('solid',fgColor='FFF2CC')
wb=Workbook()
def sheet(name,head,rows,widths):
    ws=wb.create_sheet(name)
    ws.append(head)
    for c in ws[1]: c.font=FB_; c.fill=HDR; c.alignment=Alignment(wrap_text=True,vertical='top')
    for r in rows: ws.append(r)
    for row in ws.iter_rows(min_row=2):
        for c in row: c.font=F; c.alignment=Alignment(wrap_text=True,vertical='top')
    for i,w in enumerate(widths): ws.column_dimensions[get_column_letter(i+1)].width=w
    ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
    return ws
def fmtp(ps): return fmt(ps) if ps else ''
NEWH=set(json.load(open(f'/tmp/{B}/newheads3.json')))
dkeys={}
for k in D:
    for part in re.split(r',\s*или\s+|\s+или\s+|,\s*',k): dkeys[part.strip()]=k
# --- Статьи и аннотации
forms=collections.defaultdict(collections.Counter)
for r in A:
    if r['inc']: forms[(r['ent'][0],r['ent'][1])][re.sub(r'[,.;:!?«»„“”()…]','',r['text']).strip()]+=1
LAYP=collections.defaultdict(set)
for r in A:
    if r['inc'] and P[str(r['p'])]['toks'][r['i']].get('par'): LAYP[(r['ent'][0],r['ent'][1])].add(r['p'])
rows=[]
for s in SECS:
    for k,blk in NL[s]:
        for kind,t,p,l1,l2 in blk:
            if kind=='see': rows.append([s,'см.',t,'',p,'','','']); continue
            hd,_,an=t.partition('\t'); hd=hd.split('\x02')[0].split('\x03')[0]
            if kind==1 and E[l1]['sec']=='Флора и фауна':
                v_=FFV.get(l1) or FFV.get(E[l1]['disp'])
                an=ff_line(l1,E[l1]['disp'])[1] or ''; src=('Рамаяна '+v_[3]+('' if 'справ' not in v_[3] else ' — проверить')) if v_ else 'нет пояснения — проверить'
            elif kind==1:
                e=E[l1]; an=e.get('ann','')
                src='словарь книги' if any(x in dkeys for x in [e['disp'].split(',')[0]]+e.get('aliases',[])) else ('составлено по тексту — проверить' if an else '')
                if e.get('auto'): src='словарь книги (автоматически)'
            else: an=''; src=''
            fm=', '.join(f'{a} ({b})' for a,b in forms[(l1,l2 if kind==2 else None)].most_common(12))
            rows.append([s,1 if kind==1 else 2,hd if kind==1 else '    '+hd,an,fmtp(p),src,fm,'новая' if kind==1 and l1 in NEWH else '',fmtp(sorted(LAYP.get((l1,l2 if kind==2 else None),())))])
NEWH=set(json.load(open(f'/tmp/{B}/newheads3.json'))) if glob.glob(f'/tmp/{B}/newheads3.json') else set()
for r in rows:
    if r[1]==1 and r[7]=='' : pass
# recompute newheads column
rows=[r[:7]+[('новая' if r[1]==1 and any(E[k]['disp']==r[2] for k in NEWH) else '')]+[r[8] if len(r)>8 else ''] for r in rows]
_lp={}

ws=sheet('Статьи и аннотации',['Указатель','Уровень','Статья','Аннотация','Страницы','Откуда аннотация','Формы в тексте (число)','Нет в старом указателе','из слоя Параллели (стр.)'],rows,[16,8,40,34,50,22,50,12,18])
for row in ws.iter_rows(min_row=2):
    row[3].fill=YEL
# --- Решения по контексту
rows=[]
for r in A:
    if r.get('basis'):
        k,l2=r['ent']
        rows.append([r['p'],r['text'],r['ctx'],E[k]['disp']+(' / '+l2 if l2 else ''),'да' if r['inc'] else 'нет',r['basis'],r['flag']])
sheet('Решения по контексту',['Стр.','Слово в тексте','Цитата','Решение (статья / подстатья)','Включено','Основание','Пометка'],rows,[6,18,70,30,8,60,16])
# --- Не в указателе
rows=[[r['p'],r['text'],r['ctx'],E[r['ent'][0]]['disp'] if r['ent'][0] in E else r['ent'][0],r['why']] for r in A if not r['inc']]
sheet('Не в указателе',['Стр.','Слово','Цитата','Статья-кандидат','Причина'],rows,[6,18,70,26,60])
# --- Слой «Параллели» (п. 40)
rows=[[r['p'],r['text'],r['ctx'],(E[r['ent'][0]]['disp'] if r['ent'] and r['ent'][0] in E else '')+(' / '+r['ent'][1] if r['ent'] and r['ent'][1] else ''),'да' if r['inc'] else 'нет',r['why'] or r.get('basis','')] for r in A if P[str(r['p'])]['toks'][r['i']].get('par')]
sheet('Слой Параллели',['Стр.','Слово в тексте','Цитата','Статья / подстатья','Включено','Основание'],rows,[6,18,70,30,8,60])
# --- Санскритизмы
ASSIM=['карма','дхарма','йога','мантра','гуру','брахман','раджа','ашрам','аватара','сома','ракшас','риши','майя','амрита','веда','шастра','сута','апсара','гандхарв','асур','якш','наг','йоджана','коти','чандала','шудра','вайшья','кшатрий']
ASRX=[(a,re.compile(r)) for a,r in [('амрита','амрит[аеуыо]й?'),('апсара','апсар(а|ы|е|у|ой|ам|ами|ах|ас)?'),('асура','асур(а|ы|е|у|ом|ам|ами|ах|ов)?'),
 ('брахман','брахман(а|ы|е|у|ом|ам|ами|ах|ов)?'),('вайшья','вайш(ья|ьи|ье|ью|ьев|ьям|ьями)'),('веды','вед(а|ы|ам|ами|ах)?'),('гандхарвы','гандхарв(а|ы|е|у|ом|ам|ами|ах|ов|и)?'),
 ('гуру','гуру'),('дхарма','дхарм(а|ы|е|у|ой)'),('йога','йог(а|и|е|у|ой)'),('йоджана','йоджан(а|ы|е|у|ой|ам|ами|ах)?'),('карма','карм(а|ы|е|у|ой)'),('коти','коти'),
 ('кшатрий','кшатри(й|я|ю|ем|е|и|ев|ям|ями|ях)'),('майя','май(я|и|е|ю|ей)'),('наги','наг(а|и|у|ом|ов|ам|ами|ах)?'),('ракшасы','ракшас(а|ы|е|у|ом|ам|ами|ах|ов|и|ой)?'),
 ('риши','риши'),('сома','сом(а|ы|е|у|ой)'),('сута','сут(а|ы|е|у|ой)'),('чандала','чандал(а|ы|е|у|ой|ам|ов)?'),('шастры','шастр(а|ы|е|у|ам|ами|ах)?'),
 ('шудра','шудр(а|ы|е|у|ой|ам|ами|ах)?'),('якши','якш(а|и|е|у|ей|ам|ами|ах|ини)?'),('ашрам','ашрам(а|ы|е|у|ом|ам|ами|ах|ов)?'),('мантра','мантр(а|ы|е|у|ой|ам|ами|ах)?'),('аватара','аватар(а|ы|е|у|ой)?'),('раджа','радж(а|и|е|у|ой)')]]
cov={}
for r in A:
    for k in range(r['i'],r['i']+r['L']): cov[(r['p'],k)]=r
SK=collections.OrderedDict()
for p in sorted(P,key=int):
    v=P[p]
    if v['sec']!='tr': continue
    for i,t in enumerate(v['toks']):
        n=t['n']; raw=t['t'].strip('„«“”"(…[‘’)]!?.,;:—')
        if len(n)<3 or t.get('it'): continue
        unk=not M.word_is_known(n)
        pos=M.parse(n)[0].tag.POS
        am=next((a for a,rx in ASRX if rx.fullmatch(n)),None); asm=am is not None and pos not in ('VERB','INFN','GRND','PRTF','PRTS','ADVB')
        if raw[:1].isupper() and not asm: continue
        if not (unk or asm): continue
        lem=(n if unk else M.parse(n)[0].normal_form)
        if asm: lem=am
        r=cov.get((int(p),i))
        d=SK.setdefault(lem,{'n':0,'pages':set(),'forms':set(),'inc':collections.Counter(),'exc':collections.Counter(),'raw':set(),'asm':asm})
        d['n']+=1; d['pages'].add(int(p)); d['forms'].add(n); d['raw'].add(t['t'])
        if r is not None:
            if r['inc']: d['inc'][E[r['ent'][0]]['disp']]+=1
            else: d['exc'][r['why']]+=1
MANUAL={'мукхьев':'Ошибка перевода: в санскрите mukhya — «главные» (апсары), а не название существ. Вопрос к переводу, в указатель не берется.'}
def argue(lem,d):
    if lem in MANUAL: return MANUAL[lem]
    if any('-' in x for x in d['raw']): return 'Слова, соединенные дефисом (русское составное выражение), не санскритизм'
    if re.search(r'(то|нибудь|либо|таки)$',lem) or lem in ('изза','изпод','попрежнему','вотвот','давнымдавно','давным','наголову'): return 'Русское местоимение или наречие с частицей, не санскритизм'
    if len(lem)<=5 and not d['asm'] and re.match(r'^(ск|ст|ду|дя|ны|двой|гарой|ти)',lem): return 'Обрывок слова на переносе строки в макете, не санскритизм'
    _ek=[E[k]['disp'] for k in E if E[k]['disp'].lower().split(',')[0].split(' (')[0][:5]==lem[:5] and len(lem)>=4]
    if d['exc']: return ('Слово указателя (статья «'+_ek[0]+'»); ' if _ek else '')+'место не взято по правилу: '+'; '.join(d['exc'])
    if _ek: return 'Слово указателя (статья «'+_ek[0]+'»); эта форма в тексте — иное значение или не распознана, см. лист «Решения по контексту»'
    tag=str(M.parse(lem)[0].tag)
    if re.search(r'(оок|рук|мощн|мудр|славн|ликий|ликая|ликого|бедр|глаз|станн|голов|звучн|красн|рожденн|бров)',lem): return 'Русское сложное прилагательное (эпитет), не санскритизм'
    if d['asm']:
        if d['exc']: return 'Освоенный санскритизм; места не взяты по правилу: '+'; '.join(d['exc'])
        return 'Освоенный санскритизм в значении обычного русского слова (не термин)'
    return 'Русское слово или производное, не санскритизм'
rows=[]
for lem,d in sorted(SK.items()):
    if d['inc']: st='включено'; arg='Статья: '+', '.join(d['inc'])
    else: st='не включено'; arg=argue(lem,d)
    rows.append([lem,', '.join(sorted(d['forms']))[:120],d['n'],fmtp(d['pages'])[:200],'освоенный' if d['asm'] else 'нет в русском словаре',st,arg])
ws=sheet('Санскритизмы',['Слово','Формы','Число мест','Страницы','Тип','Решение','Основание'],rows,[18,30,8,40,16,12,70])
# --- Оружие
rows=[]
for k,e in E.items():
    if re.search(r'(оружи|стрел|палиц|булав|диск|сеть|дротик|меч|лук |лук$|копь|трезуб|ваджр|заклинание к оружию)',e.get('ann','')+' '+e['disp']):
        ps=sorted(set(r['p'] for r in A if r['inc'] and r['ent'][0]==k))
        if ps: rows.append([e['disp'],e.get('ann',''),e['sec'],fmtp(ps)])
sheet('Оружие (на утверждение)',['Название','Пояснение','Указатель','Страницы'],rows,[30,34,16,50])
# --- Сравнение со старым (после сборки)
old={}
SECOLD={'old_names':'Имена','old_geo':'География','old_subj':'Предметный','old_ff':'Флора и фауна'}
for f,s in SECOLD.items():
    for fn in glob.glob(f'/tmp/{B}/{f}.txt'):
        for ln in open(fn):
            m=re.match(r'\[#IndexStyles%3a#Level1\]\s*(.+?)(\s{2}|$)',ln)
            if m:
                h=re.sub(r'\*','',m.group(1)).strip()
                old[h]=s
def nk(h): return re.sub(r'[^а-яё]','',h.split(',')[0].split(' (')[0].split(' см')[0].lower().replace('ё','е'))[:8]
TRPRE=set(re.sub(r'[^а-яё]','',t['n'].replace('ё','е'))[:6] for p in P if P[p]['sec']=='tr' for t in P[p]['toks'])
ALLPRE=set(re.sub(r'[^а-яё]','',t['n'].replace('ё','е'))[:6] for p in P for t in P[p]['toks'])
newk={}
for s in SECS:
    for k in ND[s]:
        for v in re.split(r',\s*или\s+|\s+или\s+',E[k]['disp']): newk[nk(v)]=(s,E[k]['disp'])
rows=[]
for h,s in sorted(old.items()):
    if ' см. ' in h or ' см ' in h: continue
    m=next((newk[nk(v)] for v in re.split(r',\s*или\s+|\s+или\s+',h) if nk(v) in newk),None)
    if m: rows.append([h,s,m[1],m[0],'есть в обоих' if m[0]==s else 'перенесено в другой указатель'])
    else:
        why='слова нет в книге' if nk(h)[:6] not in ALLPRE else 'слово есть только в приложениях (статья, примечания, словарь); статья заводится, только если слово есть в переводе'
        st=nk(h)[:6]
        if st in TRPRE: why='слово есть в переводе, но по правилам 11.12.26 не взято (общее слово, сравнение, частое слово без владельца и т. п.) — см. лист «Не в указателе»'
        rows.append([h,s,'',  '', 'только в старом: '+why])
oldk=set(nk(v) for h in old for v in re.split(r',\s*или\s+|\s+или\s+',h))
_seen=set()
for k,(s,h) in sorted(newk.items(),key=lambda x:x[1][1]):
    if h in _seen: continue
    _seen.add(h)
    if not any(nk(v) in oldk for v in re.split(r',\s*или\s+|\s+или\s+',h)): rows.append(['','',h,s,'только в новом'])
sheet('Сравнение со старым',['Старый указатель','Раздел (старый)','Новый указатель','Раздел (новый)','Итог'],rows,[34,16,34,16,60])
exec(open('/tmp/s3/cand_sheets.py').read())
# --- Сводка
ws=wb.active; ws.title='Сводка'
ws.append([f'Указатели к книге {R} — сборка {DATE} по правилам 11.12.26']); ws['A1'].font=Font(name='Arial',size=12,bold=True)
ws.append([]); ws.append(['Указатель','Статей','Подстатей','Строк «см.»','Статей в старом указателе'])
for c in ws[3]: c.font=FB_; c.fill=HDR
for s in SECS:
    n1=sum(1 for k,b in NL[s] if b[0][0]==1); n2=sum(len(b)-1 for k,b in NL[s] if b[0][0]==1); ns_=sum(1 for k,b in NL[s] if b[0][0]=='see')
    ws.append([s,n1,n2,ns_,sum(1 for h,x in old.items() if x==s)])
r0=ws.max_row
ws.append(['Итого',f'=SUM(B4:B{r0})',f'=SUM(C4:C{r0})',f'=SUM(D4:D{r0})',f'=SUM(E4:E{r0})'])
ws.append([])
notes=['Список статей собран только из текста книги (перевод) и ее словаря; старый указатель и метки InDesign при сборке не читались. Сравнение со старым — отдельный лист.',
 'Страницы ставятся по всей книге; страницы приложений набраны жирным (решение от 11.12.26).',
 'Лист «Решения по контексту»: все омонимы и общие эпитеты с цитатой и основанием. Пометка «близкие варианты» или «слабое основание» — места, где выбор сделан по небольшому перевесу.',
 'Лист «Санскритизмы»: каждое слово, которого нет в русском словаре, и освоенные санскритизмы — с решением и основанием.',
 'Лист «Оружие (на утверждение)» и лист «Санскритизмы» — на утверждение.',
 f'Лист «Кандидаты из примечаний» (п. 25): каждая курсивная лемма примечаний с решением. Итог: '+', '.join(f'{k} {v}' for k,v in LEMST.items())+'. Желтым — места, где решение не принято автоматически.',
 f'Лист «Кандидаты — прописные» (п. 26): слова с прописной в середине предложения, не вошедшие в указатель, с основанием ({CAPN}). Взятые места здесь не повторяются.',
 'Указатель флоры и фауны — аннотированный (п. 24): колонка «Откуда аннотация» показывает источник латинского названия; «справ.» — проверить.',
 'Желтая колонка «Аннотация» на листе «Статьи и аннотации» — для правки пояснений.']
for n_ in notes: ws.append([n_])
for row in ws.iter_rows(min_row=2):
    for c in row:
        if c.font!=FB_ and c.row!=1: c.font=F if c.row!=3 else FB_
ws.column_dimensions['A'].width=40
for c in 'BCDE': ws.column_dimensions[c].width=14
wb.save(XLSX); print('saved',XLSX)
