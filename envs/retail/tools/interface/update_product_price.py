import json
from typing import Any, Dict
from envs.tool import Tool


class UpdateProductPrice(Tool):
    @staticmethod
    def invoke(
        data: Dict[str, Any],
        product_id: str,
        new_unit_price: float
    ) -> str:
        products = data.get("products", {})
        product = products.get(product_id)
        if not product:
            return json.dumps({
                "success": False,
                "error": "Halt: Product not found"
            })
        if new_unit_price <= 0:
            return json.dumps({
                "success": False,
                "error": "Halt: Price must be greater than 0"
            })
        old_price = product.get("unit_price")
        product["unit_price"] = new_unit_price

        return json.dumps({
            "success": True,
            "product_id": product_id,
            "old_unit_price": old_price,
            "new_unit_price": new_unit_price
        })

    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "update_product_price",
                "description": "Update product unit price",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "product_id": {"type": "string"},
                        "new_unit_price": {"type": "number"}
                    },
                    "required": [
                        "product_id",
                        "new_unit_price"
                    ]
                }
            }
        }
