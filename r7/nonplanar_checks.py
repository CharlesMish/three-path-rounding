"""A chosen-start regression on a DAG with two disjoint K3,3 subgraphs."""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations, product
from compare import load, check
import unified

if not __debug__:
    raise RuntimeError('Enable assertions')

def counts(paths):
    return Counter(i for path in paths for i in path)

def verify_start(o,start):
    D,d=o['D'],o['d']
    n=counts(start)
    x=Counter()
    for path,weight in zip(start,(D,D,d),strict=True):
        for i in path:
            x[i]+=weight
    for i,(_,_,a) in enumerate(o['edges']):
        assert a//D<=n[i]<=(a+D-1)//D
    bad={i for i,(_,_,a) in enumerate(o['edges']) if abs(x[i]-a)>D}
    assert bad=={2,28,29} and all(i in start[2] and n[i]==1 for i in bad)
    assert F(check(o,start),D)==F(9,8)

def repaired(o,start):
    verify_start(o,start)
    paths,err,trace=unified.on_example(o,start)
    step,=trace
    assert (step['kind'],step['pivot'],step['gate'],step['anchor'])==('two',2,6,8)
    assert F(check(o,paths),o['D'])==err<=1
    return paths,err

def stage(offset):
    # Assign distinct left and right vertices to the three labelled paths.
    for rows,cols in product(permutations(range(3)),repeat=2):
        yield [[offset+i,offset+3+3*i+j,offset+12+j] for i,j in zip(rows,cols)]

def splice(o,answer):
    # Same three unlabelled prefix counts. Both choices of an F path for
    # the small demand leave one group of light doubles with two large users.
    d1,s1=[13,16,25],[14,20,26]
    d2,s2=[34,37,46],[35,41,47]
    mid=[28,29]
    assert [p[:8] for p in answer]==[s1+mid+s2,d1+mid+d2,d1+mid+d2]
    assert answer[0][8]==0 and answer[1][8]==answer[2][8]==2
    light={i for i,n in counts(answer).items() if n==2 and o['edges'][i][2]<o['D']}
    assert light==set(d1+d2)
    for first,second in permutations((d1+mid+s2,s1+mid+d2)):
        trial=[d1+mid+d2+answer[0][8:], first+answer[1][8:], second+answer[2][8:]]
        assert counts(trial)==counts(answer)
        assert check(o,trial)==11
    print('Same counts, fixed decomposition: both F choices give 11/8. After splicing: 1.')

def returns(same):
    # Add a supported p -> feed -> w -> z walk in the exterior, with z=t.
    # In the second variant collapse v and w, so the join is empty.
    o=load('nonplanar.json')
    o['D']*=2
    o['d']*=2
    e=o['edges']
    for edge in e:
        edge[2]*=2
    e[0][2]-=1
    e[6][2]+=1
    e.extend([['s','feed',1],['feed','w',1]])
    if same:
        e[3]=['v','q',1]
        e[7][2]-=1
        for edge in e:
            for i in (0,1):
                if edge[i]=='w':
                    edge[i]='v'
        o['initial'][2].remove(3)
    old=unified.two_parts
    seen=[]
    def observe(E,T,r,v,p,W,rank,row,n):
        w,z,k=E[6]
        t,H,R=E[8]
        X={u for u in rank if u not in W and rank[u]<=rank[t]}
        assert {p,'feed',z}<=X and w in W and z==t and (v==w)==same
        assert E[49]==(p,'feed',F(1,16)) and E[50]==('feed',w,F(1,16))
        assert {i for i,(a,b,x) in E.items() if a not in X and b in X}=={6}
        seen.append(True)
        return old(E,T,r,v,p,W,rank,row,n)
    unified.two_parts=observe
    try:
        _,err=repaired(o,o['initial'])
    finally:
        unified.two_parts=old
    assert seen==[True]
    print('Return X to Y to X, z=t, v=w',same,'error',err)

def main():
    o=load('nonplanar.json')
    support={(a,b) for a,b,x in o['edges'] if x>0}
    for c in 'io':
        assert {(c+a,c+b) for a,b in product('abc','xyz')}<=support
    print('Two K3,3 subgraphs,',len(o['edges']),'arcs')
    answer,err=repaired(o,o['initial'])
    assert err==1
    print('Supplied start: 3 defects, 9/8. Pivot 2, gate 6, anchor 8. Final error',err)
    splice(o,answer)
    fresh,err,trace=unified.on_example(o)
    assert not trace and F(check(o,fresh),o['D'])==err==F(3,4)
    print('Fresh rounding: no defects, error',err)
    n=0
    for a,b,m in product(stage(13),stage(34),permutations(([30,31],[32,33]))):
        start=[a[i]+(m[i] if i<2 else [28,29])+b[i]+o['initial'][i][8:] for i in range(3)]
        repaired(o,start)
        n+=1
    assert n==2592
    print('Fixed exterior and red middle arm, prefix assignments',n,'two-part repairs',n)
    for same in (False,True):
        returns(same)

if __name__=='__main__':
    main()
