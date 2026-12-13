import sys,json,re,pdfplumber,logging
logging.disable(logging.CRITICAL)
pdfp,outd,B=sys.argv[1],sys.argv[2],sys.argv[3]
RNG={'b1_old':[('tr',7,258),('art',260,311),('notes',312,383),('dict',384,406)],
     'b2_old':[('tr',7,488),('notes',490,589),('dict',590,613)],
     'b1':[('tr',7,258),('art',260,311),('notes',312,397),('dict',398,420)],
     'b2':[('tr',7,488),('notes',490,598),('dict',599,622)]}[B]
def sec(p):
    for s,a,b in RNG:
        if a<=p<=b: return s
pdf=pdfplumber.open(pdfp); W=[]
for i,p in enumerate(pdf.pages):
    if not sec(i+1): W.append([]); continue
    ws=p.extract_words(use_text_flow=True,keep_blank_chars=False,extra_attrs=['fontname','size'])
    W.append([[w['text'],round(w['x0'],2),round(w['top'],2),round(w['x1'],2),round(w['bottom'],2),w['fontname'][-12:],round(w['size'],1)] for w in ws])
json.dump(W,open(f'{outd}/words.json','w'),ensure_ascii=False)
def nz(s): return re.sub(r'[^а-яёa-z̀-ͯ]','',s.lower().replace('\xad','').replace('ё','е'))
pages={}
for i,ws in enumerate(W):
    p=i+1; s=sec(p)
    if not s: continue
    toks=[]
    ws=[w for w in ws if w[2]>45]
    ws=[w for w in ws if not (w[6]<=8.5 and re.fullmatch(r'\d+',w[0]))]
    j=0
    while j<len(ws):
        w=ws[j]; text=w[0]; boxes=[w[1:5]]
        while (text.endswith('\xad') or (text.endswith('-') and len(text)>1 and text[-2].isalpha())) and j+1<len(ws) and ws[j+1][2]>w[2]+3:
            j+=1; text=text.rstrip('\xad').rstrip('-')+ws[j][0]; boxes.append(ws[j][1:5]); w=ws[j]
        toks.append({'t':text,'n':nz(text),'b':boxes,'y':boxes[0][1],'it':'Italic' in ws[j][5]})
        j+=1
    pages[p]={'sec':s,'toks':toks}
json.dump(pages,open(f'{outd}/toks.json','w'),ensure_ascii=False)
print(B,len(pages), sum(len(v['toks']) for v in pages.values()))
