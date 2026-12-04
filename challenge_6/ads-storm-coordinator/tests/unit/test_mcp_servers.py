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

"""Unit tests for ADS Backend MCP Server tools and Maps tools."""

import json
import pytest
from app.mcp.ads_backend_server import (
    dispatch_plow_unit,
    get_mandatory_notification_chain,
    get_plow_fleet_status,
    get_road_segment_status,
    log_road_closure_record,
)
from app.mcp.maps_tools import (
    calculate_storm_travel_delay,
    get_route_detour_info,
)


def test_get_plow_fleet_status():
    raw = get_plow_fleet_status("Central")
    data = json.loads(raw)
    assert data["district_filter"] == "Central"
    assert data["total_units_reported"] >= 2
    assert any("Turnagain Pass" in u["location_desc"] for u in data["units"])


def test_dispatch_plow_unit():
    raw = dispatch_plow_unit("PLOW-401", "Seward Highway (AK-1)", 60.0, 75.0, task_type="plow_and_sand", priority=1)
    data = json.loads(raw)
    assert data["status"] == "success"
    assert "DISPATCH-ADS-" in data["dispatch_order_id"]
    assert data["unit_id"] == "PLOW-401"


def test_get_road_segment_status():
    raw = get_road_segment_status("Seward Highway", "Turnagain Pass")
    data = json.loads(raw)
    assert data["segments_found"] >= 1
    segment = data["data"][0]
    assert "Turnagain Pass" in segment["pass_name"]
    assert segment["priority_level"] == 1


def test_log_road_closure_with_8hr_rule():
    raw = log_road_closure_record(
        highway_name="Richardson Highway (AK-4)",
        start_mp=15.0,
        end_mp=40.0,
        direction="Both Directions",
        reason="Heavy avalanche debris at Keystone Canyon",
        authorizing_official="Superintendent J. Vance",
        estimated_reopening="Tomorrow 12:00 AKST",
        is_strahnet=True,
        duration_hours_expected=12.0,
    )
    data = json.loads(raw)
    assert "ADS-CLOSURE-" in data["closure_event_id"]
    assert data["eight_hour_fhwa_escalation_triggered"] is True
    assert "FHWA" in data["mandatory_action"]


def test_get_mandatory_notification_chain_under_8hr():
    raw = get_mandatory_notification_chain("Parks Highway", is_closure=True, estimated_duration_hours=3.0, is_strahnet=True)
    data = json.loads(raw)
    assert data["eight_hour_fhwa_escalation_required"] is False
    assert len(data["phase_1_immediate_notifications"]) >= 5


def test_get_mandatory_notification_chain_over_8hr():
    raw = get_mandatory_notification_chain("Seward Highway", is_closure=True, estimated_duration_hours=9.0, is_strahnet=True)
    data = json.loads(raw)
    assert data["eight_hour_fhwa_escalation_required"] is True
    assert any("FHWA" in item["agency"] for item in data["phase_2_interagency_notifications"])


def test_maps_detour_seward_hwy_no_detour():
    raw = get_route_detour_info("Anchorage", "Seward", "Seward Highway")
    data = json.loads(raw)
    corridor = data["corridor_data"]
    assert corridor["alternate_road_detour"] is None
    assert "No alternate overland road exists" in corridor["detour_note"]


def test_calculate_storm_travel_delay():
    raw = calculate_storm_travel_delay(distance_miles=120.0, condition_severity="difficult")
    data = json.loads(raw)
    assert data["safe_operating_speed_mph"] == 30.0
    assert data["storm_transit_hours"] == 4.0
