import json,re,sys
sys.path.insert(0,'/tmp/s3')
def nz(s): return re.sub(r'[^а-яё]','',s.lower().replace('ё','е'))
END=['ами','ями','ого','его','ому','ему','ыми','ими','ою','ею','ой','ей','ом','ем','ам','ям','ах','ях','ов','ев','ью','ия','ии','ию','ие','ья','ьи','ий','ый','ая','ое','ые','ых','их','ым','им','ую','а','я','ы','и','е','у','ю','о','ь','й']
def ustem(w):
    for e in END:
        if w.endswith(e) and len(w)-len(e)>=3: return w[:-len(e)]
    return w
DK=set()
for b in ('b1','b2'):
    for k in json.load(open(f'/tmp/{b}/dkb.json')):
        for part in re.split(r',\s*или\s+|\s+или\s+|,\s*',k):
            DK.add(ustem(nz(part)).rstrip('ь'))
for b in ('b1','b2'):
    o=json.load(open(f'/tmp/{b}/cand_all.json'))
    A=[x for x in o if (x['mid']>0 and (not x['known'] or x['mid']>=1)) or (not x['known'] and x['ls']>0)]
    res=[x for x in A if x['k'].rstrip('ь') not in DK]
    res.sort(key=lambda x:x['k'])
    print(b,len(A),len(res))
    print('; '.join(f"{','.join(list(x['forms'])[:2])} {x['mid']}/{x['ls']}/{x['low']}{'K' if x['known'] else ''}" for x in res))
