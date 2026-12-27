"""Three supported paths on a finite integer-load DAG. Edge IDs are zero-based."""
from collections import Counter
from constructive import order, walk, reverse, extract, remove, bounded, bal, validate
if not __debug__:
    raise RuntimeError("Enable assertions")

def count(E,starts,targets,L,U,failed=None):
    b=Counter(starts)
    b.subtract(targets)
    return bounded(E,b,L,U,failed)

def rounded(E,s,T,D):
    L={i:x//D for i,(u,v,x) in E.items()}
    U={i:(x+D-1)//D for i,(u,v,x) in E.items()}
    f=count(E,[s]*3,T,L,U)
    assert f is not None
    paths=[extract(E,f,s,t) for t in T]
    assert not any(f.values())
    return paths

def upstream(E,s,pre,e,port,D,d):
    """Two paths to e, the third to the retained port. Label every light double."""
    H,J=object(),object()
    P={i:r for i,r in E.items() if r[1] in pre}
    for i,t in [(e,H),(port,J)]:
        u,v,x=E[i]
        assert u in pre and v not in pre
        P[i]=(u,t,x)
    L={i:int(x>D)+int(x>D+d) for i,(_,_,x) in P.items()}
    U={i:1+int(x>=d)+int(x>=D+d)+int(x==2*D+d) for i,(_,_,x) in P.items()}
    f=count(P,[s,s,s],[H,J,H],L,U)
    assert f is not None
    rank={v:k for k,v in enumerate(order(P))}
    light=sorted([i for i in P if f[i]==2 and P[i][2]<D],key=lambda i:rank[P[i][0]])
    red=[]
    u=s
    for i in light:
        a,b,_=P[i]
        red+=walk(P,u,a,f)+[i]
        u=b
    red+=walk(P,u,H,f)
    remove(f,red)
    paths=[extract(P,f,s,H),extract(P,f,s,J),red]
    assert not any(f.values())
    validate(P,s,[H,J,H],paths,D,d)
    return paths

def exchange_prefix(E,Q,D,d,v,starts,red,blue,row,failure=None):
    """Exterior exchange. Assumes the exchange lemma hypotheses.
    Returns index of the changed blue route, its new path and the new red path.
    """
    def points(start,path):return [start]+[E[i][1] for i in path]
    vertices=[points(p,x) for p,x in zip(starts,blue,strict=True)]
    redpts=points(v,red)
    frozen=set(t for vs in vertices for t in vs)
    j=next((j for j,t in enumerate(redpts) if t in frozen),len(red))
    r=redpts[j]
    tail=red[j:]
    frozen.update(redpts[j:])
    rank={t:k for k,t in enumerate(order(E))}
    for t in [*starts,v,Q]:
        if t not in rank:rank[t]=len(rank)
    multiplicity=Counter(i for path in blue for i in path)
    multiplicity.update(red)
    on_frozen=set(tail).union(*blue)
    heavy=[i for i in E if i in on_frozen and E[i][2]-multiplicity[i]>=D]
    limit=min((rank[E[i][0]] for i in heavy),default=len(rank))
    Z=object()
    aux={i:t for i,t in E.items() if t[0] not in frozen}
    L={i:int(x>D) for i,(_,_,x) in aux.items()}
    U={i:1+int(x>=d) for i,(_,_,x) in aux.items()}
    for t in sorted(frozen,key=rank.get):
        if rank[t]<=limit and (r!=Q or t!=r):
            key=object()
            aux[key]=(t,Z,1)
            L[key]=0
            U[key]=1
    cuts=[]
    flow=count(aux,[v,v],[r,Z],L,U,cuts)
    if flow is None:
        if failure is not None:
            failure.update(W=set(cuts[0])-{Z}, rank=rank, r=r, n=multiplicity,
                           h=min(heavy,key=lambda i:rank[E[i][0]],default=None),
                           frozen=frozen)
        return None
    toR=extract(aux,flow,v,r)
    toZ=extract(aux,flow,v,Z)
    t=aux[toZ.pop()][0]
    row['contact']=r!=Q
    row['protected']=heavy
    for k,vs in enumerate(vertices):
        if t in vs:
            row['repair']='blue'
            return k,toZ+blue[k][vs.index(t):],toR+tail
    row['repair']='red'
    k=next(i for i,vs in enumerate(vertices) if r in vs)
    return k,toR+blue[k][vertices[k].index(r):],toZ+red[redpts.index(t):]

class OutsideScope(Exception):
    """The specified sufficient test has failed."""

def solve(o,initial=None,fallback=None):
    E=dict(enumerate(o['edges']))
    s,T,D,d=o['source'],o['sinks'],o['D'],o['d']
    assert type(D)==type(d)==int and 1<=d<=D
    assert len(T)==3 and len(set([s,*T]))==4
    assert all(type(x) is int and x>0 and a not in T and b!=s for a,b,x in E.values())
    assert bal(E)==Counter({s:2*D+d,T[0]:-D,T[1]:-D,T[2]:-d})
    rank={v:k for k,v in enumerate(order(E))}
    paths=rounded(E,s,T,D) if initial is None else [list(p) for p in initial]
    rounds=[]
    last_rank=-1
    while True:
        use=Counter()
        n=Counter()
        for path,t,w in zip(paths,T,(D,D,d),strict=True):
            v=s
            for i in path:
                assert type(i) is int and v==E[i][0]
                v=E[i][1]
                use[i]+=w
                n[i]+=1
            assert v==t
        bad=sorted([i for i,(_,_,x) in E.items() if abs(x-use[i])>D],
                   key=lambda i:rank[E[i][0]])
        bad_set=set(bad)
        for i,(a,b,x) in E.items():
            assert n[i]<=x or (rounds and d==1)
            if i in bad_set:
                assert i in paths[2] and n[i]==1 and D+d<x<=2*D
        if not bad:break
        assert rank[E[bad[-1]][0]]>last_rank
        last_rank=rank[E[bad[-1]][0]]
        row=dict(bad=bad)
        rounds.append(row)
        e=bad[-1]
        tail,v,a=E[e]
        pre=walk(reverse(E),tail)
        ports=[i for i,(u,z,x) in E.items() if u in pre and z not in pre and i!=e]
        p=object()
        outer={i:r for i,r in E.items() if r[0] not in pre}
        for i in ports:outer[i]=(p,*E[i][1:])
        b=sum(E[i][2] for i in ports)
        assert a+b==2*D+d and 2<=b<D and v not in T
        blue=[]
        for path in paths[:2]:
            start,=set(ports).intersection(path)
            blue.append(path[path.index(start):])
        red=paths[2][paths[2].index(e)+1:]
        row.update(pivot=e,load=a,port_mass=b,initial=paths)
        failure={}
        changed=exchange_prefix(outer,T[2],D,d,v,[p,p],red,blue,row,failure)
        if changed is None:
            assert b-2+max(0,d-2)>=D
            if fallback is False:
                raise OutsideScope((D,d,a,b))
            if fallback is None:
                from reround import reround
                fallback=reround
            k,post=fallback(outer,p,v,T,D,d,failure,row)
            newblue,keep,newred=post[k],post[1-k],post[2]
        else:
            k,newblue,newred=changed
            keep=blue[1-k]
        assert keep[0] in ports
        up=upstream(E,s,pre,e,keep[0],D,d)
        paths=[up[0]+newblue,up[1]+keep[1:],up[2]+newred]
        if k:paths[0],paths[1]=paths[1],paths[0]
        if changed is not None:break
    row=rounds[0].copy() if rounds else dict(bad=[])
    if len(rounds)>1:row['later']=rounds[1:]
    return dict(triple=paths,error=validate(E,s,T,paths,D,d),trace=row)

if __name__=='__main__':
    import json,sys
    with open(sys.argv[1],encoding='utf8') as f:o=json.load(f)
    print(json.dumps(solve(o,o.get('initial')),indent=2))
