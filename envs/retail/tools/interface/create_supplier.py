import json
import re
from typing import Any, Dict
from envs.tool import Tool


class CreateSupplier(Tool):

    email_validation_regex = re.compile(
        r"^(?!\.)[A-Za-z0-9._%+-]+(?<!\.)@"
        r"[A-Za-z0-9-]+\.[A-Za-z]{2,}$"
    )

    @staticmethod
    def _is_valid_email(email: str) -> bool:
        if not isinstance(email, str):
            return False
        email = email.strip()
        if not CreateSupplier.email_validation_regex.match(email):
            return False
        if ".." in email:
            return False
        if len(email) > 254:
            return False

        return True

    @staticmethod
    def invoke(
        data: Dict[str, Any],
        name: str,
        contact_email: str,
        address: str,
        city: str,
        state: str,
        zip_code: str,
        country: str
    ) -> str:
        if not isinstance(data, dict):
            return json.dumps({
                "success": False,
                "error": "Halt: Invalid data format"
            })
        suppliers = data.setdefault("suppliers", {})
        if not isinstance(contact_email, str):
            return json.dumps({
                "success": False,
                "error": "Halt: Email must be a string"
            })
        normalized_email = contact_email.strip().lower()
        if not CreateSupplier._is_valid_email(normalized_email):
            return json.dumps({
                "success": False,
                "error": "Halt: Invalid email format"
            })
        for supplier in suppliers.values():
            existing_email = supplier.get("contact_email", "").strip().lower()
            if existing_email == normalized_email:
                return json.dumps({
                    "success": False,
                    "error": "Halt: Supplier with this email already exists"
                })
        new_id = f"S{len(suppliers)+1:03}"
        supplier = {
            "supplier_id": new_id,
            "name": str(name).strip(),
            "contact_email": normalized_email,
            "address": str(address).strip(),
            "city": str(city).strip(),
            "state": str(state).strip(),
            "zip_code": str(zip_code).strip(),
            "country": str(country).strip()
        }
        suppliers[new_id] = supplier

        return json.dumps({
            "success": True,
            "supplier_id": new_id,
            "supplier": supplier
        })

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "create_supplier",
                "description": "Create a new supplier with strong email validation and uniqueness check",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "contact_email": {"type": "string"},
                        "address": {"type": "string"},
                        "city": {"type": "string"},
                        "state": {"type": "string"},
                        "zip_code": {"type": "string"},
                        "country": {"type": "string"}
                    },
                    "required": [
                        "name",
                        "contact_email",
                        "address",
                        "city",
                        "state",
                        "zip_code",
                        "country"
                    ]
                }
            }
        }
