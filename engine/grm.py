"""

GZ-Core Research Architecture

Gap Resolution Memory (GRM)

Γ = {Δ, Π, O, C}

Author: Vipul Research Labs
"""

from __future__ import annotations

"""
============================================================

GZ-Core Cognitive Architecture

Gap Resolution Memory (GRM)

The GRM stores reusable structural
transformations observed during cognition.

Each memory stores

    Gap Signature
    Transformation
    Prediction
    Observation
    Confidence (ρ)

No Reinforcement Learning

No Reward

No Bellman Equation

Only structural experience.

============================================================
"""

import json

from copy import deepcopy

from dataclasses import dataclass, field, asdict

from datetime import datetime

from pathlib import Path

from typing import Any, Dict, List, Optional

from uuid import uuid4


# ============================================================
# Gap Signature
# ============================================================


@dataclass
class GapSignature:
    """
    Structural Gap Signature

        δ =
        (
            δK,
            δR,
            δC,
            δM,
            δE
        )
    """

    knowledge: float = 0.0

    resources: float = 0.0

    constraints: float = 0.0

    memory: float = 0.0

    environment: float = 0.0

    # --------------------------------------------------------

    def vector(self) -> List[float]:

        return [

            self.knowledge,

            self.resources,

            self.constraints,

            self.memory,

            self.environment,

        ]

    # --------------------------------------------------------

    def magnitude(self) -> float:

        return sum(self.vector())

    # --------------------------------------------------------

    def normalized(self) -> float:

        return self.magnitude() / 5.0

    # --------------------------------------------------------

    def distance(

        self,

        other: "GapSignature",

    ) -> float:

        a = self.vector()

        b = other.vector()

        return sum(

            abs(x - y)

            for x, y in zip(a, b)

        )

    # --------------------------------------------------------

    def similarity(

        self,

        other: "GapSignature",

    ) -> float:

        d = self.distance(other)

        return max(

            0.0,

            1.0 - d / 5.0,

        )

    # --------------------------------------------------------

    def to_dict(self):

        return {

            "knowledge": self.knowledge,

            "resources": self.resources,

            "constraints": self.constraints,

            "memory": self.memory,

            "environment": self.environment,

        }


# ============================================================
# GRM Record
# ============================================================


@dataclass
class GRMRecord:
    """
    One reusable structural
    transformation.

    A GRM record represents

        Gap

            →

        Transformation

            →

        Observed Result

            →

        Confidence ρ
    """

    memory_id: str = field(

        default_factory=lambda: str(uuid4())

    )

    gap: GapSignature = field(

        default_factory=GapSignature

    )

    transformation: str = ""

    current_state: str = ""

    future_state: str = ""

    predicted_tension: float = 0.0

    observed_tension: float = 0.0

    prediction_error: float = 0.0

    execution_cost: float = 0.0

    reliability: float = 0.50

    confidence: float = 0.50

    success: bool = False

    reuse_count: int = 0

    created_at: str = field(

        default_factory=lambda:
        datetime.utcnow().isoformat()

    )

    last_used: str = field(

        default_factory=lambda:
        datetime.utcnow().isoformat()

    )

    metadata: Dict[str, Any] = field(

        default_factory=dict

    )

    # --------------------------------------------------------

    def touch(self):

        self.reuse_count += 1

        self.last_used = datetime.utcnow().isoformat()

    # --------------------------------------------------------

    def update_prediction(

        self,

        observed_tension: float,

    ):

        self.observed_tension = observed_tension

        self.prediction_error = abs(

            self.predicted_tension

            -

            observed_tension

        )

    # --------------------------------------------------------

    def structural_similarity(self) -> float:

        return max(

            0.0,

            1.0 -

            self.prediction_error,

        )

    # --------------------------------------------------------

    def update_confidence(

        self,

        alpha: float = 0.20,

    ):

        similarity = self.structural_similarity()

        self.confidence = (

            (1.0 - alpha)

            *

            self.confidence

            +

            alpha

            *

            similarity

        )

        self.confidence = max(

            0.0,

            min(

                self.confidence,

                1.0,

            ),

        )

    # --------------------------------------------------------

    def mark_success(

        self,

        value: bool = True,

    ):

        self.success = value


# ============================================================
# Gap Resolution Memory
# ============================================================


class GapResolutionMemory:
    """
    ============================================================

    Gap Resolution Memory (GRM)

    Stores reusable structural
    transformations.

    Memory is indexed by

        Structural Gap Signature

    rather than reward.

    ============================================================
    """

    def __init__(

        self,

        storage: str = "storage/grm.json",

    ):

        self.storage = Path(storage)

        self.records: List[GRMRecord] = []

        self.load()

    # =========================================================
    # Storage
    # =========================================================

    def load(self):

        if not self.storage.exists():

            self.save()

            return

        try:

            with open(

                self.storage,

                "r",

                encoding="utf8",

            ) as f:

                data = json.load(f)

        except Exception:

            data = []

        self.records = []

        for item in data:

            gap = GapSignature(

                **item["gap"]

            )

            item["gap"] = gap

            self.records.append(

                GRMRecord(

                    **item

                )

            )

    # ---------------------------------------------------------

    def save(self):

        self.storage.parent.mkdir(

            parents=True,

            exist_ok=True,

        )

        output = []

        for record in self.records:

            output.append(

                asdict(record)

            )

        with open(

            self.storage,

            "w",

            encoding="utf8",

        ) as f:

            json.dump(

                output,

                f,

                indent=4,

            )

    # =========================================================
    # Store
    # =========================================================

    def store(

        self,

        record: GRMRecord,

    ):

        self.records.append(

            deepcopy(record)

        )

        self.save()

    # =========================================================
    # Search
    # =========================================================

    def retrieve(

        self,

        gap: GapSignature,

        similarity_threshold: float = 0.60,

    ) -> List[GRMRecord]:

        matches = []

        for record in self.records:

            similarity = record.gap.similarity(

                gap

            )

            if similarity < similarity_threshold:

                continue

            copy = deepcopy(record)

            copy.metadata["similarity"] = similarity

            matches.append(copy)

        matches.sort(

            key=lambda r: (

                r.metadata["similarity"],

                r.confidence,

                r.reliability,

                -r.execution_cost,

            ),

            reverse=True,

        )

        return matches

    # =========================================================
    # Best Match
    # =========================================================

    def best(

        self,

        gap: GapSignature,

        similarity_threshold: float = 0.60,

    ) -> Optional[GRMRecord]:

        matches = self.retrieve(

            gap,

            similarity_threshold,

        )

        if not matches:

            return None

        return matches[0]

    # =========================================================
    # Exists
    # =========================================================

    def contains(

        self,

        memory_id: str,

    ) -> bool:

        for record in self.records:

            if record.memory_id == memory_id:

                return True

        return False

    # =========================================================
    # Count
    # =========================================================

    def __len__(self):

        return len(

            self.records

        )

    # =========================================================
    # Iterator
    # =========================================================

    def __iter__(self):

        return iter(

            self.records

        )


    # ========================================================
    # Confidence Update
    # ========================================================

    def update_confidence(
        self,
        memory_id: str,
        observed_tension: float,
    ) -> None:

        for record in self.records:

            if record.memory_id != memory_id:
                continue

            record.observed_tension = observed_tension

            record.prediction_error = abs(
                record.predicted_tension
                - observed_tension
            )

            similarity = max(
                0.0,
                1.0 - record.prediction_error,
            )

            alpha = 0.20

            record.confidence = (
                (1.0 - alpha) * record.confidence
                + alpha * similarity
            )

            record.confidence = max(
                0.0,
                min(record.confidence, 1.0),
            )

            record.touch()

            self.save()

            return

    # ========================================================
    # Memory Removal
    # ========================================================

    def remove(
        self,
        memory_id: str,
    ) -> bool:

        before = len(self.records)

        self.records = [
            r
            for r in self.records
            if r.memory_id != memory_id
        ]

        changed = len(self.records) != before

        if changed:
            self.save()

        return changed

    # ========================================================
    # Statistics
    # ========================================================

    def statistics(self) -> Dict[str, Any]:

        if not self.records:

            return {
                "records": 0,
                "average_confidence": 0.0,
                "average_reliability": 0.0,
                "average_prediction_error": 0.0,
            }

        n = len(self.records)

        avg_confidence = (
            sum(r.confidence for r in self.records) / n
        )

        avg_reliability = (
            sum(r.reliability for r in self.records) / n
        )

        avg_error = (
            sum(r.prediction_error for r in self.records) / n
        )

        return {

            "records": n,

            "average_confidence": round(
                avg_confidence,
                4,
            ),

            "average_reliability": round(
                avg_reliability,
                4,
            ),

            "average_prediction_error": round(
                avg_error,
                4,
            ),
        }

    # ========================================================
    # Export
    # ========================================================

    def export(self) -> List[Dict[str, Any]]:

        output = []

        for record in self.records:

            output.append(asdict(record))

        return output

    # ========================================================
    # Clear
    # ========================================================

    def clear(self) -> None:

        self.records.clear()

        self.save()

