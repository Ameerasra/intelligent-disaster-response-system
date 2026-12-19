
from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END


class DisasterState(TypedDict, total=False):
    incidents: list
    resources: list
    accepted_incidents: list
    prioritized_incidents: list
    allocations: list
    route_results: list
    message_log: Any


def build_disaster_graph(sos_agent, dispatch_agent, route_agent):

    # Node 1: Receive and validate emergency reports.
    def intake_node(state: DisasterState):
        accepted = sos_agent.receive_reports(
            state["incidents"]
        )

        return {
            "accepted_incidents": accepted
        }

    # Node 2: Prioritize validated emergency reports.
    def prioritization_node(state: DisasterState):
        prioritized = dispatch_agent.prioritize_incidents(
            state["accepted_incidents"]
        )

        return {
            "prioritized_incidents": prioritized
        }

    # Node 3: Dispatch resources and evaluate their routes.
    def dispatch_node(state: DisasterState):
        allocations = dispatch_agent.allocate_resources(
            state["resources"],
            route_agent
        )

        return {
            "allocations": allocations,
            "route_results": route_agent.route_results
        }

    # Node 4: Collect the completed simulation results.
    def results_node(state: DisasterState):
        print("\nLangGraph workflow completed successfully.")

        return {
            "message_log": state["message_log"]
        }

    # Build the LangGraph state machine.
    workflow = StateGraph(DisasterState)

    workflow.add_node("intake", intake_node)
    workflow.add_node("prioritization", prioritization_node)
    workflow.add_node("dispatch", dispatch_node)
    workflow.add_node("results", results_node)

    # Define the execution sequence.
    workflow.add_edge(START, "intake")
    workflow.add_edge("intake", "prioritization")
    workflow.add_edge("prioritization", "dispatch")
    workflow.add_edge("dispatch", "results")
    workflow.add_edge("results", END)

    return workflow.compile()
