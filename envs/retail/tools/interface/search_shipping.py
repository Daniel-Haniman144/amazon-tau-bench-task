import json
from typing import Any, Dict
from envs.tool import Tool


class SearchShipping(Tool):
    @staticmethod
    def invoke(data: Dict[str, Any], sales_order_id: str) -> str:
        if not isinstance(data, dict):
            return json.dumps({"success": False, "error": "Halt: Invalid data format"})
        
        shipping_records = data.get("shipping", {})
        for ship in shipping_records.values():
            if ship.get("sales_order_id") == sales_order_id:
                return json.dumps({
                    "success": True,
                    "shipping": ship
                })

        return json.dumps({
            "success": False,
            "error": "Halt: Shipping record not found for this sales order"
        })

    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "search_shipping",
                "description": "Find shipping record by sales order ID",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "sales_order_id": {"type": "string"}
                    },
                    "required": ["sales_order_id"]
                }
            }
        }
