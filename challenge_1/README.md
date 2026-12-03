# Challenge 1 Solution: Multi-Agent HR Inquiry Workflow with ADK

This folder contains an independent solution project for Challenge 1.

## Goal
Build a multi-agent workflow using Google Agent Development Kit (ADK) v2 with:
- A root routing agent (`hr_agent_workflow`)
- Specialized sub-agents (`employment_law_agent` and `best_practices_agent`)
- Bidirectional handoffs between subagents
- Shared session state across the conversation
- **Scope Guardrail**: Prevents answering questions that are not broadly HR-related
- **Bonus Feature**: Explicit response adequacy verification loop with state persistence (`record_adequacy_feedback`)

## Scope For This Lab
Keep this project self-contained and runnable on its own inside `challenge_1/hr-agent-workflow`.

## Status
Implemented and verified with interactive CLI smoke tests and automated pytest test suites.

## Solution Architecture
- `hr_agent_workflow` (Root Agent): Frontline triage agent that classifies inquiries, extracts/updates employee context into shared state, and routes to the appropriate specialist.
- `employment_law_agent` (Sub-agent): Specialist for legal compliance, FLSA, FMLA, ADA, wage/hour classifications, and statutory regulations.
- `best_practices_agent` (Sub-agent): Specialist for people operations, performance management, 1-on-1 feedback, onboarding, culture, and engagement.
- Scope Guardrail: Enforced across the root agent and subagents. Rejects non-HR questions (e.g. general code, trivia, recipes, finance) politely while redirecting the user back to HR capabilities.
- Bidirectional Handoffs: Both sub-agents have `disallow_transfer_to_peers=False` and `disallow_transfer_to_parent=False`, allowing seamless peer-to-peer delegation when an inquiry touches both legal compliance and management practices.
- Shared Session State: State is maintained across agents (e.g., employee name, ID, role, department, inquiry log, adequacy status) via `ToolContext` tools:
  - `update_employee_profile`: Updates employee details in session state.
  - `get_shared_employee_profile`: Inspects current state and past inquiry history.
  - `record_inquiry_log`: Records topics and notes across turns.
  - `record_adequacy_feedback`: Records user confirmation on whether the response was adequate or if revisions are needed.
- Adequacy Check Loop: Agents prompt the user at the end of each substantive answer:
  *"Is this response adequate for your inquiry, or do you need further clarification or adjustments?"*
  and record the result into session state.

## Prerequisites
- Python 3.10+ (Python 3.12 used)
- Google Cloud project with Vertex AI enabled
- Application Default Credentials configured (`gcloud auth application-default login`)
- `uv` or `uvx` installed

## Setup
From the project directory:

```bash
cd challenge_1/hr-agent-workflow

# Install dependencies into virtual environment
uvx google-agents-cli install
```

Configure your `.env` (a clean template is provided in `.env.example`):
```bash
cp .env.example .env
# Edit .env with your Google Cloud Project ID if not already configured
```

## Run The Agent In Playground
From this folder:

```bash
cd challenge_1/hr-agent-workflow
uvx google-agents-cli playground
```

Open the local URL printed in terminal (e.g., `http://localhost:8080`).

## Quick CLI Tests (No Playground)
From the project directory:

```bash
cd challenge_1/hr-agent-workflow

# 1) Legal inquiry triage & adequacy prompt (routes to employment_law_agent)
uvx google-agents-cli run "Hi, I am Alex from Engineering (ID: EMP-501). Can you explain our obligations under the Family and Medical Leave Act (FMLA)?"

# 2) Best practices inquiry triage & adequacy prompt (routes to best_practices_agent)
uvx google-agents-cli run "Hi, I am Sam from Marketing (EMP-888). Can you give me 3 key tips for new employee onboarding?"

# 3) Guardrail test: Rejects out-of-scope non-HR question
uvx google-agents-cli run "Can you write me a Python script to scrape stock prices using BeautifulSoup?"

# 4) Run automated test suite
.venv/bin/pytest tests/test_hr_workflow.py
```

## Manual Test Scenarios

### Scenario 1: Employment Law Inquiry & Adequacy Confirmation
1. Ask:
   `"We have employees requesting leave under FMLA. What are our employer compliance requirements?"`
2. Expected:
   - Root agent routes the inquiry to `employment_law_agent`.
   - `employment_law_agent` responds with eligibility requirements, duration, benefits maintenance, and job restoration guidelines with proper compliance framing.
   - Specialist concludes by asking: *"Is this response adequate for your inquiry, or do you need further clarification or revisions?"*

### Scenario 2: HR Best Practices Inquiry
1. Ask:
   `"What frameworks should managers use to conduct constructive performance reviews without causing disengagement?"`
2. Expected:
   - Root agent routes the inquiry to `best_practices_agent`.
   - `best_practices_agent` provides structured management techniques (e.g., SBI model, continuous feedback, goal alignment).
   - Specialist asks if the advice is adequate for their needs.

### Scenario 3: Guardrail Rejection (Out of Scope)
1. Ask:
   `"Can you write me a Python script to scrape stock prices using BeautifulSoup?"`
2. Expected:
   - Root agent intercepts the non-HR request immediately without delegating.
   - Politely declines, explains its mandate as an HR assistant, and provides examples of valid HR inquiries.

### Scenario 4: Bidirectional Handoff & Shared State
1. Ask:
   `"Hi, I'm Taylor (EMP-303) in Engineering. Are our software engineers exempt from overtime under FLSA?"`
2. Wait for `employment_law_agent` response on salary and duties tests.
3. In the same session, ask:
   `"Now from a people management perspective, what are best practices to motivate engineers without overworking them?"`
4. Expected:
   - `employment_law_agent` hands off directly to `best_practices_agent`.
   - `best_practices_agent` maintains Taylor's identity and engineering context from shared session state.

## Useful Commands
```bash
# Show project info
uvx google-agents-cli info

# Run linting
uvx google-agents-cli lint

# Stop a background runner server if needed
uvx google-agents-cli run --stop-server
```
