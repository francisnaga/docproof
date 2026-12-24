"""The public MCP server: pattern rules only, so it holds no API key and calls no model.

Run locally: uvicorn main:app   (MCP endpoint: /mcp)
"""
from fastmcp import FastMCP

from docproof.core import extract

mcp = FastMCP("docproof")


@mcp.tool(annotations={"title": "Extract document facts", "readOnlyHint": True, "openWorldHint": False})
def extract_facts(text: str) -> dict:
    """Extract suit number, court, parties, dates and naira amounts from a Nigerian
    legal document using pattern rules. Each fact comes with its source line;
    missing facts are 'not found'. Prototype: send invented or public text only,
    and have a person check the result."""
    return extract(text, "rules")


app = mcp.http_app(path="/mcp", stateless_http=True)
