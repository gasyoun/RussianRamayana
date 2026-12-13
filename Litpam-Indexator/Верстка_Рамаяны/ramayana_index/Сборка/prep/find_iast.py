import json,re,sys
sys.path.insert(0,'.')
from stress import syl,place
T=(open('f1.txt').read()+open('f2.txt').read()).replace('­','').replace('\n',' ')
T=re.sub(r'\s+',' ',T)
LAT='A-Za-zĀāĪīŪūṚṛṜṝḶḷṄṅn̄ÑñṬṭḌḍṆṇŚśṢṣḤḥṂṃ\\-'
# translit cyr->rough latin to compare
tr=dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя',['a','b','v','g','d','e','e','zh','z','i','y','k','l','m','n','o','p','r','s','t','u','f','h','c','ch','sh','shch','','y','','e','yu','ya']))
def sk(w):
    import unicodedata
    w=unicodedata.normalize('NFD',w.lower()); w=''.join(c for c in w if not unicodedata.combining(c))
    w=w.replace('ś','sh').replace('ṣ','sh').replace('c','ch').replace('j','dzh').replace('y','')
    return re.sub('[^a-z]','',w)
def ck(w):
    w=''.join(tr.get(c,'') for c in w.lower())
    return w.replace('y','').replace('j','')
def find(hw):
    st=hw[:max(4,len(hw)-2)]
    res=[]
    for m in re.finditer(re.escape(st)+r'[а-яё]*[^()]{0,40}?\(([' +LAT+r'\s]+?)[\s)…—,]',T):
        cand=m.group(1).strip().split()
        for c in cand:
            c2=c.strip('-')
            a,b=sk(c2),ck(hw)
            if a[:4]==b[:4]: res.append(c2)
    return res
if __name__=='__main__':
    for w in sys.argv[1:]: print(w,find(w))
