<p align="center">
  <img src="site/icon.png" alt="" width="96">
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" alt="docproof" width="340">
  </picture>
</p>

<p align="center">Reads a legal document. Shows its working.<br><a href="https://docproof.francisnaga.site">docproof.francisnaga.site</a></p>

<p align="center"><a href="https://github.com/francisnaga/docproof/actions/workflows/ci.yml"><img src="https://github.com/francisnaga/docproof/actions/workflows/ci.yml/badge.svg" alt="CI status"></a></p>

docproof pulls the suit number, court, parties, dates and naira amounts out of a document. Each one comes with the line it was taken from. If there is no such line, you get `not found`.

I built it because a wrong date that sounds sure of itself is worse than a blank.

```text
SUIT NO: W/1/2025
Paid N5,000 on 6 June 2025.
```

```json
{
  "suit_number": {"value": "W/1/2025", "quote": "SUIT NO: W/1/2025"},
  "court": "not found",
  "amounts": [{"value": "5000", "quote": "Paid N5,000 on 6 June 2025."}]
}
```

## How it works

The model is allowed to suggest. It is not allowed to decide.

```mermaid
flowchart LR
  A[Document] --> B[Agent]
  B -->|fact and quote| C{Quote there?<br/>Does it back the fact?}
  C -->|yes| D[Kept]
  C -->|no| B
```

The agent picks its own next step: run the pattern rules, search the text, suggest facts or stop. It gets six steps. The check itself is plain code, with no model involved.

## Where it stands

| Method | Fully correct | Precision | Recall |
|---|---|---|---|
| Pattern rules | 5 of 12 | 97% | 75% |
| Gemini, one call | 10 of 12 | 98% | 94% |
| Gemini agent | 11 of 12 | 98% | 96% |

Gemini figures: `gemini-3.1-flash-lite`, one trial each, 24 December 2026. The agent is one document ahead and several times slower. That gap is too small to call a win.

The table covers the first 12 documents. A first try on real judgment excerpts missed every suit number, so the rules were fixed and three cases added; the rules now pass 8 of 15. Gemini has not been rerun.

The fixes behind these scores were made after seeing the failures, on a small set of invented documents. Read the numbers that way. [What failed and why](docs/EVALUATION.md).

Project page source: [`site/`](site). Rebuild it with `python site/build.py`.

## Run it

```bash
pip install -r requirements.txt
python -m pytest
python -m evals.run                    # pattern rules, no key
python -m evals.run --engine agent     # needs GEMINI_API_KEY
python -m docproof.mcp_server          # use it from an MCP client
DOCPROOF_API_KEY=... uvicorn docproof.api:app
```

The GitHub eval runs on `gemini-3.1-flash-lite`.

Public MCP address: `https://docproof-mcp.francisnaga.site/mcp`. It runs `main.py`. It offers the pattern rules only, so it holds no API key. It has no login or rate limit of its own.

## What it can't do yet

- A quote proves a line exists, not that it is the right line. One test document plants a false amount, and the rules fall for it.
- Scanned text with errors in it is barely tested.
- The MCP server's HTTP mode has no login.
- A person should check the output. This is a prototype.
- Free Gemini is for test documents only, never a client's.

## Next

1. Repeat trials, to see whether the agent's lead holds.
2. Harder documents, including real scan errors.
3. A demo you can try in the browser.

---

<p align="center"><sub>Built by <a href="https://francisnaga.site">Naga</a>, with AI assistance.</sub></p>
