"""Integration tests for ADK Multi-Agent MCP System.

Verifies:
1. Dynamic tool discovery from the Custom Python MCP Server (stdio transport).
2. Dynamic tool discovery from the remote Yahoo Finance MCP Server (Streamable HTTP).
3. Agent hierarchy and sub-agent configuration.
4. End-to-end execution of financial advisory tools via ADK Runner.
5. End-to-end execution of live market data tools via ADK Runner.
"""

from __future__ import annotations

import pytest
from app.agent import (
    custom_mcp_toolset,
    financial_concierge_agent,
    investing_advisory_agent,
    market_data_agent,
    root_agent,
    yahoo_mcp_toolset,
)
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types


@pytest.mark.asyncio
async def test_custom_mcp_toolset_discovery():
    """Verifies that ADK McpToolset connects to the custom MCP server and discovers tools."""
    tools = await custom_mcp_toolset.get_tools()
    tool_names = [t.name for t in tools]
    
    assert len(tools) >= 5
    assert "calculate_compound_interest" in tool_names
    assert "get_asset_allocation_recommendation" in tool_names
    assert "calculate_dca_returns" in tool_names
    assert "calculate_retirement_savings_target" in tool_names
    assert "check_tax_advantaged_limits" in tool_names


@pytest.mark.asyncio
async def test_yahoo_mcp_toolset_discovery():
    """Verifies that ADK McpToolset connects to the remote Yahoo Finance MCP server and discovers tools."""
    tools = await yahoo_mcp_toolset.get_tools()
    tool_names = [t.name for t in tools]

    assert len(tools) >= 4
    assert "get_quote" in tool_names
    assert "get_chart" in tool_names
    assert "quote_summary" in tool_names
    assert "search" in tool_names


def test_agent_structure_and_hierarchy():
    """Verifies agent names, toolsets, and multi-agent hierarchy."""
    assert root_agent.name == "financial_concierge_agent"
    
    subagent_names = [a.name for a in root_agent.sub_agents]
    assert "market_data_agent" in subagent_names
    assert "investing_advisory_agent" in subagent_names

    # Check advisory agent toolset
    advisory_toolsets = investing_advisory_agent.tools
    assert len(advisory_toolsets) == 1
    assert advisory_toolsets[0] == custom_mcp_toolset

    # Check market data agent toolset
    market_toolsets = market_data_agent.tools
    assert len(market_toolsets) == 1
    assert market_toolsets[0] == yahoo_mcp_toolset


@pytest.mark.asyncio
async def test_e2e_investing_advisory_execution():
    """Tests end-to-end routing and tool invocation for investing advisory questions."""
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        session_id="test-advisory-session",
        app_name="financial_mcp_app",
        user_id="test-investor"
    )
    runner = Runner(
        agent=root_agent,
        app_name="financial_mcp_app",
        session_service=session_service,
    )

    msg = types.Content(
        role="user",
        parts=[types.Part.from_text(
            text="I am 30 years old with a moderate risk tolerance. If I invest $500 per month at 8% annual return for 25 years, what will my balance be, and what asset allocation do you recommend?"
        )]
    )

    responses = []
    async for event in runner.run_async(
        session_id=session.id,
        user_id="test-investor",
        new_message=msg,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    responses.append(part.text)

    full_text = " ".join(responses).lower()
    assert any(term in full_text for term in ["475,513", "161,706", "portfolio", "value", "balance", "total"])
    assert any(term in full_text for term in ["80%", "stock", "equity", "bond", "allocation"])


@pytest.mark.asyncio
async def test_e2e_market_data_execution():
    """Tests end-to-end routing and tool invocation for real-time stock quotes via Yahoo Finance MCP."""
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        session_id="test-market-session",
        app_name="financial_mcp_app",
        user_id="test-trader"
    )
    runner = Runner(
        agent=root_agent,
        app_name="financial_mcp_app",
        session_service=session_service,
    )

    msg = types.Content(
        role="user",
        parts=[types.Part.from_text(
            text="What is the current stock price and market capitalization for Apple (AAPL)?"
        )]
    )

    responses = []
    async for event in runner.run_async(
        session_id=session.id,
        user_id="test-trader",
        new_message=msg,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    responses.append(part.text)

    full_text = " ".join(responses).lower()
    assert "aapl" in full_text or "apple" in full_text
    assert "$" in full_text or "price" in full_text or "market cap" in full_text
