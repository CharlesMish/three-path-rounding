"""Read the nine drawn arcs and seven table columns of Appendix B in the source.
Check the cost markings independently against the path splits and score all choices.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import re

if not __debug__:
    raise RuntimeError("Enable assertions")
s = Path(__file__).with_name("MIRROR-Three-Direct-r7.tex").read_text(encoding="utf8")
s = s.split(r"\hd{B}", 1)[1]
pic, table = s.split(r"\captionline{6}", 1)
arcs, charged, labels = set(), set(), {}
for style, start, body, end in re.findall(
        r'\\draw\[([^]]+)\]\s*\((\w)\)([^;]*?)\((\w)\);', pic):
    e = start+end
    assert e not in arcs
    arcs.add(e)
    label = re.findall(r'\{\$(\w+)\$\}', body)
    if 'dashed' in style.split(','):
        charged.add(e)
        assert label == [e], (label, e)
    elif label:
        labels[e] = int(label[0])
assert len(arcs) == 9 and charged == {'sA', 'sQ', 'uB'}
assert labels == dict(su=24, uv=14, vw=9)
print("Nine edges. Charged edges", sorted(charged))

def edges(path):
    return [a+b for a,b in zip(path, path[1:])]

def paths(start, end):
    if start == end:
        yield start
    else:
        for a,b in sorted(arcs):
            if a == start:
                for p in paths(b, end):
                    yield a+p

reference = Counter()
demand, unit, options = {}, {}, {}
for row in table.split(r'\midrule',1)[1].split(r'\bottomrule',1)[0].strip().splitlines():
    t, d, paid, free, price, a, b = re.findall(r'\$(\w+)\$', row)
    demand[t] = int(d)
    assert int(a)+int(b) == demand[t]
    assert set(paths('s',t)) == {paid, free}
    assert charged.intersection(edges(paid)) == {paid[-2:]}
    assert charged.isdisjoint(edges(free))
    unit[paid[-2:]] = int(price)
    options[t] = paid, free
    for p, f in [(paid, int(a)), (free, int(b))]:
        for e in edges(p):
            reference[e] += f

assert demand == dict(A=15, Q=10, B=15) and set(unit)==charged
assert set(reference)==arcs and all(reference[e]==x for e,x in labels.items())
assert all('su' in edges(p) for p in options['B'])
def cost(y):
    return sum(unit[e]*y[e] for e in charged)

assert cost(reference) == 58
scores = {}
for choice in product((0,1),repeat=3):
    y=Counter()
    for t,k in zip('AQB',choice):
        for e in edges(options[t][k]):
            y[e]+=demand[t]
    excess=max(y[e]-reference[e] for e in arcs)
    error=max(abs(y[e]-reference[e]) for e in arcs)
    scores[choice] = cost(y), excess, error
    if sum(choice)>=2:
        assert excess >= 16
    if choice[:2] == (1,1):
        assert y['su'] == 40
assert len(scores)==8 and min(c for c,x,m in scores.values() if x<=15)==60
assert min((c,m) for c,x,m in scores.values() if m<=15)==(60,6)
c,x,m=scores[0,1,0]
assert c==60 and m==6
print("Both B paths use su. Free A and Q give 40 on su.")
print("Eight routings. Reference cost 58. Best admissible cost 60, attainable with maximum error 6.")
