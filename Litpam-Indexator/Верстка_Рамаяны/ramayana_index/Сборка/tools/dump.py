import sys,re
import xml.etree.ElementTree as ET
f=sys.argv[1]
root=ET.parse(f).getroot()
out=[]
for ps in root.iter('ParagraphStyleRange'):
    pst=ps.get('AppliedParagraphStyle','').replace('ParagraphStyle/','')
    buf=''
    def flush():
        global buf
        out.append((pst,buf)); buf=''
    for cs in ps:
        if cs.tag!='CharacterStyleRange': continue
        cst=cs.get('AppliedCharacterStyle','').replace('CharacterStyle/','')
        fs=cs.get('FontStyle','')
        bold=('Bold' in fs) or ('Bold' in cst) or ('Жир' in cst) or ('bold' in cst.lower())
        for el in cs:
            if el.tag=='Content':
                t=el.text or ''
                buf+= ('**'+t+'**' if bold and t.strip() else t)
            elif el.tag=='Br':
                out.append((pst,buf)); buf=''
            elif el.tag=='PageReference':
                buf+='{M:'+el.get('ReferencedTopic','').split('Topicn')[-1]+'}' if False else '{M}'
    out.append((pst,buf))
for p,t in out:
    if t.strip(): print(f'[{p}] {t}')
