from tau_bench.types import Action, Task

INTERFACE_5_TEST = [
    Task(
        annotator="1",
        user_id="1",
        instruction=(
            "You are Melissa Jones (melissa.jones@outlook.com), an incident manager. "
            "The incident INC0000040 titled 'Network: Intermittent connectivity issues' has been "
            "resolved by your technical support team. You want to mark this incident as closed and "
            "create a post incident review draft report titled as 'Postmortem Report for INC0000040'."
        ),
        actions=[
            Action(name="get_parties", kwargs={
                "entity_type": "users",
                "filters": {
                    "first_name": "Melissa",
                    "last_name": "Jones",
                    "email": "melissa.jones@outlook.com"
                }
            }),
            Action(name="get_incident_tracking", kwargs={
                "entity_type": "incidents",
                "filters": {
                    "incident_number": "INC0000040",
                    "title": "Network: Intermittent connectivity issues"
                }
            }),
            Action(name="process_incidents", kwargs={
                "action": "update",
                "incident_data": {
                    "status": "closed"
                },
                "incident_id": "40"
            }),
            Action(name="process_incident_reports", kwargs={
                "action": "create",
                "generated_by": "1",
                "incident_id": "40",
                "report_content": "Incident 40 has been closed.",
                "report_status": "draft",
                "report_title": "Postmortem Report for INC0000040",
                "report_type": "post_incident_review"
            })
        ],
        outputs=[]
    )
]