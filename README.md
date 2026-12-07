# qec-mcp

An MCP server exposing quantum-error-correction stabilizer codes
(`repetition-3` and `rotated-surface-3`, defined in `qec/codes.py`) over stdio.
Its tools return a code's stabilizers, compute an error's syndrome, and
decode a syndrome to a minimum-weight correction.

## Install

```sh
pip install -e .
```

Requires Python 3.11 or later.

## Run

```sh
python server.py
```

The server speaks MCP over stdio, so run it from your MCP client rather than
interactively.

## Register in an MCP client

```json
{
  "mcpServers": {
    "qec": {
      "command": "python",
      "args": ["C:\\path\\to\\qec-mcp-vscode-v4-enso-auto\\server.py"]
    }
  }
}
```

Replace the path with this project's location on your machine.
