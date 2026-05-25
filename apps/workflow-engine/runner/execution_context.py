"""
=========================================================
Workflow Execution Context
=========================================================
"""

from __future__ import annotations

import copy
import logging
from dataclasses import dataclass
from dataclasses import field
from datetime import UTC
from datetime import datetime
from typing import Any


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Context Mutation
=========================================================
"""


@dataclass(slots=True)
class ContextMutation:
    """
    Execution context mutation record.
    """

    key: str

    previous: Any

    current: Any

    mutated_at: datetime

    source: (
        str | None
    ) = None


"""
=========================================================
Execution Context
=========================================================
"""


@dataclass(slots=True)
class ExecutionContext:
    """
    Workflow runtime execution context.
    """

    execution_id: str

    workflow_id: str

    correlation_id: (
        str | None
    ) = None

    variables: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )

    outputs: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )

    metadata: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )

    created_at: datetime = field(
        default_factory=lambda: (
            datetime.now(
                UTC
            )
        )
    )

    updated_at: datetime = field(
        default_factory=lambda: (
            datetime.now(
                UTC
            )
        )
    )

    mutations: list[
        ContextMutation
    ] = field(
        default_factory=list
    )

    """
    =====================================================
    Variable Management
    =====================================================
    """

    def get(
        self,
        key: str,
        default: Any = None,
    ) -> Any:
        """
        Retrieve context variable.
        """

        return self.variables.get(
            key,
            default,
        )

    def set(
        self,
        key: str,
        value: Any,
        *,
        source: (
            str | None
        ) = None,
    ) -> None:
        """
        Set context variable.
        """

        previous = (
            self.variables.get(
                key
            )
        )

        self.variables[
            key
        ] = value

        self.updated_at = (
            datetime.now(
                UTC
            )
        )

        mutation = (
            ContextMutation(
                key=key,
                previous=previous,
                current=value,
                mutated_at=(
                    self.updated_at
                ),
                source=source,
            )
        )

        self.mutations.append(
            mutation
        )

        logger.debug(
            "Execution variable updated",
            extra={
                "execution_id": (
                    self.execution_id
                ),
                "key": key,
            },
        )

    def update(
        self,
        values: dict[
            str,
            Any,
        ],
        *,
        source: (
            str | None
        ) = None,
    ) -> None:
        """
        Bulk update variables.
        """

        for (
            key,
            value,
        ) in values.items():
            self.set(
                key,
                value,
                source=source,
            )

    def remove(
        self,
        key: str,
    ) -> bool:
        """
        Remove context variable.
        """

        if (
            key
            not in self.variables
        ):
            return False

        previous = (
            self.variables.pop(
                key
            )
        )

        self.updated_at = (
            datetime.now(
                UTC
            )
        )

        self.mutations.append(
            ContextMutation(
                key=key,
                previous=previous,
                current=None,
                mutated_at=(
                    self.updated_at
                ),
                source="remove",
            )
        )

        return True

    """
    =====================================================
    Output Management
    =====================================================
    """

    def set_output(
        self,
        step_id: str,
        output: Any,
    ) -> None:
        """
        Store workflow step output.
        """

        self.outputs[
            step_id
        ] = output

        self.updated_at = (
            datetime.now(
                UTC
            )
        )

        logger.debug(
            "Workflow output updated",
            extra={
                "execution_id": (
                    self.execution_id
                ),
                "step_id": (
                    step_id
                ),
            },
        )

    def output(
        self,
        step_id: str,
        default: Any = None,
    ) -> Any:
        """
        Retrieve workflow output.
        """

        return self.outputs.get(
            step_id,
            default,
        )

    """
    =====================================================
    Metadata
    =====================================================
    """

    def set_metadata(
        self,
        key: str,
        value: Any,
    ) -> None:
        """
        Store metadata value.
        """

        self.metadata[
            key
        ] = value

        self.updated_at = (
            datetime.now(
                UTC
            )
        )

    def metadata_value(
        self,
        key: str,
        default: Any = None,
    ) -> Any:
        """
        Retrieve metadata value.
        """

        return self.metadata.get(
            key,
            default,
        )

    """
    =====================================================
    Snapshotting
    =====================================================
    """

    def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build immutable context snapshot.
        """

        return {
            "execution_id": (
                self.execution_id
            ),
            "workflow_id": (
                self.workflow_id
            ),
            "correlation_id": (
                self.correlation_id
            ),
            "variables": copy.deepcopy(
                self.variables
            ),
            "outputs": copy.deepcopy(
                self.outputs
            ),
            "metadata": copy.deepcopy(
                self.metadata
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "updated_at": (
                self.updated_at.isoformat()
            ),
            "mutations": [
                {
                    "key": (
                        mutation.key
                    ),
                    "previous": (
                        mutation.previous
                    ),
                    "current": (
                        mutation.current
                    ),
                    "mutated_at": (
                        mutation.mutated_at.isoformat()
                    ),
                    "source": (
                        mutation.source
                    ),
                }
                for mutation in (
                    self.mutations
                )
            ],
        }

    @classmethod
    def restore(
        cls,
        snapshot: dict[
            str,
            Any,
        ],
    ) -> (
        ExecutionContext
    ):
        """
        Restore context snapshot.
        """

        context = cls(
            execution_id=(
                snapshot[
                    "execution_id"
                ]
            ),
            workflow_id=(
                snapshot[
                    "workflow_id"
                ]
            ),
            correlation_id=(
                snapshot.get(
                    "correlation_id"
                )
            ),
            variables=copy.deepcopy(
                snapshot.get(
                    "variables",
                    {},
                )
            ),
            outputs=copy.deepcopy(
                snapshot.get(
                    "outputs",
                    {},
                )
            ),
            metadata=copy.deepcopy(
                snapshot.get(
                    "metadata",
                    {},
                )
            ),
        )

        context.created_at = (
            datetime.fromisoformat(
                snapshot[
                    "created_at"
                ]
            )
        )

        context.updated_at = (
            datetime.fromisoformat(
                snapshot[
                    "updated_at"
                ]
            )
        )

        context.mutations = [
            ContextMutation(
                key=item["key"],
                previous=item[
                    "previous"
                ],
                current=item[
                    "current"
                ],
                mutated_at=(
                    datetime.fromisoformat(
                        item[
                            "mutated_at"
                        ]
                    )
                ),
                source=item.get(
                    "source"
                ),
            )
            for item in (
                snapshot.get(
                    "mutations",
                    [],
                )
            )
        ]

        return context

    """
    =====================================================
    Merge
    =====================================================
    """

    def merge(
        self,
        other: (
            ExecutionContext
        ),
    ) -> None:
        """
        Merge external execution context.
        """

        self.variables.update(
            other.variables
        )

        self.outputs.update(
            other.outputs
        )

        self.metadata.update(
            other.metadata
        )

        self.mutations.extend(
            other.mutations
        )

        self.updated_at = (
            datetime.now(
                UTC
            )
        )

        logger.info(
            "Execution contexts merged",
            extra={
                "execution_id": (
                    self.execution_id
                )
            },
        )

    """
    =====================================================
    Introspection
    =====================================================
    """

    @property
    def variable_count(
        self,
    ) -> int:
        """
        Retrieve variable count.
        """

        return len(
            self.variables
        )

    @property
    def output_count(
        self,
    ) -> int:
        """
        Retrieve output count.
        """

        return len(
            self.outputs
        )

    @property
    def mutation_count(
        self,
    ) -> int:
        """
        Retrieve mutation count.
        """

        return len(
            self.mutations
        )

    def mutation_history(
        self,
        key: str,
    ) -> list[
        ContextMutation
    ]:
        """
        Retrieve mutation history.
        """

        return [
            mutation
            for mutation in (
                self.mutations
            )
            if (
                mutation.key
                == key
            )
        ]

    """
    =====================================================
    Cleanup
    =====================================================
    """

    def clear(
        self,
    ) -> None:
        """
        Clear runtime state.
        """

        self.variables.clear()

        self.outputs.clear()

        self.metadata.clear()

        self.mutations.clear()

        self.updated_at = (
            datetime.now(
                UTC
            )
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize(
        self,
    ) -> dict[str, Any]:
        """
        Serialize execution context.
        """

        return self.snapshot()


"""
=========================================================
Factory
=========================================================
"""


def create_execution_context(
    execution_id: str,
    workflow_id: str,
    *,
    correlation_id: (
        str | None
    ) = None,
) -> ExecutionContext:
    """
    Build execution context.
    """

    return ExecutionContext(
        execution_id=execution_id,
        workflow_id=workflow_id,
        correlation_id=(
            correlation_id
        ),
    )