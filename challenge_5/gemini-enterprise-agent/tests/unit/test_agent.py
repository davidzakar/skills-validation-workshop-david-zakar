"""Unit tests for Enterprise Helper Agent tools and initialization."""

from app.agent import (
    MODEL,
    get_it_support_contact,
    get_system_status,
    lookup_office_info,
    root_agent,
    search_company_policy,
)


def test_lookup_office_info():
    sf_info = lookup_office_info("San Francisco")
    assert "San Francisco HQ" in sf_info
    assert "100 Market St" in sf_info

    ny_info = lookup_office_info("New York")
    assert "New York Office" in ny_info


def test_get_it_support_contact():
    vpn_info = get_it_support_contact("VPN")
    assert "Global VPN Support" in vpn_info

    sso_info = get_it_support_contact("Okta")
    assert "Identity & Access" in sso_info


def test_search_company_policy():
    expense_info = search_company_policy("expense")
    assert "Daily Meal Limit" in expense_info

    pto_info = search_company_policy("vacation")
    assert "20 days per year" in pto_info


def test_get_system_status():
    status = get_system_status("Slack")
    assert "All services operational" in status


def test_agent_initialization():
    assert root_agent.name == "gemini_enterprise_agent"
    assert len(root_agent.tools) == 4
    assert root_agent.model.model == MODEL
