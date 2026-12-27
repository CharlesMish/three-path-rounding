"""Appendix B. Enumerate original edges on Rybin's graph and Ge et al.'s specialization.
The arithmetic uses fractions. The finite sweep is independent of the derivation.
"""
from fractions import Fraction as F
from itertools import product
from collections import Counter
from unified import solve_normalized

if not __debug__: raise RuntimeError("Run with assertions enabled")
edges = ('sA','sQ','su','uB','uv','vA','vw','wQ','wB')

def routes(v,t):
    if v==t:
        yield ()
        return
    for a in edges:
        if a[0]==v:
            for tail in routes(a[1],t):
                yield (a,)+tail

triples=list(product(*(tuple(routes('s',t)) for t in 'ABQ')))
assert len(triples)==8
def values(scale,small,outerfree,innerfree,paid,full=False):
    a,b=outerfree,innerfree
    flows=(scale-a,small-b,scale+a+b,scale-a,2*a+b,a,a+b,b,a)
    assert 0<small<=scale and min(flows)>0
    x=dict(zip(edges,flows,strict=True))
    demands=(scale,scale,small)
    costs=dict.fromkeys(edges,0)
    costs.update(sA=paid/scale,uB=paid/scale,sQ=paid/small)
    def cost(y):
        return sum(y[e]*costs[e] for e in edges)
    def score(paths):
        y=Counter()
        for t,w,path in zip("ABQ",demands,paths,strict=True):
            assert tuple(path) in tuple(routes('s',t))
            for e in path: y[e]+=w
        return cost(y),max(y[e]-x[e] for e in edges),max(abs(y[e]-x[e]) for e in edges)
    rows=[score(p) for p in triples]
    ordinary=[(c,err) for c,over,err in rows if err<=scale]
    assert min(c for c,over,err in rows if over<=scale)==2*paid
    assert min(c for c,err in ordinary)==2*paid>cost(x)
    assert score((('sA',),('su','uB'),('su','uv','vw','wQ')))[2]<=scale
    # Verify the unrestricted constructor too. It has no cost objective.
    E={e:(e[0],e[1],x[e]/scale) for e in edges}
    paths,err,trace=solve_normalized(E,'s',list('ABQ'),small/scale)
    assert score(paths)[2]==err*scale<=scale
    if full:
        assert cost(x)==58 and min(ordinary)==(60,6) and len(ordinary)==4
        print('Rybin. Reference cost 58. Upper-bound and two-sided minimum costs both 60.')
        print('A, B, Q routes followed by cost, maximum excess and maximum absolute error')
        for p,row in zip(triples,rows,strict=True):
            print(' '.join('s'+''.join(e[1] for e in path) for path in p), *row)
    return cost(x)

if __name__=='__main__':
    values(*map(F,(15,10,5,4,30)),full=True)
    rs={F(num,den) for den in range(3,52) for num in range(den//2+1,den)}
    rs.update((F(1,2)+F(1,2**90),1-F(1,2**90)))
    count=0
    for r in sorted(rs):
        phi=4-2*r-1/r
        assert phi==1+(2*r-1)*(1-r)/r>1
        for t in (F(1,2**35),F(1,2),1-F(1,2**35)):
            eta=1/phi+t*(1-1/phi)
            assert 1/phi<eta<1
            assert values(F(1),r,eta*(1-r),eta*(2*r-1),F(1))==3-eta*phi<2
            count+=1
    print('Ge et al., equal outer demands. Ratios',len(rs),'references',count,'triples scored',8*count)
