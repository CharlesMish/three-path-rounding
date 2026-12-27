"""Exhaust orders and cuts at the first split in eight selected examples.
No new topological order is imposed on later repairs.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import chain
from compare import load,check
from unified import marked,two_parts,on_example
if not __debug__:raise RuntimeError('Enable assertions')

def orders(V,E):
    earlier={b:{u for u,v,x in E.values() if v==b} for b in V}
    def rec(left,seq):
        if not left:yield seq
        for v in sorted(left):
            if left.isdisjoint(earlier[v]):
                yield from rec(left-{v},seq+[v])
    yield from rec(set(V),[])

def trial(name):
    if name=='both_need_lift':
        o=load(name+'.json')
        paths=o['initial']
        pivot=2
    else:
        o=load('previous/examples/'+name+'.json')
        t=load('previous/certificates.json')[name]['trace']
        paths=t['initial']
        pivot=t['pivot']
    D,d,T=o['D'],o['d'],o['sinks']
    r=F(d,D)
    p=o['source']
    Q=T[2]
    E={i:(a,b,F(x,D)) for i,(a,b,x) in enumerate(o['edges'])}
    s,v,_=E.pop(pivot)
    assert p==s and paths[2][0]==pivot and check(o,paths)>D
    V={u for a,b,x in E.values() for u in (a,b)}
    red=paths[2][1:]
    blueverts={p}|{E[i][1] for i in paths[0]+paths[1]}
    rp=[v]+[E[i][1] for i in red]
    first=next((i for i,u in enumerate(rp) if u in blueverts),len(red))
    c=rp[first]
    frozen=blueverts|set(rp[first:])
    n=Counter(chain(*paths))
    protected=[i for i in paths[0]+paths[1]+red[first:]
               if E[i][2]>1 and (n[i]==1 or E[i][2]>1+r)]
    real=[(a,b,int(x>1),1+int(x>=r)) for a,b,x in E.values() if a not in frozen]
    others=sorted(V-{v})
    # The old prefix is feasible. Hence v is inside every violation and Z is outside.
    fresh=[]
    for mask in range(1<<len(others)):
        W={v}|{w for i,w in enumerate(others) if mask>>i&1}
        val=2-int(c in W)
        for a,b,L,U in real:
            if a not in W and b in W:val+=L
            if a in W and b not in W:val-=U
        if val>0:fresh.append((W,val))
    seen=set()
    cases=again=no_failure=0
    for count,seq in enumerate(orders(V,E),1):
        pos={u:i for i,u in enumerate(seq)}
        stop=min((pos[E[i][0]] for i in protected),default=len(V))
        allowed={u for u in frozen if pos[u]<=stop and not (c==Q==u)}
        before=cases
        for W,bare in fresh:
            val=bare-len(allowed&W)
            if val<=0:continue
            assert val==1 and protected
            cases+=1
            seen.add(frozenset(W))
            k,outer=two_parts(E,T,r,v,p,W,pos,{},n)
            trio=[([pivot] if i in (k,2) else [])+q for i,q in enumerate(outer)]
            if check(o,trio)>D:
                again+=1
                final,err,steps=on_example(o,trio)
                assert check(o,final)==err*D<=D
                assert steps and steps[0]['pivot'] in trio[2][1:]
        if before==cases:no_failure+=1
    return count,no_failure,len(seen),cases,again

def main():
    names=['cutoff_five','early_anchor','full_loss','spill_split','spill_heavy',
           'spill_twice','two_returns','both_need_lift']
    print('root orders exchange-feasible-orders unique-violations order-cut-pairs later-repairs')
    data=[]
    for name in names:
        data.append(trial(name))
        print(name,*data[-1],flush=True)
    print('Totals',*map(sum,zip(*data)))
if __name__=='__main__':main()
