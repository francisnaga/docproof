<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" alt="docproof" width="360">
  </picture>
</p>

<p align="center"><b>Facts from legal documents, each with the line that supports it.</b></p>

<p align="center">
  <a href="https://github.com/francisnaga/docproof/actions/workflows/ci.yml"><img src="https://github.com/francisnaga/docproof/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <img src="https://img.shields.io/badge/status-prototype-555" alt="Status: prototype">
</p>

## Overview

Language models can state facts a document never contained. docproof separates **proposing** a fact from **accepting** it: an extractor suggests values with quotes, and a deterministic verifier keeps only those whose quote is in the document and supports the value.

It extracts suit number, court, parties, dates and naira amounts. A field with no supported value is returned as `not found`.

## Architecture

```mermaid
flowchart LR
  A[Document text] --> B[Extractor<br/>rules or Gemini]
  B -->|value + quote| C[Verifier]
  C -->|supported| D[Accepted facts]
  C -->|unsupported| E[Rejected list]
  D --> F[MCP server]
  D --> G[HTTP API]
```

## The agent

With `engine="agent"`, the model chooses each step: run the rules, search the document, propose facts, or finish. It sees what the verifier accepted and rejected, and tries again within a limit of 6 steps. Only verified facts are returned, along with a trace of the steps.

## Example

Input:

```text
SUIT NO: W/1/2025
Paid N5,000 on 6 June 2025.
```

Output (shortened):

```json
{
  "suit_number": {"value": "W/1/2025", "quote": "SUIT NO: W/1/2025"},
  "court": "not found",
  "amounts": [{"value": "5000", "quote": "Paid N5,000 on 6 June 2025."}]
}
```

## Results

| Extractor | Documents fully correct | Precision | Recall |
|---|---|---|---|
| Rules baseline | 5 / 10 | 97% | 76% |
| Gemini, one call | not yet measured | | |
| Gemini agent | not yet measured | | |

Measured on a small set of invented documents, so these figures say nothing yet about real-world accuracy. See the [evaluation notes](docs/EVALUATION.md).

## Quick start

```bash
pip install -r requirements.txt
python -m pytest              # code tests
python -m evals.run           # baseline score, no API key
```

| Use | Command |
|---|---|
| Score Gemini | `GEMINI_API_KEY=... python -m evals.run --engine gemini` |
| Score the agent | `GEMINI_API_KEY=... python -m evals.run --engine agent` |
| MCP server (stdio) | `python -m docproof.mcp_server` |
| HTTP API | `DOCPROOF_API_KEY=... uvicorn docproof.api:app` |

## Limitations

- The verifier confirms a value appears in the document, not that it is the right one.
- The HTTP mode of the MCP server has no authentication.
- There are no user accounts or rate limits, and OCR input is barely tested.
- A person must check results before relying on them.
- Do not send real client documents to the Gemini free tier.

## Roadmap

- [x] Rules baseline, verifier, MCP server, API
- [ ] Gemini score
- [x] Agent loop that re-checks missing or rejected fields
- [ ] Agent score
- [ ] Larger and harder test set
- [ ] Hosted demo
