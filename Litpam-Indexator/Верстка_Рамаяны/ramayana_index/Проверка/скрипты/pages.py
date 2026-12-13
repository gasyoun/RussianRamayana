import pymupdf, json, re, sys
B=sys.argv[1]
d=pymupdf.open(f'/tmp/chk/book{B}.pdf')
toc=d.get_toc()
out={}
for i in range(d.page_count):
    t=d[i].get_text()
    t=t.replace('­','')
    t=re.sub(r'(\w)-\n(\w)',r'\1\2',t)  # dehyphen
    out[i+1]=t
json.dump(dict(pages=out,toc=toc),open(f'/tmp/chk/pages{B}.json','w'),ensure_ascii=False)
