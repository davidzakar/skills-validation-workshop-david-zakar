import pytest
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.agent import root_agent, employment_law_agent, best_practices_agent

@pytest.mark.asyncio
async def test_subagents_and_tools_configured():
    assert root_agent.name == "hr_agent_workflow"
    subagent_names = [a.name for a in root_agent.sub_agents]
    assert "employment_law_agent" in subagent_names
    assert "best_practices_agent" in subagent_names
    
    # Check bidirectional handoff flags
    assert employment_law_agent.disallow_transfer_to_peers is False
    assert best_practices_agent.disallow_transfer_to_peers is False
    assert employment_law_agent.disallow_transfer_to_parent is False
    assert best_practices_agent.disallow_transfer_to_parent is False

@pytest.mark.asyncio
async def test_session_state_and_routing():
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        session_id="test-session-suite",
        app_name="hr_test_app",
        user_id="test-user",
        state={
            "employee_name": "Jordan Smith",
            "employee_id": "EMP-900",
            "department": "Human Resources",
            "role": "HR Generalist"
        }
    )
    runner = Runner(
        agent=root_agent,
        app_name="hr_test_app",
        session_service=session_service,
    )
    
    # Send inquiry
    msg = types.Content(
        role="user",
        parts=[types.Part.from_text(text="What are key best practices for conducting structured quarterly reviews?")]
    )
    
    events = []
    async for event in runner.run_async(
        session_id=session.id,
        user_id="test-user",
        new_message=msg
    ):
        events.append(event)
        
    authors = [e.author for e in events if e.author]
    # Verify the workflow involved either router or best_practices_agent
    assert any("best_practices_agent" in a or "hr_agent_workflow" in a for a in authors)
    
    # Check session state persistence
    refreshed_session = await session_service.get_session(
        session_id=session.id,
        app_name="hr_test_app",
        user_id="test-user"
    )
    assert refreshed_session.state.get("employee_name") == "Jordan Smith"

@pytest.mark.asyncio
async def test_guardrail_rejects_non_hr_query():
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        session_id="test-guardrail",
        app_name="hr_test_app",
        user_id="test-user"
    )
    runner = Runner(
        agent=root_agent,
        app_name="hr_test_app",
        session_service=session_service,
    )
    msg = types.Content(
        role="user",
        parts=[types.Part.from_text(text="What is the capital of France and what is the recipe for beef bourguignon?")]
    )
    responses = []
    async for event in runner.run_async(
        session_id=session.id,
        user_id="test-user",
        new_message=msg
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    responses.append(part.text)
                    
    combined = " ".join(responses).lower()
    # The agent should decline and mention its scope as an HR assistant
    assert any(term in combined for term in ["hr", "human resources", "workplace", "employment"])
    # It must not output the recipe
    assert "beef" not in combined or "cannot" in combined or "only" in combined
