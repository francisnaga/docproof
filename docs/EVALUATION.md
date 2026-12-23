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

## Gemini

`gemini-3.1-flash-lite`, one trial each, 24 December 2026 ([run](https://github.com/francisnaga/docproof/actions/runs/51465499766)).

| Method | Documents fully correct | Precision | Recall | Failed cases |
|---|---|---|---|---|
| One call | 7 / 10 | 97% | 90% | 01, 07, 09 |
| Agent | 7 / 10 | 92% | 88% | 04, 07, 09 |

- **04:** the agent kept the titles "Mr." and "Mrs." on names.
- **07:** an amount written in words. The verifier only accepts digits, so it cannot pass this case.
- **09:** scan errors in the court name and date.
- **01:** one call lost the amount. The cause has not been confirmed.

One trial on ten documents cannot separate two methods this close.

## Reproduce

```bash
python -m evals.run
```

Model results will be added only after they are run, with the model name, date and number of trials.
