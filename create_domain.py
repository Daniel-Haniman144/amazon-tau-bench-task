#!/usr/bin/env python3
"""
Domain Framework Generator
Creates a new domain framework with all necessary files and folders.
"""

import os
import sys
import argparse
from pathlib import Path


def snake_to_pascal(snake_str: str) -> str:
    """Convert snake_case to PascalCase."""
    return ''.join(word.capitalize() for word in snake_str.split('_'))


def create_domain(domain_name: str, base_path: str = None):
    """
    Create a new domain framework with all necessary files and folders.
    
    Args:
        domain_name: Name of the domain in snake_case (e.g., 'my_domain')
        base_path: Base path where domain should be created (defaults to current directory)
    """
    if base_path is None:
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    # Convert domain name to PascalCase for class names
    pascal_name = snake_to_pascal(domain_name)
    
    # Create domain root directory
    domain_path = os.path.join(base_path, domain_name)
    if os.path.exists(domain_path):
        print(f"Error: Domain '{domain_name}' already exists at {domain_path}")
        sys.exit(1)
    
    os.makedirs(domain_path)
    print(f"Created domain directory: {domain_path}")
    
    # Create data directory and __init__.py
    data_path = os.path.join(domain_path, "data")
    os.makedirs(data_path)
    
    data_init_content = """# Copyright Sierra

import json
import os
from typing import Any

FOLDER_PATH = os.path.dirname(__file__)


def load_data() -> dict[str, Any]:
    data = {}
    for filename in os.listdir(FOLDER_PATH):
        if filename.endswith(".json"):
            key = filename[:-5]  # Remove .json extension
            with open(os.path.join(FOLDER_PATH, filename)) as f:
                data[key] = json.load(f)
    return data
"""
    with open(os.path.join(data_path, "__init__.py"), "w") as f:
        f.write(data_init_content)
    print(f"  Created {domain_name}/data/__init__.py")
    
    # Create tools directory structure
    tools_path = os.path.join(domain_path, "tools")
    os.makedirs(tools_path)
    
    # Create interface folders with __init__.py
    for i in range(1, 6):
        interface_path = os.path.join(tools_path, f"interface_{i}")
        os.makedirs(interface_path)
        
        interface_init_content = f"ALL_TOOLS_INTERFACE_{i} = []\n"
        with open(os.path.join(interface_path, "__init__.py"), "w") as f:
            f.write(interface_init_content)
        print(f"  Created {domain_name}/tools/interface_{i}/__init__.py")
    
    # Create tools/__init__.py
    tools_init_content = """from .interface_1 import ALL_TOOLS_INTERFACE_1
from .interface_2 import ALL_TOOLS_INTERFACE_2
from .interface_3 import ALL_TOOLS_INTERFACE_3
from .interface_4 import ALL_TOOLS_INTERFACE_4
from .interface_5 import ALL_TOOLS_INTERFACE_5

ALL_TOOLS = [
    ALL_TOOLS_INTERFACE_1,
    ALL_TOOLS_INTERFACE_2,
    ALL_TOOLS_INTERFACE_3,
    ALL_TOOLS_INTERFACE_4,
    ALL_TOOLS_INTERFACE_5,
]
"""
    with open(os.path.join(tools_path, "__init__.py"), "w") as f:
        f.write(tools_init_content)
    print(f"  Created {domain_name}/tools/__init__.py")
    
    # Create domain __init__.py
    domain_init_content = f"""# Copyright Sierra

from tau_bench.envs.{domain_name}.env import Mock{pascal_name}DomainEnv as Mock{pascal_name}DomainEnv
"""
    with open(os.path.join(domain_path, "__init__.py"), "w") as f:
        f.write(domain_init_content)
    print(f"  Created {domain_name}/__init__.py")
    
    # Create env.py
    env_content = f"""from tau_bench.envs.{domain_name}.data import load_data
from tau_bench.envs.{domain_name}.rules import RULES
from tau_bench.envs.{domain_name}.tools import (
    ALL_TOOLS_INTERFACE_1,
    ALL_TOOLS_INTERFACE_2,
    ALL_TOOLS_INTERFACE_3,
    ALL_TOOLS_INTERFACE_4,
    ALL_TOOLS_INTERFACE_5,
)
from tau_bench.envs.{domain_name}.wiki import WIKI
from tau_bench.envs.base import Env
from typing import Optional, Union
from tau_bench.envs.user import UserStrategy


class Mock{pascal_name}DomainEnv(Env):
    def __init__(
        self,
        user_strategy: Union[str, UserStrategy] = UserStrategy.LLM,
        user_model: str = "gpt-4o",
        user_provider: Optional[str] = None,
        task_split: str = "test",
        task_index: Optional[int] = None,
        interface_num: Optional[int] = None,
        populate_data_diff: bool = False,
    ):
        match task_split:
            case "test":
                from tau_bench.envs.{domain_name}.tasks import tasks
            case "test_interface_1":
                from tau_bench.envs.{domain_name}.interface_1_tasks import INTERFACE_1_TEST as tasks
            case "test_interface_2":
                from tau_bench.envs.{domain_name}.interface_2_tasks import INTERFACE_2_TEST as tasks
            case "test_interface_3":
                from tau_bench.envs.{domain_name}.interface_3_tasks import INTERFACE_3_TEST as tasks
            case "test_interface_4":
                from tau_bench.envs.{domain_name}.interface_4_tasks import INTERFACE_4_TEST as tasks
            case "test_interface_5":
                from tau_bench.envs.{domain_name}.interface_5_tasks import INTERFACE_5_TEST as tasks
            case _:
                raise ValueError(f"Unknown task split: {{task_split}}")
        
        # Select tools based on interface_num
        match interface_num:
            case 1:
                tools = ALL_TOOLS_INTERFACE_1
            case 2:
                tools = ALL_TOOLS_INTERFACE_2
            case 3:
                tools = ALL_TOOLS_INTERFACE_3
            case 4:
                tools = ALL_TOOLS_INTERFACE_4
            case 5:
                tools = ALL_TOOLS_INTERFACE_5
            case _:
                raise ValueError(f"Unknown interface_num: {{interface_num}}")
        
        super().__init__(
            data_load_func=load_data,
            tools=tools,
            tasks=tasks,
            wiki=WIKI,
            rules=RULES,
            user_strategy=user_strategy,
            user_model=user_model,
            user_provider=user_provider,
            task_index=task_index,
            populate_data_diff=populate_data_diff,
        )
        self.terminate_tools = ["transfer_to_human_agents"]
"""
    with open(os.path.join(domain_path, "env.py"), "w") as f:
        f.write(env_content)
    print(f"  Created {domain_name}/env.py")
    
    # Create rules.py
    rules_content = """# Copyright Sierra

RULES = []
"""
    with open(os.path.join(domain_path, "rules.py"), "w") as f:
        f.write(rules_content)
    print(f"  Created {domain_name}/rules.py")
    
    # Create tasks.py
    tasks_content = """tasks = []
"""
    with open(os.path.join(domain_path, "tasks.py"), "w") as f:
        f.write(tasks_content)
    print(f"  Created {domain_name}/tasks.py")
    
    # Create tasks_test.py
    tasks_test_content = """from tau_bench.types import Action, Task

TASKS_TEST = []
"""
    with open(os.path.join(domain_path, "tasks_test.py"), "w") as f:
        f.write(tasks_test_content)
    print(f"  Created {domain_name}/tasks_test.py")
    
    # Create interface_X_tasks.py files
    for i in range(1, 6):
        interface_tasks_content = f"""from tau_bench.types import Action, Task

INTERFACE_{i}_TEST = []
"""
        with open(os.path.join(domain_path, f"interface_{i}_tasks.py"), "w") as f:
            f.write(interface_tasks_content)
        print(f"  Created {domain_name}/interface_{i}_tasks.py")
    
    # Create wiki.py
    wiki_content = """# Copyright Sierra

import os

FOLDER_PATH = os.path.dirname(__file__)

with open(os.path.join(FOLDER_PATH, "wiki.md"), "r") as f:
    WIKI = f.read()
"""
    with open(os.path.join(domain_path, "wiki.py"), "w") as f:
        f.write(wiki_content)
    print(f"  Created {domain_name}/wiki.py")
    
    # Create wiki.md
    wiki_title = ' '.join(word.capitalize() for word in domain_name.split('_'))
    wiki_md_content = f"""# {wiki_title}

"""
    with open(os.path.join(domain_path, "wiki.md"), "w") as f:
        f.write(wiki_md_content)
    print(f"  Created {domain_name}/wiki.md")
    
    print(f"\n✅ Successfully created domain '{domain_name}' at {domain_path}")
    print(f"\nNext steps:")
    print(f"  1. Add your domain-specific tools in {domain_name}/tools/interface_X/")
    print(f"  2. Update {domain_name}/rules.py with domain rules")
    print(f"  3. Add tasks to {domain_name}/tasks.py and interface_X_tasks.py files")
    print(f"  4. Document your domain in {domain_name}/wiki.md")
    print(f"  5. Add any JSON data files to {domain_name}/data/")


def main():
    parser = argparse.ArgumentParser(
        description="Create a new domain framework with all necessary files and folders.",
        epilog="Example: python create_domain.py my_new_domain"
    )
    parser.add_argument(
        "domain_name",
        help="Name of the domain in snake_case (e.g., 'customer_service', 'inventory_management')"
    )
    parser.add_argument(
        "--path",
        help="Base path where domain should be created (defaults to current directory)",
        default=None
    )
    
    args = parser.parse_args()
    
    # Validate domain name
    if not args.domain_name.replace('_', '').isalnum():
        print("Error: Domain name should only contain letters, numbers, and underscores")
        sys.exit(1)
    
    if not args.domain_name.islower():
        print("Warning: Domain name should be in snake_case (lowercase with underscores)")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(0)
    
    create_domain(args.domain_name, args.path)


if __name__ == "__main__":
    main()

