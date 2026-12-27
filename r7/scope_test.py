"""Net-demand regression cases and two lower/upper cut calculations."""
from collections import Counter
from fractions import Fraction as F
from itertools import product, permutations
from math import ceil, floor
from compare import load, paths
from range_test import check
from unified import on_example
if not __debug__: raise RuntimeError("Enable assertions")

def rescore(o,start=None):
    # No virtual edges or leaves are available to this scorer.
    triple,error,trace=on_example(o,start)
    assert check(o,triple)==o['D']*error<=o['D']
    return error,trace

def examples():
    for name,n,start_error,optimum in [
        ('forwarding',2,F(9,25),F(9,25)),
        ('forwarding_defect',12,F(5,4),F(1,2))]:
        o=load(name+'.json')
        E=dict(enumerate(o['edges']))
        D=o['D']
        initial=o['initial']
        triples=list(product(*(paths(E,o['source'],t) for t in o['sinks'])))
        assert len(triples)==n
        assert min(F(check(o,p),D) for p in triples)==optimum
        assert F(check(o,initial),D)==start_error
        for i,(_,_,x) in E.items():
            assert floor(F(x,D))<=sum(i in p for p in initial)<=ceil(F(x,D))
        if name=='forwarding':
            assert all(0 in a and 0 in q for a,b,q in triples)
        else:
            assert [0 in p for p in initial]==[False,False,True]
        err,trace=rescore(o,initial)
        assert err==optimum
        assert [row['kind'] for row in trace]==(['blue'] if name=='forwarding_defect' else [])
        rescore(o)
        print(name,'triples',n,'start',start_error,'repaired',err,'optimum',optimum)

def net_templates():
    # All nonnegative integral loads on the six forward arcs among s and
    # three ordered destinations. Count assignments separately for each order.
    stats=Counter()
    for D in range(1,6):
        for d in range(1,D+1):
            demand=dict(A=D,B=D,Q=d)
            for x,y,z in permutations('ABQ'):
                for a in range(demand[z]+1):
                    for b in range(demand[z]-a+1):
                        c=demand[z]-a-b
                        for t in range(demand[y]+c+1):
                            E=[('s',x,demand[x]+b+t),('s',y,demand[y]+c-t),
                               ('s',z,a),(x,y,t),(x,z,b),(y,z,c)]
                            obj=dict(D=D,d=d,source='s',sinks=list('ABQ'),edges=E)
                            rescore(obj)
                            stats[int(b+t>0)+int(c>0)]+=1
    assert all(stats[n] for n in (0,1,2))
    print('ordered assignments',sum(stats.values()),'by number forwarding',sorted(stats.items()))

def lift():
    o=load('both_need_lift.json')
    D=o['D']
    E=[(a,b,F(x,D)) for a,b,x in o['edges'] if a not in ('s','z') and b!='z']
    b={'v':2,'H':2,'w':-1,'A':-1,'B':-1,'Q':-1}
    sets=[{'A','H','m','v'},{'A','B','H','m','v'}]
    for U in sets:
        d=sum(b.get(v,0) for v in U)
        d+=sum(floor(x) for a,h,x in E if a not in U and h in U)
        d-=sum(ceil(x) for a,h,x in E if a in U and h not in U)
        assert d==1 and ('v','w',F(1)) in E and 'v' in U and 'w' not in U
        print('ordinary Y deficit',sorted(U),d,'with raised vw',d-1)
    error,trace=rescore(o,o['initial'])
    assert error==F(7,8) and trace[0]['kind']=='two'

if __name__=='__main__':
    examples()
    net_templates()
    lift()
