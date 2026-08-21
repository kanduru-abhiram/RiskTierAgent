# Generic Jira MCP - Phase 0 Pagination Update

This is the same lightweight Phase 0 MCP server, with only generic Jira pagination/count support added.

## No reinstall required
Use your existing virtual environment and dependencies.

## Run exactly as before
From the `mcp_server` folder:

```vscode terminal
cd mcp_server
py -m venv .venv
.venv/scripts/activate
pip install -r requirements.txt
python server.py
```

Default MCP endpoint:

```text
http://localhost:9000/mcp
```