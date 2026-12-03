# Demo brief — three marked outputs

All three answer the same item (`NET-02`, metro-scale entanglement distribution)
against the same artefact, so the marks differ only by reasoning quality. Use
them to train or check a marker: the marker must reproduce these criterion scores
**within ±1 level**, the final mark **within ±5**, and the same band before
marking live work.

| Output | Words | Gates | Rubric | Final |
|---|---|---|---|---|
| [`high.md`](high.md) | 650 | all pass | 95 | **95** |
| [`medium.md`](medium.md) | 541 | all pass | 62 | **62** |
| [`low.md`](low.md) | 517 | **G5 fails** (figure not in artefact) | 30 | **30** (cap 30 applies; it coincides with the rubric) |

```
mark = Σ (score/3) × weight        weights: C1 15  C2 25  C3 25  C4 20  C5 15
```

---

## high.md — 95

| Criterion | Score | Evidence and reason |
|---|---|---|
| C1 framing | 3 | *"I tag it `demonstrated` but only in the sense that links exist between pairs of nodes: what is demonstrated is a link, not a service"* — the tag is narrowed deliberately, which is the judgement C1 asks for |
| C2 construct | 3 | *"each pair decays as F(t) = 0.25 + (F0 − 0.25)e^{−t/T2}"* with both sources (W07/L1, W03/L1), and the q_swap / f_swap distinction is drawn correctly — a success probability is not multiplied into a fidelity |
| C3 numbers | 3 | 468 → 156 pairs/s for a three-fold loss; 2.14 → 6.41 ms wait; 6.41/43.9 ≈ 0.146 of T2; 1 − e^{−0.146} ≈ 13.6% of the fidelity above the floor ≈ 0.063; lands ≈ 0.65, **below** the 0.6921 threshold by ≈ 0.04; break-even wait 2.08 ms derived from the decay law. Units, arithmetic and four named assumptions, and the conclusion follows the numbers instead of reversing them |
| C4 boundary | 3 | decay (the estimate already fails at a three-fold loss), bottleneck (`min(a_L p_L, a_R p_R)`), and the missing control plane, each tied to the term that does the damage, including W05/L2 and W04/L2 |
| C5 contribution | 2 | **not 3**: the falsifier is real and its 0.05-of-T2 threshold is now derived from block C, but the headline insight — that memory lifetime, not link loss, limits the next hardware generation — is asserted from engineering judgement, not derived from the construct |

## medium.md — 62

| Criterion | Score | Evidence and reason |
|---|---|---|
| C1 framing | 2 | claim stated correctly; the tag is given with a thin reason (*"links of this kind have been built and reported"*) and never narrowed to what is actually demonstrated |
| C2 construct | 2 | names the link budget and decay with sources, but no notation and no explicit `min` bottleneck: *"the end-to-end fidelity is the product of the two link fidelities and the swap terms"* |
| C3 numbers | 2 | four artefact figures quoted correctly with units (203.3, 257.8, 0.7135, 37.4651, 0.8823) and each compared to its SLO — that comparison is the attempted quantitative link the rubric's 2 requires, but *"on that basis the same physics should hold over a metro span"* is an assertion, not a derived transfer, so it is not a 3 |
| C4 boundary | 2 | right family — loss, waiting, decay, synchronisation, "demonstration is not a service" — but generic; no term is identified as the one that fails |
| C5 contribution | 1 | *"This would be falsified if metro links with long waiting times still met their fidelity targets in practice"* — no observable, no threshold, no comparison |

## low.md — 30

| Criterion | Score | Evidence and reason |
|---|---|---|
| C1 framing | 2 | claim stated, but the tag is justified by popularity: *"there are many papers about quantum networks and several companies selling quantum networking equipment, so the claim is not really in doubt"* |
| C2 construct | 1 | module topics named (*"we covered swapping and purification"*, W05/L1) with no construct, no notation, no mechanism |
| C3 numbers | 0 | a fabricated figure, *"the efficiency of the protocol is about 0.0042"*, absent from the artefact; the verifier catches it (G5) |
| C4 boundary | 1 | *"The main boundary is noise and errors"* — generic, and then argued away as *"engineering problems rather than fundamental ones"* |
| C5 contribution | 1 | an analogy instead of an insight (*"the same path as classical networking"*), and the falsifier has no observable: *"if the technology fails in practice"* |

Rubric total = 10 + 8.33 + 0 + 6.67 + 5 = **30**. The G5 failure caps at 30, so
here the cap coincides with the rubric. The cap exists for the case this
submission does not quite reach: fluent, hollow pages that would otherwise score
in the forties or fifties. If C2 and C4 had been 2 each, the rubric would give 46
and the cap would produce **30** with the `evidence_risk` flag.

---

## The discriminators (what a marker should be able to name)

| | high | medium | low |
|---|---|---|---|
| Does the construct do work, or is it named? | work: it sets the arithmetic | named with sources, unused | named as a topic |
| Is the artefact figure *used* or *quoted*? | used to compute | quoted and compared to an SLO | invented |
| Does the conclusion follow the arithmetic? | yes: 0.65 vs 0.6921, margin derived | no estimate attempted | no estimate attempted |
| Is the boundary a term or a category? | a term (`min`, T2, control plane) | a category (loss, synchronisation) | a slogan (noise) |
| Is the falsifier testable? | yes, with a derived threshold | no threshold | no observable |
| Would a human examiner mark it differently from the AI? | no | maybe ±1 on C4 | no |
