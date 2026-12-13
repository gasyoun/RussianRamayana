import sys,os,shutil,zipfile
from lxml import etree
src,dst,stories,full=sys.argv[1],sys.argv[2],sys.argv[3].split(','),sys.argv[4].split(',') if len(sys.argv)>4 else []
KEEP=('Общее название указателя','Footnote')
tmp=dst+'.d'; shutil.rmtree(tmp,ignore_errors=True)
with zipfile.ZipFile(src) as z: z.extractall(tmp); names=z.namelist()
for st in stories+full:
    f=f'{tmp}/Stories/Story_{st}.xml'; t=etree.parse(f); story=t.getroot().find('Story')
    psrs=story.findall('ParagraphStyleRange'); kept=0
    for p in psrs:
        sty=p.get('AppliedParagraphStyle','')
        if st in full or not any(k in sty for k in KEEP): story.remove(p)
        else: kept+=1
    if not story.findall('ParagraphStyleRange'):
        e=etree.SubElement(story,'ParagraphStyleRange',AppliedParagraphStyle='ParagraphStyle/$ID/NormalParagraphStyle')
        etree.SubElement(e,'CharacterStyleRange',AppliedCharacterStyle='CharacterStyle/$ID/[No character style]')
    t.write(f,xml_declaration=True,encoding='UTF-8',standalone=True)
    print(st,'removed',len(psrs)-kept,'kept',kept)
with zipfile.ZipFile(dst,'w') as z:
    z.write(f'{tmp}/mimetype','mimetype',compress_type=zipfile.ZIP_STORED)
    for n in names:
        if n!='mimetype': z.write(f'{tmp}/{n}',n,compress_type=zipfile.ZIP_DEFLATED)
shutil.rmtree(tmp)
