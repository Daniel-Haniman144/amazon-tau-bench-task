from tau_bench.types import Action, Task

INTERFACE_1_TEST = [
    Task(
        annotator="1",
        user_id="45",
        instruction=(
            "You are Derek (derek.murray@techcorp.com), an Incident Manager. "
            "You want to link the configuration item 'Network-836-dJ44' to the incident number "
            "INC0000106 titled 'Network: High latency detected'."
        ),
        actions=[
            Action(name="discover_parties", kwargs={
                "entity_type": "users",
                "filters": {
                    "email": "derek.murray@techcorp.com"
                }
            }),
            Action(name="discover_assets", kwargs={
                "entity_type": "configuration_items",
                "filters": {
                    "ci_name": "Network-836-dJ44"
                }
            }),
            Action(name="discover_incident_tracking", kwargs={
                "entity_type": "incidents",
                "filters": {
                    "incident_number": "INC0000106",
                    "title": "Network: High latency detected"
                }
            }),
            Action(name="discover_incident_tracking", kwargs={
                "entity_type": "incident_configuration_items",
                "filters": {
                    "incident_id": "106",
                    "ci_id": "34"
                }
            }),
            Action(name="manage_incidents_problems_configuration_items", kwargs={
                "action": "create",
                "entity_type": "incident_ci",
                "association_data": {
                    "incident_id": "106",
                    "ci_id": "34"
                }
            })
        ],
        outputs=[
            "derek.murray@techcorp.com",
            "INC0000106",
            "active"
        ]
    )
]