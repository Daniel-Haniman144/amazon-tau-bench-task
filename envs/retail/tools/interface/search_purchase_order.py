import json
from typing import Any, Dict, Optional
from envs.tool import Tool


class SearchPurchaseOrder(Tool):
    @staticmethod
    def invoke(
        data: Dict[str, Any],
        purchase_order_id: Optional[str] = None,
        supplier_id: Optional[str] = None
    ) -> str:

        if not isinstance(data, dict):
            return json.dumps({
                "success": False,
                "error": "Halt: Invalid data format"
            })
        purchase_orders = data.get("purchase_orders", {})
        if not purchase_order_id and not supplier_id:
            return json.dumps({
                "success": False,
                "error": "Halt: Provide purchase_order_id or supplier_id"
            })
        results = {}
        for po_id, po in purchase_orders.items():
            if purchase_order_id and po_id != purchase_order_id:
                continue
            if supplier_id and po.get("supplier_id") != supplier_id:
                continue
            results[po_id] = po
            
        return json.dumps({
            "success": True,
            "count": len(results),
            "purchase_orders": results
        })

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "search_purchase_order",
                "description": "Search purchase order by id or supplier",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "purchase_order_id": {"type": "string"},
                        "supplier_id": {"type": "string"}
                    }
                }
            }
        }
