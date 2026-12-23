"""MCP server. Local: python -m docproof.mcp_server
Over HTTP: python -m docproof.mcp_server --http  (add authentication before exposing it)."""
import sys

from fastmcp import FastMCP

from .core import extract

mcp = FastMCP("docproof")


@mcp.tool
def extract_facts(text: str, engine: str = "rules") -> dict:
    """Extract suit number, court, parties, dates and naira amounts from a legal
    document. Each fact comes with its source quote; missing facts are 'not found'.
    engine is 'rules' (offline), 'gemini' (one call) or 'agent' (multi-step)."""
    return extract(text, engine)


if __name__ == "__main__":
    if "--http" in sys.argv:
        mcp.run(transport="http", host="127.0.0.1", port=8000)
    else:
        mcp.run()
