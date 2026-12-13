import json,difflib
M={}
for B in ('b1','b2'):
    a=json.load(open(f'/tmp/{B}/toks.json')); b=json.load(open(f'/tmp/par/{B}/toks.json'))
    def seq(P): return [(int(p),i,t['n']) for p in sorted(P,key=int) if P[p]['sec'] in ('notes','dict') for i,t in enumerate(P[p]['toks'])]
    sa,sb=seq(a),seq(b)
    sm=difflib.SequenceMatcher(None,[x[2] for x in sa],[x[2] for x in sb],autojunk=False)
    mp={}
    for bl in sm.get_matching_blocks():
        for k in range(bl.size): mp[f'{sa[bl.a+k][0]}|{sa[bl.a+k][1]}']=[sb[bl.b+k][0],sb[bl.b+k][1]]
    # translation/art: identity
    for p in a:
        if a[p]['sec'] in ('tr','art'):
            for i in range(len(a[p]['toks'])): mp[f'{p}|{i}']=[int(p),i]
    M[B]=mp
    print(B,'mapped',len(mp),'of',sum(len(a[p]['toks']) for p in a))
json.dump(M,open('/tmp/par/oldnew_map.json','w'))
