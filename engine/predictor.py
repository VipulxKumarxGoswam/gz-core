from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any, Dict, List
from uuid import uuid4

from engine.state import State
from engine.future_state import FutureState
from engine.encoder import StateEncoder
from engine.structural_tension import (
    StructuralTensionOperator,
    StructuralTensionReport,
)


# ============================================================
# Future Candidate
# ============================================================

@dataclass
class FutureCandidate:
    """
    One predicted future structural state.

    fi ∈ F

    Every candidate represents one possible
    structural transformation from x(t)
    toward H(t).
    """

    candidate_id: str = field(default_factory=lambda: str(uuid4()))

    name: str = ""

    transformation: str = ""

    predicted_state: State | None = None

    tension: StructuralTensionReport | None = None

    execution_cost: float = 0.0

    reliability: float = 0.5

    uncertainty: float = 0.5

    exploration_benefit: float = 0.0

    metadata: Dict[str, Any] = field(default_factory=dict)


# ============================================================
# Prediction Report
# ============================================================

@dataclass
class PredictionReport:
    """
    Result produced by the Distributed Predictor.
    """

    current_state: str

    future_goal: str

    candidates: List[FutureCandidate]

    generated: int

    def best_by_tension(self):

        if not self.candidates:
            return None

        return min(
            self.candidates,
            key=lambda c: c.tension.tension
        )


# ============================================================
# Distributed Predictor
# ============================================================

class DistributedPredictor:
    """
    ===========================================================

    Distributed Predictor

        F = {f1,f2,...,fn}

    Generates multiple structurally different
    future states.

    This module NEVER chooses a candidate.

    Selection belongs to the Priority Engine.

    ===========================================================
    """

    def __init__(self):

        self.encoder = StateEncoder()

        self.tension = StructuralTensionOperator()

    # =======================================================

    def generate(
        self,
        current: State,
        future: FutureState,
    ) -> PredictionReport:

        candidates: List[FutureCandidate] = []

        candidates.extend(
            self._knowledge_candidates(
                current,
                future,
            )
        )

        candidates.extend(
            self._resource_candidates(
                current,
                future,
            )
        )

        candidates.extend(
            self._constraint_candidates(
                current,
                future,
            )
        )

        candidates.extend(
            self._memory_candidates(
                current,
                future,
            )
        )

        candidates.extend(
            self._environment_candidates(
                current,
                future,
            )
        )
        print("DEBUG TYPE:", type(current))
        print("DEBUG MODULE:", type(current).__module__)
        print("DEBUG ATTRS:", dir(current))
        print("DEBUG DICT:", getattr(current, "__dict__", {}))
        return PredictionReport(

            current_state=current.state_id,

            future_goal=future.goal_name,

            candidates=candidates,

            generated=len(candidates),

        )


    # =======================================================
    # Knowledge Candidate
    # =======================================================

    def _knowledge_candidates(
        self,
        current: State,
        future: FutureState,
    ) -> List[FutureCandidate]:

        candidate = deepcopy(current)

        for key, value in future.knowledge.items():
            candidate.knowledge[key] = value

        encoded = self.encoder.encode(
            candidate,
            future,
        )

        report = self.tension.compute(encoded)

        return [

            FutureCandidate(

                name="Future State",

                transformation="State Evolution",

                predicted_state=candidate,

                tension=report,

                execution_cost=0.20,

                reliability=0.80,

                uncertainty=0.20,

                exploration_benefit=0.20,

                metadata={
                    "updated_component": "knowledge",
                },

            )

        ]

    # =======================================================
    # Resource Candidate
    # =======================================================

    def _resource_candidates(
        self,
        current: State,
        future: FutureState,
    ) -> List[FutureCandidate]:

        candidate = deepcopy(current)

        for key, value in future.resources.items():
            candidate.resources[key] = value

        encoded = self.encoder.encode(
            candidate,
            future,
        )

        report = self.tension.compute(encoded)

        return [

            FutureCandidate(

                name="Resource Transformation",

                transformation="Resource Allocation",

                predicted_state=candidate,

                tension=report,

                execution_cost=0.35,

                reliability=0.85,

                uncertainty=0.15,

                exploration_benefit=0.10,

                metadata={
                    "updated_component": "resources",
                },

            )

        ]

    # =======================================================
    # Constraint Candidate
    # =======================================================

    def _constraint_candidates(
        self,
        current: State,
        future: FutureState,
    ) -> List[FutureCandidate]:

        candidate = deepcopy(current)

        for key, value in future.constraints.items():
            candidate.constraints[key] = value

        encoded = self.encoder.encode(
            candidate,
            future,
        )

        report = self.tension.compute(encoded)

        return [

            FutureCandidate(

                name="Constraint Transformation",

                transformation="Constraint Satisfaction",

                predicted_state=candidate,

                tension=report,

                execution_cost=0.45,

                reliability=0.75,

                uncertainty=0.25,

                exploration_benefit=0.15,

                metadata={
                    "updated_component": "constraints",
                },

            )

        ]

    # =======================================================
    # Memory Candidate
    # =======================================================

    def _memory_candidates(
        self,
        current: State,
        future: FutureState,
    ) -> List[FutureCandidate]:

        candidate = deepcopy(current)

        for key, value in future.memory.items():
            candidate.memory[key] = value

        encoded = self.encoder.encode(
            candidate,
            future,
        )

        report = self.tension.compute(encoded)

        return [

            FutureCandidate(

                name="Memory Transformation",

                transformation="Memory Consolidation",

                predicted_state=candidate,

                tension=report,

                execution_cost=0.25,

                reliability=0.82,

                uncertainty=0.18,

                exploration_benefit=0.18,

                metadata={
                    "updated_component": "memory",
                },

            )

        ]

    # =======================================================
    # Environment Candidate
    # =======================================================

    def _environment_candidates(
        self,
        current: State,
        future: FutureState,
    ) -> List[FutureCandidate]:

        candidate = deepcopy(current)

        for key, value in future.environment.items():
            candidate.environment[key] = value

        encoded = self.encoder.encode(
            candidate,
            future,
        )

        report = self.tension.compute(encoded)

        return [

            FutureCandidate(

                name="Environment Transformation",

                transformation="Environment Adaptation",

                predicted_state=candidate,

                tension=report,

                execution_cost=0.50,

                reliability=0.72,

                uncertainty=0.28,

                exploration_benefit=0.35,

                metadata={
                    "updated_component": "environment",
                },

            )

        ]


    # =======================================================
    # Candidate Utilities
    # =======================================================

    def rank_by_tension(
        self,
        report: PredictionReport,
    ) -> List[FutureCandidate]:
        """
        Return candidates ordered by increasing
        structural tension.
        """

        return sorted(
            report.candidates,
            key=lambda c: c.tension.tension,
        )

    # =======================================================

    def rank_by_reliability(
        self,
        report: PredictionReport,
    ) -> List[FutureCandidate]:
        """
        Return candidates ordered by reliability.
        """

        return sorted(
            report.candidates,
            key=lambda c: c.reliability,
            reverse=True,
        )

    # =======================================================

    def summarize(
        self,
        report: PredictionReport,
    ) -> List[Dict[str, Any]]:
        """
        Produce a lightweight summary for
        visualization and later operators.
        """

        output = []

        for candidate in report.candidates:

            output.append(

                {

                    "candidate_id": candidate.candidate_id,

                    "name": candidate.name,

                    "transformation": candidate.transformation,

                    "execution_cost": candidate.execution_cost,

                    "reliability": candidate.reliability,

                    "uncertainty": candidate.uncertainty,

                    "exploration_benefit": candidate.exploration_benefit,

                    "tension": candidate.tension.tension,

                    "normalized_tension":
                        candidate.tension.normalized_tension,

                    "dominant_gap":
                        candidate.tension.dominant_component,

                }

            )

        return output

    # =======================================================

    def candidate_count(
        self,
        report: PredictionReport,
    ) -> int:

        return len(report.candidates)

    # =======================================================

    def best_candidate(
        self,
        report: PredictionReport,
    ) -> FutureCandidate | None:
        """
        Convenience wrapper.

        Final selection still belongs
        to the Priority Engine.
        """

        return report.best_by_tension()

    # =======================================================

    def component_statistics(
        self,
        report: PredictionReport,
    ) -> Dict[str, float]:
        """
        Average structural measures over
        all predicted futures.
        """

        if not report.candidates:

            return {

                "average_tension": 0.0,

                "average_cost": 0.0,

                "average_reliability": 0.0,

                "average_uncertainty": 0.0,

            }

        n = len(report.candidates)

        return {

            "average_tension":

                sum(
                    c.tension.normalized_tension
                    for c in report.candidates
                ) / n,

            "average_cost":

                sum(
                    c.execution_cost
                    for c in report.candidates
                ) / n,

            "average_reliability":

                sum(
                    c.reliability
                    for c in report.candidates
                ) / n,

            "average_uncertainty":

                sum(
                    c.uncertainty
                    for c in report.candidates
                ) / n,

        }
