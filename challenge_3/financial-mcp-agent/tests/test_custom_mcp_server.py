"""Unit tests for the Custom Financial MCP Server functions."""

from __future__ import annotations

import pytest
from app.custom_mcp_server import (
    calculate_compound_interest,
    get_asset_allocation_recommendation,
    calculate_dca_returns,
    calculate_retirement_savings_target,
    check_tax_advantaged_limits,
)


def test_calculate_compound_interest_basic():
    """Tests compound interest calculation without monthly contributions."""
    res = calculate_compound_interest(
        principal=10000.0,
        annual_rate=10.0,
        years=1,
        monthly_contribution=0.0
    )
    assert res["status"] == "success"
    assert res["initial_principal"] == 10000.0
    assert res["total_contributed"] == 0.0
    # Monthly compounding on 10% for 1 year = 10000 * (1 + 0.1/12)^12 = 11047.13
    assert abs(res["final_balance"] - 11047.13) < 0.1
    assert abs(res["total_interest_earned"] - 1047.13) < 0.1


def test_calculate_compound_interest_with_monthly():
    """Tests compound interest calculation with monthly contributions."""
    res = calculate_compound_interest(
        principal=5000.0,
        annual_rate=8.0,
        years=10,
        monthly_contribution=300.0
    )
    assert res["status"] == "success"
    assert res["total_contributed"] == 36000.0
    assert res["total_principal_and_contributions"] == 41000.0
    assert res["final_balance"] > 60000.0
    assert len(res["milestones_sample"]) > 0


def test_calculate_compound_interest_invalid():
    """Tests error handling for negative or zero duration inputs."""
    res = calculate_compound_interest(principal=-100.0, annual_rate=5.0, years=5)
    assert res["status"] == "error"

    res_zero_yr = calculate_compound_interest(principal=1000.0, annual_rate=5.0, years=0)
    assert res_zero_yr["status"] == "error"


def test_get_asset_allocation_recommendation():
    """Tests asset allocation rules across age and risk tolerances."""
    # Age 30 Moderate: 110 - 30 = 80% equities, 15% bonds, 5% cash
    res_mod = get_asset_allocation_recommendation(age=30, risk_tolerance="moderate")
    assert res_mod["status"] == "success"
    assert res_mod["allocation_percentages"]["equities_stocks"] == 80
    assert res_mod["allocation_percentages"]["fixed_income_bonds"] == 15
    assert res_mod["allocation_percentages"]["cash_or_equivalents"] == 5

    # Age 40 Aggressive: 110 - 40 + 10 = 80% equities
    res_agg = get_asset_allocation_recommendation(age=40, risk_tolerance="aggressive")
    assert res_agg["allocation_percentages"]["equities_stocks"] == 80

    # Age 60 Conservative: 110 - 60 - 15 = 35% equities
    res_cons = get_asset_allocation_recommendation(age=60, risk_tolerance="conservative")
    assert res_cons["allocation_percentages"]["equities_stocks"] == 35


def test_calculate_dca_returns():
    """Tests Dollar-Cost Averaging returns calculation."""
    res = calculate_dca_returns(
        monthly_investment=500.0,
        annual_expected_return=9.0,
        years=15
    )
    assert res["status"] == "success"
    assert res["total_capital_invested"] == 90000.0
    assert res["estimated_final_portfolio_value"] > 180000.0
    assert res["growth_multiplier"] > 2.0


def test_calculate_retirement_savings_target():
    """Tests 4% rule retirement nest egg calculation with inflation."""
    res = calculate_retirement_savings_target(
        current_age=30,
        retirement_age=65,
        desired_annual_retirement_income=100000.0,
        current_savings=50000.0,
        expected_annual_inflation_pct=2.5
    )
    assert res["status"] == "success"
    assert res["target_nest_egg_today_dollars"] == 2500000.0
    assert res["years_to_retirement"] == 35
    assert res["inflation_adjusted_target_nest_egg"] > 5000000.0
    assert res["recommended_monthly_savings"] > 0


def test_check_tax_advantaged_limits():
    """Tests statutory limits and catch-up rules for tax-advantaged accounts."""
    # 401(k) under 50
    res_401k_young = check_tax_advantaged_limits("401k", age=35)
    assert res_401k_young["status"] == "success"
    assert res_401k_young["base_annual_limit"] == 23500.0
    assert res_401k_young["catch_up_contribution_allowed"] == 0.0

    # 401(k) age 55 (standard catch-up)
    res_401k_55 = check_tax_advantaged_limits("401k", age=55)
    assert res_401k_55["catch_up_contribution_allowed"] == 7500.0
    assert res_401k_55["total_maximum_contribution"] == 31000.0

    # 401(k) age 62 (SECURE 2.0 super catch-up)
    res_401k_62 = check_tax_advantaged_limits("401k", age=62)
    assert res_401k_62["catch_up_contribution_allowed"] == 11250.0
    assert res_401k_62["total_maximum_contribution"] == 34750.0

    # IRA age 52
    res_ira = check_tax_advantaged_limits("ira", age=52)
    assert res_ira["total_maximum_contribution"] == 8000.0

    # HSA family
    res_hsa = check_tax_advantaged_limits("hsa_family", age=40)
    assert res_hsa["base_annual_limit"] == 8550.0
