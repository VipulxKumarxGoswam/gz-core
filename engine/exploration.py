"""

GZ-Core Research Architecture

Adaptive Exploration Engine

Ω(t+1) ⊇ Ω(t)

Author: Vipul Research Labs
"""

from __future__ import annotations

"""
============================================================

GZ-Core Cognitive Architecture

Adaptive Structural Exploration Engine

Ω(t)

Exploration is NOT random.

Exploration is triggered only when
current structural transformations
cannot sufficiently reduce structural tension.

No Reinforcement Learning

No Reward

No Q-learning

No Bellman Equation

============================================================
"""

from dataclasses import dataclass, field
from copy import deepcopy
from typing import Any, Dict, List, Optional
from uuid import uuid4

from engine.predictor import FutureCandidate
from engine.priority import PriorityReport
from engine.grm import GRMRecord

# ============================================================
# Exploration Modes
# ============================================================


class ExplorationMode:

    REUSE = "reuse"

    LOCAL = "local"

    GLOBAL = "global"


# ============================================================
# Adaptive Exploration Boundary Ω
# ============================================================


@dataclass
class ExplorationBoundary:

    radius: float = 0.25

    minimum_radius: float = 0.10

    maximum_radius: float = 2.00

    expansion_rate: float = 1.50

    cycles: int = 0

    def expand(self) -> None:

        self.radius = min(
            self.maximum_radius,
            self.radius * self.expansion_rate,
        )

        self.cycles += 1

    def contract(self) -> None:

        self.radius = max(
            self.minimum_radius,
            self.radius / self.expansion_rate,
        )

    def reset(self) -> None:

        self.radius = self.minimum_radius

        self.cycles = 0


# ============================================================
# Exploration Candidate
# ============================================================


@dataclass
class ExplorationCandidate:

    exploration_id: str = field(
        default_factory=lambda: str(uuid4())
    )

    candidate: FutureCandidate | None = None

    mode: str = ExplorationMode.LOCAL

    novelty: float = 0.0

    confidence: float = 0.0

    exploration_cost: float = 0.0

    estimated_improvement: float = 0.0

    metadata: Dict[str, Any] = field(
        default_factory=dict
    )


# ============================================================
# Exploration Report
# ============================================================


@dataclass
class ExplorationReport:

    mode: str

    selected: Optional[ExplorationCandidate]

    candidates: List[ExplorationCandidate]

    boundary: float

    statistics: Dict[str, Any] = field(
        default_factory=dict
    )


# ============================================================
# Structural Explorer
# ============================================================


class StructuralExplorer:
    """
    Generates structurally-valid
    exploration candidates.

    Exploration is driven only by
    structural tension.
    """

    def __init__(self):

        self.boundary = ExplorationBoundary()


    # ========================================================
    # GRM Reuse Decision
    # ========================================================

    def should_reuse(
        self,
        priority: PriorityReport,
        memory: GRMRecord | None,
    ) -> bool:
        """
        Reuse an existing structural transformation only when
        sufficient structural confidence exists.
        """

        if memory is None:
            return False

        if memory.confidence >= 0.75:
            return True

        return False

    # ========================================================
    # Boundary Expansion Decision
    # ========================================================

    def should_expand(
        self,
        priority: PriorityReport,
    ) -> bool:
        """
        Expand Ω only when the remaining structural
        tension indicates that existing transformations
        are insufficient.
        """

        if priority.vector.failure > 0.60:
            return True

        if priority.vector.entropy > 0.50:
            return True

        return False

    # ========================================================
    # Structural Novelty
    # ========================================================

    def novelty(
        self,
        candidate: FutureCandidate,
        memory: GRMRecord | None,
    ) -> float:

        if memory is None:
            return 1.0

        novelty = 1.0 - memory.confidence

        return max(
            0.0,
            min(
                novelty,
                1.0,
            ),
        )

    # ========================================================
    # Structural Confidence
    # ========================================================

    def confidence(
        self,
        candidate: FutureCandidate,
        memory: GRMRecord | None,
    ) -> float:

        if memory is None:
            return candidate.reliability

        confidence = (
            candidate.reliability +
            memory.confidence
        ) / 2.0

        return max(
            0.0,
            min(
                confidence,
                1.0,
            ),
        )

    # ========================================================
    # Local Structural Exploration
    # ========================================================

    def generate_local_candidates(
        self,
        candidate: FutureCandidate,
        memory: GRMRecord | None,
    ) -> List[ExplorationCandidate]:

        candidates: List[ExplorationCandidate] = []

        #
        # Local exploration modifies only
        # execution characteristics while
        # remaining near the current
        # structural transformation.
        #

        scales = (
            0.90,
            1.00,
            1.10,
        )

        for scale in scales:

            c = deepcopy(candidate)

            c.execution_cost *= scale

            candidates.append(

                ExplorationCandidate(

                    candidate=c,

                    mode=ExplorationMode.LOCAL,

                    novelty=self.novelty(
                        c,
                        memory,
                    ),

                    confidence=self.confidence(
                        c,
                        memory,
                    ),

                    exploration_cost=abs(
                        scale - 1.0
                    ),

                    estimated_improvement=max(
                        0.0,
                        1.0 - c.tension.normalized_tension,
                    ),

                    metadata={
                        "scale": scale,
                        "boundary": self.boundary.radius,
                    },

                )

            )

        return candidates

    # ========================================================
    # Global Structural Exploration
    # ========================================================

    def generate_global_candidates(
        self,
        candidate: FutureCandidate,
    ) -> List[ExplorationCandidate]:

        candidates: List[ExplorationCandidate] = []

        scales = (
            0.50,
            0.75,
            1.25,
            1.50,
        )

        for scale in scales:

            c = deepcopy(candidate)

            c.execution_cost *= scale

            candidates.append(

                ExplorationCandidate(

                    candidate=c,

                    mode=ExplorationMode.GLOBAL,

                    novelty=1.0,

                    confidence=max(
                        0.10,
                        candidate.reliability * 0.80,
                    ),

                    exploration_cost=scale,

                    estimated_improvement=max(
                        0.0,
                        1.0 - c.tension.normalized_tension,
                    ),

                    metadata={
                        "scale": scale,
                        "boundary": self.boundary.radius,
                    },

                )

            )

        return candidates



# ============================================================
# Exploration Engine
# ============================================================

class AdaptiveExplorationEngine:
    """
    ===========================================================

    Adaptive Structural Exploration Engine

    Coordinates

        • GRM Reuse
        • Local Exploration
        • Global Exploration

    according to the current structural state.

    ===========================================================
    """

    def __init__(self):

        self.explorer = StructuralExplorer()

    # --------------------------------------------------------
    # Explore
    # --------------------------------------------------------

    def explore(
        self,
        priority: PriorityReport,
        memory: GRMRecord | None = None,
    ) -> ExplorationReport:

        candidate = priority.candidate

        generated: List[ExplorationCandidate] = []

        selected: ExplorationCandidate | None = None

        mode = ExplorationMode.LOCAL

        # ----------------------------------------------------
        # Reuse Existing Structural Transformation
        # ----------------------------------------------------

        if self.explorer.should_reuse(
            priority,
            memory,
        ):

            self.explorer.boundary.contract()

            selected = ExplorationCandidate(

                candidate=deepcopy(candidate),

                mode=ExplorationMode.REUSE,

                novelty=0.0,

                confidence=memory.confidence,

                exploration_cost=0.0,

                estimated_improvement=max(
                    0.0,
                    1.0 - candidate.tension.normalized_tension,
                ),

                metadata={
                    "memory_id": memory.memory_id,
                    "transformation": memory.transformation,
                },
            )

            generated.append(selected)

            mode = ExplorationMode.REUSE

        else:

            # ----------------------------------------------
            # Decide Local vs Global Exploration
            # ----------------------------------------------

            if self.explorer.should_expand(priority):

                self.explorer.boundary.expand()

                mode = ExplorationMode.GLOBAL

                generated.extend(

                    self.explorer.generate_global_candidates(
                        candidate,
                    )

                )

            else:

                self.explorer.boundary.contract()

                generated.extend(

                    self.explorer.generate_local_candidates(
                        candidate,
                        memory,
                    )

                )

            if generated:

                selected = max(

                    generated,

                    key=lambda c: (
                        c.confidence,
                        c.estimated_improvement,
                        -c.exploration_cost,
                    ),
                )

        return ExplorationReport(

            mode=mode,

            selected=selected,

            candidates=generated,

            boundary=self.explorer.boundary.radius,

            statistics={

                "generated": len(generated),

                "cycles": self.explorer.boundary.cycles,

                "radius": self.explorer.boundary.radius,

                "mode": mode,

            },

        )

    # --------------------------------------------------------
    # Planner Interface
    # --------------------------------------------------------

    def select(
        self,
        priority_reports: List[PriorityReport],
    ) -> FutureCandidate | None:
        """
        Used by planner.py.

        Selects the best structural transformation after
        adaptive exploration.
        """

        if not priority_reports:
            return None

        report = self.explore(
            priority_reports[0],
            None,
        )

        if report.selected is None:
            return None

        return report.selected.candidate

    # --------------------------------------------------------
    # Batch Exploration
    # --------------------------------------------------------

    def batch_explore(
        self,
        priorities: List[PriorityReport],
        memories: Dict[str, GRMRecord] | None = None,
    ) -> List[ExplorationReport]:

        reports: List[ExplorationReport] = []

        memories = memories or {}

        for priority in priorities:

            memory = memories.get(
                priority.candidate.candidate_id
            )

            reports.append(

                self.explore(
                    priority,
                    memory,
                )

            )

        return reports

    # --------------------------------------------------------
    # Boundary Control
    # --------------------------------------------------------

    def reset(self) -> None:

        self.explorer.boundary.reset()

    @property
    def boundary(self) -> ExplorationBoundary:

        return self.explorer.boundary

    # --------------------------------------------------------
    # Statistics
    # --------------------------------------------------------

    def statistics(self) -> Dict[str, Any]:

        return {

            "radius": self.boundary.radius,

            "cycles": self.boundary.cycles,

            "maximum_radius": self.boundary.maximum_radius,

            "minimum_radius": self.boundary.minimum_radius,

        }


