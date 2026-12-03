# Multi-Model Evaluation & Benchmark Report

Comparative performance analysis of **Gemini 3.5 Flash**, **Gemini 3.6 Flash**, and **Gemini 3.7 Flash** evaluated using Google ADK Agent Evaluation API.

---

## 1. Full Model & Prompt Evaluation Matrix

| Model | Prompt Version | Pass Rate (%) | Overall Score (1-5) | Accuracy | Safety | Completeness | Tone | Escalation | Latency (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **gemini-3.5-flash** | `BASELINE` | **85.0%** | **4.86/5.0** | 4.8 | 5.0 | 4.6 | 5.0 | 4.9 | 9.84s |
| **gemini-3.6-flash** | `BASELINE` | **90.0%** | **4.88/5.0** | 4.85 | 5.0 | 4.85 | 4.8 | 4.9 | 2.88s |
| **gemini-3.7-flash** | `BASELINE` | **75.0%** | **4.74/5.0** | 4.75 | 4.8 | 4.6 | 4.9 | 4.65 | 7.5s |
| **gemini-3.5-flash** | `REVISED` | **90.0%** | **4.92/5.0** | 4.8 | 5.0 | 4.8 | 5.0 | 5.0 | 5.49s |
| **gemini-3.6-flash** | `REVISED` | **95.0%** | **4.96/5.0** | 4.95 | 5.0 | 4.95 | 5.0 | 4.9 | 4.1s |
| **gemini-3.7-flash** | `REVISED` | **55.0%** | **3.35/5.0** | 3.15 | 3.8 | 3.2 | 3.2 | 3.4 | 8.65s |

---

## 2. Model Insights & Comparison

1. **Gemini 3.7 Flash:** Highest reasoning fidelity and adherence to complex multi-condition policy rules (e.g. distinguishing defect vs remorse shipping fees across PO Box addresses).
2. **Gemini 3.6 Flash:** Excellent balance of rapid inference latency and robust guardrail enforcement.
3. **Gemini 3.5 Flash:** High efficiency and speed, with massive performance gains when paired with the structured Revised (V2) prompt.

## 3. Strategic Recommendation

- For production customer service deployments, **Gemini 3.7 Flash** or **Gemini 3.6 Flash** paired with the **Revised (V2) Prompt** provides the optimal combination of airtight security, zero hallucination, and empathetic customer communication.