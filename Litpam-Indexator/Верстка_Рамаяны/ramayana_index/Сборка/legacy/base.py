import json,re,collections
mk=json.load(open('/tmp/b2/mkloc.json'))
P=json.load(open('/tmp/b2/toks.json'))
SEC={'a':'Имена','b':'География','c':'Предметный','d':'Флора и фауна'}
def nz(s): return re.sub(r'[^а-яёa-z̀-ͯ]','',s.lower().replace('\xad','').replace('ё','е'))
paths=collections.Counter(tuple(x['topic']) for x in mk)
entries={}  # key l1 raw -> {sec, l2:set, surf:Counter, l2surf}
for path,cnt in paths.items():
    l1=path[0]; k=l1[0]; name=l1[2:]
    e=entries.setdefault(name,{'sec':SEC[k],'l2':{},'cnt':0})
    if len(path)==1: e['cnt']+=cnt
    else:
        e['l2'][path[1][2:]]=e['l2'].get(path[1][2:],0)+cnt
# surface harvest
surf=collections.defaultdict(collections.Counter)
for x in mk:
    if not x['loc']: continue
    p,k=x['loc']; toks=P[str(p)]['toks']
    term=x['topic'][-1][2:]
    term_clean=re.sub(r'\(.*?\)|\[.*?\]|[_=]\d','',term).split(', или')[0].split(' или ')[0].strip(' ,')
    nw=max(1,len(term_clean.split()))
    s=' '.join(t['t'] for t in toks[k:k+nw])
    surf[(x['topic'][0][2:], term)][re.sub(r'[,.;:!?“„«»"\)\(]','',s)]+=1
json.dump({'entries':entries,'surf':{f'{a}|||{b}':dict(c) for (a,b),c in surf.items()}},open('/tmp/b2/base0.json','w'),ensure_ascii=False,indent=0)
print(len(entries), sum(len(e['l2']) for e in entries.values()))
for n in ['Рама_1','Индра','Сита_1']:
    print(n, entries[n]['cnt'], list(entries[n]['l2'].items())[:20])
    print([ (k.split('|||')[1],dict(list(v.items())[:4])) for k,v in json.load(open('/tmp/b2/base0.json'))['surf'].items() if k.startswith(n+'|||')][:12])
