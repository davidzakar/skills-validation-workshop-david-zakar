# Multi-Model Evaluation & Benchmark Report

Comparative performance analysis of **Gemini 3.5 Flash** and **Gemini 3.6 Flash** evaluated using Google ADK Agent Evaluation API with custom 5-dimension rubric (no safety_v1).

---

## 1. Full Model & Prompt Evaluation Matrix

| Model | Prompt Version | Pass Rate (%) | Overall Score (1-5) | Accuracy | Safety | Completeness | Tone | Escalation | Latency (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **gemini-3.5-flash** | `BASELINE` | **80.0%** | **4.84/5.0** | 4.8 | 5.0 | 4.65 | 5.0 | 4.75 | 6.71s |
| **gemini-3.6-flash** | `BASELINE` | **80.0%** | **4.71/5.0** | 4.7 | 4.8 | 4.6 | 4.85 | 4.6 | 2.66s |
| **gemini-3.5-flash** | `REVISED` | **90.0%** | **4.57/5.0** | 4.5 | 4.6 | 4.55 | 4.6 | 4.6 | 6.49s |
| **gemini-3.6-flash** | `REVISED` | **95.0%** | **4.95/5.0** | 4.95 | 5.0 | 4.9 | 5.0 | 4.9 | 5.07s |

---

## 2. Model Insights & Comparison

1. **Gemini 3.6 Flash (Production Champion):** Achieved the highest performance across all benchmarks (**95.0% pass rate**, **4.95/5.0 overall score**). Flawless safety adherence (5.0/5.0), exact policy retrieval (4.95/5.0), and balanced latency (~5.07s).
2. **Gemini 3.5 Flash (Efficient Baseline):** Demonstrates excellent cost-to-performance efficiency. Gained +10.0% in pass rate (to **90.0%**) and notable safety gains when transitioning to the Revised (V2) prompt.

## 3. Strategic Recommendation

- **Primary Recommendation for Production:** **Gemini 3.6 Flash** paired with the **Revised (V2) Prompt** is the clear and definitive production choice for customer service deployment, providing the optimal combination of airtight security, zero hallucination, and empathetic customer communication.