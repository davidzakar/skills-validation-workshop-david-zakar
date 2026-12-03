"""Custom Python MCP Server providing financial calculation and advisory tools.

This server is launched as a stdio subprocess by ADK's McpToolset and exposes
pure Python financial algorithms for compound interest, asset allocation,
DCA accumulation, retirement nest egg sizing, and tax-advantaged account limits.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List

from mcp.server.mcpserver import MCPServer

# Initialize the MCP Server instance
server = MCPServer("financial-advisory-mcp")


@server.tool()
def calculate_compound_interest(
    principal: float,
    annual_rate: float,
    years: int,
    monthly_contribution: float = 0.0
) -> Dict[str, Any]:
    """Calculate future value with monthly compounding and recurring monthly contributions.

    Args:
        principal: Initial lump-sum investment in dollars (e.g. 10000.0).
        annual_rate: Expected annual rate of return in percentage (e.g. 7.5 for 7.5%).
        years: Investment duration in years (e.g. 20).
        monthly_contribution: Amount added each month (default 0.0).

    Returns:
        Dict with principal, total contributions, total interest, final balance, and yearly milestones.
    """
    if principal < 0 or annual_rate < 0 or years <= 0 or monthly_contribution < 0:
        return {
            "status": "error",
            "error_message": "Parameters must be non-negative, and years must be greater than 0."
        }

    monthly_rate = (annual_rate / 100.0) / 12.0
    months = years * 12
    milestones: List[Dict[str, Any]] = []

    current_balance = principal
    cumulative_contributions = 0.0

    for m in range(1, months + 1):
        current_balance = current_balance * (1.0 + monthly_rate) + monthly_contribution
        cumulative_contributions += monthly_contribution
        
        # Record milestones at each annual mark
        if m % 12 == 0:
            yr = m // 12
            total_invested_so_far = principal + cumulative_contributions
            interest_so_far = current_balance - total_invested_so_far
            milestones.append({
                "year": yr,
                "balance": round(current_balance, 2),
                "total_contributed": round(cumulative_contributions, 2),
                "interest_earned": round(interest_so_far, 2),
            })

    total_contributions = monthly_contribution * months
    total_invested = principal + total_contributions
    total_interest_earned = current_balance - total_invested

    return {
        "status": "success",
        "initial_principal": round(principal, 2),
        "monthly_contribution": round(monthly_contribution, 2),
        "annual_rate_pct": annual_rate,
        "investment_horizon_years": years,
        "total_contributed": round(total_contributions, 2),
        "total_principal_and_contributions": round(total_invested, 2),
        "total_interest_earned": round(total_interest_earned, 2),
        "final_balance": round(current_balance, 2),
        "milestones_sample": milestones[-5:] if len(milestones) >= 5 else milestones,
    }


@server.tool()
def get_asset_allocation_recommendation(
    age: int,
    risk_tolerance: str = "moderate"
) -> Dict[str, Any]:
    """Provides empirical asset allocation rules of thumb based on investor age and risk profile.

    Args:
        age: Current age of investor in years (18-100).
        risk_tolerance: Risk tolerance level ('conservative', 'moderate', or 'aggressive').

    Returns:
        Dict specifying equities percentage, fixed income percentage, cash buffer, and asset breakdown.
    """
    valid_tolerances = ["conservative", "moderate", "aggressive"]
    norm_tolerance = risk_tolerance.strip().lower()
    if norm_tolerance not in valid_tolerances:
        norm_tolerance = "moderate"

    # Base equity rule: 110 - age
    base_equity = 110 - age

    # Adjust for risk tolerance
    if norm_tolerance == "conservative":
        base_equity -= 15
    elif norm_tolerance == "aggressive":
        base_equity += 10

    # Bounds: minimum 20% equity, maximum 90% equity
    equity_pct = max(20, min(90, base_equity))
    bonds_pct = max(5, 100 - equity_pct - 5)  # 5% cash buffer reserved
    cash_pct = 100 - (equity_pct + bonds_pct)

    # Sub-allocation breakdown
    us_stocks_pct = round(equity_pct * 0.70, 1)
    intl_stocks_pct = round(equity_pct * 0.30, 1)

    return {
        "status": "success",
        "age": age,
        "risk_tolerance": norm_tolerance,
        "allocation_percentages": {
            "equities_stocks": equity_pct,
            "fixed_income_bonds": bonds_pct,
            "cash_or_equivalents": cash_pct,
        },
        "detailed_breakdown": {
            "us_total_stock_market": us_stocks_pct,
            "international_developed_and_emerging": intl_stocks_pct,
            "total_us_bond_market": bonds_pct,
            "high_yield_cash_emergency_fund": cash_pct,
        },
        "recommended_implementation": (
            f"For an age {age} investor with {norm_tolerance} risk tolerance: "
            f"Hold {equity_pct}% in globally diversified equities (e.g. VTI/VXUS or S&P 500 index), "
            f"{bonds_pct}% in intermediate fixed income (e.g. BND/AGG), and {cash_pct}% liquid reserve."
        ),
    }


@server.tool()
def calculate_dca_returns(
    monthly_investment: float,
    annual_expected_return: float,
    years: int
) -> Dict[str, Any]:
    """Computes Dollar-Cost Averaging (DCA) wealth accumulation over time.

    Args:
        monthly_investment: Fixed amount invested every month in dollars (e.g. 500.0).
        annual_expected_return: Annual expected rate of return (e.g. 8.0 for 8%).
        years: Investment duration in years (e.g. 15).

    Returns:
        Dict with total invested capital, future portfolio balance, and compound growth multiplier.
    """
    if monthly_investment <= 0 or annual_expected_return < 0 or years <= 0:
        return {
            "status": "error",
            "error_message": "Monthly investment and years must be positive."
        }

    monthly_rate = (annual_expected_return / 100.0) / 12.0
    months = years * 12
    total_invested = monthly_investment * months

    if monthly_rate == 0:
        final_balance = total_invested
    else:
        # Future value of ordinary annuity with contributions at end of each period:
        final_balance = monthly_investment * (((1.0 + monthly_rate) ** months - 1.0) / monthly_rate)

    interest_earned = final_balance - total_invested
    multiplier = final_balance / total_invested if total_invested > 0 else 1.0

    return {
        "status": "success",
        "monthly_investment": round(monthly_investment, 2),
        "annual_expected_return_pct": annual_expected_return,
        "duration_years": years,
        "total_capital_invested": round(total_invested, 2),
        "total_interest_gains": round(interest_earned, 2),
        "estimated_final_portfolio_value": round(final_balance, 2),
        "growth_multiplier": round(multiplier, 2),
    }


@server.tool()
def calculate_retirement_savings_target(
    current_age: int,
    retirement_age: int,
    desired_annual_retirement_income: float,
    current_savings: float = 0.0,
    expected_annual_inflation_pct: float = 2.5
) -> Dict[str, Any]:
    """Calculates retirement nest egg target using the 4% Safe Withdrawal Rule and inflation adjustments.

    Args:
        current_age: Current age in years (e.g. 35).
        retirement_age: Target retirement age (e.g. 65).
        desired_annual_retirement_income: Desired annual income in today's dollars (e.g. 80000.0).
        current_savings: Current accumulated retirement savings (default 0.0).
        expected_annual_inflation_pct: Annual inflation assumption (default 2.5%).

    Returns:
        Dict with future target nest egg, inflation-adjusted annual income, and required monthly gap.
    """
    years_to_retirement = max(1, retirement_age - current_age)
    
    # Trinity Study 4% rule: Target nest egg = 25 * annual retirement expenses (today's dollars)
    base_target_today_dollars = desired_annual_retirement_income * 25.0

    # Inflation adjustment
    inflation_factor = (1.0 + (expected_annual_inflation_pct / 100.0)) ** years_to_retirement
    future_annual_income = desired_annual_retirement_income * inflation_factor
    future_nest_egg_target = base_target_today_dollars * inflation_factor

    # Assume 7% nominal investment return during accumulation
    assumed_nominal_return = 0.07
    monthly_nominal_return = assumed_nominal_return / 12.0
    months = years_to_retirement * 12

    # Future value of existing savings
    fv_current_savings = current_savings * ((1.0 + monthly_nominal_return) ** months)
    remaining_nest_egg_needed = max(0.0, future_nest_egg_target - fv_current_savings)

    # Required monthly contribution
    if months > 0 and monthly_nominal_return > 0:
        required_monthly_savings = remaining_nest_egg_needed * (
            monthly_nominal_return / (((1.0 + monthly_nominal_return) ** months) - 1.0)
        )
    else:
        required_monthly_savings = 0.0

    return {
        "status": "success",
        "current_age": current_age,
        "retirement_age": retirement_age,
        "years_to_retirement": years_to_retirement,
        "desired_annual_income_today_dollars": round(desired_annual_retirement_income, 2),
        "target_nest_egg_today_dollars": round(base_target_today_dollars, 2),
        "inflation_adjusted_annual_income_at_retirement": round(future_annual_income, 2),
        "inflation_adjusted_target_nest_egg": round(future_nest_egg_target, 2),
        "current_savings": round(current_savings, 2),
        "projected_fv_current_savings": round(fv_current_savings, 2),
        "remaining_gap_at_retirement": round(remaining_nest_egg_needed, 2),
        "recommended_monthly_savings": round(required_monthly_savings, 2),
    }


@server.tool()
def check_tax_advantaged_limits(
    account_type: str,
    age: int = 35,
    year: int = 2026
) -> Dict[str, Any]:
    """Looks up statutory contribution limits and catch-up rules for tax-advantaged accounts.

    Args:
        account_type: One of '401k', 'ira' (Traditional/Roth), 'hsa_individual', or 'hsa_family'.
        age: Age of the account holder to determine eligibility for catch-up contributions.
        year: Tax year (default 2026).

    Returns:
        Dict specifying base limit, catch-up limit eligibility, total allowed, and tax treatment rules.
    """
    account_key = account_type.strip().lower().replace("-", "_").replace(" ", "_")

    limits_database = {
        "401k": {
            "name": "401(k) / 403(b) / 457(b) Employer Plans",
            "base_limit": 23500.0,
            "catch_up_age_50": 7500.0,
            "super_catch_up_age_60_63": 11250.0,
            "tax_treatment": "Pre-tax contributions lower current taxable income; grows tax-deferred. Roth option allows post-tax growth and tax-free withdrawals.",
        },
        "ira": {
            "name": "Traditional & Roth IRA (Individual Retirement Account)",
            "base_limit": 7000.0,
            "catch_up_age_50": 1000.0,
            "super_catch_up_age_60_63": 1000.0,
            "tax_treatment": "Traditional: Tax-deductible (subject to income limits), taxable in retirement. Roth: After-tax contributions, 100% tax-free growth and withdrawals in retirement.",
        },
        "hsa_individual": {
            "name": "Health Savings Account (HSA) - Self-Only Coverage",
            "base_limit": 4300.0,
            "catch_up_age_55": 1000.0,
            "tax_treatment": "Triple tax-advantaged: Pre-tax contributions, tax-free growth, tax-free withdrawals for qualified medical expenses.",
        },
        "hsa_family": {
            "name": "Health Savings Account (HSA) - Family Coverage",
            "base_limit": 8550.0,
            "catch_up_age_55": 1000.0,
            "tax_treatment": "Triple tax-advantaged: Pre-tax contributions, tax-free growth, tax-free withdrawals for qualified medical expenses.",
        },
    }

    # Match key
    matched_entry = None
    for k, v in limits_database.items():
        if k in account_key or account_key in k:
            matched_entry = v
            break

    if not matched_entry:
        return {
            "status": "error",
            "error_message": f"Unknown account type '{account_type}'. Supported types: '401k', 'ira', 'hsa_individual', 'hsa_family'."
        }

    base = matched_entry["base_limit"]
    catch_up = 0.0

    if "401k" in account_key:
        if 60 <= age <= 63:
            catch_up = matched_entry["super_catch_up_age_60_63"]
        elif age >= 50:
            catch_up = matched_entry["catch_up_age_50"]
    elif "ira" in account_key:
        if age >= 50:
            catch_up = matched_entry["catch_up_age_50"]
    elif "hsa" in account_key:
        if age >= 55:
            catch_up = matched_entry.get("catch_up_age_55", 1000.0)

    total_limit = base + catch_up

    return {
        "status": "success",
        "account_name": matched_entry["name"],
        "tax_year": year,
        "investor_age": age,
        "base_annual_limit": base,
        "catch_up_contribution_allowed": catch_up,
        "total_maximum_contribution": total_limit,
        "tax_rules_summary": matched_entry["tax_treatment"],
    }


if __name__ == "__main__":
    # Run server on stdio transport for MCP clients
    server.run(transport="stdio")
