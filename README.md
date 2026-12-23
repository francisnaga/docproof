# docproof

Pulls the **suit number, court, parties, dates and naira amounts** out of a legal document. Every fact comes with the line it came from. If the document does not say it, the answer is `not found`.

```mermaid
flowchart LR
  A[Document text] --> B[Extractor: rules or Gemini]
  B --> C[Verifier: is the quote real and does it support the value?]
  C --> D[Facts + rejected list]
  D --- E[MCP server]
  D --- F[HTTP API]
```

## Results

Rules baseline on 10 invented documents:

| Cases fully correct | Precision | Recall |
|---|---|---|
| 5/10 | 97% | 76% |

Known failures: parties written in prose, amounts in words, scan noise, and a planted false amount (case 10). The verifier proves a value is in the document, **not** that it is the right one. Gemini has not been scored yet.

## Run it

```bash
pip install -r requirements.txt
python -m pytest
python -m evals.run                      # no key needed
GEMINI_API_KEY=... python -m evals.run --engine gemini --trials 3
python -m docproof.mcp_server            # MCP over stdio
DOCPROOF_API_KEY=choose-one uvicorn docproof.api:app
```

To score Gemini from a phone: add a repository secret named `GEMINI_API_KEY`, then run **Actions → Gemini eval**.

To add a test case, edit `evals/make_cases.py` and run `python evals/make_cases.py`.

## Before real use

This is a prototype. It still needs user accounts, rate limits, private logging, authentication on the HTTP MCP server, OCR testing on real layouts, and a person checking the results. Do not send real client documents to the Gemini free tier.
