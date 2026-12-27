# Three paths with two equal largest demands
Charles Mish · Revision 7 · 27 December 2026

This ten-page working paper proposes a constructive proof for a single-source flow to three sinks on a finite DAG. The demands are 1, 1, r with 0 < r ≤ 1. Each demand must take a single path in the original support. The claimed absolute error on every edge is at most one. There is no cost condition. AI systems were used extensively to develop, write, illustrate and test the argument. The draft awaits independent human review.

## Reading the proof

- Page 1 gives the precise claim and related results. Page 2 shows the two starts and the region with a single entrance.
- Pages 3–4 give the first rounding and both exchange cases. Pages 5–6 explain why an unsuccessful exchange still allows a second construction.
- Pages 7–8 join the pieces, reconnect the prefix, prove termination and collect the eight references.
- Page 9 traces a failed first exchange on a grid. Page 10 explains why preserving cost can fail even when the edge errors are small enough.

## Revision notes

The statement of Theorem 1, its two computation guarantees and the routing implementation are unchanged. The proof now records the slightly tighter auxiliary count of at most min(N, |V| − 3) repairs because every sink is excluded as a defect tail. The opening states the status of the proposed proof and the role of AI. Bibliography entries are linked from the citations. The last diagram explicitly labels its three positive-cost edges. Both routes to B use su. The final paragraph makes the scope of the examples explicit.

## Checking the results

Use standard-library Python 3.10 or newer with assertions enabled, from this directory.

```sh
python3 -B replay.py
python3 -B replay.py --full
python3 -B unified.py both_need_lift.json
```

The first command checks the manifest and repeats ten program logs. The full option extends the six-vertex census to denominator 8. These finite tests are diagnostics. The proposed general proof is in the paper.

- `unified.py` implements the routing construction. Inputs have a denominator D, a numerator d, the source, sinks in A, B, Q order, edge loads in integer ticks and optional initial paths given by edge indices.
- `figures6.py` checks the numerical repair from Figure 5 on 21,700 parameter triples through denominator 100.
- `figure_cost.py` reads the Figure 6 TikZ edges and table directly from the TeX source. It checks the dashed edges, reconstructs the loads and scores all eight routings. The separate `cost_checks.py` also verifies the parametric examples with exact arithmetic.
- The earlier examples in `previous/` are regression fixtures. No external papers or services are needed to run the code.

## Typesetting

Build a copy of the source in another directory to preserve the archived PDF for checksum comparisons. Use XeLaTeX with Latin Modern, Lato and TikZ. Run twice for links and bookmarks.

```sh
xelatex -no-shell-escape -halt-on-error MIRROR-Three-Direct-r7.tex
xelatex -no-shell-escape -halt-on-error MIRROR-Three-Direct-r7.tex
```
