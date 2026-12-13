import re,json
SECN={'N':'Имена','G':'География','S':'Предметный','F':'Флора и фауна'}
def load_kb():
    E={}; order=[]
    for fn in ('kb_names','kb_geo','kb_subj','kb_flora'):
        for ln in open(f'/tmp/s3/{fn}.txt',encoding='utf-8'):
            ln=ln.rstrip('\n')
            if not ln.strip() or ln.startswith('#'): continue
            raw=ln.split('|')
            OPTW=('lower','owner','owneronly','midonly','exact','exact-lc','exactplural','lower-only','container','alias','need-cue')
            def isopt(x): return x.strip() and all(w in OPTW or w.startswith('cue') or w.startswith('not-after:') or w.startswith('neg-near:') or w.startswith('neg-form:') or w.startswith('req-form:') or w.startswith('tr-form:') for w in x.split())
            opts=[x.strip() for x in raw[3:] if isopt(x)]
            raw=[x for k,x in enumerate(raw) if k<3 or not isopt(x)]
            f=raw+['']*6
            sec,head,ann,al,ep=[x.strip() for x in f[:5]]; opt=' '.join(opts+[x.strip() for x in f[5:] if x.strip()])
            key=head
            disp=re.sub(r'#\w+','',head).strip()
            e={'key':key,'sec':SECN[sec],'disp':disp,'ann':ann,'aliases':[a.strip() for a in al.split(';') if a.strip()],
               'l2':{},'opts':opt.split(),'cue':[],'ref_l2':[]}
            for o in e['opts']:
                if o.startswith('cue:'): e['cue']=[c for c in o[4:].split(',') if c]
                if o.startswith('cue-neg:'): e['cueneg']=[c for c in o[8:].split(',') if c]
            for x in ep.split(';'):
                x=x.strip()
                if not x: continue
                if '=' in x: d,pats=x.split('=',1); pats=[p.strip() for p in pats.split('/') if p.strip()]
                else: d,pats=x,[re.sub(r'#\w+','',x)]
                d=d.strip()
                if '#' in d: d=d.split('#')[0].strip()
                pats=[re.sub(r'#\w+','',p) for p in pats]
                e['l2'][d]=pats
            if key in E: key=key+'_dup'
            E[key]=e; order.append(key)
    SH=[]
    for ln in open('/tmp/s3/kb_shared.txt',encoding='utf-8'):
        if not ln.strip() or ln.startswith('#'): continue
        a,c=ln.rsplit(':',1); d,pats=a.split('=',1)
        SH.append({'disp':d.strip(),'pats':[p.strip() for p in pats.split('/') if p.strip()],'cands':[x.strip() for x in c.split(',') if x.strip()]})
    return E,SH
if __name__=='__main__':
    E,SH=load_kb(); print(len(E),len(SH))
    import collections; print(collections.Counter(e['sec'] for e in E.values()))
    print([k for k in E if k.endswith('_dup')])
    bad=[(s['disp'],c) for s in SH for c in s['cands'] if c not in E]; print('missing shared',bad)
