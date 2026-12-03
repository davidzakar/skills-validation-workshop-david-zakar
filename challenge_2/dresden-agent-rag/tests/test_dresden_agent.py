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

from pathlib import Path
import pytest
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.agent import root_agent, canon_lore_agent, live_search_agent
from app.rag import get_retriever, search_dresden_faqs
from app.search_tool import search_dresden_live_web


def test_faq_corpus_integrity():
    """Verifies that all 20 FAQ documents exist and meet challenge requirements."""
    base_dir = Path(__file__).resolve().parent.parent
    faqs_dir = base_dir / "data" / "faqs"
    assert faqs_dir.exists(), "data/faqs directory must exist"

    faq_files = list(faqs_dir.glob("*.md"))
    assert len(faq_files) >= 20, f"Expected at least 20 FAQ files, found {len(faq_files)}"

    for f in faq_files:
        assert "faq" in f.name.lower(), f"Filename must include 'faq': {f.name}"
        content = f.read_text(encoding="utf-8")
        assert "FAQ" in content, f"File {f.name} must contain 'FAQ' in its content"
        assert "### FAQ Question" in content, f"File {f.name} must contain structured FAQ entries"


def test_local_rag_retrieval():
    """Tests the local RAG retriever over key canonical topics."""
    retriever = get_retriever()
    assert len(retriever.chunks) >= 80, "Expected at least 80 parsed FAQ chunks"

    # 1. Demonreach test
    demonreach_res = search_dresden_faqs("Demonreach island Warden Alfred", top_k=2)
    assert demonreach_res["status"] == "success"
    assert demonreach_res["results_count"] > 0
    top_file = demonreach_res["results"][0]["file"]
    assert "demonreach" in top_file

    # 2. Seven Laws of Magic test
    laws_res = search_dresden_faqs("Seven Laws of Magic White Council necromancy", top_k=2)
    assert laws_res["status"] == "success"
    assert any("faq_04_seven_laws_of_magic.md" == r["file"] for r in laws_res["results"])

    # 3. Bob the Skull test
    bob_res = search_dresden_faqs("Bob the Skull spirit of intellect Kemmler", top_k=2)
    assert bob_res["status"] == "success"
    assert any("faq_03_bob_the_skull.md" == r["file"] for r in bob_res["results"])

    # 4. Winter Knight Mantle test
    winter_res = search_dresden_faqs("Winter Knight mantle pain cold iron Mab", top_k=2)
    assert winter_res["status"] == "success"
    assert any("faq_06_winter_knight_mantle.md" == r["file"] for r in winter_res["results"])


def test_live_search_tool():
    """Tests the live search tool for upcoming books and fandom information."""
    twelve_months_res = search_dresden_live_web("Twelve Months release date Jim Butcher")
    assert twelve_months_res["status"] == "success"
    assert "dresdenfiles.fandom.com" in twelve_months_res.get("domain", "")

    # Mirror Mirror test
    mirror_res = search_dresden_live_web("Mirror Mirror alternate Harry")
    assert mirror_res["status"] == "success"
    text_payload = str(mirror_res.get("results", [])) + str(mirror_res.get("content", ""))
    assert "Mirror Mirror" in text_payload or "mirror mirror" in text_payload.lower()

    # BAT test
    bat_res = search_dresden_live_web("Big Apocalyptic Trilogy Empty Night")
    assert bat_res["status"] == "success"
    bat_payload = str(bat_res.get("results", [])) + str(bat_res.get("content", ""))
    assert "Stars and Stones" in bat_payload or "Apocalyptic" in bat_payload or "Empty Night" in bat_payload


def test_agent_structure_and_subagents():
    """Verifies that the ADK root agent and subagents are configured correctly."""
    assert root_agent.name == "dresden_agent_rag"
    subagent_names = [a.name for a in root_agent.sub_agents]
    assert "canon_lore_agent" in subagent_names
    assert "live_search_agent" in subagent_names

    # Verify root agent tools
    tool_names = [t.__name__ for t in root_agent.tools]
    assert "search_dresden_faqs" in tool_names
    assert "search_dresden_live_web" in tool_names

    # Verify canon agent tools
    canon_tool_names = [getattr(t, "__name__", getattr(t, "name", type(t).__name__)) for t in canon_lore_agent.tools]
    assert any("search_dresden_faqs" in n or "DiscoveryEngine" in n for n in canon_tool_names)

    # Verify live search agent tools
    live_tool_classes = [getattr(t, "__name__", type(t).__name__) for t in live_search_agent.tools]
    assert any("GoogleSearchTool" in c or "google_search" in c for c in live_tool_classes)


@pytest.mark.asyncio
async def test_agent_e2e_rag_invocation():
    """Tests end-to-end agent inference answering a canon question using RAG."""
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        session_id="test-dresden-session",
        app_name="dresden_agent_app",
        user_id="test-researcher"
    )
    runner = Runner(
        agent=root_agent,
        app_name="dresden_agent_app",
        session_service=session_service,
    )

    msg = types.Content(
        role="user",
        parts=[types.Part.from_text(text="What is Demonreach and who is its Warden?")]
    )

    responses = []
    async for event in runner.run_async(
        session_id=session.id,
        user_id="test-researcher",
        new_message=msg,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    responses.append(part.text)

    full_response = " ".join(responses).lower()
    assert "demonreach" in full_response
    assert any(term in full_response for term in ["warden", "harry", "dresden", "lake michigan", "prison", "alfred"])
