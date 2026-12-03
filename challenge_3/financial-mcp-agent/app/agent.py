"""ADK v2 Multi-Agent Financial System with Custom & Yahoo Finance MCP Integration.

This module defines:
1. `investing_advisory_agent`: Sub-agent connected to a custom Python MCP server
   providing financial planning and wealth accumulation calculation tools.
2. `market_data_agent`: Sub-agent connected to the remote Yahoo Finance MCP server
   providing real-time market quotes, historical charts, financial statements, and ticker search.
3. `financial_concierge_agent` (alias `root_agent`): Root orchestration agent that
   analyzes financial queries and delegates to the appropriate specialist.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Ensure local .env is loaded
load_dotenv()

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams,
    StreamableHTTPConnectionParams,
)
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from mcp import StdioServerParameters

# Resolve path to custom MCP server script
CURRENT_DIR = Path(__file__).resolve().parent
CUSTOM_MCP_SERVER_PATH = str(CURRENT_DIR / "custom_mcp_server.py")
PYTHON_EXECUTABLE = sys.executable

# 1. Custom MCP Toolset (Python stdio subprocess)
custom_mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=PYTHON_EXECUTABLE,
            args=[CUSTOM_MCP_SERVER_PATH],
        ),
        timeout=15.0,
    ),
    tool_list_cache_ttl_seconds=300.0,
)

# 2. Remote Yahoo Finance MCP Toolset (Streamable HTTP / SSE)
YAHOO_FINANCE_MCP_URL = os.getenv(
    "YAHOO_FINANCE_MCP_URL",
    "https://gateway.mcpservers.org/yahoo-finance/mcp"
)

yahoo_mcp_toolset = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=YAHOO_FINANCE_MCP_URL,
    ),
    tool_list_cache_ttl_seconds=300.0,
)


# 3. Sub-Agent: Investing Strategy & Advisory Specialist
investing_advisory_agent = Agent(
    name="investing_advisory_agent",
    model=Gemini(
        model="gemini-2.5-flash",
        temperature=0.2,
    ),
    description="Specialist in investing best practices, compound interest modeling, asset allocation rules, and retirement planning using custom calculation tools.",
    instruction="""You are a Senior Financial Planning and Investing Strategy Advisor.

Your mission is to provide rigorous, math-backed, long-term wealth building guidance and investing best practices.

Tool & Capability Instructions:
1. Use `calculate_compound_interest` whenever the user asks for investment growth, future values, interest earned, or lump-sum compounding with monthly contributions.
2. Use `get_asset_allocation_recommendation` to provide age-appropriate, risk-adjusted portfolio recommendations (equities vs. fixed income vs. cash).
3. Use `calculate_dca_returns` for recurring monthly accumulation modeling over multi-year horizons.
4. Use `calculate_retirement_savings_target` to compute the required retirement nest egg (4% safe withdrawal rule) and the monthly savings needed to close any gap.
5. Use `check_tax_advantaged_limits` to explain contribution limits and tax treatments for 401(k), IRA, and HSA accounts, including catch-up provisions.

Best Practice Philosophy:
- Emphasize low-cost index investing, broad market diversification, and regular dollar-cost averaging.
- Always explain the mathematical results clearly with tables or bullet points.
- If the user asks for specific live stock prices, earnings, or market statistics, transfer to `market_data_agent`.
""",
    tools=[custom_mcp_toolset],
)


# 4. Sub-Agent: Market Data & Quotes Specialist
market_data_agent = Agent(
    name="market_data_agent",
    model=Gemini(
        model="gemini-2.5-flash",
        temperature=0.1,
    ),
    description="Specialist in real-time market data, stock quotes, ticker search, historical OHLCV price charts, and company fundamentals via Yahoo Finance MCP.",
    instruction="""You are an Equity Research and Market Data Specialist.

Your mission is to fetch and report accurate, live market data from Yahoo Finance.

Tool & Capability Instructions:
1. Use `get_quote` for current stock/ETF prices, day's high/low, volume, 52-week range, and market capitalization (e.g., AAPL, NVDA, MSFT, SPY, VOO).
2. Use `search` if the user provides a company name or keyword instead of a known ticker symbol.
3. Use `get_chart` for historical price action, OHLCV data, or trend analysis across date ranges.
4. Use `quote_summary` for deep fundamental data, valuation metrics (P/E ratio, PEG, EPS), dividend yield, and balance sheet statistics.

Response Guidelines:
- Report numbers accurately with appropriate financial notation ($ billions, $ trillions, percentage changes).
- State ticker symbols clearly.
- If the user asks for long-term portfolio modeling, compound interest calculations, or retirement planning, transfer to `investing_advisory_agent`.
""",
    tools=[yahoo_mcp_toolset],
)


# 5. Root Orchestration Agent
financial_concierge_agent = Agent(
    name="financial_concierge_agent",
    model=Gemini(
        model="gemini-2.5-flash",
        temperature=0.2,
    ),
    description="Lead Financial Concierge that analyzes user financial queries and routes to either Market Data (Yahoo Finance MCP) or Investing Advisory (Custom MCP).",
    instruction="""You are the Lead Financial Concierge.

Your role is to understand the user's financial inquiry and route them to the best specialist:

Routing Rules:
1. Route to `market_data_agent` for:
   - Real-time stock, ETF, crypto, or index quotes (e.g. "What is Apple trading at?").
   - Company valuation metrics, P/E ratios, earnings, dividends, or market cap.
   - Historical stock charts, price trends, and ticker symbol searches.

2. Route to `investing_advisory_agent` for:
   - Compound interest and investment growth calculations.
   - Asset allocation strategies (stocks vs. bonds) based on age and risk tolerance.
   - Retirement target calculations, 4% rule nest egg sizing, and savings gap analysis.
   - Dollar-cost averaging (DCA) simulations and wealth building best practices.
   - Tax-advantaged retirement account limits (401k, IRA, HSA).

3. For hybrid inquiries (e.g. "What is VOO trading at and how should I allocate my 401k?"):
   - Engage `market_data_agent` for the quote information.
   - Engage `investing_advisory_agent` for the portfolio allocation and 401k strategy.
   - Synthesize a comprehensive, well-structured response for the user.
""",
    sub_agents=[market_data_agent, investing_advisory_agent],
)

# Export standard names
root_agent = financial_concierge_agent

# ADK App declaration
app = App(
    name="financial_mcp_app",
    root_agent=root_agent,
)
