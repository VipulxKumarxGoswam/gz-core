"""

GZ-Core Research Architecture

Future Goal Representation (H)

A Goal represents the desired future state that the
agent is trying to achieve.

Author: Vipul Research Labs
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict
from uuid import uuid4


@dataclass
class FutureState:
    """
    ============================================================
    GZ-Core Desired Future State

        H(t) = {K*, R*, C*, M*, E*}

    Represents the desired structural cognitive state.

    This class contains only the desired future structure.
    It does not represent the current state and performs
    no planning or prediction.

    ============================================================
    """

    # ==========================================================
    # Identity
    # ==========================================================

    future_state_id: str = field(default_factory=lambda: str(uuid4()))

    goal_name: str = ""

    description: str = ""

    created_at: datetime = field(default_factory=datetime.utcnow)

    # ==========================================================
    # Desired Structural Components
    # ==========================================================

    knowledge: Dict[str, Any] = field(default_factory=dict)

    resources: Dict[str, Any] = field(default_factory=dict)

    constraints: Dict[str, Any] = field(default_factory=dict)

    memory: Dict[str, Any] = field(default_factory=dict)

    environment: Dict[str, Any] = field(default_factory=dict)

    # ==========================================================
    # Goal Metadata
    # ==========================================================

    priority: float = 1.0

    progress: float = 0.0

    completed: bool = False

    # ==========================================================
    # Internal Utility
    # ==========================================================

    def _clamp(self) -> None:

        self.progress = max(0.0, min(self.progress, 1.0))

        self.completed = self.progress >= 1.0

    # ==========================================================
    # Goal Progress
    # ==========================================================

    def update_progress(self, value: float) -> None:

        self.progress = value

        self._clamp()

    def is_complete(self) -> bool:

        return self.completed

    # ==========================================================
    # Desired Knowledge
    # ==========================================================

    def update_knowledge(
        self,
        key: str,
        value: Any,
    ) -> None:

        self.knowledge[key] = value

    # ==========================================================
    # Desired Resources
    # ==========================================================

    def update_resource(
        self,
        key: str,
        value: Any,
    ) -> None:

        self.resources[key] = value

    # ==========================================================
    # Desired Constraints
    # ==========================================================

    def update_constraint(
        self,
        key: str,
        value: Any,
    ) -> None:

        self.constraints[key] = value

    # ==========================================================
    # Desired Memory
    # ==========================================================

    def update_memory(
        self,
        key: str,
        value: Any,
    ) -> None:

        self.memory[key] = value

    # ==========================================================
    # Desired Environment
    # ==========================================================

    def update_environment(
        self,
        key: str,
        value: Any,
    ) -> None:

        self.environment[key] = value

    # ==========================================================
    # Summary
    # ==========================================================

    def summary(self):

        return {

            "future_state_id": self.future_state_id,

            "goal_name": self.goal_name,

            "knowledge": len(self.knowledge),

            "resources": len(self.resources),

            "constraints": len(self.constraints),

            "memory": len(self.memory),

            "environment": len(self.environment),

            "priority": self.priority,

            "progress": self.progress,

            "completed": self.completed,

        }

    # ==========================================================
    # Serialization
    # ==========================================================

    def to_dict(self):

        return {

            "future_state_id": self.future_state_id,

            "goal_name": self.goal_name,

            "description": self.description,

            "knowledge": self.knowledge,

            "resources": self.resources,

            "constraints": self.constraints,

            "memory": self.memory,

            "environment": self.environment,

            "priority": self.priority,

            "progress": self.progress,

            "completed": self.completed,

            "created_at": self.created_at.isoformat(),

        }