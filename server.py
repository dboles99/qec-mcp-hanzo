"""Stdio MCP server exposing the QEC stabilizer-code helpers in qec/codes.py."""

from mcp.server.fastmcp import FastMCP

import qec.codes as qec_codes

app = FastMCP("qec")


@app.tool()
def stabilizers(code: str) -> list[str]:
    """Return the stabilizer generators of `code` as Pauli strings."""
    return qec_codes.stabilizers(code)


@app.tool()
def syndrome(code: str, error: str) -> list[int]:
    """Bit i is 1 iff `error` anticommutes with generator i of `code`."""
    return qec_codes.syndrome(code, error)


@app.tool()
def decode(code: str, syndrome: list[int]) -> dict:
    """Minimum-weight correction for a syndrome of `code`."""
    return qec_codes.decode(code, syndrome)


@app.tool()
def decode_check(code: str, error: str) -> dict:
    """Report the syndrome, correction, and whether the residual is a logical error."""
    return qec_codes.decode_check(code, error)


if __name__ == "__main__":
    app.run()
