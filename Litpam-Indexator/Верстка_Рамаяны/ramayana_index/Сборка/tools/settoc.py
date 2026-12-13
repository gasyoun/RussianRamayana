import sys,pymupdf
pr,ck=sys.argv[1],sys.argv[2]
toc=pymupdf.open(pr).get_toc(simple=True)
d=pymupdf.open(ck)
CAPS={'Указатель имен':'УКАЗАТЕЛЬ ИМЕН','Указатель географических':'УКАЗАТЕЛЬ ГЕОГРАФИЧЕСКИХ','Предметно-терминологический':'ПРЕДМЕТНО-ТЕРМИНОЛОГИЧЕСКИЙ','Указатель флоры':'УКАЗАТЕЛЬ ФЛОРЫ','Содержание':'СОДЕРЖАНИЕ'}
def find(cap,start):
    for i in range(start,d.page_count):
        if cap in d[i].get_text()[:400]: return i+1
new=[[1,'Как читать',1]]
for l,t,p in toc:
    q=p+1
    for k,cap in CAPS.items():
        if t.startswith(k): q=find(cap,p-1) or q
    new.append([l,t,q])
# п. 40: закладка слоя «Параллели» из проверочного файла сохраняется
old=d.get_toc(simple=True); keep=[];on=False
for l,t,p in old:
    if l==1: on=t.startswith('Слой «Параллели»')
    if on: keep.append([l,t,p])
new+=keep
d.set_toc(new); d.saveIncr()
print(new[-5:])
