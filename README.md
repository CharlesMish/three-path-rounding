# Two-sided single-source routing

**Charles Mish · Working papers · 31 December 2026**

[Strict routing for three sinks (PDF)](notes/Strict-Three-Sinks.pdf) · [LaTeX source](notes/Strict-Three-Sinks.tex) · [Check the worked example](three/check_switch.py)

A source sends flow to several destinations. The flow can split, but each destination must now receive its full demand along one path. Choose paths using only edges that carried positive flow. How much must the load change on any edge, including an edge left empty?

## Three sinks and a strict inequality

**Proposed result.** On a finite directed acyclic graph with three positive demands, there is a choice of paths for which every absolute change is **strictly less** than the largest demand. The claim includes real demands and real reference loads. There is no cost constraint.

The [December 16 threshold manuscript](https://github.com/vxnuaj/math-conjectures/blob/7c961277dd6c6fece2fe29448f8118c742622868/MorellSkutella/destination-threshold.pdf) establishes the **at most** bound for three sinks and treats strictness with a unique largest demand. Section 9 asks what happens when the two largest demands tie and the third is smaller. The new draft proposes a proof for that case.

> **Review status**  
> I used AI extensively in the search, proofs, writing, code and figures. The proposed proof awaits independent human expert review. [Corrections and references](https://github.com/CharlesMish/three-path-rounding/issues) are welcome.

### Reading the proof

| Pages | Question |
| --- | --- |
| 1–3 | How do real demands reduce to two equal blue demands and a smaller red one? |
| 4–6 | Which placements must survive when the flow is rescaled? |
| 7–8 | When can ordinary rounding fail, and what does the resulting cut tell us? |
| 9–12 | How do the two tables preserve enough choices for red? |
| 13 | How does a single edge force two users apart? A worked example with demands 3, 3, 2. |
| 14 | How does the claim relate to earlier work, and how can one find the paths? |

The proof uses no finite search. To check the page 13 illustration separately, run the following from the repository root with Python 3.9 or newer.

```sh
python3 -B three/check_switch.py
```

The script follows all six displayed rows and the remaining choice on wire `q`. It also checks why the diagonal cannot carry two users. Their combined weight would be at least five on an edge of load two, so the error would be at least three.

## Four sinks and a compact seven-sink example

[Bérczi, Liu, Reis and Tarnawski](https://arxiv.org/abs/2608.13983) disproved the general Morell–Skutella conjecture. The family in their Theorem 17 starts at 17 sinks.

**Four sinks are enough.** The earlier manuscript [*The exact destination threshold for two-sided single-source unsplittable flow rounding*](https://github.com/vxnuaj/math-conjectures/blob/7c961277dd6c6fece2fe29448f8118c742622868/MorellSkutella/destination-threshold.pdf) (revision 3, 16 December 2026) gives a four-sink counterexample, establishing the exact threshold. The [project hosted by vxnuaj](https://github.com/vxnuaj/math-conjectures/tree/7c961277dd6c6fece2fe29448f8118c742622868/MorellSkutella) includes Lean formalizations of both results and is marked under review.

We independently reconstructed the four-sink network from Section 8 and Appendix B and confirmed its minimum error of 347 for demands 346, 346, 269 and 335. This was a computational check of the example. We have not rerun the Lean proofs.

The [December 30 paper](notes/Two-Sided-Routing-Draft.pdf) ([LaTeX](notes/Two-Sided-Routing-Draft.tex)) gives a separate path repair proof of the non-strict three-sink bound in Sections 2–7. Sections 8–9 give a compact **seven-sink example** with 83 vertices and 117 arcs. Its largest demand is 296 and its minimum error is 297.

[Follow the two choices in the seven-sink example](seven/README.md) · [Python verifier](seven/verify_seven.py)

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

The lower bound and matching routing are both in the December 30 paper. The program checks this particular network. The proof for arbitrary three demands is mathematical.

## Build the papers

Use TeX Live with TikZ and Latin Modern. The source files contain the figures. The strict paper uses XeLaTeX, and the December 30 paper uses pdfLaTeX.

```sh
cd notes
xelatex -halt-on-error Strict-Three-Sinks.tex
xelatex -halt-on-error Strict-Three-Sinks.tex
pdflatex -halt-on-error Two-Sided-Routing-Draft.tex
pdflatex -halt-on-error Two-Sided-Routing-Draft.tex
```

## Earlier work

[Revision 7](https://github.com/CharlesMish/three-path-rounding/releases/tag/r7) covers the case of two equal largest demands. Its [original README](r7-guide.md) includes the repair example and reproduction instructions. The original archive, extracted files and root `verify.py` remain unchanged. That script checks the R7 archive only.
