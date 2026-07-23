"""

GZ-Core Research Architecture

Structural Tension Engine

Δ = Φ(H, x, P, M, E)

Author: Vipul Research Labs
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

from engine.encoder import EncodedState


# ============================================================
# Gap Vector δ
# ============================================================

@dataclass(frozen=True)
class GapVector:
    """
    Structural Gap Vector

        δ = (δK, δR, δC, δM, δE)

    Each component is normalized to [0,1].
    """

    knowledge: float
    resources: float
    constraints: float
    memory: float
    environment: float

    @property
    def total(self) -> float:

        return (
            self.knowledge
            + self.resources
            + self.constraints
            + self.memory
            + self.environment
        )

    @property
    def normalized(self) -> float:

        return self.total / 5.0

    def largest_gap(self):

        values = {

            "knowledge": self.knowledge,

            "resources": self.resources,

            "constraints": self.constraints,

            "memory": self.memory,

            "environment": self.environment,

        }

        return max(values, key=values.get)

    def to_dict(self):

        return {

            "knowledge": self.knowledge,

            "resources": self.resources,

            "constraints": self.constraints,

            "memory": self.memory,

            "environment": self.environment,

            "total": self.total,

            "normalized": self.normalized,

        }


# ============================================================
# Structural Tension Report
# ============================================================

@dataclass(frozen=True)
class StructuralTensionReport:

    gap_vector: GapVector

    tension: float

    normalized_tension: float

    dominant_component: str

    satisfied: bool

    details: Dict[str, Any]


# ============================================================
# Structural Gap Calculator
# ============================================================

class StructuralGapCalculator:
    """
    Computes structural distance between
    x(t) and H(t).
    """

    def compute_component_gap(
        self,
        current: Dict[str, Any],
        future: Dict[str, Any],
    ) -> float:

        keys = set(current.keys()) | set(future.keys())

        if not keys:
            return 0.0

        score = 0.0

        for key in keys:

            if key not in current:

                score += 1.0
                continue

            if key not in future:

                score += 1.0
                continue

            c = current[key]
            f = future[key]

            if isinstance(c, (int, float)) and isinstance(f, (int, float)):

                score += min(abs(c - f), 1.0)

            elif c != f:

                score += 1.0

        return score / len(keys)


# ============================================================
# Structural Tension Operator Φ
# ============================================================

class StructuralTensionOperator:
    """
    ===========================================================

        Δc = Φ(x(t), H(t))

    Computes the structural tension between
    current cognition and desired cognition.

    This module performs

    • no learning
    • no planning
    • no optimization

    ===========================================================
    """

    def __init__(self):

        self.calculator = StructuralGapCalculator()

    # --------------------------------------------------------

    def compute(
        self,
        encoded: EncodedState,
        threshold: float = 0.01,
    ) -> StructuralTensionReport:

        current = encoded.current_components

        future = encoded.future_components

        vector = GapVector(

            knowledge=self.calculator.compute_component_gap(
                current["knowledge"],
                future["knowledge"],
            ),

            resources=self.calculator.compute_component_gap(
                current["resources"],
                future["resources"],
            ),

            constraints=self.calculator.compute_component_gap(
                current["constraints"],
                future["constraints"],
            ),

            memory=self.calculator.compute_component_gap(
                current["memory"],
                future["memory"],
            ),

            environment=self.calculator.compute_component_gap(
                current["environment"],
                future["environment"],
            ),

        )

        details = vector.to_dict()

        return StructuralTensionReport(

            gap_vector=vector,

            tension=vector.total,

            normalized_tension=vector.normalized,

            dominant_component=vector.largest_gap(),

            satisfied=vector.normalized <= threshold,

            details=details,

        )