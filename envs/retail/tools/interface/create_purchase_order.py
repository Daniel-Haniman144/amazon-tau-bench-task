import json
from typing import Any, Dict
from envs.tool import Tool


class CreatePurchaseOrder(Tool):
    @staticmethod
    def invoke(
        data: Dict[str, Any],
        supplier_id: str,
        order_date: str,
        status: str
    ) -> str:
        pos = data.setdefault("purchase_orders", {})
        new_id = f"PO{len(pos)+1:03}"
        po = {
            "purchase_order_id": new_id,
            "supplier_id": supplier_id,
            "order_date": order_date,
            "status": status,
            "items": []
        }
        pos[new_id] = po
        
        return json.dumps({
            "success": True,
            "purchase_order_id": new_id,
            "purchase_order": po
        })

    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "create_purchase_order",
                "description": "Create purchase order",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "supplier_id": {"type": "string"},
                        "order_date": {"type": "string"},
                        "status": {"type": "string"}
                    },
                    "required": ["supplier_id", "order_date", "status"]
                }
            }
        }
