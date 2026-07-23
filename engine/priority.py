"""

GZ-Core Research Architecture

Hierarchical Priority Vector (P)

P = [dF/dt, dT/dt, dW/dt, dS/dt, dR/dt, dE/dt]

Author: Vipul Research Labs
"""


from __future__ import annotations

"""
============================================================

GZ-Core Cognitive Architecture

Priority Engine

Implements the Hierarchical Priority Vector

P =
(
    Failure,
    Time,
    Resources,
    Reliability,
    Entropy,
    Safety,
    StructuralDistance
)

No Reinforcement Learning

No Reward

No Policy Optimization

Priority is computed purely from
structural reasoning.

============================================================
"""

from dataclasses import dataclass, field
from math import exp
from typing import Any, Dict

from engine.predictor import FutureCandidate
from engine.grm import GRMRecord
from engine.structural_tension import StructuralTensionReport


# ============================================================
# Priority Vector
# ============================================================


@dataclass
class PriorityVector:
    """
    Hierarchical Priority Vector

    Pf  : Failure

    Pt  : Time

    Pr  : Resources

    Pρ  : Reliability

    Pe  : Entropy

    Ps  : Safety

    Pd  : Structural Distance
    """

    failure: float = 0.0

    time: float = 0.0

    resources: float = 0.0

    reliability: float = 0.0

    entropy: float = 0.0

    safety: float = 0.0

    structural_distance: float = 0.0

    @property
    def total(self) -> float:

        return (

            self.failure +

            self.time +

            self.resources +

            self.reliability +

            self.entropy +

            self.safety +

            self.structural_distance

        )

    @property
    def normalized(self) -> Dict[str, float]:

        total = self.total

        if total <= 0.0:

            return {

                "failure": 0.0,

                "time": 0.0,

                "resources": 0.0,

                "reliability": 0.0,

                "entropy": 0.0,

                "safety": 0.0,

                "structural_distance": 0.0,

            }

        return {

            "failure": self.failure / total,

            "time": self.time / total,

            "resources": self.resources / total,

            "reliability": self.reliability / total,

            "entropy": self.entropy / total,

            "safety": self.safety / total,

            "structural_distance": self.structural_distance / total,

        }


# ============================================================
# Priority Report
# ============================================================


@dataclass
class PriorityReport:

    candidate: FutureCandidate

    vector: PriorityVector

    score: float

    dominant: str

    explanation: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:

        return {

            "candidate": self.candidate.name,

            "score": self.score,

            "dominant": self.dominant,

            "vector": self.vector.normalized,

            "explanation": self.explanation,

        }


# ============================================================
# Base Operator
# ============================================================


class PriorityOperator:

    """
    Base class for every
    priority operator.
    """

    name = "Operator"

    def evaluate(

        self,

        candidate: FutureCandidate,

        tension: StructuralTensionReport,

        memory: GRMRecord | None,

    ) -> float:

        raise NotImplementedError


# ============================================================
# Failure Operator
# ============================================================


class FailureOperator(PriorityOperator):

    name = "Failure"

    def evaluate(

        self,

        candidate,

        tension,

        memory,

    ) -> float:

        return min(

            tension.normalized_tension,

            1.0,

        )


# ============================================================
# Time Operator
# ============================================================


class TimeOperator(PriorityOperator):

    name = "Time"

    def evaluate(

        self,

        candidate,

        tension,

        memory,

    ) -> float:

        return max(

            0.0,

            1.0 - candidate.execution_cost,

        )


# ============================================================
# Resource Operator
# ============================================================


class ResourceOperator(PriorityOperator):

    name = "Resources"

    def evaluate(

        self,

        candidate,

        tension,

        memory,

    ) -> float:

        return max(

            0.0,

            1.0 - candidate.execution_cost,

        )


# ============================================================
# Reliability Operator
# ============================================================


class ReliabilityOperator(PriorityOperator):

    name = "Reliability"

    def evaluate(

        self,

        candidate,

        tension,

        memory,

    ) -> float:

        value = candidate.reliability

        if memory is not None:

            value = (

                value +

                memory.confidence

            ) / 2.0

        return max(

            0.0,

            min(

                value,

                1.0,

            ),

        )


# ============================================================
# Entropy Operator
# ============================================================


class EntropyOperator(PriorityOperator):

    name = "Entropy"

    def evaluate(

        self,

        candidate,

        tension,

        memory,

    ) -> float:

        return max(

            0.0,

            1.0 - candidate.uncertainty,

        )


# ============================================================
# Safety Operator
# ============================================================


class SafetyOperator(PriorityOperator):

    name = "Safety"

    def evaluate(

        self,

        candidate,

        tension,

        memory,

    ) -> float:

        safety = exp(

            -tension.normalized_tension

        )

        return max(

            0.0,

            min(

                safety,

                1.0,

            ),

        )


# ============================================================
# Structural Distance Operator
# ============================================================


class StructuralDistanceOperator(PriorityOperator):

    """
    Structural distance represents how
    far the candidate remains from the
    desired future state.

    Smaller remaining distance
    indicates a better candidate.
    """

    name = "StructuralDistance"

    def evaluate(

        self,

        candidate,

        tension,

        memory,

    ) -> float:

        return max(

            0.0,

            1.0 -

            tension.normalized_tension,

        )


# ============================================================
# Dynamic Priority Weights
# ============================================================


@dataclass
class PriorityWeights:

    failure: float = 1.0

    time: float = 1.0

    resources: float = 1.0

    reliability: float = 1.0

    entropy: float = 1.0

    safety: float = 1.0

    structural_distance: float = 1.0

    @property
    def normalized(self):

        total = (

            self.failure +

            self.time +

            self.resources +

            self.reliability +

            self.entropy +

            self.safety +

            self.structural_distance

        )

        if total <= 0.0:

            total = 1.0

        return {

            "failure": self.failure / total,

            "time": self.time / total,

            "resources": self.resources / total,

            "reliability": self.reliability / total,

            "entropy": self.entropy / total,

            "safety": self.safety / total,

            "structural_distance":
                self.structural_distance / total,

        }


# ============================================================
# Dynamic Weight Generator
# ============================================================


class WeightGenerator:

    """
    Generates structural weights.

    No Reinforcement Learning.

    No reward optimisation.

    Pure structural reasoning.
    """

    def generate(

        self,

        candidate: FutureCandidate,

        memory: GRMRecord | None,

    ) -> PriorityWeights:

        tension = candidate.tension.normalized_tension

        confidence = 0.50

        if memory is not None:

            confidence = memory.confidence

        weights = PriorityWeights()

        # Failure importance

        weights.failure = (

            1.0 +

            tension

        )

        # Fast execution

        weights.time = (

            1.0 +

            (1.0 - candidate.execution_cost)

        )

        # Resource efficiency

        weights.resources = (

            1.0 +

            (1.0 - candidate.execution_cost)

        )

        # Memory confidence

        weights.reliability = (

            candidate.reliability +

            confidence

        )

        # Low uncertainty preferred

        weights.entropy = (

            1.0 +

            (1.0 - candidate.uncertainty)

        )

        # Safer transformation

        weights.safety = (

            1.0 +

            (1.0 - tension)

        )

        # Structural closeness

        weights.structural_distance = (

            1.0 +

            (1.0 - tension)

        )

        return weights


# ============================================================
# Weighted Priority
# ============================================================


class WeightedPriority:

    """
    Computes

        Score = W · P

    using the dynamic structural weights.
    """

    @staticmethod
    def score(

        vector: PriorityVector,

        weights: PriorityWeights,

    ) -> float:

        w = weights.normalized

        return (

            vector.failure *

            w["failure"]

            +

            vector.time *

            w["time"]

            +

            vector.resources *

            w["resources"]

            +

            vector.reliability *

            w["reliability"]

            +

            vector.entropy *

            w["entropy"]

            +

            vector.safety *

            w["safety"]

            +

            vector.structural_distance *

            w["structural_distance"]

        )

# ============================================================
# Priority Engine
# ============================================================


class PriorityEngine:
    """
    ============================================================

    Hierarchical Priority Engine

    Computes

        P =

        (
            Failure,
            Time,
            Resources,
            Reliability,
            Entropy,
            Safety,
            Structural Distance
        )

    then evaluates

        Score = W · P

    where

        W is the dynamic structural
        weight vector.

    This module performs no learning,
    no reinforcement learning,
    and no reward optimisation.

    ============================================================
    """

    def __init__(self):

        self.failure = FailureOperator()

        self.time = TimeOperator()

        self.resources = ResourceOperator()

        self.reliability = ReliabilityOperator()

        self.entropy = EntropyOperator()

        self.safety = SafetyOperator()

        self.distance = StructuralDistanceOperator()

        self.weight_generator = WeightGenerator()

    # ---------------------------------------------------------

    def evaluate(

        self,

        candidate: FutureCandidate,

        memory: GRMRecord | None = None,

    ) -> PriorityReport:

        tension = candidate.tension

        vector = PriorityVector(

            failure=self.failure.evaluate(

                candidate,

                tension,

                memory,

            ),

            time=self.time.evaluate(

                candidate,

                tension,

                memory,

            ),

            resources=self.resources.evaluate(

                candidate,

                tension,

                memory,

            ),

            reliability=self.reliability.evaluate(

                candidate,

                tension,

                memory,

            ),

            entropy=self.entropy.evaluate(

                candidate,

                tension,

                memory,

            ),

            safety=self.safety.evaluate(

                candidate,

                tension,

                memory,

            ),

            structural_distance=self.distance.evaluate(

                candidate,

                tension,

                memory,

            ),

        )

        weights = self.weight_generator.generate(

            candidate,

            memory,

        )

        score = WeightedPriority.score(

            vector,

            weights,

        )

        normalized = vector.normalized

        dominant = max(

            normalized,

            key=normalized.get,

        )

        return PriorityReport(

            candidate=candidate,

            vector=vector,

            score=score,

            dominant=dominant,

            explanation={

                "failure": vector.failure,

                "time": vector.time,

                "resources": vector.resources,

                "reliability": vector.reliability,

                "entropy": vector.entropy,

                "safety": vector.safety,

                "structural_distance": vector.structural_distance,

                "weights": weights.normalized,

            },

        )

    # ---------------------------------------------------------

    def rank(

        self,

        candidates: list[FutureCandidate],

        memories: dict[str, GRMRecord] | None = None,

    ) -> list[PriorityReport]:

        memories = memories or {}

        reports: list[PriorityReport] = []

        for candidate in candidates:

            memory = memories.get(

                candidate.candidate_id

            )

            reports.append(

                self.evaluate(

                    candidate,

                    memory,

                )

            )

        reports.sort(

            key=lambda report: report.score,

            reverse=True,

        )

        return reports

    # ---------------------------------------------------------

    def best(

        self,

        candidates: list[FutureCandidate],

        memories: dict[str, GRMRecord] | None = None,

    ) -> PriorityReport | None:

        ranked = self.rank(

            candidates,

            memories,

        )

        if not ranked:

            return None

        return ranked[0]

    # ---------------------------------------------------------

    def explain(

        self,

        report: PriorityReport,

    ) -> dict:

        """
        Returns a serializable explanation
        of why the candidate received
        its priority score.
        """

        return {

            "candidate": report.candidate.name,

            "score": report.score,

            "dominant_factor": report.dominant,

            "priority_vector": report.vector.normalized,

            "details": report.explanation,

        }
