import json
from typing import Any, Dict
from envs.tool import Tool


class CreateNewAuditTrail(Tool):
    @staticmethod
    def invoke(
        data: Dict[str, Any],
        entity: str,
        entity_id: str,
        action: str,
        field: str,
        old_value: str,
        new_value: str
    ) -> str:

        logs = data.setdefault("audit_trail", [])
        audit_id = f"AUD{len(logs)+1:04}"

        record = {
            "audit_id": audit_id,
            "entity": entity,
            "entity_id": entity_id,
            "action": action,
            "field": field,
            "old_value": old_value,
            "new_value": new_value
        }

        logs.append(record)

        return json.dumps({
            "success": True,
            "audit_id": audit_id
        })

    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "create_new_audit_trail",
                "description": "Create audit trail record",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "entity": {"type": "string"},
                        "entity_id": {"type": "string"},
                        "action": {"type": "string"},
                        "field": {"type": "string"},
                        "old_value": {"type": "string"},
                        "new_value": {"type": "string"}
                    },
                    "required": [
                        "entity",
                        "entity_id",
                        "action",
                        "field",
                        "old_value",
                        "new_value"
                    ]
                }
            }
        }
