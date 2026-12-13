import json, sys, re, random
sys.path.insert(0,'/tmp/chk/scr')
from common import *
random.seed(20261211)
# vocab
for B in ['I','II']:
    E=json.load(open(f'/tmp/chk/entries{B}.json'))
    with open(f'/tmp/chk/agent/vocab_{B}.txt','w') as f:
        f.write(f'# Заглавия указателей книги {B} (без страниц). Формат: указатель | заглавие; строки второго уровня с отступом\n')
        for e in E:
            if e['text'].startswith('примечаниях и прил'): continue
            if e['level']==1: f.write(f"{e['index']} | {e['text']}\n")
            else: f.write(f"      — {e['text']}\n")
# forward sample
sample=[]
for B in ['I','II']:
    pages,zones,toc=load_book(B)
    cand=[p for p,z in zones.items() if z in('перевод','статья','примечания','словарь') and len(pages[p].strip())>300]
    n=125
    sample+= [(B,p,zones[p]) for p in sorted(random.sample(cand,n))]
random.shuffle(sample)
batches=[sample[i::10] for i in range(10)]
pg={B:load_book(B)[0] for B in ['I','II']}
for i,b in enumerate(batches):
    b.sort()
    with open(f'/tmp/chk/agent/fwd_batch{i+1}.txt','w') as f:
        for B,p,z in b:
            f.write(f'\n\n######## КНИГА {B}, СТРАНИЦА {p} (раздел: {z}) ########\n')
            f.write(pg[B][p])
json.dump(sample,open('/tmp/chk/agent/sample.json','w'))
# judge batches
J=json.load(open('/tmp/chk/judge_in.json'))
half=[J[0::3],J[1::3],J[2::3]]
for i,h in enumerate(half):
    with open(f'/tmp/chk/agent/judge_batch{i+1}.txt','w') as f:
        for o in h:
            f.write(f"\n=== ID {o['id']} | книга {o['book']} | указатель: {o['index']} | уровень {o['level']} | строка: «{o['entry']}» | статья-родитель: «{o['parent']}» | страница {o['page']} ({o['zone']}) | соседние страницы, где найдено слово: {o['adj']}\n")
            f.write('--- текст страницы ---\n'+pg[o['book']][o['page']]+'\n')
print([len(b) for b in batches],[len(h) for h in half])
