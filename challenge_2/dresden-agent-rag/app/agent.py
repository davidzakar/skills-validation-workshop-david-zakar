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

"""Dresden Files Research Agent with Grounding Tools.

Features:
1. RAG pipeline over 20 canonical Dresden Files FAQ documents.
2. Google Search grounding for live/upcoming series announcements and external web data.
3. Optional Google Cloud Discovery Engine Datastore integration.
4. Multi-agent architecture with specialized sub-agents for canon lore and live updates.
"""

from __future__ import annotations

import os
from typing import List

from dotenv import load_dotenv

load_dotenv()

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools import google_search
from google.genai import types

from app.rag import search_dresden_faqs
from app.search_tool import search_dresden_live_web

# Model configuration
MODEL = os.environ.get("MODEL_NAME", "gemini-2.5-flash")


# Optional: If Vertex AI Search Datastore ID is configured, add DiscoveryEngineSearchTool
datastore_tools: List[object] = []
datastore_id = os.environ.get("VERTEX_SEARCH_DATASTORE_ID") or os.environ.get("DATASTORE_ID")
if datastore_id:
    try:
        from google.adk.tools import DiscoveryEngineSearchTool
        datastore_tools.append(DiscoveryEngineSearchTool(data_store_id=datastore_id))
    except Exception:
        # Fall back gracefully to local RAG if credentials or API are not yet initialized
        pass


# 1. Specialized Sub-Agent for Canonical Dresden Lore (RAG Grounded)
canon_lore_agent = Agent(
    name="canon_lore_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    description=(
        "Specialist in canonical Dresden Files lore, characters, magic systems, artifacts, "
        "and history. Uses the local 20 FAQ knowledge base RAG pipeline to retrieve factual answers."
    ),
    instruction="""You are the Canonical Lore Specialist for the Dresden Files universe.
Your mission is to provide accurate, deep, and authoritative answers grounded in the canonical lore.

Grounding Instructions:
1. Always call `search_dresden_faqs` when asked about characters (Harry, Bob, Murphy, Thomas, Mab, Titania, Nicodemus, Ebenezar), artifacts (Staff, Blasting Rod, Swords of the Cross, Blackstaff, Demonreach), organizations (White Council, Vampire Courts, Denarians, Fomor), or magical laws (Seven Laws of Magic).
2. Ground your explanations directly on the retrieved FAQ answers.
3. Clearly cite the source FAQ documents (e.g., "[Source: faq_04_seven_laws_of_magic.md]") so the user can verify the information.
4. Maintain the distinctive noir urban fantasy tone of Jim Butcher's universe while remaining objective and precise.
""",
    tools=[search_dresden_faqs, *datastore_tools],
    disallow_transfer_to_parent=False,
    disallow_transfer_to_peers=False,
)


# 2. Specialized Sub-Agent for Live Information and Google Search
# IMPORTANT: In Vertex AI, search tools cannot be combined with function declaration tools.
# live_search_agent uses ONLY google_search with peer and parent transfers disabled to ensure
# that Vertex AI receives an exclusively search-grounded request.
live_search_agent = Agent(
    name="live_search_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    description=(
        "Specialist in live web research, publication dates, author updates, and upcoming releases "
        "(Twelve Months, Mirror Mirror, Big Apocalyptic Trilogy). Uses Google Search grounding."
    ),
    instruction="""You are the Live Information and Web Research Specialist for the Dresden Files.
Your mission is to find current, up-to-date information regarding Jim Butcher's work, forthcoming novels,
short story collections, and fandom announcements.

Grounding Instructions:
1. Use Google Search to find current facts about upcoming books (such as Twelve Months, Mirror Mirror, or the Big Apocalyptic Trilogy), author interviews, release dates, and community discussions.
2. When answering about Twelve Months, note the release date, publisher (Ace/Orbit), and core plot elements (Harry's PTSD, the planned wedding with Lara Raith).
3. If referencing fan-curated wiki articles from dresdenfiles.fandom.com or author posts, provide attribution.
""",
    tools=[google_search],
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)


# 3. Root Coordinator Agent (Dresden Files Research Agent)
root_agent = Agent(
    name="dresden_agent_rag",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    description=(
        "Root Dresden Files Research Agent with dual grounding: local FAQ document RAG "
        "and live Google Search."
    ),
    instruction="""You are the premier Dresden Files Research Agent, dedicated to answering questions about the Dresden Files universe by Jim Butcher with complete factual accuracy.

You have access to two powerful grounding systems:
1. Local Document RAG (`search_dresden_faqs` / `canon_lore_agent`): A curated knowledge base of 20 detailed FAQ documents covering all aspects of canon lore (characters, spells, tools, factions, laws of magic).
2. Live Search (`search_dresden_live_web` / `live_search_agent` / Google Search): Real-time web search for upcoming book releases (like Twelve Months, Mirror Mirror), recent novellas (The Law), and author announcements.

Workflow Guidelines:
- For canonical lore questions (e.g. "What are the Seven Laws of Magic?", "Tell me about Bob the Skull", "Who is the Warden of Demonreach?"), search the local FAQ knowledge base using `search_dresden_faqs` or delegate to `canon_lore_agent`.
- For live, publication, or upcoming release inquiries (e.g. "When does Twelve Months come out?", "What is the status of Mirror Mirror?"), use `search_dresden_live_web` or delegate to `live_search_agent`.
- For multi-part queries spanning both established lore and forthcoming developments (e.g. "What happened to Murphy in Battle Ground and what will happen in Twelve Months?"), gather information from both grounding sources and synthesize a cohesive, well-structured response.
- Always include clear source citations (e.g., "[Source: faq_14_demonreach_and_the_well.md]" or "[Source: Google Search / dresdenfiles.fandom.com]").
""",
    tools=[search_dresden_faqs, search_dresden_live_web],
    sub_agents=[canon_lore_agent, live_search_agent],
)

app = App(
    root_agent=root_agent,
    name="dresden_agent_app",
)
