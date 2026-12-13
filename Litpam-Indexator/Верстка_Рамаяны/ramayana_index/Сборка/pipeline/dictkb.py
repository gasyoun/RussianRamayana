import json,re
GEO=r'^(совр|древн\w* (стран|царств|город)|стран|город|столиц|рек|рекa|озер|гор[аыу]? |гор$|горн|лес|местност|селени|обител|област|материк|мест[оа] паломничества|священн\w* (рек|город|мест|гор|озер)|подводн\w* гор|мифическ\w* гор|легендарн\w* город|небесн\w* сад|часть леса|название (город|рек|горы)|одн\w* из (сам|рек|гор|стран|город)|южн\w* Индия|иное название (горы|города|реки)|другое название (горы|города|реки)|одно из названий (города|реки)|в греческих)'
EPI=r'^(эпитет|патроним|одно из (имен|именований|названий)|один из эпитетов|второе имя|другое (имя|название)|иное название|собственное имя)\s+(.*)'
def short(v):
    v=re.split(r'[;(]|\.\s',v)[0].strip()
    parts=[p.strip() for p in v.split(',')]
    a=parts[0]
    return a
for b in ('b1','b2'):
    D=json.load(open(f'/tmp/{b}/dict_ann.json'))
    out={}
    for k,v in D.items():
        v2=v.replace('\xad','')
        m=re.match(EPI,v2)
        sec='G' if re.match(GEO,v2) else 'N'
        ref=None
        if m:
            caps=re.findall(r'[А-ЯЁ][а-яё]+(?:/[А-ЯЁ][а-яё]+)?',m.group(m.lastindex).split(',')[0].split('(')[0])
            ref=caps[-1] if caps else None
        out[k]={'sec':sec,'ann':short(v2),'ref':ref,'full':v2[:200]}
    json.dump(out,open(f'/tmp/{b}/dkb.json','w'),ensure_ascii=False)
    print(b,len(out),sum(1 for x in out.values() if x['ref']),sum(1 for x in out.values() if x['sec']=='G'))
