# Вёрстка указателя в стиле книги (New Baskerville, колонтитулы, геометрия старого указателя)
import json,re,sys,pymupdf
sys.argv=[sys.argv[0]]
BOOKDIR=globals().get('BOOKDIR','/tmp/s3/b1')
exec(open(f'{BOOKDIR}/build.py').read().split("if __name__=='__main__':")[0])
FONTS='/tmp/fonts'
FR=pymupdf.Font(fontfile=f'{FONTS}/ITC-New-Baskerville_Book.otf')
FB=pymupdf.Font(fontfile=f'{FONTS}/ITC-New-Baskerville_Bold.otf')
FI=pymupdf.Font(fontfile=f'{FONTS}/ITC-New-Baskerville_Italic.otf')
W,H=467.717,609.449
COLX=(48.19,248.03); COLW=174.0
SIZE=10.0; LEAD=12.42
TOP0=61.5+SIZE*FR.ascender      # базовая линия первой строки
BOT=557.3-SIZE*0.25              # предел базовой линии
TITLE_TOP_TEXT=196.4+SIZE*FR.ascender
IND1,WRAP1,IND2,WRAP2=0.0,34.0,17.0,39.7
GAP=' '                     # пробел между словом и страницами
BLACK=(0,0,0); ORANGE=(0.83,0.33,0.0); GREEN=(0.12,0.49,0.2)
ANN={}
CAPS={'Имена':['УКАЗАТЕЛЬ ИМЕН ЭПИЧЕСКИХ','И МИФОЛОГИЧЕСКИХ ПЕРСОНАЖЕЙ'],'География':['УКАЗАТЕЛЬ ГЕОГРАФИЧЕСКИХ НАЗВАНИЙ'],
      'Предметный':['ПРЕДМЕТНО-ТЕРМИНОЛОГИЧЕСКИЙ УКАЗАТЕЛЬ'],'Флора и фауна':['АННОТИРОВАННЫЙ УКАЗАТЕЛЬ','ФЛОРЫ И ФАУНЫ']}
HEADI={'Имена':'Указатель имен эпических и мифологических персонажей','География':'Указатель географических названий',
       'Предметный':'Предметно-терминологический указатель','Флора и фауна':'Аннотированный указатель флоры и фауны'}
FOOT='Во всех указателях номера страниц, на которых это слово встречается в примечаниях и приложениях, набраны жирным шрифтом.'

def seg_pages(pages,colored,flagp):
    """-> list of tokens; token = list of (text,font,color); tokens separated by spaces"""
    toks=[]; rr=ranges(pages)
    for k,(a,b) in enumerate(rr):
        f=FB if a>=APP else FR
        fl=colored and any(x in flagp for x in range(a,b+1))
        c=ORANGE if fl else BLACK
        t=[(str(a),f,c)] if a==b else [(str(a),f,c),('–',f,c),(str(b),f,c)]
        if fl: t.append(('?',FR,c))
        if k<len(rr)-1: t.append((',',FR,BLACK))
        toks.append(t)
    return toks
def words(text,font,color):
    return [[(w,font,color)] for w in text.split(' ') if w]
def entry_tokens(kind,t,p,l1,l2,colored,newheads,first_letter):
    c=GREEN if (colored and newheads is not None and kind==1 and l1 in newheads) else BLACK
    t,_,xr=t.partition('\x03')
    t,_,ffd=t.partition('\x02')
    hd,_,an=t.partition('\t')
    HF=FI if kind in (1,'see') else FR
    alt=''
    if ffd and hd.endswith(')') and ' (' in hd: hd,alt=hd.split(' (',1); alt='('+alt
    head=words(hd,HF,c)
    if alt: head+=words(alt,FR,c)
    if ffd: head+=[[('—',FR,c)]]+words(ffd,FR,c)
    if first_letter and head:
        w=head[0][0][0]; head[0]=[(w[0],FB,c),(w[1:],HF,c)] if len(w)>1 else [(w,FB,c)]
    if an and head:
        head[-1]=head[-1]+[(',',FR,c)]; head+=words(an,FR,c)
    if kind=='see':
        return head,[[('см.',FI,BLACK)]]+words(p,FR,BLACK)
    fp=FLAGP.get((l1,l2 if kind==2 else None),set())
    tail=seg_pages(p,colored,fp)
    if xr:
        if tail: tail[-1]=tail[-1]+[('.',FR,BLACK)]
        tail+=[[('См.',FI,BLACK)],[('также',FI,BLACK)]]+words(xr,FR,BLACK)
    return head,tail
def tw_len(tok): return sum(f.text_length(s,SIZE) for s,f,c in tok)
SP=FR.text_length(' ',SIZE); GW=FR.text_length(GAP,SIZE)
def layout_lines(head,tail,ind,wrap):
    """greedy: returns list of (x_indent, [(tok, gap_before)])"""
    lines=[]; cur=[]; x=ind; width=COLW
    seq=[(tk,SP) for tk in head]+[(tk,GW if i==0 else SP) for i,tk in enumerate(tail)]
    for n,(tk,g) in enumerate(seq):
        w=tw_len(tk); gb=g if cur else 0
        if cur and x+gb+w>width:
            lines.append((ind if not lines else wrap,cur)); cur=[]; x=wrap; gb=0
        cur.append((tk,gb)); x+=gb+w
    if cur: lines.append((ind if not lines else wrap,cur))
    return lines

class Doc:
    def __init__(s,firstpage):
        s.doc=pymupdf.open(); s.first=firstpage; s.page=None; s.writers={}
    def num(s): return s.first+s.doc.page_count-1
    def new_page(s,sec,title_page=False,no_header=False):
        s.flush(); s.page=s.doc.new_page(width=W,height=H); s.writers={}
        n=s.num(); odd=n%2==1
        if not no_header:
            if odd: x0,x1=51.02,419.53; ht=HEADI[sec]; hf=FI
            else:   x0,x1=48.19,416.69; ht='Приложения'; hf=FR
            s.text((x0+x1)/2-hf.text_length(ht,9)/2,20.6+9*0.69+1.2,ht,hf,9)
            ns=str(n)
            s.text(x1-FR.text_length(ns,8) if odd else x0,(20.8 if odd else 23.7)+8*0.69+1,ns,FR,8)
            for y in (34.1,34.93): s.page.draw_line((x0,y),(x1,y),width=0.167,color=BLACK)
    def text(s,x,y,t,font,size,color=BLACK):
        w=s.writers.setdefault(color,pymupdf.TextWriter(s.page.rect))
        # п. 37: ударение (U+0301) над прописной поднимаем отдельно, иначе знак налезает на букву
        if '\u0301' in t and re.search('[А-ЯЁ]\u0301',t):
            parts=re.split('(?<=[А-ЯЁ])\u0301',t); cx=x
            for i,pt in enumerate(parts):
                if pt: w.append((cx,y),pt,font=font,fontsize=size)
                cx+=font.text_length(pt,size)
                if i<len(parts)-1:
                    cap=pt[-1]; d=(font.text_length(cap,size)-font.text_length(cap.lower(),size))/2
                    w.append((cx-d+size*0.03,y-size*0.3),'\u0301',font=font,fontsize=size)
            return
        w.append((x,y),t,font=font,fontsize=size)
    def flush(s):
        for c,w in s.writers.items(): w.write_text(s.page,color=c)
        s.writers={}
def render(path,colored,newheads=None,legend=None,firstpage=None):
    D=Doc(firstpage or FIRSTPAGE)
    for si,s in enumerate(SECS):
        D.new_page(s,title_page=True,no_header=(si==0))
        caps=CAPS[s]; y=(133.3 if len(caps)==2 else 157.7)+13*FR.ascender
        for ln in caps:
            D.text(W/2-FR.text_length(ln,13)/2,y,ln,FR,13); y+=24.8
        bot=BOT
        if si==0:   # сноска о жирных номерах
            last=caps[-1]; xe=W/2+FR.text_length(last,13)/2
            D.text(xe+0.5,y-24.8-6,'1',FR,7)
            D.page.draw_line((48.19,516.2),(99.2,516.2),width=0.4)
            fy=533.8+9*0.69+2; D.text(62.4,fy-2.5,'1',FR,5.5)
            # перенос сноски по ширине страницы
            wl=FOOT.split(' '); line=''; xx=66
            for w_ in wl:
                tst=(line+' '+w_).strip()
                if FR.text_length(tst,9)>(421.5-xx): D.text(xx,fy,line,FR,9); fy+=12.4; line=w_; xx=48.19
                else: line=tst
            D.text(xx,fy,line,FR,9)
            bot=505
        col=0; yb=TITLE_TOP_TEXT; col_start=TITLE_TOP_TEXT; letter=None
        for k,blk in NL[s]:
            L=(k[:1] or '?').upper(); fl=L!=letter; letter=L
            for bi,(kind,t,p,l1,l2) in enumerate(blk):
                head,tail=entry_tokens(kind,t,p,l1,l2,colored,newheads,fl and bi==0)
                ind,wrap=(IND2,WRAP2) if kind==2 else (IND1,WRAP1)
                for lx,toks in layout_lines(head,tail,ind,wrap):
                    if yb>bot:
                        if col==0: col=1; yb=col_start
                        else:
                            D.new_page(s); col=0; col_start=TOP0; yb=TOP0; bot=BOT
                    x=COLX[col]+lx
                    for tk,gb in toks:
                        x+=gb
                        for st,f,c in tk:
                            D.text(x,yb,st,f,SIZE,c); x+=f.text_length(st,SIZE)
                    yb+=LEAD
    D.flush()
    D.doc.save(path,garbage=3,deflate=True)
    return D.doc.page_count
Doc.page_top=True
FIRSTPAGE=globals().get('FIRSTPAGE',415)
if __name__=='__main__':
    print(render('/tmp/b1/index_plain2.pdf',False))
