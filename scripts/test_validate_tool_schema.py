"""Test cases for validate_tool_schema.py

This file contains example tool files that should fail validation for each rule.
"""

# Test Case 1: Description wrapped in parentheses (tuple)
TEST_CASE_1_TUPLE_DESCRIPTION = '''
import json
from tau_bench.envs.tool import Tool

class TestTool(Tool):
    @staticmethod
    def invoke(data, name: str) -> str:
        return json.dumps({"success": True})
    
    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "test_tool",
                "description": (
                    "This is a bad description "
                    "wrapped in parentheses.",
                ),
                "parameters": {
                    "type": "object",
                    "description": "Parameters for the tool",
                    "properties": {
                        "name": {
                            "type": "string",
                            "description": "Name parameter"
                        }
                    },
                    "required": ["name"]
                }
            }
        }
'''

# Test Case 2: Required parameter not in required array
TEST_CASE_2_MISSING_REQUIRED = '''
import json
from tau_bench.envs.tool import Tool

class TestTool(Tool):
    @staticmethod
    def invoke(data, name: str, value: int) -> str:
        # name and value have no defaults, so they're required
        return json.dumps({"success": True})
    
    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "test_tool",
                "description": "Test tool",
                "parameters": {
                    "type": "object",
                    "description": "Parameters",
                    "properties": {
                        "name": {"type": "string", "description": "Name"},
                        "value": {"type": "number", "description": "Value"}
                    },
                    "required": ["name"]  # Missing "value"!
                }
            }
        }
'''

# Test Case 3: Optional parameter in required array
TEST_CASE_3_OPTIONAL_IN_REQUIRED = '''
import json
from tau_bench.envs.tool import Tool

class TestTool(Tool):
    @staticmethod
    def invoke(data, name: str, status: str = "active") -> str:
        # status has a default, so it's optional
        return json.dumps({"success": True})
    
    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "test_tool",
                "description": "Test tool",
                "parameters": {
                    "type": "object",
                    "description": "Parameters",
                    "properties": {
                        "name": {"type": "string", "description": "Name"},
                        "status": {"type": "string", "description": "Status", "default": "active"}
                    },
                    "required": ["name", "status"]  # status should not be here!
                }
            }
        }
'''

# Test Case 4: Non-empty required array when all parameters are optional
TEST_CASE_4_ALL_OPTIONAL_NON_EMPTY = '''
import json
from tau_bench.envs.tool import Tool

class TestTool(Tool):
    @staticmethod
    def invoke(data, name: str = "default", status: str = "active") -> str:
        # All parameters have defaults, so all are optional
        return json.dumps({"success": True})
    
    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "test_tool",
                "description": "Test tool",
                "parameters": {
                    "type": "object",
                    "description": "Parameters",
                    "properties": {
                        "name": {"type": "string", "description": "Name", "default": "default"},
                        "status": {"type": "string", "description": "Status", "default": "active"}
                    },
                    "required": ["name"]  # Should be empty []!
                }
            }
        }
'''

# Test Case 5: Missing description field on actual property
TEST_CASE_5_MISSING_DESCRIPTION = '''
import json
from tau_bench.envs.tool import Tool

class TestTool(Tool):
    @staticmethod
    def invoke(data, name: str) -> str:
        return json.dumps({"success": True})
    
    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "test_tool",
                "description": "Test tool",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "name": {
                            "type": "string"
                            # Missing "description" field on actual property!
                        }
                    },
                    "required": ["name"]
                }
            }
        }
'''

# Test Case 6: Nested object missing description
TEST_CASE_6_NESTED_MISSING_DESCRIPTION = '''
import json
from tau_bench.envs.tool import Tool

class TestTool(Tool):
    @staticmethod
    def invoke(data, fields: dict) -> str:
        return json.dumps({"success": True})
    
    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "test_tool",
                "description": "Test tool",
                "parameters": {
                    "type": "object",
                    "description": "Parameters",
                    "properties": {
                        "fields": {
                            "type": "object",
                            "description": "Fields object",
                            "properties": {
                                "name": {
                                    "type": "string"
                                    # Missing "description" field!
                                }
                            },
                            "required": ["name"]
                        }
                    },
                    "required": ["fields"]
                }
            }
        }
'''

# Test Case 7: Valid tool (should pass)
TEST_CASE_VALID = '''
import json
from tau_bench.envs.tool import Tool

class TestTool(Tool):
    @staticmethod
    def invoke(data, name: str, status: str = "active") -> str:
        if not name:
            return json.dumps({"success": False, "error": "name is required"})
        return json.dumps({"success": True})
    
    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "test_tool",
                "description": "Test tool that does something useful",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "name": {
                            "type": "string",
                            "description": "Name of the item to process"
                        },
                        "status": {
                            "type": "string",
                            "description": "Status of the item (optional, defaults to active)",
                            "default": "active"
                        }
                    },
                    "required": ["name"]
                }
            }
        }
'''

# Test Case 8: All optional with empty required array (should pass)
TEST_CASE_ALL_OPTIONAL_VALID = '''
import json
from tau_bench.envs.tool import Tool

class TestTool(Tool):
    @staticmethod
    def invoke(data, name: str = "default", status: str = "active") -> str:
        return json.dumps({"success": True})
    
    @staticmethod
    def get_info():
        return {
            "type": "function",
            "function": {
                "name": "test_tool",
                "description": "Test tool with all optional parameters",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "name": {
                            "type": "string",
                            "description": "Name (optional)",
                            "default": "default"
                        },
                        "status": {
                            "type": "string",
                            "description": "Status (optional)",
                            "default": "active"
                        }
                    },
                    "required": []
                }
            }
        }
'''

if __name__ == "__main__":
    import tempfile
    import os
    import sys
    
    # Add parent directory to path
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
    
    from scripts.validate_tool_schema import validate_file
    
    test_cases = [
        ("Test 1: Tuple description", TEST_CASE_1_TUPLE_DESCRIPTION, False),
        ("Test 2: Missing required parameter", TEST_CASE_2_MISSING_REQUIRED, False),
        ("Test 3: Optional in required array", TEST_CASE_3_OPTIONAL_IN_REQUIRED, False),
        ("Test 4: Non-empty required for all optional", TEST_CASE_4_ALL_OPTIONAL_NON_EMPTY, False),
        ("Test 5: Missing description", TEST_CASE_5_MISSING_DESCRIPTION, False),
        ("Test 6: Nested missing description", TEST_CASE_6_NESTED_MISSING_DESCRIPTION, False),
        ("Test 7: Valid tool", TEST_CASE_VALID, True),
        ("Test 8: All optional valid", TEST_CASE_ALL_OPTIONAL_VALID, True),
    ]
    
    print("Running validation test cases...\n")
    passed = 0
    failed = 0
    
    for name, code, should_pass in test_cases:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            temp_file = f.name
        
        try:
            is_valid, errors, warnings = validate_file(temp_file)
            
            if should_pass and is_valid:
                print(f"✓ {name}: PASS (correctly validated)")
                passed += 1
            elif not should_pass and not is_valid:
                print(f"✓ {name}: PASS (correctly caught errors)")
                print(f"  Errors: {len(errors)}")
                for error in errors[:2]:  # Show first 2 errors
                    print(f"    - {error[:80]}...")
                passed += 1
            else:
                print(f"✗ {name}: FAIL")
                print(f"  Expected: {'PASS' if should_pass else 'FAIL'}")
                print(f"  Got: {'PASS' if is_valid else 'FAIL'}")
                if errors:
                    print(f"  Errors: {errors}")
                failed += 1
        finally:
            os.unlink(temp_file)
        
        print()
    
    print("="*80)
    print(f"Test Results: {passed}/{len(test_cases)} passed, {failed}/{len(test_cases)} failed")
    
    if failed > 0:
        sys.exit(1)
    else:
        print("✓ All tests passed!")
        sys.exit(0)
