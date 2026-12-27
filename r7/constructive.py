"""Integral bounded flows, edge bookkeeping and direct validation."""
from collections import Counter, defaultdict, deque

def vertices(E):
    return {w for a,b,x in E.values() for w in (a,b)}

def adj(E):
    out=defaultdict(list)
    for i,(a,b,x) in E.items(): out[a].append(i)
    return out

def reverse(E):
    return {i:(b,a,x) for i,(a,b,x) in E.items()}

def walk(E,s,t=None,cap=None):
    """Return a path, or all reachable vertices when no target is specified."""
    via={s:None}
    q=deque([s])
    out=adj(E)
    while q:
        a=q.popleft()
        if a==t:
            p=[]
            while a!=s:
                p.append(via[a])
                a=E[via[a]][0]
            return p[::-1]
        for i in out[a]:
            b=E[i][1]
            if b not in via and (cap is None or cap[i]>0):
                via[b]=i
                q.append(b)
    if t is None: return set(via)
    return None

def order(E):
    n=Counter(b for a,b,x in E.values())
    seq=[i for i in dict.fromkeys(a for a,b,x in E.values()) if not n[i]]
    out=adj(E)
    for v in seq:
        for e in out[v]:
            j=E[e][1]
            n[j]-=1
            if n[j]==0: seq.append(j)
    assert len(seq)==len(vertices(E))
    return seq

def bal(E,loads=None):
    u=Counter()
    for e,(a,b,x) in E.items():
        v=loads[e] if loads is not None else x
        u[a]+=v
        u[b]-=v
    return u

def residual(E,L,U,f):
    arcs={}
    for e,(a,b,_) in E.items():
        if f[e]<U[e]: arcs[(1,e)]=(a,b,U[e]-f[e])
        if f[e]>L[e]: arcs[(-1,e)]=(b,a,f[e]-L[e])
    return arcs

def bounded(E,b,L,U,failed=None):
    """Start from lower bounds. Cancel surpluses by residual paths one unit at a time."""
    assert all(0<=L[e]<=U[e] for e in E)
    f=L.copy()
    d=Counter(b)
    d.subtract(bal(E,f))
    assert sum(d.values())==0
    while any(v>0 for v in d.values()):
        s=next(k for k,v in d.items() if v>0)
        R=residual(E,L,U,f)
        for t,v in d.items():
            if v>=0: continue
            p=walk(R,s,t)
            if p is not None:
                for sign,e in p: f[e]+=sign
                d[s]-=1;d[t]+=1
                break
        else:
            if failed is not None:
                X=walk(R,s)
                assert sum(d[i] for i in X)>0
                failed.append(frozenset(X))
            return None
    assert bal(E,f)==Counter(b)
    return f

def remove(f,p):
    for e in p:
        f[e]-=1
        assert f[e]>=0

def extract(E,f,s,t):
    p=walk(E,s,t,f)
    assert p is not None
    remove(f,p)
    return p

def validate(E,s,targets,paths,D,d):
    counts=Counter()
    for dst,p,mass in zip(targets,paths,(D,D,d),strict=True):
        v=s
        for e in p:
            a,b,x=E[e]
            assert v==a and x>0
            counts[e]+=mass
            v=b
        assert v==dst
    error=max(abs(x-counts[e]) for e,(a,b,x) in E.items())
    assert error<=D
    return error

