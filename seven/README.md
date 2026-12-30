# Where can the third 296 go?

[Paper, Sections 8–9](../notes/Two-Sided-Routing-Draft.pdf) · [Verifier](verify_seven.py) · [Repository](../README.md)

Try to keep the change on every edge within **296**. Trace the deliveries backwards from their sinks. One delivery of 296 arrives at block 1, another at block 2. The third delivery, on edge J, can choose either block.

The diagram hides four smaller deliveries, one per block. The key step is **Lemma 7** on page 8. When a block receives exactly one 296 on each of A and H, plus its smaller delivery on M, both large deliveries must leave together on L. The smaller one takes K. The proof checks the internal wiring. Here you can explore what follows from that rule.

![Three deliveries of 296 start at the left. J can go to block 1 or block 2. Double lines denote a shared edge.](step-0.svg)

**Choose a branch.** Open either row to see where the pair goes. Edge labels show the original loads. A double line represents two deliveries on one edge.

<details>
<summary><b>Send J to block 1</b></summary>

The pair weighs 592. Block 1 sends it to L₁, an edge of load 295. The increase is 297, one too many.

![Block 1 puts both deliveries on a 295. The error is 297.](step-1.svg)

</details>

<details>
<summary><b>Send J to block 2</b></summary>

Block 2 sends the pair to L₂. This time the shared edge carries 454 in the original flow. The increase is only 138.

![Block 2 puts the pair on a 454. This is allowed.](step-2.svg)

<details>
<summary>Can the pair stay together at the first fork?</summary>

Even the larger edge only carried 295. Both together would raise its load by 297. One must take each edge, so block 3 receives one big delivery on A₃ and one on H₃.

![Neither 295 nor 159 can carry both. The paths split.](step-3.svg)

<details>
<summary>What happens inside block 3?</summary>

Lemma 7 brings them back together on L₃. Its original load of 390 makes the increase 202. Ahead, the two edges carried 295 and 95. Can either carry both?

![The two paths reunite on an edge of load 390.](step-4.svg)

<details>
<summary>Follow the pair into block 4</summary>

They have to split again, so block 4 receives a big delivery at each of A₄ and H₄. Lemma 7 puts both on L₄. Its original load is 295. Again the increase is 297.

![Block 4 reunites the pair on a 295. The error is 297.](step-5.svg)

</details>
</details>
</details>
</details>

<details>
<summary><b>Compare the outcomes and check the minimum</b></summary>

Both choices contradict the assumed bound of 296. All original loads and demands are integers, and Table 3 gives a routing with error 297. This proves the exact minimum.

![Each branch fails at a different edge of load 295. There are no routings within 296 and 1,447,818,420 within 297.](step-6.svg)

From the repository root, run `python3 -B seven/verify_seven.py` to reproduce the count. Each sink is distinct.

</details>
