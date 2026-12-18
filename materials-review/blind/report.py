from prepare import D, packet, samples, read
from itertools import combinations
from statistics import mean
import json

J = ['ds','qw','sol','terra']
families = {'deepseek':['ds'],'qianwen':['qw'],'astra':['sol','terra']}
def agreement(a,b):
    assert len(a)==len(b)>0
    po=mean(x==y for x,y in zip(a,b))
    pa,pb=mean(a),mean(b)
    pe=pa*pb+(1-pa)*(1-pb)
    return [po,None if pe==1 else (po-pe)/(1-pe)]

def load_scores(r,j):
    mapping=packet(r,j)
    marks=read(D/f'{j}{r}.json')
    assert marks.keys()==mapping.keys() and len(mapping)==32
    assert all(x in ('00','01','10','11') for x in marks.values())
    return {(m,i):marks[k] for k,(m,_,i,_) in mapping.items()}

def build():
    data=[]
    for r in range(1,4):
        scores={j:load_scores(r,j) for j in J}
        for m,_,i,answer in samples(r):
            votes={j:scores[j][m,i] for j in J}
            groups={f:mean(sum(map(int,votes[j])) for j in js) for f,js in families.items()}
            external=[j for f,js in families.items() if f!=m for j in js]
            data.append(dict(m=m,r=r,i=i,a=answer,v=votes,full=mean(groups.values()),
                             score=mean(x for f,x in groups.items() if f!=m),
                             split=len({votes[j] for j in external})>1))
    pairs=[]
    for j,k in combinations(J,2):
        for d in (0,1):
            values=lambda name:[int(x['v'][name][d]) for x in data]
            pairs.append([j,k,d,*agreement(values(j),values(k))])
    return data,pairs

if __name__=='__main__':
    data,pairs=build()
    lines=lambda name:[line[4:] for line in (D.parent/name).read_text(encoding='utf8').splitlines() if line[:2].isdigit()]
    payload=json.dumps([data,pairs,lines('cross.txt'),lines('rubric.md')],ensure_ascii=False).replace('<',r'\u003c')
    (D.parent/'blind.html').write_text((D/'page.template').read_text(encoding='utf8').replace('/*DATA*/',payload),encoding='utf8',newline='\n')
    for m in ('deepseek','qianwen','doubao','astra'):
        sub=[x for x in data if x['m']==m]
        print(m,[sum(x['score'] for x in sub if x['r']==r) for r in range(1,4)],mean(x['full'] for x in sub)*8)
    print(sum(x['split'] for x in data),pairs)
