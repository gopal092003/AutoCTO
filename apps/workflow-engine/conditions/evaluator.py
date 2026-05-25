"""
=========================================================
Workflow Condition Evaluator
=========================================================
"""

from __future__ import annotations

import logging
import re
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
Condition Operator
=========================================================
"""


class ConditionOperator(
    str,
    Enum,
):
    """
    Workflow condition operator.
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

    NOT_CONTAINS = (
        "NOT_CONTAINS"
    )

    STARTS_WITH = (
        "STARTS_WITH"
    )

    ENDS_WITH = (
        "ENDS_WITH"
    )

    REGEX = "REGEX"

    IN = "IN"

    NOT_IN = "NOT_IN"

    IS_TRUE = "IS_TRUE"

    IS_FALSE = (
        "IS_FALSE"
    )


"""
=========================================================
Condition
=========================================================
"""


@dataclass(slots=True)
class Condition:
    """
    Workflow runtime condition.
    """

    field: str

    operator: (
        ConditionOperator
    )

    value: Any = None

    description: (
        str | None
    ) = None


"""
=========================================================
Evaluation Result
=========================================================
"""


@dataclass(slots=True)
class EvaluationResult:
    """
    Condition evaluation result.
    """

    matched: bool

    operator: str

    field: str

    current: Any

    expected: Any

    evaluated_at: datetime

    error: (
        str | None
    ) = None


"""
=========================================================
Condition Evaluator
=========================================================
"""


class ConditionEvaluator:
    """
    Runtime workflow condition evaluator.
    """

    def __init__(
        self,
    ) -> None:
        self._operators = {
            ConditionOperator.EQUALS: (
                self._equals
            ),
            ConditionOperator.NOT_EQUALS: (
                self._not_equals
            ),
            ConditionOperator.GREATER_THAN: (
                self._greater_than
            ),
            ConditionOperator.LESS_THAN: (
                self._less_than
            ),
            ConditionOperator.GREATER_OR_EQUAL: (
                self._greater_or_equal
            ),
            ConditionOperator.LESS_OR_EQUAL: (
                self._less_or_equal
            ),
            ConditionOperator.EXISTS: (
                self._exists
            ),
            ConditionOperator.NOT_EXISTS: (
                self._not_exists
            ),
            ConditionOperator.CONTAINS: (
                self._contains
            ),
            ConditionOperator.NOT_CONTAINS: (
                self._not_contains
            ),
            ConditionOperator.STARTS_WITH: (
                self._starts_with
            ),
            ConditionOperator.ENDS_WITH: (
                self._ends_with
            ),
            ConditionOperator.REGEX: (
                self._regex
            ),
            ConditionOperator.IN: (
                self._in
            ),
            ConditionOperator.NOT_IN: (
                self._not_in
            ),
            ConditionOperator.IS_TRUE: (
                self._is_true
            ),
            ConditionOperator.IS_FALSE: (
                self._is_false
            ),
        }

    """
    =====================================================
    Evaluation
    =====================================================
    """

    def evaluate(
        self,
        condition: Condition,
        context: ExecutionContext,
    ) -> EvaluationResult:
        """
        Evaluate workflow condition.
        """

        logger.debug(
            "Evaluating workflow condition",
            extra={
                "field": (
                    condition.field
                ),
                "operator": (
                    condition.operator.value
                ),
            },
        )

        evaluated_at = (
            datetime.now(
                UTC
            )
        )

        try:
            current = (
                self._resolve_value(
                    condition.field,
                    context,
                )
            )

            operator = (
                self._operators.get(
                    condition.operator
                )
            )

            if not operator:
                raise ValueError(
                    (
                        "Unsupported operator: "
                        f"{condition.operator}"
                    )
                )

            matched = operator(
                current,
                condition.value,
            )

            return (
                EvaluationResult(
                    matched=matched,
                    operator=(
                        condition.operator.value
                    ),
                    field=(
                        condition.field
                    ),
                    current=current,
                    expected=(
                        condition.value
                    ),
                    evaluated_at=(
                        evaluated_at
                    ),
                )
            )

        except Exception as error:
            logger.exception(
                "Condition evaluation failed",
                exc_info=error,
                extra={
                    "field": (
                        condition.field
                    )
                },
            )

            return (
                EvaluationResult(
                    matched=False,
                    operator=(
                        condition.operator.value
                    ),
                    field=(
                        condition.field
                    ),
                    current=None,
                    expected=(
                        condition.value
                    ),
                    evaluated_at=(
                        evaluated_at
                    ),
                    error=str(
                        error
                    ),
                )
            )

    def evaluate_all(
        self,
        conditions: list[
            Condition
        ],
        context: ExecutionContext,
    ) -> bool:
        """
        Evaluate all conditions.
        """

        return all(
            self.evaluate(
                condition,
                context,
            ).matched
            for condition in conditions
        )

    def evaluate_any(
        self,
        conditions: list[
            Condition
        ],
        context: ExecutionContext,
    ) -> bool:
        """
        Evaluate any condition.
        """

        return any(
            self.evaluate(
                condition,
                context,
            ).matched
            for condition in conditions
        )

    """
    =====================================================
    Value Resolution
    =====================================================
    """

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
            key = field.replace(
                "output:",
                "",
                1,
            )

            return context.output(
                key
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

        if field.startswith(
            "variable:"
        ):
            key = field.replace(
                "variable:",
                "",
                1,
            )

            return context.get(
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

    def _not_contains(
        self,
        current: Any,
        expected: Any,
    ) -> bool:
        if current is None:
            return True

        return (
            expected
            not in current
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

    def _regex(
        self,
        current: Any,
        expected: Any,
    ) -> bool:
        if not isinstance(
            current,
            str,
        ):
            return False

        return (
            re.search(
                str(expected),
                current,
            )
            is not None
        )

    def _in(
        self,
        current: Any,
        expected: Any,
    ) -> bool:
        if expected is None:
            return False

        return (
            current in expected
        )

    def _not_in(
        self,
        current: Any,
        expected: Any,
    ) -> bool:
        if expected is None:
            return True

        return (
            current
            not in expected
        )

    def _is_true(
        self,
        current: Any,
        _: Any,
    ) -> bool:
        return bool(
            current
        ) is True

    def _is_false(
        self,
        current: Any,
        _: Any,
    ) -> bool:
        return bool(
            current
        ) is False

    """
    =====================================================
    Validation
    =====================================================
    """

    def validate(
        self,
        condition: Condition,
    ) -> bool:
        """
        Validate workflow condition.
        """

        if not (
            condition.field
        ):
            logger.error(
                "Condition field missing"
            )

            return False

        if (
            condition.operator
            not in self._operators
        ):
            logger.error(
                "Unsupported condition operator"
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
        result: EvaluationResult,
    ) -> dict[str, Any]:
        """
        Serialize evaluation result.
        """

        return {
            "matched": (
                result.matched
            ),
            "operator": (
                result.operator
            ),
            "field": (
                result.field
            ),
            "current": (
                result.current
            ),
            "expected": (
                result.expected
            ),
            "evaluated_at": (
                result.evaluated_at.isoformat()
            ),
            "error": (
                result.error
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
        Build evaluator diagnostics.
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


def create_condition_evaluator(
) -> ConditionEvaluator:
    """
    Build condition evaluator.
    """

    return (
        ConditionEvaluator()
    )