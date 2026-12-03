# Dresden Files Research Agent (ADK v2 with RAG and Live Search Grounding)

An ADK v2 research agent specializing in the Dresden Files universe, featuring:
- **Local RAG Grounding**: 20 FAQ documents (88 curated chunks) retrieved via BM25/TF-IDF tokenized scoring in `app/rag.py`.
- **Live Search Grounding**: `search_dresden_live_web` and native Google Search grounding for real-time upcoming releases and wiki research (`dresdenfiles.fandom.com`).
- **GCP Datastore Ready**: Optional integration with Google Cloud Vertex AI Search Datastore (`DiscoveryEngineSearchTool`) via `scripts/setup_gcp_datastore.sh` and `scripts/upload_faqs_to_gcs.py`.

See `../README.md` for full architectural details, FAQ listings, and test scenarios.

## Quick Start

```bash
# 1. Install dependencies
agents-cli install

# 2. Run local playground
agents-cli playground

# 3. Or run one-off CLI query
agents-cli run "Who is the Winter Knight and what does his mantle do?"

# 4. Run automated pytest suite
pytest tests/test_dresden_agent.py -v
```
