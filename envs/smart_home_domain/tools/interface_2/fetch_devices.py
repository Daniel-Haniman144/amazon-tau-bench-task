import json
from typing import Any, Dict, List, Optional
from tau_bench.envs.tool import Tool


class FetchDevices(Tool):
    @staticmethod
    def invoke(
        data: Dict[str, Any],
        home_id: str,
        device_ids: Optional[List[str]] = None,
        device_names: Optional[List[str]] = None,
        room_id: Optional[str] = None,
        device_type: Optional[str] = None,
        status: Optional[str] = None,
        support_automation: Optional[bool] = None,
        serial_number: Optional[str] = None
    ) -> str:
        devices = data.get("devices", {})
        results = []

        for device_id, device in devices.items():
            # Filter by device_ids list
            if device_ids is not None and str(device.get("device_id")) not in device_ids:
                continue
            
            # Filter by device_names list
            if device_names is not None and device.get("device_name") not in device_names:
                continue
            
            # Filter by home_id
            if str(device.get("home_id")) != str(home_id):
                continue
            
            # Filter by room_id
            if room_id is not None and str(device.get("room_id")) != str(room_id):
                continue
            
            # Filter by device_type
            if device_type is not None and device.get("device_type") != device_type:
                continue
            
            # Filter by status
            if status is not None and device.get("status") != status:
                continue
            
            # Filter by support_automation
            if support_automation is not None and device.get("support_automation") != support_automation:
                continue
            
            # Filter by serial_number
            if serial_number is not None and device.get("serial_number") != serial_number:
                continue

            # Return full device record as specified in the database
            record = {
                "device_id": device.get("device_id"),
                "home_id": device.get("home_id"),
                "room_id": device.get("room_id"),
                "device_name": device.get("device_name"),
                "device_type": device.get("device_type"),
                "serial_number": device.get("serial_number"),
                "status": device.get("status"),
                "support_automation": device.get("support_automation"),
                "installed_at": device.get("installed_at"),
                "last_seen": device.get("last_seen"),
                "created_at": device.get("created_at"),
                "updated_at": device.get("updated_at")
            }
            results.append(record)

        return json.dumps({
            "success": True,
            "count": len(results),
            "devices": results
        })

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "fetch_devices",
                "description": "Fetch devices from a specific home in the smart home system.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "home_id": {
                            "type": "string",
                            "description": "Filter devices by home ID (required)."
                        },
                        "device_ids": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Filter devices by a list of device IDs."
                        },
                        "device_names": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Filter devices by a list of device names."
                        },
                        "room_id": {
                            "type": "string",
                            "description": "Filter devices by room ID."
                        },
                        "device_type": {
                            "type": "string",
                            "enum": ["air_conditioner", "bulb", "camera", "door_lock", "door_sensor", "humidity_sensor", "motion_sensor", "power_outlet", "temperature_sensor", "water_leak_sensor"],
                            "description": "Filter devices by device type."
                        },
                        "status": {
                            "type": "string",
                            "enum": ["online", "offline"],
                            "description": "Filter devices by status."
                        },
                        "support_automation": {
                            "type": "boolean",
                            "description": "Filter devices by automation support capability."
                        },
                        "serial_number": {
                            "type": "string",
                            "description": "Filter devices by serial number."
                        }
                    },
                    "required": ["home_id"]
                }
            }
        }
