import sys,re
b=sys.argv[1]; pat=sys.argv[2]
pages=open(f'/tmp/w/{b}.txt').read().split('\f')
t=[re.sub(r'\xad','',p) for p in pages]
t=[re.sub(r'-\s*\n\s*','',p) for p in t]
t=[re.sub(r'\s+',' ',p) for p in t]
r=re.compile(pat)
print([i+1 for i,p in enumerate(t) if r.search(p)])
