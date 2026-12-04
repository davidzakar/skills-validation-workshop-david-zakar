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

"""Unit tests for ADK Multi-Agent System configuration and routing hierarchy."""

import pytest
from app.agent import (
    SUPPORTED_MODELS,
    ads_storm_coordinator_agent,
    create_ads_storm_system,
)


def test_ads_storm_coordinator_initialization():
    agent = ads_storm_coordinator_agent
    assert agent.name == "ads_storm_coordinator_agent"
    assert len(agent.sub_agents) == 4
    subagent_names = [sa.name for sa in agent.sub_agents]
    assert "ads_field_dispatch_agent" in subagent_names
    assert "ads_road_status_agent" in subagent_names
    assert "ads_weather_agent" in subagent_names
    assert "ads_public_comms_agent" in subagent_names


def test_create_ads_storm_system_across_models():
    for model_name in SUPPORTED_MODELS:
        agent = create_ads_storm_system(model_name=model_name)
        assert agent is not None
        assert agent.name == "ads_storm_coordinator_agent"
        assert len(agent.sub_agents) == 4


def test_field_dispatch_agent_tools():
    agent = ads_storm_coordinator_agent
    dispatch_agent = next(sa for sa in agent.sub_agents if sa.name == "ads_field_dispatch_agent")
    tool_names = [t.__name__ for t in dispatch_agent.tools if hasattr(t, "__name__")]
    assert "get_plow_fleet_status" in tool_names
    assert "dispatch_plow_unit" in tool_names


def test_road_status_agent_tools():
    agent = ads_storm_coordinator_agent
    road_agent = next(sa for sa in agent.sub_agents if sa.name == "ads_road_status_agent")
    tool_names = [t.__name__ for t in road_agent.tools if hasattr(t, "__name__")]
    assert "query_ads_closure_policies" in tool_names
    assert "log_road_closure_record" in tool_names
    assert "get_mandatory_notification_chain" in tool_names
