
import unittest
import requests
from unittest.mock import patch

from data.disaster_scenarios import create_disaster_scenario
from communication.message import MessageLog

from agents.sos_intake_agent import SOSIntakeAgent
from agents.supply_dispatch_agent import SupplyDispatchAgent
from agents.route_risk_agent import RouteRiskAgent

from utils.risk_calculator import calculate_priority_score
from utils.performance_metrics import calculate_performance_metrics


class TestDisasterResponseSystem(unittest.TestCase):

    def setUp(self):
        self.incidents, self.resources = create_disaster_scenario()
        self.message_log = MessageLog()

    def calculate_expected_demand(self):
        """Calculate total demand dynamically from incident data."""
        total = 0

        for incident in self.incidents:
            if incident.required_resource_type == "ambulance":
                total += incident.injured_people
            else:
                total += incident.affected_families

        return total

    # --------------------------------------------------
    # SOS INTAKE AGENT TESTS
    # --------------------------------------------------

    def test_emergency_reports_are_validated(self):
        agent = SOSIntakeAgent(self.message_log)

        accepted = agent.receive_reports(self.incidents)

        self.assertEqual(len(accepted), len(self.incidents))
        self.assertEqual(len(agent.rejected_reports), 0)

    def test_duplicate_incident_is_rejected(self):
        agent = SOSIntakeAgent(self.message_log)

        accepted = agent.receive_reports([
            self.incidents[0],
            self.incidents[0]
        ])

        self.assertEqual(len(accepted), 1)
        self.assertEqual(len(agent.rejected_reports), 1)

    def test_invalid_severity_type_is_rejected(self):
        agent = SOSIntakeAgent(self.message_log)

        incident = self.incidents[0]
        incident.severity = "high"

        accepted = agent.receive_reports([incident])

        self.assertEqual(len(accepted), 0)
        self.assertIn(
            "Severity must be an integer.",
            agent.rejected_reports[0]["reason"]
        )

    def test_out_of_range_latitude_is_rejected(self):
        agent = SOSIntakeAgent(self.message_log)

        incident = self.incidents[0]
        incident.latitude = 150

        accepted = agent.receive_reports([incident])

        self.assertEqual(len(accepted), 0)
        self.assertEqual(
            agent.rejected_reports[0]["reason"],
            "Invalid latitude."
        )

    def test_malformed_json_is_rejected(self):
        agent = SOSIntakeAgent(self.message_log)

        success, result = agent.receive_json_report(
            '{"incident_id": "INC007", "severity": 5,'
        )

        self.assertFalse(success)
        self.assertIn("Malformed JSON", result)

    def test_valid_json_is_accepted(self):
        agent = SOSIntakeAgent(self.message_log)

        valid_json = """
        {
            "incident_id": "INC007",
            "disaster_type": "Flood",
            "location": "Puttalam",
            "latitude": 8.0362,
            "longitude": 79.8283,
            "severity": 5,
            "affected_families": 25,
            "injured_people": 3,
            "urgency": 5,
            "accessibility": 3,
            "required_resource_type": "boat",
            "request_time": 3
        }
        """

        success, result = agent.receive_json_report(valid_json)

        self.assertTrue(success)
        self.assertEqual(result.incident_id, "INC007")

    # --------------------------------------------------
    # SUPPLY DISPATCH AGENT TESTS
    # --------------------------------------------------

    def test_priority_score_is_within_range(self):
        score = calculate_priority_score(self.incidents[0])

        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 100)

    def test_incidents_are_prioritized(self):
        agent = SupplyDispatchAgent(self.message_log)

        prioritized = agent.prioritize_incidents(self.incidents)

        scores = [
            item["priority_score"]
            for item in prioritized
        ]

        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_resource_capacity_is_not_exceeded(self):
        incident = self.incidents[0]
        resource = self.resources[0]

        incident.affected_families = 50
        incident.allocated_units = 0
        incident.assigned_resources = []

        resource.capacity = 15
        resource.available = True
        resource.assigned_incidents = []

        class MockRouteAgent:
            def evaluate_allocation(self, resource, incident):
                return {
                    "decision": "ACCEPT",
                    "distance_km": 10,
                    "estimated_time_hours": 0.5,
                    "risk_score": 20
                }

        agent = SupplyDispatchAgent(self.message_log)
        agent.prioritize_incidents([incident])

        result = agent.allocate_resources(
            [resource],
            MockRouteAgent()
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(incident.allocated_units, 15)
        self.assertLessEqual(
            incident.allocated_units,
            resource.capacity
        )
        self.assertFalse(resource.available)

    def test_unavailable_resource_is_not_assigned(self):
        incident = self.incidents[0]
        resource = self.resources[0]

        incident.allocated_units = 0
        incident.assigned_resources = []
        resource.available = False

        class MockRouteAgent:
            def evaluate_allocation(self, resource, incident):
                return {
                    "decision": "ACCEPT",
                    "distance_km": 10,
                    "estimated_time_hours": 0.5,
                    "risk_score": 20
                }

        agent = SupplyDispatchAgent(self.message_log)
        agent.prioritize_incidents([incident])

        result = agent.allocate_resources(
            [resource],
            MockRouteAgent()
        )

        self.assertEqual(result, [])
        self.assertEqual(incident.allocated_units, 0)

    # --------------------------------------------------
    # ROUTE RISK AGENT TESTS
    # --------------------------------------------------

    def test_high_risk_route_is_rejected(self):
        route_agent = RouteRiskAgent(self.message_log)

        # Keep this test independent of the external ORS service.
        route_agent.get_ors_route = lambda resource, incident: None

        resource = next(
            r for r in self.resources
            if r.resource_id == "TEAM002"
        )

        incident = next(
            i for i in self.incidents
            if i.incident_id == "INC002"
        )

        result = route_agent.evaluate_route(resource, incident)

        self.assertEqual(result["decision"], "REJECT")
        self.assertGreater(result["risk_score"], 60)

    def test_blocked_route_is_rejected(self):
        route_agent = RouteRiskAgent(self.message_log)

        resource = self.resources[0]
        incident = self.incidents[0]

        route_agent.block_route(
            resource.resource_id,
            incident.incident_id
        )

        result = route_agent.evaluate_allocation(
            resource,
            incident
        )

        self.assertEqual(result["decision"], "REJECT")
        self.assertEqual(result["reason"], "Route is blocked.")
        self.assertEqual(
            result["route_source"],
            "Blocked Route Registry"
        )

    def test_network_failure_uses_offline_fallback(self):
        route_agent = RouteRiskAgent(self.message_log)

        route_agent.ors_api_key = "TEST_KEY"

        resource = next(
            r for r in self.resources
            if r.resource_id == "TEAM001"
        )

        incident = next(
            i for i in self.incidents
            if i.incident_id == "INC002"
        )

        with patch(
            "agents.route_risk_agent.requests.post",
            side_effect=requests.exceptions.ConnectionError(
                "Simulated network outage"
            )
        ):
            result = route_agent.evaluate_route(
                resource,
                incident
            )

        self.assertEqual(
            result["route_source"],
            "Offline Haversine (Fallback)"
        )
        self.assertIsNotNone(result["distance_km"])
        self.assertIsNotNone(result["estimated_time_hours"])

    # --------------------------------------------------
    # PERFORMANCE METRICS TESTS
    # --------------------------------------------------

    def test_performance_metrics(self):
        metrics = calculate_performance_metrics(
            self.incidents,
            []
        )

        expected_demand = self.calculate_expected_demand()

        self.assertEqual(metrics["total_demand"], expected_demand)
        self.assertEqual(metrics["allocated_demand"], 0)
        self.assertEqual(metrics["stranded_demand"], expected_demand)

        expected_percentage = (
            100.0 if expected_demand > 0 else 0.0
        )

        self.assertAlmostEqual(
            metrics["stranded_percentage"],
            expected_percentage
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
