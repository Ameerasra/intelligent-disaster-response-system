
import math
import os
import requests

from dotenv import load_dotenv
from communication.message import MessageLog, Performative


class RouteRiskAgent:
    def __init__(self, message_log):
        load_dotenv()

        self.agent_name = "Route Risk Evaluator Agent"
        self.message_log = message_log
        self.route_results = []

# Stores routes that are explicitly marked as blocked.
        self.blocked_routes = set()

        self.ors_api_key = os.getenv("ORS_API_KEY")

        self.ors_url = (
            "https://api.heigit.org/openrouteservice/"
            "v2/directions/driving-car"
        )

    def calculate_distance(self, resource, incident):
        """Calculate straight-line distance using Haversine."""

        earth_radius = 6371

        lat1 = math.radians(resource.latitude)
        lon1 = math.radians(resource.longitude)
        lat2 = math.radians(incident.latitude)
        lon2 = math.radians(incident.longitude)

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = (
            math.sin(dlat / 2) ** 2
            + math.cos(lat1)
            * math.cos(lat2)
            * math.sin(dlon / 2) ** 2
        )

        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

        return earth_radius * c

    def get_ors_route(self, resource, incident):
        """Retrieve real road distance and duration from ORS."""

        if not self.ors_api_key:
            return None

        headers = {
            "Authorization": self.ors_api_key,
            "Content-Type": "application/json"
        }

        # ORS expects coordinates in [longitude, latitude] order.
        payload = {
            "coordinates": [
                [resource.longitude, resource.latitude],
                [incident.longitude, incident.latitude]
            ]
        }

        try:
            response = requests.post(
                self.ors_url,
                json=payload,
                headers=headers,
                timeout=20
            )

            response.raise_for_status()

            data = response.json()
            summary = data["routes"][0]["summary"]

            return {
                "distance_km": summary["distance"] / 1000,
                "estimated_time_hours": summary["duration"] / 3600
            }

        except requests.exceptions.RequestException as error:

            print(
                f"\nORS ERROR: "
                f"{resource.resource_id} -> {incident.incident_id}"
            )

            if error.response is not None:
                print("Status:", error.response.status_code)
                print("Details:", error.response.text[:1000])
            else:
                print("Details:", str(error))

            print("Using offline calculation.")

            return None

        except (KeyError, IndexError, ValueError) as error:

            print("Unexpected ORS response:", error)
            print("Using offline calculation.")

            return None

    def block_route(self, resource_id, incident_id):
        """Mark a resource-to-incident route as blocked."""
        self.blocked_routes.add((resource_id, incident_id))


    def unblock_route(self, resource_id, incident_id):
        """Remove a route from the blocked-route list."""
        self.blocked_routes.discard((resource_id, incident_id))

    def evaluate_route(self, resource, incident):

        # Check whether this route has been explicitly blocked.
        route_key = (resource.resource_id, incident.incident_id)

        if route_key in self.blocked_routes:
            return {
                "incident_id": incident.incident_id,
                "resource_id": resource.resource_id,
                "distance_km": None,
                "estimated_time_hours": None,
                "road_condition": None,
                "risk_score": 100,
                "route_source": "Blocked Route Registry",
                "decision": "REJECT",
                "reason": "Route is blocked."
            }

        # Boats cannot use the driving-car routing profile.
        is_boat = resource.resource_id.upper().startswith("BOAT")

        ors_route = None

        if not is_boat:
            ors_route = self.get_ors_route(resource, incident)

        if ors_route:
            distance = ors_route["distance_km"]
            estimated_time = ors_route["estimated_time_hours"]
            route_source = "OpenRouteService"
        else:
            distance = self.calculate_distance(resource, incident)
            estimated_time = distance / 40

            route_source = (
                "Offline Haversine (Boat)"
                if is_boat
                else "Offline Haversine (Fallback)"
            )

        # Simulated disaster road conditions.
        road_condition = (
            (len(resource.resource_id) * 7
            + len(incident.incident_id) * 3) % 5
            + 1
        )

        road_risk = road_condition * 12

        risk_score = min(100, (distance / 2) + road_risk)

        accepted = risk_score <= 60

        return {
            "incident_id": incident.incident_id,
            "resource_id": resource.resource_id,
            "distance_km": round(distance, 2),
            "estimated_time_hours": round(estimated_time, 2),
            "road_condition": road_condition,
            "risk_score": round(risk_score, 2),
            "route_source": route_source,
            "decision": "ACCEPT" if accepted else "REJECT",
            "reason": (
                None if accepted else "Route risk exceeds the permitted threshold."
            )
        }

    def evaluate_allocation(self, resource, incident):

        result = self.evaluate_route(resource, incident)

        self.route_results.append(result)

        if result["decision"] == "ACCEPT":

            self.message_log.send_message(
                sender=self.agent_name,
                receiver="Supply Dispatch Agent",
                performative=Performative.ACCEPT,
                content=(
                    f"Route approved for {resource.resource_id} "
                    f"to {incident.incident_id}. "
                    f"Distance: {result['distance_km']} km. "
                    f"Risk score: {result['risk_score']}. "
                    f"Source: {result['route_source']}."
                )
            )

        else:

            self.message_log.send_message(
                sender=self.agent_name,
                receiver="Supply Dispatch Agent",
                performative=Performative.REJECT,
                content=(
                    f"Route rejected for {resource.resource_id} "
                    f"to {incident.incident_id}. "
                    f"Reason: {result.get('reason', 'Route rejected')}. "
                    f"Distance: {result['distance_km']} km. "
                    f"Risk score: {result['risk_score']}. "
                    f"Source: {result['route_source']}."
                )
            )

        return result
