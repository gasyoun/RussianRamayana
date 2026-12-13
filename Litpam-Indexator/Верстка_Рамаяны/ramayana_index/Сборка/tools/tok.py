import json,re
W=json.load(open('/tmp/b1/words.json'))
def sec(p):
    if 7<=p<=258: return 'tr'
    if 260<=p<=311: return 'art'
    if 312<=p<=383: return 'notes'
    if 384<=p<=406: return 'dict'
    return None
def nz(s): return re.sub(r'[^а-яёa-z̀-ͯ]','',s.lower().replace('\xad','').replace('ё','е'))
pages={}
for i,ws in enumerate(W):
    p=i+1; s=sec(p)
    if not s: continue
    toks=[]
    ws=[w for w in ws if w[2]>45]           # drop running head
    ws=[w for w in ws if not (w[6]<=8.5 and re.fullmatch(r'\d+',w[0]))]  # verse numbers
    j=0
    while j<len(ws):
        w=ws[j]; text=w[0]; boxes=[w[1:5]]
        while (text.endswith('\xad') or (text.endswith('-') and len(text)>1 and text[-2].isalpha())) and j+1<len(ws) and ws[j+1][2]>w[2]+3:
            j+=1; text=text.rstrip('\xad').rstrip('-')+ws[j][0]; boxes.append(ws[j][1:5]); w=ws[j]
        toks.append({'t':text,'n':nz(text),'b':boxes,'y':boxes[0][1],'it':'Italic' in ws[j][5]})
        j+=1
    pages[p]={'sec':s,'toks':toks}
json.dump(pages,open('/tmp/b1/toks.json','w'),ensure_ascii=False)
print(len(pages), sum(len(v['toks']) for v in pages.values()))
