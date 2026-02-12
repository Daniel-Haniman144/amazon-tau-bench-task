#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple


def load_json_with_duplicates(path: Path) -> Tuple[Any, List[str], str]:
    """Load JSON file and detect duplicate keys."""
    duplicates: List[str] = []
    content = path.read_text(encoding="utf-8")
    
    def hook(pairs):
        d: Dict[str, Any] = {}
        for k, v in pairs:
            if k in d:
                duplicates.append(k)
            d[k] = v
        return d
    
    try:
        data = json.loads(content, object_pairs_hook=hook)
        return data, duplicates, ""
    except json.JSONDecodeError as e:
        return None, duplicates, f"JSON decode error: {e}"
    except Exception as e:
        return None, duplicates, f"Unexpected parse error: {e}"


def check_keys_no_control(obj: Any, path_stack: List[str], errors: List[str]) -> None:
    """Recursively check for invalid keys: empty strings, control characters, non-string types.
    
    This validation ensures all keys can be safely used with sorted() function in hashing operations.
    """
    if isinstance(obj, dict):
        for k, v in obj.items():
            # Check if key is string (required for sorted() operations in hashing)
            if not isinstance(k, str):
                errors.append(
                    f"{'/'.join(path_stack)}: non-string key found (type: {type(k).__name__}, value: {repr(k)}). "
                    f"All dictionary keys must be strings to support sorting operations."
                )
            else:
                # Check for empty keys
                if k.strip() == "":
                    errors.append(f"{'/'.join(path_stack)}: empty or whitespace-only key: {repr(k)}")
                # Check for control characters in keys
                if any(ord(c) < 32 for c in k):
                    bad_chars = [f"0x{ord(c):02x}" for c in k if ord(c) < 32]
                    errors.append(
                        f"{'/'.join(path_stack)}: key contains control characters {bad_chars}: {repr(k)}"
                    )
            check_keys_no_control(v, path_stack + [str(k)], errors)
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            check_keys_no_control(item, path_stack + [f"[{idx}]"], errors)


def find_json_files(base: Path) -> List[Path]:
    """Find all JSON files in base/*/data/ directories."""
    return sorted(base.glob("**/data/*.json"))


def main():
    parser = argparse.ArgumentParser(description="Validate envs/**/data JSON files")
    parser.add_argument("--base", default="envs", help="Base folder to search (default: envs)")
    parser.add_argument("--fail-on-warn", action="store_true", help="Exit non-zero on warnings as well as errors")
    args = parser.parse_args()

    base = Path(args.base)
    if not base.exists():
        print(f"Base path not found: {base}", file=sys.stderr)
        sys.exit(2)

    files = find_json_files(base)
    if not files:
        print("No JSON data files found.")
        return

    total = len(files)
    errors_found = 0
    warnings_found = 0

    for p in files:
        print(f"Checking {p}")
        data, duplicates, parse_err = load_json_with_duplicates(p)
        file_errors: List[str] = []

        if parse_err:
            print(f"  ❌ ERROR: {parse_err}")
            errors_found += 1
            continue

        if duplicates:
            file_errors.append(f"Duplicate keys detected: {', '.join(sorted(set(duplicates)))}")

        check_keys_no_control(data, [p.as_posix()], file_errors)

        if file_errors:
            errors_found += 1
            for e in file_errors:
                print(f"  ❌ ERROR: {e}")
        else:
            print("  ✅ OK")

    print("\n" + "="*60)
    print("Summary:")
    print(f"  Files checked: {total}")
    print(f"  Errors: {errors_found}")
    print(f"  Warnings: {warnings_found}")
    print("="*60)

    if errors_found > 0 or (args.fail_on_warn and warnings_found > 0):
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
