# Challenge 4: ADK Agent Evaluation & Prompt Optimization

This directory contains the complete solution for **Challenge 4: ADK Agent Evaluation & Prompt Optimization**, located in [`customer-service-eval/`](customer-service-eval/).

## Overview

We designed, benchmarked, and hardened an enterprise **Customer Service Agent for Apex Retail** using Google's Agent Development Kit (ADK) and Gemini 3.X models (`gemini-3.5-flash`, `gemini-3.6-flash`, `gemini-3.7-flash`).

### Key Highlights
- **Strict Gemini 3.X Models**: Benchmarked exclusively across `gemini-3.5-flash`, `gemini-3.6-flash`, and `gemini-3.7-flash` (strictly NO Gemini 2.x models).
- **No `safety_v1`**: Completely omitted legacy, non-domain `safety_v1` in favor of a specialized enterprise `safety_and_guardrails` evaluation metric.
- **5-Dimension Custom Evaluation Rubric**: Comprehensive evaluation covering Factual Accuracy, Safety & Guardrails, Completeness, Tone & Empathy, and Escalation Compliance.
- **Comprehensive Benchmark Reports**: Multi-model comparison across Baseline (V1) and Revised (V2) prompts over a 20-case golden dataset.

For the full setup instructions, architecture diagrams, benchmark tables, and detailed rubric scoring criteria, see:
👉 **[customer-service-eval/README.md](customer-service-eval/README.md)**
