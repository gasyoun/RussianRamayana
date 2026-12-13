import re,json,unicodedata
def entries(fn):
    t=open(fn).read()
    t=t[t.find('СЛОВАРЬ'):]
    t=re.sub(r'­','',t)
    out={}
    for m in re.finditer(r'(?:^|\n)([А-ЯЁ][А-Яа-яЁё\- ,]*?(?:\s*\d)?)\s*\(([A-Za-zĀāĪīŪūṚṛṜṝḶḷṄṅn̄ÑñṬṭḌḍṆṇŚśṢṣḤḥṂṃ\- ,\.]+?)(?:\s*[—–]|\))',t):
        ru=m.group(1).strip(); ia=m.group(2).strip()
        out.setdefault(ru,ia)
    return out
D={}
for f in ('d1r.txt','d2r.txt'):
    for k,v in entries(f).items(): D.setdefault(k,v)
json.dump(D,open('dict_iast.json','w'),ensure_ascii=False,indent=0)
print(len(D)); print(list(D.items())[:15])
