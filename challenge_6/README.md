# Challenge 6: Alaska Department of Snow (ADS) Storm Coordinator Multi-Agent System

This directory contains the complete solution for **Challenge 6**: an ADK multi-agent storm response coordination system for the Alaska Department of Snow (ADS).

## Directory Structure

```
challenge_6/
├── ads-storm-coordinator/              # Complete ADK Multi-Agent Project
│   ├── app/
│   │   ├── agent.py                    # Root Coordinator and 4 Sub-Agents
│   │   ├── prompts.py                  # P&P 07.05.070 System Instructions
│   │   ├── rag.py                      # BM25 Policy RAG Pipeline
│   │   ├── mcp/
│   │   │   ├── ads_backend_server.py   # Custom ADS FastMCP Backend Server
│   │   │   └── maps_tools.py           # Google Maps Detour & Routing Tools
│   ├── data/
│   │   └── policies/                   # Alaska DOT P&P 07.05.070 & 07.05.110
│   ├── tests/
│   │   ├── unit/                       # Unit tests for tools, RAG, & MCP
│   │   ├── integration/                # E2E multi-agent integration tests
│   │   └── eval/                       # 20-scenario evaluation dataset
│   ├── scripts/
│   │   ├── run_eval_matrix.py          # Benchmark runner (Gemini 3.5-3.8 Flash)
│   │   ├── generate_reports.py         # Markdown comparison report generator
│   │   └── verify_live_queries.py      # Live verification execution suite
│   ├── reports/
│   │   ├── model_comparison_report.md  # Multi-model evaluation benchmark
│   │   ├── ads_evaluation_summary.md   # Domain-by-domain evaluation breakdown
│   │   └── live_verification_results.md# Live query verification logs
│   ├── deployment_metadata.json        # Agent Platform & Reasoning Engine metadata
│   ├── pyproject.toml                  # Python package configuration
│   └── README.md                       # Comprehensive architecture and setup guide
```

See [ads-storm-coordinator/README.md](ads-storm-coordinator/README.md) for full architecture details, evaluation benchmark reports, and deployment specifications.
