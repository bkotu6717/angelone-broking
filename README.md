# Angel One MCP Server

Angel One Limited (formerly Angel Broking Limited) is India's leading stockbroker firm established in 1996, serving over 24.7 million clients across major Indian stock exchanges including BSE and NSE. This server provides access to Indian equity markets, commodities, and derivatives trading.

A Model Context Protocol (MCP) server that provides comprehensive trading and market data functionality for Angel One through their SmartAPI.

## Features

### Portfolio Management

- View stock holdings and investment portfolio
- Get comprehensive family account holdings
- Check current trading positions
- Access Risk Management System (RMS) limits

### Trading Operations

- Place buy/sell orders (market, limit, stop-loss)
- Modify existing orders
- Cancel orders
- View order book and trade history
- Create GTT (Good Till Triggered) rules

### Market Data

- Real-time Last Traded Price (LTP)
- Historical candlestick (OHLC) data
- Search for stocks and instruments
- Top gainers/losers analysis
- Put-Call Ratio (PCR) for market sentiment

### Advanced Features

- Option Greeks calculation
- Position conversion
- Brokerage estimation
- Automated authentication with TOTP
- Comprehensive error handling
- Safety controls and dry-run mode

## Installation

This project uses [uv](https://docs.astral.sh/uv/) for fast, reliable dependency management. Install uv if needed:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Development Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/angel-one-mcp-server.git
cd angel-one-mcp-server

# Create virtual environment and install dependencies (uses uv.lock for reproducible installs)
uv sync
```

This repo is a **uv workspace**. The Angel One MCP server is the workspace member **`tools/angel_one_mcp/`**, with its own `pyproject.toml` and dependencies. From the repo root, `uv sync` installs the tool and its dependencies. To run the server or scripts:

```bash
uv run python -m angel_one_mcp.server
```

By default the server uses **streamable HTTP** (same pattern as [mcp-opportunity-es](https://github.com/your-org/aod2b/tree/main/tools/mcp-opportunity-es)) and listens on `http://0.0.0.0:3040/mcp`. Use `PORT` or `MCP_HTTP_PORT` (default 3040) and `MCP_HTTP_HOST` (default `0.0.0.0`). Use `MCP_TRANSPORT=stdio` for Cursor or Claude Desktop (they spawn the process and use stdio).

### Alternative: pip

```bash
pip install -r requirements.txt
pip install -e .
```

### PyPI Installation (Coming Soon)

```bash
pip install angel-one-mcp
# or with uv:
# uv pip install angel-one-mcp
```

## Configuration

You can configure your Angel One credentials using either of these approaches.

### Option 1: Environment Variables (Recommended)

Create a `.env` file in your project directory:

```bash
ANGEL_ONE_API_KEY=your_api_key
ANGEL_ONE_CLIENT_CODE=your_client_code
ANGEL_ONE_PASSWORD=your_password
ANGEL_ONE_TOTP_SECRET=your_totp_secret
MAX_ORDER_QUANTITY=10000
DRY_RUN_MODE=false
# Optional: PORT (default 3040), MCP_HTTP_HOST (default 0.0.0.0), MCP_TRANSPORT=stdio for Cursor
```

### Cursor settings (same pattern as mcp-opportunity-es)

Add to `.cursor/mcp.json` (workspace root):

```json
{
  "mcpServers": {
    "angel-one-trading": {
      "command": "uv",
      "args": ["run", "python", "-m", "angel_one_mcp.server"],
      "cwd": ".",
      "env": {
        "ANGEL_ONE_API_KEY": "your_api_key",
        "ANGEL_ONE_CLIENT_CODE": "your_client_code",
        "ANGEL_ONE_PASSWORD": "your_password",
        "ANGEL_ONE_TOTP_SECRET": "your_totp_secret",
        "MCP_TRANSPORT": "stdio"
      }
    }
  }
}
```

- **command**: `uv`  
- **args**: `["run", "python", "-m", "angel_one_mcp.server"]`  
- **cwd**: `.` (so `.env` in the project directory is loaded)  
- **env**: Set `MCP_TRANSPORT=stdio` for Cursor (stdio). Omit or set `streamable-http` when running the server as a standalone HTTP process.

Restart Cursor after changing MCP config.

### Claude Desktop

If you use uv, point to the venv Python:

```json
{
  "mcpServers": {
    "angel-one-trading": {
      "command": ".venv/bin/python",
      "args": ["-m", "angel_one_mcp.server"]
    }
  }
}
```

Or with system/python path:

```json
{
  "mcpServers": {
    "angel-one-trading": {
      "command": "python",
      "args": ["-m", "angel_one_mcp.server"]
    }
  }
}
```

### Option 2: Direct Configuration

Configure credentials directly in Claude Desktop (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "angel-one-trading": {
      "command": "python",
      "args": ["-m", "angel_one_mcp.server"],
      "env": {
        "ANGEL_ONE_API_KEY": "your_api_key",
        "ANGEL_ONE_CLIENT_CODE": "your_client_code", 
        "ANGEL_ONE_PASSWORD": "your_password",
        "ANGEL_ONE_TOTP_SECRET": "your_totp_secret"
      }
    }
  }
}
```

**Note:** Option 1 is recommended as it keeps sensitive credentials separate from configuration files.

## MCP Client

A [FastMCP Client](https://gofastmcp.com/clients/client) is included to interact with the Angel One MCP server programmatically (HTTP or STDIO).

### Prerequisites

- **HTTP**: Start the server with streamable-http first, e.g. `uv run python -m angel_one_mcp.server` (listens on `http://127.0.0.1:3040/mcp` by default).
- **STDIO**: No need to start the server; the client spawns it as a subprocess (use `--stdio`).

### CLI script

```bash
# List available tools (server must be running)
uv run python scripts/run_client.py list-tools

# Get profile, holdings, positions, trades, orders
uv run python scripts/run_client.py profile
uv run python scripts/run_client.py holdings
uv run python scripts/run_client.py positions
uv run python scripts/run_client.py trades
uv run python scripts/run_client.py orders

# RMS limits, put-call ratio, gainers/losers
uv run python scripts/run_client.py rms
uv run python scripts/run_client.py pcr
uv run python scripts/run_client.py gainers
uv run python scripts/run_client.py losers

# Search scrip (--exchange NSE, --query RELIANCE)
uv run python scripts/run_client.py search --query TCS

# Connect via STDIO (spawns server; uses .env)
uv run python scripts/run_client.py --stdio profile

# Custom server URL
MCP_SERVER_URL=http://localhost:3040/mcp uv run python scripts/run_client.py profile
```

### Using the client in Python

```python
import asyncio
from angel_one_mcp.client import AngelOneMCPClient

async def main():
    # HTTP: server must be running at default URL or set MCP_SERVER_URL
    async with AngelOneMCPClient() as client:
        profile = await client.get_profile()
        print(profile)
        holdings = await client.get_holdings()
        trades = await client.get_trade_book()
        # Or call any tool by name
        result = await client.call_tool("get_put_call_ratio")

    # STDIO: client spawns the server (no separate server process)
    async with AngelOneMCPClient(use_stdio=True) as client:
        profile = await client.get_profile()
        print(profile)

asyncio.run(main())
```

Convenience methods: `get_profile()`, `get_holdings()`, `get_positions()`, `get_trade_book()`, `get_order_book()`, `get_rms_limit()`, `get_put_call_ratio()`, `get_ltp_data()`, `search_scrip()`, `get_gainers_losers()`, `get_gtt_list()`. For other tools use `call_tool(name, arguments)`.

## Usage Examples

### Portfolio Management

- "Show my current holdings"
- "What's my available margin?"
- "Display my open positions"

### Trading

- "Buy 100 shares of RELIANCE at market price"
- "Place a limit order to sell 50 TCS at ₹3500"
- "Cancel order ID 12345"

### Market Data

- "What's the current price of NIFTY?"
- "Show me top gainers today"
- "Get historical data for SBIN"

## Security Features

- Automatic TOTP-based authentication
- Configurable order quantity limits
- Dry-run mode for testing
- Comprehensive error handling
- No credential storage in memory

## Requirements

- Python 3.10+
- Angel One SmartAPI account
- Valid API credentials and TOTP setup

## License

MIT License
