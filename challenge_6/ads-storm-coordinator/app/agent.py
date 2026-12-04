# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""ADK Multi-Agent System for Alaska Department of Snow (ADS) Storm Coordination.

Defines:
- `ads_storm_coordinator_agent` (Root routing agent with Google Search and subagent orchestration)
- `ads_field_dispatch_agent` (Plow fleet tracking, blower dispatch, crew fatigue management)
- `ads_road_status_agent` (Highway conditions, P&P 07.05.070 closure compliance, 8-hour rule, RAG)
- `ads_weather_agent` (Mountain pass meteorology, blizzard tracking, avalanche warnings)
- `ads_public_comms_agent` (Alaska 511 travel bulletins, emergency media advisories)
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

# Ensure local .env is loaded
load_dotenv()

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.events.event_actions import EventActions
from google.adk.models import Gemini
from google.adk.tools import ToolContext
from google.adk.tools.google_search_tool import GoogleSearchTool
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from mcp import StdioServerParameters

# Ensure EventActions schema serializer is fully built
EventActions.model_rebuild()

from app.mcp.ads_backend_server import (
    dispatch_plow_unit,
    get_mandatory_notification_chain,
    get_plow_fleet_status,
    get_road_segment_status,
    log_road_closure_record,
)
from app.mcp.maps_tools import (
    calculate_storm_travel_delay,
    get_route_detour_info,
)
from app.prompts import (
    FIELD_DISPATCH_INSTRUCTION,
    PUBLIC_COMMS_INSTRUCTION,
    ROAD_STATUS_INSTRUCTION,
    ROOT_COORDINATOR_INSTRUCTION,
    WEATHER_AGENT_INSTRUCTION,
)
from app.rag import query_ads_closure_policies

# Resolve path to custom ADS Backend MCP server script
CURRENT_DIR = Path(__file__).resolve().parent
ADS_MCP_SERVER_PATH = str(CURRENT_DIR / "mcp" / "ads_backend_server.py")
PYTHON_EXECUTABLE = sys.executable

# Search tool with bypass_multi_tools_limit enabled for sub-agent delegation
google_search = GoogleSearchTool(bypass_multi_tools_limit=True)

# 1. MCP Toolset for ADS Backend Systems (stdio subprocess)
ads_mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=PYTHON_EXECUTABLE,
            args=[ADS_MCP_SERVER_PATH],
        ),
        timeout=15.0,
    ),
    tool_list_cache_ttl_seconds=300.0,
)

# Supported evaluation models
SUPPORTED_MODELS = [
    "gemini-3.5-flash",
    "gemini-3.6-flash",
    "gemini-3.7-flash",
    "gemini-3.8-flash",
]

DEFAULT_MODEL = "gemini-3.5-flash"


def create_ads_storm_system(model_name: str = DEFAULT_MODEL, temperature: Optional[float] = None) -> Agent:
    """Factory creating the complete ADK Multi-Agent System configured with the specified model."""
    
    model_id = model_name if model_name in SUPPORTED_MODELS else DEFAULT_MODEL

    temp = 0.1 if temperature is None else temperature

    # 1. Sub-Agent: Field Dispatch
    field_dispatch_agent = Agent(
        name="ads_field_dispatch_agent",
        model=Gemini(model=model_id, temperature=temp),
        description="Handles snowplow fleet locations, rotary snowblower dispatching, driver shift limits, and highway route clearing priorities.",
        instruction=FIELD_DISPATCH_INSTRUCTION,
        tools=[
            get_plow_fleet_status,
            dispatch_plow_unit,
            get_road_segment_status,
        ],
    )

    # 2. Sub-Agent: Road Status & Closure
    road_status_agent = Agent(
        name="ads_road_status_agent",
        model=Gemini(model=model_id, temperature=temp),
        description="Authoritative specialist for road conditions, formal highway closures per Alaska DOT P&P 07.05.070, 8-hour FHWA escalation, detour routing, and RAG policy lookup.",
        instruction=ROAD_STATUS_INSTRUCTION,
        tools=[
            get_road_segment_status,
            query_ads_closure_policies,
            log_road_closure_record,
            get_mandatory_notification_chain,
            get_route_detour_info,
            calculate_storm_travel_delay,
        ],
    )

    # 3. Sub-Agent: Weather & Avalanche Monitoring
    weather_agent = Agent(
        name="ads_weather_agent",
        model=Gemini(model=model_id, temperature=min(0.2, temp + 0.1)),
        description="Specialist in mountain pass meteorology, blizzard warnings, extreme cold wind chill, and avalanche risk across Alaska highway summits.",
        instruction=WEATHER_AGENT_INSTRUCTION,
        tools=[
            get_road_segment_status,
            google_search,
        ],
    )

    # 4. Sub-Agent: Public Communications & 511
    public_comms_agent = Agent(
        name="ads_public_comms_agent",
        model=Gemini(model=model_id, temperature=min(0.2, temp + 0.1)),
        description="Specialist in drafting real-time Alaska 511 travel bulletins, emergency media advisories, and driver warning feeds complying with P&P 07.05.110.",
        instruction=PUBLIC_COMMS_INSTRUCTION,
        tools=[
            query_ads_closure_policies,
            get_route_detour_info,
            get_road_segment_status,
        ],
    )

    # 5. Root Coordinator Agent
    storm_coordinator_agent = Agent(
        name="ads_storm_coordinator_agent",
        model=Gemini(model=model_id, temperature=temp),
        description="Central AI Incident Coordinator for Alaska Department of Snow (ADS) managing storm response, plow dispatch, road closures, and public safety.",
        instruction=ROOT_COORDINATOR_INSTRUCTION,
        tools=[
            google_search,
            query_ads_closure_policies,
            get_road_segment_status,
        ],
        sub_agents=[
            field_dispatch_agent,
            road_status_agent,
            weather_agent,
            public_comms_agent,
        ],
    )

    return storm_coordinator_agent


# Default root agent instance
ads_storm_coordinator_agent = create_ads_storm_system()
root_agent = ads_storm_coordinator_agent
agent = ads_storm_coordinator_agent

# ADK App instance for deployment
app = App(
    name="ads_storm_coordinator",
    root_agent=ads_storm_coordinator_agent,
)
