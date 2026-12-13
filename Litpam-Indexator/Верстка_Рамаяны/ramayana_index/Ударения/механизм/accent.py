# Ударения в заглавных словах указателей (п. 37). Включение: cfg.ACCENT
import re,json,unicodedata,os
ACC='́'
_V={'a':1,'ā':2,'i':1,'ī':2,'u':1,'ū':2,'ṛ':1,'ṝ':2,'ḷ':1,'e':2,'o':2,'ai':2,'au':2}
_ASP=('kh','gh','ch','jh','ṭh','ḍh','th','dh','ph','bh')
def _toks(w):
    w=unicodedata.normalize('NFC',w.lower()).replace('n̄','ṅ').replace('-','')
    r=[];i=0
    while i<len(w):
        two=w[i:i+2]
        if two in ('ai','au'): r.append(('V',two));i+=2;continue
        if w[i] in _V: r.append(('V',w[i]));i+=1;continue
        if two in _ASP: r.append(('C',two));i+=2;continue
        if w[i].isalpha(): r.append(('C',w[i]))
        i+=1
    return r
def syl(w):
    t=_toks(w); vs=[k for k,x in enumerate(t) if x[0]=='V']; out=[]
    for n,k in enumerate(vs):
        nxt=vs[n+1] if n+1<len(vs) else len(t)
        cons=[t[q][1] for q in range(k+1,nxt)]
        heavy=_V[t[k][1]]==2 or (n+1<len(vs) and len(cons)>=2) or any(c in 'ṃḥ' for c in cons)
        out.append((t[k][1],heavy))
    return out
def rule(w):
    s=syl(w); n=len(s)
    if n==0: return None,s,''
    if n==1: return 0,s,'односложное'
    if s[n-2][1]: return n-2,s,'предпоследний слог долгий'
    if n>=3 and s[n-3][1]: return n-3,s,'третий от конца долгий'
    if n>=4: return n-4,s,'четвертый от конца'
    return 0,s,'первый слог'
_CV='аеиоуыэюяё'
def nuclei(ru,s):
    low=ru.lower(); pos=[i for i,c in enumerate(low) if c in _CV]; vl=[x[0] for x in s]
    nuc=[];i=0;j=0
    while i<len(pos):
        p=pos[i]
        if j<len(vl) and vl[j]=='au' and i+1<len(pos) and pos[i+1]==p+1 and low[p+1]=='у': nuc.append(p);i+=2;j+=1;continue
        nuc.append(p);i+=1;j+=1
    return nuc
def place(ru,ia):
    """-> (слово с ударением | None, пояснение, нужно_проверить)"""
    k,s,why=rule(ia)
    if k is None: return None,'нет гласных',True
    nuc=nuclei(ru,s)
    if len(s)==1 or len(nuc)<=1: return ru,'односложное — без знака',False
    chk=False
    if len(nuc)!=len(s):
        chk=True; why+=f'; слогов: рус. {len(nuc)}, санскр. {len(s)} — считаю от начала'
        if k>=len(nuc): return None,why,True
    p=nuc[k]
    return ru[:p+1]+ACC+ru[p+1:],why,chk
_D=None
def load():
    global _D
    if _D is not None: return _D
    here=os.path.dirname(os.path.abspath(__file__))
    D={}
    for k,v in json.load(open(f'{here}/dict_iast.json')).items():
        ru=re.sub(r'\s*\d+$','',k).split(',')[0].strip(); ia=v.split(',')[0].strip()
        D.setdefault(ru,(ia,'Словарь'))
        rw=[x for x in ru.split() if x!='и']; iw=[x for x in ia.split() if x!='ca']
        if len(rw)>1 and len(rw)==len(iw):
            for a,b in zip(rw,iw): D.setdefault(a,(b,'Словарь'))
    for ln in open(f'{here}/iast_manual.txt'):
        if ln.startswith('#') or '|' not in ln: continue
        a,b=ln.rstrip('\n').split('|')[:2]; D.setdefault(a,(b,'вручную'))
    EX={}
    if os.path.exists(f'{here}/accent_exc.txt'):
        for ln in open(f'{here}/accent_exc.txt'):
            if ln.startswith('#') or '|' not in ln: continue
            a,b=ln.rstrip('\n').split('|')[:2]; EX[a]=b
    _D=(D,EX); return _D
def accent_word(w):
    D,EX=load()
    if w in EX: return EX[w],'исключение (утверждено)',False,''
    if w not in D: return None,'',False,''
    ia,src=D[w]
    iw=ia.split()
    r,why,chk=place(w,iw[0]) if len(iw)==1 else (None,'',True)
    return r,why,chk or src=='вручную',src
def accent_head(h):
    """Ставит ударения в санскритских словах заглавной части (до запятой), включая слово в скобках."""
    def rep(m):
        w=m.group(0); r=accent_word(w)[0]
        if r: return r
        r=accent_word(w[0].upper()+w[1:])[0] if w[:1].islower() else None
        return r[0].lower()+r[1:] if r else w
    head,sep,rest=h.partition(',')
    head=re.sub(r'[А-Яа-яЁё]+(?:-[А-Яа-яЁё]+)?',rep,head)
    return head+sep+rest
