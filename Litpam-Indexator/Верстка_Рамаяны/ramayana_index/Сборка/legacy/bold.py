import re,sys,collections
f=sys.argv[1]
sec=None; stats=collections.Counter(); only=collections.defaultdict(list); lvl1=None
for line in open(f):
    m=re.match(r'\[([^\]]*)\] (.*)',line.rstrip('\n'))
    if not m: continue
    st,txt=m.groups()
    if 'Общее название' in st: sec=txt.split()[1] if len(txt.split())>1 else txt; continue
    if 'Level' not in st: continue
    lvl=2 if 'Level2' in st else 1
    t=re.sub(r'\*\*(.)\*\*',r'\1',txt,count=1) if re.match(r'\*\*.\*\*',txt) else txt
    nums=re.findall(r'(\*\*)?(\d+)(\*\*)?',t)
    if 'См.' in t or ' см. ' in t: stats[(sec,'see')]+=1; continue
    if not nums: stats[(sec,'nopages')]+=1; continue
    b=[n for n in nums if n[0]]; r=[n for n in nums if not n[0]]
    stats[(sec,'lvl%d'%lvl)]+=1
    if not r:
        stats[(sec,'only_bold_lvl%d'%lvl)]+=1
        if lvl==1: only[sec].append(re.split(r'\s{2}|\s\*\*|\s\d',t.replace('**',''))[0])
for k,v in sorted(stats.items()): print(k,v)
for s,l in only.items(): print(s,len(l),'; '.join(l[:70]))
