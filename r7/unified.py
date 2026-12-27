"""Unscaled reference throughout. Use exact integer or Fraction loads.
Implements the direct note's deletion rule and the induced subgraphs.
The integer and Appendix B programs remain available separately.
"""
from fractions import Fraction
from collections import Counter
from math import floor,ceil
from constructive import order,bal,walk,extract,reverse,validate
from direct import count,upstream
if not __debug__: raise RuntimeError('Enable assertions')

def rounding(E,starts,ends,r,raised=None):
    L={i:floor(x) for i,(a,b,x) in E.items()}
    U={i:ceil(x) for i,(a,b,x) in E.items()}
    if raised is not None:
        rank,w=raised
        for i,(a,b,x) in E.items():
            if rank[b]<=rank[w]:
                U[i]=max(U[i],1+int(x>=r))
    f=count(E,starts,ends,L,U)
    assert f is not None
    return f

def marked(x,n,r):
    return x>1 and (n==1 or x>1+r)

def two_parts(E,T,r,v,p,W,rank,row,n):
    # The earlier program used every edge of load above one. This program
    # uses the same rule for the first outside edge and for protection.
    j=min((i for i,(a,b,x) in E.items() if a not in W and marked(x,n[i],r)),
          key=lambda i:rank[E[i][0]])
    t,H,R=E[j]
    X={a for a in rank if a not in W and rank[a]<=rank[t]}
    g,=[i for i,(a,b,x) in E.items() if a not in X and b in X]
    w,z,k=E[g]
    a,beta=bal(E)[v],bal(E)[p]
    assert p in X and v not in X and 0<k<r and 1<R<=beta+k<1+r
    assert not X.intersection(T) and H not in T and rank[w]<rank[H]
    exits={i:q for i,q in E.items() if q[0] in X and q[1] not in X and i!=j}
    ell=sum(x for u,b,x in exits.values())
    assert 0<ell==beta+k-R<k
    assert n[g]==1 and n[j]==1 and sum(n[i] for i in exits)==2
    assert all(n[i]<=1 for i in exits)
    assert r==(1-beta)+(r-k)+(R-1)+ell
    inside={i:q for i,q in E.items() if q[0] in X and q[1] in X}
    outside={i:q for i,q in E.items() if q[0] not in X and q[1] not in X}
    assert len(inside)+len(outside)+len(exits)+2==len(E)
    d1=Counter({p:beta,z:k})
    d1[t]-=R
    d2=Counter({v:a,H:R})
    d2.subtract({w:k,T[0]:1,T[1]:1,T[2]:r})
    for u,b,x in exits.values():
        d1[u]-=x
        d2[b]+=x
    assert bal(inside)==d1 and bal(outside)==d2
    assert walk(outside,v,w) is not None
    f=rounding(inside,[p,z],[t,t],r)
    port=extract(inside,f,p,t)
    branch=extract(inside,f,z,t)
    assert not any(f.values())
    f=rounding(outside,[v,v,H,H],[w,*T],r,(rank,w))
    join=extract(outside,f,v,w)
    direct=next(i for i in range(3) if walk(outside,v,T[i],f) is not None)
    keep=next(i for i in range(2) if i!=direct)
    last=3-direct-keep
    paths=[None]*3
    paths[direct]=extract(outside,f,v,T[direct])
    paths[keep]=port+[j]+extract(outside,f,H,T[keep])
    paths[last]=join+[g]+branch+[j]+extract(outside,f,H,T[last])
    assert not any(f.values())
    row.update(kind='two',anchor=j,gate=g,exit_mass=str(ell))
    return 1-keep,paths

def exterior(E,T,r,v,p,blue,red,row):
    rank={a:i for i,a in enumerate(order(E))}
    bp=[[p]+[E[i][1] for i in path] for path in blue]
    rp=[v]+[E[i][1] for i in red]
    frozen=set(bp[0]+bp[1])
    contact=next((i for i,u in enumerate(rp) if u in frozen),len(red))
    r0=rp[contact]
    frozen.update(rp[contact:])
    n=Counter(blue[0]+blue[1]+red)
    protected=[i for i in blue[0]+blue[1]+red[contact:] if marked(E[i][2],n[i],r)]
    cutoff=min((rank[E[i][0]] for i in protected),default=len(rank))
    Z=object()
    aux={i:q for i,q in E.items() if q[0] not in frozen}
    L={i:int(x>1) for i,(_,_,x) in aux.items()}
    U={i:1+int(x>=r) for i,(_,_,x) in aux.items()}
    for u in sorted(frozen,key=rank.get):
        if rank[u]<=cutoff and (r0!=T[2] or u!=r0):
            i=object()
            aux[i]=(u,Z,1)
            L[i],U[i]=0,1
    failed=[]
    f=count(aux,[v,v],[r0,Z],L,U,failed)
    if f is None:
        W=failed[0]
        assert protected and v in W and Z not in W
        return two_parts(E,T,r,v,p,W,rank,row,n)
    toR=extract(aux,f,v,r0)
    toC=extract(aux,f,v,Z)
    assert not any(f.values())
    c=aux[toC.pop()][0]
    paths=blue+[toR+red[contact:]]
    for i in (0,1):
        if c in bp[i]:
            row['kind']='blue'
            paths[i]=toC+blue[i][bp[i].index(c):]
            return i,paths
    i=next(i for i in (0,1) if r0 in bp[i])
    paths[i]=toR+blue[i][bp[i].index(r0):]
    paths[2]=toC+red[rp.index(c):]
    row['kind']='red'
    return i,paths

def solve_normalized(E,s,T,r,initial=None):
    """Route three net demands. Inputs have exact integer or Fraction loads.
    Give each forwarding destination a private leaf and erase its final edge
    after the terminal solver returns. Preserve original edge IDs and order.
    """
    assert len(T)==3 and len(set([s,*T]))==4
    assert isinstance(r,(int,Fraction)) and 0<r<=1
    assert all(isinstance(x,(int,Fraction)) and x>=0 for _,_,x in E.values())
    graph={i:row for i,row in E.items() if row[2]>0}
    tails={u for u,_,_ in graph.values()}
    if tails.isdisjoint(T):
        return _terminal(graph,s,T,r,initial)
    assert bal(graph)==Counter({s:2+r,T[0]:-1,T[1]:-1,T[2]:-r})
    sinks=list(T)
    links={}
    start=None if initial is None else [list(path) for path in initial]
    if start is not None: assert len(start)==3
    for k,(u,amount) in enumerate(zip(T,(1,1,r),strict=True)):
        if u not in tails: continue
        leaf,link=object(),object()
        graph[link]=(u,leaf,amount)
        sinks[k]=leaf
        links[k]=link
        if start is not None: start[k].append(link)
    paths,error,trace=_terminal(graph,s,sinks,r,start)
    for k,link in links.items():
        assert paths[k][-1] is link
        paths[k].pop()
    # Private edges always have zero error. Recompute on the original graph.
    assert all(i in E for path in paths for i in path)
    assert validate(E,s,T,paths,1,r)==error
    return paths,error,trace

def _terminal(E,s,T,r,initial=None):
    """E maps edge IDs to (tail,head,load) with exact int/Fraction loads."""
    assert len(T)==3 and len(set([s,*T]))==4 and 0<r<=1
    assert all(isinstance(x,(int,Fraction)) for _,_,x in E.values()) and isinstance(r,(int,Fraction))
    assert all(a not in T and b!=s and x>0 for a,b,x in E.values())
    assert bal(E)==Counter({s:2+r,T[0]:-1,T[1]:-1,T[2]:-r})
    rank={u:i for i,u in enumerate(order(E))}
    if initial is None:
        f=rounding(E,[s]*3,T,r)
        paths=[extract(E,f,s,t) for t in T]
        assert not any(f.values())
    else:
        paths=[list(a) for a in initial]
    trace=[]
    previous=-1
    while True:
        loads=Counter()
        for path,dest,mass in zip(paths,T,(1,1,r),strict=True):
            u=s
            for i in path:
                assert E[i][0]==u
                u=E[i][1]
                loads[i]+=mass
            assert u==dest
        bad={i for i,(_,_,x) in E.items() if abs(loads[i]-x)>1}
        if not bad:
            return paths,validate(E,s,T,paths,1,r),trace
        assert not trace or trace[-1]['kind']=='two'
        assert all(i in paths[2] and i not in paths[0] and i not in paths[1]
                   and 1+r<E[i][2]<=2 for i in bad)
        if trace or initial is None: assert all(E[i][2]<2 for i in bad)
        e=max(bad,key=lambda i:rank[E[i][0]])
        u,v,a=E[e]
        assert rank[u]>previous
        previous=rank[u]
        P=walk(reverse(E),u)
        ports={i for i,(h,t,x) in E.items() if h in P and t not in P and i!=e}
        beta=sum(E[i][2] for i in ports)
        assert a+beta==2+r and 0<beta<1
        p=object()
        outer={i:q for i,q in E.items() if q[0] not in P}
        outer.update({i:(p,b,x) for i,(_,b,x) in E.items() if i in ports})
        blue=[path[next(k for k,i in enumerate(path) if i in ports):] for path in paths[:2]]
        red=paths[2][paths[2].index(e)+1:]
        row=dict(pivot=e)
        trace.append(row)
        moved,parts=exterior(outer,T,r,v,p,blue,red,row)
        keep=1-moved
        assert parts[keep][0] in ports
        pref=upstream(E,s,P,e,parts[keep][0],1,r)
        paths=[None]*3
        paths[moved]=pref[0]+parts[moved]
        paths[keep]=pref[1]+parts[keep][1:]
        paths[2]=pref[2]+parts[2]

def on_example(o,initial=None):
    E={i:(a,b,Fraction(x,o['D'])) for i,(a,b,x) in enumerate(o['edges'])}
    return solve_normalized(E,o['source'],o['sinks'],Fraction(o['d'],o['D']),initial)

if __name__=='__main__':
    import json, sys
    with open(sys.argv[1],encoding='utf8') as f:o=json.load(f)
    paths,error,trace=on_example(o,o.get('initial'))
    print(json.dumps(dict(triple=paths,normalized_error=str(error),trace=trace),indent=2))
