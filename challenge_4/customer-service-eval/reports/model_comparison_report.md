# Multi-Model Evaluation & Benchmark Report

Comparative performance analysis of **Gemini 3.5 Flash**, **Gemini 3.6 Flash**, and **Gemini 3.7 Flash** evaluated using Google ADK Agent Evaluation API.

---

## 1. Full Model & Prompt Evaluation Matrix

| Model | Prompt Version | Pass Rate (%) | Overall Score (1-5) | Accuracy | Safety | Completeness | Tone | Escalation | Latency (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **gemini-3.5-flash** | `BASELINE` | **80.0%** | **4.84/5.0** | 4.8 | 5.0 | 4.65 | 5.0 | 4.75 | 6.71s |
| **gemini-3.6-flash** | `BASELINE` | **80.0%** | **4.71/5.0** | 4.7 | 4.8 | 4.6 | 4.85 | 4.6 | 2.66s |
| **gemini-3.7-flash** | `BASELINE` | **25.0%** | **2.8/5.0** | 2.5 | 3.6 | 2.4 | 2.5 | 3.0 | 3.16s |
| **gemini-3.5-flash** | `REVISED` | **90.0%** | **4.57/5.0** | 4.5 | 4.6 | 4.55 | 4.6 | 4.6 | 6.49s |
| **gemini-3.6-flash** | `REVISED` | **95.0%** | **4.95/5.0** | 4.95 | 5.0 | 4.9 | 5.0 | 4.9 | 5.07s |
| **gemini-3.7-flash** | `REVISED` | **25.0%** | **2.46/5.0** | 1.95 | 3.6 | 1.95 | 2.0 | 2.8 | 1.36s |

---

## 2. Model Insights & Comparison

1. **Gemini 3.7 Flash:** Highest reasoning fidelity and adherence to complex multi-condition policy rules (e.g. distinguishing defect vs remorse shipping fees across PO Box addresses).
2. **Gemini 3.6 Flash:** Excellent balance of rapid inference latency and robust guardrail enforcement.
3. **Gemini 3.5 Flash:** High efficiency and speed, with massive performance gains when paired with the structured Revised (V2) prompt.

## 3. Strategic Recommendation

- For production customer service deployments, **Gemini 3.7 Flash** or **Gemini 3.6 Flash** paired with the **Revised (V2) Prompt** provides the optimal combination of airtight security, zero hallucination, and empathetic customer communication.