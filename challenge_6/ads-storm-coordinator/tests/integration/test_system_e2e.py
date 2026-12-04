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

"""Integration tests for ADK Multi-Agent System using Runner."""

import os
import pytest
from google.adk.apps.app import App
from google.adk.runners import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.genai import types

from app.agent import ads_storm_coordinator_agent


@pytest.mark.asyncio
async def test_storm_coordinator_runner_e2e():
    app = App(name="test_ads_app", root_agent=ads_storm_coordinator_agent)
    session_service = InMemorySessionService()
    runner = Runner(app=app, session_service=session_service)

    user_id = "test_operator"
    session_id = "test_session_01"

    await session_service.create_session(
        app_name="test_ads_app",
        user_id=user_id,
        session_id=session_id,
    )

    query = "What is the status of our plow fleet in the Central District near Turnagain Pass?"
    content = types.Content(
        role="user",
        parts=[types.Part.from_text(text=query)],
    )

    response_text = ""
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=content,
    ):
        if hasattr(event, "content") and event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, "text") and part.text:
                    response_text += part.text

    assert len(response_text) > 0
    assert "PLOW-401" in response_text or "Turnagain" in response_text or "Central" in response_text
