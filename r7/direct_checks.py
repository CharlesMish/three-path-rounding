"""Check the common error constant and force a failed exchange with unequal grid gaps."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import ceil, floor
from unified import solve_normalized
from compare import load, modes

if not __debug__: raise RuntimeError('Enable assertions')

def score(E,r,triple):
    used=Counter()
    for path,t,mass in zip(triple,'ABQ',(1,1,r),strict=True):
        v='s'
        for i in path:
            assert i in E and E[i][0]==v and E[i][2]>0
            v=E[i][1]
            used[i]+=mass
        assert v==t
    return max(abs(x-used[i]) for i,(_,_,x) in E.items())

def parallel():
    n=0
    for r in (F(1),F(1,2),F(3,7),F(1,2**70+1)):
        for m in (2,3,4,11,100):
            E={i:('s','A',F(1,m)) for i in range(m)}
            E[m]=('s','B',1)
            E[m+1]=('s','Q',r)
            errors={score(E,r,[[i],[m],[m+1]]) for i in range(m)}
            n+=m
            assert errors=={1-F(1,m)}
            t,e,trace=solve_normalized(E,'s',list('ABQ'),r)
            assert score(E,r,t)==e==1-F(1,m)
    print('Parallel family, triples checked',n,'exact optimum 1 - 1/m')

def varied():
    # The five positive summands of d are independent.  u,b,h replace
    # the three unit shortfalls in (6).  l,q are the two other exit loads.
    cases=Counter()
    for u,b,h,l,q in product((1,2,4),repeat=5):
        d=u+b+h+l+q
        for margin in (0,3,2**61+1):
            D=d+u+h+l+margin
            k=d-b
            a=D+d+u
            r=F(d,D)
            rows=[('s','z',D-u-l),('s','B',l),('s','v',a),
                  ('v','w',d+u+h+l),('v','m',D-h-l),('m','A',D-h-l),
                  ('w','z',k),('w','q',d-q),('z','H',D+h),('z','Q',q),
                  ('H','A',h+l),('H','B',D-l),('q','Q',d-q)]
            # Reindex and optionally subdivide the selected pivot's upstream end.
            for subdivide in (False,True):
                E={50-i:(v,w,F(x,D)) for i,(v,w,x) in enumerate(rows)}
                paths=[[50,42,40],[49],[48,47,44,41]]
                if subdivide:
                    E[48]=('bridge','v',F(a,D))
                    E[97]=('s','bridge',F(a,D))
                    paths[2].insert(0,97)
                count=Counter(i for p in paths for i in p)
                assert all(floor(x)<=count[i]<=ceil(x) for i,(_,_,x) in E.items())
                assert score(E,r,paths)==1+F(u,D)
                # The Y cut U={v,m,A,H,B} has demand 2, no entrances and
                # exactly one exit vw of reference load in [r,1].
                U=set('vmAHB')
                assert {i for i,(v,w,x) in E.items() if v in U and w not in U}=={47}
                assert all(w not in U or v in U for i,(v,w,x) in E.items() if v not in ('s','bridge','z'))
                assert r<=E[47][2]<=1
                triple,error,trace=solve_normalized(E,'s',list('ABQ'),r,paths)
                assert trace[0]['kind']=='two'
                assert trace[0]['gate']==44 and trace[0]['anchor']==42
                assert F(trace[0]['exit_mass'])==F(l+q,D)
                assert sum(47 in p for p in triple)==2
                assert score(E,r,triple)==error<=1
                cases['total']+=1
                cases['equality at vw']+=int(margin==0)
                cases['subdivided']+=int(subdivide)
    print('Forced two-part repairs',dict(sorted(cases.items())))

if __name__=='__main__':
    parallel()
    o=load('split_four.json')
    kinds,errors=modes(o,o['initial'])
    assert kinds==('red','two','red') and set(errors)=={F(5,6)}
    print('split_four: integer, older Appendix B, current',kinds,'error 5/6')
    varied()
