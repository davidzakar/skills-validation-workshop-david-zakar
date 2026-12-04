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

"""Unit tests for ADS Policy RAG Retriever."""

import pytest
from app.rag import AdsPolicyRetriever, query_ads_closure_policies


def test_rag_retriever_initialization():
    retriever = AdsPolicyRetriever()
    assert len(retriever.chunks) > 0
    assert retriever._total_docs > 0


def test_query_pp_07_05_070_eight_hour_rule():
    result = query_ads_closure_policies("8-hour closure rule FHWA escalation")
    assert "07.05.070" in result
    assert "Federal Highway Administration" in result or "FHWA" in result
    assert "8 hours" in result or "8-hour" in result


def test_query_mandatory_immediate_notifications():
    result = query_ads_closure_policies("immediate notifications Troopers 511 EMS")
    assert "Alaska State Troopers" in result or "AST" in result
    assert "511" in result


def test_query_winter_maintenance_priority_levels():
    result = query_ads_closure_policies("highway service priority level 1 NHS")
    assert "Priority Level 1" in result
    assert "Seward Highway" in result or "Parks Highway" in result
