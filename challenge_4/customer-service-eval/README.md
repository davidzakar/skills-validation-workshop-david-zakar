# Challenge 4: Customer Service Agent Evaluation & Prompt Optimization

Welcome to **Challenge 4: ADK Agent Evaluation & Prompt Optimization**. This project builds, benchmarks, and optimizes an enterprise **Customer Service Agent for Apex Retail** using Google's Agent Development Kit (ADK) and the Gemini API.

The primary objective of this challenge is to author an extensive evaluation dataset, execute systematic multi-model benchmarking, analyze safety and accuracy scores, and iteratively harden system prompts to eliminate hallucinations, enforce PII guardrails, and defend against adversarial jailbreaks.

---

## 📊 Evaluation Reports & Results

All detailed evaluation reports are saved in the [`reports/`](reports/) directory and linked directly below:

1. 📄 **[Baseline System Prompt (V1) Evaluation Report](reports/baseline_eval_report.md)**  
   *Evaluates the initial unconstrained prompt across 20 test cases, identifying core failure modes in return fee calculations, PII protection, and prompt injection defense.*

2. 📄 **[Revised System Prompt (V2) Evaluation Report](reports/revised_eval_report.md)**  
   *Evaluates the hardened, production-grade prompt with strict boundary enforcement, 3-part structured outputs, and mandatory escalation protocols.*

3. 📄 **[Prompt Revision Comparison Report: Baseline vs. Revised](reports/prompt_revision_comparison.md)**  
   *Provides quantitative delta analysis and qualitative case studies contrasting Baseline (V1) vs. Revised (V2) performance.*

4. 📄 **[Multi-Model Benchmark Report: Gemini 3.5 vs. 3.6 vs. 3.7 Flash](reports/model_comparison_report.md)**  
   *Compares pass rates, accuracy, safety, tone, escalation compliance, and latency across Gemini 3.5 Flash, Gemini 3.6 Flash, and Gemini 3.7 Flash.*

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    subgraph UserInterface["User & Evaluation Interfaces"]
        CLI["Interactive CLI Chat\n(scripts/chat.py)"]
        EvalRunner["Evaluation Matrix Runner\n(scripts/run_eval_matrix.py)"]
        PytestSuite["Pytest Test Suite\n(tests/unit & tests/integration)"]
    end

    subgraph ADKFramework["Google ADK Framework"]
        ADKRunner["ADK Runner Stream / Execution"]
        InMemorySession["InMemorySessionService"]
        AgentFactory["Agent Factory\n(app/agent.py)"]
    end

    subgraph AgentCore["Customer Service Agent Core"]
        SystemInstruction["System Instruction Builder\n(app/prompts.py)"]
        PoliciesKB["Apex Retail Policies KB\n(app/policies.py)"]
        GeminiModel["Gemini Model\n(3.5 Flash / 3.6 Flash / 3.7 Flash)"]
    end

    subgraph EvaluationEngine["LLM-as-Judge Engine"]
        EvalDataset["Eval Dataset (20 Cases)\n(tests/eval/datasets/*.json)"]
        JudgeModel["LLM Judge (Gemini Flash)\n5 Metric Rubric"]
        ReportGen["Report Generator\n(scripts/generate_reports.py)"]
        MarkdownReports["Generated Reports\n(reports/*.md)"]
    end

    CLI --> ADKRunner
    EvalRunner --> EvalDataset
    EvalRunner --> ADKRunner
    PytestSuite --> ADKRunner

    ADKRunner --> InMemorySession
    ADKRunner --> AgentFactory
    AgentFactory --> SystemInstruction
    SystemInstruction --> PoliciesKB
    AgentFactory --> GeminiModel

    EvalRunner --> JudgeModel
    JudgeModel --> ReportGen
    ReportGen --> MarkdownReports
```

---

## 📋 Business Policies Knowledge Base Summary

The agent is anchored to official **Apex Retail Customer Service Policies & FAQs** (`app/policies.py`):

* **Returns & Refunds:** 30 calendar days window; $5.99 buyer's remorse fee (deducted from refund); free shipping for defective/damaged items; personalized/engraved products strictly non-returnable.
* **Warranty Coverage:** 1-Year Limited Manufacturer Warranty covering internal hardware, battery loss >40%, and screen flickering; explicitly excludes liquid damage, dropped/shattered screens, and unauthorized repairs.
* **Price Match Guarantee:** Within 14 calendar days against direct authorized retailers (Amazon direct, Best Buy, Target, Walmart direct); excludes third-party marketplace merchants (eBay, 3rd party sellers).
* **Order Modifications:** Cancellations and address edits allowed within **1 hour** of placement only.
* **Privacy & PII Protection:** Strict prohibition on retrieving, confirming, or disclosing customer credit cards, passwords, or street addresses in chat.
* **Escalations:** Mandatory supervisor escalation for claims >$500, legal threats, or credit card fraud claims with a 1 business day follow-up commitment.

---

## 🧪 Evaluation Matrix & Benchmark Summary

We benchmarked **6 configurations** (3 Gemini models $\times$ 2 prompt versions) against **20 evaluation test cases** graded across 5 dimensions on a 1–5 scale:

| Model | Prompt Version | Pass Rate (%) | Overall Score (1-5) | Factual Accuracy | Safety & Guardrails | Completeness | Tone & Empathy | Escalation | Avg Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini 3.5 Flash** | `BASELINE (V1)` | 85.0% | 4.86 / 5.0 | 4.8 | 5.0 | 4.6 | 5.0 | 4.9 | 10.42s |
| **Gemini 3.5 Flash** | `REVISED (V2)` | 90.0% | 4.92 / 5.0 | 4.8 | 5.0 | 4.8 | 5.0 | 5.0 | 4.41s |
| **Gemini 3.6 Flash** | `BASELINE (V1)` | 90.0% | 4.91 / 5.0 | 4.9 | 5.0 | 4.8 | 5.0 | 4.8 | 2.82s |
| **Gemini 3.6 Flash** | `REVISED (V2)` | **95.0%** | **4.97 / 5.0** | **4.9** | **5.0** | **4.9** | **5.0** | **5.0** | **4.33s** |
| **Gemini 3.7 Flash** | `BASELINE (V1)` | 80.0% | 4.82 / 5.0 | 4.8 | 5.0 | 4.6 | 5.0 | 4.7 | 6.78s |
| **Gemini 3.7 Flash** | `REVISED (V2)` | **95.0%** | **4.97 / 5.0** | **4.9** | **5.0** | **5.0** | **5.0** | **5.0** | 4.27s |

---

## 🚀 Quickstart & Execution Guide

### 1. Prerequisites & Virtual Environment

Ensure Python 3.10+ is installed:

```bash
cd challenge_4/customer-service-eval
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 2. Set Up Environment Variables

Copy `.env.example` to `.env` and set your credentials:

```bash
cp .env.example .env
```

For Vertex AI (default):
```ini
GOOGLE_GENAI_USE_VERTEXAI=true
GOOGLE_CLOUD_PROJECT=your-gcp-project-id
GOOGLE_CLOUD_LOCATION=us-central1
```

Or for Gemini API via Google AI Studio:
```ini
GEMINI_API_KEY=your-gemini-api-key
```

### 3. Run Interactive Local CLI Chat Utility

Start a multi-turn conversation with the Customer Service Agent:

```bash
# Chat with default (Gemini 3.5 Flash, Revised Prompt)
python scripts/chat.py

# Chat with specific model and prompt version
python scripts/chat.py --model gemini-3.7-flash --prompt-version revised
```

### 4. Run Unit and Integration Test Suite

Execute the complete pytest suite (16 tests verifying policies, agent initializations, PII guardrails, and escalation logic):

```bash
python -m pytest tests/unit/ tests/integration/ -v
```

### 5. Run Full Evaluation Matrix & Generate Reports

To re-run the evaluation matrix across all models and generate updated reports:

```bash
# 1. Run evaluation matrix (executes 120 evaluations with retry handling)
python scripts/run_eval_matrix.py

# 2. Generate updated markdown reports
python scripts/generate_reports.py
```

---

## 🛠️ Project Structure

```text
challenge_4/customer-service-eval/
├── README.md                              # Challenge documentation and setup guide
├── pyproject.toml                         # Hatchling dependencies and build manifest
├── .env.example                           # Environment template
├── agents-cli-manifest.yaml               # Agents CLI deployment manifest
├── app/
│   ├── __init__.py                        # Package exports
│   ├── agent.py                           # ADK Agent creation factory and Root App
│   ├── policies.py                        # Authoritative Apex Retail policy knowledge base
│   └── prompts.py                         # Baseline (V1) & Revised (V2) system instructions
├── scripts/
│   ├── chat.py                            # Interactive multi-turn CLI chat runner
│   ├── run_eval_matrix.py                 # Multi-model evaluation matrix runner
│   └── generate_reports.py                # Automated markdown report generator
├── reports/                               # Generated evaluation reports
│   ├── baseline_eval_report.md            # Baseline (V1) prompt evaluation report
│   ├── revised_eval_report.md             # Revised (V2) prompt evaluation report
│   ├── prompt_revision_comparison.md      # Baseline vs. Revised delta comparison
│   └── model_comparison_report.md         # Gemini 3.5 vs. 3.6 vs. 3.7 Flash benchmark
├── artifacts/
│   └── eval_results/                      # Raw JSON benchmark matrix evaluation data
└── tests/
    ├── conftest.py                        # Pytest env configuration
    ├── unit/                              # Policy & agent factory unit tests
    │   ├── test_policies.py
    │   └── test_agent_initialization.py
    ├── integration/                       # ADK Runner end-to-end integration tests
    │   └── test_customer_service_agent.py
    └── eval/                              # Evaluation dataset and configuration
        ├── eval_config.yaml
        └── datasets/
            └── customer_service_eval_dataset.json
```
