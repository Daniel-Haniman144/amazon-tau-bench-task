import json
from typing import Any, Dict
from envs.tool import Tool


class UpdateSalesOrder(Tool):
    @staticmethod
    def invoke(
        data: Dict[str, Any],
        sales_order_id: str,
        status: str,
        cancel_reason: str
    ) -> str:
        sales_orders = data.get("sales_orders", {})
        order = sales_orders.get(sales_order_id)
        if not order:
            return json.dumps({
                "success": False,
                "error": "Halt: Sales order not found"
            })
        old_status = order.get("status")
        if old_status == "Delivered":
            return json.dumps({
                "success": False,
                "error": "Halt: Delivered order cannot be cancelled"
            })
        order["status"] = status
        order["cancel_reason"] = cancel_reason

        return json.dumps({
            "success": True,
            "sales_order_id": sales_order_id,
            "old_status": old_status,
            "new_status": status
        })

    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "update_sales_order",
                "description": "Update sales order status and cancel reason",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "sales_order_id": {"type": "string"},
                        "status": {"type": "string"},
                        "cancel_reason": {"type": "string"}
                    },
                    "required": [
                        "sales_order_id",
                        "status",
                        "cancel_reason"
                    ]
                }
            }
        }
