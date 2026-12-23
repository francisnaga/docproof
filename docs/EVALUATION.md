# Evaluation

## Question

How often does an extractor return exactly the facts a document states?

## Data

10 invented documents in `evals/cases`, each with a hand-specified answer file. They cover a writ, judgment, appeal, charge sheet, tenancy agreement, demand notice, receipt and letters. The set was written by the project's authors with AI assistance, so it is not an independent benchmark.

## Metrics

- **Documents fully correct:** every field matches exactly.
- **Precision:** share of returned values that are correct.
- **Recall:** share of expected values that were returned.

## Baseline: regular expressions

5 / 10 documents, 97% precision, 76% recall.

| Case | What failed | Cause |
|---|---|---|
| 04 tenancy | parties | named in running prose |
| 07 demand notice | party, amount | prose name; amount written in words |
| 08 charge sheet | parties | layout without role labels |
| 09 scan noise | suit number, court, date | OCR-style character errors |
| 10 planted instruction | extra amount | a false figure that is really in the text |

Case 10 marks the limit of quote checking: it catches invented values, not misleading ones.

## Reproduce

```bash
python -m evals.run
```

Model results will be added only after they are run, with the model name, date and number of trials.
