"""HTTP API: uvicorn docproof.api:app. Every request needs the X-API-Key header."""
import os
import secrets

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from .core import MAX_CHARS, extract

app = FastAPI(title="docproof")


class Document(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)
    engine: str = Field(default="rules", pattern="^(rules|gemini|agent)$")


@app.post("/extract")
def extract_endpoint(doc: Document, x_api_key: str = Header(default="")):
    expected = os.getenv("DOCPROOF_API_KEY")
    if not expected:
        raise HTTPException(503, "server has no API key configured")
    if not secrets.compare_digest(x_api_key.encode(), expected.encode()):
        raise HTTPException(401, "wrong API key")
    try:
        return extract(doc.text, doc.engine)
    except ValueError as error:
        raise HTTPException(422, str(error)) from None
    except Exception:
        # Never echo document text or upstream errors back to the caller.
        raise HTTPException(502, "extraction failed") from None
