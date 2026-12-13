import json,re,collections,openpyxl
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
exec(open('/tmp/s2/build.py').read().split("if __name__=='__main__':")[0])
eng=open('/tmp/s2/engine.py').read()
m=re.search(r'REMOVE\s*=\s*(\{[^}]*\})',eng); REMOVE=eval(m.group(1)) if m else set()
PFX={'a':'Имена','b':'География','c':'Предметный','d':'Флора и фауна'}
FN={'Имена':'old_names','География':'old_geo','Предметный':'old_subj','Флора и фауна':'old_ff'}
def base(h): return skey(re.sub(r',.*','',h)).strip()
# 1. старый печатный указатель
OLD={}
for s in SECS:
    cur=None
    for ln in open(f'/tmp/b2/{FN[s]}.txt'):
        mm=re.match(r'\[#IndexStyles%3a#Level([12])[^\]]*\]\s*(.*)',ln.strip())
        if not mm: continue
        lv,txt=mm.groups(); txt=txt.replace('**','')
        parts=re.split(r'\s{2,}',txt,maxsplit=1); name=parts[0].strip(); pg=parts[1] if len(parts)>1 else ''
        if ' см. ' in name or name.endswith(' см.'): continue
        name=re.sub(r'(\S)\s+или\s+',r'\1, или ',name).replace(',,',',').split(' — ')[0].strip(' —')
        if lv=='1':
            cur=(s,name); OLD.setdefault(cur,{'pages':pg,'l2':[]})
        elif cur: OLD[cur]['l2'].append(name)
# 2. метки редакторов на текущих страницах
MK=collections.defaultdict(set)
for x in json.load(open('/tmp/b2/mkloc.json')):
    if not x['loc']: continue
    t=x['topic'][0]; s=PFX.get(t[0]); l1=t[2:]
    MK[(s,base(head(l1)))].add(x['loc'][0])
# 3. новый
NEW={}
for s in SECS:
    for l1,e in ND[s].items():
        pages=set(e['main'])
        for v in e['l2'].values(): pages|=v
        NEW[(s,base(head(l1)))]=(head(l1),pages,l1)
oldkeys={}
for (s,name),v in OLD.items(): oldkeys.setdefault((s,base(name)),[]).append(name)
# причины для исчезнувших
byent=collections.defaultdict(list)
for r in A: byent[base(head(r['ent'][0]))].append(r)
P=json.load(open('/tmp/b2/toks.json'))
TRTOK=[(int(p),k,t['n'],P[p]['toks'][k-1]['n'] if k else '') for p in P if P[p]['sec']=='tr' for k,t in enumerate(P[p]['toks'])]
MSRC={base(head(k)):(v[0] if isinstance(v,tuple) else v) for k,v in MERGE.items()}
def why_gone(name):
    b=base(name); rs=byent.get(b,[])
    if b in MSRC and base(head(MSRC[b]))!=b: return f'Объединено со статьёй «{head(MSRC[b])}»'
    other=[k for k in NEW if k[1]==b]
    if other: return f'Учтено в статье «{NEW[other[0]][0]}» ({other[0][0]})'
    st=b.split()[0] if b else ''
    st=st[:max(3,len(st)-1)]
    hits=[(p,pr) for p,k,n,pr in TRTOK if st and n.startswith(st) and len(n)-len(st)<=3]
    if hits and not [r for r in rs if r['sec']=='tr']:
        ex=hits[0]
        return f'В переводе только внутри эпитета или описания (напр. с. {ex[0]}: «{ex[1]} …»): по правилу не индексируется; проверить'
    if any(skey(w)==b or skey(w).startswith(b) for w in REMOVE) or b in {base(w) for w in REMOVE}:
        return 'Общее слово: убрано из предметного указателя по вашему решению'
    if not rs: return 'В переводе не встречается (только в приложениях или словаре) или не найдено'
    tr=[r for r in rs if r['sec']=='tr']
    if not tr: return 'Встречается только в приложениях: в указатель не берётся'
    c=collections.Counter(r['why'] for r in tr if not r['inc'])
    return (c.most_common(1)[0][0] if c else 'Не найдено в переводе')
def fp(pages): return ', '.join((f'{a}' if a==b else f'{a}–{b}') for a,b in ranges(pages))
# перенос между указателями: совмещаем по имени
moved={}
for k in list(NEW):
    if k in oldkeys: continue
    for s2 in SECS:
        if (s2,k[1]) in oldkeys and (s2,k[1]) not in NEW:
            moved[k]=s2; oldkeys[k]=oldkeys.pop((s2,k[1])); OLDSEC=s2
            for x in oldkeys[k]: OLD[(k[0],x)]=OLD[(s2,x)]
            break
rows=[]
for key in sorted(set(NEW)|set(oldkeys),key=lambda k:(SECS.index(k[0]) if k[0] in SECS else 9,k[1])):
    s,b=key
    if s is None: continue
    n=NEW.get(key); o=oldkeys.get(key); mk=MK.get(key,set())
    op='; '.join(OLD[(s,x)]['pages'].replace('**','') for x in o) if o else ''
    if n and o:
        rows.append([s,n[0],'; '.join(o),op,fp(n[1]),'есть в обоих',f'Перенесено из указателя «{moved[key]}»' if key in moved else ''])
    elif n:
        rows.append([s,n[0],'','',fp(n[1]),'новая статья','Есть в переводе, в старом указателе не было'])
    else:
        rows.append([s,'','; '.join(o),op,'','статья убрана',why_gone(o[0])])
cnt=collections.Counter((r[0],r[5]) for r in rows)
json.dump(rows,open('/tmp/b2/cmp_rows.json','w'),ensure_ascii=False)
newheads={NEW[k][2] for k in NEW if k not in oldkeys}
json.dump(sorted(newheads),open('/tmp/b2/newheads.json','w'),ensure_ascii=False)
# --- xlsx
ann=json.load(open('/tmp/b2/annotations_all.json')); annsrc=json.load(open('/tmp/b2/annotations_src.json'))
wb=openpyxl.Workbook()
F=Font(name='Arial',size=10); FB=Font(name='Arial',size=10,bold=True)
def sheet(title,head,data,widths):
    ws=wb.create_sheet(title); ws.append(head)
    for c in ws[1]: c.font=FB; c.fill=PatternFill('solid',fgColor='DDE7F0'); c.alignment=Alignment(wrap_text=True,vertical='top')
    for r in data: ws.append(r)
    for row in ws.iter_rows(min_row=2):
        for c in row: c.font=F; c.alignment=Alignment(wrap_text=True,vertical='top')
    for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w
    ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
    return ws
ws=wb.active; ws.title='Сводка'
ws.append(['Указатель','Статей в старом печатном','Статей в новом','Есть в обоих','Новые статьи','Убраны'])
for s in SECS:
    ws.append([s,sum(1 for k in oldkeys if k[0]==s),sum(1 for k in NEW if k[0]==s),cnt[(s,'есть в обоих')],cnt[(s,'новая статья')],cnt[(s,'статья убрана')]])
n=ws.max_row
ws.append(['Всего']+[f'=SUM({get_column_letter(c)}2:{get_column_letter(c)}{n})' for c in range(2,7)])
for c in ws[1]: c.font=FB; c.alignment=Alignment(wrap_text=True)
for row in ws.iter_rows(min_row=2):
    for c in row: c.font=F
for c in ws[ws.max_row]: c.font=FB
ws.column_dimensions['A'].width=18
for col in 'BCDEF': ws.column_dimensions[col].width=16
ws.append([]); ws.append(['Как читать: в макете книги II нет меток указателя, поэтому новый указатель собран только алгоритмом. Старый печатный указатель (с. 624–644) сделан по прежней вёрстке: его номера страниц устарели (например, примечания тогда начинались раньше), поэтому страницы приводятся только для справки, а сравниваются статьи.'])
sheet('Сравнение статей',['Указатель','Статья в новом','Статья в старом','Старый указатель (устаревшие стр.)','Новый указатель','Итог','Причина'],rows,[13,30,30,45,45,18,50])
fl=[r for r in A if r['flag'] and r['inc']]
sheet('Спорные решения',['№','Стр.','Раздел','Найдено','Контекст','Решение алгоритма','Почему спорно','Ваше решение'],
      [[k+1,r['p'],{'tr':'Перевод','notes':'Примечания','art':'Статья Гринцера','dict':'Словарь'}[r['sec']],r['text'],r['ctx'],head(r['ent'][0])+(' / '+clean(r['ent'][1]) if r['ent'][1] else ''),r['why'] or r['flag'],''] for k,r in enumerate(fl)],[6,6,12,18,70,32,45,25])
ex=[r for r in A if not r['inc']]
sheet('Не в указателе',['№','Стр.','Раздел','Найдено','Контекст','Статья','Причина'],
      [[k+1,r['p'],{'tr':'Перевод','notes':'Примечания','art':'Статья Гринцера','dict':'Словарь'}[r['sec']],r['text'],r['ctx'],head(r['ent'][0]) if r['ent'] else '',r['why']] for k,r in enumerate(ex)],[6,6,12,18,70,28,50])
st=[]
for s in SECS:
    for k,blk in NL[s]:
        if blk[0][0]!=1: continue
        h=blk[0][1]; l1=blk[0][3]
        a=ann.get(h) or ann.get(re.sub(r'_\d+$','',l1)) or ''
        st.append([s,h,'да' if ',' in h and l1 in DISPLAY and DISPLAY[l1]!=re.sub(r'_\d+$','',l1) else '',ann.get(h,''),annsrc.get(h,''),''])
wsA=sheet('Статьи и аннотации',['Указатель','Статья','Пояснение для омонима','Аннотация (для аннотированного указателя)','Откуда взята','Комментарий'],st,[14,36,14,48,22,36])
for row in wsA.iter_rows(min_row=2,min_col=4,max_col=4):
    for c_ in row: c_.fill=PatternFill('solid',fgColor='FFF2CC')
wsA.insert_rows(1); wsA['A1']='Жёлтая колонка — аннотация, которая печатается в скобках после статьи: «амра (дерево) 30, 298». Заполнена для всех указателей: в первую очередь по Словарю книги, затем по примечаниям; флора и фауна — по «Флора и фауна отдельно.xlsx»; где источников нет — составлено (колонка «Откуда взята»). В печатный указатель сейчас идут аннотации только флоры и фауны; правьте колонку, и указатель пересоберётся.'
wsA['A1'].font=Font(name='Arial',size=10,italic=True); wsA.merge_cells('A1:F1'); wsA.row_dimensions[1].height=42; wsA['A1'].alignment=Alignment(wrap_text=True,vertical='top')
wsA.freeze_panes='A3'; wsA.auto_filter.ref=f'A2:F{wsA.max_row}'
out='/mnt/project-files/ramayana_index/Книга_II/Сравнение_указателей_книга_II.xlsx'
import os; os.makedirs(os.path.dirname(out),exist_ok=True); wb.save(out)
print(cnt); print('flagged',len(fl),'excluded',len(ex))
