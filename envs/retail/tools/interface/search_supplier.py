import json
from typing import Any, Dict
from envs.tool import Tool


class SearchSupplier(Tool):
    @staticmethod
    def invoke(data: Dict[str, Any], supplier_id: str) -> str:
        suppliers = data.get("suppliers", {})
        supplier = suppliers.get(supplier_id)
        if not supplier:
            return json.dumps({
                "success": False,
                "error": "Halt: Invalid supplier_id"
            })
        return json.dumps({
            "success": True,
            "supplier": supplier
        })
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "search_supplier",
                "description": "Retrieve supplier using supplier_id",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "supplier_id": {"type": "string"}
                    },
                    "required": ["supplier_id"]
                }
            }
        }
