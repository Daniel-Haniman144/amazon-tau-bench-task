import json
from typing import Any, Dict
from envs.tool import Tool


class UpdatePurchaseOrderStatus(Tool):
    @staticmethod
    def invoke(
        data: Dict[str, Any],
        purchase_order_id: str,
        new_status: str,
        cancel_reason: str = None
    ) -> str:
        purchase_orders = data.get("purchase_orders", {})
        if purchase_order_id not in purchase_orders:
            return json.dumps({
                "success": False,
                "error": "Halt: Purchase order not found"
            })
        po = purchase_orders[purchase_order_id]
        old_status = po.get("status")
        non_cancellable = ["delivered", "closed", "cancelled"]
        if new_status.lower() == "cancelled" and old_status.lower() in non_cancellable:
            return json.dumps({
                "success": False,
                "error": f"Halt: Cannot cancel purchase order in status '{old_status}'"
            })
        po["status"] = new_status
        if cancel_reason:
            po["cancel_reason"] = cancel_reason

        return json.dumps({
            "success": True,
            "purchase_order_id": purchase_order_id,
            "old_status": old_status,
            "new_status": new_status
        })

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "update_purchase_order_status",
                "description": "Update status of purchase order",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "purchase_order_id": {"type": "string"},
                        "new_status": {"type": "string"},
                        "cancel_reason": {"type": "string"}
                    },
                    "required": ["purchase_order_id", "new_status"]
                }
            }
        }
