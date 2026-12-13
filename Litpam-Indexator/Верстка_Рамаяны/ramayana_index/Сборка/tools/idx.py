import sys,re,json
import xml.etree.ElementTree as ET
BOLD={'Страница в комментарии','myBoldChars','ListLetter','термин_bold'}
def paras(f):
    root=ET.parse(f).getroot()
    out=[]
    for ps in root.iter('ParagraphStyleRange'):
        pst=ps.get('AppliedParagraphStyle','').replace('ParagraphStyle/','')
        runs=[]
        for cs in ps:
            if cs.tag!='CharacterStyleRange': continue
            cst=cs.get('AppliedCharacterStyle','').replace('CharacterStyle/','')
            bold= cst in BOLD or 'Bold' in (cs.get('FontStyle') or '')
            for el in cs:
                if el.tag=='Content': runs.append((el.text or '',bold,cst))
                elif el.tag=='Br':
                    out.append((pst,runs)); runs=[]
        out.append((pst,runs))
    return [(p,r) for p,r in out if ''.join(t for t,_,_ in r).strip()]
if __name__=='__main__':
    for p,r in paras(sys.argv[1]):
        s=''.join(('**'+t+'**' if b and t.strip() else t) for t,b,c in r)
        s=s.replace('****','')
        print(f'[{p}] {s}')
