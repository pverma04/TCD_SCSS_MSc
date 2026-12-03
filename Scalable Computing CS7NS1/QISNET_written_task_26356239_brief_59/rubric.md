# QIS-NET final written task — marking rubric

**Numeric mark, 0–100.** Five criteria, each scored 0–3, weighted:

| Criterion | Weight | Score 0 | Score 1 | Score 2 | Score 3 |
|---|---|---|---|---|---|
| **C1 Claim framing** (block A) | 15 | misreads the item or picks a claim not in it | states the claim loosely; tag copied without reason | accurate claim; tag given with a thin reason | accurate claim; tag justified against what is demonstrated vs proposed |
| **C2 Construct** (block B) | 25 | no module construct, or the wrong one | names a construct without notation or source | correct construct, notation or source but not both | correct construct, precise notation, correct lecture/tutorial, and why it applies to *this* claim |
| **C3 Quantitative bridge** (block C) | 25 | no number, or a number unrelated to the artefact | a figure from the artefact but no quantitative link to the claim | a quantitative link attempted — the figure is traced and compared to the claim's scale or an SLO — but units, arithmetic or assumptions are incomplete, **or the bridge is a disclosed analogy rather than a valid transfer** | artefact figure, units, arithmetic and the load-bearing assumptions all explicit, and the bridge is valid |
| **C4 Boundary** (block D) | 20 | no boundary | generic ("noise", "errors") | correct failure family | correct failure family in the module's terms, and names which term in the construct does the damage |
| **C5 Contribution** (block E) | 15 | absent or a restatement | an opinion with no test | a falsifiable claim | falsifiable, non-obvious, consistent with B–D, with an observable and a comparison |

**Mark** = Σ (score ÷ 3) × weight, rounded to the nearest integer (0–100).

**C3 is the discriminator.** A valid bridge transfers a quantity the artefact
really measures to the claim's scale with a stated model. A network throughput
is not a clinical accuracy; a shot count is not a coherent oracle-depth budget;
a simulator fidelity is not a whole-system energy. A **disclosed, well-reasoned
analogy earns at most C3 = 2**, however elegant; an undeclared one is an
`evidence_risk` flag. Decorative ratios receive C3 = 1.

## Gates (applied after the rubric, in this priority order)

| Condition | Effect |
|---|---|
| the page is not about a brief item, or the same text appears in another student's page | **referred for academic-integrity review**; an established misconduct/off-brief decision under course policy gives **0**. A referral is a review, not a finding |
| the artefact number does not appear in the artefact (G5 fail) | capped at **30** and flagged `evidence_risk` |
| verifier FAIL (length, blocks, citations, item choice, falsifier) | final mark capped at **40** |

A mechanical format check must never itself trigger a misconduct outcome, and
matching standard headings, formulae or the mandatory falsifier phrase is not
evidence of copying.

## Bands for reporting only (the mark is numeric)

| Mark | Band | Meaning |
|---|---|---|
| 85–100 | A | transfers the module's machinery to a new claim and quantifies it correctly |
| 70–84 | B | correct transfer with thin quantification or a partial boundary |
| 55–69 | C | recognises the construct but does not make it bite |
| 40–54 | D | module content named, not used; or a compliance failure |
| 0–39 | E | assertion without grounding, or fabricated evidence |

## Calibration rule (before the first live cohort)

Mark `golden/` with this rubric. Agreement with `golden/marks.json` must be
**within ±1 level on every criterion, within ±5 on the final mark, and in the
same band** for all 13 anchors. ±1 level per criterion alone is too loose: five
independent one-level disagreements can move the mark by a third of the range.
If an anchor falls outside the standard, fix the descriptor wording, not the
anchor. A **second marker marks all 13 blind** and the per-criterion and
final-mark disagreement is recorded once; then re-check on 10% of live
submissions against human marks, including capped and borderline cases, and
investigate any criterion whose disagreement exceeds one level. A human override
is always preserved and recorded.

## What must NOT influence the mark

- Fluency, length beyond the word budget, or confidence of tone.
- Agreement with the ITEM's framing: a student may argue the claim is
  over-stated, as long as block D and block E do the work.
- The item's `status` tag matching the student's tag. The *justification* is
  marked, not the label.
- Domain choice: all ten domains carry the same weight.
