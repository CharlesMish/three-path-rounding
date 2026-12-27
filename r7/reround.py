"""Reround the two edge-disjoint parts of the exterior residual on exchange failure."""
from collections import Counter
from constructive import bal, extract, walk
from direct import count


def reround(E, p, v, T, D, d, failure, row):
    """Return the moved large index and exterior paths in terminal order."""
    assert 5 <= d < D
    W, rank, n, h = (failure[key] for key in ('W', 'rank', 'n', 'h'))
    y = {i: x - n[i] for i, (_, _, x) in E.items()}
    assert min(y.values()) >= 0 and v in W
    assert h is not None and E[h][0] not in W and y[h] >= D
    anchor = min((i for i, (u, _, _) in E.items() if u not in W and y[i] >= D),
                 key=lambda i: rank[E[i][0]])
    t, H, _ = E[anchor]
    assert rank[t] <= rank[E[h][0]]
    early = {i for i, (_, b, _) in E.items() if rank[b] <= rank[t]}
    g, = (i for i in early if E[i][0] in W and E[i][1] not in W)
    w, z, load = E[g]
    assert load < d and n[g] == 1 and p not in W
    first = {anchor} | {i for i in early if E[i][0] not in W}
    y1 = {i: y[i] if i in first else 0 for i in E}
    y2 = {i: y[i] if i not in first and i != g else 0 for i in E}
    A, B, k, r = bal(E, y)[v], bal(E, y)[p], y[g], y[anchor]
    assert D+d <= A <= 2*D-1 and 0 <= B <= D-3
    assert A+B == 2*D+d-3 and 0 < k <= d-2 and D <= r <= B+k
    lost = Counter({p:B, z:k, H:-r})
    lost.subtract(bal(E, y1))
    assert min(lost.values()) >= 0 and sum(lost.values()) == B+k-r < k
    target = Counter({v:A, H:r})
    target.update(lost)
    target.subtract({T[0]:D-1, T[1]:D-1, T[2]:d-1, w:k})
    assert bal(E, y2) == target
    C = D-1

    def rounded(mass, starts, ends, special=False):
        L = {i: mass[i] // C for i in E}
        U = {i: (mass[i]+C-1) // C for i in E}
        if special:
            for i, (a, b, x) in E.items():
                if mass[i] and rank[b] <= rank[w]:
                    U[i] = max(U[i], 1+int(x >= d))
        flow = count(E, starts, ends, L, U)
        assert flow is not None
        return flow

    f = rounded(y1, [p, z], [H, H])
    port = extract(E, f, p, H)
    other = extract(E, f, z, H)
    assert not any(f.values())

    f = rounded(y2, [v, v, H, H], [w, *T], True)
    to_exit = extract(E, f, v, w)
    paths = [None] * 3
    j = next(j for j, end in enumerate(T) if walk(E, v, end, f) is not None)
    paths[j] = extract(E, f, v, T[j])
    keep = next(i for i in (0, 1) if i != j)
    last = 3-j-keep
    paths[keep] = port + extract(E, f, H, T[keep])
    paths[last] = to_exit + [g] + other + extract(E, f, H, T[last])
    assert not any(f.values())
    row.update(repair='reround', protected_edge=h, anchor=anchor, early_exit=g,
               side_loss=B+k-r, direct_terminal=j, port_terminal=keep)
    return 1-keep, paths
