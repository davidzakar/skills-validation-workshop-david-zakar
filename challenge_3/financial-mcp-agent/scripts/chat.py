#!/usr/bin/env python3
"""Interactive Terminal Chat for Financial MCP Agent (Challenge 3).

Allows multi-turn interactive testing of:
1. Yahoo Finance Live Market Data (remote MCP server)
2. Custom Investing Advisory Tools (local MCP server)
3. Financial Concierge routing across both domains.
"""

import asyncio
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Load .env variables
load_dotenv(PROJECT_ROOT / ".env")

from google.adk.runners import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.genai import types
from app.agent import app as financial_app, root_agent


SAMPLE_QUERIES = [
    "What is the current stock price and market cap for Apple (AAPL)?",
    "How much will $10,000 grow in 20 years at 8% annual return compounding monthly?",
    "I am 32 years old with aggressive risk tolerance and a 25-year horizon. What is my recommended asset allocation?",
    "What is the 2026 401(k) and Roth IRA contribution limit for a 35-year-old?",
    "If I invest $500 monthly into an index fund averaging 9% annual returns for 30 years, what will my DCA portfolio balance be?",
]


async def interactive_session():
    print("=" * 72)
    print("🚀 Financial Concierge Multi-Agent (ADK v2 + MCP) Local Interactive Chat")
    print("=" * 72)
    print("\nConnected MCP Services:")
    print("  • Remote Yahoo Finance MCP Server: https://gateway.mcpservers.org/yahoo-finance/mcp")
    print("  • Custom Financial Advisory MCP Server: app/custom_mcp_server.py (stdio)")
    print("\nSample queries to try:")
    for i, q in enumerate(SAMPLE_QUERIES, 1):
        print(f"  [{i}] {q}")
    print("\nType your question, a sample number (1-5), or 'exit' / 'quit' to end.\n" + "-" * 72)

    session_service = InMemorySessionService()
    session = await session_service.create_session(
        session_id="local-chat-session",
        app_name=financial_app.name,
        user_id="local_tester",
    )
    runner = Runner(
        agent=root_agent,
        app_name=financial_app.name,
        session_service=session_service,
    )

    while True:
        try:
            user_input = input("\n👤 You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting session. Goodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit", "q"):
            print("Exiting session. Goodbye!")
            break

        # Check if user entered a number for sample query
        if user_input.isdigit() and 1 <= int(user_input) <= len(SAMPLE_QUERIES):
            user_input = SAMPLE_QUERIES[int(user_input) - 1]
            print(f"👤 Selected: {user_input}")

        print("\n🤖 Concierge is querying MCP tools...")

        try:
            msg = types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_input)],
            )
            response_chunks = []
            async for event in runner.run_async(
                session_id=session.id,
                user_id="local_tester",
                new_message=msg,
            ):
                content = getattr(event, "content", None)
                if content and getattr(content, "parts", None):
                    for part in content.parts:
                        text = getattr(part, "text", None)
                        if text:
                            response_chunks.append(text)

            full_reply = "".join(response_chunks).strip()
            print(f"\n📈 Financial Concierge:\n{full_reply}")
            print("-" * 72)
        except Exception as e:
            print(f"\n❌ Error during execution: {e}")
            print("-" * 72)


def main():
    asyncio.run(interactive_session())


if __name__ == "__main__":
    main()
