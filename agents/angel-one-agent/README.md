# Angel One Agent

Angel One (Angel Broking) trading and market data agent. Connects to the Angel One MCP server in this repo for portfolio, orders, trades, and live market data (NSE/BSE). Structure matches the email-agent in this repo.

## Prerequisites

1. **Angel One MCP server** must be running with streamable HTTP, e.g. from repo root:
   ```bash
   cd /path/to/angel-one-mcp-server
   uv run python -m angel_one_mcp.server
   ```
   Default endpoint: `http://127.0.0.1:3040/mcp`.

2. **Gemini/Google API**: set either **`GOOGLE_API_KEY`** or **`GEMINI_API_KEY`** in `agents/angel-one-agent/.env` (get a key at [Google AI Studio](https://aistudio.google.com/app/apikey)), or use Vertex AI with `GOOGLE_GENAI_USE_VERTEXAI=true` and `GOOGLE_APPLICATION_CREDENTIALS`.

## Running

From the `angel-one-agent` directory:

```bash
cd agents/angel-one-agent
cp .env.example .env
# Edit .env if needed: ANGEL_ONE_MCP_SERVER_URL, Gemini API key
uv sync
uv run main.py
```

Server runs on port 8010 by default. Set `ANGEL_ONE_A2A_PORT` to change.

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `ANGEL_ONE_MCP_SERVER_URL` | `http://localhost:3040/mcp` | Angel One MCP server URL. |
| `ANGEL_ONE_GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model name. |
| `ANGEL_ONE_A2A_URL` | `http://localhost:8010` | Agent card URL. |
| `ANGEL_ONE_A2A_PORT` | `8010` | A2A server port. |
| `ANGEL_ONE_A2A_HOST` | `0.0.0.0` | A2A server bind host. |
