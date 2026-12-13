import pymupdf,re
book=pymupdf.open('/tmp/b1/I.pdf'); ix=pymupdf.open('/tmp/b1/index_plain.pdf')
H=ix[0].rect.height
out=pymupdf.open(); out.insert_pdf(book,to_page=413); s=out.page_count; out.insert_pdf(ix); e=out.page_count; out.insert_pdf(book,from_page=438)
nl=0
for pn in range(s,e):
    pg=out[pn]
    for x0,y0,x1,y1,w,*_ in pg.get_text('words'):
        if y1>H-35: continue
        m=re.match(r'^(\d{1,3})(?:[–-](\d{1,3}))?[,;]?$',w)
        if False:
            pg.insert_link({'kind':pymupdf.LINK_GOTO,'from':pymupdf.Rect(x0,y0,x1,y1),'page':int(m.group(1))-1,'to':pymupdf.Point(0,0)}); nl+=1
# section starts in index
starts=[]
for pn in range(s,e):
    t=out[pn].get_text()
    for name in ['Указатель имен','Указатель географических','Предметно-терминологический','Указатель флоры']:
        if name.lower() in t[:300].lower() and not any(n_==name for n_,_ in starts): starts.append((name,pn+1))
songs=[]; last=None
for p in range(7,259):
    hd=' '.join(w[4] for w in out[p-1].get_text('words') if w[3]<45)
    m=re.search(r'([А-Яа-яё\- ]+?)\s*песнь',hd.replace('\xa0',' '))
    nm=None
    if m:
        nm=m.group(1).strip().split('.')[-1].strip()
        nm=re.sub(r'\s+',' ',nm)
    if nm and nm!=last: songs.append([3,nm[:1].upper()+nm[1:]+' песнь',p]); last=nm
names=dict(starts)
toc=[[1,'Рамаяна. Перевод П. А. Гринцера',7],[2,'Книга первая. Балаканда (Книга о детстве)',7]]+songs+[
 [1,'Приложения',259],[2,'П. А. Гринцер. «Первая поэма» древней Индии',260],[2,'Примечания',312],[2,'Словарь имен и географических названий',384],
 [2,'Список литературы',407],[2,'Список дополнительной литературы',414]]+[[2,n2,p] for n2,p in [
 ('Указатель имен эпических и мифологических персонажей',names['Указатель имен']),('Указатель географических названий',names['Указатель географических']),
 ('Предметно-терминологический указатель',names['Предметно-терминологический']),('Указатель флоры и фауны',names['Указатель флоры'])]]+[[1,'Содержание',e+1]]
for sg in songs:
    for q in range(max(7,sg[2]-3),sg[2]+1):
        tx=re.sub(r'[ \xa0]+',' ',out[q-1].get_text()).lower()
        if re.search(r'(^|\n)\s*'+re.escape(sg[1].lower())+r'\s*\n',tx): sg[2]=q; break
    continue
    for q in ():
        if sg[1].lower() in out[q-1].get_text().replace('\xa0',' ').lower().split('песнь')[0][-40:]+'песнь' or sg[1].lower() in re.sub(r'\s+',' ',out[q-1].get_text().lower()):
            sg[2]=q; break
print(len(songs),songs[:3],songs[-2:])
out.set_toc(toc)
out.save('/mnt/project-files/ramayana_index/Книга_I/Книга_I_с_указателем_печать.pdf',garbage=3,deflate=True)
print(nl,out.page_count,starts)
import subprocess; subprocess.run(['python3','/tmp/s/settoc.py','/mnt/project-files/ramayana_index/Книга_I/Книга_I_с_указателем_печать.pdf','/mnt/project-files/ramayana_index/Книга_I/Книга_I_с_указателем_проверка.pdf'])
