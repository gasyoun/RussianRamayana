import json,re,collections,sys
mk=json.load(open('/tmp/w/mkp_I.json'))
def sec(p):
    if p is None: return '?'
    return 'tr' if p<=258 else 'art' if p<=311 else 'notes' if p<=383 else 'dict' if p<=414 else 'idx'
reg=collections.defaultdict(set); regsec=collections.defaultdict(collections.Counter)
for x in mk:
    for i in range(len(x['topic'])):
        key=tuple(t[2:] for t in x['topic'][:i+1])
    key=tuple(t[2:] for t in x['topic'])
    if x['page']: reg[key].add(x['page']); regsec[key][sec(x['page'])]+=1
    # level1 aggregated
    if len(key)==2 and x['page']: reg[(key[0],)].add(x['page'])
print('topics with markers',len(reg))
print('marker sections',collections.Counter(sec(x['page']) for x in mk))
# appendix-only topics
app_only=[k for k,c in regsec.items() if c['tr']==0]
print('topics only in appendices:',len(app_only), 'of', len(regsec))
by=collections.Counter(k[0][:0] for k in app_only)
json.dump({' / '.join(k):sorted(v) for k,v in reg.items()},open('/tmp/w/regen_I.json','w'),ensure_ascii=False,indent=0)
json.dump([' / '.join(k) for k in app_only],open('/tmp/w/apponly_I.json','w'),ensure_ascii=False,indent=0)
