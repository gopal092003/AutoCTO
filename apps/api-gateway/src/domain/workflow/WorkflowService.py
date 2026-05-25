"""
=========================================================
AutoCTO Workflow Repository
=========================================================
"""

from __future__ import annotations

from abc import ABC
from abc import abstractmethod
from collections.abc import Sequence
from typing import Any

from sqlalchemy import delete
from sqlalchemy import func
from sqlalchemy import select
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from autocto_api_gateway.src.domain.workflow.Workflow import (
    Workflow,
)
from autocto_api_gateway.src.domain.workflow.Workflow import (
    WorkflowCondition,
)
from autocto_api_gateway.src.domain.workflow.Workflow import (
    WorkflowStatus,
)
from autocto_api_gateway.src.domain.workflow.Workflow import (
    WorkflowStep,
)
from autocto_api_gateway.src.domain.workflow.Workflow import (
    WorkflowStepType,
)
from autocto_api_gateway.src.domain.workflow.Workflow import (
    WorkflowTrigger,
)
from autocto_api_gateway.src.domain.workflow.Workflow import (
    WorkflowTriggerType,
)
from autocto_api_gateway.src.domain.workflow.Workflow import (
    WorkflowVariable,
)


class WorkflowRepository(ABC):
    """
    =====================================================
    Workflow Repository Contract
    =====================================================
    """

    @abstractmethod
    async def create(
        self,
        workflow: Workflow,
    ) -> Workflow:
        """
        Persist workflow.
        """

    @abstractmethod
    async def update(
        self,
        workflow: Workflow,
    ) -> Workflow:
        """
        Update existing workflow.
        """

    @abstractmethod
    async def delete(
        self,
        workflow_id: str,
    ) -> bool:
        """
        Delete workflow.
        """

    @abstractmethod
    async def find_by_id(
        self,
        workflow_id: str,
    ) -> Workflow | None:
        """
        Find workflow by ID.
        """

    @abstractmethod
    async def list_by_project(
        self,
        project_id: str,
    ) -> Sequence[Workflow]:
        """
        List project workflows.
        """

    @abstractmethod
    async def list_by_creator(
        self,
        created_by_id: str,
    ) -> Sequence[Workflow]:
        """
        List creator workflows.
        """

    @abstractmethod
    async def list_by_status(
        self,
        status: WorkflowStatus,
    ) -> Sequence[Workflow]:
        """
        List workflows by status.
        """

    @abstractmethod
    async def count_by_project(
        self,
        project_id: str,
    ) -> int:
        """
        Count project workflows.
        """

    @abstractmethod
    async def exists_by_name(
        self,
        project_id: str,
        name: str,
    ) -> bool:
        """
        Check duplicate workflow name.
        """


class SqlAlchemyWorkflowRepository(
    WorkflowRepository
):
    """
    =====================================================
    SQLAlchemy Workflow Repository
    =====================================================
    """

    def __init__(
        self,
        session: AsyncSession,
        workflows_table: Any,
    ) -> None:
        self._session = session

        self._workflows = workflows_table

    """
    =====================================================
    Create
    =====================================================
    """

    async def create(
        self,
        workflow: Workflow,
    ) -> Workflow:
        await self._session.execute(
            self._workflows.insert().values(
                self._serialize(
                    workflow
                )
            )
        )

        await self._session.commit()

        return workflow

    """
    =====================================================
    Update
    =====================================================
    """

    async def update(
        self,
        workflow: Workflow,
    ) -> Workflow:
        query = (
            update(self._workflows)
            .where(
                self._workflows.c.id
                == workflow.id
            )
            .values(
                self._serialize(
                    workflow
                )
            )
        )

        await self._session.execute(
            query
        )

        await self._session.commit()

        return workflow

    """
    =====================================================
    Delete
    =====================================================
    """

    async def delete(
        self,
        workflow_id: str,
    ) -> bool:
        query = (
            delete(self._workflows)
            .where(
                self._workflows.c.id
                == workflow_id
            )
        )

        result = (
            await self._session.execute(
                query
            )
        )

        await self._session.commit()

        return (
            result.rowcount or 0
        ) > 0

    """
    =====================================================
    Find
    =====================================================
    """

    async def find_by_id(
        self,
        workflow_id: str,
    ) -> Workflow | None:
        query = select(
            self._workflows
        ).where(
            self._workflows.c.id
            == workflow_id
        )

        result = (
            await self._session.execute(
                query
            )
        )

        row = result.mappings().first()

        if not row:
            return None

        return self._deserialize(
            dict(row)
        )

    """
    =====================================================
    Lists
    =====================================================
    """

    async def list_by_project(
        self,
        project_id: str,
    ) -> Sequence[Workflow]:
        query = (
            select(
                self._workflows
            )
            .where(
                self._workflows.c.project_id
                == project_id
            )
            .order_by(
                self._workflows.c.created_at.desc()
            )
        )

        result = (
            await self._session.execute(
                query
            )
        )

        rows = (
            result.mappings().all()
        )

        return [
            self._deserialize(
                dict(row)
            )
            for row in rows
        ]

    async def list_by_creator(
        self,
        created_by_id: str,
    ) -> Sequence[Workflow]:
        query = (
            select(
                self._workflows
            )
            .where(
                self._workflows.c.created_by_id
                == created_by_id
            )
            .order_by(
                self._workflows.c.created_at.desc()
            )
        )

        result = (
            await self._session.execute(
                query
            )
        )

        rows = (
            result.mappings().all()
        )

        return [
            self._deserialize(
                dict(row)
            )
            for row in rows
        ]

    async def list_by_status(
        self,
        status: WorkflowStatus,
    ) -> Sequence[Workflow]:
        query = (
            select(
                self._workflows
            )
            .where(
                self._workflows.c.status
                == status.value
            )
            .order_by(
                self._workflows.c.updated_at.desc()
            )
        )

        result = (
            await self._session.execute(
                query
            )
        )

        rows = (
            result.mappings().all()
        )

        return [
            self._deserialize(
                dict(row)
            )
            for row in rows
        ]

    """
    =====================================================
    Aggregates
    =====================================================
    """

    async def count_by_project(
        self,
        project_id: str,
    ) -> int:
        query = (
            select(func.count())
            .select_from(
                self._workflows
            )
            .where(
                self._workflows.c.project_id
                == project_id
            )
        )

        result = (
            await self._session.execute(
                query
            )
        )

        return int(
            result.scalar_one()
        )

    async def exists_by_name(
        self,
        project_id: str,
        name: str,
    ) -> bool:
        query = (
            select(func.count())
            .select_from(
                self._workflows
            )
            .where(
                self._workflows.c.project_id
                == project_id,
                func.lower(
                    self._workflows.c.name
                )
                == name.strip().lower(),
            )
        )

        result = (
            await self._session.execute(
                query
            )
        )

        count = (
            result.scalar_one()
        )

        return count > 0

    """
    =====================================================
    Serialization
    =====================================================
    """

    def _serialize(
        self,
        workflow: Workflow,
    ) -> dict[str, Any]:
        return {
            "id": workflow.id,
            "project_id": (
                workflow.project_id
            ),
            "created_by_id": (
                workflow.created_by_id
            ),
            "name": workflow.name,
            "description": (
                workflow.description
            ),
            "version": (
                workflow.version
            ),
            "status": (
                workflow.status.value
            ),
            "definition": {
                "trigger": {
                    "type": (
                        workflow.trigger.type.value
                    ),
                    "enabled": (
                        workflow.trigger.enabled
                    ),
                    "timezone": (
                        workflow.trigger.timezone
                    ),
                    "cron": (
                        workflow.trigger.cron
                    ),
                    "metadata": (
                        workflow.trigger.metadata
                    ),
                },
                "variables": [
                    {
                        "key": variable.key,
                        "type": variable.type,
                        "required": (
                            variable.required
                        ),
                        "default_value": (
                            variable.default_value
                        ),
                        "secret": (
                            variable.secret
                        ),
                        "description": (
                            variable.description
                        ),
                    }
                    for variable in workflow.variables
                ],
                "steps": [
                    {
                        "id": step.id,
                        "name": step.name,
                        "type": (
                            step.type.value
                        ),
                        "enabled": (
                            step.enabled
                        ),
                        "timeout_ms": (
                            step.timeout_ms
                        ),
                        "retry_attempts": (
                            step.retry_attempts
                        ),
                        "retry_delay_ms": (
                            step.retry_delay_ms
                        ),
                        "depends_on": (
                            step.depends_on
                        ),
                        "configuration": (
                            step.configuration
                        ),
                        "conditions": [
                            {
                                "field": (
                                    condition.field
                                ),
                                "operator": (
                                    condition.operator
                                ),
                                "value": (
                                    condition.value
                                ),
                            }
                            for condition in step.conditions
                        ],
                    }
                    for step in workflow.steps
                ],
                "parallel": (
                    workflow.parallel
                ),
                "timeout_ms": (
                    workflow.timeout_ms
                ),
            },
            "metadata": (
                workflow.metadata
            ),
            "created_at": (
                workflow.created_at
            ),
            "updated_at": (
                workflow.updated_at
            ),
        }

    def _deserialize(
        self,
        row: dict[str, Any],
    ) -> Workflow:
        definition = row.get(
            "definition",
            {},
        )

        trigger = definition.get(
            "trigger",
            {},
        )

        return Workflow(
            id=row["id"],
            project_id=row[
                "project_id"
            ],
            created_by_id=row[
                "created_by_id"
            ],
            name=row["name"],
            description=row.get(
                "description"
            ),
            version=row.get(
                "version",
                "1.0.0",
            ),
            status=WorkflowStatus(
                row.get(
                    "status",
                    WorkflowStatus.DRAFT.value,
                )
            ),
            trigger=WorkflowTrigger(
                type=WorkflowTriggerType(
                    trigger.get(
                        "type",
                        WorkflowTriggerType.MANUAL.value,
                    )
                ),
                enabled=trigger.get(
                    "enabled",
                    True,
                ),
                timezone=trigger.get(
                    "timezone",
                    "UTC",
                ),
                cron=trigger.get(
                    "cron"
                ),
                metadata=dict(
                    trigger.get(
                        "metadata",
                        {},
                    )
                ),
            ),
            variables=[
                WorkflowVariable(
                    key=variable["key"],
                    type=variable["type"],
                    required=variable.get(
                        "required",
                        False,
                    ),
                    default_value=variable.get(
                        "default_value"
                    ),
                    secret=variable.get(
                        "secret",
                        False,
                    ),
                    description=variable.get(
                        "description"
                    ),
                )
                for variable in definition.get(
                    "variables",
                    [],
                )
            ],
            steps=[
                WorkflowStep(
                    id=step["id"],
                    name=step["name"],
                    type=WorkflowStepType(
                        step["type"]
                    ),
                    enabled=step.get(
                        "enabled",
                        True,
                    ),
                    timeout_ms=step.get(
                        "timeout_ms",
                        30000,
                    ),
                    retry_attempts=step.get(
                        "retry_attempts",
                        3,
                    ),
                    retry_delay_ms=step.get(
                        "retry_delay_ms",
                        1000,
                    ),
                    depends_on=list(
                        step.get(
                            "depends_on",
                            [],
                        )
                    ),
                    configuration=dict(
                        step.get(
                            "configuration",
                            {},
                        )
                    ),
                    conditions=[
                        WorkflowCondition(
                            field=condition[
                                "field"
                            ],
                            operator=condition[
                                "operator"
                            ],
                            value=condition[
                                "value"
                            ],
                        )
                        for condition in step.get(
                            "conditions",
                            [],
                        )
                    ],
                )
                for step in definition.get(
                    "steps",
                    [],
                )
            ],
            parallel=definition.get(
                "parallel",
                False,
            ),
            timeout_ms=definition.get(
                "timeout_ms",
                600000,
            ),
            metadata=dict(
                row.get(
                    "metadata",
                    {},
                )
            ),
            created_at=row[
                "created_at"
            ],
            updated_at=row[
                "updated_at"
            ],
        )