# Challenge 2 Solution: Dresden Files Research Agent with Local RAG and Live Search Grounding

This folder contains an independent solution for Challenge 2.

## Goal
Extend a Google Agent Development Kit (ADK) v2 agent with dual grounding tools:
1. **Local Document RAG Pipeline**: Information retrieval over a curated corpus of 20 detailed Dresden Files FAQ documents with exact source citations.
2. **Live Search Grounding**: Live search tool and Google Search grounding for real-time author news, upcoming publications (*Twelve Months*, *Mirror Mirror*, Big Apocalyptic Trilogy), and wiki articles from `dresdenfiles.fandom.com`.
3. **Google Cloud Vertex AI Search Datastore Integration**: Optional enterprise datastore connectivity via `DiscoveryEngineSearchTool`, backed by GCP setup and GCS sync scripts.

## Scope For This Lab
Keep this project self-contained and runnable on its own inside `challenge_2/dresden-agent-rag`.

## Status
Implemented, verified with 5/5 automated unit and end-to-end pytest tests, and smoke tested with live CLI queries using `agents-cli run`.

---

## Solution Architecture

```
                       ┌───────────────────────────────┐
                       │     dresden_agent_rag         │
                       │        (Root Agent)           │
                       └──────────────┬────────────────┘
                                      │
              ┌───────────────────────┴───────────────────────┐
              ▼                                               ▼
┌───────────────────────────────┐               ┌───────────────────────────────┐
│       canon_lore_agent        │               │       live_search_agent       │
│  (Deep Canon & In-World Lore) │               │ (Upcoming Releases, Fandom,   │
│                               │               │  Real-Time Author News)       │
└──────────────┬────────────────┘               └──────────────┬────────────────┘
               │                                               │
               ▼                                               ▼
┌───────────────────────────────┐               ┌───────────────────────────────┐
│     search_dresden_faqs       │               │    search_dresden_live_web    │
│  (Local BM25/TF-IDF RAG &     │               │  (Google Search grounding     │
│   DiscoveryEngineSearchTool)  │               │   & Fandom domain search)     │
└──────────────┬────────────────┘               └───────────────────────────────┘
               │
               ▼
 20 Curated FAQ Documents
 (88 chunks, data/faqs/*.md)
```

### 1. Root Agent (`dresden_agent_rag`)
- Analyzes incoming user queries about the Dresden Files universe.
- Routes questions about established lore, magic rules, characters, factions, and artifacts to `canon_lore_agent`.
- Routes questions about upcoming books, publication schedules, Jim Butcher interviews, adaptations, or real-time web info to `live_search_agent`.
- Synthesizes findings and ensures every substantive fact cites its source file or link.

### 2. Canon Lore Sub-Agent (`canon_lore_agent`)
- Equipped with `search_dresden_faqs` tool.
- Performs BM25/TF-IDF tokenized retrieval across the 20 FAQ markdown files.
- Automatically enhances retrieval with Google Cloud's `DiscoveryEngineSearchTool` when `VERTEX_SEARCH_DATASTORE_ID` is configured.
- Extracts precise answers and includes file citations (e.g., `[Source: faq_06_winter_knight_mantle.md]`).

### 3. Live Search Sub-Agent (`live_search_agent`)
- Equipped with `search_dresden_live_web` and native Google Search grounding.
- Targets real-time web data and wiki documentation (`dresdenfiles.fandom.com`).
- Resolves queries regarding future novel releases (*Twelve Months*, *Mirror Mirror*), word-of-Jim (WoJ) author statements, and external publications.

---

## The 20 Dresden Files FAQ Documents

A comprehensive, canonical knowledge base of 20 FAQ documents is included under `challenge_2/dresden-agent-rag/data/faqs/`. Every single document contains "FAQ" in its filename and content header:

| # | File Name | Primary Topic Covered |
|---|-----------|-----------------------|
| 1 | `faq_01_harry_dresden.md` | Harry Dresden's biography, lineage, True Name, and wizarding role |
| 2 | `faq_02_magical_tools_and_gear.md` | Blasting rod, shield bracelet, staff, duster, force rings, Little Chicago |
| 3 | `faq_03_bob_the_skull.md` | Spirit of intellect, ownership rules, skull vessel, Evil Bob divergence |
| 4 | `faq_04_seven_laws_of_magic.md` | The Seven Laws of Magic and White Council Warden enforcement |
| 5 | `faq_05_winter_court_and_queen_mab.md` | Winter Court hierarchy, Queen Mab, Mother Winter, Outer Gates defense |
| 6 | `faq_06_winter_knight_mantle.md` | Winter Knight appointment, enhancements, drawbacks, and cold iron vulnerability |
| 7 | `faq_07_summer_court_and_titania.md` | Summer Court hierarchy, Queen Titania, Summer Knight, balancing Winter |
| 8 | `faq_08_knights_of_the_cross.md` | Swords of the Cross (Esperacchius, Fidelacchius, Amoracchius) & wielders |
| 9 | `faq_09_order_of_the_blackened_denarius.md` | Fallen Angels, thirty silver coins, Nicodemus Archleone, and Anduriel |
| 10 | `faq_10_vampire_courts.md` | Red, Black, White, and Jade Vampire Courts biology and vulnerabilities |
| 11 | `faq_11_thomas_raith_and_white_court.md` | Thomas Raith, White Court demon hunger, House Raith, brotherhood with Harry |
| 12 | `faq_12_karrin_murphy_and_si.md` | CPD Special Investigations, Karrin Murphy, Einherjar fate in Battle Ground |
| 13 | `faq_13_the_nevernever_and_ways.md` | The Nevernever, astral geography, opening Ways, and corresponding locations |
| 14 | `faq_14_demonreach_and_the_well.md` | Lake Michigan island, genius loci, maximum security prison, the Warden |
| 15 | `faq_15_the_fomor_and_battle_of_chicago.md` | The Fomor, Titaness Ethniu, the Eye of Balor, and the Battle of Chicago |
| 16 | `faq_16_mouse_the_temple_dog.md` | Foo Dog lineage, celestial powers, guardianship over Maggie Dresden |
| 17 | `faq_17_ebenezar_mccoy_and_the_blackstaff.md` | Senior Council member, the Blackstaff artifact, grandfather to Harry |
| 18 | `faq_18_mister_the_cat.md` | Harry's thirty-pound tailless domestic feline companion |
| 19 | `faq_19_macanallys_pub_and_unseelie_accords.md` | Mac's neutral ground tavern, homebrewed ale, and Unseelie Accords rules |
| 20 | `faq_20_book_chronology_and_upcoming_releases.md` | Novel reading order, *Twelve Months*, *Mirror Mirror*, Big Apocalyptic Trilogy |

---

## Project Structure

```
challenge_2/
├── README.md                           # Challenge 2 solution summary and execution guide
└── dresden-agent-rag/
    ├── app/
    │   ├── __init__.py
    │   ├── agent.py                    # Multi-agent root, RAG canon agent, and live search agent
    │   ├── rag.py                      # Local BM25/TF-IDF FAQ retriever & ADK tool
    │   └── search_tool.py              # Live search tool & dresdenfiles.fandom.com lookup
    ├── data/
    │   └── faqs/                       # 20 Dresden Files FAQ documents (88 Q&A chunks)
    │       ├── faq_01_harry_dresden.md
    │       ├── ...
    │       └── faq_20_book_chronology_and_upcoming_releases.md
    ├── scripts/
    │   ├── setup_gcp_datastore.sh      # Shell script to enable GCP APIs & create Vertex Datastore
    │   └── upload_faqs_to_gcs.py       # Python script to sync local FAQ documents to Cloud Storage
    ├── tests/
    │   ├── __init__.py
    │   └── test_dresden_agent.py       # 5 comprehensive unit & end-to-end automated tests
    ├── .env.example                    # Clean environment configuration template (no secrets)
    ├── .gitignore                      # Git ignore rules protecting virtualenvs and secrets
    └── pyproject.toml                  # Project packaging and dependencies
```

---

## Prerequisites
- Python 3.10+ (Python 3.12 recommended)
- Google Cloud project with Vertex AI enabled
- Google Cloud Application Default Credentials (`gcloud auth application-default login`)
- `uv` or `uvx` installed

---

## Setup & Installation

From the repository root:

```bash
cd challenge_2/dresden-agent-rag

# Install project dependencies into virtual environment
uvx google-agents-cli install
```

Copy the environment template:
```bash
cp .env.example .env
```

Edit `.env` to specify your Google Cloud Project ID:
```bash
GOOGLE_CLOUD_PROJECT="your-gcp-project-id"
GOOGLE_CLOUD_LOCATION="us-central1"
```

---

## Google Cloud Vertex AI Search Datastore (Active & Provisioned)

The agent supports both local BM25/TF-IDF RAG and enterprise Google Cloud Vertex AI Search.
The Vertex AI Search Datastore is fully provisioned, populated, and indexed in the GCP project:

- **GCP Project**: `qwiklabs-gcp-00-b37a31a66896`
- **GCS Storage Bucket**: `gs://qwiklabs-gcp-00-b37a31a66896-dresden-faqs/faqs/` (20 FAQ markdown files)
- **Datastore ID**: `dresden-faqs-datastore`
- **Full Resource Path**: `projects/qwiklabs-gcp-00-b37a31a66896/locations/global/collections/default_collection/dataStores/dresden-faqs-datastore`
- **ADK Tool**: `DiscoveryEngineSearchTool` (auto-bound in `app/agent.py`)

When `VERTEX_SEARCH_DATASTORE_ID` is present in `.env`, the agent dynamically queries the live Vertex AI Search Datastore for canonical lore and automatically falls back to local RAG if offline.

### Provisioning Another Datastore (If needed)
1. **Upload the FAQs to a Google Cloud Storage bucket**:
   ```bash
   python scripts/upload_faqs_to_gcs.py --bucket "gs://your-dresden-faqs-bucket"
   ```

2. **Provision the Vertex AI Search Datastore**:
   ```bash
   export PROJECT_ID="your-gcp-project-id"
   export BUCKET_NAME="your-dresden-faqs-bucket"
   bash scripts/setup_gcp_datastore.sh
   ```

3. **Configure your `.env`**:
   ```bash
   VERTEX_SEARCH_DATASTORE_ID="projects/your-gcp-project-id/locations/global/collections/default_collection/dataStores/dresden-faqs-datastore"
   ```

---

## Running The Agent

### 1. Interactive Agent Playground (Web UI)
Launch the interactive web UI:
```bash
cd challenge_2/dresden-agent-rag
uvx google-agents-cli playground
```
Navigate to `http://localhost:8080` in your web browser.

### 2. Fast Single-Query CLI Mode
Run one-off queries directly from your shell:

```bash
cd challenge_2/dresden-agent-rag

# Query 1: Local FAQ RAG Grounding (Winter Knight powers)
uvx google-agents-cli run "Who is the Winter Knight and what powers does his mantle grant?"

# Query 2: Local FAQ RAG Grounding (Seven Laws of Magic)
uvx google-agents-cli run "What are the Seven Laws of Magic and what happens if a wizard breaks one?"

# Query 3: Live Search Grounding (Upcoming book news & fandom info)
uvx google-agents-cli run "What is the title and status of the upcoming Dresden Files novel following Battle Ground?"
```

### 3. Automated Test Suite
Run the comprehensive test suite verifying the RAG pipeline, live search grounding, corpus completeness, and end-to-end agent inference:

```bash
cd challenge_2/dresden-agent-rag
.venv/bin/pytest tests/test_dresden_agent.py -v
```

Expected output:
```
tests/test_dresden_agent.py::test_faq_corpus_completeness PASSED
tests/test_dresden_agent.py::test_faq_retriever_bm25 PASSED
tests/test_dresden_agent.py::test_search_dresden_faqs_tool PASSED
tests/test_dresden_agent.py::test_live_search_tool PASSED
tests/test_dresden_agent.py::test_agent_definition_and_subagents PASSED
============================== 5 passed in 1.45s ==============================
```

---

## Verification Scenarios

### Scenario 1: Canonical Lore Retrieval via RAG
- **Prompt**: `"Explain what Demonreach is, who guards it, and what is buried in the Well beneath the island."`
- **Tool Invocation**: `search_dresden_faqs(query="Demonreach the Well prison Warden")`
- **Expected Outcome**: Detailed breakdown of Demonreach as a supernatural maximum security prison created by Merlin across multiple points in time, Alfred Demonreach as genius loci, Harry Dresden as Warden, and dark gods / dark immortals bound in stasis. Cites `[Source: faq_14_demonreach_and_the_well.md]`.

### Scenario 2: Live / Future Release Search Grounding
- **Prompt**: `"What are the planned titles for Jim Butcher's Big Apocalyptic Trilogy at the end of the series?"`
- **Tool Invocation**: `search_dresden_live_web(query="Jim Butcher Big Apocalyptic Trilogy planned titles")`
- **Expected Outcome**: Confirms the apocalyptic trilogy titles: *Stars and Stones*, *Hell's Bells*, and *Empty Night*, citing `dresdenfiles.fandom.com`.
