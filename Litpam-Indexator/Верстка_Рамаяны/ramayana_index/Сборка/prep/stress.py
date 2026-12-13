import re,json,unicodedata
ACC='́'
V={'a':1,'ā':2,'i':1,'ī':2,'u':1,'ū':2,'ṛ':1,'ṝ':2,'ḷ':1,'e':2,'o':2,'ai':2,'au':2}
ASP=('kh','gh','ch','jh','ṭh','ḍh','th','dh','ph','bh')
def toks(w):
    w=unicodedata.normalize('NFC',w.lower()).replace('n̄','ṅ')
    w=w.replace('-','')
    r=[];i=0
    while i<len(w):
        two=w[i:i+2]
        if two in ('ai','au'): r.append(('V',two));i+=2;continue
        if w[i] in V: r.append(('V',w[i]));i+=1;continue
        if two in ASP: r.append(('C',two));i+=2;continue
        if w[i] in 'ṃḥ': r.append(('C',w[i]));i+=1;continue
        if w[i].isalpha(): r.append(('C',w[i]))
        i+=1
    return r
def syl(w):
    t=toks(w); vs=[k for k,x in enumerate(t) if x[0]=='V']
    out=[]
    for n,k in enumerate(vs):
        nxt=vs[n+1] if n+1<len(vs) else len(t)
        cons=nxt-k-1
        heavy=V[t[k][1]]==2 or (cons>=2 if n+1<len(vs) else cons>=2) or any(t[q][1] in 'ṃḥ' for q in range(k+1,nxt))
        out.append((t[k][1],heavy))
    return out
def stress_index(w):
    s=syl(w); n=len(s)
    if n<=1: return 0 if n else None, 'односложное'
    if s[n-2][1]: return n-2,'предпоследний долгий'
    if n>=3 and s[n-3][1]: return n-3,'третий от конца долгий'
    if n>=4: return n-4,'четвертый от конца'
    return 0,'первый слог'
CV='аеиоуыэюяё'
def ru_nuclei(ru):
    # positions of vowel letters; «ау» after consonant counted as one nucleus when IAST has au — handled by caller
    return [i for i,c in enumerate(ru.lower()) if c in CV]
def place(ru,iast):
    w=iast.split(',')[0].split()[0]
    s=syl(w); k,why=stress_index(w)
    if k is None: return None,'нет гласных'
    pos=ru_nuclei(ru)
    # merge «а у» for au
    nuc=[];j=0;low=ru.lower()
    i=0
    vlist=[x[0] for x in s]
    while i<len(pos):
        p=pos[i]
        if j<len(vlist) and vlist[j]=='au' and i+1<len(pos) and pos[i+1]==p+1 and low[p+1]=='у': nuc.append(p);i+=2;j+=1;continue
        nuc.append(p);i+=1;j+=1
    if len(nuc)!=len(s): return None,f'не совпало число слогов ({len(nuc)} рус. / {len(s)} санскр.)'
    if len(s)==1: return ru,'односложное'
    p=nuc[k]
    return ru[:p+1]+ACC+ru[p+1:],why
if __name__=='__main__':
    for ru,ia in [('Джанака','Janaka'),('Дашаратха','Daśaratha'),('Рама','Rāma'),('Сита','Sītā'),('Каусалья','Kausalyā'),('Вишвамитра','Viśvāmitra'),('Айодхья','Ayodhyā'),('Кришна','Kṛṣṇa'),('Вальмики','Vālmīki'),('Лакшмана','Lakṣmaṇa'),('Бхарата','Bharata'),('Хануман','Hanumat'),('Ракшасы','rākṣasa'),('Васиштха','Vasiṣṭha'),('Шатругхна','Śatrughna')]:
        print(ru,ia,place(ru,ia))
