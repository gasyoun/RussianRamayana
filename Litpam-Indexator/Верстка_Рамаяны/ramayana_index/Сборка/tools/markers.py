import sys,re,json
import xml.etree.ElementTree as ET
res=[]
for f in sys.argv[2:]:
    root=ET.parse(f).getroot()
    # linearize story: list of tokens (text or marker)
    toks=[]
    def walk(e,pst=None,cst=None):
        for c in e:
            if c.tag=='ParagraphStyleRange': walk(c,c.get('AppliedParagraphStyle'),cst)
            elif c.tag=='CharacterStyleRange': walk(c,pst,c.get('AppliedCharacterStyle'))
            elif c.tag=='Content': toks.append(('t',c.text or '',pst,cst))
            elif c.tag=='Br': toks.append(('t','\n',pst,cst))
            elif c.tag=='PageReference': toks.append(('m',c.get('ReferencedTopic'),pst,cst))
            else: walk(c,pst,cst)
    walk(root)
    text=''; marks=[]
    for k,v,p,c in toks:
        if k=='t': text+=v
        else: marks.append((len(text),v,c))
    for pos,topic,cst in marks:
        t=topic.split('Topicn',1)[1] if 'Topicn' in topic else topic
        parts=topic.split('Topicn')[1:]
        res.append(dict(story=f.split('/')[-1],pos=pos,topic=[p for p in parts],cst=(cst or '').replace('CharacterStyle/',''),
            before=text[max(0,pos-60):pos],after=text[pos:pos+60]))
    json.dump({'text':text},open(sys.argv[1]+'.'+f.split('/')[-1]+'.txt.json','w'),ensure_ascii=False)
json.dump(res,open(sys.argv[1],'w'),ensure_ascii=False,indent=0)
print(len(res))
