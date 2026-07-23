"""

GZ-Core Research Architecture

Decision Planner

Selects the action that maximally reduces
structural tension while respecting the
Hierarchical Priority Vector.

Author: Vipul Research Labs
"""

from __future__ import annotations

from typing import List, Dict, Any

from engine.priority import PriorityVector
from engine.memory import GapResolutionMemory
from engine.explorer import Explorer
from engine.tension import GapResult


class Planner:

    def __init__(
        self,
        priority: PriorityVector,
        memory: GapResolutionMemory,
        explorer: Explorer,
    ):

        self.priority = priority
        self.memory = memory
        self.explorer = explorer

    # ----------------------------------------------------

    def build_gap_signature(
        self,
        gap: GapResult
    ) -> Dict[str, float]:

        return {

            "knowledge": gap.knowledge_gap,

            "resource": gap.resource_gap,

            "constraint": gap.constraint_gap,

            "memory": gap.memory_gap,

            "environment": gap.environment_gap,

        }

    # ----------------------------------------------------

    def plan(
        self,
        gap: GapResult,
        candidate_actions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:

        gap_signature = self.build_gap_signature(gap)

        # ---------------------------------------------
        # 1. Try Gap Resolution Memory
        # ---------------------------------------------

        memory_record = self.memory.retrieve(gap_signature)

        if memory_record:

            return {

                "source": "GRM",

                "action": memory_record.strategy,

                "confidence": memory_record.confidence,

                "gap_score": gap.score

            }

        # ---------------------------------------------
        # 2. Score Candidate Actions
        # ---------------------------------------------

        best_action = None

        best_score = -1.0

        for action in candidate_actions:

            score = self.priority.score_action(
                action["metrics"]
            )

            if score > best_score:

                best_score = score

                best_action = action

        # ---------------------------------------------
        # 3. Exploration
        # ---------------------------------------------

        if best_action is None:

            self.explorer.expand()

            return {

                "source": "Explorer",

                "action": self.explorer.choose_candidates(),

                "confidence": 0.0,

                "gap_score": gap.score

            }

        # ---------------------------------------------
        # 4. Return Decision
        # ---------------------------------------------

        return {

            "source": "Planner",

            "action": best_action,

            "confidence": best_score,

            "gap_score": gap.score

        }