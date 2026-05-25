"""
=========================================================
Workflow Branch Step
=========================================================
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

from autocto_workflow_engine.runner.execution_context import (
    ExecutionContext,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Branch Status
=========================================================
"""


class BranchStatus(
    str,
    Enum,
):
    """
    Branch evaluation state.
    """

    PENDING = "PENDING"

    EVALUATED = "EVALUATED"

    FAILED = "FAILED"

    SKIPPED = "SKIPPED"


"""
=========================================================
Branch Operator
=========================================================
"""


class BranchOperator(
    str,
    Enum,
):
    """
    Conditional branch operator.
    """

    EQUALS = "EQUALS"

    NOT_EQUALS = "NOT_EQUALS"

    GREATER_THAN = (
        "GREATER_THAN"
    )

    LESS_THAN = (
        "LESS_THAN"
    )

    GREATER_OR_EQUAL = (
        "GREATER_OR_EQUAL"
    )

    LESS_OR_EQUAL = (
        "LESS_OR_EQUAL"
    )

    EXISTS = "EXISTS"

    NOT_EXISTS = (
        "NOT_EXISTS"
    )

    CONTAINS = "CONTAINS"

    STARTS_WITH = (
        "STARTS_WITH"
    )

    ENDS_WITH = (
        "ENDS_WITH"
    )


"""
=========================================================
Branch Condition
=========================================================
"""


@dataclass(slots=True)
class BranchCondition:
    """
    Workflow branch condition.
    """

    field: str

    operator: (
        BranchOperator
    )

    value: Any = None


"""
=========================================================
Branch Request
=========================================================
"""


@dataclass(slots=True)
class BranchRequest:
    """
    Workflow branch evaluation request.
    """

    step_id: str

    execution_id: str

    workflow_id: str

    conditions: list[
        BranchCondition
    ]

    success_branch: str

    failure_branch: str

    match_all: bool = True

    metadata: dict[
        str,
        Any,
    ] | None = None

    def __post_init__(
        self,
    ) -> None:
        """
        Normalize metadata.
        """

        if self.metadata is None:
            self.metadata = {}


"""
=========================================================
Branch Result
=========================================================
"""


@dataclass(slots=True)
class BranchResult:
    """
    Branch evaluation result.
    """

    step_id: str

    status: BranchStatus

    selected_branch: str

    matched: bool

    evaluated_conditions: int

    started_at: datetime

    completed_at: datetime

    error: (
        str | None
    ) = None

    details: dict[
        str,
        Any,
    ] | None = None

    def __post_init__(
        self,
    ) -> None:
        """
        Normalize details.
        """

        if self.details is None:
            self.details = {}


"""
=========================================================
Workflow Branch Step
=========================================================
"""


class BranchStep:
    """
    Conditional workflow branching step.
    """

    def __init__(
        self,
    ) -> None:
        self._operators = {
            BranchOperator.EQUALS: (
                self._equals
            ),
            BranchOperator.NOT_EQUALS: (
                self._not_equals
            ),
            BranchOperator.GREATER_THAN: (
                self._greater_than
            ),
            BranchOperator.LESS_THAN: (
                self._less_than
            ),
            BranchOperator.GREATER_OR_EQUAL: (
                self._greater_or_equal
            ),
            BranchOperator.LESS_OR_EQUAL: (
                self._less_or_equal
            ),
            BranchOperator.EXISTS: (
                self._exists
            ),
            BranchOperator.NOT_EXISTS: (
                self._not_exists
            ),
            BranchOperator.CONTAINS: (
                self._contains
            ),
            BranchOperator.STARTS_WITH: (
                self._starts_with
            ),
            BranchOperator.ENDS_WITH: (
                self._ends_with
            ),
        }

    """
    =====================================================
    Branch Execution
    =====================================================
    """

    async def execute(
        self,
        request: BranchRequest,
        context: ExecutionContext,
    ) -> BranchResult:
        """
        Execute branch evaluation.
        """

        logger.info(
            "Executing workflow branch step",
            extra={
                "step_id": (
                    request.step_id
                ),
                "conditions": (
                    len(
                        request.conditions
                    )
                ),
            },
        )

        started_at = (
            datetime.now(UTC)
        )

        try:
            evaluations: list[
                bool
            ] = []

            details: dict[
                str,
                Any,
            ] = {}

            for index, condition in enumerate(
                request.conditions
            ):
                matched = (
                    self._evaluate(
                        condition,
                        context,
                    )
                )

                evaluations.append(
                    matched
                )

                details[
                    f"condition_{index}"
                ] = {
                    "field": (
                        condition.field
                    ),
                    "operator": (
                        condition.operator.value
                    ),
                    "matched": (
                        matched
                    ),
                }

            overall = (
                all(
                    evaluations
                )
                if request.match_all
                else any(
                    evaluations
                )
            )

            selected = (
                request.success_branch
                if overall
                else request.failure_branch
            )

            completed_at = (
                datetime.now(UTC)
            )

            result = BranchResult(
                step_id=(
                    request.step_id
                ),
                status=(
                    BranchStatus.EVALUATED
                ),
                selected_branch=(
                    selected
                ),
                matched=overall,
                evaluated_conditions=(
                    len(
                        evaluations
                    )
                ),
                started_at=(
                    started_at
                ),
                completed_at=(
                    completed_at
                ),
                details=details,
            )

            context.set_output(
                request.step_id,
                self.serialize_result(
                    result
                ),
            )

            context.set(
                (
                    f"branch:"
                    f"{request.step_id}"
                ),
                {
                    "selected_branch": (
                        selected
                    ),
                    "matched": (
                        overall
                    ),
                },
                source="branch-step",
            )

            logger.info(
                "Workflow branch evaluated",
                extra={
                    "step_id": (
                        request.step_id
                    ),
                    "selected_branch": (
                        selected
                    ),
                },
            )

            return result

        except Exception as error:
            logger.exception(
                "Workflow branch failed",
                exc_info=error,
                extra={
                    "step_id": (
                        request.step_id
                    )
                },
            )

            return BranchResult(
                step_id=(
                    request.step_id
                ),
                status=(
                    BranchStatus.FAILED
                ),
                selected_branch=(
                    request.failure_branch
                ),
                matched=False,
                evaluated_conditions=0,
                started_at=(
                    started_at
                ),
                completed_at=(
                    datetime.now(
                        UTC
                    )
                ),
                error=str(
                    error
                ),
            )

    """
    =====================================================
    Evaluation
    =====================================================
    """

    def _evaluate(
        self,
        condition: (
            BranchCondition
        ),
        context: ExecutionContext,
    ) -> bool:
        """
        Evaluate branch condition.
        """

        operator = (
            self._operators.get(
                condition.operator
            )
        )

        if not operator:
            raise ValueError(
                (
                    "Unsupported branch "
                    f"operator: "
                    f"{condition.operator}"
                )
            )

        current = (
            self._resolve_value(
                condition.field,
                context,
            )
        )

        return operator(
            current,
            condition.value,
        )

    def _resolve_value(
        self,
        field: str,
        context: ExecutionContext,
    ) -> Any:
        """
        Resolve contextual value.
        """

        if field.startswith(
            "output:"
        ):
            step_id = field.replace(
                "output:",
                "",
                1,
            )

            return context.output(
                step_id
            )

        if field.startswith(
            "metadata:"
        ):
            key = field.replace(
                "metadata:",
                "",
                1,
            )

            return context.metadata_value(
                key
            )

        return context.get(
            field
        )

    """
    =====================================================
    Operators
    =====================================================
    """

    def _equals(
        self,
        current: Any,
        expected: Any,
    ) -> bool:
        return (
            current == expected
        )

    def _not_equals(
        self,
        current: Any,
        expected: Any,
    ) -> bool:
        return (
            current != expected
        )

    def _greater_than(
        self,
        current: Any,
        expected: Any,
    ) -> bool:
        return (
            current > expected
        )

    def _less_than(
        self,
        current: Any,
        expected: Any,
    ) -> bool:
        return (
            current < expected
        )

    def _greater_or_equal(
        self,
        current: Any,
        expected: Any,
    ) -> bool:
        return (
            current >= expected
        )

    def _less_or_equal(
        self,
        current: Any,
        expected: Any,
    ) -> bool:
        return (
            current <= expected
        )

    def _exists(
        self,
        current: Any,
        _: Any,
    ) -> bool:
        return (
            current is not None
        )

    def _not_exists(
        self,
        current: Any,
        _: Any,
    ) -> bool:
        return (
            current is None
        )

    def _contains(
        self,
        current: Any,
        expected: Any,
    ) -> bool:
        if current is None:
            return False

        return (
            expected in current
        )

    def _starts_with(
        self,
        current: Any,
        expected: Any,
    ) -> bool:
        if not isinstance(
            current,
            str,
        ):
            return False

        return current.startswith(
            str(expected)
        )

    def _ends_with(
        self,
        current: Any,
        expected: Any,
    ) -> bool:
        if not isinstance(
            current,
            str,
        ):
            return False

        return current.endswith(
            str(expected)
        )

    """
    =====================================================
    Validation
    =====================================================
    """

    def validate(
        self,
        request: BranchRequest,
    ) -> bool:
        """
        Validate branch request.
        """

        if not (
            request.step_id
        ):
            logger.error(
                "Missing branch step_id"
            )

            return False

        if not (
            request.conditions
        ):
            logger.error(
                "Missing branch conditions"
            )

            return False

        if not (
            request.success_branch
        ):
            logger.error(
                "Missing success branch"
            )

            return False

        if not (
            request.failure_branch
        ):
            logger.error(
                "Missing failure branch"
            )

            return False

        return True

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_result(
        self,
        result: BranchResult,
    ) -> dict[str, Any]:
        """
        Serialize branch result.
        """

        return {
            "step_id": (
                result.step_id
            ),
            "status": (
                result.status.value
            ),
            "selected_branch": (
                result.selected_branch
            ),
            "matched": (
                result.matched
            ),
            "evaluated_conditions": (
                result.evaluated_conditions
            ),
            "started_at": (
                result.started_at.isoformat()
            ),
            "completed_at": (
                result.completed_at.isoformat()
            ),
            "error": (
                result.error
            ),
            "details": (
                result.details
            ),
        }

    """
    =====================================================
    Diagnostics
    =====================================================
    """

    def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build runtime diagnostics.
        """

        return {
            "operators": [
                operator.value
                for operator in (
                    self._operators.keys()
                )
            ],
            "operator_count": (
                len(
                    self._operators
                )
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_branch_step(
) -> BranchStep:
    """
    Build workflow branch step.
    """

    return BranchStep()