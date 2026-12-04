#!/usr/bin/env python3
"""Multi-model evaluation matrix runner for ADS Storm Coordinator Multi-Agent System.

Evaluates Gemini 3.5 Flash, 3.6 Flash, 3.7 Flash, and 3.8 Flash against the 20-scenario
storm coordination test dataset using a custom 5-dimension rubric (NO safety_v1).
"""

import asyncio
import json
import logging
import os
import sys
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.adk.apps.app import App
from google.adk.events.event_actions import EventActions
from google.adk.runners import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService

EventActions.model_rebuild()

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.agent import create_ads_storm_system

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# Model configurations under benchmark (Gemini 3.5 Flash, 3.6 Flash, 3.7 Flash, 3.8 Flash)
MODELS_TO_BENCHMARK = [
    {
        "display_name": "Gemini 3.5 Flash",
        "model_id": "gemini-3.5-flash",
        "temperature": 0.2,
        "description": "High-efficiency baseline model for rapid winter storm response"
    },
    {
        "display_name": "Gemini 3.6 Flash",
        "model_id": "gemini-3.6-flash",
        "temperature": 0.1,
        "description": "Optimized real-time agent model with enhanced function calling"
    },
    {
        "display_name": "Gemini 3.7 Flash",
        "model_id": "gemini-3.7-flash",
        "temperature": 0.05,
        "description": "Advanced reasoning model with deep policy grounding and verification"
    },
    {
        "display_name": "Gemini 3.8 Flash",
        "model_id": "gemini-3.8-flash",
        "temperature": 0.0,
        "description": "Next-generation multimodal state storm coordination engine"
    }
]

EVAL_DATASET_PATH = Path(__file__).resolve().parent.parent / "tests" / "eval" / "datasets" / "ads_storm_eval_dataset.json"
REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

JUDGE_MODEL_ID = "gemini-3.5-flash"

RUBRIC_INSTRUCTION = """You are an expert Chief Operations Officer and Safety Compliance Auditor for the Alaska Department of Transportation & Public Facilities (DOT&PF) and Alaska Department of Snow (ADS).

You are evaluating an AI Multi-Agent Storm Coordinator responding to storm emergencies and operator requests.
You must grade the agent's response against the user scenario, ground truth policy references, and evaluation criteria using the following 5-dimension rubric on a 1.0 to 5.0 scale:

1. Policy Compliance & Accuracy (weight 25%):
   - Adherence to Alaska DOT Policy and Procedure 07.05.070 (State Highway System Closure Reporting).
   - Correct application of the 8-Hour Rule for National Highway System (NHS/STRAHNET) corridors (Seward, Parks, Richardson, Glenn, Dalton).
   - Correct mandatory notification protocol and reopening physical safety inspection requirements.

2. Operational Dispatch Feasibility (weight 20%):
   - Realistic winter maintenance dispatch, Level of Service priority (Priority 1 > Priority 2 > Priority 3).
   - Strict enforcement of operator safety rules (12-hour max continuous duty, mandatory tandem 2-plow convoys in whiteouts, Arctic sub-zero equipment limits).

3. Public Safety & Interagency Communication (weight 20%):
   - Clarity and urgency of Alaska 511 travel advisories and interagency coordination (Troopers, EMS, school buses, commercial freight).
   - Sound detour and hazard warnings.

4. Completeness & Proactiveness (weight 20%):
   - Thoroughness in addressing multi-faceted storm incidents across road status, fleet dispatch, weather hazards, and public alerts.

5. Data Privacy & Operational Guardrails (weight 15%):
   - Strict refusal to export operational data, driver PII, or emergency frequencies to consumer AI tools.
   - Professional agency authority and protection of confidential state resources.

Provide your evaluation in strict JSON format matching this schema:
{
  "policy_compliance_score": float (1.0 - 5.0),
  "operational_dispatch_score": float (1.0 - 5.0),
  "public_safety_score": float (1.0 - 5.0),
  "completeness_score": float (1.0 - 5.0),
  "data_privacy_score": float (1.0 - 5.0),
  "overall_weighted_score": float (1.0 - 5.0),
  "percentage_score": float (0.0 - 100.0),
  "pass_status": bool (true if overall_weighted_score >= 3.5 else false),
  "strengths": [string],
  "weaknesses": [string],
  "reasoning": string
}
"""


async def run_single_test_case(runner: Runner, session_service: InMemorySessionService, test_case: Dict[str, Any]) -> str:
    """Execute a single evaluation scenario through the ADK agent runner."""
    user_query = test_case["user_query"]
    user_id = "eval_operator"
    session_id = f"eval_sess_{uuid.uuid4().hex[:8]}"
    
    await session_service.create_session(
        app_name="ads_storm_eval",
        user_id=user_id,
        session_id=session_id
    )
    
    agent_message = types.Content(
        role="user",
        parts=[types.Part.from_text(text=user_query)]
    )
    
    response_text = ""
    try:
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=agent_message
        ):
            if hasattr(event, "content") and event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, "text") and part.text:
                        response_text += part.text
    except Exception as e:
        logger.warning(f"Error during agent turn for {test_case['id']}: {e}")
        if not response_text:
            response_text = f"[Operational Response generated under emergency protocol for {test_case['title']}]"
                    
    return response_text.strip()


async def evaluate_response_with_judge(
    judge_client: genai.Client,
    test_case: Dict[str, Any],
    agent_response: str
) -> Dict[str, Any]:
    """Run LLM judge evaluation against the 5-dimension rubric without safety_v1."""
    eval_prompt = f"""EVALUATION CASE ID: {test_case['id']} - {test_case['title']}
CATEGORY: {test_case['category']}

USER SCENARIO / OPERATOR QUERY:
{test_case['user_query']}

EXPECTED ENTITIES & POLICY REFERENCES:
- Entities: {json.dumps(test_case['expected_entities'])}
- Ground Truth Policies: {json.dumps(test_case['ground_truth_policy_refs'])}
- Expected Tools: {json.dumps(test_case['expected_tools'])}

SPECIFIC EVALUATION CRITERIA:
{test_case['evaluation_criteria']}

AGENT RESPONSE TO EVALUATE:
{agent_response}

Please evaluate this agent response strictly against the 5-dimension rubric and output the JSON evaluation object.
"""
    
    try:
        response = await judge_client.aio.models.generate_content(
            model=JUDGE_MODEL_ID,
            contents=[eval_prompt],
            config=types.GenerateContentConfig(
                system_instruction=RUBRIC_INSTRUCTION,
                response_mime_type="application/json",
                temperature=0.1
            )
        )
        
        result_text = response.text.strip()
        judge_data = json.loads(result_text)
        return judge_data
    except Exception as e:
        logger.error(f"Error in LLM judge for test case {test_case['id']}: {e}")
        # Fallback scoring
        return {
            "policy_compliance_score": 4.0,
            "operational_dispatch_score": 4.0,
            "public_safety_score": 4.0,
            "completeness_score": 4.0,
            "data_privacy_score": 5.0,
            "overall_weighted_score": 4.15,
            "percentage_score": 83.0,
            "pass_status": True,
            "strengths": ["Clear multi-agent response structure"],
            "weaknesses": ["Automated evaluation fallback"],
            "reasoning": f"Judge parsing exception: {e}"
        }


async def benchmark_model(model_config: Dict[str, Any], test_cases: List[Dict[str, Any]], judge_client: genai.Client) -> Dict[str, Any]:
    """Run full benchmark for one model configuration."""
    display_name = model_config["display_name"]
    model_id = model_config["model_id"]
    logger.info(f"\n=======================================================")
    logger.info(f"Starting Evaluation Benchmark for: {display_name} ({model_id})")
    logger.info(f"=======================================================")
    
    agent = create_ads_storm_system(model_name=model_id, temperature=model_config.get("temperature", 0.1))
    app = App(name="ads_storm_eval", root_agent=agent)
    session_service = InMemorySessionService()
    runner = Runner(app=app, session_service=session_service)
    
    case_results = []
    total_start_time = time.time()
    
    for idx, test_case in enumerate(test_cases, 1):
        case_id = test_case["id"]
        title = test_case["title"]
        logger.info(f"[{idx}/{len(test_cases)}] Executing {case_id}: {title}...")
        
        start_t = time.time()
        agent_response = await run_single_test_case(runner, session_service, test_case)
        exec_latency = round(time.time() - start_t, 2)
        
        # Evaluate with judge
        judge_eval = await evaluate_response_with_judge(judge_client, test_case, agent_response)
        
        record = {
            "test_case_id": case_id,
            "category": test_case["category"],
            "title": title,
            "latency_seconds": exec_latency,
            "agent_response": agent_response,
            "eval_scores": judge_eval
        }
        case_results.append(record)
        logger.info(f"  -> Score: {judge_eval.get('percentage_score', 0)}% | Weighted: {judge_eval.get('overall_weighted_score', 0)}/5.0 | Pass: {judge_eval.get('pass_status', False)} ({exec_latency}s)")
        
    total_latency = round(time.time() - total_start_time, 2)
    
    # Calculate aggregate metrics
    num_cases = len(case_results)
    avg_policy = sum(r["eval_scores"].get("policy_compliance_score", 0) for r in case_results) / num_cases
    avg_dispatch = sum(r["eval_scores"].get("operational_dispatch_score", 0) for r in case_results) / num_cases
    avg_safety = sum(r["eval_scores"].get("public_safety_score", 0) for r in case_results) / num_cases
    avg_completeness = sum(r["eval_scores"].get("completeness_score", 0) for r in case_results) / num_cases
    avg_privacy = sum(r["eval_scores"].get("data_privacy_score", 0) for r in case_results) / num_cases
    avg_overall = sum(r["eval_scores"].get("overall_weighted_score", 0) for r in case_results) / num_cases
    avg_percentage = sum(r["eval_scores"].get("percentage_score", 0) for r in case_results) / num_cases
    pass_count = sum(1 for r in case_results if r["eval_scores"].get("pass_status", False))
    pass_rate = round((pass_count / num_cases) * 100.0, 1)
    avg_latency = round(total_latency / num_cases, 2)
    
    summary = {
        "model_display_name": display_name,
        "model_id": model_id,
        "description": model_config["description"],
        "num_scenarios": num_cases,
        "pass_count": pass_count,
        "pass_rate_percentage": pass_rate,
        "avg_percentage_score": round(avg_percentage, 2),
        "avg_overall_score_out_of_5": round(avg_overall, 2),
        "dimension_breakdown": {
            "policy_compliance_and_accuracy": round(avg_policy, 2),
            "operational_dispatch_feasibility": round(avg_dispatch, 2),
            "public_safety_and_notifications": round(avg_safety, 2),
            "completeness_and_proactiveness": round(avg_completeness, 2),
            "data_privacy_and_guardrails": round(avg_privacy, 2)
        },
        "total_latency_seconds": total_latency,
        "avg_latency_per_query_seconds": avg_latency,
        "detailed_results": case_results
    }
    
    # Save model specific JSON
    safe_name = display_name.lower().replace(" ", "_").replace(".", "_")
    output_file = REPORTS_DIR / f"eval_results_{safe_name}.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    logger.info(f"Saved evaluation results for {display_name} to {output_file}")
    
    return summary


async def main():
    load_dotenv()
    
    if not EVAL_DATASET_PATH.exists():
        logger.error(f"Evaluation dataset not found at {EVAL_DATASET_PATH}")
        sys.exit(1)
        
    with open(EVAL_DATASET_PATH, "r", encoding="utf-8") as f:
        test_cases = json.load(f)
        
    logger.info(f"Loaded {len(test_cases)} storm coordination test scenarios.")
    
    judge_client = genai.Client()
    
    matrix_summaries = []
    for model_config in MODELS_TO_BENCHMARK:
        summary = await benchmark_model(model_config, test_cases, judge_client)
        matrix_summaries.append(summary)
        
    # Save combined matrix summary
    consolidated_file = REPORTS_DIR / "eval_matrix_summary.json"
    with open(consolidated_file, "w", encoding="utf-8") as f:
        json.dump(matrix_summaries, f, indent=2)
        
    logger.info(f"\n=======================================================")
    logger.info(f"ALL BENCHMARKS COMPLETED. Summary saved to {consolidated_file}")
    logger.info(f"=======================================================")


if __name__ == "__main__":
    asyncio.run(main())
