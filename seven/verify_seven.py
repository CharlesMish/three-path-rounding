#!/usr/bin/env python3
"""Independent integer check of Sections 8–9, Charles Mish, 29 Dec 2026.

Run with Python 3.9 or newer. No solver, external data or packages are needed.
Arc names match Figure 2 and Tables 1–3. We write ell for the script l.
Every path is labelled by its sink, even for equal demands.
"""
from collections import Counter
from itertools import product

# Table 1. Each row is in block order.
loads = {
    "A": (296,296,295,295), "M": (199,252,231,199), "H": (95,201,159,95),
    "a": (99,46,67,98), "a'": (197,250,228,197), "b": (99,205,162,99),
    "b'": (100,47,69,100), "X": (297,297,297,297), "t": (99,46,67,99),
    "R": (198,251,230,198), "Y": (194,247,226,194), "ell": (97,203,161,97),
    "r": (101,48,69,101), "Z": (295,295,295,295), "U": (394,341,362,393),
    "v": (97,44,65,96), "W": (297,297,297,297), "o": (2,2,2,2),
    "V": (295,295,295,295), "P": (97,203,160,97), "q": (198,92,135,198),
    "F": (297,297,297,297), "f": (99,46,67,99), "g": (198,251,230,198),
    "I": (99,205,163,99), "G": (198,251,230,198), "K": (295,295,295,294),
    "L": (295,454,390,295)
}
# Figure 2. Each pair lists the arcs in and out of one dot, in flow order.
block = [
    ("K","v g"), ("L","P G"), ("G","I f"), ("g f","F"), ("F","q b"),
    ("P q","V"), ("I","o ell"), ("V o","W"), ("v W","U"), ("U","a Z"),
    ("Z","r Y"), ("Y","t H"), ("ell r","R"), ("R t","X"), ("X","a' b'"),
    ("a a'","A"), ("b b'","M")
]
demand = {"J":296, "A2":296, "A1":296, "M2":252, "M3":231, "M1":199, "M4":199}
D = max(demand.values())
x = {e+str(i): row[i-1] for e,row in loads.items() for i in range(1,5)}
x.update(J=296, S3=1180, S2=885, S1=590, S4=589)

def network():
    # Topological list, including the four unnamed feeder arcs S1,...,S4.
    vertices = [("", "S3 S4"), ("S3","K3 S2"), ("S2","K2 S1"),
                ("S1","K1 L1"), ("S4","K4 L4")]
    for i in (4,3,2,1):
        for pair in block:
            vertices.append(tuple(" ".join(e+str(i) for e in side.split()) for side in pair))
        if i in (4,3):
            vertices.append((f"A{i} H{i}", f"L{i-1}"))
    vertices.append(("H1 H2","J"))
    vertices.extend((e,"") for e in demand)
    return [(ins.split(),outs.split()) for ins,outs in vertices]

def check_graph(vertices):
    assert len(vertices)==83 and len(x)==117 and min(x.values())>0
    assert sum(demand.values())==1769 and D==296
    tail, head = {}, {}
    for v,(ins,outs) in enumerate(vertices):
        for e in ins:
            assert e not in head and e in tail and tail[e] < v
            head[e] = v
        for e in outs:
            assert e not in tail
            tail[e] = v
        balance = sum(x[e] for e in outs)-sum(x[e] for e in ins)
        required = sum(demand.values()) if v==0 else -demand[ins[0]] if not outs else 0
        assert balance==required, (v,ins,outs,balance,required)
    assert tail.keys()==head.keys()==x.keys()
    print(f"Conserved acyclic flow on {len(vertices)} vertices and {len(x)} arcs. Supply {sum(demand.values())}.")
    return tail,head

def check_inequalities():
    # Table 2. Verify every entry against the actual loads.
    for e,row in {
        "Y":(301,301,301,301), "R":(297,297,297,297), "I":(396,343,364,396),
        "G":(297,297,297,297), "g":(297,297,297,297), "Z":(297,297,297,297),
        "v":(495,548,527,496), "V":(297,297,297,297), "K":(297,297,297,298),
        "U":(397,503,461,398)
    }.items():
        for i, m in enumerate(loads["M"]):
            weight = 2*D+m if e=="U" else 2*D if e in ("Z","v","V","K") else D+m
            assert weight-loads[e][i]==row[i]>D
    assert all(min(loads[e])>D for e in ("X","W","F"))
    print("All 40 entries of Table 2 and all 12 nonempty-arc tests pass.")

def check_block():
    # Separate path enumeration for Lemma 7. Leave L unconstrained so the
    # local conclusion can be observed also in blocks 1 and 4, where it
    # immediately contradicts the bound on L. Keep the bound on K.
    def paths_to(e):
        if e in ("K","L"):
            yield (e,)
            return
        parents, = [left for left,right in block if e in right.split()]
        for parent in parents.split():
            for prefix in paths_to(parent):
                yield prefix+(e,)
    paths = [list(paths_to(e)) for e in ("A","H","M")]
    assert [len(p) for p in paths]==[16,5,13]
    for i,m in enumerate(loads["M"]):
        feasible = []
        for triple in product(*paths):
            y = Counter()
            for path,weight in zip(triple,(D,D,m)):
                for e in path:
                    y[e] += weight
            if all(abs(y[e]-row[i])<=D for e,row in loads.items() if e!="L"):
                feasible.append(tuple(p[0] for p in triple))
        assert feasible==[("L","L","K")], (i+1,feasible)
    print("Lemma 7 passes in each block. Of 1,040 triples, only one passes before testing L.")

def check_routing(tail,head):
    # Table 3 with the source prefixes restored.
    paths = [
        "S4 K4 v4 U4 Z4 Y4 H4 L3 P3 V3 W3 U3 Z3 Y3 H3 L2 G2 f2 F2 q2 V2 W2 U2 Z2 Y2 H2 J",
        "S4 L4 P4 V4 W4 U4 Z4 r4 R4 X4 a'4 A4 L3 G3 I3 ell3 R3 X3 a'3 A3 L2 P2 V2 W2 U2 a2 A2",
        "S3 S2 S1 K1 v1 U1 a1 A1", "S3 S2 K2 g2 F2 b2 M2",
        "S3 K3 v3 U3 Z3 r3 R3 X3 b'3 M3", "S3 S2 S1 K1 g1 F1 b1 M1", "S4 K4 g4 F4 b4 M4"
    ]
    y = Counter()
    assert [p.split()[-1] for p in paths]==list(demand)
    for path in paths:
        edges = path.split()
        v = 0
        for e in edges:
            assert tail[e]==v, (path,e)
            v = head[e]
            y[e] += demand[edges[-1]]
    worst = max(abs(y[e]-x[e]) for e in x)
    assert worst==297 and y["X1"]==0
    print(f"Table 3 is feasible with maximum absolute error {worst}.")
    print("Tight arcs (reference -> routed)", ", ".join(
          f"{e} ({x[e]} -> {y[e]})" for e in x if abs(y[e]-x[e])==worst))

def count_routings(vertices,tail,head,bound):
    # After a reverse topological step, a state gives the current vertex of
    # each token. Its multiplicity counts all suffix choices giving that state.
    # When we visit v, every user of every arc into v must now be at v.
    # Assign each such token to one incoming arc. Check ALL incoming arcs,
    # including unused ones. No later choice can change their token sets.
    states = Counter({tuple(head[e] for e in demand):1})
    weights = tuple(demand.values())
    for v in range(len(vertices)-1,0,-1):
        ins = vertices[v][0]
        assert 1 <= len(ins) <= 2
        nxt = Counter()
        for pos,count in states.items():
            here = [i for i,p in enumerate(pos) if p==v]
            for choice in product(ins,repeat=len(here)):
                y = Counter()
                for i,e in zip(here,choice):
                    y[e] += weights[i]
                if all(abs(y[e]-x[e])<=bound for e in ins):
                    new = list(pos)
                    for i,e in zip(here,choice):
                        new[i] = tail[e]
                    nxt[tuple(new)] += count
        states = nxt
        if not states:
            return 0
    assert set(states)=={(0,)*len(weights)}
    return sum(states.values())

if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Please run without -O so all assertions are checked.")
    graph = network()
    tail,head = check_graph(graph)
    check_inequalities()
    check_block()
    check_routing(tail,head)
    for bound in (296,297):
        total = count_routings(graph,tail,head,bound)
        print(f"Routings with error at most {bound} = {total:,}")
        assert (total==0)==(bound==296)
    print("The optimum is exactly 297.")
