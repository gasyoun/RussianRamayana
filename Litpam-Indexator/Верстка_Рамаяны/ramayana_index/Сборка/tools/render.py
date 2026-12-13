import json,re,html,sys,pymupdf
sys.argv=[sys.argv[0]]
exec(open('/tmp/s/build.py').read().split("if __name__=='__main__':")[0])
FONTDIR='/usr/share/fonts/truetype/liberation'
W,H=467.717,609.449
ML,MR,MT,MB=48,40,52,48
GAP=16
CSS="""
@font-face{font-family:S;src:url(LiberationSerif-Regular.ttf);}
@font-face{font-family:S;src:url(LiberationSerif-Bold.ttf);font-weight:bold;}
@font-face{font-family:S;src:url(LiberationSerif-Italic.ttf);font-style:italic;}
@font-face{font-family:S;src:url(LiberationSerif-BoldItalic.ttf);font-weight:bold;font-style:italic;}
body{font-family:S;font-size:8.6pt;line-height:1.18;}
p{margin:0;padding:0;}
p.l1{margin-left:10pt;text-indent:-10pt;}
p.l2{margin-left:20pt;text-indent:-10pt;}
p.see{margin-left:10pt;text-indent:-10pt;}
p.let{font-weight:bold;font-size:10pt;text-align:center;margin-top:6pt;margin-bottom:3pt;}
h1{font-family:S;font-style:italic;font-weight:normal;font-size:12pt;text-align:center;margin:0 0 4pt 0;}
p.fn{font-size:7.5pt;margin:0 0 8pt 0;}
span.fl{color:#d35400;}
span.nw{background-color:#d8f5d0;}
span.gn{color:#1e7d32;}
"""
def pages_html(pages,colored,flagp=set()):
    out=[]
    for a,b in ranges(pages):
        s=str(a) if a==b else f'{a}–{b}'
        if a>=APP: s=f'<b>{s}</b>'
        if colored and any(x in flagp for x in range(a,b+1)): s=f'<span class="fl">{s}?</span>'
        out.append(s)
    return ', '.join(out)
ANN=json.load(open('/tmp/b1/annotations.json'))
def sec_html(s,colored,newheads=None):
    rows=[]; cur=None
    for k,blk in NL[s]:
        L=(k[:1] or '?').upper()
        if L!=cur:
            cur=L; rows.append(f'<p class="let">{html.escape(L)}</p>')
        for kind,t,p,l1,l2 in blk:
            tt=html.escape(t)
            if colored and newheads is not None and kind==1 and l1 in newheads: tt=f'<span class="gn">{tt}</span>'
            if kind=='see':
                rows.append(f'<p class="see">{tt}  <i>см.</i> {html.escape(p)}</p>')
            elif kind==1:
                an=ANN.get(t) or ANN.get(re.sub(r'_\d+$','',l1))
                if an: tt+=f' ({html.escape(an)})'
                rows.append(f'<p class="l1">{tt}  {pages_html(p,colored,FLAGP.get((l1,None),set()))}</p>')
            else:
                rows.append(f'<p class="l2">{tt}  {pages_html(p,colored,FLAGP.get((l1,l2),set()))}</p>')
    return '\n'.join(rows)
FIRSTPAGE=415
def render(path,colored,newheads=None,legend=None):
    arch=pymupdf.Archive(FONTDIR)
    wr=pymupdf.DocumentWriter(path)
    colw=(W-ML-MR-GAP)/2
    if legend:
        dev=wr.begin_page(pymupdf.Rect(0,0,W,H))
        st=pymupdf.Story(legend,user_css=CSS,archive=arch); st.place(pymupdf.Rect(ML,MT,W-MR,H-MB)); st.draw(dev); wr.end_page()
    for si,s in enumerate(SECS):
        head=f'<h1>{TITLE[s]}</h1>'
        if si==0: head+='<p class="fn">Во всех указателях номера страниц, на которых слово встречается в приложениях (статья П. А. Гринцера, примечания, словарь), набраны жирным шрифтом.</p>'
        body=pymupdf.Story(sec_html(s,colored,newheads),user_css=CSS,archive=arch)
        first=True; more=1
        while more:
            dev=wr.begin_page(pymupdf.Rect(0,0,W,H)); top=MT
            if first:
                hs=pymupdf.Story(head,user_css=CSS,archive=arch)
                _,filled=hs.place(pymupdf.Rect(ML,MT,W-MR,H-MB)); hs.draw(dev); top=filled[3]+4; first=False
            for c in range(2):
                x0=ML+c*(colw+GAP)
                more,_=body.place(pymupdf.Rect(x0,top,x0+colw,H-MB)); body.draw(dev)
                if not more: break
            wr.end_page()
    wr.close()
    d=pymupdf.open(path)
    for i,pg in enumerate(d):
        pg.insert_text((W/2-6,H-26),str(i+FIRSTPAGE),fontsize=8,fontname='tiro')
    d.saveIncr() if False else d.save(path+'.tmp'); d.close()
    import os; os.replace(path+'.tmp',path)
if __name__=='__main__':
    render('/tmp/b1/index_plain.pdf',False)
    print(pymupdf.open('/tmp/b1/index_plain.pdf').page_count)
