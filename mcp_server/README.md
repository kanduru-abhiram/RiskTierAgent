# Generic Jira MCP Server

This is a Jira MCP server, having generic Jira pagination/count support.
Use your existing virtual environment and dependencies.

## Running Terminal Commands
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

Default MCP Inspector:

```text
http://127.0.0.1:6274
```