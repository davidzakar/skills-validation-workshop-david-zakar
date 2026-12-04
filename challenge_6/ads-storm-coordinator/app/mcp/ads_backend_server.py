#!/usr/bin/env python3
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

"""Custom FastMCP Server exposing Alaska Department of Snow (ADS) backend databases.

Provides tools for:
- Fleet status and plow tracking
- Real-time road segment condition queries
- Formal highway closure logging per Alaska DOT P&P 07.05.070
- Mandatory inter-agency notification chain generation
- Plow and rotary blower dispatching
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from mcp.server.mcpserver import MCPServer

# Initialize MCPServer instance
server = MCPServer("ads-backend-systems-mcp")

# In-memory mock database of ADS fleet and road network
PLOW_FLEET_DB: Dict[str, Dict[str, Any]] = {
    "PLOW-401": {
        "unit_id": "PLOW-401",
        "type": "Tandem Axle Snowplow with Wing Blade",
        "district": "Central",
        "assigned_highway": "Seward Highway (AK-1)",
        "current_mp": 72.0,
        "location_desc": "Turnagain Pass Northbound",
        "status": "Active Plowing & Sanding",
        "operator": "Dave Miller (Shift Hr 4/12)",
        "sand_level_percent": 65,
        "fuel_level_percent": 80,
        "blade_condition": "Good",
    },
    "PLOW-402": {
        "unit_id": "PLOW-402",
        "type": "Tandem Axle Snowplow with Wing Blade",
        "district": "Central",
        "assigned_highway": "Seward Highway (AK-1)",
        "current_mp": 55.0,
        "location_desc": "Girdwood Depot / Turnagain Arm",
        "status": "Refilling Sand / Standby",
        "operator": "Sarah Jenkins (Shift Hr 2/12)",
        "sand_level_percent": 100,
        "fuel_level_percent": 95,
        "blade_condition": "Good",
    },
    "BLOWER-101": {
        "unit_id": "BLOWER-101",
        "type": "Heavy Rotary Snowblower (3000 Ton/Hr)",
        "district": "Central",
        "assigned_highway": "Seward Highway (AK-1)",
        "current_mp": 68.5,
        "location_desc": "Turnagain Pass Maintenance Station",
        "status": "On Standby for Avalanche Clearance",
        "operator": "Mike Kowalski (Shift Hr 3/12)",
        "sand_level_percent": 0,
        "fuel_level_percent": 90,
        "blade_condition": "Excellent",
    },
    "PLOW-703": {
        "unit_id": "PLOW-703",
        "type": "Tandem Axle Snowplow with Wing Blade",
        "district": "Northern",
        "assigned_highway": "Parks Highway (AK-3)",
        "current_mp": 185.0,
        "location_desc": "Broad Pass Summit",
        "status": "Active Plowing",
        "operator": "Tom Bradley (Shift Hr 7/12)",
        "sand_level_percent": 45,
        "fuel_level_percent": 60,
        "blade_condition": "Fair",
    },
    "PLOW-905": {
        "unit_id": "PLOW-905",
        "type": "Tandem Axle Snowplow & Spreader",
        "district": "Southcoast",
        "assigned_highway": "Richardson Highway (AK-4)",
        "current_mp": 26.0,
        "location_desc": "Thompson Pass / Keystone Canyon",
        "status": "Active Sanding / Extreme Snowpack",
        "operator": "Elena Rostova (Shift Hr 5/12)",
        "sand_level_percent": 50,
        "fuel_level_percent": 75,
        "blade_condition": "Good",
    },
}

ROAD_SEGMENTS_DB: Dict[str, Dict[str, Any]] = {
    "seward_hwy_turnagain": {
        "highway_name": "Seward Highway (AK-1)",
        "corridor": "Anchorage to Kenai Peninsula",
        "start_mp": 56.0,
        "end_mp": 79.0,
        "pass_name": "Turnagain Pass (Elev. 988 ft)",
        "condition_code": "Difficult to Very Difficult",
        "surface_status": "Heavy compact snow with 4-ft drifts and blowing snow",
        "snowfall_rate_in_hr": 2.5,
        "visibility_miles": 0.25,
        "temp_f": 14,
        "wind_mph": 42,
        "avalanche_hazard": "High (Avalanche mitigation active at MP 68-75)",
        "is_closed": False,
        "is_strahnet": True,
        "priority_level": 1,
    },
    "parks_hwy_broad_pass": {
        "highway_name": "Parks Highway (AK-3)",
        "corridor": "Wasilla to Fairbanks",
        "start_mp": 160.0,
        "end_mp": 210.0,
        "pass_name": "Broad Pass (Elev. 2,360 ft)",
        "condition_code": "Difficult",
        "surface_status": "Compact snow, icy ruts, localized blowing snow",
        "snowfall_rate_in_hr": 1.2,
        "visibility_miles": 0.75,
        "temp_f": -4,
        "wind_mph": 28,
        "avalanche_hazard": "Moderate",
        "is_closed": False,
        "is_strahnet": True,
        "priority_level": 1,
    },
    "richardson_hwy_thompson": {
        "highway_name": "Richardson Highway (AK-4)",
        "corridor": "Valdez to Glennallen",
        "start_mp": 12.0,
        "end_mp": 45.0,
        "pass_name": "Thompson Pass (Elev. 2,805 ft)",
        "condition_code": "Very Difficult / Avalanche Warning",
        "surface_status": "Continuous snowdrifts exceeding 6 ft, zero visibility in gusts",
        "snowfall_rate_in_hr": 3.8,
        "visibility_miles": 0.1,
        "temp_f": 8,
        "wind_mph": 55,
        "avalanche_hazard": "Extreme (Keystone Canyon MP 14-17 and MP 26-38 high slide danger)",
        "is_closed": False,
        "is_strahnet": True,
        "priority_level": 1,
    },
    "dalton_hwy_atigun": {
        "highway_name": "Dalton Highway (AK-11)",
        "corridor": "Livengood to Prudhoe Bay / Deadhorse",
        "start_mp": 235.0,
        "end_mp": 255.0,
        "pass_name": "Atigun Pass (Elev. 4,739 ft / Continental Divide)",
        "condition_code": "Impassable / Severe Whiteout",
        "surface_status": "Deep packed drifts, sheet ice on steep grades, extreme wind chill",
        "snowfall_rate_in_hr": 2.0,
        "visibility_miles": 0.05,
        "temp_f": -28,
        "wind_mph": 60,
        "avalanche_hazard": "High",
        "is_closed": True,
        "is_strahnet": True,
        "priority_level": 1,
    },
}

CLOSURE_LOGS: List[Dict[str, Any]] = []


@server.tool()
def get_plow_fleet_status(district: str = "all") -> str:
    """Retrieves real-time status, locations, sand levels, and operators for all ADS snowplow units.

    Args:
        district: Filter by district ('Central', 'Northern', 'Southcoast', or 'all').

    Returns:
        JSON string containing active snowplow units and their operational readiness.
    """
    results = []
    for unit_id, unit in PLOW_FLEET_DB.items():
        if district.lower() == "all" or unit["district"].lower() == district.lower():
            results.append(unit)

    return json.dumps({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_units_reported": len(results),
        "district_filter": district,
        "units": results,
    }, indent=2)


@server.tool()
def dispatch_plow_unit(
    unit_id: str,
    highway_name: str,
    start_mp: float,
    end_mp: float,
    task_type: str = "plow_and_sand",
    priority: int = 1,
) -> str:
    """Dispatches or reassigns an ADS plow unit to a critical highway pass or storm sector.

    Args:
        unit_id: The plow identifier (e.g., 'PLOW-401', 'PLOW-402', 'BLOWER-101').
        highway_name: Target highway (e.g., 'Seward Highway (AK-1)').
        start_mp: Beginning milepost for maintenance operation.
        end_mp: Ending milepost for maintenance operation.
        task_type: Type of task ('plow_and_sand', 'rotary_blower_clearing', 'patrol_and_spot_sand').
        priority: Priority level (1=Emergency NHS Corridor, 2=Regional Connector, 3=Secondary).

    Returns:
        Confirmation payload with dispatch order ID and updated unit tracking.
    """
    if unit_id not in PLOW_FLEET_DB:
        return json.dumps({
            "status": "error",
            "message": f"Unit ID '{unit_id}' not found in active fleet roster.",
        })

    unit = PLOW_FLEET_DB[unit_id]
    unit["assigned_highway"] = highway_name
    unit["current_mp"] = (start_mp + end_mp) / 2.0
    unit["status"] = f"Dispatched: {task_type} (MP {start_mp} to {end_mp})"
    unit["location_desc"] = f"En Route MP {start_mp}-{end_mp}"

    order_id = f"DISPATCH-ADS-{uuid.uuid4().hex[:6].upper()}"

    return json.dumps({
        "status": "success",
        "dispatch_order_id": order_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "unit_id": unit_id,
        "unit_type": unit["type"],
        "assigned_operator": unit["operator"],
        "target_highway": highway_name,
        "milepost_range": f"MP {start_mp} to MP {end_mp}",
        "task_type": task_type,
        "priority_level": priority,
        "safety_notes": "Maintain 2-unit convoy protocol in whiteout conditions per ADS standards.",
    }, indent=2)


@server.tool()
def get_road_segment_status(highway_name: str, landmark_or_pass: str = "") -> str:
    """Queries live surface conditions, snow depth, wind, visibility, and closure state for Alaska highways.

    Args:
        highway_name: Highway name (e.g., 'Seward Highway', 'Parks Highway', 'Richardson Highway', 'Dalton Highway').
        landmark_or_pass: Optional pass or landmark name (e.g., 'Turnagain Pass', 'Thompson Pass', 'Broad Pass', 'Atigun Pass').

    Returns:
        JSON string with real-time road conditions and hazard ratings.
    """
    hw_lower = highway_name.lower()
    lm_lower = landmark_or_pass.lower()

    matches = []
    for key, seg in ROAD_SEGMENTS_DB.items():
        if (
            hw_lower in seg["highway_name"].lower()
            or (lm_lower and lm_lower in seg["pass_name"].lower())
            or (lm_lower and lm_lower in seg["corridor"].lower())
        ):
            matches.append(seg)

    if not matches:
        # Default lookup if specific segment isn't hardcoded
        return json.dumps({
            "query_highway": highway_name,
            "status": "General Winter Conditions",
            "condition_code": "Fair to Difficult",
            "advisory": "Standard winter maintenance active. Reduced speed advised.",
            "known_segments_available": list(ROAD_SEGMENTS_DB.keys()),
        }, indent=2)

    return json.dumps({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "segments_found": len(matches),
        "data": matches,
    }, indent=2)


@server.tool()
def log_road_closure_record(
    highway_name: str,
    start_mp: float,
    end_mp: float,
    direction: str,
    reason: str,
    authorizing_official: str,
    estimated_reopening: str,
    is_strahnet: bool = True,
    duration_hours_expected: float = 4.0,
) -> str:
    """Logs a formal Highway Closure Event per Alaska DOT Policy and Procedure 07.05.070.

    Args:
        highway_name: Official highway name and route number (e.g., 'Seward Highway AK-1').
        start_mp: Beginning milepost.
        end_mp: Ending milepost.
        direction: 'Both Directions', 'Northbound Only', or 'Southbound Only'.
        reason: Cause of closure (e.g., 'Active avalanche cycle and 10ft debris across roadway').
        authorizing_official: Name and title of authorizing M&O Superintendent or Regional Director.
        estimated_reopening: Estimated Reopening Time (ERT) string (e.g., '18:00 AKST' or 'Pending daylight inspection').
        is_strahnet: Whether this is a National Highway System (NHS) or STRAHNET defense route.
        duration_hours_expected: Expected closure duration in hours.

    Returns:
        JSON string with formal closure record, event ID, and escalation flags (8-hour FHWA rule).
    """
    closure_id = f"ADS-CLOSURE-{datetime.now().year}-{uuid.uuid4().hex[:6].upper()}"
    triggers_8hr_rule = (duration_hours_expected >= 8.0) and is_strahnet

    record = {
        "closure_event_id": closure_id,
        "policy_governance": "Alaska DOT&PF P&P 07.05.070 (State Highway System Closure Reporting)",
        "timestamp_akst": datetime.now().strftime("%Y-%m-%d %H:%M:%S AKST"),
        "highway_name": highway_name,
        "milepost_range": f"MP {start_mp} to MP {end_mp}",
        "direction": direction,
        "reason": reason,
        "authorizing_official": authorizing_official,
        "estimated_reopening_time": estimated_reopening,
        "is_strahnet_or_nhs": is_strahnet,
        "duration_hours_expected": duration_hours_expected,
        "eight_hour_fhwa_escalation_triggered": triggers_8hr_rule,
        "mandatory_action": (
            "CRITICAL: 8-Hour Rule Triggered. Immediate escalation required to FHWA Alaska Division and Commissioner."
            if triggers_8hr_rule
            else "Standard P&P 07.05.070 Phase 1 immediate notifications required."
        ),
    }

    CLOSURE_LOGS.append(record)
    return json.dumps(record, indent=2)


@server.tool()
def get_mandatory_notification_chain(
    highway_name: str,
    is_closure: bool = True,
    estimated_duration_hours: float = 4.0,
    is_strahnet: bool = True,
) -> str:
    """Returns the mandatory agency notification checklist required by Alaska DOT P&P 07.05.070.

    Args:
        highway_name: Name of the impacted highway.
        is_closure: Whether the event is a full/partial road closure.
        estimated_duration_hours: Estimated closure duration in hours.
        is_strahnet: Whether the route is an NHS / STRAHNET corridor.

    Returns:
        JSON payload detailing required notifications, timeframes, and contact channels.
    """
    triggers_8hr_rule = (estimated_duration_hours >= 8.0) and is_strahnet

    phase_1 = [
        {"agency": "Alaska State Troopers (AST) Dispatch", "deadline": "< 15 minutes", "action": "Traffic perimeter control & emergency teletype"},
        {"agency": "Local Emergency Medical Services (EMS) & Fire Rescue", "deadline": "< 15 minutes", "action": "Emergency vehicle routing alert"},
        {"agency": "Alaska 511 Traveler Information System", "deadline": "< 15 minutes", "action": "Post road closure condition & warning banners on 511.alaska.gov"},
        {"agency": "Regional Public Information Officer (PIO)", "deadline": "< 15 minutes", "action": "Issue press advisory and public social broadcast"},
        {"agency": "Borough / School District Transportation Offices", "deadline": "< 15 minutes", "action": "School bus and municipal route diversion"},
    ]

    phase_2 = [
        {"agency": "Commercial Vehicle Enforcement / Alaska Trucking Association", "deadline": "< 1 hour", "action": "Freight haul and logistics advisory"},
        {"agency": "Alaska Railroad Operations", "deadline": "< 1 hour", "action": "Corridor coordination / freight rail shuttle"},
    ]

    if triggers_8hr_rule:
        phase_2.insert(0, {
            "agency": "Federal Highway Administration (FHWA) Alaska Division Office",
            "deadline": "IMMEDIATE upon 8-Hour Determination",
            "action": "Formal Federal 8-Hour Closure Report per P&P 07.05.070 Section 3.C",
        })
        phase_2.insert(1, {
            "agency": "DOT&PF Commissioner / ADS Director Briefing",
            "deadline": "IMMEDIATE",
            "action": "Executive emergency briefing & Governor's cabinet advisory",
        })

    return json.dumps({
        "highway": highway_name,
        "is_closure": is_closure,
        "estimated_duration_hours": estimated_duration_hours,
        "is_strahnet_or_nhs": is_strahnet,
        "eight_hour_fhwa_escalation_required": triggers_8hr_rule,
        "phase_1_immediate_notifications": phase_1,
        "phase_2_interagency_notifications": phase_2,
    }, indent=2)


if __name__ == "__main__":
    server.run(transport="stdio")
