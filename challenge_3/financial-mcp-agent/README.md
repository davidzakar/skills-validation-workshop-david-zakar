# Challenge 3: Multi-Agent MCP Integration (Custom & Yahoo Finance)

A production-grade multi-agent financial advisory and market intelligence system built with the **Google Agent Development Kit (ADK) v2** and the **Model Context Protocol (MCP)**.

The system seamlessly combines:
1. **A Custom Python MCP Server** running locally over `stdio` transport, providing financial modeling, compound interest, asset allocation, and retirement planning tools.
2. **A Remote MCP Server (Yahoo Finance MCP Gateway)** running over `Streamable HTTP / SSE`, providing real-time stock quotes, company valuation statistics, historical charts, and ticker search.
3. **A Root Routing Agent (`financial_concierge_agent`)** that classifies user intents and delegates to specialized sub-agents with bidirectional transfer capabilities.

---

## Architecture Overview

```mermaid
graph TD
    User["User Query / Prompt"] --> RootAgent["Root Agent: Financial Concierge<br/>(financial_concierge_agent)"]
    
    RootAgent -->|"Market Data / Quotes / Valuation"| MarketDataAgent["Sub-Agent: Market Data Specialist<br/>(market_data_agent)"]
    RootAgent -->|"Investing Strategy / Math / Retirement"| AdvisoryAgent["Sub-Agent: Investing Advisory Specialist<br/>(investing_advisory_agent)"]
    
    MarketDataAgent -->|"ADK McpToolset (Streamable HTTP)"| YahooMCP["Remote Yahoo Finance MCP Server<br/>(https://gateway.mcpservers.org/yahoo-finance/mcp)"]
    YahooMCP --> YF1["get_quote: Real-time stock prices & market cap"]
    YahooMCP --> YF2["quote_summary: Fundamental & valuation statistics"]
    YahooMCP --> YF3["get_chart: Historical OHLCV candle charts"]
    YahooMCP --> YF4["search: Instrument & ticker lookup"]
    
    AdvisoryAgent -->|"ADK McpToolset (Stdio Subprocess)"| CustomMCP["Custom Python MCP Server<br/>(app/custom_mcp_server.py)"]
    CustomMCP --> CF1["calculate_compound_interest: Monthly compounding & growth"]
    CustomMCP --> CF2["get_asset_allocation_recommendation: Age & risk rules"]
    CustomMCP --> CF3["calculate_dca_returns: Dollar-cost averaging simulation"]
    CustomMCP --> CF4["calculate_retirement_savings_target: 4% rule & gap"]
    CustomMCP --> CF5["check_tax_advantaged_limits: 401(k), IRA, HSA rules"]
```

---

## Agent Roster & Toolsets

### 1. `financial_concierge_agent` (Root Agent)
- **Role**: Entry point for user interactions. Analyzes queries and dynamically routes to the appropriate specialist.
- **Routing Rules**:
  - Live market data, stock prices, P/E ratios, earnings, or market cap $\rightarrow$ `market_data_agent`
  - Portfolio growth, compound interest, asset allocation, retirement calculations, tax limits $\rightarrow$ `investing_advisory_agent`
  - Hybrid queries $\rightarrow$ Coordinates both sub-agents and synthesizes a comprehensive response.

### 2. `investing_advisory_agent` (Sub-Agent)
- **Role**: Senior financial planning and wealth accumulation advisor.
- **Tools**: Connected via `McpToolset(StdioConnectionParams(...))` to `app/custom_mcp_server.py`:
  - `calculate_compound_interest`: Projects future investment balance with monthly compounding and contributions.
  - `get_asset_allocation_recommendation`: Provides rule-of-thumb portfolio allocations (Equities, Fixed Income, Cash) based on age and risk tolerance.
  - `calculate_dca_returns`: Models dollar-cost averaging wealth accumulation over time.
  - `calculate_retirement_savings_target`: Computes inflation-adjusted nest egg targets using the 4% Safe Withdrawal Rule.
  - `check_tax_advantaged_limits`: Checks statutory annual limits and catch-up rules for 401(k), IRA, and HSA accounts.

### 3. `market_data_agent` (Sub-Agent)
- **Role**: Equity research and real-time market data specialist.
- **Tools**: Connected via `McpToolset(StreamableHTTPConnectionParams(...))` to `https://gateway.mcpservers.org/yahoo-finance/mcp`:
  - `get_quote`: Fetches live/delayed quote data (price, change, 52-week range, volume, market cap).
  - `search`: Searches for instruments and news articles by keyword or company name.
  - `get_chart`: Retrieves historical OHLCV price series across custom time intervals.
  - `quote_summary`: Retrieves balance sheet metrics, valuation ratios, earnings trends, and dividend yields.

---

## Directory Structure

```
challenge_3/financial-mcp-agent/
├── README.md                  # Challenge documentation and architecture overview
├── pyproject.toml             # Python dependencies and packaging configuration
├── .env.example               # Environment variable template
├── .gitignore                 # Ignores .venv, .env, __pycache__, and artifacts
├── app/
│   ├── __init__.py
│   ├── agent.py               # Root and sub-agents configured with McpToolset
│   └── custom_mcp_server.py   # Custom Python MCP server using official MCP SDK
└── tests/
    ├── __init__.py
    ├── test_custom_mcp_server.py  # Unit tests for custom financial calculation tools
    └── test_mcp_agents.py         # Integration tests for MCP discovery & ADK execution
```

---

## Setup & Prerequisites

### 1. Python Environment
Ensure Python 3.11+ is installed. Using `uv`:

```bash
cd challenge_3/financial-mcp-agent
uv venv
source .venv/bin/activate
uv pip install -e .
```

### 2. Environment Variables
Configure your Vertex AI project settings in `.env`:

```bash
cp .env.example .env
```

Ensure `.env` contains:
```ini
GOOGLE_GENAI_USE_VERTEXAI=true
GOOGLE_CLOUD_PROJECT=your-gcp-project-id
GOOGLE_CLOUD_LOCATION=us-central1
```

---

## Running & Testing

### 1. Run Automated Test Suite
Execute the comprehensive pytest suite verifying custom MCP tools, dynamic remote MCP discovery, and live agent executions:

```bash
pytest tests/ -v
```

### 2. Interactive CLI Chat
Run the agent interactively with the ADK CLI:

```bash
agents-cli run app
```

#### Example Test Queries:

- **Advisory Query (Custom MCP)**:
  > *"I am 30 years old with a moderate risk tolerance. If I start with $10,000 and invest $500/month at 8% annual return for 25 years, what will my balance be, and what asset allocation do you recommend?"*

- **Market Data Query (Yahoo Finance MCP)**:
  > *"What is the current stock price, 52-week range, and market cap for Apple (AAPL) and Microsoft (MSFT)?"*

- **Hybrid Query**:
  > *"What is the current price of SPY, and how much can I contribute to my 401(k) this year if I am 55 years old?"*

### 3. Programmatic Execution Script
```python
import asyncio
from app.agent import root_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

async def main():
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        session_id="finance-session-1",
        app_name="financial_mcp_app",
        user_id="demo-user"
    )
    runner = Runner(agent=root_agent, app_name="financial_mcp_app", session_service=session_service)
    
    prompt = "What is the latest stock price for Apple (AAPL) and how much compound interest would I earn on $10,000 at 7% over 10 years?"
    msg = types.Content(role="user", parts=[types.Part.from_text(text=prompt)])
    
    async for event in runner.run_async(session.id, "demo-user", msg):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    print(part.text, end="", flush=True)
    print()

if __name__ == "__main__":
    asyncio.run(main())
```

---

## Local Testing Options

You can test the agent locally using any of the following methods:

### Option 1: ADK Web UI (Browser Playground)
Start the built-in ADK Web UI server:
```bash
cd challenge_3/financial-mcp-agent
.venv/bin/adk web app --port 8000
```
Open **http://127.0.0.1:8000** in your browser to interact with the agent in a visual chat interface with real-time tool execution logs.

### Option 2: Interactive Terminal Chat
Run the included interactive multi-turn chat script with built-in query shortcuts:
```bash
cd challenge_3/financial-mcp-agent
.venv/bin/python scripts/chat.py
```

### Option 3: ADK CLI Interactive Mode
Launch an interactive CLI session with `adk run`:
```bash
cd challenge_3/financial-mcp-agent
.venv/bin/adk run app
```

### Option 4: Single Query CLI
Test individual questions directly from the command line:
```bash
# Test Remote Yahoo Finance MCP
.venv/bin/adk run app "What is the stock symbol for Alphabet and what is its current stock price?"

# Test Custom Financial Advisory MCP
.venv/bin/adk run app "What is the 2026 contribution limit for a 401(k) for someone aged 35?"

# Test Multi-Domain Routing
.venv/bin/adk run app "What is the current price of Microsoft (MSFT), and if I invest $1,000 monthly in tech stocks at an 8% return for 20 years, what will my DCA balance be?"
```

---

## Security & Secrets Management
- No API keys or credentials are hardcoded or checked into source control.
- All secrets, environment settings, and local caches are ignored via [.gitignore](file:///Users/david.zakar/dev%20sprint%20labs/challenge_3/financial-mcp-agent/.gitignore).
