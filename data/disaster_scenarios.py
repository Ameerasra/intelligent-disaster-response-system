
import random
from dataclasses import dataclass, field
from typing import List


@dataclass
class EmergencyIncident:
    """
    Represents an emergency reported from a disaster-affected location.
    """

    incident_id: str
    disaster_type: str
    location: str

    latitude: float
    longitude: float

    severity: int
    affected_families: int
    injured_people: int
    urgency: int
    accessibility: int

    required_resource_type: str
    request_time: float

    status: str = "PENDING"
    allocated_units: int = 0
    assigned_resources: List[str] = field(default_factory=list)

    @property
    def demand_units(self):
        """
        Returns the number of units that the incident requires.

        Ambulances are allocated according to injured people.
        Other rescue resources are allocated according to families.
        """
        if self.required_resource_type == "ambulance":
            return self.injured_people

        return self.affected_families

    @property
    def remaining_demand(self):
        """Returns the number of units still waiting for assistance."""
        return max(0, self.demand_units - self.allocated_units)


@dataclass
class RescueResource:
    """
    Represents a rescue resource available for disaster response.
    """

    resource_id: str
    resource_type: str
    capacity: int

    latitude: float
    longitude: float

    available: bool = True
    assigned_incidents: List[str] = field(default_factory=list)


def create_disaster_scenario():
    """
    Creates the original predefined disaster scenario.

    All values are demonstration data, not live emergency reports.
    """

    incidents = [

        EmergencyIncident(
            incident_id="INC001",
            disaster_type="Flood",
            location="Chilaw",
            latitude=7.5758,
            longitude=79.7953,
            severity=5,
            affected_families=30,
            injured_people=4,
            urgency=5,
            accessibility=5,
            required_resource_type="boat",
            request_time=0.0
        ),

        EmergencyIncident(
            incident_id="INC002",
            disaster_type="Landslide",
            location="Nuwara Eliya",
            latitude=6.9497,
            longitude=80.7891,
            severity=5,
            affected_families=20,
            injured_people=8,
            urgency=5,
            accessibility=4,
            required_resource_type="rescue_team",
            request_time=0.5
        ),

        EmergencyIncident(
            incident_id="INC003",
            disaster_type="Flood",
            location="Puttalam",
            latitude=8.0362,
            longitude=79.8283,
            severity=4,
            affected_families=18,
            injured_people=2,
            urgency=4,
            accessibility=3,
            required_resource_type="boat",
            request_time=1.0
        ),

        EmergencyIncident(
            incident_id="INC004",
            disaster_type="Medical Emergency",
            location="Anuradhapura",
            latitude=8.3114,
            longitude=80.4037,
            severity=4,
            affected_families=5,
            injured_people=12,
            urgency=5,
            accessibility=2,
            required_resource_type="ambulance",
            request_time=1.5
        ),

        EmergencyIncident(
            incident_id="INC005",
            disaster_type="Flood",
            location="Kurunegala",
            latitude=7.4863,
            longitude=80.3647,
            severity=3,
            affected_families=12,
            injured_people=1,
            urgency=3,
            accessibility=2,
            required_resource_type="rescue_team",
            request_time=2.0
        ),

        EmergencyIncident(
            incident_id="INC006",
            disaster_type="Flood",
            location="Puttalam",
            latitude=8.0362,
            longitude=79.8283,
            severity=5,
            affected_families=49,
            injured_people=4,
            urgency=5,
            accessibility=5,
            required_resource_type="boat",
            request_time=0.0
        )
    ]

    resources = [

        RescueResource(
            resource_id="BOAT001",
            resource_type="boat",
            capacity=20,
            latitude=7.4900,
            longitude=79.9000
        ),

        RescueResource(
            resource_id="BOAT002",
            resource_type="boat",
            capacity=15,
            latitude=8.0000,
            longitude=79.8500
        ),

        RescueResource(
            resource_id="BOAT003",
            resource_type="boat",
            capacity=30,
            latitude=8.0000,
            longitude=79.8500
        ),

        RescueResource(
            resource_id="AMB001",
            resource_type="ambulance",
            capacity=10,
            latitude=8.3000,
            longitude=80.4000
        ),

        RescueResource(
            resource_id="AMB002",
            resource_type="ambulance",
            capacity=8,
            latitude=7.5000,
            longitude=80.3600
        ),

        RescueResource(
            resource_id="TEAM001",
            resource_type="rescue_team",
            capacity=15,
            latitude=6.9700,
            longitude=80.7700
        ),

        RescueResource(
            resource_id="TEAM002",
            resource_type="rescue_team",
            capacity=10,
            latitude=7.4800,
            longitude=80.3500
        )
    ]

    return incidents, resources



def generate_random_scenario(
    incident_count=6,
    resource_count=7,
    seed=None
):
    """
    Generates a balanced random simulated disaster scenario.

    All generated information is demonstration data, not live data.
    """

    if not isinstance(incident_count, int) or isinstance(incident_count, bool):
        raise ValueError("Incident count must be a whole number.")

    if not isinstance(resource_count, int) or isinstance(resource_count, bool):
        raise ValueError("Resource count must be a whole number.")

    if incident_count < 1:
        raise ValueError("At least one incident is required.")

    if resource_count < 3:
        raise ValueError("At least three resources are required.")

    rng = random.Random(seed)

    locations = {
        "Chilaw": (7.5758, 79.7953),
        "Puttalam": (8.0362, 79.8283),
        "Nuwara Eliya": (6.9497, 80.7891),
        "Anuradhapura": (8.3114, 80.4037),
        "Kurunegala": (7.4863, 80.3647),
        "Kandy": (7.2906, 80.6337),
        "Gampaha": (7.0873, 80.0144),
        "Ratnapura": (6.7056, 80.3847),
        "Badulla": (6.9934, 81.0550),
        "Matara": (5.9549, 80.5550)
    }

    location_names = list(locations.keys())

    disaster_types = [
        ("Flood", "boat"),
        ("Landslide", "rescue_team"),
        ("Medical Emergency", "ambulance")
    ]

    # Generate incidents with moderate demand.
    incidents = []

    for i in range(1, incident_count + 1):

        location = rng.choice(location_names)
        latitude, longitude = locations[location]

        disaster_type, resource_type = rng.choice(disaster_types)

        if resource_type == "ambulance":
            affected_families = rng.randint(3, 10)
            injured_people = rng.randint(2, 8)
        else:
            affected_families = rng.randint(5, 25)
            injured_people = rng.randint(1, 6)

        incident = EmergencyIncident(
            incident_id=f"RND-INC{i:03d}",
            disaster_type=disaster_type,
            location=location,
            latitude=latitude,
            longitude=longitude,
            severity=rng.randint(2, 5),
            affected_families=affected_families,
            injured_people=injured_people,
            urgency=rng.randint(2, 5),
            accessibility=rng.randint(2, 5),
            required_resource_type=resource_type,
            request_time=round(rng.uniform(0, 5), 2)
        )

        incidents.append(incident)

    # Ensure at least one resource of each type.
    resource_types = [
        "boat",
        "ambulance",
        "rescue_team"
    ]

    for _ in range(resource_count - 3):
        resource_types.append(
            rng.choice(["boat", "ambulance", "rescue_team"])
        )

    rng.shuffle(resource_types)

    resources = []

    # Distribute resources near the simulated incident locations.
    for i, resource_type in enumerate(resource_types, start=1):

        incident = rng.choice(incidents)

        # Give each resource a slightly different position.
        latitude = incident.latitude + rng.uniform(-0.025, 0.025)
        longitude = incident.longitude + rng.uniform(-0.025, 0.025)

        if resource_type == "boat":
            prefix = "BOAT"
        elif resource_type == "ambulance":
            prefix = "AMB"
        else:
            prefix = "TEAM"

        same_type_count = sum(
            1 for resource in resources
            if resource.resource_type == resource_type
        ) + 1

        resource = RescueResource(
            resource_id=f"{prefix}-RND{same_type_count:03d}",
            resource_type=resource_type,
            capacity=rng.randint(15, 30),
            latitude=round(latitude, 6),
            longitude=round(longitude, 6),
            available=True
        )

        resources.append(resource)

    return incidents, resources

