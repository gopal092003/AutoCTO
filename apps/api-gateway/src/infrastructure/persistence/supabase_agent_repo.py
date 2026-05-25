"""
=========================================================
Supabase Agent Repository
=========================================================
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from postgrest.base_request_builder import (
    APIResponse,
)
from supabase import AsyncClient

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
from autocto_api_gateway.src.domain.agent.AgentRepository import (
    AgentRepository,
)


class SupabaseAgentRepository(
    AgentRepository
):
    """
    =====================================================
    Supabase Agent Repository
    =====================================================
    """

    TABLE_NAME = "agents"

    def __init__(
        self,
        client: AsyncClient,
    ) -> None:
        self._client = client

    """
    =====================================================
    Create
    =====================================================
    """

    async def create(
        self,
        agent: Agent,
    ) -> Agent:
        payload = self._serialize(
            agent
        )

        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .insert(payload)
            .execute()
        )

        self._ensure_response(
            response
        )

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
        payload = self._serialize(
            agent
        )

        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .update(payload)
            .eq(
                "id",
                agent.id,
            )
            .execute()
        )

        self._ensure_response(
            response
        )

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
        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .delete()
            .eq(
                "id",
                agent_id,
            )
            .execute()
        )

        self._ensure_response(
            response
        )

        return bool(
            response.data
        )

    """
    =====================================================
    Find
    =====================================================
    """

    async def find_by_id(
        self,
        agent_id: str,
    ) -> Agent | None:
        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .select("*")
            .eq(
                "id",
                agent_id,
            )
            .limit(1)
            .execute()
        )

        self._ensure_response(
            response
        )

        if not response.data:
            return None

        return self._deserialize(
            response.data[0]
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
        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .select("*")
            .eq(
                "workflow_id",
                workflow_id,
            )
            .order(
                "created_at",
                desc=True,
            )
            .execute()
        )

        self._ensure_response(
            response
        )

        return [
            self._deserialize(
                row
            )
            for row in (
                response.data
                or []
            )
        ]

    async def list_by_creator(
        self,
        created_by_id: str,
    ) -> Sequence[Agent]:
        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .select("*")
            .eq(
                "created_by_id",
                created_by_id,
            )
            .order(
                "created_at",
                desc=True,
            )
            .execute()
        )

        self._ensure_response(
            response
        )

        return [
            self._deserialize(
                row
            )
            for row in (
                response.data
                or []
            )
        ]

    async def list_by_status(
        self,
        status: AgentStatus,
    ) -> Sequence[Agent]:
        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .select("*")
            .eq(
                "status",
                status.value,
            )
            .order(
                "updated_at",
                desc=True,
            )
            .execute()
        )

        self._ensure_response(
            response
        )

        return [
            self._deserialize(
                row
            )
            for row in (
                response.data
                or []
            )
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
        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .select(
                "id",
                count="exact",
            )
            .eq(
                "provider",
                provider.value,
            )
            .execute()
        )

        self._ensure_response(
            response
        )

        return int(
            response.count or 0
        )

    async def exists_by_name(
        self,
        created_by_id: str,
        name: str,
    ) -> bool:
        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .select(
                "id",
                count="exact",
            )
            .eq(
                "created_by_id",
                created_by_id,
            )
            .ilike(
                "name",
                name.strip(),
            )
            .limit(1)
            .execute()
        )

        self._ensure_response(
            response
        )

        return (
            (response.count or 0)
            > 0
        )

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
                agent.created_at.isoformat()
            ),
            "updated_at": (
                agent.updated_at.isoformat()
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

    """
    =====================================================
    Helpers
    =====================================================
    """

    def _ensure_response(
        self,
        response: APIResponse,
    ) -> None:
        """
        Validate Supabase response.
        """

        if getattr(
            response,
            "error",
            None,
        ):
            raise RuntimeError(
                f"Supabase query failed: "
                f"{response.error}"
            )