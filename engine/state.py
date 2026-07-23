"""

GZ-Core Research Architecture

Current State Representation (x(t))

The State class represents everything the cognitive agent currently
knows about itself and its progress toward future goals.

Author: Vipul Research Labs
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List
from uuid import uuid4


@dataclass
class State:
    """
    ============================================================
    GZ-Core Current Cognitive State

        x(t) = {K, R, C, M, E}

    K : Knowledge
    R : Resources
    C : Constraints
    M : Memory
    E : Environment

    This class represents the CURRENT cognitive state.

    It does not contain prediction, planning,
    exploration or future information.

    ============================================================
    """

    # ==========================================================
    # Identity
    # ==========================================================

    state_id: str = field(default_factory=lambda: str(uuid4()))

    current_goal: str = ""

    created_at: datetime = field(default_factory=datetime.utcnow)

    updated_at: datetime = field(default_factory=datetime.utcnow)

    # ==========================================================
    # Structural Cognitive Components
    # ==========================================================

    knowledge: Dict[str, Any] = field(default_factory=dict)

    resources: Dict[str, Any] = field(default_factory=dict)

    constraints: Dict[str, Any] = field(default_factory=dict)

    memory: Dict[str, Any] = field(default_factory=dict)

    environment: Dict[str, Any] = field(default_factory=dict)

    # ==========================================================
    # Runtime Information
    # ==========================================================

    completed_goals: List[str] = field(default_factory=list)

    action_history: List[Dict[str, Any]] = field(default_factory=list)

    # ==========================================================
    # Internal Utility
    # ==========================================================

    def _touch(self) -> None:
        self.updated_at = datetime.utcnow()

    # ==========================================================
    # Goal
    # ==========================================================

    def set_goal(self, goal: str) -> None:
        self.current_goal = goal
        self._touch()

    def complete_goal(self) -> None:

        if self.current_goal:

            self.completed_goals.append(self.current_goal)

            self.current_goal = ""

            self._touch()

    # ==========================================================
    # Knowledge
    # ==========================================================

    def update_knowledge(
        self,
        key: str,
        value: Any,
    ) -> None:

        self.knowledge[key] = value

        self._touch()

    def get_knowledge(
        self,
        key: str,
        default=None,
    ):

        return self.knowledge.get(key, default)

    # ==========================================================
    # Resources
    # ==========================================================

    def update_resource(
        self,
        key: str,
        value: Any,
    ) -> None:

        self.resources[key] = value

        self._touch()

    def get_resource(
        self,
        key: str,
        default=None,
    ):

        return self.resources.get(key, default)

    # ==========================================================
    # Constraints
    # ==========================================================

    def update_constraint(
        self,
        key: str,
        value: Any,
    ) -> None:

        self.constraints[key] = value

        self._touch()

    def get_constraint(
        self,
        key: str,
        default=None,
    ):

        return self.constraints.get(key, default)

    # ==========================================================
    # Memory
    # ==========================================================

    def update_memory(
        self,
        key: str,
        value: Any,
    ) -> None:

        self.memory[key] = value

        self._touch()

    def get_memory(
        self,
        key: str,
        default=None,
    ):

        return self.memory.get(key, default)

    # ==========================================================
    # Environment
    # ==========================================================

    def update_environment(
        self,
        key: str,
        value: Any,
    ) -> None:

        self.environment[key] = value

        self._touch()

    def get_environment(
        self,
        key: str,
        default=None,
    ):

        return self.environment.get(key, default)

    # ==========================================================
    # Action History
    # ==========================================================

    def record_action(
        self,
        action: str,
        outcome: str,
        metadata: Dict[str, Any] | None = None,
    ) -> None:

        self.action_history.append(
            {
                "timestamp": datetime.utcnow().isoformat(),
                "action": action,
                "outcome": outcome,
                "metadata": metadata or {},
            }
        )

        self._touch()

    # ==========================================================
    # Reset State
    # ==========================================================

    def reset(self) -> None:

        self.knowledge.clear()

        self.resources.clear()

        self.constraints.clear()

        self.memory.clear()

        self.environment.clear()

        self.action_history.clear()

        self.completed_goals.clear()

        self.current_goal = ""

        self._touch()

    # ==========================================================
    # Summary
    # ==========================================================

    def summary(self) -> Dict[str, Any]:

        return {

            "state_id": self.state_id,

            "current_goal": self.current_goal,

            "knowledge": len(self.knowledge),

            "resources": len(self.resources),

            "constraints": len(self.constraints),

            "memory": len(self.memory),

            "environment": len(self.environment),

            "completed_goals": len(self.completed_goals),

            "actions": len(self.action_history),

        }

    # ==========================================================
    # Serialization
    # ==========================================================

    def to_dict(self) -> Dict[str, Any]:

        return {

            "state_id": self.state_id,

            "current_goal": self.current_goal,

            "knowledge": self.knowledge,

            "resources": self.resources,

            "constraints": self.constraints,

            "memory": self.memory,

            "environment": self.environment,

            "completed_goals": self.completed_goals,

            "action_history": self.action_history,

            "created_at": self.created_at.isoformat(),

            "updated_at": self.updated_at.isoformat(),

        }