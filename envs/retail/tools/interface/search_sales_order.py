import json
from typing import Any, Dict
from envs.tool import Tool


class SearchSalesOrder(Tool):
    @staticmethod
    def invoke(data: Dict[str, Any], sales_order_id: str) -> str:
        sales_orders = data.get("sales_orders", {})
        order = sales_orders.get(sales_order_id)
        if not order:
            return json.dumps({
                "success": False,
                "error": "Halt: Sales order not found"
            })

        return json.dumps({
            "success": True,
            "sales_order": order
        })

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "search_sales_order",
                "description": "Retrieve sales order using ID",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "sales_order_id": {"type": "string"}
                    },
                    "required": ["sales_order_id"]
                }
            }
        }
