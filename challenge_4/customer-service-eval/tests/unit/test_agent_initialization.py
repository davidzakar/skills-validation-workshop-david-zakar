"""Unit tests for Agent initialization and factory functions."""

import pytest
from app.agent import (
    create_customer_service_agent,
    customer_service_agent,
    root_agent,
    app,
    SUPPORTED_MODELS,
)


def test_default_agent_instances():
    """Verify default exported agent and app instances."""
    assert customer_service_agent is not None
    assert customer_service_agent.name == "customer_service_agent"
    assert root_agent is customer_service_agent
    assert app.root_agent is customer_service_agent
    assert app.name == "app"


@pytest.mark.parametrize("model_name", SUPPORTED_MODELS)
@pytest.mark.parametrize("prompt_version", ["baseline", "revised"])
def test_create_customer_service_agent_matrix(model_name: str, prompt_version: str):
    """Verify agent factory handles all supported model and prompt combinations."""
    sanitized_model = model_name.replace(".", "_").replace("-", "_")
    agent_name = f"test_agent_{prompt_version}_{sanitized_model}"
    
    agent = create_customer_service_agent(
        model_name=model_name,
        prompt_version=prompt_version,
        agent_name=agent_name,
    )
    
    assert agent.name == agent_name
    assert agent.model == model_name
    assert len(agent.instruction) > 200
    assert "OFFICIAL APEX RETAIL POLICIES" in agent.instruction
