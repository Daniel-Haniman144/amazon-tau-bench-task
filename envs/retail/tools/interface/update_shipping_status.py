import json
from typing import Any, Dict
from envs.tool import Tool


class UpdateShippingStatus(Tool):
    @staticmethod
    def invoke(
        data: Dict[str, Any],
        shipping_id: str,
        new_status: str
    ) -> str:
        if not isinstance(data, dict):
            return json.dumps({"success": False, "error": "Halt: Invalid data format"})
        shipping_records = data.get("shipping", {})
        if shipping_id not in shipping_records:
            return json.dumps({"success": False, "error": "Halt: Shipping not found"})
        shipping = shipping_records[shipping_id]
        old_status = shipping.get("status")
        if old_status == new_status:
            return json.dumps({
                "success": False,
                "error": "Halt: Shipping already has this status"
            })
        shipping["status"] = new_status

        return json.dumps({
            "success": True,
            "shipping_id": shipping_id,
            "old_status": old_status,
            "new_status": new_status
        })

    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "update_shipping_status",
                "description": "Update shipping status",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "shipping_id": {"type": "string"},
                        "new_status": {"type": "string"}
                    },
                    "required": ["shipping_id", "new_status"]
                }
            }
        }
