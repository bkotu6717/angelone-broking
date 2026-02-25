#!/usr/bin/env python3
"""
Run the Angel One MCP client: list tools or call common tools.

Requires the MCP server to be running (streamable-http) unless using --stdio.

Usage:
  # Server must be running at http://127.0.0.1:3040/mcp (default)
  uv run python scripts/run_client.py profile
  uv run python scripts/run_client.py holdings
  uv run python scripts/run_client.py list-tools

  # Connect via STDIO (spawns server subprocess; uses .env)
  uv run python scripts/run_client.py --stdio profile

  # Custom server URL
  MCP_SERVER_URL=http://localhost:3040/mcp uv run python scripts/run_client.py profile
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys

# Ensure package is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from angel_one_mcp.client import AngelOneMCPClient


def _json_print(obj: object) -> None:
    print(json.dumps(obj, indent=2, default=str))


async def _run_list_tools(client: AngelOneMCPClient) -> None:
    tools = await client.list_tools()
    print(f"Available tools ({len(tools)}):")
    for t in tools:
        name = getattr(t, "name", t)
        desc = getattr(t, "description", "") or ""
        print(f"  - {name}: {desc[:60]}{'...' if len(desc) > 60 else ''}")


async def _run_profile(client: AngelOneMCPClient) -> None:
    out = await client.get_profile()
    _json_print(out)


async def _run_holdings(client: AngelOneMCPClient) -> None:
    out = await client.get_holdings()
    _json_print(out)


async def _run_positions(client: AngelOneMCPClient) -> None:
    out = await client.get_positions()
    _json_print(out)


async def _run_trades(client: AngelOneMCPClient) -> None:
    out = await client.get_trade_book()
    _json_print(out)


async def _run_orders(client: AngelOneMCPClient) -> None:
    out = await client.get_order_book()
    _json_print(out)


async def _run_rms(client: AngelOneMCPClient) -> None:
    out = await client.get_rms_limit()
    _json_print(out)


async def _run_pcr(client: AngelOneMCPClient) -> None:
    out = await client.get_put_call_ratio()
    _json_print(out)


async def _run_gainers(client: AngelOneMCPClient) -> None:
    out = await client.get_gainers_losers("PercGainers")
    _json_print(out)


async def _run_losers(client: AngelOneMCPClient) -> None:
    out = await client.get_gainers_losers("PercLosers")
    _json_print(out)


async def _run_search(client: AngelOneMCPClient, exchange: str, query: str) -> None:
    out = await client.search_scrip(exchange=exchange, searchscrip=query)
    _json_print(out)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Angel One MCP client: list tools or call profile, holdings, positions, trades, etc."
    )
    parser.add_argument(
        "action",
        nargs="?",
        default="list-tools",
        choices=[
            "list-tools",
            "profile",
            "holdings",
            "positions",
            "trades",
            "orders",
            "rms",
            "pcr",
            "gainers",
            "losers",
            "search",
        ],
        help="Action to run (default: list-tools)",
    )
    parser.add_argument(
        "--stdio",
        action="store_true",
        help="Connect via STDIO (spawn server subprocess) instead of HTTP",
    )
    parser.add_argument(
        "--url",
        default=os.getenv("MCP_SERVER_URL", "http://127.0.0.1:3040/mcp"),
        help="MCP server URL (default: MCP_SERVER_URL or http://127.0.0.1:3040/mcp)",
    )
    parser.add_argument(
        "--exchange",
        default="NSE",
        help="Exchange for search (default: NSE)",
    )
    parser.add_argument(
        "--query",
        default="RELIANCE",
        help="Search query for search action (default: RELIANCE)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="Request timeout in seconds (default: 30)",
    )
    args = parser.parse_args()

    async def _main() -> None:
        url = None if args.stdio else args.url
        async with AngelOneMCPClient(
            server_url=url,
            use_stdio=args.stdio,
            timeout=args.timeout,
        ) as client:
            if args.action == "list-tools":
                await _run_list_tools(client)
            elif args.action == "profile":
                await _run_profile(client)
            elif args.action == "holdings":
                await _run_holdings(client)
            elif args.action == "positions":
                await _run_positions(client)
            elif args.action == "trades":
                await _run_trades(client)
            elif args.action == "orders":
                await _run_orders(client)
            elif args.action == "rms":
                await _run_rms(client)
            elif args.action == "pcr":
                await _run_pcr(client)
            elif args.action == "gainers":
                await _run_gainers(client)
            elif args.action == "losers":
                await _run_losers(client)
            elif args.action == "search":
                await _run_search(client, args.exchange, args.query)

    try:
        asyncio.run(_main())
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
