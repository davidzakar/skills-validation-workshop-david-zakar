# Challenge 5: Gemini Enterprise & Agent Platform Deployment

This project demonstrates creating a Google Agent Development Kit (ADK) enterprise assistant agent, deploying it to **Google Cloud Agent Platform (Reasoning Engine)**, registering it with **GCP Agent Registry / Gemini Enterprise**, and verifying end-to-end natural language execution against the deployed remote endpoint.

---

## 🎯 Architecture & Features

The `enterprise_helper_agent` provides interactive enterprise support tools built on `gemini-2.5-flash`:

- **`lookup_office_info(city)`**: Retrieves office address, timezone, and local facility contacts (San Francisco, New York, London, Tokyo).
- **`get_it_support_contact(category)`**: Directs users to support portals, Slack channels, and contact details for VPN, Password, Hardware, or Software issues.
- **`search_company_policy(topic)`**: Returns company guidelines on Expense Limits, Remote Work, PTO, and Security Compliance.
- **`get_system_status(service_name)`**: Checks real-time operational status for core corporate systems (VPN, Email, Slack, Jira, GitHub).

---

## 🏗️ Project Structure

```
challenge_5/gemini-enterprise-agent/
├── app/
│   ├── agent.py                        # Main ADK agent definition & custom tools
│   ├── fast_api_app.py                 # FastAPI server wrapper
│   └── app_utils/
│       ├── reasoning_engine_adapter.py # Vertex AI Reasoning Engine adapter
│       └── adk_app.py                  # ADK App wrapper
├── deployment/
│   └── deploy_reasoning_engine.py      # Automated Reasoning Engine deployment script
├── tests/
│   ├── unit/test_agent.py              # Unit tests for tools & agent routing
│   └── integration/test_agent.py       # Integration tests against runner
├── pyproject.toml                      # Project metadata & dependencies
└── deployment_metadata.json            # Deployment target & URI tracking
```

---

## 🚀 Deployment Details

- **GCP Project ID**: `qwiklabs-gcp-00-b37a31a66896` (Project Number: `46844981605`)
- **Region**: `us-central1`
- **Reasoning Engine Resource ID**:
  `projects/46844981605/locations/us-central1/reasoningEngines/358334412904988672`
- **Agent OpenAPI / Agent Card URL**:
  `https://us-central1-aiplatform.googleapis.com/reasoningEngines/v1/projects/46844981605/locations/us-central1/reasoningEngines/358334412904988672/api/a2a/app/.well-known/agent-card.json`

---

## 💼 Gemini Enterprise & Agent Registry Registration

The deployed agent was registered with the GCP Agent Registry catalog for Gemini Enterprise integration:

- **Discovery Engine DataStore**: `projects/46844981605/locations/global/collections/default_collection/dataStores/enterprise-helper-datastore`
- **Discovery Engine App/Engine**: `projects/46844981605/locations/global/collections/default_collection/engines/enterprise-helper-app`
- **Gemini Enterprise Assistant**: `projects/46844981605/locations/global/collections/default_collection/engines/enterprise-helper-app/assistants/default_assistant`
- **Agent Registry Service**: `projects/qwiklabs-gcp-00-b37a31a66896/locations/us-central1/services/enterprise-helper-agent`
- **Agent Registry Resource**: `projects/46844981605/locations/us-central1/agents/agentregistry-00000000-0000-0000-da32-94b56ec00f23`

---

## 🧪 Testing & Verification

### 1. Unit & Integration Tests

Run unit tests locally using `pytest`:

```bash
uv run pytest tests/unit/ -v
```

Output:
```
tests/unit/test_agent.py::test_lookup_office_info_found PASSED
tests/unit/test_agent.py::test_lookup_office_info_not_found PASSED
tests/unit/test_agent.py::test_get_it_support_contact PASSED
tests/unit/test_agent.py::test_search_company_policy PASSED
tests/unit/test_agent.py::test_get_system_status PASSED
tests/unit/test_agent.py::test_agent_initialization PASSED
```

Run integration test:

```bash
GOOGLE_GENAI_USE_ENTERPRISE=true uv run pytest tests/integration/ -v
```

### 2. Live Deployed Agent Verification

The agent deployed to Reasoning Engine was queried using `agents-cli run`:

#### Query 1: Office Location Lookup
```bash
agents-cli run --mode adk \
  --url https://us-central1-aiplatform.googleapis.com/v1beta1/projects/46844981605/locations/us-central1/reasoningEngines/358334412904988672 \
  "Where is the San Francisco office located?"
```
**Response**:
> The San Francisco office is located at **100 Market St, San Francisco, CA 94105**.
> Timezone: PST, Contact: `sf-office@enterprise.example.com`.

#### Query 2: Policy Information Lookup
```bash
agents-cli run --mode adk \
  --url https://us-central1-aiplatform.googleapis.com/v1beta1/projects/46844981605/locations/us-central1/reasoningEngines/358334412904988672 \
  "What is the daily meal expense limit for business travel?"
```
**Response**:
> The daily meal expense limit for business travel is **$75 per day**. Please note that alcohol is not reimbursable.

#### Query 3: IT Support Contact
```bash
agents-cli run --mode adk \
  --url https://us-central1-aiplatform.googleapis.com/v1beta1/projects/46844981605/locations/us-central1/reasoningEngines/358334412904988672 \
  "Who should I contact for VPN support?"
```
**Response**:
> For VPN support, you can visit the portal at **https://vpn.enterprise.example.com** or reach out via Slack at **#it-vpn-help**.

---

## 🛠️ Reproduction & CLI Commands

1. **Install dependencies**:
   ```bash
   agents-cli install
   ```
2. **Deploy to Agent Runtime**:
   ```bash
   agents-cli deploy
   ```
3. **Register with Agent Registry**:
   ```bash
   gcloud agent-registry services create enterprise-helper-agent \
     --project=qwiklabs-gcp-00-b37a31a66896 \
     --location=us-central1 \
     --display-name="Enterprise Helper Agent" \
     --description="Enterprise IT and Policy Helper Agent" \
     --uri="https://us-central1-aiplatform.googleapis.com/reasoningEngines/v1/projects/46844981605/locations/us-central1/reasoningEngines/358334412904988672/api/a2a/app"
   ```
