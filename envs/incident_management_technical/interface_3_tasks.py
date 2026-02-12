from tau_bench.types import Action, Task

INTERFACE_3_TEST = [
    Task(
        annotator="1",
        user_id="41",
        instruction=(
            "You are Tanner Anderson, the Incident Manager, currently hosting the Incident Bridge "
            "(Bridge Number: BRG0000033) linked to Incident (Incident Number: INC0000068), which pertains "
            "to a software performance issue presently in a 'monitoring' status. You need to close the bridge "
            "at 12:00 noon UTC on October 7, 2025, and ensure to add a work note of type 'resolution' for the "
            "parent incident."
        ),
        actions=[
            Action(name="find_parties", kwargs={
                "entity_type": "users",
                "filters": {
                    "first_name": "Tanner",
                    "last_name": "Anderson"
                }
            }),
            Action(name="find_incident_tracking", kwargs={
                "entity_type": "incidents",
                "filters": {
                    "incident_number": "INC0000068",
                    "category": "software",
                    "status": "monitoring"
                }
            }),
            Action(name="find_coordination", kwargs={
                "entity_type": "bridges",
                "filters": {
                    "bridge_number": "BRG0000033",
                    "incident_id": "68",
                    "bridge_host": "41"
                }
            }),
            Action(name="manipulate_coordinations", kwargs={
                "action": "update",
                "bridge_data": {
                    "status": "closed",
                    "end_time": "2025-10-07T12:00:00"
                },
                "bridge_id": "33",
                "entity_type": "bridge"
            }),
            Action(name="manipulate_work_notes", kwargs={
                "action": "create",
                "note_data": {
                    "incident_id": "68",
                    "note_text": "Bridge closed for the incident INC0000068 by Tanner Anderson after all activities completed.",
                    "note_type": "resolution",
                    "created_by": "41"
                }
            })
        ],
        outputs=[]
    )
]