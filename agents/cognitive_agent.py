"""

GZ-Core Research Architecture

Main Cognitive Agent

Coordinates all cognitive modules.

Author: Vipul Research Labs
"""

from __future__ import annotations

"""
============================================================

GZ-Core Cognitive Agent

Implements the complete cognitive pipeline

Current State
      │
      ▼
State Encoder
      │
      ▼
Structural Tension
      │
      ▼
Distributed Predictor
      │
      ▼
Priority Engine
      │
      ▼
Gap Resolution Memory
      │
      ▼
Adaptive Exploration
      │
      ▼
Environment
      │
      ▼
State Update

============================================================
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

from engine.state import State
from engine.future_state import FutureState

from engine.encoder import (
    StateEncoder,
)

from engine.structural_tension import (
    StructuralTensionOperator,
)

from engine.predictor import (
    DistributedPredictor,
    FutureCandidate,
)

from engine.priority import (
    PriorityEngine,
    PriorityReport,
)

from engine.grm import (
    GapResolutionMemory,
    GapSignature,
    GRMRecord,
)

from engine.exploration import (
    AdaptiveExplorationEngine,
)

from engine.environment import (
    Environment,
)


# ============================================================
# Cognitive Cycle Report
# ============================================================

@dataclass
class CognitiveCycle:

    cycle: int

    goal: str

    selected_candidate: str

    priority_score: float

    structural_tension: float

    observation: str

    success: bool

    metadata: Dict[str, Any] = field(default_factory=dict)


# ============================================================
# Cognitive Agent
# ============================================================

class CognitiveAgent:

    """
    Main execution engine of GZ-Core.
    """

    def __init__(self):

        self.state = State()

        self.goal: Optional[FutureState] = None

        self.encoder = StateEncoder()

        self.tension = StructuralTensionOperator()

        self.predictor = DistributedPredictor()

        self.priority = PriorityEngine()

        self.memory = GapResolutionMemory()

        self.explorer = AdaptiveExplorationEngine()

        self.environment = Environment()

        self.history: List[CognitiveCycle] = []

        self.cycle = 0

    # --------------------------------------------------------
    # Goal Initialization
    # --------------------------------------------------------

    def initialize_goal(
        self,
        goal: FutureState,
    ):

        self.goal = goal

        self.state.current_goal = goal.goal_name

    # --------------------------------------------------------

    @property
    def current_goal(self):

        return self.goal

    # --------------------------------------------------------

    def has_goal(self):

        return self.goal is not None

    # --------------------------------------------------------

    def reset_history(self):

        self.history.clear()

        self.cycle = 0

    # --------------------------------------------------------

    def memory_statistics(self):

        return self.memory.statistics()


    # --------------------------------------------------------
    # One Complete Cognitive Cycle
    # --------------------------------------------------------

    def cognitive_cycle(self) -> Dict[str, Any]:

        if self.goal is None:

            raise RuntimeError(
                "No future goal has been initialized."
            )

        self.cycle += 1

        # ----------------------------------------------------
        # Encode Current + Future States
        # ----------------------------------------------------

        encoded = self.encoder.encode(

            self.state,

            self.goal,

        )

        # ----------------------------------------------------
        # Compute Structural Tension
        # ----------------------------------------------------

        tension_report = self.tension.compute(

            encoded,

        )

        # ----------------------------------------------------
        # Predict Multiple Future Transformations
        # ----------------------------------------------------

        prediction = self.predictor.generate(

            self.state,

            self.goal,

        )

        if not prediction.candidates:

            raise RuntimeError(
                "Predictor generated no candidates."
            )

        # ----------------------------------------------------
        # Build Gap Signature
        # ----------------------------------------------------

        gap_signature = GapSignature(

            knowledge=tension_report.gap_vector.knowledge,

            resources=tension_report.gap_vector.resources,

            constraints=tension_report.gap_vector.constraints,

            memory=tension_report.gap_vector.memory,

            environment=tension_report.gap_vector.environment,

        )

        # ----------------------------------------------------
        # Search Gap Resolution Memory
        # ----------------------------------------------------

        memory_lookup: Dict[str, GRMRecord] = {}

        memory = self.memory.best(

            gap_signature,

        )

        if memory is not None:

            for candidate in prediction.candidates:

                memory_lookup[candidate.candidate_id] = memory

        # ----------------------------------------------------
        # Priority Evaluation
        # ----------------------------------------------------

        priority_reports = self.priority.rank(

            prediction.candidates,

            memory_lookup,

        )

        if not priority_reports:

            raise RuntimeError(
                "Priority engine produced no reports."
            )

        best_priority = priority_reports[0]

        candidate = best_priority.candidate

        # ----------------------------------------------------
        # Adaptive Exploration
        # ----------------------------------------------------

        exploration = self.explorer.explore(

            best_priority,

            memory,

        )

        # ----------------------------------------------------
        # Execute Selected Transformation
        # ----------------------------------------------------

        action = {

            "name": candidate.transformation,

            "candidate": candidate.name,

        }

        result = self.environment.execute(

            action,

        )


        # ----------------------------------------------------
        # Update Current State
        # ----------------------------------------------------

        if result.state_updates:

            self.state.knowledge.update(

                result.state_updates

            )

        if result.environment_updates:

            self.state.environment.update(

                result.environment_updates

            )

        # ----------------------------------------------------
        # Store Structural Experience
        # ----------------------------------------------------

        record = GRMRecord(

            gap=gap_signature,

            transformation=candidate.transformation,

            current_state=self.state.state_id,

            future_state=self.goal.future_state_id,

            predicted_tension=tension_report.tension,

            observed_tension=max(

                0.0,

                tension_report.tension - 0.10,

            ),

            execution_cost=candidate.execution_cost,

            reliability=candidate.reliability,

            confidence=candidate.reliability,

            metadata={

                "candidate": candidate.name,

                "exploration_mode": exploration.mode,

            },

        )

        self.memory.store(

            record,

        )

        # ----------------------------------------------------
        # Goal Progress
        # ----------------------------------------------------

        progress = min(

            self.goal.progress + 0.10,

            1.0,

        )

        self.goal.update_progress(

            progress,

        )

        # ----------------------------------------------------
        # Store Cognitive Cycle
        # ----------------------------------------------------

        cycle = CognitiveCycle(

            cycle=self.cycle,

            goal=self.goal.goal_name,

            selected_candidate=candidate.name,

            priority_score=best_priority.score,

            structural_tension=tension_report.tension,

            observation=result.observation,

            success=result.success,

            metadata={

                "priority": best_priority.to_dict(),

                "exploration": exploration.statistics,

                "reward": result.reward,

            },

        )

        self.history.append(

            cycle,

        )

        # ----------------------------------------------------
        # Return Summary
        # ----------------------------------------------------

        return {

            "cycle": self.cycle,

            "goal": self.goal.goal_name,

            "candidate": candidate.name,

            "transformation": candidate.transformation,

            "planner": "Priority Engine",

            "priority_score": best_priority.score,

            "gap_score": tension_report.normalized_tension,

            "tension": tension_report.tension,

            "dominant_gap": tension_report.dominant_component,

            "observation": result.observation,

            "reward": result.reward,

            "goal_progress": self.goal.progress,

            "memory_records": len(self.memory.records),

            "exploration_mode": exploration.mode,

            "exploration_boundary": exploration.boundary,

        }

    # --------------------------------------------------------
    # Multiple Cognitive Cycles
    # --------------------------------------------------------

    def run(

        self,

        steps: int = 10,

    ) -> List[Dict[str, Any]]:

        results = []

        for _ in range(steps):

            results.append(

                self.cognitive_cycle()

            )

        return results

    # --------------------------------------------------------
    # Statistics
    # --------------------------------------------------------

    def statistics(self) -> Dict[str, Any]:

        return {

            "cycles": self.cycle,

            "goal": None if self.goal is None else self.goal.title,

            "memory": self.memory.statistics(),

            "exploration": self.explorer.statistics(),

            "history": len(self.history),

        }

