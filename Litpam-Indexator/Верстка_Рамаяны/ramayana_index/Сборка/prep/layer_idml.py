# Абзацы слоя «Параллели» из IDML: python3 layer_idml.py <книга.idml> <папка_книги>  -> <папка>/layer.json
import zipfile,re,json,html,sys
f,outd=sys.argv[1],sys.argv[2]
z=zipfile.ZipFile(f); paras=[]
for n in z.namelist():
    if not n.startswith('Stories/'): continue
    x=z.read(n).decode('utf8')
    if 'Condition/Параллели' not in x: continue
    cur=[]
    for m in re.finditer(r'<CharacterStyleRange([^>]*)>(.*?)</CharacterStyleRange>',x,re.S):
        attrs,body=m.groups()
        if 'Condition/Параллели' not in attrs:
            if cur: paras.append(''.join(cur)); cur=[]
            continue
        for part in re.split(r'(<Br\s*/>)',body):
            if part.startswith('<Br'):
                if cur: paras.append(''.join(cur)); cur=[]
                continue
            cur.append(html.unescape(''.join(re.findall(r'<Content>(.*?)</Content>',part,re.S))))
    if cur: paras.append(''.join(cur))
paras=[{'text':p.strip()} for p in paras if p.strip()]
json.dump(paras,open(f'{outd}/layer.json','w'),ensure_ascii=False,indent=0)
print(len(paras))
