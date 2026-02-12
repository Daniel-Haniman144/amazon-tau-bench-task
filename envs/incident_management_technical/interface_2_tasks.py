from tau_bench.types import Action, Task

INTERFACE_2_TEST = [
    Task(
        annotator="1",
        user_id="70",
        instruction=(
            "You are David Riggs (david.riggs@company.com), an incident manager. "
            "You want to update the incident of type software which is linked to problem "
            "(problem_number: 'PRB0000008') by reassigning it to Mary Dunn."
        ),
        actions=[
            Action(name="search_parties", kwargs={
                "entity_type": "users",
                "filters": {
                    "email": "david.riggs@company.com"
                }
            }),
            Action(name="search_incident_tracking", kwargs={
                "entity_type": "problem_tickets",
                "filters": {
                    "problem_number": "PRB0000008"
                }
            }),
            Action(name="search_incident_tracking", kwargs={
                "entity_type": "incidents",
                "filters": {
                    "category": "software",
                    "problem_id": "8"
                }
            }),
            Action(name="search_parties", kwargs={
                "entity_type": "users",
                "filters": {
                    "first_name": "Mary",
                    "last_name": "Dunn"
                }
            }),
            Action(name="handle_incidents", kwargs={
                "action": "update",
                "incident_id": "158",
                "incident_data": {
                    "assigned_to": "489"
                }
            })
        ],
        outputs=[]
    )
]