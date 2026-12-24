import asyncio

import pytest
from fastapi.testclient import TestClient
from fastmcp import Client

from docproof.api import app
from docproof.core import extract, verify
from docproof.mcp_server import mcp

DOC = "SUIT NO: W/1/2025\nPaid N5,000 on 6 June 2025."


def test_facts_carry_quotes():
    result = extract(DOC)
    assert result["suit_number"]["value"] == "W/1/2025"
    assert result["amounts"][0] == {"value": "5000", "quote": "Paid N5,000 on 6 June 2025."}
    assert result["court"] == "not found"


@pytest.mark.parametrize("field,value,quote", [
    ("amounts", "9000", "Paid N9,000 on 6 June 2025."),          # quote not in document
    ("amounts", "500", "Paid N5,000 on 6 June 2025."),           # value not in quote
    ("dates", "2025-06-07", "Paid N5,000 on 6 June 2025."),      # wrong date
])
def test_unsupported_facts_are_rejected(field, value, quote):
    result = verify(DOC, {field: [{"value": value, "quote": quote}]})
    assert result[field] == "not found"
    assert result["rejected"] == [{"field": field, "value": value}]


def test_amount_in_words():
    assert extract("Pay one million, two hundred and five thousand naira.")["amounts"][0]["value"] == "1205000"


def test_half_read_amount_is_refused():
    assert extract("A sum of N2.5 million is due.")["amounts"] == "not found"


def test_titles_are_removed_from_names():
    quote = "between Mrs. Grace Etim and Mr. David Okoro"
    result = verify(quote, {"parties": [{"value": "Mrs. Grace Etim", "quote": quote}]})
    assert result["parties"][0]["value"] == "Grace Etim"


def test_impossible_date_is_ignored():
    assert extract("Signed 31/02/2025.")["dates"] == "not found"


def test_empty_document():
    with pytest.raises(ValueError):
        extract("   ")


def test_api_needs_key(monkeypatch):
    client = TestClient(app)
    monkeypatch.delenv("DOCPROOF_API_KEY", raising=False)
    assert client.post("/extract", json={"text": DOC}).status_code == 503
    monkeypatch.setenv("DOCPROOF_API_KEY", "test-key")
    assert client.post("/extract", json={"text": DOC}).status_code == 401
    ok = client.post("/extract", json={"text": DOC}, headers={"X-API-Key": "test-key"})
    assert ok.json()["suit_number"]["value"] == "W/1/2025"


def test_mcp_tool():
    async def call():
        async with Client(mcp) as client:
            return (await client.call_tool("extract_facts", {"text": DOC})).data

    assert asyncio.run(call())["suit_number"]["value"] == "W/1/2025"


def test_court_in_running_prose_is_not_a_heading():
    assert extract("In the High Court the claimant gave evidence.")["court"] == "not found"


def test_reference_alone_is_not_a_suit_number():
    assert extract("ADM/22/07")["suit_number"] == "not found"
