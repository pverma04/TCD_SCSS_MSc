# QIS-NET final written task — assessment brief

**Module:** Quantum Information Science and Engineering with Modern Networking (QIS-NET)
**Weight:** 10% of the module · replaces Quiz 5 · individual work
**Issued:** Week 10 · **Due:** end of Week 11 (see the Grade Centre for the exact date)
**Length:** one side of A4, 500–650 words · plain text, Markdown or a digital PDF
**Mark:** numeric 0–100, reported to the Grade Centre

---

## 1. What this task is for

The quizzes test whether you can do the module's calculations. The projects test whether you can build the module's systems. This task tests the third thing: whether you can **take a construct out of the module and make it bite on a claim from outside it**, and say where the claim breaks.

You will be given four claims, each from a different domain — imaging, sensing, networking, security, computing, data science, materials, medicine, sustainability or the arts and humanities. You choose **one**, and you write a one-page memo that translates it through the module.

## 2. The four items and the choice

Your brief lists four items, one per domain, each a claim currently in circulation with an evidence tag: `demonstrated`, `preprint`, `proposed` or `taught-model`. Every brief contains at least one demanding item.

The tags are **not a single ordered scale of truth**: `preprint` describes publication status, `proposed` describes development intent, `demonstrated` an empirical claim, and `taught-model` a pedagogical model. A claim can be a preprint *and* experimentally demonstrated. You may also judge a claim **unsupported or incorrect as stated** — say so, and make blocks D and E carry that judgement.

Choose the one you can say something precise about. The tag is a starting point, not an answer: you are marked on whether you can **judge** it, not on agreeing with it. You may argue that a `demonstrated` claim is over-stated, or that a `proposed` one is further along than it looks, provided blocks D and E carry the argument.

Some claims are deliberately provocative. Treat each as a claim in circulation to be audited, not as a position the module endorses.

## 3. The memo: six blocks, 500–650 words

Label each block. Headings may be `A. Framing`, `**A. Framing**` or `## A. Framing`, each on its own line, each appearing exactly once, in order A–F. The word counts per block are guidance for balance; the total — **500–650 words, counted as whitespace-separated tokens** (the verifier's count is authoritative) — is what is enforced.

| Block | Words | What it must contain |
|---|---|---|
| **A. Framing** | 60 | Your item **named by its exact id** (e.g. `NET-02`), its domain, the claim in one sentence. The evidence tag you judge it deserves, and why, in at most two more sentences. |
| **B. Construct** | 110 | The module construct you will use, precisely, with its notation (a formula, a bound, a protocol step). Name the lecture or tutorial it comes from. |
| **C. Numbers** | 140 | **One figure from your own project work** (Project 1 results, or Project 2 variant parameters or results). Give the figure with its artefact key and units, the arithmetic you do with it, and every assumption the estimate depends on. Label each quantity: quoted artefact value, named constant or external datum (say where it comes from), or a value you derived. |
| **D. Boundary** | 120 | Where the claim fails. Name the failure family in the module's own terms and say which term in your construct does the damage. |
| **E. Contribution** | 100 | One insight of your own — a prediction, a design variant, or a criticism that follows from B–D. End with **"This would be falsified if …"** naming an observable and a comparison. |
| **F. Ledger** | 40 | At least three citations in the module's format, then rank the other three items in your brief — **naming each by its exact id** — by how soon the module's methods could test them, with a short reason each (two or three words). |

**"How soon" has a shared meaning:** testable now with the module's own simulator and tools ranks first; testable with a modest extension of them ranks next; needing hardware or theory the module does not cover ranks last. A toy-model counterexample, a lab test and a field or clinical evaluation are not the same kind of test.

## 4. Rules

1. **Individual work.** Your brief is yours: no two students have the same item set, and the headline figure in block C must be from your own project artefact.
2. **Everything is grounded in the module.** A construct is a lecture or a tutorial; the headline number is a figure from your own project. Claims about the wider world may be cited, but they cannot replace the module construct.
3. **Citation format.** `W03/L2` = Week 3, Lecture 2. `T-W05/L1` = that week's tutorial. `P2:T4` = project 2, task 4. Three distinct citations minimum, each resolving inside the module (weeks W01–W10, lectures L1–L2, projects P1/P2, tasks T1–T6).
4. **Quote your artefact exactly.** Paste the figure as it appears in your artefact, and submit that artefact with the page **renamed to `student_artefact.json`**.
5. **Declare AI-assistant use** if you used one, per module policy. Declaring is not penalised; not declaring is misconduct.
6. **One side of A4.** If you submit a PDF: 11 pt, 2 cm margins, digital (text-bearing) only — a scan cannot be read. Anything past the page is not read.

## 5. How it is marked

Five criteria, scored 0–3 each, weighted:

| Criterion | Weight | Full marks when |
|---|---|---|
| C1 Claim framing | 15 | the claim is stated accurately and your evidence tag is justified |
| C2 Construct | 25 | the module construct is correct, in notation, with its correct source, and you say why it applies to *this* claim |
| C3 Quantitative bridge | 25 | your own figure, its units, the arithmetic and the load-bearing assumptions are all explicit, and the bridge from artefact to claim is valid |
| C4 Boundary | 20 | the right failure family, in the module's own terms, tied to the term in your construct that fails |
| C5 Contribution | 15 | a falsifiable, non-obvious insight that follows from B–D, with an observable and a comparison |

`mark = Σ (score ÷ 3) × weight`, rounded to the nearest integer.

**The gates.** A script checks six things before any marking: length, the six blocks, your citations, the item you chose, that your quoted figure really occurs in your artefact, and that block E contains a falsifier. Caps apply to the rubric mark in one priority order:

1. **Integrity/off-brief:** a page that is not about one of your brief's items, or that duplicates another student's, is referred for academic-integrity review; if the review establishes misconduct the mark is **0** under the module's misconduct procedure. A referral is a review, not a finding.
2. **Untraceable figure (G5):** the number in block C does not occur in your artefact — mark capped at **30** and flagged `evidence_risk` for the human sample.
3. **Any other gate failure** (length, blocks, citations, item choice, falsifier) — mark capped at **40**.

Matching standard headings, formulae or the mandatory falsifier phrase is **not** treated as copying. You can run the same script yourself (section 6) before you submit.

**Sampling.** Marks are produced against this rubric and a fixed proportion is checked by a human marker, together with every submission that is capped or flagged.

## 6. Submitting

Upload to the Grade Centre submission point — exactly two files:

1. your page — `memo.txt`, `memo.md` or a **digital** PDF (`memo.pdf`; a scanned PDF cannot be read);
2. the artefact you quote — renamed to **`student_artefact.json`**.

**Your brief is identified automatically** from the item ids on your page: block A names your chosen item's id and block F names the other three, so a complete page always identifies itself. Because no two briefs share more than two items, the identification is unique. **Do not upload your brief JSON — it is not accepted.** If the checker says it cannot identify your brief, it will tell you which ids it found; check that the ids in blocks A and F match your issued brief exactly and resubmit.

**Check before you submit.** With this task you were given `verify_submission.py`. Run it:

```
python verify_submission.py --page memo.txt --brief brief_34.json --artefact student_artefact.json
```

(For the local check, point `--brief` at the `brief_NN.json` you were issued; on Submitty the brief is identified from your page instead.) It prints `[PASS]`, `[WARN]` and `[FAIL]` lines with the reason for each, exactly as the Submitty gradeable does. Unlimited resubmissions before the deadline; the last submission is graded. The gradeable's testcase score is the compliance gate (100, 40 or 30) — it is **not** your mark; your mark arrives from the marker.

## 7. Academic integrity

The task is designed so that copying does not work: no two students share more than two of their four items, the numbers are yours, and the falsifier in block E depends on your own construct. Submissions that quote figures absent from their artefact, or that reproduce another student's text, are referred under the module's misconduct procedure.

## 8. Support

- The rubric and the marking prompt are published in full (`rubric.md`, `marker_prompt.md`).
- Three marked sample answers are published in `samples/` — one at 95/100, one at 62/100 and one at 30/100, with the criterion-by-criterion reasoning. Read the 30 one first.
- Your brief is `brief_NN.md`. Keep the printed copy: the flags (items, word budgets, gates, weights) are identical across all 80 briefs, so the samples transfer.
- If you believe your brief's items are unfair or two items duplicate a domain, contact the module office before the deadline — briefs are fixed, but a mis-built one will be reissued.

## 9. Common ways to lose marks

| What students do | What it costs |
|---|---|
| Describe the technology instead of translating it | C2 and C4 collapse; the page becomes a summary |
| Quote a number without doing anything with it | C3 = 1 at best |
| Use a network or simulator figure as if it were a clinical, chemical or energy measurement | C3 capped at 2: an analogy is not a valid bridge, however well disclosed |
| Write "there are challenges: noise, errors, cost" | C4 = 1: a category, not a term |
| Say "this would be falsified if it doesn't work" | C5 = 1: no observable, no comparison |
| Use a teaching model as a hardware prediction | C4 = 0: the module's own model boundaries are the thing being assessed |
| Write 900 words and hope | Only the first page is read, and G1 fails |
