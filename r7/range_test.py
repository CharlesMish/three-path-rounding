"""Self-contained enumeration on ordered six-vertex DAGs. Run with --full for D<=8."""
from collections import Counter
from itertools import product
from unified import on_example
from fractions import Fraction
import sys
if not __debug__: raise RuntimeError('Keep assertions enabled')

def check(o,paths):
    D,d=o['D'],o['d']
    used=[0]*len(o['edges'])
    for p,t,j in zip(paths,o['sinks'],(D,D,d),strict=True):
        v=o['source']
        for i in p:
            a,b,x=o['edges'][i]
            assert a==v and x>0
            v=b
            used[i]+=j
        assert v==t
    return max(abs(x-f) for (_,_,x),f in zip(o['edges'],used,strict=True))
ARCS = [(u,v) for u in range(3) for v in range(u+1,6)]
def path_set(t):
    return [[ARCS.index((u,v)) for u,v in zip(nodes,nodes[1:])]
            for nodes in [[0,t],[0,1,t],[0,2,t],[0,1,2,t]]]
TRIPLES=list(product(*map(path_set,(3,4,5))))
assert len(TRIPLES)==64

def tables(D,d):
    # Use one bit per path triple. Test the unweighted counts and the
    # physical tolerances separately, including at a missing edge.
    size=2*D+d
    rounded=[[0]*(size+1) for _ in ARCS]
    failures=[[0]*(size+1) for _ in ARCS]
    for i in range(len(ARCS)):
        for j,(a,b,r) in enumerate(TRIPLES):
            n=(i in a)+(i in b)+(i in r)
            wt=D*((i in a)+(i in b))+d*(i in r)
            for x in range(size+1):
                if x//D<=n<=(x+D-1)//D:
                    rounded[i][x]|=1<<j
                    if abs(wt-x)>D:
                        failures[i][x]|=1<<j
                        assert n==1 and i in r and D+d<x<2*D
    return rounded,failures

def splits(x):
    return [(x-a-b,a,b) for a in range(x+1) for b in range(x+1-a)]
def vectors(D,d):
    # Partition each receipt by its last predecessor, then split vertex 2's
    # inflow between 0 and 1. Vertex 1 has only predecessor 0.
    for (a,b,c),(j,k,l),(r,s,t) in product(splits(D),splits(D),splits(d)):
        u=b+k+s
        v=c+l+t
        for z in range(v+1):
            yield (u+z,v-z,a,j,r,z,b,k,s,c,l,t)

def run(D,d):
    good,bad=tables(D,d)
    stats=Counter()
    for z in vectors(D,d):
        mask=(1<<64)-1
        defects=0
        for i,x in enumerate(z):
            mask &= good[i][x]
            defects |= bad[i][x]
        assert mask
        stats['graphs']+=1
        stats['triples']+=mask.bit_count()
        repairs=mask&defects
        if not repairs:continue
        stats['affected']+=1
        stats['all_bad']+=int(mask==repairs)
        new={i:k for k,i in enumerate(i for i,x in enumerate(z) if x)}
        o=dict(source=0,sinks=[3,4,5],edges=[[*ARCS[i],z[i]] for i in new],D=D,d=d)
        while repairs:
            bit=repairs&-repairs
            repairs-=bit
            init=[[new[i] for i in p] for p in TRIPLES[bit.bit_length()-1]]
            assert check(o,init)>D
            paths,error,steps=on_example(o,init)
            assert check(o,paths)==error*D<=D
            assert d>4 or (len(steps)==1 and steps[0]["kind"]!="two")
            stats["repaired"]+=1
            stats[steps[0]["kind"]]+=1
    return stats

def main():
    end=8 if '--full' in sys.argv else 5
    combined=Counter()
    for d in range(1,end+1):
        stats=Counter()
        for D in range(d,end+1):
            stats.update(run(D,d))
        combined.update(stats)
        print('d',d,'D up to',end,dict(sorted(stats.items())),flush=True)
    print('Combined',dict(sorted(combined.items())))
if __name__=='__main__':main()
