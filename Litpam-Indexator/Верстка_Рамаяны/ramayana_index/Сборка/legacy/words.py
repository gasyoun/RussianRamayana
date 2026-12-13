import pdfplumber, json, logging
logging.disable(logging.CRITICAL)
pdf=pdfplumber.open('/tmp/b2/II.pdf')
out=[]
for i,p in enumerate(pdf.pages):
    ws=p.extract_words(use_text_flow=True,keep_blank_chars=False,extra_attrs=['fontname','size'])
    out.append([[w['text'],round(w['x0'],2),round(w['top'],2),round(w['x1'],2),round(w['bottom'],2),w['fontname'][-12:],round(w['size'],1)] for w in ws])
json.dump(out,open('/tmp/b2/words.json','w'),ensure_ascii=False)
print(len(out))
