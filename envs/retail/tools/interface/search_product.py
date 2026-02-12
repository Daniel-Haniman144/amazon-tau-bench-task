import json
from typing import Any, Dict
from envs.tool import Tool


class SearchProduct(Tool):
    @staticmethod
    def invoke(data: Dict[str, Any], product_name: str) -> str:

        products = data.get("products", {})

        for p in products.values():
            if p.get("name", "").lower() == product_name.lower():
                return json.dumps({
                    "success": True,
                    "product": p
                })

        return json.dumps({
            "success": False,
            "error": "Halt: Product not found"
        })

    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "search_product",
                "description": "Search product by name",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "product_name": {"type": "string"}
                    },
                    "required": ["product_name"]
                }
            }
        }
