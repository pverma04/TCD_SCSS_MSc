# QIS-NET final written task — Brief 59

**Student ID: 26356239** · **Your brief: brief_59** · 10% of the module · replaces Quiz 5 · individual work · due end of Week 11

This handout is issued to you personally. Your item set is yours alone — do not share it.

---

**10% of the module · replaces Quiz 5 · individual work · one side of A4**

## Choose ONE of these four items

| # | Domain | Claim in circulation | Evidence status |
|---|---|---|---|
| 1 | sustainability and energy | Quantum simulation will find catalysts for green ammonia at ambient pressure. | `proposed` |
| 2 | arts, humanities and society | A quantum computer is a parallel machine that tries all answers at once. | `taught-model` |
| 3 | sensing, metrology and clocks | Squeezed light improves gravitational-wave detector sensitivity. | `demonstrated` |
| 4 | computing and optimisation | Grover search gives a quadratic speed-up for unstructured search. | `taught-model` |

Item ids: `SUS-03`, `ART-08`, `SEN-05`, `COM-06`.

## Then write the memo in these six numbered blocks

| Block | Words | What it must contain |
|---|---|---|
| **A. Framing** | 60 | Name your chosen item, its domain, and its claim in one sentence. State the evidence tag you judge it deserves (`demonstrated` / `preprint` / `proposed` / `taught-model` — the tag is not an ordered scale of truth: a claim can be a preprint and demonstrated, and you may argue it is unsupported or incorrect as stated) and say why in at most two more sentences. |
| **B. Construct** | 110 | Name the module construct you will use, precisely, with its notation (a formula, a bound, a protocol step). Name the lecture or tutorial it comes from. |
| **C. Numbers** | 140 | Take ONE figure from your own project work (Project 1 results, or Project 2 variant parameters / results) and use it to estimate something about the claim. Give the figure with its artefact key and units, the arithmetic, and every assumption. Label each quantity: quoted artefact value, named constant or external datum (say where it comes from), or a value you derived. |
| **D. Boundary** | 120 | Where does the claim fail? Name the failure family in the module's own terms and say which term in your construct does the damage. |
| **E. Contribution** | 100 | Give one insight of your own: a prediction, a design variant, or a criticism that follows from B-D. End with 'This would be falsified if ...' naming an observable and a comparison. |
| **F. Ledger** | 40 | At least three citations in the form W05/L1, T-W06/L2 or P2:T4, then rank the other three items in this brief — naming each by its exact id — by how soon the module's methods could test them, with a short reason each (two or three words). 'How soon' means: testable now with the module's own simulator and tools; testable with a modest extension of them; or needing hardware or theory the module does not cover. |

Total 500–650 words, counted as whitespace-separated tokens (the verifier's count is authoritative). If you submit a PDF: one side of A4, 11 pt, 2 cm margins, digital (text-bearing) only — a scan cannot be read. Plain text or Markdown are equally accepted; blocks may be headed `A. Framing`, `**A. Framing**` or `## A. Framing`.

## Rules

- Individual work. Your item set is yours; the numbers must be yours.
- Every construct must be a module lecture or tutorial. The headline figure in block C must come from your own project artefact, quoted exactly; constants, external data and assumptions must be labelled for what they are, and derived values marked as derived.
- Cite as `W03/L2`, `T-W05/L1`, `P2:T4`.
- Quote your project figure exactly as it appears in your artefact and submit that artefact with the page, renamed to `student_artefact.json`. Your brief is identified automatically from the item ids on your page; do not upload your brief JSON — it is not accepted.
- The `status` tag is a starting point, not an answer: you are marked on whether you can justify your own judgement.

## Before you submit

```
python verify_submission.py --page my_memo.txt --brief brief_59.json --artefact student_artefact.json
```

It checks length, blocks, citations, your chosen item, that your quoted number really occurs in your artefact, and the falsifier, and prints PASS/WARN/FAIL lines with reasons. A FAIL caps the mark at 40 — or at 30 if your quoted figure is not in your artefact. Suspected copying or off-brief pages are referred for staff review separately; a referral is a review, not a finding.

## How it is marked (numeric, 0–100)

| Criterion | Weight | Full marks when |
|---|---|---|
| C1 Claim framing | 15 | the claim is stated accurately and your evidence tag is justified |
| C2 Construct | 25 | the module construct is correct, in notation, with its correct source, and you say why it applies to this claim |
| C3 Quantitative bridge | 25 | your own figure, units, arithmetic and the load-bearing assumptions are all explicit, and the bridge from artefact to claim is valid |
| C4 Boundary | 20 | the right failure family, in the module's own terms, tied to the term in your construct that does the damage |
| C5 Contribution | 15 | a falsifiable, non-obvious insight that follows from B–D, with an observable and a comparison |

Declare AI-assistant use if any, per module policy. Marked against this rubric with human sampling.

---

## Your submission checklist

Upload **exactly two files** to the Grade Centre submission point:

1. **Your page** — `memo.txt`, `memo.md` or `memo.pdf` (a digital, text-bearing PDF; a scan cannot be read). 500–650 words, blocks A–F labelled, each once, in order. Block A opens with your chosen item's exact id; block F names the other three items by their exact ids.
2. **Your artefact** — your Project 1 `results.json` or Project 2 `variant_params.json`, **renamed to `student_artefact.json`**. Quote your block C figure exactly as it appears in this file.

Do **not** upload this brief or any brief JSON — your brief is identified automatically from the item ids on your page.

**Check before you submit:**

```
python verify_submission.py --page memo.txt --brief QISNET_written_task_26356239_brief_59.json --artefact student_artefact.json
```

(`verify_submission.py` was given out with the task; `QISNET_written_task_26356239_brief_59.json` is the machine copy of your brief, issued with this handout.)

The checker prints PASS/WARN/FAIL lines with reasons. A FAIL caps the mark at 40; a figure not traceable to your artefact caps it at 30. The gate score (100/40/30) is **not** your mark — the 0–100 mark comes from the marker. Unlimited resubmissions before the deadline; the last submission is graded.

Full rules, rubric and worked samples are in `assignment.md` and `samples/` (published on the module page). Declare AI-assistant use if any, per module policy.
