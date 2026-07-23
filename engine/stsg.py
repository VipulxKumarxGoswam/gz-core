"""

GZ-Core Research Architecture

Continuous Goal Generation

H(t+1) = G(Ω, M, E)

Author: Vipul Research Labs
"""

from __future__ import annotations

from typing import Optional

from engine.goal import Goal
from engine.memory import GapResolutionMemory
from engine.explorer import Explorer
from engine.environment import Environment
from engine.state import State


class GoalGenerator:

    def __init__(
        self,
        memory: GapResolutionMemory,
        explorer: Explorer,
        environment: Environment,
    ):

        self.memory = memory
        self.explorer = explorer
        self.environment = environment

    # -------------------------------------------------

    def generate(
        self,
        state: State,
    ) -> Goal:
        """
        Generate the next goal.
        """

        # ---------------------------------------------
        # Priority 1 : Improve Knowledge
        # ---------------------------------------------

        if len(state.knowledge) < 5:

            goal = Goal(
                goal_id="KNOWLEDGE_" + str(len(state.completed_goals) + 1),
                title="Increase Knowledge",
                description="Acquire additional knowledge."
            )

            goal.add_target(
                "knowledge_growth",
                True
            )

            return goal

        # ---------------------------------------------
        # Priority 2 : Improve Skills
        # ---------------------------------------------

        if len(state.skills) < 3:

            goal = Goal(
                goal_id="SKILL_" + str(len(state.completed_goals) + 1),
                title="Learn New Skill",
                description="Expand cognitive capability."
            )

            goal.add_target(
                "skill_growth",
                True
            )

            return goal

        # ---------------------------------------------
        # Priority 3 : Exploration
        # ---------------------------------------------

        if self.explorer.level >= 3:

            goal = Goal(
                goal_id="EXPLORE_" + str(len(state.completed_goals) + 1),
                title="Explore Unknown Region",
                description="Expand exploration boundary."
            )

            goal.add_target(
                "exploration",
                True
            )

            return goal

        # ---------------------------------------------
        # Default Goal
        # ---------------------------------------------

        goal = Goal(
            goal_id="GENERAL_" + str(len(state.completed_goals) + 1),
            title="Continuous Improvement",
            description="Reduce remaining structural tension."
        )

        goal.add_target(
            "improvement",
            True
        )

        return goal

    # -------------------------------------------------

    def summary(self):

        return {

            "memory_records": len(self.memory),

            "exploration_level": self.explorer.level,

            "environment_difficulty": self.environment.difficulty

        }