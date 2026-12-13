import json,re,pymupdf,os,sys
exec(open('/tmp/s2/render.py').read().rsplit("\nif __name__",1)[0])
BOOKDIR='/tmp/s2'; ANNFILE='/tmp/b2/annotations.json'
exec(open('/tmp/s2/render2.py').read().rsplit("\nif __name__",1)[0])
P=json.load(open('/tmp/b2/toks.json'))
ann=json.load(open('/tmp/b2/ff_ann.json'))
newheads=set(json.load(open('/tmp/b2/newheads.json')))
OUTDIR='/mnt/project-files/ramayana_index/Книга_II'; os.makedirs(OUTDIR,exist_ok=True)
COL={'Имена':(0.2,0.75,0.3),'География':(0.25,0.55,1),'Предметный':(0.7,0.4,0.95),'Флора и фауна':(0.75,0.85,0.1)}
RED=(1,0.25,0.25); ORANGE=(1,0.55,0)
SECN={'tr':'Перевод','notes':'Примечания','art':'Статья П. А. Гринцера','dict':'Словарь'}
book=pymupdf.open('/tmp/b2/II.pdf')
# 1. легенда
leg="""<h1>Указатели к книге II — проверочный вариант</h1>
<p class="fn">Собрано алгоритмом по макету от 8 декабря 2026 (Ramayana_II_07.12.26). Метки в InDesign не менялись; в макете книги II меток указателя нет, поэтому всё собрано алгоритмом.</p>
<p><b>Как читать подсветку в тексте книги</b></p>
<p>Зелёный — указатель имен; синий — географический; сиреневый — предметный; жёлто-зелёный — флора и фауна; <b>красный</b> — слово найдено, но в указатель не взято (причина во всплывающей подсказке).</p>
<p>Оранжевое волнистое подчёркивание — <b>спорное решение</b>: алгоритм выбрал вариант, но его стоит проверить (омоним, эпитет нескольких лиц, сравнение). Эти же места собраны в таблице «Сравнение_указателей_книга_II.xlsx», лист «Спорные решения».</p>
<p>Наведите курсор на подсвеченное слово (Acrobat, Foxit, PDF-XChange; в браузере подсказки обычно не видны): всплывёт статья, подстатья и основание решения.</p>
<p><b>Как читать новый указатель в конце файла</b></p>
<p>Жирные номера — страницы приложений (примечания, словарь). <span class="fl">Оранжевые номера со знаком «?»</span> — на этой странице есть спорное решение. <span class="gn">Зелёным</span> набраны статьи, которых не было в старом указателе.</p>
<p>Старый указатель удалён; новый стоит на его месте (с. 624 и далее). Сравнение со старым — в таблице Excel.</p>
<p><b>Правила, по которым собран указатель</b></p>
<p>Статьи — только слова, которые есть в переводе; страницы приложений добавляются к ним жирным. «Рама» — только там, где стоит само имя; эпитеты — подстатьями, а также отдельными строками «см.». Не индексируются: сравнения («подобный Индре»), обороты «X среди …» («Индра среди царей»), имя внутри эпитета другого лица («сын Дашаратхи» не даёт страницу Дашаратхе), колофоны глав, общие слова (разум, судьба, отшельник и др.). Омонимы разведены пояснениями.</p>
"""
tmp='/tmp/b2/legend.pdf'
arch=pymupdf.Archive(FONTDIR)
wr=pymupdf.DocumentWriter(tmp); dev=wr.begin_page(pymupdf.Rect(0,0,W,H))
st=pymupdf.Story(leg,user_css=CSS+"p{margin-bottom:5pt;}",archive=arch); st.place(pymupdf.Rect(ML,MT,W-MR,H-MB)); st.draw(dev); wr.end_page(); wr.close()
# 2. колор-указатель
render('/tmp/b2/index_color.pdf',True,newheads=newheads)
render('/tmp/b2/index_plain.pdf',False)
out=pymupdf.open(tmp)
out.insert_pdf(book,to_page=622)
OFF=1
nann=0
for r in A:
    p=r['p']; toks=P[str(p)]['toks']; i=r['i']; L=r['L']
    boxes=[]
    for t in toks[i:i+L]:
        for b in t['b']:
            R=pymupdf.Rect(*b)
            for k,Q in enumerate(boxes):
                if abs(Q.y0-R.y0)<3 and abs(Q.y1-R.y1)<3: boxes[k]=Q|R; break
            else: boxes.append(R)
    if not boxes: continue
    page=out[p-1+OFF]
    l1,l2=r['ent'] if r['ent'] else (None,None)
    s=secof(l1) if l1 else ''
    c=COL.get(s,(0.6,0.6,0.6)) if r['inc'] else RED
    a=page.add_highlight_annot(boxes); a.set_colors(stroke=c); a.set_opacity(0.45)
    if r['inc']:
        txt=f"{TITLE.get(s,s)} → {head(l1)}"+(f" / {clean(l2)}" if l2 else '')
    else:
        txt="НЕ в указателе"+(f" (статья «{head(l1)}»)" if l1 else '')
    if r['why']: txt+=f"\nОснование: {r['why']}"
    if r.get('src'): txt+=f"\nМетка редакторов: {r['src']}"
    if s=='Флора и фауна' and ann.get(head(l1)): txt+=f"\nАннотация: {ann[head(l1)]}"
    txt+=f"\nРаздел: {SECN[r['sec']]}"
    if r['flag'] and r['inc']:
        txt="СПОРНО — проверьте\n"+txt
        q=page.add_squiggly_annot(boxes); q.set_colors(stroke=ORANGE); q.set_info(title='Указатель',content=txt); q.update()
    a.set_info(title='Указатель',content=txt); a.update(); nann+=1; r['_tip']=txt
ci=pymupdf.open('/tmp/b2/index_color.pdf'); start=out.page_count; out.insert_pdf(ci); out.insert_pdf(book,from_page=644)
nl=0
for pn in range(start,out.page_count):
    pg=out[pn]
    for x0,y0,x1,y1,w,*_ in pg.get_text('words'):
        if y1>H-35: continue
        m=re.match(r'^(\d{1,3})(?:[–-](\d{1,3}))?\??[,;]?$',w)
        if not m: continue
        a=int(m.group(1))
        if not (1<=a<=623): continue
        pg.insert_link({'kind':pymupdf.LINK_GOTO,'from':pymupdf.Rect(x0,y0,x1,y1),'page':a-1+OFF,'to':pymupdf.Point(0,0)}); nl+=1
print('links',nl)
# --- позиции строк указателя
def nrm(s): return re.sub(r'[^а-яa-z0-9]','',s.lower().replace('ё','е'))
L=[]
for pn in range(start,out.page_count):
    pg=out[pn]; mid=pg.rect.width/2
    for b in pg.get_text('dict')['blocks']:
        for ln in b.get('lines',[]):
            t=''.join(s_['text'] for s_ in ln['spans']); r=pymupdf.Rect(ln['bbox'])
            if r.y1>H-35: continue
            L.append((pn,0 if r.x0<mid else 1,r.y0,nrm(t),r))
L.sort(key=lambda x:(x[0],x[1],x[2]))
POS={}; cur=0; miss=0
for s_ in SECS:
    for k,blk in NL[s_]:
        for kind,t,pp,l1,l2 in blk:
            key=nrm(t)[:14]; j=cur
            while j<len(L) and not L[j][3].startswith(key): j+=1
            if j<len(L):
                cur=j+1
                if kind!='see': POS[(l1,l2)]=(L[j][0],L[j][4])
            else: miss+=1
print('index lines located',len(POS),'missed',miss)
nw=0
for r in A:
    if not r['inc'] or not r['ent']: continue
    l1,l2=r['ent']; tgt=POS.get((l1,l2)) or POS.get((l1,None))
    if not tgt: continue
    toks=P[str(r['p'])]['toks']
    rows=[]
    for t in toks[r['i']:r['i']+r['L']]:
        for b in t['b']:
            R=pymupdf.Rect(*b)
            for k,Q in enumerate(rows):
                if abs(Q.y0-R.y0)<3 and abs(Q.y1-R.y1)<3: rows[k]=Q|R; break
            else: rows.append(R)
    pg_=out[r['p']-1+OFF]; tpage=out[tgt[0]]
    tip=f"Переход в указатель: с. {tgt[0]-start+624}\n"+r.get('_tip','')
    for R in rows:
        w=pymupdf.Widget(); w.field_type=pymupdf.PDF_WIDGET_TYPE_BUTTON; w.rect=R
        w.field_name=f'ix{nw}'; w.field_label=tip; w.border_width=0; w.border_color=None; w.fill_color=None; w.button_caption=''
        w.field_flags|=pymupdf.PDF_BTN_FIELD_IS_PUSHBUTTON
        wd=pg_.add_widget(w)
        out.xref_set_key(wd.xref,'A',f'<</S/GoTo/D[{tpage.xref} 0 R/XYZ {tgt[1].x0:.1f} {tpage.rect.height-tgt[1].y0+6:.1f} 0]>>')
        out.xref_set_key(wd.xref,'H','/N')
        nw+=1
print('word links',nw)
# закладки
toc=[[1,'Как читать',1],[1,'Книга II (с подсветкой)',2],[2,'Перевод',7+OFF],[2,'Примечания',490+OFF],[2,'Словарь',590+OFF],[1,'Новый указатель',start+1],[1,'Содержание',start+ci.page_count+1]]
out.set_toc(toc)
outp=f'{OUTDIR}/Книга_II_с_указателем_проверка.pdf'
out.save(outp,garbage=4,deflate=True,use_objstms=1)
print('annots',nann,'pages',out.page_count, os.path.getsize(outp)//1024,'KB')
