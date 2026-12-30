# Three paths with two equal largest demands

**Charles Mish · Working paper · Revision 7 · 27 December 2026**

[Read the paper (PDF, 10 pages)](r7/MIRROR-Three-Direct-r7.pdf) · [Download the reproducibility package](MIRROR-Three-Direct-r7.zip?raw=true) · [View the TeX source](r7/MIRROR-Three-Direct-r7.tex)

A single source sends a real flow to three sinks on a finite directed acyclic multigraph. The sinks receive $1$, $1$ and $r$, with $0 < r \leq 1$. Can we give each sink just one path, using only edges that carried positive flow, and keep the change in load on **every edge** within one unit in either direction?

This draft proposes a constructive proof. For an original load $x(e)$ and paths $P_A,P_B,P_Q$, the target is

$$
\left|\mathbf{1}_{e\in P_A}+\mathbf{1}_{e\in P_B}+r\mathbf{1}_{e\in P_Q}-x(e)\right|\leq 1.
$$

The graph can be nonplanar and $1/r$ need not be an integer. The claim has no cost constraint.

> **Review status**  
> AI systems were used extensively to develop, write, illustrate and test the argument. The proposed proof awaits independent human review. Pointers to prior work, corrections and counterexamples are welcome in [Issues](https://github.com/CharlesMish/three-path-rounding/issues).

## A repair in eighths

Page 2 gives a visual guide to the proof. Page 9 shows why a failed first exchange matters. In that example $r=5/8$, and initially the smaller demand alone uses an edge carrying $14/8$ in the original flow. The construction reroutes a unit demand to join it.

| Edge | Original load | Before repair | After repair |
|---|---:|---:|---:|
| $sv$ | 14/8 | 5/8 | 13/8 |
| $vw$ | 8/8 | 5/8 | 13/8 |
| $wz$ | 4/8 | 5/8 | 8/8 |
| $zH$ | 9/8 | 8/8 | 16/8 |

Across the whole graph the maximum absolute error falls from **9/8 to 7/8**. Sections 4–6 explain how the failed exchange identifies a region with one entrance and why a repair moves any remaining violation downstream.

## Reproduce the checks

Use Python 3.10 or newer with assertions enabled. All scripts use the standard library. After cloning, run the following from the repository root.

```sh
python3 -B verify.py
cd r7
python3 -B unified.py both_need_lift.json
python3 -B replay.py
```

The first command checks the archived ZIP, the manuscript and every extracted file. The example prints `"normalized_error": "7/8"`. The replay checks 98 manifest entries and compares ten program outputs with their saved logs.

If you downloaded just the reproducibility ZIP, open the extracted `MIRROR-Three-Direct-r7` folder and start with the `unified.py` command above.

For the extended enumeration, run `python3 -B replay.py --full` in the same folder. The [recorded run](r7/range-full.log) covers 4,521,880 flow assignments on an ordered six-vertex graph through denominator 8 and repairs all 491,130 defective starting triples. These are finite tests. The general argument is in the manuscript.

See the [reproduction guide](r7/START_HERE.md) for the input format, individual checks and XeLaTeX instructions. [Appendix B](r7/MIRROR-Three-Direct-r7.pdf#page=10) explains why adding cost preservation changes the question.
