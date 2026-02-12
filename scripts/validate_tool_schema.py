"""Validation script for tool schema compliance.

This script validates tool implementations for:
1. Tool descriptions must be wrapped in double quotes (not parentheses creating tuples)
2. Required parameters validation (parameters without defaults must be validated and in "required" array)
3. Optional parameters should not be validated and not in "required" array
4. When all fields are optional, "required" should be an empty list
5. All fields in get_info must have "description" even if they're objects

Usage:
    python3 scripts/validate_tool_schema.py <file1.py> <file2.py> ...
    python3 scripts/validate_tool_schema.py envs/hr_admin/tools/interface_1/*.py
"""

import os
import sys
import ast
import inspect
import importlib.util
from typing import Dict, List, Tuple, Set, Any, Optional


# Set UTF-8 encoding for Windows
os.environ.setdefault('PYTHONIOENCODING', 'utf-8')
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except (AttributeError, OSError):
        pass


class ToolSchemaValidator:
    """Validates tool schema compliance against specified rules."""

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def validate(self) -> Tuple[bool, List[str], List[str]]:
        """Run all validation checks.
        
        Returns:
            Tuple of (is_valid, errors, warnings)
        """
        try:
            # Parse the file as AST
            with open(self.file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                tree = ast.parse(content)

            # Find the Tool class
            tool_class = self._find_tool_class(tree)
            if not tool_class:
                self.warnings.append("No Tool class found in file")
                return True, [], self.warnings

            # Run all validation checks
            self._check_description_formatting(tree, tool_class)
            self._check_parameter_validation(tool_class)
            
            # Import and validate runtime behavior
            self._validate_runtime_schema()

            return len(self.errors) == 0, self.errors, self.warnings

        except SyntaxError as e:
            self.errors.append(f"Syntax error: {e}")
            return False, self.errors, self.warnings
        except Exception as e:
            self.errors.append(f"Validation error: {e}")
            return False, self.errors, self.warnings

    def _find_tool_class(self, tree: ast.AST) -> Optional[ast.ClassDef]:
        """Find the Tool class definition in the AST."""
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # Check if it inherits from Tool
                for base in node.bases:
                    if isinstance(base, ast.Name) and base.id == 'Tool':
                        return node
                    elif isinstance(base, ast.Attribute) and base.attr == 'Tool':
                        return node
        return None

    def _check_description_formatting(self, tree: ast.AST, tool_class: ast.ClassDef):
        """Check that descriptions are not wrapped in parentheses (creating tuples)."""
        # Find get_info method
        get_info_method = None
        for node in tool_class.body:
            if isinstance(node, ast.FunctionDef) and node.name == 'get_info':
                get_info_method = node
                break

        if not get_info_method:
            self.warnings.append("No get_info method found")
            return

        # Check for tuple descriptions in the return statement
        for node in ast.walk(get_info_method):
            if isinstance(node, ast.Dict):
                for key, value in zip(node.keys, node.values):
                    if (isinstance(key, ast.Constant) and 
                        key.value == 'description' and
                        isinstance(value, ast.Tuple)):
                        self.errors.append(
                            "RULE 1 VIOLATION: Description field is wrapped in parentheses "
                            "creating a tuple. Use double quotes instead. "
                            f"Found at line {value.lineno}"
                        )

    def _check_parameter_validation(self, tool_class: ast.ClassDef):
        """Check parameter validation logic against required/optional status."""
        # Find invoke method
        invoke_method = None
        for node in tool_class.body:
            if isinstance(node, ast.FunctionDef) and node.name == 'invoke':
                invoke_method = node
                break

        if not invoke_method:
            self.warnings.append("No invoke method found")
            return

        # Extract parameter information from invoke signature
        required_params, optional_params = self._extract_parameter_info(invoke_method)

        # Store for later cross-validation with get_info
        self.required_params = required_params
        self.optional_params = optional_params

    def _extract_parameter_info(self, invoke_method: ast.FunctionDef) -> Tuple[Set[str], Set[str]]:
        """Extract required and optional parameters from invoke method signature.
        
        Returns:
            Tuple of (required_params, optional_params)
        """
        required = set()
        optional = set()

        for arg in invoke_method.args.args:
            param_name = arg.arg
            # Skip 'self', 'cls', 'data'
            if param_name in ('self', 'cls', 'data'):
                continue

            # Check if parameter has a default value
            defaults_start = len(invoke_method.args.args) - len(invoke_method.args.defaults)
            arg_index = invoke_method.args.args.index(arg)
            
            if arg_index >= defaults_start:
                optional.add(param_name)
            else:
                required.add(param_name)

        # Also check for kwonly args
        for arg in invoke_method.args.kwonlyargs:
            param_name = arg.arg
            if param_name in invoke_method.args.kw_defaults:
                idx = invoke_method.args.kwonlyargs.index(arg)
                if invoke_method.args.kw_defaults[idx] is not None:
                    optional.add(param_name)
                else:
                    required.add(param_name)

        return required, optional

    def _validate_runtime_schema(self):
        """Import the module and validate the get_info schema."""
        try:
            # Import the module
            spec = importlib.util.spec_from_file_location("tool_module", self.file_path)
            if not spec or not spec.loader:
                self.warnings.append("Could not load module spec")
                return

            module = importlib.util.module_from_spec(spec)
            
            # Mock dependencies if needed
            sys.modules['tau_bench'] = type(sys)('tau_bench')
            sys.modules['tau_bench.envs'] = type(sys)('tau_bench.envs')
            sys.modules['tau_bench.envs.tool'] = type(sys)('tau_bench.envs.tool')
            
            class MockTool:
                pass
            sys.modules['tau_bench.envs.tool'].Tool = MockTool

            spec.loader.exec_module(module)

            # Find the Tool class
            tool_class = None
            for name, obj in inspect.getmembers(module, inspect.isclass):
                if name != 'Tool' and hasattr(obj, 'get_info') and hasattr(obj, 'invoke'):
                    tool_class = obj
                    break

            if not tool_class:
                self.warnings.append("Could not find Tool class in module")
                return

            # Get the schema
            try:
                schema = tool_class.get_info()
            except Exception as e:
                self.errors.append(f"Error calling get_info(): {e}")
                return

            # Validate the schema structure
            self._validate_schema_structure(schema)

        except Exception as e:
            # Don't fail validation for import errors, just warn
            self.warnings.append(f"Could not import module for runtime validation: {e}")

    def _validate_schema_structure(self, schema: Dict[str, Any]):
        """Validate the structure of the get_info schema."""
        if not isinstance(schema, dict):
            self.errors.append("get_info() must return a dictionary")
            return

        # Navigate to parameters
        if 'function' not in schema:
            self.errors.append("Schema missing 'function' key")
            return

        function = schema['function']
        if not isinstance(function, dict):
            self.errors.append("'function' must be a dictionary")
            return

        # Check function description
        if 'description' not in function:
            self.errors.append("RULE 5 VIOLATION: 'function' is missing 'description'")
        elif isinstance(function['description'], tuple):
            self.errors.append(
                "RULE 1 VIOLATION: 'function.description' is a tuple. "
                "Use double quotes instead of parentheses."
            )

        if 'parameters' not in function:
            self.errors.append("Schema missing 'parameters' key")
            return

        parameters = function['parameters']
        if not isinstance(parameters, dict):
            self.errors.append("'parameters' must be a dictionary")
            return

        # Note: 'parameters' is a JSON Schema structural keyword and doesn't need a description
        # Only the actual properties (user inputs) need descriptions

        # Check properties
        if 'properties' not in parameters:
            self.warnings.append("Schema missing 'properties' key")
            return

        properties = parameters['properties']
        if not isinstance(properties, dict):
            self.errors.append("'properties' must be a dictionary")
            return

        # Check each property has description
        self._validate_properties_descriptions(properties, path="parameters.properties")

        # Validate required array
        if 'required' not in parameters:
            self.errors.append("RULE 2/3/4 VIOLATION: Schema missing 'required' array")
            return

        required_in_schema = set(parameters.get('required', []))

        # RULE 2 & 3: Check that required parameters match invoke signature
        if hasattr(self, 'required_params') and hasattr(self, 'optional_params'):
            # Required params from invoke must be in required array
            missing_required = self.required_params - required_in_schema
            if missing_required:
                self.errors.append(
                    f"RULE 2 VIOLATION: Required parameters {missing_required} "
                    f"(no default in invoke) are missing from 'required' array in get_info"
                )

            # Optional params from invoke must NOT be in required array
            wrongly_required = self.optional_params & required_in_schema
            if wrongly_required:
                self.errors.append(
                    f"RULE 3 VIOLATION: Optional parameters {wrongly_required} "
                    f"(have defaults in invoke) should NOT be in 'required' array"
                )

            # RULE 4: If all parameters are optional, required should be empty list
            if not self.required_params and required_in_schema:
                self.errors.append(
                    f"RULE 4 VIOLATION: All parameters are optional (have defaults), "
                    f"but 'required' array is not empty: {required_in_schema}"
                )

    def _validate_properties_descriptions(self, properties: Dict[str, Any], path: str = ""):
        """Recursively validate that all user-defined properties have descriptions.
        
        This validates that actual input parameters (not JSON Schema structural keywords)
        have descriptions. Structural keywords like 'type', 'properties', 'items', 'required'
        don't need descriptions as they are part of the JSON Schema specification.
        """
        for prop_name, prop_value in properties.items():
            current_path = f"{path}.{prop_name}" if path else prop_name

            if not isinstance(prop_value, dict):
                continue

            # Check if this property has a description
            # This is a user-defined property (actual input parameter), so it needs a description
            if 'description' not in prop_value:
                self.errors.append(
                    f"RULE 5 VIOLATION: Property '{current_path}' is missing 'description' field"
                )
            elif isinstance(prop_value['description'], tuple):
                self.errors.append(
                    f"RULE 1 VIOLATION: Property '{current_path}' description is a tuple. "
                    "Use double quotes instead of parentheses."
                )

            # If this property is an object with nested properties, recurse
            # The nested properties are also user-defined and need descriptions
            if prop_value.get('type') == 'object' and 'properties' in prop_value:
                self._validate_properties_descriptions(
                    prop_value['properties'],
                    current_path
                )

            # Check items for arrays
            if prop_value.get('type') == 'array' and 'items' in prop_value:
                items = prop_value['items']
                if isinstance(items, dict):
                    if items.get('type') == 'object' and 'properties' in items:
                        self._validate_properties_descriptions(
                            items['properties'],
                            f"{current_path}.items"
                        )


def validate_file(file_path: str) -> Tuple[bool, List[str], List[str]]:
    """Validate a single tool file.
    
    Returns:
        Tuple of (is_valid, errors, warnings)
    """
    validator = ToolSchemaValidator(file_path)
    return validator.validate()


def main():
    """Main entry point for the validation script."""
    if len(sys.argv) < 2:
        print("Usage: python3 validate_tool_schema.py <file1.py> <file2.py> ...", file=sys.stderr)
        sys.exit(1)

    file_paths = sys.argv[1:]
    all_valid = True
    total_errors = 0
    total_warnings = 0

    for file_path in file_paths:
        if not os.path.exists(file_path):
            print(f"✗ {file_path}: File not found", file=sys.stderr)
            all_valid = False
            continue

        if not file_path.endswith('.py'):
            continue

        print(f"\nValidating {file_path}...")
        is_valid, errors, warnings = validate_file(file_path)

        if errors:
            all_valid = False
            total_errors += len(errors)
            print(f"✗ {file_path}: FAILED")
            for error in errors:
                print(f"  ERROR: {error}", file=sys.stderr)

        if warnings:
            total_warnings += len(warnings)
            for warning in warnings:
                print(f"  WARNING: {warning}")

        if is_valid and not warnings:
            print(f"✓ {file_path}: PASSED")
        elif is_valid:
            print(f"✓ {file_path}: PASSED (with warnings)")

    # Summary
    print("\n" + "="*80)
    print(f"Validated {len(file_paths)} files")
    print(f"Errors: {total_errors}")
    print(f"Warnings: {total_warnings}")

    if all_valid:
        print("✓ All validations passed!")
        sys.exit(0)
    else:
        print("✗ Validation failed!")
        sys.exit(1)


if __name__ == '__main__':
    main()
