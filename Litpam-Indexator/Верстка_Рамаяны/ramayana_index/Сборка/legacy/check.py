import sys,re,json
sys.path.insert(0,'/tmp/s')
b=sys.argv[1]; idxfile=sys.argv[2]; rng=json.loads(sys.argv[3])  # {"tr":[7,258],"app":[259,383],"dict":[384,414]}
pages=open(f'/tmp/w/{b}.txt').read().split('\f')
T=[]
for p in pages:
    p=p.replace('\xad','')
    lines=p.split('\n')
    # drop running header line
    if lines and re.search(r'\d+\s*$|^\s*\d+',lines[0] if lines else ''): lines=lines[1:]
    p='\n'.join(lines)
    p=re.sub(r'(\w)-\s*\n\s*(\w)',r'\1\2',p)
    p=re.sub(r'\s+',' ',p)
    T.append(p)
def sec(pg):
    for k,(a,z) in rng.items():
        if a<=pg<=z: return k
    return 'other'
def parse_pages(s):
    s=s.replace('*','')
    res=[]
    for m in re.finditer(r'(\d+)(?:\s*[–-]\s*(\d+))?',s):
        a=int(m.group(1)); z=int(m.group(2) or a)
        res+=list(range(a,z+1))
    return res
def stem(w):
    w=w.strip()
    if len(w)<=4: return re.escape(w)
    m=re.match(r'^(.*?)([аяьйиыоеуюё]{1,2})$',w)
    base=m.group(1) if m and len(m.group(1))>=3 else w
    return re.escape(base)
def pattern(term):
    term=re.sub(r'\[.*?\]|\(.*?\)','',term).strip()
    words=[w for w in re.split(r'\s+',term) if w]
    if not words: return None
    pats=[stem(w)+r'[а-яё]{0,4}' for w in words]
    return re.compile(r'(?<![а-яёА-ЯЁ])'+r'\s+'.join(pats)+r'(?![а-яё])')
entries=[]; cur=None
for line in open(idxfile):
    m=re.match(r'\[([^\]]*)\] (.*)',line.rstrip('\n'))
    if not m: continue
    st,txt=m.groups()
    if 'Общее название' in st: section=txt; continue
    lvl=2 if 'Level2' in st else 1
    raw=txt.replace('**','')
    mm=re.match(r'^(.*?)\s{1,3}(\d.*)?$',raw)
    term=re.split(r'\s{2,}|\s(?=\d)',raw)[0].strip()
    rest=raw[len(term):]
    see= 'См.' in raw or ' см. ' in raw
    pgs=parse_pages(rest) if not see else []
    e=dict(lvl=lvl,term=term,pages=pgs,see=see,parent=(cur['term'] if lvl==2 and cur else None),raw=raw)
    if lvl==1: cur=e
    entries.append(e)
out=[]
for e in entries:
    if e['see'] or not e['pages']: continue
    term=e['term']
    term=re.sub(r'_\d|=\d','',term)
    alts=[a.strip() for a in re.split(r',\s*или\s*|,\s*|\s+или\s+',term) if a.strip()]
    found=set()
    for a in alts:
        p=pattern(a)
        if p: found|={i+1 for i,t in enumerate(T) if p.search(t)}
    listed=set(e['pages'])
    miss_found=sorted(x for x in found-listed if sec(x) in ('tr','app'))
    extra=sorted(x for x in listed-found)
    out.append(dict(e,found=sorted(found),notfound_listed=extra,unlisted=miss_found))
json.dump(out,open(sys.argv[4],'w'),ensure_ascii=False,indent=0)
import collections
c=collections.Counter()
for o in out:
    c['entries']+=1
    c['listed']+=len(o['pages'])
    c['listed_notfound']+=len(o['notfound_listed'])
    c['unlisted']+=len(o['unlisted'])
    if o['notfound_listed']: c['entries_with_bad']+=1
    if o['unlisted']: c['entries_with_missing']+=1
print(dict(c))
