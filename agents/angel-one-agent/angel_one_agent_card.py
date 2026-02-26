import os
from a2a.types import AgentCard, AgentSkill, AgentCapabilities

my_agent_card = AgentCard(
    name="angel-one-agent",
    url=os.getenv("ANGEL_ONE_A2A_URL", "http://localhost:8010"),
    description="""Angel One (Angel Broking) trading and market data assistant. Connects to the Angel One MCP server to access portfolio, orders, trades, and live market data on NSE/BSE.

**CORE CAPABILITIES:**

**1. Portfolio**
- View holdings, all holdings (family), and open positions (intraday/overnight).

**2. Orders & Trades**
- Order book, trade book, and P&L.

**3. Margin**
- RMS limits and buying power.

**4. Market Data**
- Search scrips, LTP, OHLC/candles, top gainers/losers, put-call ratio.

**5. Trading**
- Place, modify, and cancel orders (with user confirmation).

**6. GTT**
- List and create Good Till Triggered rules.

This agent uses the Angel One MCP server; ensure the server is running (e.g. http://127.0.0.1:3040/mcp) and credentials are configured in the MCP server environment.
""",
    version="1.0.0",
    capabilities=AgentCapabilities(
        pushNotifications=True,
        stateTransitionHistory=True,
        streaming=True,
    ),
    skills=[
        AgentSkill(
            id="portfolio_holdings",
            name="Portfolio and Holdings",
            description="View holdings, all holdings (family), and open positions (intraday/overnight)",
            tags=["portfolio", "holdings", "positions", "angel-one"],
        ),
        AgentSkill(
            id="orders_trades",
            name="Orders and Trades",
            description="Order book, trade book, and P&L",
            tags=["orders", "trades", "order-book", "trade-book", "pnl"],
        ),
        AgentSkill(
            id="margin_rms",
            name="Margin and RMS",
            description="RMS limits and buying power",
            tags=["margin", "rms", "buying-power"],
        ),
        AgentSkill(
            id="market_data",
            name="Market Data",
            description="Search scrips, LTP, OHLC/candles, gainers/losers, put-call ratio",
            tags=["market", "ltp", "candles", "gainers", "losers", "pcr"],
        ),
        AgentSkill(
            id="trading_actions",
            name="Trading Actions",
            description="Place, modify, and cancel orders (with user confirmation)",
            tags=["place-order", "modify-order", "cancel-order", "trading"],
        ),
        AgentSkill(
            id="gtt",
            name="Good Till Triggered (GTT)",
            description="List and create GTT rules",
            tags=["gtt", "trigger", "rules"],
        ),
    ],
    default_input_modes=["text/plain", "application/json"],
    default_output_modes=["text/plain", "application/json"],
    supports_authenticated_extended_card=False,
)
