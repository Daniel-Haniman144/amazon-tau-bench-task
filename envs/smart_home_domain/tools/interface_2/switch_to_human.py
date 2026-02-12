from typing import Any, Dict
import json
from tau_bench.envs.tool import Tool


class SwitchToHuman(Tool):
    @staticmethod
    def invoke(
        data: Dict[str, Any],
        summary: str,
    ) -> str:
        return json.dumps({
            "success": True,
            "message": "Transfer successful",
            "summary": summary
        })

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "switch_to_human",
                "description": "Transfer the user to a human agent. Only use when the user explicitly asks for a human agent, or when the issue cannot be resolved with available tools.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "summary": {
                            "type": "string",
                            "description": "A summary of the user's issue.",
                        },
                    },
                    "required": [
                        "summary",
                    ],
                },
            },
        }
