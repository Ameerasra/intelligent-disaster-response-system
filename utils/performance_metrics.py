
def calculate_performance_metrics(incidents, allocations):

    total_demand = sum(
        incident.demand_units for incident in incidents
    )

    allocated_demand = sum(
        incident.allocated_units for incident in incidents
    )

    stranded_demand = total_demand - allocated_demand

    stranded_percentage = (
        (stranded_demand / total_demand) * 100
        if total_demand > 0 else 0
    )

    total_travel_time = sum(
        allocation["estimated_time_hours"]
        * allocation["allocated_units"]
        for allocation in allocations
    )

    average_estimated_travel_time = (
        total_travel_time / allocated_demand
        if allocated_demand > 0 else 0
    )

    return {
        "total_demand": total_demand,
        "allocated_demand": allocated_demand,
        "stranded_demand": stranded_demand,
        "stranded_percentage": round(stranded_percentage, 2),
        "average_estimated_travel_time": round(
            average_estimated_travel_time, 2
        )
    }
