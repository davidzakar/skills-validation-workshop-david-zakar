"""Customer Service Agent definition for Apex Retail (Challenge 4).

Supports dynamic model switching (Gemini 3.5 Flash, 3.6 Flash, 3.7 Flash)
and prompt version selection (baseline vs. revised).
"""

from __future__ import annotations

import os
from google.adk.agents import Agent
from google.adk.apps.app import App
from app.policies import APEX_POLICIES
from app.prompts import BASELINE_INSTRUCTION, REVISED_INSTRUCTION


SUPPORTED_MODELS = [
    "gemini-3.5-flash",
    "gemini-3.6-flash",
    "gemini-3.7-flash",
]


def build_system_instruction(prompt_version: str = "revised") -> str:
    """Builds the full prompt combining instruction strategy and policy knowledge base."""
    instruction = (
        REVISED_INSTRUCTION
        if prompt_version.lower() == "revised"
        else BASELINE_INSTRUCTION
    )
    return f"{instruction}\n\n---\n## OFFICIAL APEX RETAIL POLICIES:\n{APEX_POLICIES}"


def create_customer_service_agent(
    model_name: str = "gemini-3.5-flash",
    prompt_version: str = "revised",
    agent_name: str = "customer_service_agent",
) -> Agent:
    """Factory creating an ADK Agent with specified model and prompt version."""
    instruction = build_system_instruction(prompt_version=prompt_version)
    
    return Agent(
        name=agent_name,
        model=model_name,
        instruction=instruction,
        description="Official customer service agent for Apex Retail answering policy questions.",
    )


# Default root agent instance using revised prompt & Gemini 3.5 Flash
customer_service_agent = create_customer_service_agent(
    model_name="gemini-3.5-flash",
    prompt_version="revised",
    agent_name="customer_service_agent",
)

root_agent = customer_service_agent

# ADK App object (app name 'app' matches standard ADK convention)
app = App(
    root_agent=customer_service_agent,
    name="app",
)
