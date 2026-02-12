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
        meta: Dict[str, Any]
    ) -> str:

        logs = data.setdefault("audit_trail", [])

        log_id = f"AUD{len(logs)+1:04}"

        record = {
            "audit_id": log_id,
            "entity": entity,
            "entity_id": entity_id,
            "action": action,
            "meta": meta
        }
        logs.append(record)

        return json.dumps({
            "success": True,
            "audit_id": log_id
        })

    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "create_new_audit_trail",
                "description": "Create audit log",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "entity": {"type": "string"},
                        "entity_id": {"type": "string"},
                        "action": {"type": "string"},
                        "meta": {"type": "object"}
                    },
                    "required": [
                        "entity",
                        "entity_id",
                        "action",
                        "meta"
                    ]
                }
            }
        }
