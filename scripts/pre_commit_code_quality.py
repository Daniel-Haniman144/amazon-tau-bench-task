#!/usr/bin/env python3
"""Pre-commit hook for code quality checks.

This script performs static analysis on Python tool files to ensure
code quality standards are met before committing.

Checks performed:
- Forbidden statements (print, exec, eval)
- Unused variables and imports
- Return statement validation (json.dumps usage in invoke())
"""

import ast
import sys
import os
from pathlib import Path
from collections import defaultdict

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


class CodeQualityChecker:
    def __init__(self, file_path):
        self.file_path = file_path
        self.content = ""
        self.tree = None
        self.errors = []
        self.warnings = []
        self.info = []
        self.metrics = {}

    def load_file(self):
        try:
            with open(self.file_path, 'r') as f:
                self.content = f.read()
            self.tree = ast.parse(self.content)
            return True
        except Exception as e:
            self.errors.append(f"Failed to parse file: {e}")
            return False

    def check_forbidden_statements(self):
        """Check for forbidden statements like print and exec"""
        issues = []
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    if node.func.id == 'print':
                        issues.append(f"Forbidden 'print' statement at line {node.lineno}")
                    elif node.func.id == 'exec':
                        issues.append(f"Forbidden 'exec' statement at line {node.lineno}")
                    elif node.func.id == 'eval':
                        issues.append(f"Forbidden 'eval' statement at line {node.lineno}")
        return issues

    def check_unused_variables(self):
        """Detect unused variables within functions"""
        issues = []
        for node in ast.walk(self.tree):
            if isinstance(node, ast.FunctionDef):
                assigned_vars = set()
                used_vars = set()

                for child in ast.walk(node):
                    if isinstance(child, ast.Name):
                        if isinstance(child.ctx, ast.Store):
                            assigned_vars.add(child.id)
                        elif isinstance(child.ctx, ast.Load):
                            used_vars.add(child.id)

                unused = assigned_vars - used_vars
                # Filter out common patterns
                unused = {v for v in unused if not v.startswith('_') and v not in ['data', 'self', 'cls']}

                if unused:
                    issues.append(f"Unused variables in {node.name}(): {', '.join(sorted(unused))}")

        return issues

    def check_unused_imports(self):
        """Detect unused imports"""
        issues = []
        imported_names = set()
        used_names = set()

        for node in ast.walk(self.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    name = alias.asname if alias.asname else alias.name
                    imported_names.add(name)
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    name = alias.asname if alias.asname else alias.name
                    imported_names.add(name)
            elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                used_names.add(node.id)
            elif isinstance(node, ast.Attribute):
                # Check base name
                if isinstance(node.value, ast.Name):
                    used_names.add(node.value.id)

        unused_imports = imported_names - used_names
        # Common imports that are OK if unused
        ok_unused = {'Optional', 'List', 'Tuple', 'Union', 'Any', 'Dict'}
        unused_imports = unused_imports - ok_unused

        if unused_imports:
            issues.append(f"Unused imports: {', '.join(sorted(unused_imports))}")

        return issues

    def check_missing_type_hints(self):
        """Check for missing type hints in function signatures"""
        issues = []
        for node in ast.walk(self.tree):
            if isinstance(node, ast.FunctionDef):
                # Check return type
                if not node.returns and node.name not in ['__init__', '__str__', '__repr__']:
                    issues.append(f"Missing return type hint in {node.name}()")

                # Check parameter types
                for arg in node.args.args:
                    if not arg.annotation and arg.arg not in ['self', 'cls']:
                        issues.append(f"Missing type hint for parameter '{arg.arg}' in {node.name}()")

        return issues

    def check_string_formatting(self):
        """Check for inconsistent string formatting"""
        issues = []
        has_fstring = False
        has_format = False
        has_percent = False

        for node in ast.walk(self.tree):
            if isinstance(node, ast.JoinedStr):
                has_fstring = True
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Attribute):
                    if node.func.attr == 'format':
                        has_format = True
            elif isinstance(node, ast.BinOp):
                if isinstance(node.op, ast.Mod):
                    has_percent = True

        formats = sum([has_fstring, has_format, has_percent])
        if formats > 1:
            methods = []
            if has_fstring:
                methods.append("f-strings")
            if has_format:
                methods.append(".format()")
            if has_percent:
                methods.append("% formatting")
            issues.append(f"Inconsistent string formatting: {', '.join(methods)}")

        return issues

    def check_error_handling(self):
        """Check for proper error handling patterns"""
        issues = []
        exception_types = set()

        for node in ast.walk(self.tree):
            if isinstance(node, ast.ExceptHandler):
                if node.type is None:
                    has_bare_except = True
                    issues.append(f"Bare except clause at line {node.lineno} (should specify exception type)")
                elif isinstance(node.type, ast.Name):
                    exception_types.add(node.type.id)

        # Check for overly broad exceptions
        if 'Exception' in exception_types:
            issues.append("Catching generic 'Exception' - consider more specific exceptions")

        return issues

    def check_nesting_depth(self):
        """Check for excessive nesting"""
        issues = []

        def get_depth(node, depth=0):
            max_depth = depth
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.If, ast.For, ast.While, ast.With)):
                    child_depth = get_depth(child, depth + 1)
                    max_depth = max(max_depth, child_depth)
            return max_depth

        for node in ast.walk(self.tree):
            if isinstance(node, ast.FunctionDef):
                depth = get_depth(node)
                if depth > 4:
                    issues.append(f"{node.name}() has excessive nesting depth: {depth} (>4)")
                elif depth > 3:
                    self.warnings.append(f"{node.name}() has high nesting depth: {depth}")

        return issues

    def check_code_duplication(self):
        """Check for duplicate code patterns"""
        issues = []
        lines = self.content.split('\n')
        line_groups = defaultdict(list)

        for i, line in enumerate(lines):
            stripped = line.strip()
            if len(stripped) > 20 and not stripped.startswith('#'):
                line_groups[stripped].append(i + 1)

        for line, occurrences in line_groups.items():
            if len(occurrences) > 2:
                issues.append(f"Duplicate line at lines {occurrences}: '{line[:50]}...'")

        return issues

    def check_return_json_dumps(self):
        """Check that all return statements in invoke use json.dumps"""
        issues = []
        
        def check_node_for_returns(node):
            """Recursively check nodes, skipping nested function definitions"""
            for child in ast.iter_child_nodes(node):
                # If we encounter a nested function, skip it entirely
                if isinstance(child, ast.FunctionDef):
                    continue
                
                # Check return statements
                if isinstance(child, ast.Return) and child.value:
                    # Check if return is json.dumps(...)
                    is_json_dumps = False
                    if isinstance(child.value, ast.Call):
                        if isinstance(child.value.func, ast.Attribute):
                            if child.value.func.attr == 'dumps':
                                is_json_dumps = True
                    
                    if not is_json_dumps:
                        issues.append(f"Return statement at line {child.lineno} in invoke() does not use json.dumps()")
                
                # Recursively check all other nodes (except FunctionDef which we already skipped)
                check_node_for_returns(child)
        
        for node in ast.walk(self.tree):
            if isinstance(node, ast.FunctionDef) and node.name == 'invoke':
                check_node_for_returns(node)
        
        return issues

    def check_data_validation(self):
        """Check for proper input validation"""
        issues = []
        for node in ast.walk(self.tree):
            if isinstance(node, ast.FunctionDef) and node.name == 'invoke':
                # Check if data parameter is validated
                has_data_check = False
                for child in ast.walk(node):
                    if isinstance(child, ast.Call):
                        if isinstance(child.func, ast.Name):
                            if child.func.id == 'isinstance':
                                has_data_check = True

                if not has_data_check:
                    self.warnings.append("invoke() doesn't validate 'data' parameter type")

        return issues

    def run_all_checks(self):
        """Run all quality checks"""
        if not self.load_file():
            return False

        check_methods = [
            ('forbidden_statements', self.check_forbidden_statements),
            ('unused_variables', self.check_unused_variables),
            ('unused_imports', self.check_unused_imports),
            ('return_json_dumps', self.check_return_json_dumps),
        ]

        for name, method in check_methods:
            try:
                issues = method()
                if issues:
                    self.errors.extend(issues)
            except Exception as e:
                self.warnings.append(f"Check '{name}' failed: {e}")

        return len(self.errors) == 0


def main():
    if len(sys.argv) < 2:
        print("No files to check")
        return 0

    files = sys.argv[1:]
    all_passed = True

    for file_path in files:
        print(f"\n{'='*70}")
        print(f"Checking: {file_path}")
        print('='*70)

        checker = CodeQualityChecker(file_path)
        passed = checker.run_all_checks()

        if not passed:
            all_passed = False
            print(f"\n[FAILED] Found {len(checker.errors)} code quality issue(s) in {file_path}:")
            print("-" * 50)
            for i, error in enumerate(checker.errors, 1):
                print(f"  {i}. {error}")
            print()
            print("HOW TO FIX:")
            print("  - Review each issue listed above")
            print("  - Forbidden statements (print/exec/eval): Remove or replace with proper logging")
            print("  - Unused imports/variables: Remove them or prefix with underscore if intentional")
            print("  - Missing json.dumps in invoke(): Wrap return values with json.dumps()")

        if checker.warnings:
            print(f"\n[WARNING] {len(checker.warnings)} warning(s) detected:")
            for i, warning in enumerate(checker.warnings, 1):
                print(f"  {i}. {warning}")

        if passed and not checker.warnings:
            print("\n[PASSED] All code quality checks passed for this file.")

    if not all_passed:
        print("\n" + "="*70)
        print("[FAILED] CODE QUALITY CHECKS FAILED")
        print("="*70)
        print("\nSUMMARY: One or more files have code quality issues that must be fixed.")
        print("Please review the errors above and fix them before committing.")
        print("\nFor more information, see: CONTRIBUTING.md")
        return 1

    print("\n" + "="*70)
    print("[PASSED] ALL CODE QUALITY CHECKS PASSED")
    print("="*70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
