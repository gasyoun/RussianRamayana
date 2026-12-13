import pymupdf, openpyxl
src="/mnt/user-data/uploads/Рамаяна_Верстка/Ramayana_II_12.10.25/Ramayana_II_07.12.26.pdf"
ws=openpyxl.load_workbook('/mnt/project-files/ramayana_index/Пилот_указатель_II_песнь49.xlsx')['Места']
rows=[r for r in ws.iter_rows(min_row=2,values_only=True)]
keep=[223,224,225,528,529]
d=pymupdf.open(src); out=pymupdf.open()
for p in keep: out.insert_pdf(d,from_page=p-1,to_page=p-1)
col={'Имена':(0.2,0.75,0.3),'География':(0.25,0.55,1),'Предметный':(0.7,0.4,0.95),'Флора и фауна':(0.55,0.75,0.1)}
RED=(1,0.3,0.3)
used={}; miss=[]
for r in rows:
    n,sec,pg,v,ctx,found,idx,l1,l2,dec,why,disp,_=r
    if sec=='Словарь' or pg not in keep: continue
    page=out[keep.index(pg)]
    # locate context line
    frag=ctx.strip('„“…. ')[:22]
    crects=page.search_for(frag)
    hits=page.search_for(found)
    if not hits:
        # try first word
        hits=page.search_for(found.split()[0])
    if not hits: miss.append((n,found)); continue
    if crects:
        cy=crects[0].y0
        hits=sorted(hits,key=lambda h:abs(h.y0-cy))
    # avoid reusing same rect
    key=None
    for h in hits:
        k=(pg,round(h.x0),round(h.y0))
        if k not in used: key=k; break
    if key is None: key=(pg,round(hits[0].x0),round(hits[0].y0)); h=hits[0]
    used[key]=1
    # multiword: union of all hits on the same line for each word
    quads=[h]
    if ' ' in found:
        ws_=page.search_for(found)
        ws_=[q for q in ws_ if abs(q.y0-h.y0)<3] or [h]
        quads=ws_
    inc = dec=='индексировать'
    c = col.get(idx,(0.6,0.6,0.6)) if inc else RED
    a=page.add_highlight_annot(quads)
    a.set_colors(stroke=c); a.set_opacity(0.45)
    head = (f"В указатель: {idx} → {l1}" + (f" / {l2}" if l2 else "")) if inc else "НЕ в указателе"
    txt = f"№ {n}. {head}" + (f"\nОснование: {why}" if why else "") + ("\nСПОРНО — нужно ваше решение" if disp=='да' else "")
    a.set_info(title="Указатель (пилот)", content=txt)
    a.update()
# legend page
lp=out.new_page(0,width=out[0].rect.width,height=out[0].rect.height)
y=50
lp.insert_text((40,y),"Проверочный вариант (пилот, кн. II, песнь 49)",fontname="helv",fontsize=1)  # placeholder
out.delete_page(0)
out.save('/mnt/project-files/ramayana_index/Проверка_указатель_II_песнь49.pdf')
print('missing',miss)
out=pymupdf.open('/mnt/project-files/ramayana_index/Проверка_указатель_II_песнь49.pdf')
W,H=out[0].rect.width,out[0].rect.height
lp=out.new_page(0,width=W,height=H)
FF='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
lp.insert_font(fontname='dv',fontfile=FF)
y=50
def t(s,size=10,x=40):
    global y; lp.insert_text((x,y),s,fontname='dv',fontsize=size); y+=size+8
t('Проверочный вариант указателя (пилот)',13)
t('Книга II, песнь 49 (с. 223–225) и примечания (с. 528–529)',9)
y+=6
for name,c in list(col.items())+[('Не в указателе',RED)]:
    lp.draw_rect(pymupdf.Rect(40,y-9,70,y+2),color=None,fill=c,fill_opacity=0.45)
    t(name,10,x=80)
y+=6
for s in ['Наведите курсор на цветное слово: всплывёт подсказка','с указателем, статьёй и причиной решения.','Спорные места помечены словом СПОРНО.','В печатном варианте подсветки нет.']:
    t(s,9)
out.saveIncr() if False else out.save('/mnt/project-files/ramayana_index/Проверка_указатель_II_песнь49_.pdf')
