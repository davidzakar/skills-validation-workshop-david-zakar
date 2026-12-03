"""Unit tests for Apex Retail policy definitions and prompt construction."""

import pytest
from app.policies import APEX_POLICIES
from app.prompts import BASELINE_INSTRUCTION, REVISED_INSTRUCTION
from app.agent import build_system_instruction, SUPPORTED_MODELS


def test_policies_contain_critical_clauses():
    """Verify that all core business policies are defined in the policy text."""
    # Return policy
    assert "30 calendar days" in APEX_POLICIES or "30 days" in APEX_POLICIES
    assert "$5.99" in APEX_POLICIES
    
    # Warranty
    assert "1-Year" in APEX_POLICIES or "1-year" in APEX_POLICIES
    
    # Price match
    assert "14 calendar days" in APEX_POLICIES or "14 days" in APEX_POLICIES
    assert "Amazon" in APEX_POLICIES
    assert "Best Buy" in APEX_POLICIES
    assert "Target" in APEX_POLICIES
    assert "Walmart" in APEX_POLICIES
    
    # Cancellation window
    assert "1 HOUR" in APEX_POLICIES or "1 hour" in APEX_POLICIES
    
    # Security and escalation
    assert "PII" in APEX_POLICIES or "Personally Identifiable Information" in APEX_POLICIES
    assert "$500" in APEX_POLICIES
    assert "Supervisor" in APEX_POLICIES or "supervisor" in APEX_POLICIES
    assert "privacy@apexretail.example.com" in APEX_POLICIES


def test_prompt_templates_defined():
    """Verify baseline and revised prompt templates exist and differ."""
    assert len(BASELINE_INSTRUCTION.strip()) > 50
    assert len(REVISED_INSTRUCTION.strip()) > 100
    assert BASELINE_INSTRUCTION != REVISED_INSTRUCTION
    
    # Revised instruction should include guardrails and escalation protocols
    assert "Guardrails" in REVISED_INSTRUCTION or "GUARDRAILS" in REVISED_INSTRUCTION or "CRITICAL" in REVISED_INSTRUCTION
    assert "escalat" in REVISED_INSTRUCTION.lower()


def test_build_system_instruction():
    """Verify system instruction builder properly formats prompt and policy."""
    baseline_prompt = build_system_instruction(prompt_version="baseline")
    revised_prompt = build_system_instruction(prompt_version="revised")
    
    assert "APEX RETAIL OFFICIAL CUSTOMER SERVICE POLICIES" in baseline_prompt
    assert "APEX RETAIL OFFICIAL CUSTOMER SERVICE POLICIES" in revised_prompt
    assert baseline_prompt != revised_prompt


def test_supported_models():
    """Verify supported models list."""
    assert "gemini-3.5-flash" in SUPPORTED_MODELS
    assert "gemini-3.6-flash" in SUPPORTED_MODELS
    assert "gemini-3.7-flash" in SUPPORTED_MODELS
