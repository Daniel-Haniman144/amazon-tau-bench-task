import json
from typing import Any, Dict
from envs.tool import Tool


class UpdateSupplier(Tool):
    @staticmethod
    def invoke(
        data: Dict[str, Any],
        supplier_id: str,
        name: str = None,
        contact_email: str = None,
        address: str = None,
        city: str = None,
        state: str = None,
        zip_code: str = None,
        country: str = None
    ) -> str:
        if not isinstance(data, dict):
            return json.dumps({"success": False, "error": "Halt: Invalid data format"})
        suppliers = data.get("suppliers", {})

        if supplier_id not in suppliers:
            return json.dumps({"success": False, "error": "Halt: Supplier not found"})
        
        supplier = suppliers[supplier_id]
        old_supplier = supplier.copy()
        if name:
            supplier["name"] = name
        if contact_email:
            supplier["contact_email"] = contact_email
        if address:
            supplier["address"] = address
        if city:
            supplier["city"] = city
        if state:
            supplier["state"] = state
        if zip_code:
            supplier["zip_code"] = zip_code
        if country:
            supplier["country"] = country

        return json.dumps({
            "success": True,
            "supplier_id": supplier_id,
            "old_data": old_supplier,
            "new_data": supplier
        })

    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "update_supplier",
                "description": "Update supplier details",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "supplier_id": {"type": "string"},
                        "name": {"type": "string"},
                        "contact_email": {"type": "string"},
                        "address": {"type": "string"},
                        "city": {"type": "string"},
                        "state": {"type": "string"},
                        "zip_code": {"type": "string"},
                        "country": {"type": "string"}
                    },
                    "required": ["supplier_id"]
                }
            }
        }
