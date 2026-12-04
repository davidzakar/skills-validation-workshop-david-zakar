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

"""Google Maps & Alaska Highway Corridors Routing Tool.

Provides tools for calculating distances, pass elevations, detour feasibility,
and winter travel delays across the Alaska highway network.
"""

from __future__ import annotations

import json
from typing import Any, Dict


# Known Alaska Highway Corridor distances and pass data
ALASKA_CORRIDORS: Dict[str, Dict[str, Any]] = {
    "anchorage_to_seward": {
        "corridor": "Seward Highway (AK-1 / AK-9)",
        "distance_miles": 127.0,
        "primary_pass": "Turnagain Pass (MP 68-71, Elev. 988 ft)",
        "alternate_road_detour": None,
        "detour_note": "CRITICAL: No alternate overland road exists between Anchorage and the Kenai Peninsula. Seward Highway closure completely isolates road access to Seward, Soldotna, and Homer.",
        "typical_winter_speed_mph": 35.0,
    },
    "anchorage_to_fairbanks": {
        "corridor": "Parks Highway (AK-3)",
        "distance_miles": 358.0,
        "primary_pass": "Broad Pass (MP 195-205, Elev. 2,360 ft)",
        "alternate_road_detour": "Richardson Highway (AK-4) via Glennallen and Delta Junction (Total Distance: ~435 miles)",
        "detour_note": "Richardson Highway adds ~77 miles and transits Isabel Pass (Elev. 3,280 ft). Ensure Richardson is open before diverting traffic.",
        "typical_winter_speed_mph": 40.0,
    },
    "valdez_to_glennallen": {
        "corridor": "Richardson Highway (AK-4)",
        "distance_miles": 115.0,
        "primary_pass": "Thompson Pass (MP 12-42, Elev. 2,805 ft)",
        "alternate_road_detour": None,
        "detour_note": "No alternate road exists to Valdez. Thompson Pass closure isolates Port of Valdez overland freight.",
        "typical_winter_speed_mph": 25.0,
    },
    "fairbanks_to_deadhorse": {
        "corridor": "Dalton Highway (AK-11)",
        "distance_miles": 414.0,
        "primary_pass": "Atigun Pass (MP 244-248, Elev. 4,739 ft)",
        "alternate_road_detour": None,
        "detour_note": "No alternate road detour. North Slope oilfield supply corridor.",
        "typical_winter_speed_mph": 30.0,
    },
}


def get_route_detour_info(origin: str, destination: str, closed_highway: str = "") -> str:
    """Calculates route distance, mountain pass details, and detour options for Alaska highway travel.

    Args:
        origin: Departure city/hub (e.g., 'Anchorage', 'Fairbanks', 'Valdez', 'Deadhorse').
        destination: Arrival city/hub (e.g., 'Seward', 'Fairbanks', 'Glennallen', 'Kenai').
        closed_highway: Optional name of the closed highway corridor.

    Returns:
        JSON string detailing corridor mileage, pass elevations, and available detours.
    """
    orig = origin.lower()
    dest = destination.lower()

    matched_corridor = None
    for key, data in ALASKA_CORRIDORS.items():
        if (orig in key and dest in key) or (dest in key and orig in key):
            matched_corridor = data
            break

    if not matched_corridor:
        # Default corridor estimation
        return json.dumps({
            "route": f"{origin} to {destination}",
            "status": "Custom Alaska Route",
            "closed_corridor_noted": closed_highway,
            "guidance": "Consult regional M&O district for localized secondary bypass routes. Priority 1 corridors should be cleared first.",
        }, indent=2)

    return json.dumps({
        "route": f"{origin} to {destination}",
        "corridor_data": matched_corridor,
        "storm_recommendation": (
            "Expect 40-60% longer transit times during active blizzard warnings. Maintain 4WD/chains."
        ),
    }, indent=2)


def calculate_storm_travel_delay(distance_miles: float, condition_severity: str = "difficult") -> str:
    """Estimates transit duration and delay multipliers under winter storm conditions.

    Args:
        distance_miles: Travel distance in miles.
        condition_severity: 'fair', 'difficult', 'very_difficult', or 'impassable'.

    Returns:
        JSON summary with estimated transit time and travel advisory.
    """
    speed_map = {
        "fair": 45.0,
        "difficult": 30.0,
        "very_difficult": 18.0,
        "impassable": 0.0,
    }

    speed = speed_map.get(condition_severity.lower(), 25.0)
    if speed == 0.0:
        return json.dumps({
            "distance_miles": distance_miles,
            "condition": condition_severity,
            "status": "TRAVEL PROHIBITED / ROAD IMPASSABLE",
            "estimated_hours": "N/A",
            "advisory": "Do not attempt travel. Maintenance crews only.",
        }, indent=2)

    estimated_hours = round(distance_miles / speed, 1)
    normal_hours = round(distance_miles / 55.0, 1)
    delay_hours = max(round(estimated_hours - normal_hours, 1), 0.0)

    return json.dumps({
        "distance_miles": distance_miles,
        "condition_severity": condition_severity,
        "safe_operating_speed_mph": speed,
        "normal_transit_hours": normal_hours,
        "storm_transit_hours": estimated_hours,
        "estimated_delay_hours": delay_hours,
    }, indent=2)
