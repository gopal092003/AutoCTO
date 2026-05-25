"""
=========================================================
AutoCTO Agent Repository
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

from autocto_api_gateway.src.domain.agent.Agent import (
    Agent,
)
from autocto_api_gateway.src.domain.agent.Agent import (
    AgentConfiguration,
)
from autocto_api_gateway.src.domain.agent.Agent import (
    AgentProvider,
)
from autocto_api_gateway.src.domain.agent.Agent import (
    AgentStatus,
)
from autocto_api_gateway.src.domain.agent.Agent import (
    AgentTool,
)


class AgentRepository(ABC):
    """
    =====================================================
    Agent Repository Contract
    =====================================================
    """

    @abstractmethod
    async def create(
        self,
        agent: Agent,
    ) -> Agent:
        """
        Persist agent.
        """

    @abstractmethod
    async def update(
        self,
        agent: Agent,
    ) -> Agent:
        """
        Update existing agent.
        """

    @abstractmethod
    async def delete(
        self,
        agent_id: str,
    ) -> bool:
        """
        Delete agent.
        """

    @abstractmethod
    async def find_by_id(
        self,
        agent_id: str,
    ) -> Agent | None:
        """
        Find agent by ID.
        """

    @abstractmethod
    async def list_by_workflow(
        self,
        workflow_id: str,
    ) -> Sequence[Agent]:
        """
        List workflow agents.
        """

    @abstractmethod
    async def list_by_creator(
        self,
        created_by_id: str,
    ) -> Sequence[Agent]:
        """
        List creator agents.
        """

    @abstractmethod
    async def list_by_status(
        self,
        status: AgentStatus,
    ) -> Sequence[Agent]:
        """
        List agents by status.
        """

    @abstractmethod
    async def count_by_provider(
        self,
        provider: AgentProvider,
    ) -> int:
        """
        Count provider agents.
        """

    @abstractmethod
    async def exists_by_name(
        self,
        created_by_id: str,
        name: str,
    ) -> bool:
        """
        Check duplicate agent name.
        """


class SqlAlchemyAgentRepository(
    AgentRepository
):
    """
    =====================================================
    SQLAlchemy Agent Repository
    =====================================================
    """

    def __init__(
        self,
        session: AsyncSession,
        agents_table: Any,
    ) -> None:
        self._session = session

        self._agents = agents_table

    """
    =====================================================
    Create
    =====================================================
    """

    async def create(
        self,
        agent: Agent,
    ) -> Agent:
        await self._session.execute(
            self._agents.insert().values(
                self._serialize(
                    agent
                )
            )
        )

        await self._session.commit()

        return agent

    """
    =====================================================
    Update
    =====================================================
    """

    async def update(
        self,
        agent: Agent,
    ) -> Agent:
        query = (
            update(self._agents)
            .where(
                self._agents.c.id
                == agent.id
            )
            .values(
                self._serialize(
                    agent
                )
            )
        )

        await self._session.execute(
            query
        )

        await self._session.commit()

        return agent

    """
    =====================================================
    Delete
    =====================================================
    """

    async def delete(
        self,
        agent_id: str,
    ) -> bool:
        query = (
            delete(self._agents)
            .where(
                self._agents.c.id
                == agent_id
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
        agent_id: str,
    ) -> Agent | None:
        query = select(
            self._agents
        ).where(
            self._agents.c.id
            == agent_id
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

    async def list_by_workflow(
        self,
        workflow_id: str,
    ) -> Sequence[Agent]:
        query = (
            select(self._agents)
            .where(
                self._agents.c.workflow_id
                == workflow_id
            )
            .order_by(
                self._agents.c.created_at.desc()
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
    ) -> Sequence[Agent]:
        query = (
            select(self._agents)
            .where(
                self._agents.c.created_by_id
                == created_by_id
            )
            .order_by(
                self._agents.c.created_at.desc()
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
        status: AgentStatus,
    ) -> Sequence[Agent]:
        query = (
            select(self._agents)
            .where(
                self._agents.c.status
                == status.value
            )
            .order_by(
                self._agents.c.updated_at.desc()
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

    async def count_by_provider(
        self,
        provider: AgentProvider,
    ) -> int:
        query = (
            select(func.count())
            .select_from(
                self._agents
            )
            .where(
                self._agents.c.provider
                == provider.value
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
        created_by_id: str,
        name: str,
    ) -> bool:
        query = (
            select(func.count())
            .select_from(
                self._agents
            )
            .where(
                self._agents.c.created_by_id
                == created_by_id,
                func.lower(
                    self._agents.c.name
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
        agent: Agent,
    ) -> dict[str, Any]:
        return {
            "id": agent.id,
            "workflow_id": (
                agent.workflow_id
            ),
            "created_by_id": (
                agent.created_by_id
            ),
            "name": agent.name,
            "description": (
                agent.description
            ),
            "role": agent.role,
            "provider": (
                agent.provider.value
            ),
            "model": agent.model,
            "status": (
                agent.status.value
            ),
            "configuration": {
                "temperature": (
                    agent.configuration.temperature
                ),
                "max_tokens": (
                    agent.configuration.max_tokens
                ),
                "top_p": (
                    agent.configuration.top_p
                ),
                "streaming": (
                    agent.configuration.streaming
                ),
                "retries": (
                    agent.configuration.retries
                ),
                "timeout_ms": (
                    agent.configuration.timeout_ms
                ),
                "memory_enabled": (
                    agent.configuration.memory_enabled
                ),
                "system_prompt": (
                    agent.configuration.system_prompt
                ),
                "metadata": (
                    agent.configuration.metadata
                ),
            },
            "tools": [
                {
                    "name": tool.name,
                    "description": (
                        tool.description
                    ),
                    "enabled": (
                        tool.enabled
                    ),
                    "permissions": (
                        tool.permissions
                    ),
                    "configuration": (
                        tool.configuration
                    ),
                }
                for tool in agent.tools
            ],
            "tags": agent.tags,
            "metadata": (
                agent.metadata
            ),
            "created_at": (
                agent.created_at
            ),
            "updated_at": (
                agent.updated_at
            ),
        }

    def _deserialize(
        self,
        row: dict[str, Any],
    ) -> Agent:
        configuration = row.get(
            "configuration",
            {},
        )

        return Agent(
            id=row["id"],
            workflow_id=row.get(
                "workflow_id"
            ),
            created_by_id=row[
                "created_by_id"
            ],
            name=row["name"],
            description=row.get(
                "description"
            ),
            role=row["role"],
            provider=AgentProvider(
                row["provider"]
            ),
            model=row["model"],
            status=AgentStatus(
                row.get(
                    "status",
                    AgentStatus.IDLE.value,
                )
            ),
            configuration=AgentConfiguration(
                temperature=configuration.get(
                    "temperature",
                    0.2,
                ),
                max_tokens=configuration.get(
                    "max_tokens",
                    4096,
                ),
                top_p=configuration.get(
                    "top_p",
                    1.0,
                ),
                streaming=configuration.get(
                    "streaming",
                    True,
                ),
                retries=configuration.get(
                    "retries",
                    3,
                ),
                timeout_ms=configuration.get(
                    "timeout_ms",
                    30000,
                ),
                memory_enabled=configuration.get(
                    "memory_enabled",
                    True,
                ),
                system_prompt=configuration.get(
                    "system_prompt"
                ),
                metadata=dict(
                    configuration.get(
                        "metadata",
                        {},
                    )
                ),
            ),
            tools=[
                AgentTool(
                    name=tool["name"],
                    description=tool.get(
                        "description",
                        "",
                    ),
                    enabled=tool.get(
                        "enabled",
                        True,
                    ),
                    permissions=list(
                        tool.get(
                            "permissions",
                            [],
                        )
                    ),
                    configuration=dict(
                        tool.get(
                            "configuration",
                            {},
                        )
                    ),
                )
                for tool in row.get(
                    "tools",
                    [],
                )
            ],
            tags=list(
                row.get(
                    "tags",
                    [],
                )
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