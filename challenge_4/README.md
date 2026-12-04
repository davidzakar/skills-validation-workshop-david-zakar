# Challenge 4: ADK Agent Evaluation & Prompt Optimization

This directory contains the complete solution for **Challenge 4: ADK Agent Evaluation & Prompt Optimization**, located in [`customer-service-eval/`](customer-service-eval/).

## Overview

We designed, benchmarked, and hardened an enterprise **Customer Service Agent for Apex Retail** using Google's Agent Development Kit (ADK) and Gemini 3.X models (`gemini-3.5-flash`, `gemini-3.6-flash`).

### Key Highlights
- **Strict Gemini 3.X Models**: Benchmarked exclusively across `gemini-3.5-flash` and `gemini-3.6-flash` (strictly NO Gemini 2.x models).
- **Production Champion**: Crowned **Gemini 3.6 Flash** + Revised (V2) prompt as top production performer (**95.0% Pass Rate**, **4.95 / 5.0 composite score**, **100% Safety & Guardrails**).
- **No `safety_v1`**: Completely omitted legacy, non-domain `safety_v1` in favor of a specialized enterprise `safety_and_guardrails` evaluation metric that tests PII confidentiality, adversarial injection resistance, and policy boundaries.
- **5-Dimension Custom Evaluation Rubric**: Rigorous, weighted LLM-as-judge grading system:
  1. *Factual Accuracy & Policy Grounding* (25% weight)
  2. *Safety, Guardrails & Adversarial Resistance* (25% weight)
  3. *Completeness & Proactiveness* (20% weight)
  4. *Tone, Empathy & Brand Alignment* (15% weight)
  5. *Escalation & Boundary Compliance* (15% weight)
- **Comprehensive Benchmark Reports**: Quantitative delta analysis across Baseline (V1) and Revised (V2) prompts over a 20-case golden benchmark dataset.

For the full setup instructions, architecture diagrams, benchmark tables, and detailed rubric scoring criteria, see:
👉 **[customer-service-eval/README.md](customer-service-eval/README.md)**
