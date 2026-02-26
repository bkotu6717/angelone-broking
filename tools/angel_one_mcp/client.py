"""
FastMCP Client for the Angel One MCP Server.

Connects to the Angel One MCP server via HTTP (streamable-http) or STDIO.
See: https://gofastmcp.com/clients/client
"""

from __future__ import annotations

import asyncio
import json
import os
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from fastmcp import Client

load_dotenv()

# Default server URL when running with streamable-http (same port as server default)
DEFAULT_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://127.0.0.1:3040/mcp")


class AngelOneMCPClient:
    """
    Client for the Angel One MCP server.

    Supports:
    - HTTP: connect to a running server (streamable-http), e.g. http://127.0.0.1:3040/mcp
    - STDIO: pass server script path and env for subprocess transport

    Example (HTTP, server already running):
        async with AngelOneMCPClient() as client:
            profile = await client.get_profile()
            print(profile)

    Example (STDIO, client spawns server):
        async with AngelOneMCPClient(use_stdio=True) as client:
            profile = await client.get_profile()
    """

    def __init__(
        self,
        server_url: Optional[str] = None,
        use_stdio: bool = False,
        server_script: Optional[str] = None,
        timeout: float = 30.0,
    ):
        """
        Args:
            server_url: MCP endpoint URL (e.g. http://127.0.0.1:3040/mcp). Used when use_stdio=False.
            use_stdio: If True, connect via STDIO by running the server script. Subprocess inherits
                       current process env (set ANGEL_ONE_* and MCP_TRANSPORT=stdio in .env or shell).
            server_script: Path to server script (e.g. "tools/angel_one_mcp/server.py"). Used when use_stdio=True.
                           Default: path to server.py in this package.
            timeout: Request timeout in seconds.
        """
        self._server_url = server_url or DEFAULT_SERVER_URL
        self._use_stdio = use_stdio
        if server_script is None and use_stdio:
            # Default: server.py next to this client module
            pkg_dir = os.path.dirname(os.path.abspath(__file__))
            server_script = os.path.join(pkg_dir, "server.py")
        self._server_script = server_script or "tools/angel_one_mcp/server.py"
        self._timeout = timeout
        self._client: Optional[Client] = None

    def _build_client(self) -> Client:
        if self._use_stdio:
            # STDIO: run server as subprocess. Force stdio transport so server talks over stdin/stdout.
            os.environ["MCP_TRANSPORT"] = "stdio"
            return Client(os.path.abspath(self._server_script), timeout=self._timeout)
        return Client(self._server_url, timeout=self._timeout)

    async def __aenter__(self) -> "AngelOneMCPClient":
        self._client = self._build_client()
        await self._client.__aenter__()
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if self._client is not None:
            await self._client.__aexit__(exc_type, exc_val, exc_tb)
            self._client = None

    def _require_client(self) -> Client:
        if self._client is None:
            raise RuntimeError("Client not connected. Use async with AngelOneMCPClient() as client:")
        return self._client

    async def list_tools(self) -> List[Any]:
        """List all tools exposed by the Angel One MCP server."""
        client = self._require_client()
        return await client.list_tools()

    async def call_tool(self, name: str, arguments: Optional[Dict[str, Any]] = None) -> Any:
        """Call a tool by name with optional arguments. Returns tool result content."""
        client = self._require_client()
        result = await client.call_tool(name, arguments or {})
        return result

    # -------------------------------------------------------------------------
    # Convenience methods for common Angel One tools (no args)
    # -------------------------------------------------------------------------

    async def get_profile(self) -> Dict[str, Any]:
        """Get user profile (account details, segment access, trading permissions)."""
        r = await self.call_tool("get_profile")
        return _tool_result_to_dict(r)

    async def get_holdings(self) -> Dict[str, Any]:
        """Get stock holdings and portfolio with current market values."""
        r = await self.call_tool("get_holdings")
        return _tool_result_to_dict(r)

    async def get_all_holdings(self) -> Dict[str, Any]:
        """Get comprehensive holdings including family accounts."""
        r = await self.call_tool("get_all_holdings")
        return _tool_result_to_dict(r)

    async def get_positions(self) -> Dict[str, Any]:
        """Get current open positions (intraday and overnight)."""
        r = await self.call_tool("get_positions")
        return _tool_result_to_dict(r)

    async def get_rms_limit(self) -> Dict[str, Any]:
        """Get RMS limits (margin, buying power)."""
        r = await self.call_tool("get_rms_limit")
        return _tool_result_to_dict(r)

    async def get_order_book(self) -> Dict[str, Any]:
        """Get order book (all placed orders and status)."""
        r = await self.call_tool("get_order_book")
        return _tool_result_to_dict(r)

    async def get_trade_book(self) -> Dict[str, Any]:
        """Get trade book (executed trades, P&L)."""
        r = await self.call_tool("get_trade_book")
        return _tool_result_to_dict(r)

    async def get_put_call_ratio(self) -> Dict[str, Any]:
        """Get Put-Call Ratio (market sentiment)."""
        r = await self.call_tool("get_put_call_ratio")
        return _tool_result_to_dict(r)

    # -------------------------------------------------------------------------
    # Tools with arguments
    # -------------------------------------------------------------------------

    async def get_ltp_data(
        self,
        exchange: str,
        tradingsymbol: str,
        symboltoken: str,
    ) -> Dict[str, Any]:
        """Get last traded price for a symbol."""
        r = await self.call_tool(
            "get_ltp_data",
            {"exchange": exchange, "tradingsymbol": tradingsymbol, "symboltoken": symboltoken},
        )
        return _tool_result_to_dict(r)

    async def search_scrip(self, exchange: str, searchscrip: str) -> Dict[str, Any]:
        """Search for stocks/instruments to get tradingsymbol and symboltoken."""
        r = await self.call_tool("search_scrip", {"exchange": exchange, "searchscrip": searchscrip})
        return _tool_result_to_dict(r)

    async def get_gainers_losers(
        self,
        datatype: str,
        expirytype: str = "NEAR",
    ) -> Dict[str, Any]:
        """Get top gainers/losers (e.g. datatype='PercGainers', 'PercLosers')."""
        r = await self.call_tool(
            "get_gainers_losers",
            {"datatype": datatype, "expirytype": expirytype},
        )
        return _tool_result_to_dict(r)

    async def get_gtt_list(
        self,
        status: List[str],
        page: int = 1,
        count: int = 10,
    ) -> Dict[str, Any]:
        """Get GTT rules list."""
        r = await self.call_tool(
            "get_gtt_list",
            {"status": status, "page": page, "count": count},
        )
        return _tool_result_to_dict(r)


def _tool_result_to_dict(result: Any) -> Dict[str, Any]:
    """Extract dict from FastMCP CallToolResult (content, structured_content, or data)."""
    if hasattr(result, "structured_content") and result.structured_content is not None:
        return result.structured_content
    if hasattr(result, "data") and result.data is not None:
        return result.data if isinstance(result.data, dict) else {"data": result.data}
    if hasattr(result, "content") and result.content:
        for part in result.content:
            if getattr(part, "type", None) == "text" and hasattr(part, "text"):
                try:
                    return json.loads(part.text)
                except json.JSONDecodeError:
                    return {"text": part.text}
    return {}
