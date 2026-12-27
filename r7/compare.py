"""Exercise exactly the same starts in both revision 2 constructors and the direct note.
Find a forced extra capacity using path enumeration, independently of the flow solver.
"""
from pathlib import Path
from collections import Counter
from itertools import product
from fractions import Fraction as F
from math import floor,ceil
import json
from direct import solve, rounded
from real_variant import on_example as old_real
from unified import on_example as new_real
from range_test import check
if not __debug__:raise RuntimeError('Enable assertions')
base=Path(__file__).resolve().parent
def load(p):
    return json.loads((base/p).read_text())
def write(p,o):
    (base/p).write_text(json.dumps(o,indent=1)+'\n')
def family(D,d,one=False):
    # Units of 1/D. A single old user on z -> H if one, two otherwise.
    assert d>=4+int(one) and D>=d+2+int(one)
    b=int(one)
    E=[['s','z',D-2 if one else 2],['s','B' if one else 'z',1 if one else D-3],
       ['s','v',D+d+1],['v','w',d+2+b],['v','m',D-1-b],['m','A',D-1-b],
       ['w','z',d-1],['w','q' if one else 'Q',3+b],
       ['z','H',D+1],['z','Q',d-3-b],['H','A',1+b],['H','B',D-b]]
    if one:E.append(['q','Q',4])
    return dict(D=D,d=d,edges=E,source='s',sinks=list('ABQ'),
                initial=[[0,8,10],[1] if one else [1,8,11],[2,3,6,9]])
def scale(o,k):
    return dict(o,D=k*o['D'],d=k*o['d'],edges=[[a,b,k*x] for a,b,x in o['edges']])
def modes(o,start):
    D=o['D']
    a=solve(o,start)
    b=old_real(o,start)
    c=new_real(o,start)
    for paths,err in [(a['triple'],a['error']),(b[0],D*b[1]),(c[0],D*c[1])]:
        assert check(o,paths)==err<=D
    if o['d']<=4:assert all(e['kind']!='two' for e in c[2])
    return (a['trace'].get('repair','rounded').replace('reround','two'),
            b[2][0]['kind'] if b[2] else 'rounded',c[2][0]['kind'] if c[2] else 'rounded'),(F(a['error'],D),b[1],c[1])
def paths(E,s,t):
    if s==t:yield ()
    for i,(a,b,x) in E.items():
        if a==s:
            for p in paths(E,b,t):yield (i,)+p
def feasible(E,S,T,raised=()):
    # Exhaust all endpoint assignments by choosing one path per terminal.
    starts=Counter(S)
    pools=[[(s,p) for s in starts for p in paths(E,s,t)] for t in T]
    for trial in product(*pools):
        if Counter(s for s,p in trial)!=starts:continue
        counts=Counter(i for s,p in trial for i in p)
        if all(floor(x)<=counts[i]<=max(ceil(x),2*int(i in raised)) for i,(_,_,x) in E.items()):
            return True
    return False
def controls(o,one,show=False):
    s,T,D,d=o['source'],o['sinks'],o['D'],o['d']
    E=dict(enumerate(o['edges']))
    init=o['initial']
    assert init==rounded(E,s,T,D)
    assert check(o,init)==E[2][2]-d>D
    # In the two small families X consists of p and z. The outside is induced.
    E2={i:(a,b,F(x,D)) for i,(a,b,x) in E.items() if a not in {'s','z'} and b not in {'s','z'}}
    S=['v','v','H','H']
    ends=['w']+T
    assert not feasible(E2,S,ends)
    assert feasible(E2,S,ends,[3])
    assert not feasible(E2,S,ends,[i for i in E2 if i!=3])
    if one or E[8][2]>=D+2:
        # In the residual count graph, both arms from X that leave elsewhere
        # are unused by paths starting at v or H. Recover the remaining edges.
        n=Counter(i for p in init for i in p)
        Er={i:(a,b,F(E[i][2]-n[i],D-1)) for i,(a,b,x) in E2.items() if E[i][2]>n[i]}
        assert not feasible(Er,S,ends)
        assert feasible(Er,S,ends,[3])
    kinds,errs=modes(o,None)
    assert kinds[0]==('two' if one or E[8][2]>=D+2 else 'red')
    assert kinds[1]=='two' and kinds[2]==('two' if one else 'red')
    if show:
        all_errors=[check(o,p) for p in product(*(list(paths(E,s,t)) for t in T))]
        print('D,d',D,d,'choices',kinds,'errors',*[str(x) for x in errs],
              'triples',len(all_errors),'valid',sum(e<=D for e in all_errors),'best',min(all_errors))
    return kinds
def old_controls():
    c=load('previous/certificates.json')
    assert len(c)==62
    for how in ['default','reviewed']:
        counts=Counter()
        for key,ans in c.items():
            o=load('previous/examples/'+key+'.json')
            init=None if how=='default' else ans['trace'].get('initial',ans['triple'])
            ks,_=modes(o,init)
            counts[ks]+=1
        print(how,len(c),'branches (integer, Appendix B, direct note)',dict(sorted(counts.items())))
def main():
    old_controls()
    a=family(6,4)
    b=family(8,5,True)
    assert a==load('split_four.json') and b==load('both_need_lift.json')
    controls(a,False,True)
    controls(scale(a,2),False,True)
    controls(b,True,True)
    stats=Counter()
    for one in (False,True):
        for d in range(4+one,41):
            for D in (d+2+one,d+3+one,2*d,4*d+1,10**16+7):
                o=family(D,d,one)
                stats[controls(o,one)]+=1
                stats[controls(scale(o,2),one)]+=1
    print('Family trials',sum(stats.values()),dict(sorted(stats.items())))
    print('All assertions passed')
if __name__=='__main__':main()
