#!/usr/bin/env python3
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

"""Interactive Terminal Chat for Alaska Department of Snow (ADS) Storm Coordinator."""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

# Ensure project root in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv

load_dotenv(PROJECT_ROOT / ".env")

from google.adk.apps.app import App
from google.adk.runners import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.genai import types

from app.agent import ads_storm_coordinator_agent


async def main():
    print("=" * 80)
    print("🌨️  ALASKA DEPARTMENT OF SNOW (ADS) — STORM COORDINATOR AI COMMAND CENTER")
    print("=" * 80)
    print("Grounded in Alaska DOT P&P 07.05.070, ADS Fleet Databases, and Live Weather")
    print("Type 'exit' or 'quit' to end session.\n")

    adk_app = App(name="ads_storm_cli", root_agent=ads_storm_coordinator_agent)
    session_service = InMemorySessionService()
    runner = Runner(app=adk_app, session_service=session_service)

    user_id = "ads_operator_1"
    session_id = "session_storm_001"
    await session_service.create_session(
        app_name="ads_storm_cli",
        user_id=user_id,
        session_id=session_id,
    )

    while True:
        try:
            query = input("\n[ADS-Operator] > ").strip()
            if not query:
                continue
            if query.lower() in ["exit", "quit"]:
                print("Ending ADS command session. Stay safe in the storm!")
                break

            content = types.Content(
                role="user",
                parts=[types.Part.from_text(text=query)],
            )

            print("\n[ADS-Coordinator Processing...]")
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

            print("\n" + response_text.strip())

        except (KeyboardInterrupt, EOFError):
            print("\nSession interrupted.")
            break
        except Exception as e:
            print(f"\n[Error]: {e}")


if __name__ == "__main__":
    asyncio.run(main())
