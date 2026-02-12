from tau_bench.types import Action, Task

INTERFACE_4_TEST = [
    Task(
        annotator="1",
        user_id="1",
        instruction=(
            "You are Melissa Jones (melissa.jones@outlook.com), an Incident Manager. "
            "You need to update the escalation status for the incident with incident_number:'INC0000001' "
            "to approved and add a work note documenting the approval decision with the text "
            "'Escalation approved for Hardware: Server temperature warning' and the type 'progress_update'."
        ),
        actions=[
            Action(name="lookup_parties", kwargs={
                "entity_type": "users",
                "filters": {
                    "email": "melissa.jones@outlook.com"
                }
            }),
            Action(name="lookup_incident_tracking", kwargs={
                "entity_type": "incidents",
                "filters": {
                    "incident_number": "INC0000001"
                }
            }),
            Action(name="lookup_coordination", kwargs={
                "entity_type": "escalations",
                "filters": {
                    "incident_id": "1"
                }
            }),
            Action(name="address_escalations", kwargs={
                "action": "update",
                "escalation_id": "1",
                "escalation_data": {
                    "status": "approved"
                }
            }),
            Action(name="address_work_notes", kwargs={
                "action": "create",
                "note_data": {
                    "incident_id": "1",
                    "note_text": "Escalation approved for Hardware: Server temperature warning",
                    "note_type": "progress_update",
                    "created_by": "1"
                }
            })
        ],
        outputs=[]
    )
]