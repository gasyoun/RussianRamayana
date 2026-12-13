import json,re,collections
mk=json.load(open('/tmp/w/mkp_I.json'))
txt=json.load(open('/tmp/w/mk_I.json.Story_u80a.xml.txt.json'))['text']
mpos=collections.defaultdict(list)
for x in mk:
    if x['story']=='Story_u80a.xml': mpos[x['pos']].append(tuple(t[2:] for t in x['topic']))
def stem(w):
    m=re.match(r'^(.*?)([аяьйиыоеуюё]{1,2})$',w)
    return m.group(1) if m and len(m.group(1))>=3 else w
def occ(word):
    st=stem(word)
    return [m.start() for m in re.finditer(r'(?<![а-яёА-ЯЁ])'+re.escape(st)+r'(?:[а-яё]{0,3})(?![а-яё])',txt)]
names=['Рама','Индра','Сита','Лакшмана','Дашаратха','Вишвамитра','Васиштха','Бхарата','Каусалья','Кайкейи','Брахма','Вишну','Шива','Агни','Варуна','Марича','Джанака','Сагара','Ганга','Равана','Гаутама','Кама','Кубера','Яма','Сугрива','Хануман']
res={}
for n in names:
    o=occ(n)
    hit=0; wrong=collections.Counter(); unmarked=[]
    for p in o:
        tops=[t for q in range(p-2,p+2) for t in mpos.get(q,[])]
        if tops:
            hit+=1
            for t in tops:
                if not t[0].startswith(n): wrong[t[0]]+=1
        else: unmarked.append(txt[max(0,p-40):p+30].replace('\n',' / '))
    res[n]=dict(total=len(o),marked=hit,wrong=dict(wrong),unmarked_sample=unmarked[:6])
    print(n,len(o),hit,dict(wrong.most_common(4)))
json.dump(res,open('/tmp/w/cov_I.json','w'),ensure_ascii=False,indent=1)
