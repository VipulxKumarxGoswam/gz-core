from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Tuple

from engine.state import State
from engine.future_state import FutureState


# ============================================================
# Encoded Cognitive State
# ============================================================

@dataclass(frozen=True)
class EncodedState:
    """
    ============================================================

    Encoded representation of

        x(t)  -> Current State

        H(t)  -> Desired Future State

    used by the Structural Tension Operator.

    The encoder never changes cognition.
    It only prepares a mathematically consistent representation.

    ============================================================
    """

    current: State

    future: FutureState

    current_components: Dict[str, Dict[str, Any]]

    future_components: Dict[str, Dict[str, Any]]

    component_count: int


# ============================================================
# State Encoder
# ============================================================

class StateEncoder:
    """
    ============================================================

    State Encoder

    Converts

        x(t)

    and

        H(t)

    into a unified structural representation.

    This module performs

    • validation

    • normalization

    • extraction

    It performs

    NO learning

    NO planning

    NO prediction

    ============================================================
    """

    COMPONENTS: Tuple[str, ...] = (

        "knowledge",

        "resources",

        "constraints",

        "memory",

        "environment",

    )

    # ========================================================

    def encode(

        self,

        current: State,

        future: FutureState,

    ) -> EncodedState:

        self._normalize(current)

        self._normalize(future)

        current_components = self._extract(current)

        future_components = self._extract(future)

        return EncodedState(

            current=current,

            future=future,

            current_components=current_components,

            future_components=future_components,

            component_count=len(self.COMPONENTS),

        )

    # ========================================================

    def _normalize(self, obj) -> None:
        """
        Ensure every structural component exists.

        Missing values become empty dictionaries.
        """

        for component in self.COMPONENTS:

            if not hasattr(obj, component):

                setattr(obj, component, {})

                continue

            value = getattr(obj, component)

            if value is None:

                setattr(obj, component, {})

    # ========================================================

    def _extract(

        self,

        obj,

    ) -> Dict[str, Dict[str, Any]]:

        return {

            component: getattr(obj, component)

            for component in self.COMPONENTS

        }

    # ========================================================

    def component_names(self):

        return list(self.COMPONENTS)

    # ========================================================

    def component_count(self):

        return len(self.COMPONENTS)

    # ========================================================

    def has_same_structure(

        self,

        encoded: EncodedState,

    ) -> bool:

        return (

            set(encoded.current_components.keys())

            ==

            set(encoded.future_components.keys())

        )

    # ========================================================

    def is_valid(

        self,

        encoded: EncodedState,

    ) -> bool:

        if not self.has_same_structure(encoded):

            return False

        for component in self.COMPONENTS:

            if not isinstance(

                encoded.current_components[component],

                dict,

            ):

                return False

            if not isinstance(

                encoded.future_components[component],

                dict,

            ):

                return False

        return True

    # ========================================================

    def summary(

        self,

        encoded: EncodedState,

    ) -> Dict[str, Any]:

        return {

            "current_state": encoded.current.state_id,

            "future_state": encoded.future.future_state_id,

            "current_goal": encoded.current.current_goal,

            "future_goal": encoded.future.goal_name,

            "components": self.component_names(),

            "component_count": encoded.component_count,

            "valid": self.is_valid(encoded),

        }