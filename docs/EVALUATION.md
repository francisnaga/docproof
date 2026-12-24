# Evaluation

## Question

How often does an extractor return exactly the facts a document states?

## Data

12 invented documents in `evals/cases`, each with a hand-specified answer file. They cover a writ, judgment, appeal, charge sheet, tenancy agreement, demand notice, receipt and letters. The set was written by the project's authors with AI assistance, so it is not an independent benchmark.

## Metrics

- **Documents fully correct:** every field matches exactly.
- **Precision:** share of returned values that are correct.
- **Recall:** share of expected values that were returned.

## First round (10 documents)

### Baseline: regular expressions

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

## Second round (12 documents)

Changes: the verifier reads amounts written in words, drops titles from names and refuses half-read figures. Cases 11 and 12 were added with these changes ([run](https://github.com/francisnaga/docproof/actions/runs/51468479926)).

| Method | Documents fully correct | Precision | Recall | Failed cases |
|---|---|---|---|---|
| Pattern rules | 5 / 12 | 97% | 75% | 04, 07, 08, 09, 10, 11, 12 |
| Gemini, one call | 10 / 12 | 98% | 94% | 09, 12 |
| Gemini agent | 11 / 12 | 98% | 96% | 09 |

Cases 04 and 07 now pass for Gemini, but they are the cases the fixes were made for, so they do not show the fixes generalise. Scan errors (09) remain unsolved.

## First contact with real text

On 24 December 2026 the pattern rules were run on five short excerpts from real judgments, as shown in web search results. The excerpts are not stored here.

| Detail | Before | After fixes |
|---|---|---|
| Suit numbers | 0 of 4 | 4 of 4 |
| Dates | 3 of 6 | 6 of 6 |
| Naira amounts | 3 of 3 | 3 of 3 |
| Court and parties, in the two excerpts with headings | missed | found |

The fixes were written against these same excerpts, so the "after" column does not show they generalise. It is not a test of full judgments, and Gemini was not run on them.

Cases 13 to 15 are invented documents in the same writing styles, added to stop these misses coming back. With them the rules score 8 / 15 (98% precision, 80% recall). The Gemini figures above cover cases 1 to 12 only.

## Reproduce

```bash
python -m evals.run
```

Model results will be added only after they are run, with the model name, date and number of trials.
