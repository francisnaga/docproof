"""The public MCP server: pattern rules only, so it holds no API key and calls no model.

Run locally: uvicorn main:app   (MCP endpoint: /mcp)
"""
from fastmcp import FastMCP
from mcp.types import Icon
from starlette.requests import Request
from starlette.responses import PlainTextResponse, RedirectResponse

from docproof.core import extract

import utils.transport
import utils.session
SITE = "https://docproof.francisnaga.site"

mcp = FastMCP(
    "docproof",
    website_url=SITE,
    icons=[Icon(src=f"{SITE}/icon.png", mimeType="image/png", sizes=["512x512"])],
)


@mcp.tool(annotations={"title": "Extract document facts", "readOnlyHint": True, "openWorldHint": False})
def extract_facts(text: str) -> dict:
    """Extract suit number, court, parties, dates and naira amounts from a Nigerian
    legal document using pattern rules. Each fact comes with its source line;
    missing facts are 'not found'. Prototype: send invented or public text only,
    and have a person check the result."""
    return extract(text, "rules")


@mcp.custom_route("/", methods=["GET"])
async def home(request: Request):
    return PlainTextResponse(
        "docproof MCP server (basic: pattern rules only).\n"
        "Add this address plus /mcp to your MCP client.\n"
        "Use invented or public text only.\n"
        "About: https://docproof.francisnaga.site\n"
    )


@mcp.custom_route("/favicon.ico", methods=["GET"])
async def favicon(request: Request):
    return RedirectResponse(f"{SITE}/favicon.ico")


app = mcp.http_app(path="/mcp", stateless_http=True)
