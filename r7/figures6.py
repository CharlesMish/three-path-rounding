"""Numerical checks for the worked repair, in integer ticks. No constructor import."""
from collections import Counter
from itertools import pairwise
from pathlib import Path
import json


def score(paths, D, d, arcs):
    count, load = Counter(), Counter()
    for path, sink, mass in zip(paths, 'ABQ', (D,D,d), strict=True):
        assert path[0] == 's' and path[-1] == sink
        for e in map(''.join,pairwise(path)):
            assert e in arcs
            count[e] += 1
            load[e] += mass
    return count, load, {e: abs(load[e]-x) for e,x in arcs.items()}


def check(D,d,h):
    x = dict(sv=D+d+h, sz=D-2*h, sB=h, vw=d+3*h, vm=D-2*h, mA=D-2*h,
             wz=d-h, wq=4*h, qQ=4*h, zH=D+h, zQ=d-4*h, HB=D-h, HA=2*h)
    div = Counter()
    for (a,b),f in x.items():
        assert f>0
        div[a]+=f
        div[b]-=f
    assert div == Counter(s=2*D+d,A=-D,B=-D,Q=-d)
    c,old,e = score(('szHA','sB','svwzQ'),D,d,x)
    assert all(f//D <= c[a] <= (f+D-1)//D for a,f in x.items())
    assert [a for a in x if e[a]>D]==['sv'] and e['sv']==D+h
    # Exterior. The original tail s now denotes p for sz and sB.
    W=set('vwmqAQ')
    allowed=set('sz')
    assert not W & allowed
    aux={a:f for a,f in x.items() if a[0] not in set('szHABQ')}
    lower=sum(f>D for (a,b),f in aux.items() if a not in W and b in W)
    upper=sum(1+(f>=d) for (a,b),f in aux.items() if a in W and b not in W)
    assert 2+lower-upper==1
    X=allowed
    assert {e for e in x if e!='sv' and e[0] not in X and e[1] in X}=={'wz'}
    assert x['sB']+x['zQ']==d-3*h < x['wz']
    Y=set(div)-X
    U=set('vmAHB')
    edges={a:f for a,f in x.items() if set(a)<=Y}
    L=sum(f//D for (a,b),f in edges.items() if a not in U and b in U)
    out={a:f for a,f in edges.items() if a[0] in U and a[1] not in U}
    assert out=={'vw':d+3*h} and L==0
    assert 2+L-(out['vw']+D-1)//D==1
    assert d<=out['vw']<=D
    newc,new,err=score(('szHA','svwzHB','svwqQ'),D,d,x)
    assert max(err.values())==err['zH']==D-h
    assert newc['vw']==2 and newc['zH']==2 and newc['wz']==1
    if (D,d,h)==(8,5,1):
        data=json.loads(Path(__file__).with_name('both_need_lift.json').read_text())
        assert x=={a+b:f for a,b,f in data['edges']}
        rows=[(a,x[a],old[a],new[a]) for a in ['sv','vw','wz','zH']]
        assert rows==[('sv',14,5,13),('vw',8,5,13),('wz',4,5,8),('zH',9,8,16)]
        print("Figure 5, reference / before / after in eighths",rows)
        print("Maximum error in eighths",max(e.values()),'to',max(err.values()))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    n=0
    for D in range(1,101):
        for d in range(1,D):
            for h in range(1,1+min((d-1)//4,(D-d)//3)):
                check(D,d,h)
                n+=1
    assert n==21700
    print('Appendix A grid triples through denominator 100',n)
    print('Both unit deficits and maximum error 1-epsilon verified.')
