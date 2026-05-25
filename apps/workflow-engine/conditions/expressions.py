"""
=========================================================
Workflow Expression Engine
=========================================================
"""

from __future__ import annotations

import ast
import logging
import operator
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
Expression Status
=========================================================
"""


class ExpressionStatus(
    str,
    Enum,
):
    """
    Expression evaluation status.
    """

    SUCCESS = "SUCCESS"

    FAILED = "FAILED"

    INVALID = "INVALID"


"""
=========================================================
Expression Result
=========================================================
"""


@dataclass(slots=True)
class ExpressionResult:
    """
    Workflow expression result.
    """

    expression: str

    status: ExpressionStatus

    value: Any

    evaluated_at: datetime

    error: (
        str | None
    ) = None


"""
=========================================================
Expression Engine
=========================================================
"""


class ExpressionEngine:
    """
    Safe workflow expression evaluator.
    """

    def __init__(
        self,
    ) -> None:
        self._binary_operators = {
            ast.Add: (
                operator.add
            ),
            ast.Sub: (
                operator.sub
            ),
            ast.Mult: (
                operator.mul
            ),
            ast.Div: (
                operator.truediv
            ),
            ast.Mod: (
                operator.mod
            ),
            ast.Pow: (
                operator.pow
            ),
            ast.Eq: (
                operator.eq
            ),
            ast.NotEq: (
                operator.ne
            ),
            ast.Gt: (
                operator.gt
            ),
            ast.Lt: (
                operator.lt
            ),
            ast.GtE: (
                operator.ge
            ),
            ast.LtE: (
                operator.le
            ),
            ast.And: lambda a, b: (
                a and b
            ),
            ast.Or: lambda a, b: (
                a or b
            ),
        }

        self._unary_operators = {
            ast.Not: operator.not_,
            ast.USub: operator.neg,
        }

        self._functions = {
            "len": len,
            "min": min,
            "max": max,
            "sum": sum,
            "abs": abs,
            "round": round,
            "str": str,
            "int": int,
            "float": float,
            "bool": bool,
        }

    """
    =====================================================
    Evaluation
    =====================================================
    """

    def evaluate(
        self,
        expression: str,
        context: ExecutionContext,
    ) -> ExpressionResult:
        """
        Evaluate workflow expression safely.
        """

        logger.debug(
            "Evaluating workflow expression",
            extra={
                "expression": (
                    expression
                )
            },
        )

        evaluated_at = (
            datetime.now(
                UTC
            )
        )

        try:
            parsed = ast.parse(
                expression,
                mode="eval",
            )

            value = self._evaluate_node(
                parsed.body,
                context,
            )

            return (
                ExpressionResult(
                    expression=(
                        expression
                    ),
                    status=(
                        ExpressionStatus.SUCCESS
                    ),
                    value=value,
                    evaluated_at=(
                        evaluated_at
                    ),
                )
            )

        except SyntaxError as error:
            logger.exception(
                "Invalid workflow expression syntax",
                exc_info=error,
            )

            return (
                ExpressionResult(
                    expression=(
                        expression
                    ),
                    status=(
                        ExpressionStatus.INVALID
                    ),
                    value=None,
                    evaluated_at=(
                        evaluated_at
                    ),
                    error=str(
                        error
                    ),
                )
            )

        except Exception as error:
            logger.exception(
                "Workflow expression failed",
                exc_info=error,
            )

            return (
                ExpressionResult(
                    expression=(
                        expression
                    ),
                    status=(
                        ExpressionStatus.FAILED
                    ),
                    value=None,
                    evaluated_at=(
                        evaluated_at
                    ),
                    error=str(
                        error
                    ),
                )
            )

    """
    =====================================================
    AST Evaluation
    =====================================================
    """

    def _evaluate_node(
        self,
        node: ast.AST,
        context: ExecutionContext,
    ) -> Any:
        """
        Recursively evaluate AST node.
        """

        if isinstance(
            node,
            ast.Constant,
        ):
            return node.value

        if isinstance(
            node,
            ast.Name,
        ):
            return self._resolve_name(
                node.id,
                context,
            )

        if isinstance(
            node,
            ast.BinOp,
        ):
            return self._evaluate_binary(
                node,
                context,
            )

        if isinstance(
            node,
            ast.BoolOp,
        ):
            return self._evaluate_bool(
                node,
                context,
            )

        if isinstance(
            node,
            ast.Compare,
        ):
            return self._evaluate_compare(
                node,
                context,
            )

        if isinstance(
            node,
            ast.UnaryOp,
        ):
            return self._evaluate_unary(
                node,
                context,
            )

        if isinstance(
            node,
            ast.Call,
        ):
            return self._evaluate_call(
                node,
                context,
            )

        if isinstance(
            node,
            ast.Attribute,
        ):
            return self._evaluate_attribute(
                node,
                context,
            )

        if isinstance(
            node,
            ast.Subscript,
        ):
            return self._evaluate_subscript(
                node,
                context,
            )

        if isinstance(
            node,
            ast.List,
        ):
            return [
                self._evaluate_node(
                    item,
                    context,
                )
                for item in node.elts
            ]

        if isinstance(
            node,
            ast.Dict,
        ):
            return {
                self._evaluate_node(
                    key,
                    context,
                ): self._evaluate_node(
                    value,
                    context,
                )
                for (
                    key,
                    value,
                ) in zip(
                    node.keys,
                    node.values,
                    strict=False,
                )
            }

        raise ValueError(
            (
                "Unsupported expression node: "
                f"{type(node).__name__}"
            )
        )

    """
    =====================================================
    Operators
    =====================================================
    """

    def _evaluate_binary(
        self,
        node: ast.BinOp,
        context: ExecutionContext,
    ) -> Any:
        """
        Evaluate binary expression.
        """

        left = self._evaluate_node(
            node.left,
            context,
        )

        right = self._evaluate_node(
            node.right,
            context,
        )

        operation = (
            self._binary_operators.get(
                type(
                    node.op
                )
            )
        )

        if not operation:
            raise ValueError(
                "Unsupported binary operator"
            )

        return operation(
            left,
            right,
        )

    def _evaluate_bool(
        self,
        node: ast.BoolOp,
        context: ExecutionContext,
    ) -> bool:
        """
        Evaluate boolean expression.
        """

        values = [
            self._evaluate_node(
                item,
                context,
            )
            for item in (
                node.values
            )
        ]

        if isinstance(
            node.op,
            ast.And,
        ):
            return all(
                values
            )

        if isinstance(
            node.op,
            ast.Or,
        ):
            return any(
                values
            )

        raise ValueError(
            "Unsupported boolean operator"
        )

    def _evaluate_compare(
        self,
        node: ast.Compare,
        context: ExecutionContext,
    ) -> bool:
        """
        Evaluate comparison expression.
        """

        left = self._evaluate_node(
            node.left,
            context,
        )

        for (
            operator_node,
            comparator,
        ) in zip(
            node.ops,
            node.comparators,
            strict=False,
        ):
            right = (
                self._evaluate_node(
                    comparator,
                    context,
                )
            )

            operation = (
                self._binary_operators.get(
                    type(
                        operator_node
                    )
                )
            )

            if not operation:
                raise ValueError(
                    (
                        "Unsupported comparison "
                        "operator"
                    )
                )

            if not operation(
                left,
                right,
            ):
                return False

            left = right

        return True

    def _evaluate_unary(
        self,
        node: ast.UnaryOp,
        context: ExecutionContext,
    ) -> Any:
        """
        Evaluate unary expression.
        """

        operand = (
            self._evaluate_node(
                node.operand,
                context,
            )
        )

        operation = (
            self._unary_operators.get(
                type(
                    node.op
                )
            )
        )

        if not operation:
            raise ValueError(
                "Unsupported unary operator"
            )

        return operation(
            operand
        )

    """
    =====================================================
    Function Calls
    =====================================================
    """

    def _evaluate_call(
        self,
        node: ast.Call,
        context: ExecutionContext,
    ) -> Any:
        """
        Evaluate safe function call.
        """

        if not isinstance(
            node.func,
            ast.Name,
        ):
            raise ValueError(
                "Unsupported function"
            )

        function = (
            self._functions.get(
                node.func.id
            )
        )

        if not function:
            raise ValueError(
                (
                    "Function not allowed: "
                    f"{node.func.id}"
                )
            )

        arguments = [
            self._evaluate_node(
                argument,
                context,
            )
            for argument in (
                node.args
            )
        ]

        return function(
            *arguments
        )

    """
    =====================================================
    Attribute Access
    =====================================================
    """

    def _evaluate_attribute(
        self,
        node: ast.Attribute,
        context: ExecutionContext,
    ) -> Any:
        """
        Evaluate attribute access.
        """

        target = (
            self._evaluate_node(
                node.value,
                context,
            )
        )

        if isinstance(
            target,
            dict,
        ):
            return target.get(
                node.attr
            )

        return getattr(
            target,
            node.attr,
            None,
        )

    def _evaluate_subscript(
        self,
        node: ast.Subscript,
        context: ExecutionContext,
    ) -> Any:
        """
        Evaluate index access.
        """

        target = (
            self._evaluate_node(
                node.value,
                context,
            )
        )

        key = self._evaluate_node(
            node.slice,
            context,
        )

        return target[
            key
        ]

    """
    =====================================================
    Variable Resolution
    =====================================================
    """

    def _resolve_name(
        self,
        name: str,
        context: ExecutionContext,
    ) -> Any:
        """
        Resolve runtime variable.
        """

        if (
            name
            == "outputs"
        ):
            return context.outputs

        if (
            name
            == "variables"
        ):
            return context.variables

        if (
            name
            == "metadata"
        ):
            return context.metadata

        return context.get(
            name
        )

    """
    =====================================================
    Validation
    =====================================================
    """

    def validate(
        self,
        expression: str,
    ) -> bool:
        """
        Validate workflow expression.
        """

        try:
            ast.parse(
                expression,
                mode="eval",
            )

            return True

        except SyntaxError:
            return False

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_result(
        self,
        result: ExpressionResult,
    ) -> dict[str, Any]:
        """
        Serialize expression result.
        """

        return {
            "expression": (
                result.expression
            ),
            "status": (
                result.status.value
            ),
            "value": (
                result.value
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
        Build expression diagnostics.
        """

        return {
            "allowed_functions": list(
                self._functions.keys()
            ),
            "binary_operators": (
                len(
                    self._binary_operators
                )
            ),
            "unary_operators": (
                len(
                    self._unary_operators
                )
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_expression_engine(
) -> ExpressionEngine:
    """
    Build workflow expression engine.
    """

    return (
        ExpressionEngine()
    )