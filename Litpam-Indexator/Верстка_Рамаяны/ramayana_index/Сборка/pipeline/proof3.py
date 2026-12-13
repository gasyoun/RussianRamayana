import json,re,pymupdf,os,sys
_ARGV=list(sys.argv)
exec(open('/tmp/s3/render.py').read().rsplit("\nif __name__",1)[0])
sys.argv=_ARGV
exec(open('/tmp/s3/cfg.py').read())
BOOKDIR=f'/tmp/s3/{B}'; FIRSTPAGE=CFG['first']
exec(open('/tmp/s3/render3.py').read().rsplit("\nif __name__",1)[0])
P=json.load(open(f'/tmp/{B}/toks.json'))
os.makedirs(OUTDIR,exist_ok=True)
# новые заглавные слова (сравнение со старым указателем только после сборки)
old=set()
import glob
for f in glob.glob(f'/tmp/{B}/old_*.txt'):
    for ln in open(f):
        m=re.match(r'\[#IndexStyles%3a#Level1\]\s*(.+?)\s{2}',ln)
        if m:
            for v in re.split(r',\s*или\s+|\s+или\s+|,',re.sub(r'\*','',m.group(1))): old.add(re.sub(r'[^а-яё]','',v.split(' (')[0].lower())[:8])
def _vars(d): return [re.sub(r'[^а-яё]','',v.split(' (')[0].lower())[:8] for v in re.split(r',\s*или\s+|\s+или\s+|,',d)]
newheads=set(k for s_ in SECS for k in ND[s_] if not any(v in old for v in _vars(E[k]['disp'])))
json.dump(sorted(newheads),open(f'/tmp/{B}/newheads3.json','w'),ensure_ascii=False)
COL={'Имена':(0.2,0.75,0.3),'География':(0.25,0.55,1),'Предметный':(0.7,0.4,0.95),'Флора и фауна':(0.75,0.85,0.1)}
RED=(1,0.25,0.25); ORANGE=(1,0.55,0)
SECN={'tr':'Перевод','notes':'Примечания','art':'Статья П. А. Гринцера','dict':'Словарь'}
book=pymupdf.open(CFG['pdf'])
# 1. легенда
leg=f"""<h1>Указатели к книге {R} — проверочный вариант от {DATE}</h1>
<p class="fn">Собрано по правилам от 11.12.26 (файл «Решения_по_указателю_11.12.26»). Старый указатель и метки InDesign при сборке не читались: список статей взят только из текста книги и ее словаря.</p>
<p><b>Как читать подсветку в тексте книги</b></p>
<p>Зелёный — указатель имен; синий — географический; сиреневый — предметный; жёлто-зелёный — флора и фауна; <b>красный</b> — слово найдено, но в указатель не взято (причина во всплывающей подсказке).</p>
<p>Наведите курсор на подсвеченное слово (Acrobat, Foxit, PDF-XChange): всплывёт номер страницы указателя, статья и основание решения. Щелчок по слову переходит к строке указателя, щелчок по номеру страницы в указателе — обратно в текст.</p>
<p>Все спорные места разобраны при сборке по контексту; цитата и основание каждого решения — во всплывающей подсказке и в таблице «Сравнение_указателей_книга_{R}_{VER}_{DATE}.xlsx», лист «Решения по контексту».</p>
<p><b>Слой «Параллели».</b> Добавленные в примечания параллельные места (решение редактора, п. 40) обведены оранжевой пунктирной рамкой с оранжевой полосой на поле. Слова указателя внутри слоя подсвечены цветом своего указателя и дополнительно подчёркнуты оранжевым пунктиром; в подсказке — «Где: слой „Параллели“». Список добавок — в закладке «Слой „Параллели“». В PDF «печать» слой без пометок.</p>
<p><b>Как читать новый указатель в конце файла</b></p>
<p>Заглавные слова — курсивом, после запятой — краткое пояснение. Жирные номера — страницы приложений ({CFG['bold']}).</p>
<p>Старый указатель удалён; новый стоит на его месте (с. {CFG['first']} и далее).</p>
"""
tmp=f'/tmp/{B}/legend3.pdf'
arch=pymupdf.Archive(FONTDIR)
wr=pymupdf.DocumentWriter(tmp); dev=wr.begin_page(pymupdf.Rect(0,0,W,H))
st=pymupdf.Story(leg,user_css=CSS+"p{margin-bottom:5pt;}",archive=arch); st.place(pymupdf.Rect(ML,MT,W-MR,H-MB)); st.draw(dev); wr.end_page(); wr.close()
# 2. колор-указатель
render(f'/tmp/{B}/index_color3.pdf',True,newheads=None)
render(f'/tmp/{B}/index_plain3.pdf',False)
out=pymupdf.open(tmp)
out.insert_pdf(book,to_page=CFG['to'])
OFF=1
nann=0
# подстатьи по владельцу (п. 11): сочетание «обитель Ямы» подсвечивается целиком и ведёт на подстатью
_BYPOS={(r['p'],r['i']):r for r in A}
OWNMERGE=0
for r in A:
    if not r['inc'] or not r.get('owner') or r['ent'][1] is not None: continue
    k=r['ent'][0]; ok,surf=r['owner']
    if (k,ok) not in OWNL2: continue
    r['_l2']=OWNL2[(k,ok)]
    for j in range(r['i']+r['L'],r['i']+r['L']+3):
        o=_BYPOS.get((r['p'],j))
        if o and o['ent'][0]==ok:
            r['_L']=j+o['L']-r['i']; o['_merged']=r; r['_also']=f"{TITLE.get(secof(ok),secof(ok))} → {head(ok)}"; OWNMERGE+=1; break
print('owner subentries merged',OWNMERGE)
_SECR={'Имена':'именной указатель (разд. 5)','География':'географический указатель (разд. 1, 5)','Предметный':'предметный указатель (разд. 8)','Флора и фауна':'указатель флоры и фауны (п. 24)'}
def _whyin(r,s,l1,l2):
    mk=r.get('mk'); mn=r.get('mname') or ''; h=head(l1) if l1 else ''
    if r.get('src') or (r.get('basis') or '').startswith('Ручное'): what='решение редактора'
    elif mk=='shared': what=f'общий эпитет нескольких лиц «{clean(l2) if l2 else mn}», отнесён к лицу по контексту (п. 29.5, разд. 6)'
    elif mk=='l2' or (l2 and mk!='head'): what=f'эпитет или другое обозначение «{clean(l2)}» (разд. 6, п. 21.6) — строка второго уровня'
    elif mk=='head' and mn and h and mn.split()[0].lower()[:4]!=h.split()[0].lower()[:4]: what=f'другое имя или синоним «{mn}» (разд. 6, п. 8)'
    else: what='прямое упоминание: само слово статьи в одной из его форм'
    where={'tr':'в тексте перевода','notes':'в примечаниях','dict':'в теле словарной статьи (п. 21.5)','art':'в статье-очерке'}.get(r['sec'],'')
    if r['sec']=='notes' and r.get('_it'): where='курсивная лемма примечания (п. 27)'
    return f"{what}; {where}; {_SECR.get(s,s)}"
# п. 38: знаки препинания в выделение не входят, если они не часть самого термина («Рамаяна» в кавычках — часть)
_CH={}
def _chars(pg):
    if pg.number not in _CH:
        cs=[]
        for b in pg.get_text('rawdict')['blocks']:
            for ln in b.get('lines',[]):
                for sp in ln['spans']:
                    for ch in sp['chars']: cs.append((ch['c'],pymupdf.Rect(ch['bbox'])))
        _CH[pg.number]=cs
    return _CH[pg.number]
def _keep(c,keep): return c.isalnum() or c in keep
def _tboxes(pg,toks,i,L,hd=''):
    keep=set(ch for ch in (hd or '') if not ch.isalnum() and ch not in ' ,')|{'-','\u2011'}
    bs=[pymupdf.Rect(*b) for t in toks[i:i+L] for b in t['b']]
    if not bs: return []
    cs=_chars(pg)
    def inside(R): return [(c,r) for c,r in cs if R.contains(pymupdf.Point((r.x0+r.x1)/2,(r.y0+r.y1)/2))]
    f=inside(bs[0])
    while f and not _keep(f[0][0],keep): bs[0].x0=f[0][1].x1; f=f[1:]
    l=inside(bs[-1])
    while l and not _keep(l[-1][0],keep): bs[-1].x1=l[-1][1].x0; l=l[:-1]
    out_=[]
    for R in bs:
        if R.x1<=R.x0: continue
        for k,Q in enumerate(out_):
            if abs(Q.y0-R.y0)<3 and abs(Q.y1-R.y1)<3: out_[k]=Q|R; break
        else: out_.append(R)
    return out_
for r in A:
    if r.get('_merged'): continue
    p=r['p']; toks=P[str(p)]['toks']; i=r['i']; L=r.get('_L',r['L'])
    page=out[p-1+OFF]
    boxes=_tboxes(page,toks,i,L,head(r['ent'][0]) if r.get('ent') and r['ent'][0] in E else '')
    if not boxes: continue
    l1,l2=r['ent'] if r['ent'] else (None,None)
    if r.get('_l2'): l2=r['_l2']
    s=secof(l1) if l1 else ''
    c=COL.get(s,(0.6,0.6,0.6)) if r['inc'] else RED
    a=page.add_highlight_annot(boxes); a.set_colors(stroke=c); a.set_opacity(0.45)
    if r['inc']:
        txt=f"{TITLE.get(s,s)} → {head(l1)}"+(f" / {clean(l2)}" if l2 else '')
    else:
        txt="НЕ в указателе"+(f" (статья «{head(l1)}»)" if l1 else '')
    if r['inc']: txt+="\nПочему в указателе: "+_whyin(r,s,l1,l2)
    if toks[i].get('par'):
        txt+='\nГде: слой «Параллели»'
        for R_ in boxes: page.draw_line((R_.x0,R_.y1+0.8),(R_.x1,R_.y1+0.8),color=ORANGE,width=0.8,dashes='[1.5 1] 0')
    if r.get('_also'): txt+=f"\nТакже: {r['_also']}"
    if r['why']: txt+=f"\nОснование: {r['why']}"
    if r.get('src'): txt+=f"\nМетка редакторов: {r['src']}"
    if r.get('basis'): txt+=f"\n{r['basis']}"
    if l1 in E and E[l1].get('ann'): txt+=f"\nАннотация: {E[l1]['ann']}"
    txt+=f"\nРаздел: {SECN[r['sec']]}"
    if False:
        txt="СПОРНО — проверьте\n"+txt
        q=page.add_squiggly_annot(boxes); q.set_colors(stroke=ORANGE); q.set_info(title='Указатель',content=txt); q.update()
    a.set_info(title='Указатель',content=txt); a.update(); nann+=1; r['_tip']=txt
ci=pymupdf.open(f'/tmp/{B}/index_color3.pdf'); start=out.page_count; out.insert_pdf(ci); out.insert_pdf(book,from_page=CFG['frm'])
nl=0
for pn in range(start,out.page_count):
    pg=out[pn]
    for x0,y0,x1,y1,w,*_ in pg.get_text('words'):
        if y1>H-35: continue
        m=re.match(r'^(\d{1,3})(?:[–-](\d{1,3}))?\??[,;]?$',w)
        if not m: continue
        a=int(m.group(1))
        if not (1<=a<=CFG['maxp']): continue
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
    if r.get('_merged'): continue
    l1,l2=r['ent']; l2=r.get('_l2',l2); tgt=POS.get((l1,l2)) or POS.get((l1,None))
    if not tgt: continue
    toks=P[str(r['p'])]['toks']
    pg_=out[r['p']-1+OFF]; tpage=out[tgt[0]]
    rows=_tboxes(pg_,toks,r['i'],r.get('_L',r['L']),head(l1) if l1 in E else '')
    tip=f"Переход в указатель: с. {tgt[0]-start+CFG['first']}\n"+r.get('_tip','')
    for R in rows:
        w=pymupdf.Widget(); w.field_type=pymupdf.PDF_WIDGET_TYPE_BUTTON; w.rect=R
        w.field_name=f'ix{nw}'; w.field_label=tip; w.border_width=0; w.border_color=None; w.fill_color=None; w.button_caption=''
        w.field_flags|=pymupdf.PDF_BTN_FIELD_IS_PUSHBUTTON
        wd=pg_.add_widget(w)
        out.xref_set_key(wd.xref,'A',f'<</S/GoTo/D[{tpage.xref} 0 R/XYZ {tgt[1].x0:.1f} {tpage.rect.height-tgt[1].y0+6:.1f} 0]>>')
        out.xref_set_key(wd.xref,'H','/N')
        nw+=1
print('word links',nw)
# слой «Параллели» (п. 40): рамка и полоса на поле
LAYER=[]
if os.path.exists(f'/tmp/{B}/layer_spans.json'):
    _LT=json.load(open(f'/tmp/{B}/layer.json'))
    for k,p0,i0,p1,i1,_ok in json.load(open(f'/tmp/{B}/layer_spans.json')):
        first=None
        for pp in range(int(p0),int(p1)+1):
            tk=P[str(pp)]['toks']; bx=[pymupdf.Rect(*b) for t in tk if t.get('par')==k+1 for b in t['b']]
            if not bx: continue
            pg_=out[pp-1+OFF]
            # по строкам: левая/правая граница колонки, верх и низ абзаца
            R_=pymupdf.Rect(min(b.x0 for b in bx),min(b.y0 for b in bx),max(b.x1 for b in bx),max(b.y1 for b in bx))+(-2,-1.5,2,1.5)
            pg_.draw_rect(R_,color=ORANGE,width=0.7,dashes='[2 1.5] 0')
            mx=R_.x0-7 if R_.x0>pg_.rect.width/2-120 or (pp-1+OFF)%2==0 else R_.x0-7
            pg_.draw_rect(pymupdf.Rect(mx,R_.y0,mx+2.5,R_.y1),color=ORANGE,fill=ORANGE,width=0)
            if first is None: first=pp
        if first: LAYER.append((first,_LT[k]['text']))
print('layer',len(LAYER))
# закладки
toc=[[1,'Как читать',1],[1,'Книга',2]]+[[l,t,p+OFF] for l,t,p in CFG['ptoc']]+[[1,'Новый указатель',start+1],[1,'Содержание',start+ci.page_count+1]]
if LAYER:
    toc.append([1,f'Слой «Параллели» — добавок: {len(LAYER)}',LAYER[0][0]+OFF])
    for pp,tx in LAYER: toc.append([2,f'с. {pp}: '+(tx[:70]+'…' if len(tx)>70 else tx),pp+OFF])
out.set_toc(toc)
outp=PROOF
out.save(outp,garbage=4,deflate=True,use_objstms=1)
print('annots',nann,'pages',out.page_count, os.path.getsize(outp)//1024,'KB')
