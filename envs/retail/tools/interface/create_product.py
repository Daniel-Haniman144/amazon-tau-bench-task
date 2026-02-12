import json
from typing import Any, Dict
from envs.tool import Tool


class CreateProduct(Tool):
    @staticmethod
    def invoke(
        data: Dict[str, Any],
        supplier_id: str,
        product_name: str,
        description: str,
        unit_price: float
    ) -> str:
        suppliers = data.get("suppliers", {})
        products = data.setdefault("products", {})

        if supplier_id not in suppliers:
            return json.dumps({
                "success": False,
                "error": "Halt: Invalid supplier_id"
            })
        new_id = f"P{len(products)+1:03}"
        product = {
            "product_id": new_id,
            "name": product_name,
            "description": description,
            "supplier_id": supplier_id,
            "unit_price": unit_price
        }
        products[new_id] = product
        
        return json.dumps({
            "success": True,
            "product_id": new_id,
            "product": product
        })

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "create_product",
                "description": "Create product for valid supplier",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "supplier_id": {"type": "string"},
                        "product_name": {"type": "string"},
                        "description": {"type": "string"},
                        "unit_price": {"type": "number"}
                    },
                    "required": [
                        "supplier_id",
                        "product_name",
                        "unit_price"
                    ]
                }
            }
        }
