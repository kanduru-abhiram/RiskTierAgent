# Risk Tier Agent

## LLM Model Used:
model: gemini-3.1-flash-lite 

## Terminal Commands to run for Risk Tier Agent:
### 1st Terminal - ADK
```vscode terminal
py -m venv .venv
.venv/scripts/activate
pip install -r requirements.txt
adk api_server --a2a --with_ui . --host 127.0.0.1 --port 8000 --no-reload
```

### 2nd Terminal - Jira MCP Server
```vscode terminal
cd mcp_server
py -m venv .venv
.venv/scripts/activate
pip install -r requirements.txt
python server.py
```

### 3rd Terminal - MCP Inspector
```vscode terminal
cd mcp_server
.venv/scripts/activate
fastmcp dev inspector server.py
```

Default ADK endpoint:

```text
http://localhost:8000/dev-ui/
```