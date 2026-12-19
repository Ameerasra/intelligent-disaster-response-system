
import argparse

from data.disaster_scenarios import (
    create_disaster_scenario,
    generate_random_scenario
)
from communication.message import MessageLog

from agents.sos_intake_agent import SOSIntakeAgent
from agents.supply_dispatch_agent import SupplyDispatchAgent
from agents.route_risk_agent import RouteRiskAgent

from orchestration.disaster_graph import build_disaster_graph
from utils.performance_metrics import calculate_performance_metrics


def main():

    parser = argparse.ArgumentParser(
        description="Intelligent Disaster Response Multi-Agent System"
    )

    parser.add_argument(
        "--random",
        action="store_true",
        help="Generate a random disaster scenario"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Optional random seed for reproducible scenarios"
    )

    args = parser.parse_args()

    # Select the scenario.
    if args.random:
        incidents, resources = generate_random_scenario(seed=args.seed)
        scenario_name = "RANDOMLY GENERATED SCENARIO"
    else:
        incidents, resources = create_disaster_scenario()
        scenario_name = "ORIGINAL TESTED SCENARIO"

    print(f"\n===== {scenario_name} =====")
    print(f"Emergency Incidents: {len(incidents)}")
    print(f"Available Resources: {len(resources)}")

    message_log = MessageLog()

    sos_agent = SOSIntakeAgent(message_log)
    dispatch_agent = SupplyDispatchAgent(message_log)
    route_agent = RouteRiskAgent(message_log)

    disaster_graph = build_disaster_graph(
        sos_agent,
        dispatch_agent,
        route_agent
    )

    initial_state = {
        "incidents": incidents,
        "resources": resources,
        "message_log": message_log
    }

    print("\n===== LANGGRAPH DISASTER RESPONSE WORKFLOW =====")

    final_state = disaster_graph.invoke(initial_state)

    accepted_incidents = final_state["accepted_incidents"]
    prioritized = final_state["prioritized_incidents"]
    allocations = final_state["allocations"]
    route_results = final_state["route_results"]

    print("\n===== EMERGENCY PRIORITIZATION =====")

    for item in prioritized:
        incident = item["incident"]

        print(
            f"{incident.incident_id} | "
            f"{incident.location} | "
            f"Priority Score: {item['priority_score']}"
        )

    print("\n===== APPROVED RESOURCE ALLOCATIONS =====")

    for allocation in allocations:
        print(
            f"{allocation['resource_id']} -> "
            f"{allocation['incident_id']} | "
            f"Units: {allocation['allocated_units']} | "
            f"Distance: {allocation['distance_km']} km | "
            f"Travel Time: {allocation['estimated_time_hours']} hours | "
            f"Risk: {allocation['risk_score']}"
        )

    print("\n===== INCIDENT STATUS =====")

    for incident in accepted_incidents:
        print(
            f"{incident.incident_id} | "
            f"{incident.location} | "
            f"Allocated: {incident.allocated_units}/"
            f"{incident.demand_units} | "
            f"Status: {incident.status}"
        )

    print("\n===== ROUTE EVALUATION RESULTS =====")

    for result in route_results:
        print(
            f"{result['resource_id']} -> "
            f"{result['incident_id']} | "
            f"Risk: {result['risk_score']} | "
            f"Decision: {result['decision']}"
        )

    metrics = calculate_performance_metrics(
        accepted_incidents,
        allocations
    )

    print("\n===== SYSTEM PERFORMANCE METRICS =====")

    print(f"Total Emergency Demand: {metrics['total_demand']} units")
    print(f"Allocated Demand: {metrics['allocated_demand']} units")
    print(f"Stranded Demand: {metrics['stranded_demand']} units")
    print(f"Stranded Demand Percentage: {metrics['stranded_percentage']}%")
    print(
        "Average Estimated Travel Time: "
        f"{metrics['average_estimated_travel_time']} hours"
    )

    print("\n===== AGENT COMMUNICATION =====")
    message_log.display_messages()

    print("\nMulti-Agent Disaster Response Simulation Completed!")


if __name__ == "__main__":
    main()
