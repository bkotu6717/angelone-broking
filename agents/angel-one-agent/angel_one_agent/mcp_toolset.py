"""
MCP Toolset for Angel One Agent.
Connects to Angel One MCP Server (streamable HTTP).
"""

import os
import logging
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPServerParams

logger = logging.getLogger(__name__)

# Tool names exposed by the Angel One MCP server (see tools/angel_one_mcp/server.py)
ANGEL_ONE_TOOL_FILTER = [
    "get_profile",
    "get_holdings",
    "get_all_holdings",
    "get_positions",
    "get_rms_limit",
    "get_order_book",
    "get_trade_book",
    "get_ltp_data",
    "get_candle_data",
    "search_scrip",
    "get_gainers_losers",
    "get_put_call_ratio",
    "get_gtt_list",
    "get_option_greek",
    "estimate_charges",
    "place_order",
    "modify_order",
    "cancel_order",
    "create_gtt_rule",
    "convert_position",
]


def create_mcp_toolset():
    """Create MCP toolset for Angel One trading and market data."""
    try:
        url = os.getenv("ANGEL_ONE_MCP_SERVER_URL", "http://localhost:3040/mcp")
        logger.info("Creating Angel One MCP toolset: %s", url)

        toolset = MCPToolset(
            connection_params=StreamableHTTPServerParams(
                url=url,
                timeout=60.0,
                sse_read_timeout=180.0,
                terminate_on_close=True,
            ),
            tool_filter=ANGEL_ONE_TOOL_FILTER,
        )

        logger.info("Angel One MCP toolset created successfully")
        return [toolset]

    except Exception as e:
        logger.error("Failed to create Angel One MCP toolset: %s", e)
        logger.warning("Angel One Agent will not have trading/market tools.")
        return []
