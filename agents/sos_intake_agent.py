import json
import math
from data.disaster_scenarios import EmergencyIncident
from communication.message import MessageLog, Performative


class SOSIntakeAgent:
    """
    Receives and validates emergency reports.
    """

    def __init__(self, message_log: MessageLog):
        self.agent_name = "SOS Intake Agent"
        self.message_log = message_log
        self.accepted_reports = []
        self.rejected_reports = []

    
    def validate_report(self, incident: EmergencyIncident):
        """
        Validates emergency report fields and rejects invalid data safely.
        """

        if not isinstance(incident, EmergencyIncident):
            return False, "Invalid emergency report format."

        # Validate text fields
        if not isinstance(incident.incident_id, str) or not incident.incident_id.strip():
            return False, "Missing or invalid incident ID."

        if not isinstance(incident.location, str) or not incident.location.strip():
            return False, "Missing or invalid emergency location."

        if not isinstance(incident.disaster_type, str) or not incident.disaster_type.strip():
            return False, "Missing or invalid disaster type."

        if incident.required_resource_type not in (
            "boat", "ambulance", "rescue_team"
        ):
            return False, "Invalid required resource type."

        # Validate numeric fields
        integer_fields = {
            "severity": incident.severity,
            "urgency": incident.urgency,
            "accessibility": incident.accessibility,
            "affected families": incident.affected_families,
            "injured people": incident.injured_people
        }

        for field_name, value in integer_fields.items():
            if isinstance(value, bool) or not isinstance(value, int):
                return False, f"{field_name.capitalize()} must be an integer."

        coordinate_fields = {
            "latitude": incident.latitude,
            "longitude": incident.longitude
        }

        for field_name, value in coordinate_fields.items():
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                return False, f"Invalid {field_name} value."

        if (
            isinstance(incident.request_time, bool)
            or not isinstance(incident.request_time, (int, float))
            or not math.isfinite(incident.request_time)
        ):
            return False, "Request time must be a valid number."

        # Validate coordinate ranges
        if not (-90 <= incident.latitude <= 90):
            return False, "Invalid latitude."

        if not (-180 <= incident.longitude <= 180):
            return False, "Invalid longitude."

        # Validate severity and urgency
        if not (1 <= incident.severity <= 5):
            return False, "Severity must be between 1 and 5."

        if not (1 <= incident.urgency <= 5):
            return False, "Urgency must be between 1 and 5."

        if not (1 <= incident.accessibility <= 5):
            return False, "Accessibility must be between 1 and 5."

        # Validate emergency demand
        if incident.affected_families < 0:
            return False, "Affected families cannot be negative."

        if incident.injured_people < 0:
            return False, "Injured people cannot be negative."

        if incident.demand_units <= 0:
            return False, "Emergency demand must be greater than zero."

        if incident.request_time < 0:
            return False, "Request time cannot be negative."

        return True, "Report is valid."

    def receive_json_report(self, json_data):
        """
        Safely receives and validates an emergency report in JSON format.
        """

        try:
            # Parse incoming JSON
            data = json.loads(json_data)

            if not isinstance(data, dict):
                return False, "JSON report must be an object."

            # Required fields
            required_fields = [
                "incident_id",
                "disaster_type",
                "location",
                "latitude",
                "longitude",
                "severity",
                "affected_families",
                "injured_people",
                "urgency",
                "accessibility",
                "required_resource_type",
                "request_time"
            ]

            # Check missing fields
            missing_fields = [
                field for field in required_fields
                if field not in data
            ]

            if missing_fields:
                return False, f"Missing fields: {', '.join(missing_fields)}"

            # Create an emergency incident
            incident = EmergencyIncident(
                incident_id=data["incident_id"],
                disaster_type=data["disaster_type"],
                location=data["location"],
                latitude=data["latitude"],
                longitude=data["longitude"],
                severity=data["severity"],
                affected_families=data["affected_families"],
                injured_people=data["injured_people"],
                urgency=data["urgency"],
                accessibility=data["accessibility"],
                required_resource_type=data["required_resource_type"],
                request_time=data["request_time"]
            )

            # Validate using the existing validation method
            is_valid, reason = self.validate_report(incident)

            if not is_valid:
                return False, reason

            return True, incident

        except json.JSONDecodeError:
            return False, "Malformed JSON: unable to parse emergency report."

        except (TypeError, ValueError):
            return False, "Invalid JSON report data."


    def receive_reports(self, incidents):
        """
        Receives a collection of emergency reports and validates them.
        """

        self.accepted_reports = []
        self.rejected_reports = []

        seen_ids = set()

        for incident in incidents:

            is_valid, reason = self.validate_report(incident)

            if incident.incident_id in seen_ids:
                is_valid = False
                reason = "Duplicate incident ID."

            if is_valid:

                seen_ids.add(incident.incident_id)
                self.accepted_reports.append(incident)

                self.message_log.send_message(
                    sender=self.agent_name,
                    receiver="Supply Dispatch Agent",
                    performative=Performative.INFORM,
                    content=(
                        f"Valid emergency report received: "
                        f"{incident.incident_id}, "
                        f"{incident.disaster_type} at "
                        f"{incident.location}. "
                        f"Demand: {incident.demand_units}."
                    )
                )

            else:

                self.rejected_reports.append({
                    "incident_id": incident.incident_id,
                    "reason": reason
                })

                self.message_log.send_message(
                    sender=self.agent_name,
                    receiver="Emergency Reporting System",
                    performative=Performative.REJECT,
                    content=(
                        f"Report rejected for "
                        f"{incident.incident_id}: {reason}"
                    )
                )

        return self.accepted_reports
