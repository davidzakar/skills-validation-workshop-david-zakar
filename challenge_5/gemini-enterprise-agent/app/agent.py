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
from google.genai import types

MODEL = "gemini-2.5-flash"


def lookup_office_info(location: str) -> str:
    """Lookup office details including address, visitor policy, Wi-Fi network, and badge desk contact.

    Args:
        location: City or office name (e.g., 'San Francisco', 'New York', 'London', 'Tokyo').

    Returns:
        Office details string.
    """
    loc = location.lower().strip()
    if "san francisco" in loc or "sf" in loc:
        return (
            "🏢 San Francisco HQ:\n"
            "- Address: 100 Market St, San Francisco, CA 94105\n"
            "- Guest Wi-Fi: Enterprise-Guest (Pass: Welcome2026!)\n"
            "- Badge Desk: Floor 1 Lobby (Open 7:00 AM - 7:00 PM PST)\n"
            "- On-site Facilities: Cafeteria (Floor 3), Gym (Floor 2)"
        )
    elif "new york" in loc or "ny" in loc:
        return (
            "🏢 New York Office:\n"
            "- Address: 111 8th Ave, New York, NY 10011\n"
            "- Guest Wi-Fi: Enterprise-Guest (Pass: Welcome2026!)\n"
            "- Badge Desk: North Entrance (Open 8:00 AM - 6:00 PM EST)\n"
            "- On-site Facilities: Coffee Bar (Floor 4)"
        )
    elif "london" in loc or "uk" in loc:
        return (
            "🏢 London Office:\n"
            "- Address: 1 St Pancras Square, London N1C 4AG\n"
            "- Guest Wi-Fi: Enterprise-Guest (Pass: Welcome2026!)\n"
            "- Badge Desk: Main Concourse (Open 8:00 AM - 6:00 PM GMT)"
        )
    else:
        return f"Office location '{location}' found. General Remote Support Desk is available via help@enterprise.example.com."


def get_it_support_contact(service: str) -> str:
    """Find IT support details and escalation pathways for internal software and hardware services.

    Args:
        service: Internal service name (e.g., 'VPN', 'Laptop', 'SSO', 'Okta', 'Email', 'Hardware').

    Returns:
        IT support contact information and SLA.
    """
    svc = service.lower().strip()
    if "vpn" in svc:
        return "🔐 Global VPN Support: Portal https://vpn.enterprise.example.com | Urgent: Slack #it-vpn-help | SLA: 1 hour"
    elif "sso" in svc or "okta" in svc or "password" in svc:
        return "🔑 Identity & Access (SSO/Okta): Portal https://access.enterprise.example.com | Helpdesk: ext 4357 (HELP) | SLA: 15 mins"
    elif "laptop" in svc or "hardware" in svc or "mac" in svc:
        return "💻 Hardware Repair & Refresh: Tech Bar (Floor 2 HQ) or submit ticket at https://techbar.enterprise.example.com | SLA: 24 hours"
    else:
        return f"🛠 IT General Helpdesk: Submit ticket at https://service.enterprise.example.com or email it-support@enterprise.example.com (Priority SLA: 4 hours)."


def search_company_policy(topic: str) -> str:
    """Search internal employee policies including expenses, PTO, remote work allowance, and holidays.

    Args:
        topic: Policy topic (e.g., 'expense', 'pto', 'vacation', 'remote work', 'holidays', 'learning').

    Returns:
        Summary of policy rules and allowances.
    """
    top = topic.lower().strip()
    if "expense" in top or "meals" in top or "travel" in top:
        return (
            "💳 Expense Policy Summary:\n"
            "- Daily Meal Limit (during travel): $75/day (no alcohol reimbursement)\n"
            "- Client Entertainment: Requires pre-approval above $150\n"
            "- Submission Window: Expenses must be submitted within 30 days via Concur"
        )
    elif "pto" in top or "vacation" in top or "leave" in top:
        return (
            "🌴 Paid Time Off (PTO) Policy:\n"
            "- Accrual: 20 days per year for full-time staff\n"
            "- Carry-over: Up to 5 unused days roll over to next year\n"
            "- Request Procedure: Submit via Workday at least 2 weeks in advance"
        )
    elif "remote" in top or "equipment" in top or "stipend" in top:
        return (
            "🏠 Remote Work Allowance:\n"
            "- One-time Home Office Setup Stipend: $500\n"
            "- Monthly Internet/Phone Allowance: $75/month (automatically added to payroll)"
        )
    else:
        return f"📋 Policy details for '{topic}': Please consult the complete Employee Handbook on the Intranet at https://wiki.enterprise.example.com/handbook."


def get_system_status(system_name: str) -> str:
    """Check live operational status and incident status of enterprise IT systems.

    Args:
        system_name: System name (e.g., 'Slack', 'Jira', 'GitHub', 'Workday', 'GCP').

    Returns:
        System status summary.
    """
    sys_n = system_name.lower().strip()
    if "slack" in sys_n or "jira" in sys_n or "github" in sys_n or "workday" in sys_n or "gcp" in sys_n:
        return f"🟢 System '{system_name.title()}': All services operational (100% uptime over past 24h). No active incidents."
    else:
        return f"🟢 System '{system_name}': Operational. Status dashboard available at https://status.enterprise.example.com."


root_agent = Agent(
    name="gemini_enterprise_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=(
        "You are the Enterprise Helper Agent for Gemini Enterprise. "
        "Your mission is to provide accurate, concise, and helpful information to employees regarding "
        "office facilities, IT support, company policies, and internal system statuses. "
        "Always use the provided Python tools to fetch accurate details before answering."
    ),
    tools=[lookup_office_info, get_it_support_contact, search_company_policy, get_system_status],
)

app = App(
    root_agent=root_agent,
    name="app",
)
