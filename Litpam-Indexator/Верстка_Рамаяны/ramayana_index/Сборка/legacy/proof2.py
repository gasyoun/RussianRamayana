import pymupdf, openpyxl, pdfplumber, re, warnings, logging
logging.disable(logging.CRITICAL)
src="/mnt/user-data/uploads/Рамаяна_Верстка/Ramayana_II_12.10.25/Ramayana_II_07.12.26.pdf"
OUT='/mnt/project-files/ramayana_index/Проверка_указатель_II_песнь49.pdf'
ws=openpyxl.load_workbook('/mnt/project-files/ramayana_index/Пилот_указатель_II_песнь49.xlsx')['Места']
rows=[r for r in ws.iter_rows(min_row=2,values_only=True)]
keep=[223,224,225,528,529]
pl=pdfplumber.open(src)
W={p:pl.pages[p-1].extract_words(keep_blank_chars=False) for p in keep}
def nz(s): return re.sub(r'[^а-яёa-zа-я]','',s.lower().replace('\xad',''))
def stem(s):
    s=nz(s); return s[:max(3,len(s)-2)] if len(s)>4 else s
d=pymupdf.open(src); out=pymupdf.open()
for p in keep: out.insert_pdf(d,from_page=p-1,to_page=p-1)
col={'Имена':(0.2,0.75,0.3),'География':(0.25,0.55,1),'Предметный':(0.7,0.4,0.95),'Флора и фауна':(0.55,0.75,0.1)}
RED=(1,0.3,0.3)
used=set(); miss=[]
for r in rows:
    n,sec,pg,v,ctx,found,idx,l1,l2,dec,why,disp,_=r
    if sec=='Словарь' or pg not in keep: continue
    words=W[pg]; fw=found.split()
    def m(w,f):
        a=nz(w); b=stem(f); return a.startswith(b) and len(a)-len(b)<=(2 if len(b)<=4 else 3)
    cands=[i for i,w in enumerate(words) if m(w['text'],fw[0])]
    # context anchor: words of ctx
    cw=[stem(x) for x in ctx.split() if len(nz(x))>3]
    def score(i):
        top=words[i]['top']; line=[w for w in words if abs(w['top']-top)<3]
        s=sum(1 for c in cw if any(nz(w['text']).startswith(c) for w in line))
        return (-s, (pg,i) in used)
    cands=[i for i in cands if (pg,i) not in used] or cands
    if not cands: miss.append((n,found)); continue
    i=sorted(cands,key=score)[0]; used.add((pg,i))
    sel=[i]
    for k in range(1,len(fw)):
        j=i+k
        if j<len(words) and nz(words[j]['text']).startswith(stem(fw[k])[:3]): sel.append(j)
    page=out[keep.index(pg)]
    quads=[pymupdf.Rect(words[j]['x0'],words[j]['top'],words[j]['x1'],words[j]['bottom']) for j in sel]
    inc=dec=='индексировать'
    c=col.get(idx,(0.6,0.6,0.6)) if inc else RED
    a=page.add_highlight_annot(quads); a.set_colors(stroke=c); a.set_opacity(0.45)
    head=(f"В указатель: {idx} → {l1}"+(f" / {l2}" if l2 else "")) if inc else "НЕ в указателе"
    a.set_info(title="Указатель (пилот)",content=f"№ {n}. {head}"+(f"\nОснование: {why}" if why else "")+("\nСПОРНО — нужно ваше решение" if disp=='да' else ""))
    a.update()
Wd,H=out[0].rect.width,out[0].rect.height
lp=out.new_page(0,width=Wd,height=H)
lp.insert_font(fontname='dv',fontfile='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
y=50
def t(s,size=10,x=40):
    global y; lp.insert_text((x,y),s,fontname='dv',fontsize=size); y+=size+8
t('Проверочный вариант указателя (пилот)',13); t('Книга II, песнь 49 (с. 223–225) и примечания (с. 528–529)',9); y+=6
for name,c in list(col.items())+[('Не в указателе',RED)]:
    lp.draw_rect(pymupdf.Rect(40,y-9,70,y+2),color=None,fill=c,fill_opacity=0.45); t(name,10,x=80)
y+=6
for s in ['Наведите курсор на цветное слово: всплывёт подсказка','с указателем, статьёй и причиной решения.','Спорные места помечены словом СПОРНО.','В печатном варианте подсветки нет.']: t(s,9)
out.save(OUT); print('missing',miss)
for i in [3,4]: out[i].get_pixmap(dpi=80).save(f'/tmp/pr{i}.png')
