# Copyright Sierra

import logging
import random
import time
from hashlib import sha256
import re
import json
import difflib
from tau_bench.envs.tool import Tool
from typing import Any, Callable, Dict, List, Type, Optional, Set, Union, Tuple
from tau_bench.envs.user import load_user, UserStrategy
from tau_bench.types import (
    Action,
    ActionResult,
    Task,
    EnvInfo,
    EnvResetResponse,
    EnvResponse,
    RewardResult,
    RewardOutputInfo,
    RewardActionInfo,
    RESPOND_ACTION_NAME,
)

ToHashable = Union[
    str, int, float, Dict[str, "ToHashable"], List["ToHashable"], Set["ToHashable"]
]
Hashable = Union[str, int, float, Tuple["Hashable"], Tuple[Tuple[str, "Hashable"]]]


def to_hashable(item: ToHashable) -> Hashable:
    if isinstance(item, dict):
        return tuple((key, to_hashable(value)) for key, value in sorted(item.items()))
    elif isinstance(item, list):
        return tuple(to_hashable(element) for element in item)
    elif isinstance(item, set):
        return tuple(sorted(to_hashable(element) for element in item))
    else:
        return item


def consistent_hash(
    value: Hashable,
) -> str:
    return sha256(str(value).encode("utf-8")).hexdigest()


class Env(object):
    def __init__(
        self,
        data_load_func: Callable[[], Dict[str, Any]],
        tools: List[Type[Tool]],
        tasks: List[Task],
        wiki: str,
        rules: List[str],
        user_strategy: Union[str, UserStrategy],
        user_model: str,
        user_provider: Optional[str] = None,
        task_index: Optional[int] = None,
        populate_data_diff: bool = False,
    ) -> None:
        super().__init__()
        self.data_load_func = data_load_func
        self.data = data_load_func()
        self.populate_data_diff = populate_data_diff
        self.tools_map: Dict[str, Type[Tool]] = {
            tool.get_info()["function"]["name"]: tool for tool in tools
        }
        self.tools_info = [tool.get_info() for tool in tools]
        self.terminate_tools = []
        self.tasks = tasks
        if task_index is not None:
            self.task_index = task_index
        if tasks and task_index is not None:
            self.task = tasks[self.task_index]
        self.wiki = wiki
        self.rules = rules
        self.user = load_user(
            user_strategy=user_strategy, model=user_model, provider=user_provider
        )
        self.actions: List[Action] = []

    def reset(self, task_index: Optional[int] = None) -> EnvResetResponse:
        if task_index is None:
            task_index = random.randint(0, len(self.tasks))
        self.task_index = task_index
        self.data = self.data_load_func()
        self.task = self.tasks[task_index]
        self.actions = []
        initial_observation = self.user.reset(instruction=self.task.instruction)
        return EnvResetResponse(
            observation=initial_observation, info=EnvInfo(task=self.task, source="user")
        )

    def step(self, action: Action) -> EnvResponse:
        self.actions.append(action)

        info = EnvInfo(task=self.task)
        reward = 0
        done = False
        if action.name == RESPOND_ACTION_NAME:
            observation = self.user.step(action.kwargs["content"])
            info.source = "user"
            done = "###STOP###" in observation
        elif action.name in self.tools_map:
            try:
                observation = self.tools_map[action.name].invoke(
                    data=self.data, **action.kwargs
                )
            except Exception as e:
                observation = f"Error: {e}"
            info.source = action.name
            if action.name in self.terminate_tools:
                done = True
        else:
            observation = f"Unknown action {action.name}"
            info.source = action.name

        if done:
            reward_res = self.calculate_reward()
            reward = reward_res.reward
            info.reward_info = reward_res
            info.user_cost = self.user.get_total_cost()
        return EnvResponse(observation=observation, reward=reward, done=done, info=info)

    def _clean_for_hash(self, obj: Any) -> Any:
        """Normalize data to reduce false mismatches in state hashing.

        - Drop volatile keys (ids, timestamps that change per run)
        - Coerce numeric-like strings to numbers for stable comparison
        """
        VOLATILE_KEYS = {"audit_trail_id", "created_at", "updated_at"}

        if isinstance(obj, dict):
            cleaned = {}
            for k, v in obj.items():
                if k in VOLATILE_KEYS:
                    continue
                cleaned[k] = self._clean_for_hash(v)
            return cleaned
        elif isinstance(obj, list):
            return [self._clean_for_hash(x) for x in obj]
        elif isinstance(obj, set):
            return {self._clean_for_hash(x) for x in obj}
        elif isinstance(obj, float):
            return round(obj, 4)
        elif isinstance(obj, int):
            return float(obj)
        elif isinstance(obj, str):
            # If string looks like a number, coerce to float for stable typing
            s = obj.strip()
            if re.fullmatch(r"[-+]?\d+(\.\d+)?", s):
                try:
                    return float(s)
                except Exception:
                    return obj
            return obj
        else:
            return obj

    def get_data_hash(self) -> str:
        cleaned = self._clean_for_hash(self.data)
        logging.debug(f"Cleaned data for hashing: {str(cleaned)[:100]}...")
        return consistent_hash(to_hashable(cleaned))
    
    def get_data_diff(self, data1: Any, data2: Any) -> str:
        """Calculate a human-readable diff between two data states."""
        # Convert both data states to normalized JSON strings for diffing
        cleaned1 = self._clean_for_hash(data1)
        cleaned2 = self._clean_for_hash(data2)
        
        json1 = json.dumps(cleaned1, sort_keys=True, indent=2)
        json2 = json.dumps(cleaned2, sort_keys=True, indent=2)
        
        # Generate unified diff
        diff = difflib.unified_diff(
            json1.splitlines(keepends=True),
            json2.splitlines(keepends=True),
            fromfile='Expected Data',
            tofile='Agent Data',
            lineterm=''
        )

        return "\n".join(line.rstrip() for line in diff if line.strip())

    def calculate_reward(self) -> RewardResult:
        logging.info("calculate_reward: calculating reward...")
        data_hash = self.get_data_hash()
        agent_data = None
        if self.populate_data_diff:
            agent_data = self.data.copy()  # Store agent's final data state
        reward = 1.0
        actions = [
            action for action in self.task.actions if action.name != RESPOND_ACTION_NAME
        ]

        # Check if the database changes are correct. If they are not correct, then we set the reward to 0.
        # TODO: cache gt_data_hash in tasks.py (low priority)
        executed_actions: List[ActionResult] = []
        self.data = self.data_load_func()
        for action in self.task.actions:
            if action.name not in self.terminate_tools:                
                start_time = time.time()
                res = self.step(action)
                is_error = "Error:" in res.observation
                executed_actions.append(
                    ActionResult(
                        name=action.name,
                        arguments=action.kwargs,
                        result=res.observation if not is_error else None,
                        error=None if not is_error else res.observation,
                        status="success" if not is_error else "failure",
                        execution_time=time.time() - start_time,
                    )
                )
        gt_data_hash = self.get_data_hash()
        expected_data = None
        if self.populate_data_diff:
            expected_data = self.data.copy()  # Store expected final data state
        
        # Store both hashes for comparison
        agent_data_hash = data_hash
        expected_data_hash = gt_data_hash
        data_state_matches = (agent_data_hash == expected_data_hash)
        
        # Calculate data diff if states don't match
        data_diff = ""
        if not data_state_matches and self.populate_data_diff:
            data_diff = self.get_data_diff(expected_data, agent_data)
        
        logging.info(f"calculate_reward:  {agent_data_hash}")
        logging.info(f"calculate_reward:  {expected_data_hash}")

        info = RewardActionInfo(
            r_actions=data_state_matches, 
            gt_data_hash=gt_data_hash,
            agent_data_hash=agent_data_hash,
            expected_data_hash=expected_data_hash,
            data_state_matches=data_state_matches,
            data_diff=data_diff
        )
        if not info.r_actions:
            reward = 0.0

        if len(self.task.outputs) > 0:
            # check outputs
            r_outputs = 1.0
            outputs = {}
            for output in self.task.outputs:
                found = False
                for action in self.actions:
                    if (
                        action.name == RESPOND_ACTION_NAME
                        and output.lower()
                        in action.kwargs["content"].lower().replace(",", "")
                    ):
                        found = True
                        break
                outputs[output] = found
                if not found:
                    r_outputs = 0.0
                    reward = 0.0
            info = RewardOutputInfo(
                r_outputs=r_outputs,
                outputs=outputs,
                r_actions=info.r_actions,
                gt_data_hash=info.gt_data_hash,
                agent_data_hash=info.agent_data_hash,
                expected_data_hash=info.expected_data_hash,
                data_state_matches=info.data_state_matches,
                data_diff=info.data_diff
            )
            
        return RewardResult(reward=reward, info=info, actions=actions, executed_actions=executed_actions)
