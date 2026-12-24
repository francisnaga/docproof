import asyncio

from fastmcp import Client

from main import mcp


def test_public_server_offers_no_model_engine():
    async def inspect():
        async with Client(mcp) as client:
            return await client.list_tools()

    (tool,) = asyncio.run(inspect())
    assert list(tool.inputSchema["properties"]) == ["text"]
    assert tool.annotations.readOnlyHint


def test_home_page_answers():
    from starlette.testclient import TestClient

    from main import app

    with TestClient(app) as client:
        response = client.get("/")
    assert response.status_code == 200 and "/mcp" in response.text
