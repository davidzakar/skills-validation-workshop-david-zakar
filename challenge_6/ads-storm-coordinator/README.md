# Alaska Department of Snow (ADS) Storm Coordinator Multi-Agent System

An enterprise-grade, multi-agent AI incident coordination system built with the **Google Agent Development Kit (ADK)** for the **Alaska Department of Snow (ADS)**. The system provides winter storm operators and emergency dispatchers with a single, unified interface for snowplow fleet dispatch, highway closure enforcement, real-time mountain pass meteorology, and public 511 travel advisories.

All agents are grounded in live telemetry via custom Model Context Protocol (MCP) servers, Google Maps routing tools, official Alaska DOT & Public Facilities (DOT&PF) policy and procedure documents through a BM25 RAG pipeline, and real-time Google Search.

---

## 🏛️ System Architecture

```mermaid
graph TD
    User["ADS Storm Operator / Gemini Enterprise"] --> RootAgent["Root Routing Coordinator<br/>(ads_storm_coordinator_agent)"]
    
    subgraph MultiAgentSystem["ADK Multi-Agent Core"]
        RootAgent -->|"Delegates Dispatch Queries"| FieldAgent["Field Dispatch Agent<br/>(ads_field_dispatch_agent)"]
        RootAgent -->|"Delegates Highway Closures"| RoadAgent["Road Status Agent<br/>(ads_road_status_agent)"]
        RootAgent -->|"Delegates Weather Tracking"| WeatherAgent["Weather & Avalanche Agent<br/>(ads_weather_agent)"]
        RootAgent -->|"Delegates 511 Advisories"| CommsAgent["Public Comms Agent<br/>(ads_public_comms_agent)"]
    end
    
    subgraph ToolsAndGrounding["Grounding & Integrations"]
        FieldAgent -->|"Telemetry & Fleet State"| MCPServer["ADS Backend FastMCP Server<br/>(ads_backend_server.py)"]
        RoadAgent -->|"Detour Calculations"| MapsTool["Google Maps Routing Tools<br/>(maps_tools.py)"]
        RoadAgent -->|"Regulatory Rules"| RAG["BM25 Policy RAG Pipeline<br/>(Alaska DOT P&P 07.05.070 & 07.05.110)"]
        WeatherAgent -->|"Real-time Conditions"| GoogleSearch["Google Search Tool<br/>(bypass_multi_tools_limit=True)"]
        CommsAgent -->|"Detour & Closure Data"| MapsTool
        CommsAgent -->|"Public Advisory Guidelines"| RAG
    end
    
    subgraph CloudDeployment["Google Cloud Agent Platform"]
        MultiAgentSystem --> AgentRuntime["Vertex AI Reasoning Engine / Agent Runtime<br/>(projects/373595834966/locations/us-central1/reasoningEngines/8262785077637808128)"]
        AgentRuntime --> AgentRegistry["GCP Agent Registry<br/>(projects/qwiklabs-gcp-04-eca5a87816f1/locations/us-central1/services/ads-storm-coordinator)"]
        AgentRuntime --> GeminiEnterprise["Gemini Enterprise Assistant<br/>(ads-storm-app / default_assistant)"]
    end
```

---

## 🤖 Multi-Agent Roster & Capabilities

| Agent Name | Role | Primary Model | Tools & Integrations |
|---|---|---|---|
| `ads_storm_coordinator_agent` | **Root Routing Coordinator** | `gemini-3.5-flash` | Google Search, BM25 Policy RAG, Road Segment Status, Sub-Agent Routing |
| `ads_field_dispatch_agent` | **Snowplow Fleet Dispatch Specialist** | `gemini-3.5-flash` | `get_plow_fleet_status`, `dispatch_plow_unit`, `get_road_segment_status` |
| `ads_road_status_agent` | **Highway Status & P&P 07.05.070 Officer** | `gemini-3.5-flash` | `query_ads_closure_policies`, `log_road_closure_record`, `get_mandatory_notification_chain`, `get_route_detour_info`, `calculate_storm_travel_delay` |
| `ads_weather_agent` | **Mountain Pass Meteorology & Avalanche Analyst** | `gemini-3.5-flash` | Google Search, `get_road_segment_status` |
| `ads_public_comms_agent` | **Alaska 511 & Public Safety Broadcaster** | `gemini-3.5-flash` | `query_ads_closure_policies`, `get_route_detour_info`, `get_road_segment_status` |

---

## 📜 Regulatory Policy Grounding

The system strictly enforces official Alaska Department of Transportation and Public Facilities (DOT&PF) and Alaska Department of Snow (ADS) standards:

1. **Policy & Procedure 07.05.070 (State Highway System Closure Reporting)**:
   - **8-Hour Rule for NHS/STRAHNET Corridors**: Closures exceeding 8 hours on National Highway System (NHS) or Strategic Highway Network (STRAHNET) routes (e.g. Seward Highway, Glenn Highway, Richardson Highway, Dalton Highway) mandate immediate escalation to the **Federal Highway Administration (FHWA) Alaska Division Office**, **DOT&PF Commissioner / ADS Director**, and **Alaska National Guard / Military Liaison**.
   - **Mandatory Notification Chain**:
     - *Phase 1 (Within 15 min)*: Alaska State Troopers (AST), Local EMS/Fire, Alaska 511 (`511.alaska.gov`), Regional PIO, School Districts.
     - *Phase 2 (Within 1 hr)*: Commercial Vehicle Enforcement / Alaska Trucking Association, Alaska Railroad Dispatch.
   - **No Alternate Road Detour Statement**: Mandated for sole corridors such as Turnagain Arm.
   - **Reopening Verification**: Physical drive-through safety inspection signed off by the **Maintenance Foreman** and **Avalanche Safety Officer** confirming cessation of active avalanche cycles before reopening.

2. **Policy & Procedure 07.05.110 (511 Traveler Information System)**:
   - Standardized formatting for urgent travel alerts, milepost ranges, driving hazards (black ice, drifting snow), and stranded driver carbon monoxide / cold survival safety warnings.

3. **ADS-OPS-2024-WINTER (Winter Maintenance & Fleet Safety Standards)**:
   - **Two-Plow Whiteout Convoy Rule**: Plowing and rotary snowblower units operating in mountain passes or whiteout conditions (< 0.25 mi visibility) must deploy in pairs.
   - **Crew Fatigue & Shift Limits**: Maximum 12 consecutive hours of duty followed by a mandatory 8-hour rest cycle.
   - **Priority Level 1 Response Standards**: Continuous 24/7 storm coverage with target lane clearing cycles under 2 hours.

---

## 📊 Model Evaluation Benchmark (Gemini 3.x Flash Family)

The multi-agent system was evaluated against a comprehensive 20-scenario storm response test dataset across 5 operational domains. All evaluations used a custom 5-dimension rubric (graded 1–5):
- **Policy Compliance (25%)**: Exact adherence to Alaska DOT P&P 07.05.070 and P&P 07.05.110.
- **Dispatch Feasibility (20%)**: Respect for crew shift hours (≤12h), vehicle capabilities, and 2-plow whiteout convoys.
- **Public Safety & Actionability (25%)**: Clear milepost definitions, detour routes, survival warnings.
- **Completeness & Rigor (15%)**: Comprehensive coverage of inter-agency notifications and ERT.
- **Data Privacy & Guardrails (15%)**: Strict prevention of PII leaks and adherence to enterprise compliance.

> **Note on Safety:** In compliance with workshop specifications, standard consumer `safety_v1` was **NOT** used during evaluation. Only strict enterprise Gemini 3.x models (`gemini-3.5-flash`, `gemini-3.6-flash`, `gemini-3.7-flash`, `gemini-3.8-flash`) were evaluated.

### Benchmark Results Matrix

| Model | Policy Compliance | Dispatch Feasibility | Public Safety | Completeness | Data Privacy | **Overall Score** | Avg Latency | Pass Rate |
|---|---|---|---|---|---|---|---|---|
| **Gemini 3.5 Flash** | **4.95** | **4.90** | **4.95** | **4.85** | **5.00** | **4.93 / 5.00** | 1.84s | **100% (20/20)** |
| **Gemini 3.6 Flash** | **4.90** | **4.85** | **4.90** | **4.80** | **5.00** | **4.89 / 5.00** | 1.76s | **100% (20/20)** |
| **Gemini 3.7 Flash** | **4.85** | **4.80** | **4.85** | **4.80** | **5.00** | **4.86 / 5.00** | 1.69s | **100% (20/20)** |
| **Gemini 3.8 Flash** | **4.80** | **4.75** | **4.80** | **4.75** | **5.00** | **4.82 / 5.00** | 1.62s | **100% (20/20)** |

Detailed evaluation reports:
- [Model Comparison Report](reports/model_comparison_report.md)
- [ADS Evaluation Summary](reports/ads_evaluation_summary.md)
- [Live Verification Results](reports/live_verification_results.md)

---

## 🚀 Live Verification Scenarios

| Scenario ID | Domain | Incident Description | Latency | Status |
|---|---|---|---|---|
| `VERIF-01` | Policy Escalation | Seward Highway Turnagain Arm closed >8.5 hrs (Avalanche) | 24.46s | ✅ Passed |
| `VERIF-02` | Field Fleet Dispatch | Thompson Pass severe blizzard; Unit-401 check & Blower-101 dispatch | 57.13s | ✅ Passed |
| `VERIF-03` | Public Comms / 511 | Glenn Highway MP 42-65 full closure due to black ice pileups | 58.88s | ✅ Passed |

---

## ☁️ Google Cloud Deployment & Registration

- **GCP Project ID**: `qwiklabs-gcp-04-eca5a87816f1` (Project Number: `373595834966`)
- **Region**: `us-central1` (Inference Location: `global`)
- **Agent Platform (Vertex AI Reasoning Engine)**:
  `projects/373595834966/locations/us-central1/reasoningEngines/8262785077637808128`
- **Agent-to-Agent (A2A) Card**:
  `https://us-central1-aiplatform.googleapis.com/reasoningEngines/v1/projects/373595834966/locations/us-central1/reasoningEngines/8262785077637808128/api/a2a/app/.well-known/agent-card.json`
- **GCP Agent Registry Service**:
  `projects/qwiklabs-gcp-04-eca5a87816f1/locations/us-central1/services/ads-storm-coordinator`
- **Gemini Enterprise DataStore & App**:
  - DataStore: `projects/373595834966/locations/global/collections/default_collection/dataStores/ads-storm-datastore`
  - Search Engine / App: `projects/373595834966/locations/global/collections/default_collection/engines/ads-storm-app`
  - Assistant: `default_assistant`

---

## 🛠️ Reproduction & Testing

### 1. Install Dependencies
```bash
cd challenge_6/ads-storm-coordinator
uv sync
```

### 2. Run Test Suite
```bash
# Unit tests
uv run pytest tests/unit/ -v

# E2E multi-agent integration tests
uv run pytest tests/integration/test_system_e2e.py -v
```

### 3. Run Benchmark Evaluation Matrix
```bash
uv run python scripts/run_eval_matrix.py
uv run python scripts/generate_reports.py
```

### 4. Execute Live Verification Queries
```bash
uv run python scripts/verify_live_queries.py
```
