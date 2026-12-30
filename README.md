# Two-sided single-source routing

**Charles Mish · Working paper · 30 December 2026**

[Read the nine-page draft](notes/Two-Sided-Routing-Draft.pdf) · [LaTeX source](notes/Two-Sided-Routing-Draft.tex) · [Follow the two choices](seven/README.md) · [Python verifier](seven/verify_seven.py)

A single source supplies a collection of sinks in a directed acyclic network. The original flow can split. Now choose one path per sink in the positive support of that flow and send the sink's entire demand along it. Can every edge stay within the largest demand of its original load, in either direction? There is no cost constraint.

[Bérczi, Liu, Reis and Tarnawski](https://arxiv.org/abs/2608.13983) disproved the general Morell–Skutella conjecture. The family in their Theorem 17 starts at 17 sinks.

**Four sinks are enough.** After the 29 December draft, I learned of an earlier manuscript, [*The exact destination threshold for two-sided single-source unsplittable flow rounding*](https://github.com/vxnuaj/math-conjectures/blob/7c961277dd6c6fece2fe29448f8118c742622868/MorellSkutella/destination-threshold.pdf) (revision 3, 16 December 2026). It gives a different proof for three sinks and a four-sink counterexample, establishing the exact threshold. The [project hosted by vxnuaj](https://github.com/vxnuaj/math-conjectures/tree/7c961277dd6c6fece2fe29448f8118c742622868/MorellSkutella) includes Lean formalizations of both results and is marked under review.

We independently reconstructed the four-sink network from Section 8 and Appendix B and confirmed its minimum error of 347 for demands 346, 346, 269 and 335. This was a computational check of the example. We have not rerun the Lean proofs.

## What this note contributes

This note gives a path repair argument for three sinks and a compact seven-sink example. The four-sink example has 17,362 vertices and 26,732 arcs. The seven-sink example below has 83 vertices and 117 arcs.

| Result proposed in the draft | Where to read |
| --- | --- |
| **Three sinks.** The bound holds for demands 1, 1, r with 0 < r ≤ 1. A rescaling argument extends it to any three positive demands. | Sections 2–7, with the corollary on page 7 |
| **Seven sinks.** An 83-vertex, 117-arc example has demands 296, 296, 296, 252, 231, 199, 199 and minimum error 297. | Sections 8–9 on pages 7–9, readable on their own |

> **Review status**  
> AI systems were used extensively in the search, arguments, writing, code and illustrations. This note awaits independent human expert review. [Corrections and references](https://github.com/CharlesMish/three-path-rounding/issues) are welcome.

## Check the seven-sink example

From the repository root, run the following with Python 3.9 or newer and assertions enabled. The verifier is a single file using only the standard library.

```sh
python3 -B seven/verify_seven.py
```

It checks the directed acyclic graph, conservation, all 40 entries in Table 2, the 1,040 local path triples per block in Lemma 7, and the explicit routing in Table 3. A reverse topological count then checks every edge, including unused ones. Paths are distinguished by their named sinks, even for equal demands.

| Maximum absolute error allowed | Number of routings |
| ---: | ---: |
| 296 | 0 |
| 297 | 1,447,818,420 |

The lower bound and matching routing are both in the paper. The program checks this particular network. The proof for arbitrary three demands is mathematical.

## Build the paper

Use a TeX Live installation with pdfLaTeX, TikZ, Latin Modern and the packages listed in the source. Both diagrams are in the source file.

```sh
cd notes
pdflatex -halt-on-error Two-Sided-Routing-Draft.tex
pdflatex -halt-on-error Two-Sided-Routing-Draft.tex
```

## Earlier work

[Revision 7](https://github.com/CharlesMish/three-path-rounding/releases/tag/r7) covers the case of two equal largest demands. Its [original README](r7-guide.md) includes the repair example and reproduction instructions. The original archive, extracted files and root `verify.py` remain unchanged. That script checks the R7 archive only.
