
import math


def calculate_priority_score(incident):
    """
    Calculates an emergency priority score from 0 to 100.

    Higher scores indicate higher response priority.
    """

    severity_score = (incident.severity / 5) * 30

    urgency_score = (incident.urgency / 5) * 25

    family_score = min(
        incident.affected_families / 30, 1
    ) * 20

    injury_score = min(
        incident.injured_people / 10, 1
    ) * 15

    accessibility_score = (
        incident.accessibility / 5
    ) * 10

    total_score = (
        severity_score
        + urgency_score
        + family_score
        + injury_score
        + accessibility_score
    )

    return round(total_score, 2)
