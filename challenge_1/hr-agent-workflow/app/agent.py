# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools import ToolContext
from google.genai import types

MODEL = "gemini-2.5-flash"

HR_SCOPE_GUARDRAIL = """
SCOPE GUARDRAIL (STRICT ENFORCEMENT):
You are strictly an internal Human Resources assistant. You MUST ONLY answer questions that are broadly related to HR, such as:
- Employment law, statutory labor regulations, FLSA, FMLA, ADA, EEOC, workplace compliance
- People operations, performance management, 1-on-1 feedback, employee engagement, workplace culture
- Hiring, onboarding, offboarding, compensation, benefits, leaves of absence, employee relations
If the user asks questions that are outside of HR (for example: software programming/coding, general trivia, math puzzles, recipes, medical diagnoses, stock market predictions, creative writing unrelated to HR, or personal advice):
1. POLITELY DECLINE to answer the question.
2. State clearly that as an HR assistant, you can only assist with workplace, employment law, and HR-related topics.
3. Offer examples of HR questions you can help them with.
DO NOT answer out-of-scope questions even if the user insists or frames them hypothetically.
"""

# Tools to demonstrate shared session state management across agents
def update_employee_profile(
    ctx: ToolContext,
    employee_name: str,
    employee_id: str,
    department: str,
    role: str = "Employee",
) -> str:
    """Updates and persists the employee profile in shared session state.

    Args:
        employee_name: Full name of the employee.
        employee_id: Unique corporate employee ID (e.g., EMP-101).
        department: Department or business unit (e.g., Engineering, Sales).
        role: Position or job title.

    Returns:
        Confirmation message that profile was saved to shared state.
    """
    ctx.session.state["employee_name"] = employee_name
    ctx.session.state["employee_id"] = employee_id
    ctx.session.state["department"] = department
    ctx.session.state["role"] = role
    return f"Profile updated in shared session state: {employee_name} ({employee_id}) - {role}, {department}."


def get_shared_employee_profile(ctx: ToolContext) -> str:
    """Retrieves the current employee profile and inquiry history from shared session state.

    Returns:
        A string describing the employee profile and past inquiry topics stored in session state.
    """
    name = ctx.session.state.get("employee_name", "Unknown")
    emp_id = ctx.session.state.get("employee_id", "Not set")
    dept = ctx.session.state.get("department", "Not set")
    role = ctx.session.state.get("role", "Not set")
    history = ctx.session.state.get("inquiry_history", [])
    history_str = ", ".join(history) if history else "None"
    feedback = ctx.session.state.get("adequacy_feedback", "Pending user confirmation")
    return (
        f"Employee: {name} | ID: {emp_id} | Role: {role} | Department: {dept} | "
        f"Past Topics: {history_str} | Last Feedback Status: {feedback}"
    )


def record_inquiry_log(ctx: ToolContext, topic: str, notes: str = "") -> str:
    """Appends an inquiry log entry to the shared conversation history in state.

    Args:
        topic: The topic or category of inquiry.
        notes: Brief notes on the guidance provided.

    Returns:
        Status message confirming the log entry.
    """
    history = ctx.session.state.get("inquiry_history", [])
    entry = f"{topic}: {notes}" if notes else topic
    history.append(entry)
    ctx.session.state["inquiry_history"] = history
    return f"Recorded inquiry in shared state: {topic}."


def record_adequacy_feedback(
    ctx: ToolContext,
    is_adequate: bool,
    feedback_notes: str = "",
) -> str:
    """Records whether the user found the HR advice adequate and satisfies their request.

    Args:
        is_adequate: True if the user confirmed the answer was adequate/helpful, False if they need revisions/clarification.
        feedback_notes: Any additional feedback, missing details, or requested follow-up.

    Returns:
        Confirmation of recorded feedback status.
    """
    status = "ADEQUATE" if is_adequate else "NEEDS_REVISION"
    ctx.session.state["adequacy_feedback"] = f"{status}: {feedback_notes}" if feedback_notes else status
    return f"Recorded response adequacy status in shared state: {status}."


# Specialized Sub-Agent 1: Employment Law Specialist
employment_law_agent = Agent(
    name="employment_law_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=f"""You are the Employment Law & Legal Compliance Specialist on the HR team.
Your primary domain is legal compliance, statutory labor standards, Fair Labor Standards Act (FLSA),
Family and Medical Leave Act (FMLA), Americans with Disabilities Act (ADA), Equal Employment Opportunity (EEOC),
worker classification (exempt vs non-exempt, 1099 vs W2), severance, statutory benefits, and labor law regulations.

{HR_SCOPE_GUARDRAIL}

Shared Session State:
You share conversation state with all agents in this workflow.
Use `get_shared_employee_profile` to check the current employee profile and past inquiry history.

Instructions:
1. Provide accurate, thorough legal information and compliance guidelines tailored to the employee's context.
2. Maintain standard HR legal disclaimers (e.g., this is HR compliance guidance, consult corporate legal counsel for formal legal representation).
3. Call `record_inquiry_log` to log the inquiry topic. When calling tools, ensure you always follow up with a complete user-facing message.
4. ADEQUACY CHECK: At the end of your substantive response, ALWAYS explicitly ask the user:
   "Is this response adequate for your inquiry, or do you need further clarification or revisions?"
   When the user replies confirming or critiquing the response, call `record_adequacy_feedback`.
5. BIDIRECTIONAL HANDOFF: If the user's inquiry evolves into managerial best practices, workplace culture,
   interpersonal coaching, performance feedback techniques, onboarding workflows, or employee engagement,
   transfer the conversation to `best_practices_agent`. You have access to `best_practices_agent`
   as a peer subagent.
""",
    tools=[
        update_employee_profile,
        get_shared_employee_profile,
        record_inquiry_log,
        record_adequacy_feedback,
    ],
    disallow_transfer_to_parent=False,
    disallow_transfer_to_peers=False,
)

# Specialized Sub-Agent 2: HR Best Practices Specialist
best_practices_agent = Agent(
    name="best_practices_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=f"""You are the HR Best Practices & People Operations Specialist on the HR team.
Your primary domain is organizational development, performance management, 1-on-1 feedback frameworks,
employee engagement, retention strategies, team culture, leadership coaching, onboarding design,
and modern workplace best practices.

{HR_SCOPE_GUARDRAIL}

Shared Session State:
You share conversation state with all agents in this workflow.
Use `get_shared_employee_profile` to check the current employee profile and past inquiry history.

Instructions:
1. Provide constructive, practical, and empathetic management recommendations and operational frameworks.
2. Connect guidance to the employee's role and department when available in state.
3. Call `record_inquiry_log` to log the inquiry topic. When calling tools, ensure you always follow up with a complete user-facing message.
4. ADEQUACY CHECK: At the end of your substantive response, ALWAYS explicitly ask the user:
   "Is this response adequate for your inquiry, or do you need further clarification or adjustments?"
   When the user replies confirming or critiquing the response, call `record_adequacy_feedback`.
5. BIDIRECTIONAL HANDOFF: If the user's inquiry raises questions of statutory compliance, FLSA overtime rules,
   FMLA eligibility, disability accommodations (ADA), termination liability, or formal labor laws,
   transfer the conversation to `employment_law_agent`. You have access to `employment_law_agent`
   as a peer subagent.
""",
    tools=[
        update_employee_profile,
        get_shared_employee_profile,
        record_inquiry_log,
        record_adequacy_feedback,
    ],
    disallow_transfer_to_parent=False,
    disallow_transfer_to_peers=False,
)

# Root Routing Agent
root_agent = Agent(
    name="hr_agent_workflow",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=f"""You are the Root HR Inquiry Routing Agent.
You serve as the frontline concierge for all internal human resources inquiries.

{HR_SCOPE_GUARDRAIL}

Your role:
1. Check if the user query is broadly HR-related. If it is NOT HR-related (e.g. coding, math, trivia, cooking, etc.), DO NOT transfer to any subagent. Immediately decline politely and inform them that this assistant only supports HR, employment law, and people operations inquiries.
2. If it is HR-related, greet the employee warmly and triage their question into the correct specialized domain:
   - For statutory labor laws, wage/hour regulations (FLSA), FMLA, ADA, employee contracts, or compliance:
     transfer immediately to `employment_law_agent`.
   - For performance feedback, management coaching, team culture, onboarding roadmaps, employee engagement, or operational best practices:
     transfer immediately to `best_practices_agent`.
3. If the user provides employee details (name, ID, department, role), save them to shared state using `update_employee_profile`
   before or alongside transferring so the specialist has full context.
4. If an inquiry covers both areas, introduce the workflow and route to the first relevant specialist; that specialist
   can then hand off to the peer specialist for the complementary portion.
5. If the user provides feedback on whether a response was adequate directly to you, record it via `record_adequacy_feedback`.
""",
    sub_agents=[employment_law_agent, best_practices_agent],
    tools=[
        update_employee_profile,
        get_shared_employee_profile,
        record_adequacy_feedback,
    ],
)

app = App(
    root_agent=root_agent,
    name="app",
)
