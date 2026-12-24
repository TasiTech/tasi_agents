"""Standalone MCP examples for text echo and integer addition."""
import argparse
from typing import Annotated

from pydantic import Field


def demo_server(transport, *, port=8765):
    from mcp.server.fastmcp import FastMCP

    if transport not in {"stdio", "streamable-http"}:
        raise ValueError("Unsupported demo transport")
    server = FastMCP(f"TASI {transport} demo", host="127.0.0.1", port=port,
                     stateless_http=True, json_response=True)
    if transport == "stdio":
        @server.tool()
        def echo(text: Annotated[str, Field(min_length=1, max_length=500)]) -> dict[str, str]:
            """Echo a short text through the stdio MCP transport."""
            return {"text": text}
    else:
        @server.tool()
        def add(a: Annotated[int, Field(ge=-1_000_000_000, le=1_000_000_000)],
                b: Annotated[int, Field(ge=-1_000_000_000, le=1_000_000_000)]) -> dict[str, int]:
            """Add two integers through the Streamable HTTP MCP transport."""
            return {"sum": a + b}
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transport", choices=("stdio", "streamable-http"))
    parser.add_argument("--port", type=int, default=8765)
    options = parser.parse_args()
    demo_server(options.transport, port=options.port).run(transport=options.transport)
