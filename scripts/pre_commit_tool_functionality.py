#!/usr/bin/env python3
"""Pre-commit hook for tool functionality tests.

This script validates tool implementations by:
1. Validating get_info() schema structure
2. Checking invoke() signature matches get_info() parameters
3. Testing tool execution with sample data
4. Verifying output format (JSON string)

Common failure reasons:
- Missing required fields in get_info() (type, function, parameters, required)
- Mismatch between invoke() parameters and get_info() properties
- Tool returning dict instead of json.dumps() string
- Runtime errors during tool execution
"""

import os
import sys
import json
import inspect
import importlib.util
import traceback
from pathlib import Path
from types import ModuleType

# Fix Unicode encoding issues on Windows
# Set environment variable before any output to ensure UTF-8 encoding
os.environ.setdefault('PYTHONIOENCODING', 'utf-8')

# For Windows, reconfigure stdout/stderr to use UTF-8 if possible
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except (AttributeError, OSError):
        pass  # Ignore if reconfigure is not available or fails


class Tool:
    @staticmethod
    def invoke(data=None, **kwargs):
        return {"success": False, "error": "Tool not implemented"}


def create_mock_module(name):
    module = ModuleType(name)
    sys.modules[name] = module
    return module


# Create mock tau_bench modules
tau_bench = create_mock_module('tau_bench')
tau_bench_envs = create_mock_module('tau_bench.envs')
tau_bench_envs_base = create_mock_module('tau_bench.envs.base')
tau_bench_envs_tool = create_mock_module('tau_bench.envs.tool')
tau_bench.envs = tau_bench_envs
tau_bench_envs.base = tau_bench_envs_base
tau_bench_envs.tool = tau_bench_envs_tool
tau_bench_envs_tool.Tool = Tool
tau_bench_envs_base.Tool = Tool


def get_environment_from_path(file_path):
    parts = Path(file_path).parts
    if 'envs' in parts:
        env_idx = parts.index('envs')
        if len(parts) > env_idx + 1:
            return parts[env_idx + 1]
    return None


def load_environment_data(env_name):
    env_data_path = Path('envs') / env_name / 'data'
    env_data = {}
    if env_data_path.exists():
        for data_file in env_data_path.glob('*.json'):
            try:
                with open(data_file, 'r') as f:
                    key = data_file.stem
                    env_data[key] = json.load(f)
            except Exception as e:
                print(f"  Warning: Could not load {data_file}: {e}")
    return env_data


def load_tool_module(file_path):
    try:
        spec = importlib.util.spec_from_file_location("tool_module", file_path)
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
        return None
    except Exception as e:
        print(f"  Failed to load module: {e}")
        traceback.print_exc()
        return None


def get_tool_class(module):
    for name, obj in inspect.getmembers(module):
        if inspect.isclass(obj) and hasattr(obj, 'invoke') and hasattr(obj, 'get_info') and name not in ['Tool', 'ABC']:
            return obj
    return None


def _value_matches_type(value, param_type):
    """Check if a value matches the expected parameter type."""
    if param_type == 'string':
        return isinstance(value, str)
    elif param_type == 'number':
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    elif param_type == 'integer':
        return isinstance(value, int) and not isinstance(value, bool)
    elif param_type == 'boolean':
        return isinstance(value, bool)
    elif param_type == 'array':
        return isinstance(value, list)
    elif param_type == 'object':
        return isinstance(value, dict)
    elif isinstance(param_type, list):
        # Handle union types like ["string", "null"]
        return any(_value_matches_type(value, t) for t in param_type) or value is None
    return True  # Unknown types pass through


def extract_value_from_data(env_data, param_name, param_info):
    """Extract realistic test values from environment data.
    
    Only returns values that match the expected parameter type to avoid
    type mismatches (e.g., returning a string when an object is expected).
    """
    param_type = param_info.get('type', 'string')
    description = param_info.get('description', '').lower()

    for table_name, table_data in env_data.items():
        if isinstance(table_data, dict) and table_data:
            first_record = next(iter(table_data.values()))
            if isinstance(first_record, dict):
                # Direct field name match - but validate type
                if param_name in first_record:
                    value = first_record[param_name]
                    if value is not None and _value_matches_type(value, param_type):
                        return value

                # Fuzzy matching for common patterns - also validate type
                for key, value in first_record.items():
                    if key.endswith('_id') and ('id' in param_name.lower() or param_name.lower() in key.lower()):
                        if value is not None and _value_matches_type(str(value), param_type):
                            return str(value)
                    if 'email' in param_name.lower() and 'email' in key.lower():
                        if value is not None and _value_matches_type(value, param_type):
                            return value
                    if 'name' in param_name.lower() and 'name' in key.lower():
                        if value is not None and _value_matches_type(value, param_type):
                            return value
                    if 'date' in param_name.lower() and 'date' in key.lower():
                        if value is not None and _value_matches_type(value, param_type):
                            return value
                    if 'status' in param_name.lower() and 'status' in key.lower():
                        if value is not None and _value_matches_type(value, param_type):
                            return value

    return None


def generate_test_arguments(get_info_dict, env_data):
    try:
        func_info = get_info_dict.get('function', {})
        params = func_info.get('parameters', {})
        properties = params.get('properties', {})
        required = params.get('required', [])

        test_args = {}

        for param_name, param_info in properties.items():
            param_type = param_info.get('type', 'string')
            default = param_info.get('default')

            if default is not None and param_name not in required:
                continue

            real_value = extract_value_from_data(env_data, param_name, param_info)
            if real_value is not None:
                test_args[param_name] = real_value
                continue

            if param_type == 'string':
                if 'id' in param_name.lower():
                    test_args[param_name] = '1'
                elif 'date' in param_name.lower():
                    test_args[param_name] = '2025-01-01'
                elif 'email' in param_name.lower():
                    test_args[param_name] = 'test@example.com'
                elif 'name' in param_name.lower():
                    test_args[param_name] = 'Test Name'
                elif 'status' in param_name.lower():
                    test_args[param_name] = 'active'
                else:
                    test_args[param_name] = 'test_value'
            elif param_type == 'number':
                test_args[param_name] = 100.0
            elif param_type == 'integer':
                test_args[param_name] = 1
            elif param_type == 'boolean':
                test_args[param_name] = True
            elif param_type == 'array':
                test_args[param_name] = []
            elif param_type == 'object':
                test_args[param_name] = {}

        return test_args
    except Exception as e:
        print(f"  Warning: Could not generate test arguments: {e}")
        return {}


def validate_get_info_schema(get_info, tool_name):
    """Validate get_info structure and return list of issues."""
    schema_errors = []

    if not isinstance(get_info, dict):
        schema_errors.append("get_info() must return a dictionary")
        return schema_errors

    if 'type' not in get_info:
        schema_errors.append("Missing 'type' field in get_info root")
    elif get_info['type'] != 'function':
        schema_errors.append(f"Unexpected 'type' value: {get_info['type']} (expected 'function')")

    if 'function' not in get_info:
        schema_errors.append("Missing 'function' field in get_info")
        return schema_errors

    func = get_info['function']

    if 'name' not in func:
        schema_errors.append("Missing 'name' field in function")

    if 'description' not in func:
        schema_errors.append("Missing 'description' field in function")
    elif not func['description'] or not func['description'].strip():
        schema_errors.append("Function 'description' is empty")

    if 'parameters' not in func:
        schema_errors.append("Missing 'parameters' field in function")
        return schema_errors

    params = func['parameters']

    if 'type' not in params:
        schema_errors.append("Missing 'type' field in parameters")
    elif params['type'] != 'object':
        schema_errors.append(f"Parameters 'type' must be 'object', got '{params['type']}'")

    if 'properties' not in params:
        schema_errors.append("Missing 'properties' field in parameters")
    else:
        for prop_name, prop_info in params['properties'].items():
            if not isinstance(prop_info, dict):
                schema_errors.append(f"Property '{prop_name}' must be a dictionary")
                continue

            if 'type' not in prop_info:
                schema_errors.append(f"Missing 'type' for property '{prop_name}'")

            if 'description' not in prop_info:
                schema_errors.append(f"Missing 'description' for property '{prop_name}'")

    if 'required' not in params:
        schema_errors.append("CRITICAL: Missing 'required' field in parameters (must be present even if empty list)")
    else:
        required = params['required']
        if not isinstance(required, list):
            schema_errors.append(f"'required' field must be a list, got {type(required)}")
        elif 'properties' in params:
            for req_field in required:
                if req_field not in params['properties']:
                    schema_errors.append(f"Required field '{req_field}' not in properties")

    return schema_errors


def validate_invoke_signature(tool_class, get_info):
    """Check if invoke signature matches get_info parameters."""
    sig_errors = []

    try:
        sig = inspect.signature(tool_class.invoke)
        params_list = list(sig.parameters.keys())

        if not params_list or params_list[0] != 'data':
            sig_errors.append("invoke() must have 'data' as first parameter")
            return sig_errors

        invoke_params = set(params_list[1:])
        get_info_params = set(get_info.get('function', {}).get('parameters', {}).get('properties', {}).keys())

        missing_in_invoke = get_info_params - invoke_params
        missing_in_get_info = invoke_params - get_info_params

        if missing_in_invoke:
            sig_errors.append(f"Parameters in get_info but missing in invoke(): {missing_in_invoke}")

        if missing_in_get_info:
            sig_errors.append(f"Parameters in invoke() but missing in get_info: {missing_in_get_info}")

        required_params = get_info.get('function', {}).get('parameters', {}).get('required', [])
        for param_name in invoke_params:
            param = sig.parameters.get(param_name)
            if param:
                has_default = param.default != inspect.Parameter.empty
                is_required = param_name in required_params

                if is_required and has_default:
                    sig_errors.append(f"Parameter '{param_name}' is required but has default value in invoke()")
                elif not is_required and not has_default:
                    sig_errors.append(f"Parameter '{param_name}' is optional but has no default in invoke()")

    except Exception as e:
        sig_errors.append(f"Failed to validate invoke signature: {e}")

    return sig_errors


def validate_tool(tool_class, env_name, env_data):
    errors = []

    try:
        get_info = tool_class.get_info()
        tool_name = tool_class.__name__
        func_name = get_info.get('function', {}).get('name', 'unknown')

        print(f"  Tool: {tool_name} (function: {func_name})")

        # Schema validation
        schema_errors = validate_get_info_schema(get_info, tool_name)
        errors.extend(schema_errors)

        if schema_errors:
            print(f"  [FAILED] Schema validation failed with {len(schema_errors)} error(s):")
            for err in schema_errors:
                print(f"    - {err}")
            print("\n  HOW TO FIX: Ensure get_info() returns a properly structured dictionary.")
            print("  Required structure: {type: 'function', function: {name, description, parameters: {type: 'object', properties: {...}, required: [...]}}}")
            return errors

        # Signature validation
        sig_errors = validate_invoke_signature(tool_class, get_info)
        errors.extend(sig_errors)

        if sig_errors:
            print(f"  [FAILED] Signature validation failed with {len(sig_errors)} error(s):")
            for err in sig_errors:
                print(f"    - {err}")
            print("\n  HOW TO FIX: Ensure invoke() signature matches get_info() parameters.")
            print("  - First parameter must be 'data'")
            print("  - Other parameters should match properties in get_info()")
            print("  - Required params should not have defaults; optional params should have defaults")
            return errors

        # Test execution
        test_args = generate_test_arguments(get_info, env_data)
        print(f"  Testing with args: {list(test_args.keys())}")

        try:
            result = tool_class.invoke(env_data, **test_args)
            print(f"  [PASSED] Tool executed successfully")

            # Validate output format
            if isinstance(result, str):
                try:
                    parsed_result = json.loads(result)
                    if not isinstance(parsed_result, dict):
                        errors.append(
                            f"OUTPUT FORMAT ERROR: JSON output should be a dict, got {type(parsed_result).__name__}.\n"
                            f"    Expected: json.dumps({{'key': 'value'}})\n"
                            f"    Got: json.dumps({type(parsed_result).__name__})"
                        )
                except json.JSONDecodeError as e:
                    errors.append(
                        f"JSON PARSE ERROR: Tool returned non-JSON string.\n"
                        f"    Error: {str(e)}\n"
                        f"    Returned value (first 100 chars): {result[:100] if result else 'empty string'}...\n"
                        f"    FIX: Ensure invoke() returns json.dumps(result_dict)"
                    )
            elif isinstance(result, dict):
                errors.append(
                    f"OUTPUT FORMAT ERROR: Tool returns dict directly instead of JSON string.\n"
                    f"    Current: return {{'key': 'value'}}\n"
                    f"    Expected: return json.dumps({{'key': 'value'}})\n"
                    f"    FIX: Wrap your return value with json.dumps()"
                )
            else:
                errors.append(
                    f"OUTPUT FORMAT ERROR: Unexpected return type '{type(result).__name__}'.\n"
                    f"    Expected: str (JSON formatted)\n"
                    f"    FIX: Return json.dumps(your_dict) from invoke()"
                )

        except Exception as e:
            error_trace = traceback.format_exc()
            error_msg = str(e) if str(e) else f"{type(e).__name__} (no error message)"
            
            # Provide more specific guidance based on error type
            fix_guidance = "Check the traceback below for the source of the error"
            if isinstance(e, AttributeError):
                if "'str' object has no attribute" in error_msg:
                    fix_guidance = "A string was passed where a dict/object was expected. Validate parameter types in invoke()"
                elif "'NoneType' object has no attribute" in error_msg:
                    fix_guidance = "A None value was encountered. Check for missing data or uninitialized variables"
            elif isinstance(e, KeyError):
                fix_guidance = f"Key not found in dictionary. Verify the key exists before accessing: {error_msg}"
            elif isinstance(e, TypeError):
                fix_guidance = "Type mismatch in function call or operation. Check parameter types match expected types"
            
            errors.append(
                f"RUNTIME ERROR: Tool execution failed.\n"
                f"    Exception Type: {type(e).__name__}\n"
                f"    Exception Message: {error_msg}\n"
                f"    FIX: {fix_guidance}"
            )
            print(f"\n  [FAILED] EXECUTION ERROR:")
            print(f"  " + "-" * 50)
            print(f"  Exception Type: {type(e).__name__}")
            print(f"  Exception Message: {error_msg}")
            print(f"\n  Full Traceback:")
            print("  " + "\n  ".join(error_trace.split('\n')))
            print(f"  " + "-" * 50)
            print(f"  COMMON CAUSES:")
            print(f"    - Parameter type mismatch (e.g., string passed where dict expected)")
            print(f"    - Missing key in data dictionary")
            print(f"    - Accessing attribute on None value")
            print(f"    - Data file not found or incorrectly formatted")
            print(f"  SUGGESTED FIX:")
            print(f"    - Add type validation at the start of invoke()")
            print(f"    - Example: if not isinstance(param, dict): return json.dumps({{'error': 'Invalid type'}})")

    except Exception as e:
        errors.append(f"Failed to validate tool: {str(e)}")

    return errors


def test_tool_file(file_path):
    print(f"\n{'='*70}")
    print(f"Testing: {file_path}")
    print('='*70)

    env_name = get_environment_from_path(file_path)
    if not env_name:
        return [f"Could not determine environment from path"]

    print(f"  Environment: {env_name}")

    env_data = load_environment_data(env_name)
    print(f"  Loaded {len(env_data)} data tables")

    module = load_tool_module(file_path)
    if not module:
        return [f"Failed to load tool module"]

    tool_class = get_tool_class(module)
    if not tool_class:
        return [f"Could not find Tool class in module"]

    return validate_tool(tool_class, env_name, env_data)


def main():
    if len(sys.argv) < 2:
        print("No files to check")
        return 0

    files = sys.argv[1:]
    all_errors = []

    for file_path in files:
        errors = test_tool_file(file_path)
        if errors:
            all_errors.append((file_path, errors))

    if all_errors:
        print("\n" + "="*70)
        print("[FAILED] TOOL FUNCTIONALITY CHECKS FAILED")
        print("="*70)
        
        total_errors = sum(len(errors) for _, errors in all_errors)
        print(f"\nSUMMARY: {len(all_errors)} file(s) failed with {total_errors} total error(s).")
        
        for file_path, errors in all_errors:
            print(f"\n{'-' * 70}")
            print(f"FILE: {file_path}")
            print(f"{'-' * 70}")
            for i, error in enumerate(errors, 1):
                print(f"\n  Error {i}:")
                # Indent multi-line errors properly
                for line in error.split('\n'):
                    print(f"    {line}")
        
        print(f"\n{'=' * 70}")
        print("NEXT STEPS:")
        print("  1. Review each error message above")
        print("  2. Fix the issues in your tool implementation")
        print("  3. Run the tests again: python scripts/pre_commit_tool_functionality.py <your_file>")
        print("  4. Commit once all checks pass")
        print(f"\nFor more information, see: CONTRIBUTING.md")
        return 1

    print("\n" + "="*70)
    print("[PASSED] ALL TOOL FUNCTIONALITY CHECKS PASSED")
    print("="*70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
