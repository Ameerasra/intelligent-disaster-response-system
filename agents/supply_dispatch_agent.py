
from utils.risk_calculator import calculate_priority_score
from communication.message import Performative


class SupplyDispatchAgent:
    def __init__(self, message_log):
        self.agent_name = "Supply Dispatch Agent"
        self.message_log = message_log
        self.prioritized_incidents = []
        self.allocation_results = []

    def prioritize_incidents(self, incidents):
        self.prioritized_incidents = []

        for incident in incidents:
            score = calculate_priority_score(incident)

            self.prioritized_incidents.append({
                "incident": incident,
                "priority_score": score
            })

        self.prioritized_incidents.sort(
            key=lambda item: item["priority_score"],
            reverse=True
        )

        return self.prioritized_incidents

    def allocate_resources(self, resources, route_agent):
        self.allocation_results = []

        for item in self.prioritized_incidents:
            incident = item["incident"]

            for resource in resources:

                if incident.remaining_demand <= 0:
                    break

                if not resource.available:
                    continue

                if resource.resource_type != incident.required_resource_type:
                    continue

                # Propose the assignment before committing resources.
                self.message_log.send_message(
                    sender=self.agent_name,
                    receiver="Route Risk Evaluator Agent",
                    performative=Performative.PROPOSE,
                    content=(
                        f"Proposed assignment: {resource.resource_id} "
                        f"to {incident.incident_id}."
                    )
                )

                # Ask the Route Risk Evaluator Agent to evaluate it.
                route_result = route_agent.evaluate_allocation(
                    resource, incident
                )

                # Allocate only if the route is approved.
                if route_result["decision"] == "ACCEPT":

                    allocated = min(
                        resource.capacity,
                        incident.remaining_demand
                    )

                    resource.available = False
                    resource.assigned_incidents.append(
                        incident.incident_id
                    )

                    incident.allocated_units += allocated
                    incident.assigned_resources.append(
                        resource.resource_id
                    )

                    self.allocation_results.append({
                        "incident_id": incident.incident_id,
                        "location": incident.location,
                        "resource_id": resource.resource_id,
                        "resource_type": resource.resource_type,
                        "allocated_units": allocated,
                        "priority_score": item["priority_score"],
                        "distance_km": route_result["distance_km"],
                        "estimated_time_hours": route_result[
                            "estimated_time_hours"
                        ],
                        "risk_score": route_result["risk_score"]
                    })

            # Update the incident status after route evaluations.
            if incident.remaining_demand == 0:
                incident.status = "ALLOCATED"
            elif incident.allocated_units > 0:
                incident.status = "PARTIALLY ALLOCATED"
            else:
                incident.status = "UNALLOCATED"

        return self.allocation_results
